"""The move terms must price exactly what the operator-registry evaluator prices."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any, cast

import pandas as pd
import pytest
from typer.testing import CliRunner
from ws4.build.compiler import build_canonical_dataset
from ws4.cli import app
from ws4.opt.engine import OptimizeConfig, Optimizer
from ws4.opt.model2_trajectory import BlockAccountState, StateObjective, TrackTrajectory
from ws4.opt.objective import load_targets
from ws4.opt.state_terms import SpatialPenaltyTerm, build_state_terms

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"
BLOCKS = 12
YEARS = 10


def _grid(tmp_path: Path) -> tuple[Path, Path]:
    """Compile a twelve-block dataset and write a grid topology with shared lengths."""
    fragments = tmp_path / "fragments.csv"
    rows = [f"{block},{3.0 + block % 3},{30 + block},1,unmanaged" for block in range(1, BLOCKS + 1)]
    fragments.write_text("BLOCK,AREA_HA,F_AGE,AU,IFM\n" + "\n".join(rows) + "\n", encoding="utf-8")
    dataset = build_canonical_dataset(_FIXTURE / "recipe.xml", fragments, tmp_path / "compiled")
    edges = [(block, block + 1) for block in range(1, BLOCKS)] + [
        (block, block + 4) for block in range(1, BLOCKS - 3)
    ]
    topology = tmp_path / "topology.csv"
    pd.DataFrame(
        {
            "src_block": [source for source, _target in edges],
            "dst_block": [target for _source, target in edges],
            "shared_length": [100.0] * len(edges),
        }
    ).to_csv(topology, index=False)
    return dataset, topology


def _optimizer(dataset: Path, topology: Path) -> Optimizer:
    return Optimizer.from_dataset(
        dataset,
        OptimizeConfig(
            years=YEARS,
            topology_path=str(topology),
            max_opening_ha=6.0,
            min_green_up_years=3,
            min_core_area_ha=1.0,
            core_buffer_m=10.0,
            spatial_weight=2.0,
        ),
    )


def _term(optimizer: Optimizer) -> SpatialPenaltyTerm:
    return SpatialPenaltyTerm(
        block_area=optimizer._block_area(),
        edges=optimizer._graph(),
        weight=optimizer.cfg.spatial_weight,
        max_opening_ha=optimizer.cfg.max_opening_ha,
        min_green_up_years=optimizer.cfg.min_green_up_years,
        min_core_area_ha=optimizer.cfg.min_core_area_ha,
        core_buffer_m=optimizer.cfg.core_buffer_m,
    )


def _frame(schedule: dict[int, tuple[tuple[str, int], ...] | None]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"block_id": block, "treatment": treatment, "offset": offset}
            for block, chain in schedule.items()
            for treatment, offset in (chain or ())
        ],
        columns=["block_id", "treatment", "offset"],
    )


def test_the_spatial_term_matches_the_legacy_penalty(tmp_path: Path) -> None:
    """Applied incrementally, the term equals the optimizer's own spatial penalty."""
    dataset, topology = _grid(tmp_path)
    optimizer = _optimizer(dataset, topology)
    term = _term(optimizer)
    rng = random.Random(11)

    schedule: dict[int, tuple[tuple[str, int], ...] | None] = {}
    for _step in range(60):
        block = rng.randrange(1, BLOCKS + 1)
        chain = (
            None
            if rng.random() < 0.3
            else tuple(("CC", rng.randrange(YEARS)) for _ in range(rng.randrange(1, 3)))
        )
        priced = term.price({block: chain})
        term.commit({block: chain})
        schedule[block] = chain
        assert term.value() == pytest.approx(priced)
        assert term.value() == pytest.approx(optimizer._spatial_penalty(_frame(schedule)))


def test_pricing_a_move_does_not_change_the_term(tmp_path: Path) -> None:
    """``price`` is side-effect free: the term still reports the committed penalty."""
    dataset, topology = _grid(tmp_path)
    optimizer = _optimizer(dataset, topology)
    term = _term(optimizer)
    term.commit({1: (("CC", 0),), 2: (("CC", 1),)})
    before = term.value()

    candidate = term.price({2: (("CC", 2),), 3: (("CC", 2),)})

    assert term.value() == pytest.approx(before)
    assert candidate != pytest.approx(before)


def test_the_spatial_term_is_empty_without_a_schedule(tmp_path: Path) -> None:
    """An empty schedule carries no spatial penalty."""
    dataset, topology = _grid(tmp_path)
    optimizer = _optimizer(dataset, topology)
    assert _term(optimizer).value() == 0.0
    assert optimizer._spatial_penalty(_frame({})) == 0.0


def _patches(path: Path) -> Path:
    """Write a patch-account definition on the fixture's feature.Volume."""
    path.write_text(
        "accounts:\n"
        "  - name: patch.harvest\n"
        "    criteria: feature.Volume\n"
        "    threshold: 0.0\n"
        "    size_classes: [5.0, 50.0, .inf]\n",
        encoding="utf-8",
    )
    return path


def _route(tmp_path: Path) -> Path:
    """Write an additive-only route configuration: one haul account, no duplicates."""
    (tmp_path / "segments.csv").write_text(
        "SEGMENT,FNODE,TNODE,LENGTH,HAUL\n1,1,2,100.0,10.0\n", encoding="utf-8"
    )
    (tmp_path / "destinations.csv").write_text(
        "NODE,ACCOUNT\n2,destination.MILL1\n", encoding="utf-8"
    )
    (tmp_path / "linkages.csv").write_text(
        "BLOCK,NODE\n" + "".join(f"{block},1\n" for block in range(1, BLOCKS + 1)),
        encoding="utf-8",
    )
    path = tmp_path / "route.yaml"
    path.write_text(
        "route:\n"
        "  segments: segments.csv\n"
        "  destinations: destinations.csv\n"
        "  linkages: linkages.csv\n"
        "route_accounts:\n"
        "  - {destination: destination.MILL1, kind: haul, account: route.Mill1.haul}\n",
        encoding="utf-8",
    )
    return path


def test_the_state_path_with_terms_reproduces_the_legacy_objective(tmp_path: Path) -> None:
    """Resident pages plus the terms equal the operator-registry evaluator, move by move."""
    dataset, topology = _grid(tmp_path)
    targets_path = tmp_path / "targets.yaml"
    targets_path.write_text(
        "targets:\n"
        "  - account: feature.Volume\n"
        "    period: 1\n"
        "    minimum: 100\n"
        "    period_width: 1\n"
        "  - account: patch.harvest.5_50.size\n"
        "    period: 1\n"
        "    minimum: 1\n"
        "    period_width: 1\n"
        "  - account: route.Mill1.haul\n"
        "    period: 1\n"
        "    maximum: 1\n"
        "    period_width: 1\n",
        encoding="utf-8",
    )
    targets = load_targets(targets_path)
    optimizer = Optimizer.from_dataset(
        dataset,
        OptimizeConfig(
            years=YEARS,
            targets_path=str(targets_path),
            topology_path=str(topology),
            patch_accounts_path=str(_patches(tmp_path / "patches.yaml")),
            route_config_path=str(_route(tmp_path)),
            max_opening_ha=6.0,
            min_green_up_years=3,
            min_core_area_ha=1.0,
            core_buffer_m=10.0,
            spatial_weight=2.0,
        ),
    )
    terms, blockers = build_state_terms(optimizer, targets, years=YEARS)
    assert blockers == []
    assert terms is not None

    resident = tuple(
        sorted(
            {
                target.account
                for target in targets
                if not str(target.account).startswith(("patch.", "route."))
            }
        )
    )
    trajectory = TrackTrajectory.build(optimizer.simulator(), YEARS, resident)
    blocks = sorted(int(block) for block in optimizer.simulator().fragments["block_id"].unique())
    state = BlockAccountState(trajectory, blocks, resident, years=YEARS, period_width=1)
    terms.reset({})

    rng = random.Random(3)
    schedule: dict[int, tuple[tuple[str, int], ...]] = {}
    contributions: dict[str, float] = {}
    for _step in range(40):
        block = rng.randrange(1, BLOCKS + 1)
        chain = (
            None
            if rng.random() < 0.3
            else tuple(("CC", rng.randrange(YEARS)) for _ in range(rng.randrange(1, 3)))
        )
        # price a move that is then rejected, as the search does: a staged move must
        # leave no trace when it is reverted
        for _rejected in range(3):
            other = rng.randrange(1, BLOCKS + 1)
            terms.price({other: (("CC", rng.randrange(YEARS)),)})
        terms.price({block: chain})
        state.set_block(block, chain or ())
        terms.commit({block: chain})
        if chain is None:
            schedule.pop(block, None)
        else:
            schedule[block] = chain
        legacy = optimizer._evaluate(schedule, targets)
        mine = StateObjective(state, targets).value() + terms.value()
        assert mine == pytest.approx(legacy)
        for term in terms.terms:
            name = type(term).__name__
            contributions[name] = max(contributions.get(name, 0.0), term.value())

    # every term must actually contribute, or the comparison proves nothing
    assert set(contributions) == {"SpatialPenaltyTerm", "PatchAccountTerm", "RouteAccountTerm"}
    assert all(value > 0.0 for value in contributions.values()), contributions


def _cli_targets(tmp_path: Path) -> Path:
    """Write a target file that exercises a feature, a patch and a route account."""
    path = tmp_path / "targets.yaml"
    path.write_text(
        "targets:\n"
        "  - account: feature.Volume\n"
        "    period: 1\n"
        "    minimum: 100\n"
        "    period_width: 1\n"
        "  - account: patch.harvest.5_50.size\n"
        "    period: 1\n"
        "    minimum: 1\n"
        "    period_width: 1\n"
        "  - account: route.Mill1.haul\n"
        "    period: 1\n"
        "    maximum: 1\n"
        "    period_width: 1\n",
        encoding="utf-8",
    )
    return path


def _cli_run(tmp_path: Path, route: Path) -> dict[str, Any]:
    """Run ``ws4 optimize`` with the spatial, patch and route options and return the summary."""
    dataset, topology = _grid(tmp_path)
    out = tmp_path / "run"
    result = CliRunner().invoke(
        app,
        [
            "optimize",
            "--dataset",
            str(dataset),
            "--targets",
            str(_cli_targets(tmp_path)),
            "--years",
            str(YEARS),
            "--iterations",
            "200",
            "--seed",
            "1",
            "--topology",
            str(topology),
            "--max-opening-ha",
            "6.0",
            "--min-green-up-years",
            "3",
            "--min-core-area-ha",
            "1.0",
            "--core-buffer-m",
            "10.0",
            "--spatial-weight",
            "2.0",
            "--patch-accounts",
            str(_patches(tmp_path / "patches.yaml")),
            "--route-config",
            str(route),
            "--out",
            str(out),
        ],
    )
    assert result.exit_code == 0, result.output
    import json

    return cast(dict[str, Any], json.loads((out / "summary.json").read_text(encoding="utf-8")))


def test_a_spatial_run_stays_on_the_state_engine(tmp_path: Path) -> None:
    """Topology, spatial rules, patch accounts and route accounts no longer fall back."""
    summary = _cli_run(tmp_path, _route(tmp_path))
    assert summary["engine"] == "state-sa"
    assert summary["move_terms"] == [
        "SpatialPenaltyTerm",
        "PatchAccountTerm",
        "RouteAccountTerm",
    ]
    assert summary["exact_match"] is True


def test_a_route_the_terms_cannot_price_falls_back(tmp_path: Path) -> None:
    """A delivery target is not a per-block sum, so the run uses the legacy engine."""
    route = _route(tmp_path)
    route.write_text(
        route.read_text(encoding="utf-8")
        + "delivery:\n  - {destination: destination.MILL1, product: product.Volume, per_year: 1}\n",
        encoding="utf-8",
    )
    summary = _cli_run(tmp_path, route)
    assert summary["metaheuristic"] == "sa"

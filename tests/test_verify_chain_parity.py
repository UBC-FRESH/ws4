"""Unit tests for the chain-parity verification script.

The script compares the optimizer's per-block prediction with an independent full replay. Each
function is exercised on the synthetic fixture, and the command line is run end to end under the
three eligibility policies.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pandas as pd
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.sim.engine import Simulator

import verify_chain_parity as parity

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"
_RECIPE = _FIXTURE / "recipe.xml"
_FRAGMENTS = _FIXTURE / "fragments.csv"


def _dataset(tmp_path: Path) -> Path:
    """Compile the synthetic fixture with a two-window treatment table.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.

    Returns
    -------
    Path
        The compiled dataset directory.
    """
    dataset = build_canonical_dataset(_RECIPE, _FRAGMENTS, tmp_path / "compiled")
    treatments = pd.DataFrame(
        [
            {
                "track_id": 1,
                "begin": 40,
                "end": 50,
                "treatment": "CC",
                "new_track": 2,
                "offset": 0,
                "relative": 0,
                "retain": 0,
            },
            {
                "track_id": 1,
                "begin": 60,
                "end": 70,
                "treatment": "CC",
                "new_track": 2,
                "offset": 0,
                "relative": 0,
                "retain": 0,
            },
            {
                "track_id": 2,
                "begin": 0,
                "end": 100,
                "treatment": "CC",
                "new_track": 1,
                "offset": 40,
                "relative": 0,
                "retain": 0,
            },
        ]
    )
    treatments.to_parquet(dataset / "treatments.parquet", index=False)
    products = pd.DataFrame(
        [
            {"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
            {"track_id": 2, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
        ]
    )
    products.to_parquet(dataset / "products.parquet", index=False)
    return dataset


def _schedule(tmp_path: Path) -> Path:
    """Write a small schedule CSV.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.

    Returns
    -------
    Path
        The schedule path.
    """
    path = tmp_path / "schedule.csv"
    pd.DataFrame(
        [(1, "CC", 0), (1, "CC", 2), (2, "CC", 0)], columns=["block_id", "treatment", "offset"]
    ).to_csv(path, index=False)
    return path


def test_chains_of_groups_treatments_by_block_in_file_order(tmp_path: Path) -> None:
    """A block's chain keeps the treatments in the order the schedule lists them."""
    schedule = parity.read_schedule(_schedule(tmp_path))
    chains = parity.chains_of(schedule)
    assert chains == {1: [("CC", 0), ("CC", 2)], 2: [("CC", 0)]}


def test_the_prediction_matches_the_replay(tmp_path: Path) -> None:
    """The per-block prediction and an independent full replay agree on every account cell."""
    dataset = _dataset(tmp_path)
    schedule = parity.read_schedule(_schedule(tmp_path))
    chains = parity.chains_of(schedule)
    for policy in ("strict", "legacy", "block"):
        simulator = Simulator.from_dataset(dataset, treatment_eligibility=policy)
        products, features = parity.predicted_cells(simulator, chains, 3)
        replay = Simulator.from_dataset(dataset, treatment_eligibility=policy)
        replayed = parity.replayed_cells(replay, schedule, 3)
        replayed_products = {
            cell: value for cell, value in replayed.items() if cell[1] in replay._product_labels
        }
        replayed_features = {
            cell: value for cell, value in replayed.items() if cell[1] not in replay._product_labels
        }
        assert parity.residual(products, replayed_products)[0] == pytest.approx(0.0)
        assert parity.residual(features, replayed_features)[0] == pytest.approx(0.0)


def test_the_isolated_walk_agrees_with_the_replay(tmp_path: Path) -> None:
    """The block-isolated walk reproduces the replay's treatment areas and final state."""
    dataset = _dataset(tmp_path)
    schedule = parity.read_schedule(_schedule(tmp_path))
    chains = parity.chains_of(schedule)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility="strict")
    areas, state = parity.isolated_walk(simulator, chains, 3)
    replay = Simulator.from_dataset(dataset, treatment_eligibility="strict")
    parity.replayed_cells(replay, schedule, 3)
    replayed_areas: dict[str, float] = {}
    for row in replay.treatment_report:
        for key, value in row.items():
            if isinstance(value, (int, float)) and key.endswith("_area_ha"):
                replayed_areas[key] = replayed_areas.get(key, 0.0) + float(value)
    assert parity.residual(areas, replayed_areas)[0] == pytest.approx(0.0)
    replayed_state = {
        int(str(row.fragment_id)): (int(str(row.track_id)), int(str(row.offset)))
        for row in replay.fragments.itertuples(index=False)
    }
    assert state == replayed_state


def test_residual_reports_the_largest_difference_and_the_cell_count() -> None:
    """The residual is the largest absolute difference over the union of the two maps."""
    largest, cells = parity.residual({"a": 1.0, "b": 2.0}, {"a": 1.0, "c": -3.0})
    assert largest == pytest.approx(3.0)
    assert cells == 3


def test_main_writes_the_residual_table(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The command line runs end to end and writes one row per metric."""
    dataset = _dataset(tmp_path)
    schedule = _schedule(tmp_path)
    for policy in ("strict", "legacy", "block"):
        out = tmp_path / f"parity_{policy}.csv"
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "verify_chain_parity.py",
                "--dataset",
                str(dataset),
                "--schedule",
                str(schedule),
                "--years",
                "3",
                "--eligibility",
                policy,
                "--out",
                str(out),
            ],
        )
        parity.main()
        rows = list(csv.DictReader(out.open(encoding="utf-8")))
        assert [row["metric"] for row in rows] == [
            "product_accounts",
            "feature_accounts",
            "treatment_areas",
            "final_state",
        ]
        for row in rows:
            assert float(row["max_abs_difference"]) == pytest.approx(0.0, abs=1e-5)

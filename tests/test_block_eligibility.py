"""Whole-block treatment operability over a block's managed part.

A block is operable for a treatment only when every managed constituent fragment is: its own
track offers the treatment and its own pre-event age lies inside a compiled window of that
track. A missing treatment on one managed fragment vetoes the block as surely as an age
outside its window. Fragments on a track with no compiled treatments are the block's unmanaged
part; they are outside the test and remain unchanged. The tests cover the simulator, the
optimizer's candidate generation, the chain prediction against a full replay, the spatial
counters, the native kernel, and the process path.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.ecosystem.management import ScheduleSource
from ws4.ecosystem.process import ProcessContext
from ws4.ecosystem.state import CohortState, StateSchema
from ws4.ecosystem.treatments import CompiledTreatments
from ws4.opt.engine import OptimizeConfig, Optimizer
from ws4.opt.factorized_effects import _describe_option
from ws4.opt.model2_trajectory import TrackTrajectory
from ws4.sim import engine as sim_engine
from ws4.sim.engine import Simulator
from ws4.sim.treatment_windows import BLOCK, STRICT

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


def _row(
    track: int, treatment: str, begin: int, end: int, new_track: int, offset: int, relative: int = 0
) -> dict[str, object]:
    """Return one compiled treatment row."""
    return {
        "track_id": track,
        "treatment": treatment,
        "begin": begin,
        "end": end,
        "new_track": new_track,
        "offset": offset,
        "relative": relative,
        "retain": 0,
    }


def _product(track: int, treatment: str = "CC", curve: int = 2) -> dict[str, object]:
    """Return one compiled product row."""
    return {"track_id": track, "treatment": treatment, "label": "product.Volume", "curve_id": curve}


def _fragments(rows: list[tuple[int, int, float, int, int]]) -> pd.DataFrame:
    """Return a fragments table from ``(fragment_id, block_id, area_ha, age, track_id)`` rows."""
    return pd.DataFrame(
        [
            {
                "fragment_id": fragment,
                "block_id": block,
                "area_ha": area,
                "age": age,
                "track_id": track,
            }
            for fragment, block, area, age, track in rows
        ]
    )


def _dataset(
    tmp_path: Path,
    treatments: list[dict[str, object]],
    products: list[dict[str, object]],
    fragments: pd.DataFrame | None = None,
) -> Path:
    """Compile the synthetic fixture with the given tables."""
    dataset = build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "compiled"
    )
    pd.DataFrame(treatments).to_parquet(dataset / "treatments.parquet", index=False)
    pd.DataFrame(products).to_parquet(dataset / "products.parquet", index=False)
    if fragments is not None:
        fragments.to_parquet(dataset / "fragments.parquet", index=False)
    return dataset


def _schedule(rows: list[tuple[int, str, int]]) -> pd.DataFrame:
    """Return a schedule frame."""
    return pd.DataFrame(rows, columns=["block_id", "treatment", "offset"])


def _fragment_state(simulator: Simulator) -> dict[int, tuple[int, int]]:
    """Return each fragment's track and age."""
    return {
        int(str(row.fragment_id)): (int(str(row.track_id)), int(str(row.offset)))
        for row in simulator.fragments.itertuples(index=False)
    }


def _products(simulator: Simulator) -> dict[str, float]:
    """Return the product values a simulator recorded."""
    totals: dict[str, float] = {}
    for record in simulator._product_values:
        label = str(record["account"])
        totals[label] = totals.get(label, 0.0) + float(str(record["value"]))
    return totals


def _curves() -> pd.DataFrame:
    """Return the curve table of the fixture's product curve."""
    return pd.DataFrame(
        [
            {"curve_id": 2, "x": 0, "y": 0.0},
            {"curve_id": 2, "x": 40, "y": 120.0},
            {"curve_id": 2, "x": 80, "y": 220.0},
        ]
    )


def _cohort_state(rows: list[tuple[int, int, float, int]]) -> CohortState:
    """Return a cohort state from ``(fragment_id, age, area_fraction, track_id)`` rows."""
    frame = pd.DataFrame(
        [
            {
                "fragment_id": str(fragment),
                "cohort_id": str(index),
                "species": "PL",
                "age": str(age),
                "area_fraction": str(fraction),
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": str(track),
            }
            for index, (fragment, age, fraction, track) in enumerate(rows, start=1)
        ]
    )
    areas = {int(row[0]): 10.0 for row in rows}
    return CohortState.from_tables(frame, StateSchema(variables={}, bridges=()), areas)


def test_a_block_with_any_inoperable_fragment_is_refused(tmp_path: Path) -> None:
    """A 40 ha block with 39.9 ha operable and 0.1 ha outside its window treats zero."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 39.9, 40, 1), (2, 1, 0.1, 60, 1)]),
    )
    simulator = Simulator.from_dataset(dataset)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert disturbed == set()
    assert report["scheduled_area_ha"] == pytest.approx(40.0)
    assert report["treated_area_ha"] == pytest.approx(0.0)
    assert report["block_refused_area_ha"] == pytest.approx(40.0)
    assert report["status_outside_area_ha"] == pytest.approx(0.1)
    assert report["status_single_area_ha"] == pytest.approx(39.9)
    assert _products(simulator) == {}
    assert _fragment_state(simulator) == {1: (1, 40), 2: (1, 60)}


def test_missing_treatment_on_one_managed_track_vetoes_the_block(tmp_path: Path) -> None:
    """A managed fragment whose track offers another treatment but not this one vetoes the block."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0), _row(9, "FT", 40, 50, 9, 0)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 3.0, 40, 1), (2, 1, 2.0, 40, 9)]),
    )
    simulator = Simulator.from_dataset(dataset)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert disturbed == set()
    assert report["treated_area_ha"] == pytest.approx(0.0)
    assert report["managed_area_ha"] == pytest.approx(5.0)
    assert report["ineligible_managed_area_ha"] == pytest.approx(2.0)
    assert report["block_refused_area_ha"] == pytest.approx(5.0)
    assert report["status_absent_area_ha"] == pytest.approx(2.0)
    # The nonstandard partial-block mode still treats the eligible managed fragment alone.
    partial = Simulator.from_dataset(dataset, treatment_eligibility=STRICT)
    assert partial.apply_treatments(_schedule([(1, "CC", 0)]), 0) == {1}
    assert partial.treatment_report[0]["treated_area_ha"] == pytest.approx(3.0)


def test_an_unmanaged_fragment_does_not_veto_the_managed_part(tmp_path: Path) -> None:
    """A fragment on a track with no treatments is unmanaged: it stays put and does not veto."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 3.0, 40, 1), (2, 1, 2.0, 40, 9)]),
    )
    simulator = Simulator.from_dataset(dataset)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert disturbed == {1}
    assert report["scheduled_area_ha"] == pytest.approx(5.0)
    assert report["managed_area_ha"] == pytest.approx(3.0)
    assert report["unmanaged_area_ha"] == pytest.approx(2.0)
    assert report["ineligible_managed_area_ha"] == pytest.approx(0.0)
    assert report["block_refused_area_ha"] == pytest.approx(0.0)
    assert report["treated_area_ha"] == pytest.approx(3.0)
    assert _products(simulator)["product.Volume"] == pytest.approx(3.0 * 120.0)
    assert _fragment_state(simulator) == {1: (2, 0), 2: (9, 40)}
    # The cached product path, Python and native kernel agree with the replay.
    cached = Simulator.from_dataset(dataset).block_chain_products(1, [("CC", 0)])
    assert cached == {(0, "product.Volume"): pytest.approx(3.0 * 120.0)}
    optimizer = Optimizer.from_dataset(dataset, OptimizeConfig(years=30))
    assert optimizer.candidates()[1]


def test_heterogeneous_eligible_fragments_follow_their_own_transitions(tmp_path: Path) -> None:
    """When every fragment qualifies, each follows its own window's destination and age."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0), _row(2, "CC", 60, 70, 1, 5)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 3.0, 40, 1), (2, 1, 2.0, 60, 2)]),
    )
    simulator = Simulator.from_dataset(dataset)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert disturbed == {1}
    assert _fragment_state(simulator) == {1: (2, 0), 2: (1, 5)}
    # 3 ha at age 40 on track 1 is 3 x 120; 2 ha at age 60 on track 2 is 2 x 170.
    assert _products(simulator)["product.Volume"] == pytest.approx(360.0 + 340.0)
    assert simulator.treatment_report[0]["treated_area_ha"] == pytest.approx(5.0)


def test_a_second_rotation_requires_the_intersection_again(tmp_path: Path) -> None:
    """After a treatment the next rotation is tested on the states the fragments reached."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 1, 0), _row(2, "CC", 40, 50, 1, 0)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 3.0, 40, 1), (2, 1, 2.0, 45, 2)]),
    )
    simulator = Simulator.from_dataset(dataset)
    simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert _fragment_state(simulator) == {1: (1, 0), 2: (1, 0)}
    # At year 1 both fragments are on track 1 at age 1, outside the window: the block is refused.
    simulator2 = Simulator.from_dataset(dataset)
    simulator2.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    simulator2.fragments["offset"] = simulator2.fragments["offset"].astype(int) + 1
    simulator2._invalidate_state()
    assert simulator2.apply_treatments(_schedule([(1, "CC", 1)]), 1) == set()
    # A year when both have reached the window again treats the block a second time.
    simulator3 = Simulator.from_dataset(dataset)
    simulator3.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    simulator3.fragments["offset"] = simulator3.fragments["offset"].astype(int) + 40
    simulator3._invalidate_state()
    assert simulator3.apply_treatments(_schedule([(1, "CC", 40)]), 40) == {1}
    # First visit: 3 ha at 40 on track 1 (360) and 2 ha at 45 on track 2 (2 x 132.5 = 265).
    # Second visit, forty years later, both at age 40 on track 1: 360 + 240.
    assert _products(simulator3)["product.Volume"] == pytest.approx(360.0 + 265.0 + 360.0 + 240.0)


def test_the_optimizer_excludes_an_inoperable_block(tmp_path: Path) -> None:
    """Candidate generation keeps only treatments every constituent fragment is operable for."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 39.9, 40, 1), (2, 1, 0.1, 60, 1), (3, 2, 3.0, 40, 1)]),
    )
    optimizer = Optimizer.from_dataset(dataset, OptimizeConfig(years=30))
    options = optimizer.candidates()
    assert options[1] == []
    assert options[2] == [(("CC", year),) for year in range(0, 11)]


def test_the_optimizer_generates_the_intersection_of_the_fragments_windows(tmp_path: Path) -> None:
    """A heterogeneous block is operable only in the years every fragment's own window allows."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0), _row(2, "CC", 45, 55, 1, 5)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 3.0, 40, 1), (2, 1, 2.0, 45, 2)]),
    )
    optimizer = Optimizer.from_dataset(dataset, OptimizeConfig(years=30))
    years = [chain[0][1] for chain in optimizer.candidates()[1]]
    # Fragment 1 is eligible in years 0 to 10; fragment 2 in years 0 to 10 as well.
    assert years == list(range(0, 11))


def test_the_chain_prediction_matches_the_replay_for_mixed_blocks(tmp_path: Path) -> None:
    """The per-block prediction and an independent replay agree on refused and treated blocks."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0), _row(2, "CC", 60, 70, 1, 5)],
        [_product(1), _product(2)],
        _fragments(
            [(1, 1, 3.0, 40, 1), (2, 1, 2.0, 60, 2), (3, 2, 39.9, 40, 1), (4, 2, 0.1, 60, 1)]
        ),
    )
    schedule = _schedule([(1, "CC", 0), (2, "CC", 0)])
    for policy in (BLOCK, STRICT):
        simulator = Simulator.from_dataset(dataset, treatment_eligibility=policy)
        predicted = simulator.block_chain_products(1, [("CC", 0)])
        values = simulator.simulate(schedule, years=1)
        replayed = {
            int(str(row.offset)): float(str(row.value))
            for row in values.itertuples(index=False)
            if row.account == "product.Volume"
        }
        if policy == BLOCK:
            assert predicted == {(0, "product.Volume"): pytest.approx(700.0)}
            assert replayed[0] == pytest.approx(700.0)
        else:
            assert predicted == {(0, "product.Volume"): pytest.approx(700.0)}
            assert replayed[0] == pytest.approx(700.0 + 39.9 * 120.0)


def test_the_model2_and_factorized_paths_respect_the_managed_intersection(tmp_path: Path) -> None:
    """The cached trajectory and option descriptor treat only an operable managed block."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0)],
        [_product(1), _product(2)],
        _fragments(
            [
                (1, 1, 3.0, 40, 1),
                (2, 1, 2.0, 60, 1),
                (3, 2, 4.0, 40, 1),
                (4, 2, 1.0, 40, 9),
            ]
        ),
    )
    simulator = Simulator.from_dataset(dataset)
    trajectory = TrackTrajectory.build(simulator, years=3, accounts=["product.Volume"])
    assert trajectory.block_cells(1, [("CC", 0)], accounts=["product.Volume"]) == {}
    cells = trajectory.block_cells(2, [("CC", 0)], accounts=["product.Volume"])
    assert cells[(0, "product.Volume")] == pytest.approx(4.0 * 120.0)
    arrays_track, arrays_offset, arrays_area = simulator._fragment_arrays()
    by_block = simulator._block_index()
    refused = _describe_option(
        simulator,
        [int(arrays_track[index]) for index in by_block[1]],
        [int(arrays_offset[index]) for index in by_block[1]],
        [float(arrays_area[index]) for index in by_block[1]],
        [("CC", 0)],
        3,
    )
    assert refused.events == ()
    treated = _describe_option(
        simulator,
        [int(arrays_track[index]) for index in by_block[2]],
        [int(arrays_offset[index]) for index in by_block[2]],
        [float(arrays_area[index]) for index in by_block[2]],
        [("CC", 0)],
        3,
    )
    assert len(treated.events) == 1
    assert treated.events[0].area == pytest.approx(4.0)


def test_a_refused_block_changes_no_spatial_counter_or_route_cost(tmp_path: Path) -> None:
    """A refused block disturbs nothing: no patch metric, no violation, no product."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0)],
        [_product(1), _product(2)],
        _fragments([(1, 1, 39.9, 40, 1), (2, 1, 0.1, 60, 1)]),
    )
    topology = tmp_path / "topology.csv"
    pd.DataFrame({"src_block": [1], "dst_block": [2], "distance_m": [10.0]}).to_csv(
        topology, index=False
    )
    schedule = tmp_path / "schedule.csv"
    _schedule([(1, "CC", 0)]).to_csv(schedule, index=False)
    out = tmp_path / "run"
    Simulator.from_dataset(dataset).run(
        schedule,
        years=2,
        out_dir=out,
        topology_csv=topology,
        max_opening_ha=40.0,
        min_green_up_years=10,
    )
    metrics = (out / "patch_metrics.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(metrics) <= 1 or all(
        float(value) == 0.0 for value in metrics[1].split(",") if value.strip()
    )
    violations = out / "spatial_violations.csv"
    assert (
        not violations.is_file()
        or len(violations.read_text(encoding="utf-8").strip().splitlines()) <= 1
    )
    products = (out / "product_values.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(products) <= 1 or all(float(line.split(",")[-1]) == 0.0 for line in products[1:])


def test_the_native_kernel_and_the_python_path_agree_under_the_block_policy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The kernel applies the same whole-block intersection as the Python loop."""
    dataset = _dataset(
        tmp_path,
        [_row(1, "CC", 40, 50, 2, 0), _row(2, "CC", 60, 70, 1, 5)],
        [_product(1), _product(2)],
        _fragments(
            [(1, 1, 3.0, 40, 1), (2, 1, 2.0, 60, 2), (3, 2, 39.9, 40, 1), (4, 2, 0.1, 60, 1)]
        ),
    )
    chains = {1: [("CC", 0)], 2: [("CC", 0)]}
    fast = Simulator.from_dataset(dataset)
    kernel = {block: fast.block_chain_products(block, chain) for block, chain in chains.items()}
    monkeypatch.setattr(sim_engine, "HAVE_NUMBA", False)
    python = Simulator.from_dataset(dataset)
    slow = {block: python.block_chain_products(block, chain) for block, chain in chains.items()}
    assert kernel == slow
    assert kernel[1] == {(0, "product.Volume"): pytest.approx(700.0)}
    assert kernel[2] == {}


def _catalog(treatments: list[dict[str, object]]) -> CompiledTreatments:
    """Return compiled process definitions for a treatments table."""
    products = pd.DataFrame([_product(1), _product(2)])
    return CompiledTreatments.from_tables(pd.DataFrame(treatments), products, _curves())


def test_the_process_path_refuses_a_block_with_an_ineligible_cohort() -> None:
    """Every positive-area cohort must be operable; one outside its window vetoes the block."""
    catalog = _catalog([_row(1, "CC", 40, 50, 2, 0)])
    state = _cohort_state([(1, 45, 1.0, 1), (2, 2, 1.0, 1)])  # cohort 2 was reset by disturbance
    products, areas = catalog.harvest_report(state, [1, 2], "CC", 1.0, BLOCK, {1: 7, 2: 7})
    assert products == {}
    assert areas["harvested_area_ha"] == pytest.approx(0.0)
    assert areas["block_refused_area_ha"] == pytest.approx(20.0)
    assert catalog.refused_blocks(state, [1, 2], "CC", {1: 7, 2: 7}) == {7}


def test_the_process_path_refuses_a_block_with_a_managed_cohort_without_the_treatment() -> None:
    """A managed cohort whose track offers another treatment but not this one vetoes the block."""
    catalog = _catalog([_row(1, "CC", 40, 50, 2, 0), _row(9, "FT", 40, 50, 9, 0)])
    state = _cohort_state([(1, 45, 1.0, 1), (2, 45, 1.0, 9)])
    products, areas = catalog.harvest_report(state, [1, 2], "CC", 1.0, BLOCK, {1: 7, 2: 7})
    assert products == {}
    assert areas["harvested_area_ha"] == pytest.approx(0.0)
    assert areas["managed_area_ha"] == pytest.approx(20.0)
    assert areas["ineligible_managed_area_ha"] == pytest.approx(10.0)
    assert areas["unmanaged_area_ha"] == pytest.approx(0.0)
    assert areas["block_refused_area_ha"] == pytest.approx(20.0)
    assert catalog.refused_blocks(state, [1, 2], "CC", {1: 7, 2: 7}) == {7}


def test_the_process_path_ignores_an_unmanaged_cohort() -> None:
    """A cohort whose track offers no treatments stays unchanged and does not veto the block."""
    catalog = _catalog([_row(1, "CC", 40, 50, 2, 0)])
    state = _cohort_state([(1, 45, 1.0, 1), (2, 45, 1.0, 9)])
    products, areas = catalog.harvest_report(state, [1, 2], "CC", 1.0, BLOCK, {1: 7, 2: 7})
    assert products["product.Volume"] == pytest.approx(10.0 * 132.5)
    assert areas["harvested_area_ha"] == pytest.approx(10.0)
    assert areas["managed_area_ha"] == pytest.approx(10.0)
    assert areas["unmanaged_area_ha"] == pytest.approx(10.0)
    assert areas["block_refused_area_ha"] == pytest.approx(0.0)
    assert catalog.refused_blocks(state, [1, 2], "CC", {1: 7, 2: 7}) == set()
    source = ScheduleSource({1: (("CC", 0),)}, {1: (1, 2)}, treatments=catalog, eligibility=BLOCK)
    events = source.events(state, ProcessContext(year=0, phase="treatment", scenario_id="t"))
    after = source.apply(state, events[0])
    cohort_tracks = {
        int(str(row.fragment_id)): int(str(row.track_id)) for row in after.cohorts.itertuples()
    }
    assert cohort_tracks == {1: 2, 2: 9}


def test_the_process_apply_leaves_a_refused_block_unchanged() -> None:
    """A refused event changes no state and makes no product."""
    catalog = _catalog([_row(1, "CC", 40, 50, 2, 0)])
    source = ScheduleSource({1: (("CC", 0),)}, {1: (1, 2)}, treatments=catalog, eligibility=BLOCK)
    state = _cohort_state([(1, 45, 1.0, 1), (2, 55, 1.0, 1)])
    events = source.events(state, ProcessContext(year=0, phase="treatment", scenario_id="t"))
    after = source.apply(state, events[0])
    pd.testing.assert_frame_equal(after.cohorts, state.cohorts)


def test_a_mixed_batch_harvest_treats_eligible_blocks_and_refuses_ineligible_blocks() -> None:
    """One batch with accepted and refused blocks keeps its cohort and definition rows aligned."""
    catalog = _catalog([_row(1, "CC", 40, 50, 2, 0)])
    source = ScheduleSource(
        {1: (("CC", 0),), 2: (("CC", 0),)},
        {1: (1,), 2: (2, 3)},
        treatments=catalog,
        eligibility=BLOCK,
    )
    state = _cohort_state([(1, 45, 1.0, 1), (2, 45, 1.0, 1), (3, 55, 1.0, 1)])
    events = source.events(state, ProcessContext(year=0, phase="treatment", scenario_id="t"))
    assert len(events) == 1
    attributes = {key: value for key, value in events[0].attributes if key != "batch"}
    assert attributes["scheduled_area_ha"] == pytest.approx(30.0)
    assert attributes["managed_area_ha"] == pytest.approx(30.0)
    assert attributes["block_refused_area_ha"] == pytest.approx(20.0)
    assert attributes["harvested_area_ha"] == pytest.approx(10.0)
    assert attributes["product.Volume"] == pytest.approx(10.0 * 132.5)
    after = source.apply(state, events[0])
    after.check_area_conservation()
    by_fragment = after.cohorts.groupby("fragment_id")["age"].first().to_dict()
    assert by_fragment == {1: 0, 2: 45, 3: 55}
    tracks = after.cohorts.sort_values(["fragment_id", "age"])["track_id"].astype(int).tolist()
    assert tracks == [2, 1, 1]


def test_the_process_path_treats_a_heterogeneous_eligible_block() -> None:
    """When every cohort qualifies, each takes its own window's destination."""
    catalog = _catalog([_row(1, "CC", 40, 50, 2, 0), _row(2, "CC", 60, 70, 1, 5)])
    source = ScheduleSource({1: (("CC", 0),)}, {1: (1, 2)}, treatments=catalog, eligibility=BLOCK)
    state = _cohort_state([(1, 40, 1.0, 1), (2, 60, 1.0, 2)])
    events = source.events(state, ProcessContext(year=0, phase="treatment", scenario_id="t"))
    products = {k: v for k, v in events[0].attributes if k.startswith("product.")}
    assert products["product.Volume"] == pytest.approx(10.0 * 120.0 + 10.0 * 170.0)
    after = source.apply(state, events[0])
    tracks = sorted(after.cohorts["track_id"].astype(int).tolist())
    assert tracks == [1, 2]

"""Age-window resolution of compiled treatments, on the resolver and on both engines.

Every expected value here is computed by hand from the fixture, not read back from the code
under test. The synthetic dataset has two fragments on track 1: block 1 is 3 ha at age 40 and
block 2 is 2 ha at age 60. The product curve ``2`` is piecewise linear through (0, 0),
(40, 120), and (80, 220), so the product of a fragment is its area times 120 at age 40,
170 at age 60, and 120 at age 50.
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
from ws4.opt.factorized_effects import _describe_option
from ws4.opt.model2_trajectory import TrackTrajectory
from ws4.sim import engine as sim_engine
from ws4.sim.engine import Simulator
from ws4.sim.treatment_windows import (
    ABSENT,
    BLOCK,
    CONFLICT,
    EQUIVALENT,
    LEGACY,
    OUTSIDE,
    SINGLE,
    STRICT,
    TreatmentWindowError,
    TreatmentWindows,
)

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"
_RECIPE = _FIXTURE / "recipe.xml"
_FRAGMENTS = _FIXTURE / "fragments.csv"


def _windows(rows: list[dict[str, object]]) -> TreatmentWindows:
    """Build a window index from hand-written treatment rows.

    Parameters
    ----------
    rows : list of dict of str to object
        The treatment rows.

    Returns
    -------
    TreatmentWindows
        The indexed windows.
    """
    return TreatmentWindows.from_frame(pd.DataFrame(rows))


def _row(
    begin: int,
    end: int,
    new_track: int = 2,
    offset: int = 0,
    relative: int = 0,
    track: int = 1,
    treatment: str = "CC",
) -> dict[str, object]:
    """Return one treatment row.

    Parameters
    ----------
    begin : int
        First age of the window.
    end : int
        Last age of the window.
    new_track : int, optional
        The destination track (default 2).
    offset : int, optional
        The age offset (default 0).
    relative : int, optional
        Whether the offset is relative (default 0).
    track : int, optional
        The source track (default 1).
    treatment : str, optional
        The treatment name (default ``CC``).

    Returns
    -------
    dict of str to object
        The row.
    """
    return {
        "track_id": track,
        "begin": begin,
        "end": end,
        "treatment": treatment,
        "new_track": new_track,
        "offset": offset,
        "relative": relative,
        "retain": 0,
    }


def _dataset(
    tmp_path: Path, treatments: pd.DataFrame, products: pd.DataFrame | None = None
) -> Path:
    """Compile the synthetic fixture and replace its treatments and products tables.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.
    treatments : pandas.DataFrame
        The treatments table to write.
    products : pandas.DataFrame or None, optional
        The products table to write; the fixture's own table is kept when omitted.

    Returns
    -------
    Path
        The compiled dataset directory.
    """
    dataset = build_canonical_dataset(_RECIPE, _FRAGMENTS, tmp_path / "compiled")
    treatments.to_parquet(dataset / "treatments.parquet", index=False)
    if products is not None:
        products.to_parquet(dataset / "products.parquet", index=False)
    return dataset


def _retarget(simulator: Simulator, fragment_id: int, **changes: int) -> None:
    """Change a fragment's columns on a fresh frame, so the block index rebuilds.

    Parameters
    ----------
    simulator : Simulator
        The simulator.
    fragment_id : int
        The fragment to change.
    **changes : int
        The column values to set.

    Returns
    -------
    None
        The simulator's frame is replaced.
    """
    frame = simulator.fragments.copy()
    mask = (frame["fragment_id"] == fragment_id).to_numpy()
    for column, value in changes.items():
        values = frame[column].to_numpy().copy()
        values[mask] = value
        frame[column] = values
    frame["offset"] = frame["age"].astype(int)
    simulator.fragments = frame
    simulator._invalidate_state()


def _schedule(rows: list[tuple[int, str, int]]) -> pd.DataFrame:
    """Return a schedule frame.

    Parameters
    ----------
    rows : list of tuple of (int, str, int)
        The ``(block_id, treatment, offset)`` rows.

    Returns
    -------
    pandas.DataFrame
        The schedule.
    """
    return pd.DataFrame(rows, columns=["block_id", "treatment", "offset"])


def _fragments(simulator: Simulator) -> dict[int, tuple[int, int]]:
    """Return each fragment's track and age.

    Parameters
    ----------
    simulator : Simulator
        The simulator.

    Returns
    -------
    dict of int to tuple of (int, int)
        The track and age of each fragment.
    """
    frame = simulator.fragments
    return {
        int(str(row.fragment_id)): (int(str(row.track_id)), int(str(row.offset)))
        for row in frame.itertuples(index=False)
    }


def _products(simulator: Simulator) -> dict[str, float]:
    """Return the product values a simulator recorded.

    Parameters
    ----------
    simulator : Simulator
        The simulator.

    Returns
    -------
    dict of str to float
        The value of each product label.
    """
    totals: dict[str, float] = {}
    for record in simulator._product_values:
        label = str(record["account"])
        totals[label] = totals.get(label, 0.0) + float(str(record["value"]))
    return totals


# --------------------------------------------------------------------------
# The resolver
# --------------------------------------------------------------------------


def test_two_disjoint_windows_resolve_by_age() -> None:
    """Each age resolves to the window that contains it, with its own destination."""
    windows = _windows([_row(40, 50, new_track=2), _row(60, 70, new_track=3, offset=10)])
    first = windows.resolve(1, "CC", 45)
    second = windows.resolve(1, "CC", 65)
    assert first.status == SINGLE
    assert first.window is not None
    assert first.window.new_track == 2
    assert second.status == SINGLE
    assert second.window is not None
    assert (second.window.new_track, second.window.new_offset) == (3, 10)


def test_window_endpoints_are_inclusive_and_a_gap_is_outside() -> None:
    """A window includes both of its endpoints; an age between two windows resolves to nothing."""
    windows = _windows([_row(40, 50), _row(60, 70)])
    assert windows.resolve(1, "CC", 40).status == SINGLE
    assert windows.resolve(1, "CC", 50).status == SINGLE
    assert windows.resolve(1, "CC", 60).status == SINGLE
    assert windows.resolve(1, "CC", 70).status == SINGLE
    gap = windows.resolve(1, "CC", 55)
    assert gap.status == OUTSIDE
    assert gap.window is None
    assert not gap.eligible


def test_overlapping_equivalent_windows_apply() -> None:
    """Two overlapping rows that agree on the transition resolve to one window."""
    windows = _windows([_row(40, 60, new_track=2), _row(50, 70, new_track=2)])
    resolution = windows.resolve(1, "CC", 55)
    assert resolution.status == EQUIVALENT
    assert resolution.eligible
    assert len(resolution.candidates) == 2


def test_overlapping_conflicting_windows_are_refused() -> None:
    """Two overlapping rows that disagree on the transition resolve to a conflict."""
    windows = _windows([_row(40, 60, new_track=2), _row(50, 70, new_track=3)])
    resolution = windows.resolve(1, "CC", 55)
    assert resolution.status == CONFLICT
    assert resolution.window is None
    assert not resolution.eligible


def test_a_track_without_the_treatment_is_absent() -> None:
    """A key the table does not define resolves to absent, not to an empty window."""
    windows = _windows([_row(40, 50)])
    assert windows.resolve(9, "CC", 45).status == ABSENT
    assert not windows.offers(9, "CC")


def test_the_legacy_row_is_the_last_compiled_row() -> None:
    """The legacy policy reads the last row of a key, whatever the age."""
    windows = _windows([_row(40, 50, new_track=2), _row(60, 70, new_track=3)])
    legacy = windows.legacy(1, "CC")
    assert legacy is not None
    assert legacy.new_track == 3


def test_a_table_without_age_bounds_is_refused() -> None:
    """A table with no begin/end columns carries no age bounds and is not invented."""
    frame = pd.DataFrame([{"track_id": 1, "treatment": "CC", "new_track": 2, "offset": 0}])
    with pytest.raises(TreatmentWindowError):
        TreatmentWindows.from_frame(frame)


def test_an_inverted_window_is_refused() -> None:
    """A window whose end precedes its begin is a compiled error, not a silent empty window."""
    with pytest.raises(TreatmentWindowError):
        _windows([_row(60, 40)])


# --------------------------------------------------------------------------
# The conventional simulator
# --------------------------------------------------------------------------


def test_the_simulator_applies_the_window_that_contains_the_age(tmp_path: Path) -> None:
    """Each fragment takes the destination of the window its own age falls in."""
    dataset = _dataset(
        tmp_path, pd.DataFrame([_row(40, 50, new_track=2), _row(60, 70, new_track=3, offset=10)])
    )
    simulator = Simulator.from_dataset(dataset)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0), (2, "CC", 0)]), 0)
    assert disturbed == {1, 2}
    assert _fragments(simulator) == {1: (2, 0), 2: (3, 10)}
    # 3 ha at age 40 is 3 x 120, and 2 ha at age 60 is 2 x 170.
    assert _products(simulator)["product.Volume"] == pytest.approx(360.0 + 340.0)


def test_the_strict_simulator_leaves_a_fragment_in_a_gap_untouched(tmp_path: Path) -> None:
    """A fragment whose age is in no window keeps its track, age, and produces nothing."""
    dataset = _dataset(
        tmp_path, pd.DataFrame([_row(40, 50, new_track=2), _row(60, 70, new_track=3)])
    )
    simulator = Simulator.from_dataset(dataset)
    _retarget(simulator, 1, age=55)  # between the two windows
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert disturbed == set()
    assert _fragments(simulator)[1] == (1, 55)
    assert _products(simulator) == {}
    report = simulator.treatment_report
    assert len(report) == 1
    assert report[0]["status_outside_area_ha"] == pytest.approx(3.0)
    assert report[0]["treated_area_ha"] == pytest.approx(0.0)


def test_the_legacy_simulator_applies_the_last_row_at_any_age(tmp_path: Path) -> None:
    """The legacy policy applies the last row even to a fragment outside every window."""
    dataset = _dataset(
        tmp_path, pd.DataFrame([_row(40, 50, new_track=2), _row(60, 70, new_track=3)])
    )
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=LEGACY)
    _retarget(simulator, 1, age=55)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert disturbed == {1}
    assert _fragments(simulator)[1] == (3, 0)


def test_a_conflicting_overlap_is_refused_and_reported(tmp_path: Path) -> None:
    """A fragment whose eligible rows disagree is not treated and is reported as a conflict."""
    dataset = _dataset(
        tmp_path, pd.DataFrame([_row(40, 60, new_track=2), _row(50, 70, new_track=3)])
    )
    simulator = Simulator.from_dataset(dataset)
    _retarget(simulator, 1, age=55)  # inside both windows
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert disturbed == set()
    assert _fragments(simulator)[1] == (1, 55)
    assert simulator.treatment_report[0]["status_conflict_area_ha"] == pytest.approx(3.0)


def test_an_equivalent_overlap_applies_once(tmp_path: Path) -> None:
    """Two equivalent eligible rows apply the transition once, not twice."""
    dataset = _dataset(
        tmp_path, pd.DataFrame([_row(40, 60, new_track=2), _row(50, 70, new_track=2)])
    )
    simulator = Simulator.from_dataset(dataset)
    simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert _fragments(simulator)[1] == (2, 0)
    assert _products(simulator)["product.Volume"] == pytest.approx(360.0)


def test_a_relative_window_adds_to_the_pre_event_age(tmp_path: Path) -> None:
    """A relative offset is added to the age the fragment had before the event."""
    dataset = _dataset(tmp_path, pd.DataFrame([_row(40, 50, new_track=2, offset=5, relative=1)]))
    simulator = Simulator.from_dataset(dataset)
    simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert _fragments(simulator)[1] == (2, 45)


def test_a_block_of_mixed_tracks_treats_only_the_offering_track(tmp_path: Path) -> None:
    """Under the default block policy the managed fragment is treated and the unmanaged stays."""
    dataset = _dataset(tmp_path, pd.DataFrame([_row(40, 50, new_track=2, track=1)]))
    simulator = Simulator.from_dataset(dataset)
    _retarget(simulator, 2, block_id=1, track_id=9)  # a track that does not offer CC
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    assert disturbed == {1}
    assert _fragments(simulator)[1] == (2, 0)
    assert _fragments(simulator)[2] == (9, 60)
    report = simulator.treatment_report[0]
    assert report["scheduled_area_ha"] == pytest.approx(5.0)
    assert report["managed_area_ha"] == pytest.approx(3.0)
    assert report["unmanaged_area_ha"] == pytest.approx(2.0)
    assert report["block_refused_area_ha"] == pytest.approx(0.0)
    assert report["treated_area_ha"] == pytest.approx(3.0)
    assert report["status_absent_area_ha"] == pytest.approx(2.0)


def test_two_treatments_in_one_year_apply_in_schedule_order(tmp_path: Path) -> None:
    """A second treatment in the same year sees the state the first one left."""
    dataset = _dataset(
        tmp_path,
        pd.DataFrame(
            [
                _row(40, 50, new_track=2, offset=0, treatment="FT"),
                _row(40, 50, new_track=3, offset=0, treatment="CC"),
            ]
        ),
    )
    simulator = Simulator.from_dataset(dataset)
    simulator.apply_treatments(_schedule([(1, "FT", 0), (1, "CC", 0)]), 0)
    # FT moves the fragment to track 2 at age 0; CC is not offered on track 2, so it stays.
    assert _fragments(simulator)[1] == (2, 0)
    simulator.reset()
    simulator.apply_treatments(_schedule([(1, "CC", 0), (1, "FT", 0)]), 0)
    assert _fragments(simulator)[1] == (3, 0)


def test_a_repeated_rotation_prices_each_visit_on_its_own_state(tmp_path: Path) -> None:
    """A block harvested twice prices each visit on the age and track it finds."""
    dataset = _dataset(
        tmp_path,
        pd.DataFrame(
            [
                _row(40, 50, new_track=2, offset=40, track=1),
                _row(40, 50, new_track=1, offset=40, track=2),
            ]
        ),
        pd.DataFrame(
            [
                {"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
                {"track_id": 2, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
            ]
        ),
    )
    simulator = Simulator.from_dataset(dataset)
    values = simulator.simulate(_schedule([(1, "CC", 0), (1, "CC", 2)]), years=3)
    produced = {
        int(str(row.offset)): float(str(row.value))
        for row in values.itertuples(index=False)
        if row.account == "product.Volume"
    }
    # Year 0 finds age 40: 3 ha x 120. The fragment then ages to 42 by year 2: 3 ha x 125.
    assert produced[0] == pytest.approx(360.0)
    assert produced[2] == pytest.approx(375.0)
    assert _fragments(simulator)[1] == (1, 41)  # the year after the second visit


def test_a_schedule_with_no_treatment_reports_nothing(tmp_path: Path) -> None:
    """The control case leaves every fragment alone and writes no report row."""
    dataset = _dataset(tmp_path, pd.DataFrame([_row(40, 50)]))
    simulator = Simulator.from_dataset(dataset)
    assert simulator.apply_treatments(_schedule([]), 0) == set()
    assert simulator.treatment_report == []
    assert _fragments(simulator) == {1: (1, 40), 2: (1, 60)}


def test_the_simulator_replay_is_deterministic(tmp_path: Path) -> None:
    """Two replays of the same schedule and policy give the same state and products."""
    dataset = _dataset(
        tmp_path, pd.DataFrame([_row(40, 50, new_track=2), _row(60, 70, new_track=3)])
    )
    schedule = _schedule([(1, "CC", 0), (2, "CC", 1)])
    first = Simulator.from_dataset(dataset)
    first.apply_treatments(schedule, 0)
    first.apply_treatments(schedule, 1)
    second = Simulator.from_dataset(dataset)
    second.apply_treatments(schedule, 0)
    second.apply_treatments(schedule, 1)
    assert _fragments(first) == _fragments(second)
    assert _products(first) == _products(second)
    assert first.treatment_report == second.treatment_report


def test_the_strict_policy_needs_age_bounds(tmp_path: Path) -> None:
    """A dataset whose treatments table has no age bounds cannot run the strict policy."""
    dataset = build_canonical_dataset(_RECIPE, _FRAGMENTS, tmp_path / "compiled")
    frame = pd.read_parquet(dataset / "treatments.parquet").drop(columns=["begin", "end"])
    frame.to_parquet(dataset / "treatments.parquet", index=False)
    with pytest.raises(ValueError, match="begin/end"):
        Simulator.from_dataset(dataset)
    legacy = Simulator.from_dataset(dataset, treatment_eligibility=LEGACY)
    assert legacy.apply_treatments(_schedule([(1, "CC", 0)]), 0) == {1}


# --------------------------------------------------------------------------
# The process path
# --------------------------------------------------------------------------


def _catalog() -> CompiledTreatments:
    """Build the compiled definitions of the hand-checked fixture.

    Returns
    -------
    CompiledTreatments
        One track with two CC windows and one product.
    """
    treatments = pd.DataFrame([_row(40, 50, new_track=2), _row(60, 70, new_track=3, offset=10)])
    products = pd.DataFrame(
        [{"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 2}]
    )
    curves = pd.DataFrame(
        [
            {"curve_id": 2, "x": 0, "y": 0.0},
            {"curve_id": 2, "x": 40, "y": 120.0},
            {"curve_id": 2, "x": 80, "y": 220.0},
        ]
    )
    return CompiledTreatments.from_tables(treatments, products, curves)


def _cohort_state(age: int, track: int = 1) -> CohortState:
    """Build a one-cohort state on one fragment of 10 ha.

    Parameters
    ----------
    age : int
        The cohort age.
    track : int, optional
        The cohort track (default 1).

    Returns
    -------
    CohortState
        The state.
    """
    rows = pd.DataFrame(
        [
            {
                "fragment_id": "1",
                "cohort_id": "1",
                "species": "PL",
                "age": str(age),
                "area_fraction": "1.0",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": str(track),
            }
        ]
    )
    return CohortState.from_tables(rows, StateSchema(variables={}, bridges=()), {1: 10.0})


def test_the_process_report_prices_only_eligible_cohorts() -> None:
    """A cohort inside a window is priced on its own age; a cohort outside it is skipped."""
    catalog = _catalog()
    inside_products, inside_areas = catalog.harvest_report(_cohort_state(45), [1], "CC")
    outside_products, outside_areas = catalog.harvest_report(_cohort_state(55), [1], "CC")
    assert inside_products["product.Volume"] == pytest.approx(10.0 * 132.5)
    assert inside_areas["harvested_area_ha"] == pytest.approx(10.0)
    assert outside_products == {}
    assert outside_areas["harvested_area_ha"] == pytest.approx(0.0)
    assert outside_areas["skipped_outside_window_area_ha"] == pytest.approx(10.0)
    assert outside_areas["outside_window_union_area_ha"] == pytest.approx(10.0)


def test_the_last_row_diagnostic_differs_from_the_union_of_windows() -> None:
    """The legacy last-row measure can call a cohort outside when the union says inside."""
    catalog = _catalog()
    _products, areas = catalog.harvest_report(_cohort_state(45), [1], "CC", 1.0, LEGACY)
    # The last row is [60, 70], so the old diagnostic calls age 45 outside; [40, 50] contains it.
    assert areas["outside_window_area_ha"] == pytest.approx(10.0)
    assert areas["outside_window_union_area_ha"] == pytest.approx(0.0)
    assert areas["harvested_area_ha"] == pytest.approx(10.0)
    assert areas["status_single_area_ha"] == pytest.approx(10.0)


def test_an_ineligible_cohort_keeps_its_state_and_makes_no_product() -> None:
    """Under the strict policy a cohort outside every window is not removed and makes nothing."""
    catalog = _catalog()
    source = ScheduleSource(
        {1: (("CC", 0),)},
        {1: (1,)},
        treatments=catalog,
        eligibility=STRICT,
    )
    state = _cohort_state(55)
    events = source.events(state, _context())
    assert len(events) == 1
    after = source.apply(state, events[0])
    assert after.cohorts["age"].astype(int).tolist() == [55]
    assert after.cohorts["track_id"].astype(int).tolist() == [1]
    assert after.cohorts["area_fraction"].astype(float).tolist() == [1.0]


def test_an_eligible_cohort_takes_the_window_destination() -> None:
    """A cohort inside a window is replaced by a cohort on that window's track and age."""
    catalog = _catalog()
    source = ScheduleSource({1: (("CC", 0),)}, {1: (1,)}, treatments=catalog)
    state = _cohort_state(65)
    after = source.apply(state, source.events(state, _context())[0])
    assert after.cohorts["track_id"].astype(int).tolist() == [3]
    assert after.cohorts["age"].astype(int).tolist() == [10]


def test_batch_and_scalar_harvest_leave_the_same_state() -> None:
    """One batched event and one event per fragment leave the same state."""
    catalog = _catalog()
    state = _cohort_state(45)
    batched = ScheduleSource({1: (("CC", 0),)}, {1: (1,)}, treatments=catalog, batch=True)
    scalar = ScheduleSource({1: (("CC", 0),)}, {1: (1,)}, treatments=catalog, batch=False)
    batched_state = batched.apply(state, batched.events(state, _context())[0])
    scalar_events = scalar.events(state, _context())
    scalar_state = state
    for event in scalar_events:
        scalar_state = scalar.apply(scalar_state, event)
    pd.testing.assert_frame_equal(
        batched_state.cohorts.sort_values("cohort_id").reset_index(drop=True),
        scalar_state.cohorts.sort_values("cohort_id").reset_index(drop=True),
    )


def test_a_disturbance_that_resets_the_age_makes_the_planned_treatment_ineligible() -> None:
    """A cohort whose age was reset before its planned treatment is skipped under strict."""
    catalog = _catalog()
    source = ScheduleSource({1: (("CC", 0),)}, {1: (1,)}, treatments=catalog)
    planned = _cohort_state(45)
    disturbed = _cohort_state(2)  # a fire in the year before the treatment
    planned_after = source.apply(planned, source.events(planned, _context())[0])
    assert planned_after.cohorts["track_id"].astype(int).tolist() == [2]
    after = source.apply(disturbed, source.events(disturbed, _context())[0])
    assert after.cohorts["track_id"].astype(int).tolist() == [1]
    assert after.cohorts["age"].astype(int).tolist() == [2]


def test_a_partly_treated_block_is_flagged() -> None:
    """A block whose treated area falls short of its scheduled area is counted."""
    catalog = _catalog()
    rows = pd.DataFrame(
        [
            {
                "fragment_id": "1",
                "cohort_id": "1",
                "species": "PL",
                "age": "45",
                "area_fraction": "0.5",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "1",
            },
            {
                "fragment_id": "1",
                "cohort_id": "2",
                "species": "PL",
                "age": "55",
                "area_fraction": "0.5",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "1",
            },
        ]
    )
    state = CohortState.from_tables(rows, StateSchema(variables={}, bridges=()), {1: 10.0})
    _products, partial = catalog.harvest_report(state, [1], "CC", 1.0, STRICT, {1: 7})
    _products, whole = catalog.harvest_report(_cohort_state(45), [1], "CC", 1.0, STRICT, {1: 7})
    assert partial["scheduled_area_ha"] == pytest.approx(10.0)
    assert partial["harvested_area_ha"] == pytest.approx(5.0)
    assert partial["partial_block_count"] == 1.0
    assert whole["partial_block_count"] == 0.0


# --------------------------------------------------------------------------
# Cached and optimizer paths against the full replay
# --------------------------------------------------------------------------


def _chain_dataset(tmp_path: Path) -> Path:
    """Compile a dataset whose chain can be replayed twice.

    Track 1 offers clear-cut in two disjoint windows, both sending a fragment to track 2; track 2
    offers it at any age up to 100 and sends it back to track 1 at age 40. Both tracks carry the
    same product, so a repeated rotation is priced on each visit.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.

    Returns
    -------
    Path
        The compiled dataset directory.
    """
    return _dataset(
        tmp_path,
        pd.DataFrame(
            [
                _row(40, 50, new_track=2, offset=0, track=1),
                _row(60, 70, new_track=2, offset=0, track=1),
                _row(0, 100, new_track=1, offset=40, track=2),
            ]
        ),
        pd.DataFrame(
            [
                {"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
                {"track_id": 2, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
            ]
        ),
    )


def _replayed_products(
    dataset: Path, policy: str, rows: list[tuple[int, str, int]], years: int
) -> dict[int, float]:
    """Return the product values a full replay records, by year.

    Parameters
    ----------
    dataset : Path
        The compiled dataset.
    policy : str
        The eligibility policy.
    rows : list of tuple of (int, str, int)
        The schedule rows.
    years : int
        The horizon.

    Returns
    -------
    dict of int to float
        The value of ``product.Volume`` in each year.
    """
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=policy)
    values = simulator.simulate(_schedule(rows), years=years)
    return {
        int(str(row.offset)): float(str(row.value))
        for row in values.itertuples(index=False)
        if row.account == "product.Volume"
    }


def _cached_products(
    simulator: Simulator, block: int, events: list[tuple[str, int]], label: str
) -> dict[int, float]:
    """Return one product label of the cached per-block path, by year.

    Parameters
    ----------
    simulator : Simulator
        The simulator.
    block : int
        The block.
    events : list of tuple of (str, int)
        The chain.
    label : str
        The product label to keep.

    Returns
    -------
    dict of int to float
        The value in each year.
    """
    return {
        year: value
        for (year, product), value in simulator.block_chain_products(block, events).items()
        if product == label
    }


def test_the_cached_product_path_matches_the_full_replay(tmp_path: Path) -> None:
    """The cached per-block path returns exactly what a full replay records, on fresh caches."""
    dataset = _chain_dataset(tmp_path)
    events = [("CC", 0), ("CC", 2)]
    for policy in (STRICT, LEGACY):
        replayed = _replayed_products(dataset, policy, [(1, "CC", 0), (1, "CC", 2)], 3)
        fresh = Simulator.from_dataset(dataset, treatment_eligibility=policy)
        first = _cached_products(fresh, 1, events, "product.Volume")
        second = _cached_products(fresh, 1, events, "product.Volume")
        assert first == replayed
        assert second == replayed
        # Year 0 finds age 40: 3 ha x 120. Year 2 finds age 2 on track 2: 3 ha x 6.
        assert replayed[0] == pytest.approx(360.0)
        assert replayed[2] == pytest.approx(18.0)


def test_the_python_product_path_matches_the_full_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the native kernel disabled, the cached path still matches the full replay."""
    dataset = _chain_dataset(tmp_path)
    monkeypatch.setattr(sim_engine, "HAVE_NUMBA", False)
    for policy in (STRICT, LEGACY):
        replayed = _replayed_products(dataset, policy, [(1, "CC", 0), (1, "CC", 2)], 3)
        simulator = Simulator.from_dataset(dataset, treatment_eligibility=policy)
        assert _cached_products(simulator, 1, [("CC", 0), ("CC", 2)], "product.Volume") == replayed


def test_the_cached_kernel_follows_a_policy_change(tmp_path: Path) -> None:
    """A cached kernel built under one policy is not reused under the other."""
    dataset = _chain_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=LEGACY)
    _retarget(simulator, 1, age=55)
    legacy_cells = _cached_products(simulator, 1, [("CC", 0)], "product.Volume")
    assert legacy_cells  # the legacy policy applies the last row at any age
    simulator.treatment_eligibility = STRICT
    assert _cached_products(simulator, 1, [("CC", 0)], "product.Volume") == {}


def test_the_factorized_descriptor_resolves_by_age(tmp_path: Path) -> None:
    """The optimizer's option descriptor resolves the treatment on the pre-event age."""
    dataset = _chain_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset)
    inside = _describe_option(simulator, [1], [45], [3.0], [("CC", 0)], 3)
    outside = _describe_option(simulator, [1], [55], [3.0], [("CC", 0)], 3)
    assert len(inside.events) == 1
    assert inside.events[0].age == 45
    assert outside.events == ()


def test_the_model2_block_cells_resolve_by_age(tmp_path: Path) -> None:
    """The Model II trajectory prices a treatment only when the age is inside a window."""
    dataset = _chain_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset)
    trajectory = TrackTrajectory.build(simulator, years=3)
    inside = trajectory.block_cells(
        1, [("CC", 0)], feature_offsets=set(), accounts={"product.Volume"}
    )
    assert inside[(0, "product.Volume")] == pytest.approx(360.0)
    _retarget(simulator, 1, age=55)
    trajectory = TrackTrajectory.build(simulator, years=3)
    outside = trajectory.block_cells(
        1, [("CC", 0)], feature_offsets=set(), accounts={"product.Volume"}
    )
    assert (0, "product.Volume") not in outside


# --------------------------------------------------------------------------
# Chain helpers against the full replay (#1442)
# --------------------------------------------------------------------------


def _same_year_dataset(tmp_path: Path) -> Path:
    """Compile a dataset with a fuel treatment and a clear-cut that can share a year.

    Track 1 offers ``FT`` over ages 30 to 60, relative, and ``CC`` over ages 40 to 50, both
    producing ``product.Volume``. Track 2 offers ``CC`` at any age up to 100 and carries the same
    product and a feature curve that starts at zero.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.

    Returns
    -------
    Path
        The compiled dataset directory.
    """
    return _dataset(
        tmp_path,
        pd.DataFrame(
            [
                _row(30, 60, new_track=1, offset=5, relative=1, track=1, treatment="FT"),
                _row(40, 50, new_track=2, offset=0, track=1, treatment="CC"),
                _row(0, 100, new_track=2, offset=0, track=2, treatment="CC"),
            ]
        ),
        pd.DataFrame(
            [
                {"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
                {"track_id": 1, "treatment": "FT", "label": "product.Volume", "curve_id": 2},
                {"track_id": 2, "treatment": "CC", "label": "product.Volume", "curve_id": 2},
            ]
        ),
    )


def test_two_treatments_in_one_year_are_both_priced(tmp_path: Path) -> None:
    """A year that carries two treatments prices both, in chain order."""
    dataset = _same_year_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset)
    chain = [("FT", 3), ("CC", 3)]
    cells = simulator.block_chain_products(1, chain)
    # Year 3 finds age 43. FT prices 3 ha x 127.5 and leaves age 48 on track 1; CC then prices
    # 3 ha x 140 on that age and moves the stand to track 2 at age 0.
    assert cells == {(3, "product.Volume"): pytest.approx(382.5 + 420.0)}


def test_a_product_criterion_is_a_share_of_the_whole_block(tmp_path: Path) -> None:
    """A partly treated block divides its product by the block's area, not the treated area."""
    dataset = _same_year_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=STRICT)
    _retarget(simulator, 2, block_id=1)  # a 2 ha fragment at age 60, outside the CC window
    series = simulator.block_criteria_series(1, [("CC", 0)], "product.Volume", 3)
    # Only the 3 ha fragment is treated: 3 x 120 = 360 over a 5 ha block.
    assert series[0] == pytest.approx(72.0)
    assert series[1] == 0.0


def test_a_feature_series_reads_the_age_the_stand_has_after_an_event(tmp_path: Path) -> None:
    """After an event the series counts years from the event, not from the horizon start."""
    dataset = _same_year_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset)
    series = simulator.block_criteria_series(1, [("FT", 3), ("CC", 3)], "feature.Volume", 6)
    # Years 0 to 2 read track 1's curve at ages 40, 41, 42.
    assert series[0] == pytest.approx(120.0)
    assert series[1] == pytest.approx(122.5)
    assert series[2] == pytest.approx(125.0)
    # Year 3 is the treatment year: the stand is age 0 on track 2, whose curve starts at 0.
    assert series[3] == pytest.approx(0.0)
    assert series[4] == pytest.approx(5.0)
    assert series[5] == pytest.approx(10.0)


def test_the_chain_helpers_match_a_full_replay_of_the_same_block(tmp_path: Path) -> None:
    """The per-block helpers return what an independent replay of that block records."""
    dataset = _same_year_dataset(tmp_path)
    chain = [("FT", 3), ("CC", 3)]
    for policy in (STRICT, LEGACY):
        replayed = _replayed_products(dataset, policy, [(1, "FT", 3), (1, "CC", 3)], 6)
        simulator = Simulator.from_dataset(dataset, treatment_eligibility=policy)
        predicted = simulator.block_chain_products(1, chain)
        assert predicted == {(3, "product.Volume"): pytest.approx(replayed[3])}
        cells = simulator.block_chain(
            1, chain, 6, feature_offsets=set(), accounts={"product.Volume"}
        )
        assert cells == predicted


# --------------------------------------------------------------------------
# The whole-block policy and the managed / unmanaged split
# --------------------------------------------------------------------------


def _block_dataset(tmp_path: Path) -> Path:
    """Compile a dataset whose two fragments can share a block at different ages.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.

    Returns
    -------
    Path
        The compiled dataset directory.
    """
    return _chain_dataset(tmp_path)


def test_the_strict_policy_treats_only_the_eligible_fragment(tmp_path: Path) -> None:
    """Under the nonstandard partial-block mode an ineligible fragment is skipped."""
    dataset = _block_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=STRICT)
    _retarget(simulator, 2, block_id=1, age=55)  # between the two windows
    simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert report["treated_area_ha"] == pytest.approx(3.0)
    assert report["scheduled_area_ha"] == pytest.approx(5.0)
    assert report["managed_area_ha"] == pytest.approx(5.0)
    assert report["ineligible_managed_area_ha"] == pytest.approx(2.0)
    assert report["unmanaged_area_ha"] == pytest.approx(0.0)
    assert report["block_refused_area_ha"] == pytest.approx(0.0)
    assert _fragments(simulator)[2] == (1, 55)  # the refused fragment keeps its state


def test_the_block_policy_refuses_the_whole_block(tmp_path: Path) -> None:
    """One ineligible managed fragment refuses the block, and nothing is produced."""
    dataset = _block_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=BLOCK)
    _retarget(simulator, 2, block_id=1, age=55)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert disturbed == set()
    assert report["treated_area_ha"] == pytest.approx(0.0)
    assert report["block_refused_area_ha"] == pytest.approx(5.0)
    assert _products(simulator) == {}
    assert _fragments(simulator) == {1: (1, 40), 2: (1, 55)}


def test_an_unmanaged_fragment_does_not_refuse_the_block(tmp_path: Path) -> None:
    """An unmanaged fragment stays unchanged and does not veto the managed part."""
    dataset = _block_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=BLOCK)
    _retarget(simulator, 2, block_id=1, track_id=9)  # a track with no treatments
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert disturbed == {1}
    assert report["treated_area_ha"] == pytest.approx(3.0)
    assert report["managed_area_ha"] == pytest.approx(3.0)
    assert report["unmanaged_area_ha"] == pytest.approx(2.0)
    assert report["block_refused_area_ha"] == pytest.approx(0.0)
    assert _products(simulator)["product.Volume"] == pytest.approx(360.0)
    assert _fragments(simulator) == {1: (2, 0), 2: (9, 60)}


def test_a_managed_fragment_without_the_treatment_refuses_the_block(tmp_path: Path) -> None:
    """A track offering another treatment is managed, so its missing CC still vetoes."""
    dataset = _block_dataset(tmp_path)
    treatments = pd.read_parquet(dataset / "treatments.parquet")
    treatments = pd.concat(
        [treatments, pd.DataFrame([_row(0, 100, new_track=9, track=9, treatment="FT")])],
        ignore_index=True,
    )
    treatments.to_parquet(dataset / "treatments.parquet", index=False)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=BLOCK)
    _retarget(simulator, 2, block_id=1, track_id=9)
    disturbed = simulator.apply_treatments(_schedule([(1, "CC", 0)]), 0)
    report = simulator.treatment_report[0]
    assert disturbed == set()
    assert report["treated_area_ha"] == pytest.approx(0.0)
    assert report["managed_area_ha"] == pytest.approx(5.0)
    assert report["ineligible_managed_area_ha"] == pytest.approx(2.0)
    assert report["block_refused_area_ha"] == pytest.approx(5.0)
    assert _products(simulator) == {}


def test_the_block_policy_reaches_the_chain_helpers(tmp_path: Path) -> None:
    """The per-block helpers refuse the block exactly as the replay does."""
    dataset = _block_dataset(tmp_path)
    simulator = Simulator.from_dataset(dataset, treatment_eligibility=BLOCK)
    _retarget(simulator, 2, block_id=1, age=55)
    assert simulator.block_chain_products(1, [("CC", 0)]) == {}


def test_the_process_report_splits_managed_from_unmanaged() -> None:
    """The process report names the managed, ineligible managed, and unmanaged areas."""
    catalog = _catalog()
    rows = pd.DataFrame(
        [
            {
                "fragment_id": "1",
                "cohort_id": "1",
                "species": "PL",
                "age": "45",
                "area_fraction": "0.5",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "1",
            },
            {
                "fragment_id": "1",
                "cohort_id": "2",
                "species": "PL",
                "age": "55",
                "area_fraction": "0.3",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "1",
            },
            {
                "fragment_id": "1",
                "cohort_id": "3",
                "species": "PL",
                "age": "45",
                "area_fraction": "0.2",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "9",
            },
        ]
    )
    state = CohortState.from_tables(rows, StateSchema(variables={}, bridges=()), {1: 10.0})
    products, areas = catalog.harvest_report(state, [1], "CC", 1.0, STRICT, {1: 7})
    assert areas["scheduled_area_ha"] == pytest.approx(10.0)
    assert areas["managed_area_ha"] == pytest.approx(8.0)
    assert areas["ineligible_managed_area_ha"] == pytest.approx(3.0)
    assert areas["unmanaged_area_ha"] == pytest.approx(2.0)
    assert areas["harvested_area_ha"] == pytest.approx(5.0)
    assert products["product.Volume"] == pytest.approx(5.0 * 132.5)


def test_the_process_block_policy_refuses_the_whole_block() -> None:
    """One ineligible managed cohort refuses the block in the process path too."""
    catalog = _catalog()
    rows = pd.DataFrame(
        [
            {
                "fragment_id": "1",
                "cohort_id": "1",
                "species": "PL",
                "age": "45",
                "area_fraction": "1.0",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "1",
            },
            {
                "fragment_id": "2",
                "cohort_id": "1",
                "species": "PL",
                "age": "55",
                "area_fraction": "1.0",
                "biomass_t_ha": "100.0",
                "fuel_t_ha": "10.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "1",
            },
        ]
    )
    state = CohortState.from_tables(rows, StateSchema(variables={}, bridges=()), {1: 5.0, 2: 5.0})
    products, areas = catalog.harvest_report(state, [1, 2], "CC", 1.0, BLOCK, {1: 7, 2: 7})
    assert products == {}
    assert areas["harvested_area_ha"] == pytest.approx(0.0)
    assert areas["block_refused_area_ha"] == pytest.approx(10.0)
    assert areas["ineligible_managed_area_ha"] == pytest.approx(5.0)
    assert catalog.refused_blocks(state, [1, 2], "CC", {1: 7, 2: 7}) == {7}


def _context() -> ProcessContext:
    """Return a process context for year zero in the treatment phase.

    Returns
    -------
    ProcessContext
        The context.
    """
    return ProcessContext(year=0, phase="treatment", scenario_id="test")

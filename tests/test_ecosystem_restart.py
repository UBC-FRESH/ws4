"""Exporting a realized cohort state as a compiled management dataset."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.ecosystem.dataset import ProcessDataset
from ws4.ecosystem.evaluation import ProcessScheduleEvaluation
from ws4.ecosystem.fire import FireConfig
from ws4.ecosystem.management import load_schedule
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.ecosystem.restart import (
    ExportReport,
    RestartError,
    export_management_dataset,
    realized_groups,
)
from ws4.ecosystem.state import CohortState
from ws4.model.schema import validate_dataset

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


def _dataset(tmp_path: Path) -> Path:
    """Build the synthetic compiled dataset.

    Parameters
    ----------
    tmp_path : Path
        Directory for the build.

    Returns
    -------
    Path
        The compiled dataset directory.
    """
    return build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "dataset"
    )


def _schedule(tmp_path: Path, offset: int = 2) -> Path:
    """Write a one-block clear-cut schedule.

    Parameters
    ----------
    tmp_path : Path
        Directory for the file.
    offset : int, optional
        The schedule offset of the treatment (default 2).

    Returns
    -------
    Path
        The schedule file.
    """
    path = tmp_path / "schedule.csv"
    pd.DataFrame({"block_id": [1], "treatment": ["CC"], "offset": [offset]}).to_csv(
        path, index=False
    )
    return path


def _area_by_track_age(state: CohortState) -> dict[tuple[int, int], float]:
    """Return the area of each ``(track, age)`` pair of a state.

    Parameters
    ----------
    state : CohortState
        The state to read.

    Returns
    -------
    dict of tuple of (int, int) to float
        The summed area in hectares.
    """
    totals: dict[tuple[int, int], float] = {}
    for (_fragment, track, age), area in realized_groups(state).items():
        totals[(track, age)] = totals.get((track, age), 0.0) + area
    return totals


def _quiet_run(
    prepared: ProcessDataset, schedule: Path, years: int, harvest_fraction: float = 1.0
) -> ProcessScheduleEvaluation:
    """Run the process path with no fire and no regeneration.

    Parameters
    ----------
    prepared : ProcessDataset
        The prepared dataset.
    schedule : Path
        The schedule file.
    years : int
        The horizon.

    Returns
    -------
    ProcessScheduleEvaluation
        The evaluation.
    """
    return prepared.evaluate(
        load_schedule(schedule),
        horizon_years=years,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        harvest_fraction=harvest_fraction,
        seed=1,
    )


def test_the_export_is_a_valid_compiled_dataset(tmp_path: Path) -> None:
    """The written directory passes the compiled-dataset validator."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    state = _quiet_run(prepared, _schedule(tmp_path), 3).state

    report = export_management_dataset(state, dataset, tmp_path / "restart")

    assert validate_dataset(tmp_path / "restart") == []
    assert isinstance(report, ExportReport)
    assert (tmp_path / "restart" / "state_export.json").is_file()


def test_the_export_preserves_area_and_the_track_age_structure(tmp_path: Path) -> None:
    """Area, track, and age survive the round trip through the compiled schema."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    state = _quiet_run(prepared, _schedule(tmp_path), 3).state

    report = export_management_dataset(state, dataset, tmp_path / "restart")
    reimported = ProcessDataset.from_directory(tmp_path / "restart").state

    assert report.area_out_ha == pytest.approx(report.area_in_ha)
    assert _area_by_track_age(reimported) == pytest.approx(_area_by_track_age(state))
    assert sum(reimported.fragment_areas.values()) == pytest.approx(
        sum(state.fragment_areas.values())
    )


def test_a_fragment_whose_cohorts_differ_is_split(tmp_path: Path) -> None:
    """A fragment that carries two track and age groups is written as two fragments."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    state = _quiet_run(prepared, _schedule(tmp_path), 3, harvest_fraction=0.5).state

    report = export_management_dataset(state, dataset, tmp_path / "restart")

    assert report.split_fragments == 1
    assert report.fragments_out == report.fragments_in + 1
    assert len(report.fragment_map[1]) == 2


def test_the_report_records_what_the_schema_cannot_carry(tmp_path: Path) -> None:
    """The report names the ecological fields a restart has to re-derive."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    state = _quiet_run(prepared, _schedule(tmp_path), 3).state

    report = export_management_dataset(state, dataset, tmp_path / "restart")

    assert "biomass_t_ha" in report.lost
    assert "fuel_t_ha" in report.lost
    assert "area_ha" in report.preserved


def test_a_state_without_tracks_cannot_be_exported(tmp_path: Path) -> None:
    """The export needs the track of every cohort."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    state = _quiet_run(prepared, _schedule(tmp_path), 1).state
    without = type(state)(
        cohorts=state.cohorts.drop(columns=["track_id"]),
        schema=state.schema,
        fragment_areas=state.fragment_areas,
    )
    with pytest.raises(RestartError, match="track_id"):
        export_management_dataset(without, dataset, tmp_path / "restart")


def test_an_existing_output_directory_is_refused(tmp_path: Path) -> None:
    """An export never overwrites a dataset."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    state = _quiet_run(prepared, _schedule(tmp_path), 1).state
    (tmp_path / "restart").mkdir()
    with pytest.raises(FileExistsError):
        export_management_dataset(state, dataset, tmp_path / "restart")


def test_an_interrupted_run_keeps_structure_and_re_derives_the_ecology(tmp_path: Path) -> None:
    """A restart reproduces the structure of an uninterrupted run, not its biomass."""
    dataset = _dataset(tmp_path)
    prepared = ProcessDataset.from_directory(dataset)
    schedule = _schedule(tmp_path)

    uninterrupted = _quiet_run(prepared, schedule, 6)
    half = _quiet_run(prepared, schedule, 3)
    export_management_dataset(half.state, dataset, tmp_path / "restart")
    restarted_dataset = ProcessDataset.from_directory(tmp_path / "restart")

    # The restarted run continues from offset 3, so the schedule is rebased onto the new clock.
    rebased = tmp_path / "schedule_restart.csv"
    pd.DataFrame({"block_id": [], "treatment": [], "offset": []}).astype(
        {"block_id": "int64", "offset": "int64"}
    ).to_csv(rebased, index=False)
    restarted = _quiet_run(restarted_dataset, rebased, 3)

    assert sum(restarted.state.fragment_areas.values()) == pytest.approx(
        sum(uninterrupted.state.fragment_areas.values())
    )
    assert _area_by_track_age(restarted.state) == pytest.approx(
        _area_by_track_age(uninterrupted.state)
    )
    restarted_biomass = float(restarted.state.cohorts["biomass_t_ha"].astype(float).sum())
    uninterrupted_biomass = float(uninterrupted.state.cohorts["biomass_t_ha"].astype(float).sum())
    assert restarted_biomass != pytest.approx(uninterrupted_biomass)

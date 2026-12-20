"""Compiled treatment and product definitions on the process path."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.ecosystem.dataset import ProcessDataset
from ws4.ecosystem.fire import FireConfig
from ws4.ecosystem.management import load_schedule
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.ecosystem.state import CohortState, StateSchema
from ws4.ecosystem.treatments import CompiledTreatments, CompiledTreatmentsError
from ws4.sim.engine import Simulator

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


def _tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build small compiled tables.

    Returns
    -------
    tuple of pandas.DataFrame
        The treatments, products, and curves tables.
    """
    treatments = pd.DataFrame(
        [
            {
                "track_id": 1,
                "treatment": "CC",
                "new_track": 2,
                "offset": 0,
                "begin": 0,
                "end": 200,
                "retain": 0,
            },
            {
                "track_id": 1,
                "treatment": "FT",
                "new_track": 1,
                "offset": 5,
                "relative": 1,
                "begin": 30,
                "end": 40,
                "retain": 0,
            },
            {
                "track_id": 1,
                "treatment": "FT",
                "new_track": 3,
                "offset": 0,
                "relative": 0,
                "begin": 40,
                "end": 50,
                "retain": 0,
            },
        ]
    )
    products = pd.DataFrame(
        [
            {"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 10},
            {"track_id": 1, "treatment": "CC", "label": "product.Treated", "curve_id": 11},
        ]
    )
    curves = pd.DataFrame(
        [
            {"curve_id": 10, "x": 0, "y": 0.0},
            {"curve_id": 10, "x": 50, "y": 100.0},
            {"curve_id": 11, "x": 0, "y": 1.0},
        ]
    )
    return treatments, products, curves


def _state(age: int = 50) -> CohortState:
    """Build a two-cohort state on one fragment.

    Parameters
    ----------
    age : int, optional
        The age of the cohort on track 1 (default 50).

    Returns
    -------
    CohortState
        The cohort state.
    """
    rows = pd.DataFrame(
        [
            {
                "fragment_id": "1",
                "cohort_id": "1",
                "species": "PL",
                "age": str(age),
                "area_fraction": "0.6",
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
                "age": "20",
                "area_fraction": "0.4",
                "biomass_t_ha": "40.0",
                "fuel_t_ha": "4.0",
                "snag_t_ha": "0.0",
                "attributes_json": "{}",
                "track_id": "9",
            },
        ]
    )
    return CohortState.from_tables(rows, StateSchema(variables={}, bridges=()), {1: 10.0})


def test_the_last_row_of_a_key_wins() -> None:
    """A treatment with several age windows resolves the way the simulator resolves it."""
    catalog = CompiledTreatments.from_tables(*_tables())
    definition = catalog.definition(1, "FT")
    assert definition is not None
    assert definition.new_track == 3
    assert definition.relative is False


def test_a_track_without_the_treatment_is_not_offered() -> None:
    """Only the compiled keys are offered."""
    catalog = CompiledTreatments.from_tables(*_tables())
    assert catalog.offers(1, "CC")
    assert not catalog.offers(2, "CC")


def test_a_missing_column_is_reported() -> None:
    """A treatments table without the target track cannot be read."""
    treatments, products, curves = _tables()
    with pytest.raises(CompiledTreatmentsError, match="new_track"):
        CompiledTreatments.from_tables(treatments.drop(columns=["new_track"]), products, curves)


def test_harvest_products_weight_by_cohort_area_and_age() -> None:
    """A cohort contributes its area times the curve at its own age."""
    catalog = CompiledTreatments.from_tables(*_tables())
    products = catalog.harvest_products(_state(), [1], "CC")
    assert products["product.Volume"] == pytest.approx(0.6 * 10.0 * 100.0)
    assert products["product.Treated"] == pytest.approx(0.6 * 10.0 * 1.0)


def test_harvest_products_skip_a_cohort_whose_track_does_not_offer_the_treatment() -> None:
    """A cohort on another track contributes nothing, as the simulator does with a fragment."""
    catalog = CompiledTreatments.from_tables(*_tables())
    products = catalog.harvest_products(_state(), [1], "CC")
    assert products["product.Volume"] == pytest.approx(600.0)


def test_harvest_products_scale_with_the_harvested_fraction() -> None:
    """A partial harvest produces the same share of the product."""
    catalog = CompiledTreatments.from_tables(*_tables())
    products = catalog.harvest_products(_state(), [1], "CC", fraction=0.25)
    assert products["product.Volume"] == pytest.approx(150.0)


def test_harvest_products_of_an_empty_selection_are_empty() -> None:
    """A fragment that is not selected produces nothing."""
    catalog = CompiledTreatments.from_tables(*_tables())
    assert catalog.harvest_products(_state(), [7], "CC") == {}


def test_process_harvest_volume_matches_the_simulator(tmp_path: Path) -> None:
    """The process path produces the simulator's product value on a no-disturbance fixture."""
    dataset = build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "dataset"
    )
    schedule_path = tmp_path / "schedule.csv"
    pd.DataFrame({"block_id": [1], "treatment": ["CC"], "offset": [2]}).to_csv(
        schedule_path, index=False
    )
    estate = Simulator.from_dataset(dataset).simulate(pd.read_csv(schedule_path), years=5)
    expected = {
        str(row.account): float(str(row.value))
        for row in estate.itertuples(index=False)
        if str(row.account).startswith("product.")
    }

    prepared = ProcessDataset.from_directory(dataset)
    evaluation = prepared.evaluate(
        load_schedule(schedule_path),
        horizon_years=5,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )
    accounts = {
        str(row.account): float(str(row.value))
        for row in evaluation.accounts.itertuples(index=False)
    }
    produced = {name: value for name, value in accounts.items() if name.startswith("product.")}

    assert produced == pytest.approx(expected)
    assert produced["product.Volume"] > 0.0


def test_the_report_separates_the_areas_a_harvest_acts_on() -> None:
    """The report says what was scheduled, what was harvested, and what was skipped."""
    catalog = CompiledTreatments.from_tables(*_tables())
    _products, areas = catalog.harvest_report(_state(), [1], "CC")
    assert areas["scheduled_area_ha"] == pytest.approx(10.0)
    assert areas["harvested_area_ha"] == pytest.approx(6.0)
    assert areas["skipped_area_ha"] == pytest.approx(4.0)
    assert areas["outside_window_area_ha"] == pytest.approx(0.0)


def test_the_report_flags_a_harvest_outside_the_compiled_window() -> None:
    """A cohort older than every window is skipped under strict and harvested under legacy."""
    catalog = CompiledTreatments.from_tables(*_tables())
    _inside, inside_areas = catalog.harvest_report(_state(age=45), [1], "FT")
    _outside, outside_areas = catalog.harvest_report(_state(age=80), [1], "FT")
    assert inside_areas["outside_window_area_ha"] == pytest.approx(0.0)
    assert inside_areas["harvested_area_ha"] == pytest.approx(6.0)
    # Strict: nothing outside a window is harvested, and the exposure is reported by reason.
    assert outside_areas["harvested_area_ha"] == pytest.approx(0.0)
    assert outside_areas["skipped_outside_window_area_ha"] == pytest.approx(6.0)
    assert outside_areas["outside_window_union_area_ha"] == pytest.approx(6.0)
    # Legacy: the last row applies at any age and is reported against its own window.
    _legacy, legacy_areas = catalog.harvest_report(_state(age=80), [1], "FT", 1.0, "legacy")
    assert legacy_areas["harvested_area_ha"] == pytest.approx(6.0)
    assert legacy_areas["outside_window_area_ha"] == pytest.approx(6.0)


def test_overlapping_windows_that_disagree_are_refused() -> None:
    """An age inside two windows with different transitions is a conflict, not a guess."""
    catalog = CompiledTreatments.from_tables(*_tables())
    products, areas = catalog.harvest_report(_state(age=40), [1], "FT")
    assert products == {}
    assert areas["harvested_area_ha"] == pytest.approx(0.0)
    assert areas["skipped_conflict_area_ha"] == pytest.approx(6.0)
    assert areas["status_conflict_area_ha"] == pytest.approx(6.0)


def test_the_definition_carries_the_window_and_the_retention_value() -> None:
    """The compiled window and retention travel with the definition."""
    catalog = CompiledTreatments.from_tables(*_tables())
    definition = catalog.definition(1, "FT")
    assert definition is not None
    assert (definition.begin, definition.end) == (40, 50)
    assert definition.retain == 0

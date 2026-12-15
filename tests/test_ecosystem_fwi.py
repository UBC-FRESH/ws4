"""Documented FWI inputs, and what the fire process reads from the state."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from ws4.ecosystem import (
    FireBehaviourConfig,
    FireConfig,
    FireProcess,
    RandomTape,
    synthetic_grid,
)
from ws4.ecosystem.events import Event
from ws4.ecosystem.fwi import (
    FwiScenario,
    FwiScenarioError,
    behaviour_from_scenario,
    load_fwi_scenarios,
)


def _scenario_csv(tmp_path: Path, rows: list[dict[str, object]]) -> Path:
    """Write a documented FWI scenario table.

    Parameters
    ----------
    tmp_path : Path
        Directory for the file.
    rows : list of dict of str to object
        The rows to write.

    Returns
    -------
    Path
        The written file.
    """
    path = tmp_path / "fwi_scenarios.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def _ignition(fragment: int = 1) -> Event:
    """Build one ignition event for a direct spread test.

    Parameters
    ----------
    fragment : int, optional
        The fragment that ignites (default 1).

    Returns
    -------
    Event
        The ignition event.
    """
    return Event(
        event_id=f"ign-{fragment}",
        process_id="fire",
        event_type="fire_ignition",
        time=0.0,
        year=0,
        phase="ignition",
        source="test",
        scenario_id="s",
        fragment_ids=(fragment,),
        confidence=1.0,
    )


def test_scenarios_are_read_by_name(tmp_path: Path) -> None:
    """A documented table is read into named scenarios."""
    path = _scenario_csv(
        tmp_path,
        [
            {"scenario": "median", "ffmc": 88.4, "bui": 56.1, "isi": 6.7, "ws": 13.8, "fwi": 16.8},
            {"scenario": "p90", "ffmc": 93.0, "bui": 80.0, "isi": 12.0, "ws": 20.0, "fwi": 30.0},
        ],
    )
    scenarios = load_fwi_scenarios(path)
    assert set(scenarios) == {"median", "p90"}
    assert scenarios["median"].wind_kmh == pytest.approx(13.8)
    assert scenarios["p90"].ffmc == pytest.approx(93.0)


def test_a_missing_column_is_reported(tmp_path: Path) -> None:
    """A table without the weather columns cannot be read."""
    path = _scenario_csv(tmp_path, [{"scenario": "median", "ffmc": 88.4}])
    with pytest.raises(FwiScenarioError, match="missing"):
        load_fwi_scenarios(path)


def test_a_repeated_scenario_is_reported(tmp_path: Path) -> None:
    """A duplicated scenario name is a defect in the table."""
    path = _scenario_csv(
        tmp_path,
        [
            {"scenario": "median", "ffmc": 88.4, "bui": 56.1, "isi": 6.7, "ws": 13.8, "fwi": 16.8},
            {"scenario": "median", "ffmc": 90.0, "bui": 60.0, "isi": 7.0, "ws": 14.0, "fwi": 18.0},
        ],
    )
    with pytest.raises(FwiScenarioError, match="repeats"):
        load_fwi_scenarios(path)


def test_behaviour_carries_the_scenario_weather() -> None:
    """The behaviour parameterization takes the scenario's FFMC, BUI, and wind."""
    scenario = FwiScenario(name="p90", ffmc=93.0, bui=80.0, isi=12.0, wind_kmh=20.0, fwi=30.0)
    behaviour = behaviour_from_scenario(scenario, fuel_type="C3", wind_direction_deg=180.0)
    assert behaviour.fuel_type == "C3"
    assert behaviour.ffmc == pytest.approx(93.0)
    assert behaviour.bui == pytest.approx(80.0)
    assert behaviour.wind_kmh == pytest.approx(20.0)
    assert behaviour.wind_direction_deg == pytest.approx(180.0)


def test_the_realized_fuel_decides_whether_spread_reaches_a_fragment() -> None:
    """A fragment with no fuel is never reached, and the same fragment with fuel is."""
    _, state, edges = synthetic_grid(1, 2, distance_m=10.0)
    config = FireConfig(
        ignition_rate_per_fragment_year=0.0,
        behaviour=FireBehaviourConfig(fuel_type="C2", ffmc=90.0, bui=60.0, wind_kmh=10.0),
    )
    process = FireProcess(config, edges, RandomTape(2), "s")

    def spread_with_fuel(fuel: float) -> set[int]:
        frame = state.cohorts.copy()
        frame.loc[frame["fragment_id"].astype(int) == 2, "fuel_t_ha"] = fuel
        current = type(state)(
            cohorts=frame, schema=state.schema, fragment_areas=state.fragment_areas
        )
        return {
            fragment
            for event in process.spread(current, _ignition())
            for fragment in event.fragment_ids
        }

    assert spread_with_fuel(0.0) == {1}
    assert spread_with_fuel(40.0) == {1, 2}


def test_the_fbp_parameterization_does_not_vary_with_the_stand() -> None:
    """Fuel type and weather are global inputs, whatever the fragment's age or species."""
    _, state, edges = synthetic_grid(1, 2, distance_m=10.0)
    frame = state.cohorts.copy()
    frame.loc[frame["fragment_id"].astype(int) == 2, "age"] = 5
    frame.loc[frame["fragment_id"].astype(int) == 2, "species"] = "SX"
    current = type(state)(cohorts=frame, schema=state.schema, fragment_areas=state.fragment_areas)
    config = FireConfig(
        ignition_rate_per_fragment_year=0.0,
        behaviour=FireBehaviourConfig(fuel_type="C7", ffmc=88.0, bui=56.0, wind_kmh=13.8),
    )
    events = FireProcess(config, edges, RandomTape(2), "s").spread(current, _ignition())

    assert len(events) == 2
    for event in events:
        attributes = dict(event.attributes)
        assert attributes["fbp_fuel_type"] == "C7"
        assert float(str(attributes["ffmc"])) == pytest.approx(88.0)
        assert float(str(attributes["wind_kmh"])) == pytest.approx(13.8)

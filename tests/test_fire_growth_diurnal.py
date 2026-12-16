"""Tests for the opt-in diurnal active-spread schedule.

The growth engine's master clock is elapsed calendar time. A :class:`DiurnalSchedule` suspends
spread outside a repeating daily window without changing that clock, so a run can cover a calendar
period while spreading for only part of each day. These tests pin the semantics that the archived
five-TSA experiment assumed but did not implement: arrivals never land in an inactive window, the
active-spread time at an arrival equals the arrival time of the equivalent continuous run, and
durations are reported in both clocks.

The legacy path is unchanged: without a schedule the engine still spreads continuously and reports
no active-spread duration.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from ws4.fire.fuel import FireFuelError
from ws4.fire.growth import (
    DiurnalSchedule,
    GrowthConfig,
    GrowthResult,
    SiteGrid,
    WeatherStep,
    accumulated_active_minutes,
    grow_fire,
)

CELL_M = 250.0
IGNITION = (20, 20)


def make_grid(rows: int = 41, cols: int = 41) -> SiteGrid:
    """Build a flat, fully burnable C-2 grid.

    Parameters
    ----------
    rows, cols : int, optional
        Grid dimensions in cells.

    Returns
    -------
    SiteGrid
        The synthetic grid.
    """
    return SiteGrid(
        fuel_type="C2",
        rows=rows,
        cols=cols,
        cell_size_m=CELL_M,
        ffmc=90.0,
        bui=60.0,
        wind_kmh=20.0,
        wind_direction_deg=270.0,
        slope_percent=0.0,
        aspect_deg=0.0,
    )


def constant_steps(days: int, wind_kmh: float = 20.0) -> tuple[WeatherStep, ...]:
    """Return one identical weather step per calendar day.

    Parameters
    ----------
    days : int
        Number of daily steps.
    wind_kmh : float, optional
        Wind speed for every step.

    Returns
    -------
    tuple of WeatherStep
        The weather steps.
    """
    return tuple(
        WeatherStep(
            start_min=day * 1440.0,
            wind_kmh=wind_kmh,
            wind_direction_deg=270.0,
            ffmc=90.0,
            bui=60.0,
            relative_humidity_percent=40.0,
            precipitation_mm=0.0,
        )
        for day in range(days)
    )


def run_growth(
    grid: SiteGrid,
    weather: tuple[WeatherStep, ...],
    *,
    max_time_min: float,
    schedule: DiurnalSchedule | None = None,
    ignition: tuple[int, int] = IGNITION,
    rain_pauses_spread: bool = False,
    fire_stopping_precipitation_mm: float | None = None,
) -> GrowthResult:
    """Grow a fire with the given weather and options.

    Parameters
    ----------
    grid : SiteGrid
        The site grid.
    weather : tuple of WeatherStep
        The weather steps.
    max_time_min : float
        The elapsed calendar horizon in minutes.
    schedule : DiurnalSchedule or None, optional
        The daily active-spread window; None spreads continuously.
    ignition : tuple, optional
        The ignition cell.
    rain_pauses_spread : bool, optional
        Whether a rained-out front pauses instead of stopping.
    fire_stopping_precipitation_mm : float or None, optional
        Rolling precipitation threshold for a rain stop.

    Returns
    -------
    GrowthResult
        The growth result.
    """
    return grow_fire(
        grid,
        GrowthConfig(
            ignition_cells=(ignition,),
            max_time_min=max_time_min,
            snapshot_interval_min=120.0,
            weather_steps=weather,
            diurnal=schedule,
            rain_pauses_spread=rain_pauses_spread,
            fire_stopping_precipitation_mm=fire_stopping_precipitation_mm,
            fire_stopping_window_min=1440.0,
        ),
    )


def arrivals(result: GrowthResult) -> np.ndarray:
    """Return the finite arrival times of a growth result.

    Parameters
    ----------
    result : GrowthResult
        The growth result.

    Returns
    -------
    numpy.ndarray
        The finite arrival times in elapsed minutes.
    """
    times = result.ignition_time_min
    return np.asarray(times[np.isfinite(times)], dtype=float)


def test_legacy_path_is_unchanged_without_a_schedule() -> None:
    """Without a schedule the fire spreads continuously and reports no active duration."""
    result = run_growth(make_grid(), constant_steps(4), max_time_min=3_000.0)
    times = arrivals(result)
    minute_of_day = times - np.floor(times / 1440.0) * 1440.0
    assert result.active_spread_min is None
    assert result.elapsed_min == pytest.approx(float(times.max()))
    assert float((minute_of_day >= 600.0).mean()) > 0.0


def test_constant_weather_single_day_matches_the_continuous_run() -> None:
    """One active window of spread equals the same active minutes spread continuously."""
    continuous = run_growth(make_grid(), constant_steps(2), max_time_min=600.0)
    diurnal = run_growth(
        make_grid(),
        constant_steps(2),
        max_time_min=600.0,
        schedule=DiurnalSchedule(active_minutes=600.0),
    )
    assert diurnal.burned_area_ha == pytest.approx(continuous.burned_area_ha)
    assert diurnal.elapsed_min == pytest.approx(continuous.elapsed_min)
    assert diurnal.active_spread_min == pytest.approx(diurnal.elapsed_min)


def test_distinct_weather_on_consecutive_days_changes_the_result() -> None:
    """A diurnal run reaches the second day's weather; a horizon-limited run would not."""
    calm = constant_steps(3, wind_kmh=5.0)
    windy = tuple(
        WeatherStep(
            start_min=day * 1440.0,
            wind_kmh=5.0 if day == 0 else 45.0,
            wind_direction_deg=270.0,
            ffmc=90.0,
            bui=60.0,
            relative_humidity_percent=40.0,
        )
        for day in range(3)
    )
    grid = make_grid(rows=61, cols=61)
    schedule = DiurnalSchedule(active_minutes=600.0)
    calm_run = run_growth(grid, calm, max_time_min=2 * 1440.0, schedule=schedule, ignition=(30, 30))
    windy_run = run_growth(
        grid, windy, max_time_min=2 * 1440.0, schedule=schedule, ignition=(30, 30)
    )
    assert float(arrivals(calm_run).max()) > 1440.0
    assert not np.array_equal(calm_run.ignition_time_min, windy_run.ignition_time_min)
    calm_columns = np.nonzero(np.isfinite(calm_run.ignition_time_min).any(axis=0))[0].tolist()
    windy_columns = np.nonzero(np.isfinite(windy_run.ignition_time_min).any(axis=0))[0].tolist()
    assert max(windy_columns) > max(calm_columns)
    assert min(windy_columns) > min(calm_columns)


def test_no_arrival_lands_in_an_inactive_window() -> None:
    """Spread is suspended outside the window, so no cell ignites in the inactive hours."""
    result = run_growth(
        make_grid(),
        constant_steps(6),
        max_time_min=5 * 1440.0,
        schedule=DiurnalSchedule(active_minutes=600.0),
    )
    times = arrivals(result)
    minute_of_day = times - np.floor(times / 1440.0) * 1440.0
    assert float(times.max()) > 1440.0
    assert float((minute_of_day >= 600.0).sum()) == 0.0


def test_active_time_at_each_arrival_matches_the_continuous_run() -> None:
    """With constant weather the active-spread clock reproduces the continuous arrival times."""
    continuous = run_growth(make_grid(), constant_steps(4), max_time_min=5_000.0)
    schedule = DiurnalSchedule(active_minutes=600.0)
    diurnal = run_growth(make_grid(), constant_steps(9), max_time_min=12_000.0, schedule=schedule)
    continuous_times = np.where(
        np.isfinite(continuous.ignition_time_min), continuous.ignition_time_min, -1.0
    )
    diurnal_times = np.where(
        np.isfinite(diurnal.ignition_time_min), diurnal.ignition_time_min, -1.0
    )
    burned = continuous_times >= 0.0
    assert bool(burned.any())
    active = np.array(
        [accumulated_active_minutes(0.0, float(value), schedule) for value in diurnal_times[burned]]
    )
    assert np.allclose(active, continuous_times[burned], rtol=1e-9, atol=1e-6)


def test_a_traversal_that_straddles_the_window_boundary_resumes_next_window() -> None:
    """An edge needing more active time than the window has left finishes in the next window."""
    schedule = DiurnalSchedule(active_minutes=10.0, day_minutes=60.0)
    grid = make_grid(rows=1, cols=2)
    weather = constant_steps(1)
    continuous = run_growth(grid, weather, max_time_min=600.0, ignition=(0, 0))
    diurnal = run_growth(grid, weather, max_time_min=600.0, ignition=(0, 0), schedule=schedule)
    continuous_arrival = float(continuous.ignition_time_min[0, 1])
    diurnal_arrival = float(diurnal.ignition_time_min[0, 1])
    assert continuous_arrival > 10.0
    assert diurnal_arrival >= 60.0
    assert accumulated_active_minutes(0.0, diurnal_arrival, schedule) == pytest.approx(
        continuous_arrival
    )


def test_rain_stops_the_fire_in_elapsed_time() -> None:
    """Precipitation accumulates on the calendar clock, including during inactive hours."""
    dry = constant_steps(4)
    wet = tuple(
        WeatherStep(
            start_min=day * 1440.0,
            wind_kmh=20.0,
            wind_direction_deg=270.0,
            ffmc=90.0,
            bui=60.0,
            relative_humidity_percent=40.0,
            precipitation_mm=0.0 if day == 0 else 5.0,
        )
        for day in range(4)
    )
    schedule = DiurnalSchedule(active_minutes=600.0)
    dry_run = run_growth(
        make_grid(),
        dry,
        max_time_min=4 * 1440.0,
        schedule=schedule,
        fire_stopping_precipitation_mm=2.0,
    )
    wet_run = run_growth(
        make_grid(),
        wet,
        max_time_min=4 * 1440.0,
        schedule=schedule,
        fire_stopping_precipitation_mm=2.0,
    )
    assert wet_run.burned_area_ha < dry_run.burned_area_ha
    assert float(arrivals(wet_run).max()) <= 2 * 1440.0


def test_rain_termination_differs_from_rain_suspension() -> None:
    """A hard stop ends the fire; a pause resumes it at the next dry weather step."""
    steps = tuple(
        WeatherStep(
            start_min=day * 1440.0,
            wind_kmh=20.0,
            wind_direction_deg=270.0,
            ffmc=90.0,
            bui=60.0,
            relative_humidity_percent=40.0,
            precipitation_mm=5.0 if day == 1 else 0.0,
        )
        for day in range(5)
    )
    schedule = DiurnalSchedule(active_minutes=600.0)
    stopped = run_growth(
        make_grid(),
        steps,
        max_time_min=5 * 1440.0,
        schedule=schedule,
        fire_stopping_precipitation_mm=2.0,
    )
    paused = run_growth(
        make_grid(),
        steps,
        max_time_min=5 * 1440.0,
        schedule=schedule,
        fire_stopping_precipitation_mm=2.0,
        rain_pauses_spread=True,
    )
    assert float(arrivals(stopped).max()) <= 2 * 1440.0
    assert float(arrivals(paused).max()) > 2 * 1440.0
    assert paused.burned_area_ha > stopped.burned_area_ha


def test_elapsed_and_active_durations_are_reported_consistently() -> None:
    """The result reports both clocks and they agree with the schedule."""
    schedule = DiurnalSchedule(active_minutes=600.0)
    result = run_growth(make_grid(), constant_steps(7), max_time_min=6 * 1440.0, schedule=schedule)
    times = arrivals(result)
    assert result.elapsed_min == pytest.approx(float(times.max()))
    assert result.active_spread_min == pytest.approx(
        accumulated_active_minutes(0.0, result.elapsed_min, schedule)
    )
    assert result.active_spread_min is not None
    assert result.active_spread_min <= result.elapsed_min


def test_growth_stops_at_the_horizon() -> None:
    """No arrival exceeds the elapsed horizon, even when it ends inside an inactive window."""
    schedule = DiurnalSchedule(active_minutes=600.0)
    horizon = 2 * 1440.0 + 900.0
    result = run_growth(make_grid(), constant_steps(4), max_time_min=horizon, schedule=schedule)
    times = arrivals(result)
    minute_of_day = times - np.floor(times / 1440.0) * 1440.0
    assert float(times.max()) <= horizon
    assert float((minute_of_day >= 600.0).sum()) == 0.0


def test_first_day_boundary_respects_the_window_offset() -> None:
    """An ignition inside an inactive period waits for the first active window."""
    schedule = DiurnalSchedule(active_minutes=600.0, active_start_min=720.0)
    result = run_growth(
        make_grid(rows=1, cols=2),
        constant_steps(2),
        max_time_min=2 * 1440.0,
        schedule=schedule,
        ignition=(0, 0),
    )
    assert float(result.ignition_time_min[0, 0]) == 0.0
    assert float(result.ignition_time_min[0, 1]) >= 720.0


def test_invalid_schedules_and_missing_weather_are_rejected() -> None:
    """Invalid schedules and a schedule without weather steps raise."""
    with pytest.raises(FireFuelError):
        DiurnalSchedule(active_minutes=0.0)
    with pytest.raises(FireFuelError):
        DiurnalSchedule(active_minutes=2_000.0, day_minutes=1_440.0)
    with pytest.raises(FireFuelError):
        DiurnalSchedule(active_start_min=1_440.0)
    with pytest.raises(FireFuelError):
        GrowthConfig(ignition_cells=((0, 0),), diurnal=DiurnalSchedule())


def test_blocked_trailing_weather_leaves_cells_unburned() -> None:
    """A weather step that cannot carry fire ends the run without igniting further cells."""
    steps = (
        WeatherStep(
            start_min=0.0,
            wind_kmh=20.0,
            wind_direction_deg=270.0,
            ffmc=90.0,
            bui=60.0,
            relative_humidity_percent=40.0,
        ),
        WeatherStep(
            start_min=1440.0,
            wind_kmh=0.0,
            wind_direction_deg=270.0,
            ffmc=0.0,
            bui=0.0,
            relative_humidity_percent=100.0,
        ),
    )
    result = run_growth(
        make_grid(),
        steps,
        max_time_min=4 * 1440.0,
        schedule=DiurnalSchedule(active_minutes=600.0),
    )
    burned = int(np.isfinite(result.ignition_time_min).sum())
    assert 1 <= burned < 41 * 41
    assert math.isfinite(result.elapsed_min)


def test_runs_are_reproducible() -> None:
    """Two identical diurnal runs produce identical arrival times."""
    schedule = DiurnalSchedule(active_minutes=600.0)
    first = run_growth(make_grid(), constant_steps(4), max_time_min=3 * 1440.0, schedule=schedule)
    second = run_growth(make_grid(), constant_steps(4), max_time_min=3 * 1440.0, schedule=schedule)
    assert np.array_equal(first.ignition_time_min, second.ignition_time_min)
    assert first.burned_area_ha == second.burned_area_ha
    assert first.active_spread_min == second.active_spread_min

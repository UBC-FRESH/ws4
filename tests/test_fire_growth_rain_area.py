"""Tests for rain-consistent traversal and snapshot-independent final area.

Two defects in the archived growth behaviour are pinned here and fixed by opt-in configuration:

1. Rain is not consulted inside an edge traversal, so an edge can cross a hard-stop rain interval
   and the cells it schedules keep their arrival times. Those scheduled arrivals survive the hard
   stop and are counted in the burned area. ``rain_aware_traversal`` applies the precipitation rule
   inside the traversal, so a hard stop cannot be crossed and a pause suspends the traversal.
2. The final burned area comes from the last snapshot, which is the last multiple of
   ``snapshot_interval_min`` at or before the horizon, so the reported area depends on the snapshot
   interval. ``final_area_from_arrivals`` reports the area from the arrival field at the horizon.

Both default to the archived behaviour, so existing callers are unchanged.
"""

from __future__ import annotations

import numpy as np
import pytest
from ws4.fire.growth import (
    DiurnalSchedule,
    GrowthConfig,
    GrowthResult,
    SiteGrid,
    WeatherStep,
    grow_fire,
)

CELL_M = 250.0
RAIN_DAY = 1
RAIN_START = RAIN_DAY * 1440.0
RAIN_END = (RAIN_DAY + 1) * 1440.0
#: The rolling one-day window still holds the rain day until two days after it starts.
RESUME_START = (RAIN_DAY + 2) * 1440.0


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


def rain_steps(days: int = 4, rain_mm: float = 10.0) -> tuple[WeatherStep, ...]:
    """Return daily steps with heavy rain on one day.

    Parameters
    ----------
    days : int, optional
        Number of daily steps.
    rain_mm : float, optional
        Precipitation on the rain day.

    Returns
    -------
    tuple of WeatherStep
        The weather steps.
    """
    return tuple(
        WeatherStep(
            start_min=day * 1440.0,
            wind_kmh=20.0,
            wind_direction_deg=270.0,
            ffmc=90.0,
            bui=60.0,
            relative_humidity_percent=40.0,
            precipitation_mm=rain_mm if day == RAIN_DAY else 0.0,
        )
        for day in range(days)
    )


def dry_steps(days: int = 4) -> tuple[WeatherStep, ...]:
    """Return daily steps without precipitation.

    Parameters
    ----------
    days : int, optional
        Number of daily steps.

    Returns
    -------
    tuple of WeatherStep
        The weather steps.
    """
    return rain_steps(days=days, rain_mm=0.0)


def grow(
    weather: tuple[WeatherStep, ...],
    *,
    max_time_min: float = 4 * 1440.0,
    snapshot_interval_min: float = 240.0,
    rain_pauses_spread: bool = False,
    rain_aware_traversal: bool = False,
    final_area_from_arrivals: bool = False,
    diurnal: DiurnalSchedule | None = None,
) -> GrowthResult:
    """Grow a fire with the rain and area options under test.

    Parameters
    ----------
    weather : tuple of WeatherStep
        The weather steps.
    max_time_min : float, optional
        Elapsed calendar horizon in minutes.
    snapshot_interval_min : float, optional
        Snapshot interval in minutes.
    rain_pauses_spread : bool, optional
        Whether a rained-out front pauses instead of stopping.
    rain_aware_traversal : bool, optional
        Whether the precipitation rule applies inside edge traversal.
    final_area_from_arrivals : bool, optional
        Whether the final area comes from the arrival field.
    diurnal : DiurnalSchedule or None, optional
        The daily active window.

    Returns
    -------
    GrowthResult
        The growth result.
    """
    return grow_fire(
        make_grid(),
        GrowthConfig(
            ignition_cells=((20, 20),),
            max_time_min=max_time_min,
            snapshot_interval_min=snapshot_interval_min,
            weather_steps=weather,
            fire_stopping_precipitation_mm=2.0,
            fire_stopping_window_min=1440.0,
            rain_pauses_spread=rain_pauses_spread,
            rain_aware_traversal=rain_aware_traversal,
            final_area_from_arrivals=final_area_from_arrivals,
            diurnal=diurnal,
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


def test_archived_traversal_lets_scheduled_arrivals_survive_a_hard_stop() -> None:
    """Without the rain gate, an edge crosses the rain interval and its arrival survives."""
    result = grow(rain_steps(), rain_aware_traversal=False)
    assert float(arrivals(result).max()) > RAIN_START


def test_rain_aware_hard_stop_admits_no_arrival_into_the_rain_interval() -> None:
    """With the rain gate, no cell is scheduled at or after the start of the rain interval."""
    result = grow(rain_steps(), rain_aware_traversal=True)
    assert float(arrivals(result).max()) < RAIN_START


def test_rain_aware_hard_stop_removes_the_surviving_arrivals() -> None:
    """The rain gate removes the scheduled arrivals that the archived behaviour counts."""
    archived = grow(rain_steps(), rain_aware_traversal=False)
    gated = grow(rain_steps(), rain_aware_traversal=True)
    assert gated.burned_area_ha < archived.burned_area_ha
    assert int(np.isfinite(gated.ignition_time_min).sum()) < int(
        np.isfinite(archived.ignition_time_min).sum()
    )


def test_rain_aware_pause_keeps_arrivals_out_of_the_rain_interval() -> None:
    """A paused traversal waits out the rain and resumes at the next dry step."""
    result = grow(rain_steps(), rain_pauses_spread=True, rain_aware_traversal=True)
    times = arrivals(result)
    inside = int(((times >= RAIN_START) & (times < RAIN_END)).sum())
    assert inside == 0
    resumed = times[times >= RAIN_END]
    assert resumed.size > 0
    assert float(resumed.min()) >= RESUME_START


def test_diurnal_rain_aware_hard_stop_admits_no_arrival_into_the_rain_interval() -> None:
    """The rain gate also holds inside the diurnal traversal."""
    result = grow(
        rain_steps(),
        rain_aware_traversal=True,
        diurnal=DiurnalSchedule(active_minutes=600.0),
    )
    times = arrivals(result)
    assert float(times.max()) < RAIN_START
    minute_of_day = times - np.floor(times / 1440.0) * 1440.0
    assert float((minute_of_day >= 600.0).sum()) == 0.0


def test_final_area_is_independent_of_the_snapshot_interval() -> None:
    """The arrival-based area does not depend on the snapshot interval; the archived area does."""
    weather = dry_steps()
    archived = [
        grow(weather, max_time_min=1000.0, snapshot_interval_min=interval).burned_area_ha
        for interval in (240.0, 37.0)
    ]
    corrected = [
        grow(
            weather,
            max_time_min=1000.0,
            snapshot_interval_min=interval,
            final_area_from_arrivals=True,
        ).burned_area_ha
        for interval in (240.0, 37.0)
    ]
    assert archived[0] != archived[1]
    assert corrected[0] == corrected[1]


def test_final_area_from_arrivals_counts_every_arrival_up_to_the_horizon() -> None:
    """The arrival-based area equals the cells ignited at or before the horizon."""
    horizon = 1000.0
    result = grow(dry_steps(), max_time_min=horizon, final_area_from_arrivals=True)
    counted = int((result.ignition_time_min <= horizon + 1e-12).sum())
    assert result.burned_area_ha == pytest.approx(counted * (CELL_M * CELL_M / 10_000.0))


def test_defaults_preserve_the_archived_behaviour() -> None:
    """A default configuration reproduces the archived rain and snapshot behaviour."""
    weather = rain_steps()
    default = grow(weather)
    explicit = grow(weather, rain_aware_traversal=False, final_area_from_arrivals=False)
    assert default.burned_area_ha == explicit.burned_area_ha
    assert np.array_equal(default.ignition_time_min, explicit.ignition_time_min)
    assert float(arrivals(default).max()) > RAIN_START

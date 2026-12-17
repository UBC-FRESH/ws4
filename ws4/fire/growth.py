"""Spatially explicit fire growth on a site grid.

The growth engine turns the FBP surface and crown-fire behaviour into a perimeter. It uses a
minimum-travel-time / Huygens construction on a regular cell grid: a burning cell sends an
ignition wave to each neighbour with a directional rate of spread from an elliptical template.

The head rate of spread comes from the validated FBP surface and crown layer. The effective
wind speed folds the slope into the wind vector using the FBP slope adjustment. The first slice
is a homogeneous fuel grid with a burnable mask; heterogeneous fuel and the P144 event-log
bridge follow in later P156 tasks.
"""

from __future__ import annotations

import bisect
import heapq
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

import numpy as np

from .crown import fbp_crown_fire
from .fbp import (
    FBP_FUEL_TYPE_TABLE,
    _initial_surface_ros,
    canonical_fuel_type,
)
from .fuel import FireFuelError, _non_negative, _number, _probability
from .fwi import initial_spread_index
from .wind import WindNinjaGrid, wind_grid_at

if TYPE_CHECKING:
    from ws4.ecosystem.events import Event

#: The maximum number of snapshots a growth run will retain.
_DEFAULT_MAX_SNAPSHOTS: Final[int] = 10_000

#: The provenance identifier for the growth model and its fragment bridge.
GROWTH_MODEL_VERSION: Final[str] = "ws4.fire.growth.v1"


def _float_site_grid(
    value: np.ndarray | None,
    name: str,
    rows: int,
    cols: int,
    default: float,
) -> np.ndarray:
    """Return a validated float grid or a constant grid."""
    if value is None:
        return np.full((rows, cols), float(default), dtype=float)
    array = np.asarray(value, dtype=float)
    if array.shape != (rows, cols):
        raise FireFuelError(f"{name} must have shape (rows, cols)")
    if not bool(np.isfinite(array).all()):
        raise FireFuelError(f"{name} must be finite")
    return array.copy()


def _probability_grid(
    value: np.ndarray | None,
    name: str,
    rows: int,
    cols: int,
    default: float,
) -> np.ndarray:
    """Return a validated 0-100 percentage grid or a constant grid."""
    array = _float_site_grid(value, name, rows, cols, default)
    if bool((array < 0.0).any()) or bool((array > 100.0).any()):
        raise FireFuelError(f"{name} must be between 0 and 100")
    return array


@dataclass(frozen=True)
class EffectiveWind:
    """The wind vector after the FBP slope adjustment.

    Attributes
    ----------
    speed_kmh : float
        Effective wind speed in kilometres per hour.
    azimuth_deg : float
        The direction the fire spreads toward, clockwise from north.
    """

    speed_kmh: float
    azimuth_deg: float


@dataclass(frozen=True)
class SiteGrid:
    """A homogeneous fuel grid with one weather and slope condition.

    Parameters
    ----------
    fuel_type : str
        FBP fuel type.
    rows, cols : int
        Grid dimensions.
    cell_size_m : float
        Cell side length in metres.
    ffmc : float
        Fine Fuel Moisture Code.
    bui : float
        Buildup Index.
    wind_kmh : float
        Ten-metre wind speed.
    wind_direction_deg : float
        Direction the wind comes from, clockwise from north.
    slope_percent : float
        Ground slope in percent.
    aspect_deg : float
        Slope aspect, the direction the slope faces downslope, clockwise from north.
    foliar_moisture_percent : float or None, optional
        Foliar moisture content; None derives it from the site and day.
    latitude_deg, longitude_deg, elevation_m, julian_day : optional
        Site and day inputs for the derived foliar moisture.
    conifer_percent, dead_fir_percent, crown_closure_percent, grass_fuel_load_kg_m2 : optional
        FBP blend and grass parameters.
    burnable : numpy.ndarray or None, optional
        Boolean burnable mask; None makes every cell burnable.
    fuel_type_grid : numpy.ndarray or None, optional
        Per-cell canonical FBP fuel types. ``None`` cells are unburnable. When provided, the
        scalar ``fuel_type`` is only a fallback label for summaries.
    slope_percent_grid, aspect_deg_grid, elevation_m_grid : numpy.ndarray or None, optional
        Per-cell terrain. None uses the corresponding scalar field.
    conifer_percent_grid, dead_fir_percent_grid, crown_closure_percent_grid : optional
        Per-cell FBP blend parameters. None uses the scalar values.
    wind_direction_patch : numpy.ndarray or None, optional
        Per-cell wind-direction override in degrees, or NaN outside the patch.
    """

    fuel_type: str
    rows: int
    cols: int
    cell_size_m: float
    ffmc: float
    bui: float
    wind_kmh: float
    wind_direction_deg: float
    slope_percent: float
    aspect_deg: float
    foliar_moisture_percent: float | None = None
    latitude_deg: float = 55.0
    longitude_deg: float = -120.0
    elevation_m: float = 0.0
    julian_day: int = 180
    conifer_percent: float = 50.0
    dead_fir_percent: float = 35.0
    crown_closure_percent: float = 80.0
    grass_fuel_load_kg_m2: float = 0.35
    burnable: np.ndarray | None = None
    fuel_type_grid: np.ndarray | None = None
    slope_percent_grid: np.ndarray | None = None
    aspect_deg_grid: np.ndarray | None = None
    elevation_m_grid: np.ndarray | None = None
    conifer_percent_grid: np.ndarray | None = None
    dead_fir_percent_grid: np.ndarray | None = None
    crown_closure_percent_grid: np.ndarray | None = None
    wind_direction_patch: np.ndarray | None = None

    def __post_init__(self) -> None:
        """Validate the grid and canonicalize the burnable mask."""
        name = canonical_fuel_type(self.fuel_type)
        if isinstance(self.rows, bool) or not isinstance(self.rows, int) or self.rows <= 0:
            raise FireFuelError("rows must be a positive integer")
        if isinstance(self.cols, bool) or not isinstance(self.cols, int) or self.cols <= 0:
            raise FireFuelError("cols must be a positive integer")
        cell = _number(self.cell_size_m, "cell_size_m")
        if cell <= 0.0:
            raise FireFuelError("cell_size_m must be positive")
        code = _number(self.ffmc, "ffmc")
        if code < 0.0 or code > 101.0:
            raise FireFuelError("ffmc must be between 0 and 101")
        buildup = _non_negative(self.bui, "bui")
        wind = _non_negative(self.wind_kmh, "wind_kmh")
        wind_direction = _number(self.wind_direction_deg, "wind_direction_deg") % 360.0
        slope = _non_negative(self.slope_percent, "slope_percent")
        aspect = _number(self.aspect_deg, "aspect_deg") % 360.0
        fuel_grid: np.ndarray | None = None
        if self.fuel_type_grid is not None:
            raw = np.asarray(self.fuel_type_grid, dtype=object)
            if raw.shape != (self.rows, self.cols):
                raise FireFuelError("fuel_type_grid must have shape (rows, cols)")
            fuel_grid = np.empty((self.rows, self.cols), dtype=object)
            for row in range(self.rows):
                for col in range(self.cols):
                    value = raw[row, col]
                    fuel_grid[row, col] = None if value is None else canonical_fuel_type(str(value))
        if self.burnable is None:
            mask = (
                np.ones((self.rows, self.cols), dtype=bool)
                if fuel_grid is None
                else np.array(
                    [[value is not None for value in row] for row in fuel_grid], dtype=bool
                )
            )
        else:
            mask = np.asarray(self.burnable, dtype=bool)
            if mask.shape != (self.rows, self.cols):
                raise FireFuelError("burnable must have shape (rows, cols)")
            mask = mask.copy()
            if fuel_grid is not None:
                mask &= np.array(
                    [[value is not None for value in row] for row in fuel_grid], dtype=bool
                )
        slope_grid = _float_site_grid(
            self.slope_percent_grid, "slope_percent_grid", self.rows, self.cols, slope
        )
        if bool((slope_grid < 0.0).any()):
            raise FireFuelError("slope_percent_grid must be non-negative")
        aspect_grid = (
            _float_site_grid(self.aspect_deg_grid, "aspect_deg_grid", self.rows, self.cols, aspect)
            % 360.0
        )
        elevation_grid = _float_site_grid(
            self.elevation_m_grid,
            "elevation_m_grid",
            self.rows,
            self.cols,
            self.elevation_m,
        )
        conifer_grid = _probability_grid(
            self.conifer_percent_grid,
            "conifer_percent_grid",
            self.rows,
            self.cols,
            self.conifer_percent,
        )
        dead_fir_grid = _probability_grid(
            self.dead_fir_percent_grid,
            "dead_fir_percent_grid",
            self.rows,
            self.cols,
            self.dead_fir_percent,
        )
        closure_grid = _probability_grid(
            self.crown_closure_percent_grid,
            "crown_closure_percent_grid",
            self.rows,
            self.cols,
            self.crown_closure_percent,
        )
        wind_patch: np.ndarray | None = None
        if self.wind_direction_patch is not None:
            wind_patch = np.asarray(self.wind_direction_patch, dtype=float)
            if wind_patch.shape != (self.rows, self.cols):
                raise FireFuelError("wind_direction_patch must have shape (rows, cols)")
            wind_patch = wind_patch.copy()
        object.__setattr__(self, "fuel_type", name)
        object.__setattr__(self, "cell_size_m", cell)
        object.__setattr__(self, "ffmc", code)
        object.__setattr__(self, "bui", buildup)
        object.__setattr__(self, "wind_kmh", wind)
        object.__setattr__(self, "wind_direction_deg", wind_direction)
        object.__setattr__(self, "slope_percent", slope)
        object.__setattr__(self, "aspect_deg", aspect)
        object.__setattr__(self, "burnable", mask)
        object.__setattr__(self, "fuel_type_grid", fuel_grid)
        object.__setattr__(self, "slope_percent_grid", slope_grid)
        object.__setattr__(self, "aspect_deg_grid", aspect_grid)
        object.__setattr__(self, "elevation_m_grid", elevation_grid)
        object.__setattr__(self, "conifer_percent_grid", conifer_grid)
        object.__setattr__(self, "dead_fir_percent_grid", dead_fir_grid)
        object.__setattr__(self, "crown_closure_percent_grid", closure_grid)
        object.__setattr__(self, "wind_direction_patch", wind_patch)

    @property
    def cell_area_ha(self) -> float:
        """Return the area of one cell in hectares.

        Returns
        -------
        float
            ``cell_size_m² / 10000``.
        """
        return self.cell_size_m**2 / 10_000.0


@dataclass(frozen=True)
class SpottingConfig:
    """Optional seeded spotting model for time-dependent growth.

    This is a screening model, not a validated operational spotting forecast. A burning cell
    emits a spot with a per-hour probability; the spot lands downwind at a bounded distance and
    starts a new ignition one minute later. Every spot is recorded with its source, target, time,
    and distance.

    Parameters
    ----------
    probability_per_cell_per_hour : float, optional
        Emission probability per active cell per hour (default 0.0005).
    min_distance_m, max_distance_m : float, optional
        Landing-distance bounds (default 50 and 500 m).
    interval_min : float, optional
        Sampling interval in minutes (default 60).
    downwind_spread_deg : float, optional
        Uniform angular jitter around the downwind direction (default 30 degrees).
    seed : int, optional
        Deterministic sampling seed (default 0).
    basis : str, optional
        Stable model-assumption label.
    """

    probability_per_cell_per_hour: float = 0.0005
    min_distance_m: float = 50.0
    max_distance_m: float = 500.0
    interval_min: float = 60.0
    downwind_spread_deg: float = 30.0
    seed: int = 0
    basis: str = "screening-ballistic-v1"

    def __post_init__(self) -> None:
        """Validate the spotting configuration."""
        probability = _probability(
            self.probability_per_cell_per_hour, "probability_per_cell_per_hour"
        )
        if probability < 0.0:
            raise FireFuelError("probability_per_cell_per_hour must be non-negative")
        low = _non_negative(self.min_distance_m, "min_distance_m")
        high = _non_negative(self.max_distance_m, "max_distance_m")
        if high < low:
            raise FireFuelError("max_distance_m must be at least min_distance_m")
        if _non_negative(self.interval_min, "interval_min") <= 0.0:
            raise FireFuelError("interval_min must be positive")
        if _non_negative(self.downwind_spread_deg, "downwind_spread_deg") > 180.0:
            raise FireFuelError("downwind_spread_deg must be at most 180")
        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise FireFuelError("seed must be an integer")
        if not self.basis:
            raise FireFuelError("basis must be non-empty")

    def to_dict(self) -> dict[str, object]:
        """Return the spotting configuration as a JSON-serializable mapping.

        Returns
        -------
        dict
            Parameters and assumption label.
        """
        return {
            "probability_per_cell_per_hour": self.probability_per_cell_per_hour,
            "min_distance_m": self.min_distance_m,
            "max_distance_m": self.max_distance_m,
            "interval_min": self.interval_min,
            "downwind_spread_deg": self.downwind_spread_deg,
            "seed": self.seed,
            "basis": self.basis,
        }


@dataclass(frozen=True)
class SpotIgnition:
    """One spot-fire ignition.

    Parameters
    ----------
    source_row, source_col : int
        Burning source cell.
    target_row, target_col : int
        Landing cell.
    time_min : float
        Spot ignition time in minutes.
    distance_m : float
        Transport distance in metres.
    """

    source_row: int
    source_col: int
    target_row: int
    target_col: int
    time_min: float
    distance_m: float

    def to_dict(self) -> dict[str, int | float]:
        """Return the spot ignition as a JSON-serializable mapping.

        Returns
        -------
        dict
            Source, target, time, and distance.
        """
        return {
            "source_row": self.source_row,
            "source_col": self.source_col,
            "target_row": self.target_row,
            "target_col": self.target_col,
            "time_min": self.time_min,
            "distance_m": self.distance_m,
        }


@dataclass(frozen=True)
class BurningConditions:
    """Restrict growth to weather steps that meet the documented burning conditions.

    The thresholds are exclusive, matching the sample scenario wording: an ISI must be
    greater than ``isi_gt``, wind greater than ``wind_gt_kmh``, and relative humidity
    greater than or less than the configured bound. At least one threshold must be set.

    Parameters
    ----------
    isi_gt : float or None, optional
        Minimum exclusive Initial Spread Index.
    wind_gt_kmh : float or None, optional
        Minimum exclusive ten-metre wind speed in km/h.
    relative_humidity_gt_percent : float or None, optional
        Minimum exclusive relative humidity in percent.
    relative_humidity_lt_percent : float or None, optional
        Maximum exclusive relative humidity in percent.
    source : str, optional
        Provenance label for the threshold set.

    Raises
    ------
    FireFuelError
        If no threshold is set, a threshold is negative, or a humidity bound is outside
        [0, 100] or inverted.
    """

    isi_gt: float | None = None
    wind_gt_kmh: float | None = None
    relative_humidity_gt_percent: float | None = None
    relative_humidity_lt_percent: float | None = None
    source: str = ""

    def __post_init__(self) -> None:
        """Validate the threshold set."""
        values = (
            self.isi_gt,
            self.wind_gt_kmh,
            self.relative_humidity_gt_percent,
            self.relative_humidity_lt_percent,
        )
        if all(value is None for value in values):
            raise FireFuelError("at least one burning-condition threshold is required")
        for value, name in (
            (self.isi_gt, "isi_gt"),
            (self.wind_gt_kmh, "wind_gt_kmh"),
        ):
            if value is not None and _non_negative(value, name) < 0.0:
                raise FireFuelError(f"{name} must be non-negative")
        for value, name in (
            (self.relative_humidity_gt_percent, "relative_humidity_gt_percent"),
            (self.relative_humidity_lt_percent, "relative_humidity_lt_percent"),
        ):
            if value is not None and not 0.0 <= _number(value, name) <= 100.0:
                raise FireFuelError(f"{name} must be between 0 and 100")
        if (
            self.relative_humidity_gt_percent is not None
            and self.relative_humidity_lt_percent is not None
            and self.relative_humidity_gt_percent >= self.relative_humidity_lt_percent
        ):
            raise FireFuelError(
                "relative_humidity_gt_percent must be less than relative_humidity_lt_percent"
            )

    def allows(
        self,
        *,
        isi: float,
        wind_kmh: float,
        relative_humidity_percent: float,
    ) -> bool:
        """Return whether a weather step meets every configured threshold.

        Parameters
        ----------
        isi : float
            Initial Spread Index for the step.
        wind_kmh : float
            Ten-metre wind speed for the step.
        relative_humidity_percent : float
            Relative humidity for the step.

        Returns
        -------
        bool
            True when every configured threshold is met.
        """
        if self.isi_gt is not None and not isi > self.isi_gt:
            return False
        if self.wind_gt_kmh is not None and not wind_kmh > self.wind_gt_kmh:
            return False
        if (
            self.relative_humidity_gt_percent is not None
            and not relative_humidity_percent > self.relative_humidity_gt_percent
        ):
            return False
        return not (
            self.relative_humidity_lt_percent is not None
            and relative_humidity_percent >= self.relative_humidity_lt_percent
        )

    def to_dict(self) -> dict[str, object]:
        """Return the threshold set as a JSON-serializable mapping.

        Returns
        -------
        dict
            Configured thresholds and their provenance label.
        """
        return {
            "isi_gt": self.isi_gt,
            "wind_gt_kmh": self.wind_gt_kmh,
            "relative_humidity_gt_percent": self.relative_humidity_gt_percent,
            "relative_humidity_lt_percent": self.relative_humidity_lt_percent,
            "source": self.source,
        }


@dataclass(frozen=True)
class WeatherStep:
    """One piecewise-constant weather interval for time-dependent growth.

    Parameters
    ----------
    start_min : float
        Interval start in minutes from ignition.
    wind_kmh : float
        Ten-metre wind speed.
    wind_direction_deg : float
        Direction the wind comes from, clockwise from north.
    ffmc, bui : float or None, optional
        Moisture codes for this interval. None uses the site-grid values.
    relative_humidity_percent : float or None, optional
        Relative humidity in percent, required when burning conditions are enabled.
    precipitation_mm : float, optional
        Precipitation during the interval in millimetres (default 0).
    """

    start_min: float
    wind_kmh: float
    wind_direction_deg: float
    ffmc: float | None = None
    bui: float | None = None
    relative_humidity_percent: float | None = None
    precipitation_mm: float = 0.0

    def __post_init__(self) -> None:
        """Validate the weather step."""
        if _non_negative(self.start_min, "start_min") < 0.0:
            raise FireFuelError("start_min must be non-negative")
        _non_negative(self.wind_kmh, "wind_kmh")
        _number(self.wind_direction_deg, "wind_direction_deg")
        if self.ffmc is not None and not 0.0 <= _number(self.ffmc, "ffmc") <= 101.0:
            raise FireFuelError("ffmc must be between 0 and 101")
        if self.bui is not None:
            _non_negative(self.bui, "bui")
        if self.relative_humidity_percent is not None and not (
            0.0 <= _number(self.relative_humidity_percent, "relative_humidity_percent") <= 100.0
        ):
            raise FireFuelError("relative_humidity_percent must be between 0 and 100")
        _non_negative(self.precipitation_mm, "precipitation_mm")


@dataclass(frozen=True)
class DiurnalSchedule:
    """A daily active-spread window expressed in elapsed calendar time.

    The growth engine's master clock is elapsed calendar time: weather steps, arrival times,
    precipitation accumulation and wetness all use it. A diurnal schedule suspends spread outside
    a repeating daily window without changing that clock, so a run can cover a calendar period
    while spreading for only part of each day.

    Parameters
    ----------
    active_minutes : float, optional
        Spread minutes available in each day (default 600, a ten-hour burning period).
    day_minutes : float, optional
        Length of one day cycle in elapsed minutes (default 1440).
    active_start_min : float, optional
        Offset inside the day cycle at which the active window opens (default 0).

    Raises
    ------
    FireFuelError
        If any value is non-positive, the window exceeds the day, or the offset lies outside
        the day cycle.
    """

    active_minutes: float = 600.0
    day_minutes: float = 1440.0
    active_start_min: float = 0.0

    def __post_init__(self) -> None:
        """Validate the schedule."""
        if _number(self.day_minutes, "day_minutes") <= 0.0:
            raise FireFuelError("day_minutes must be positive")
        if _number(self.active_minutes, "active_minutes") <= 0.0:
            raise FireFuelError("active_minutes must be positive")
        if self.active_minutes > self.day_minutes:
            raise FireFuelError("active_minutes must not exceed day_minutes")
        if not 0.0 <= _number(self.active_start_min, "active_start_min") < self.day_minutes:
            raise FireFuelError("active_start_min must lie inside the day cycle")


def _active_window(time_min: float, schedule: DiurnalSchedule) -> tuple[bool, float]:
    """Return whether spread is active at a time and when that state next changes.

    Parameters
    ----------
    time_min : float
        Elapsed time in minutes.
    schedule : DiurnalSchedule
        The daily active-spread window.

    Returns
    -------
    tuple
        ``(active, next_change_min)`` where ``next_change_min`` is the elapsed time at which the
        current active or inactive state ends.
    """
    offset = (time_min - schedule.active_start_min) % schedule.day_minutes
    if offset < schedule.active_minutes:
        return True, time_min + (schedule.active_minutes - offset)
    return False, time_min + (schedule.day_minutes - offset)


def accumulated_active_minutes(
    start_min: float, end_min: float, schedule: DiurnalSchedule
) -> float:
    """Return the active-spread minutes between two elapsed times.

    Parameters
    ----------
    start_min : float
        Elapsed start time in minutes.
    end_min : float
        Elapsed end time in minutes.
    schedule : DiurnalSchedule
        The daily active-spread window.

    Returns
    -------
    float
        Minutes inside the active window between the two times; zero when the interval is empty.
    """
    if end_min <= start_min:
        return 0.0
    total = 0.0
    time_min = start_min
    while time_min < end_min:
        active, change_min = _active_window(time_min, schedule)
        segment_end = min(change_min, end_min)
        if active:
            total += segment_end - time_min
        time_min = segment_end
    return total


@dataclass(frozen=True)
class GrowthConfig:
    """The ignition and snapshot configuration of a growth run.

    Parameters
    ----------
    ignition_cells : tuple of (int, int)
        Ignition cells as ``(row, col)``.
    max_time_min : float, optional
        The maximum simulated time in elapsed calendar minutes (default 240). Arrival times,
        weather steps, precipitation accumulation and wetness all use this clock.
    max_burned_area_ha : float or None, optional
        Stop adding cells once the burned area reaches this cap. None preserves free growth.
    snapshot_interval_min : float, optional
        The snapshot interval in minutes (default 30).
    allow_diagonal : bool, optional
        Use the eight-neighbourhood (default True); False uses four neighbours.
    neighbor_radius : int, optional
        Primitive-direction radius in [1, 3]. One is the eight-neighbourhood, two is the
        sixteen-direction ring, and three is the twenty-four-direction ring (default 2).
    weather_steps : tuple of WeatherStep or None, optional
        Piecewise-constant weather. None uses one constant state from the site grid.
    wind_patch_end_min : float or None, optional
        Stop applying the site-grid wind-direction patch after this time.
    burning_conditions : BurningConditions or None, optional
        Weather-step thresholds. They require ``weather_steps`` with relative humidity.
    containment_start_min : numpy.ndarray or None, optional
        Per-cell closure time in minutes. A target cell with an arrival at or after its
        closure time does not ignite. Default None preserves free-burn behaviour.
    wet_until_min : numpy.ndarray or None, optional
        Per-cell wet-until time in minutes. A target cell with an arrival at or before its
        wet-until time does not ignite. Default None preserves free-burn behaviour.
    wet_depth_mm : numpy.ndarray or None, optional
        Initial per-cell water depth in millimetres. Requires ``wet_start_min`` and
        ``wet_decay_min`` and suppresses ignition while depth is at or above
        ``wet_required_mm``.
    wet_start_min : float, optional
        Time of the depth field in minutes (default 0).
    wet_decay_min : float, optional
        Linear decay duration of the depth field (default 60).
    wet_interval_min : float or None, optional
        Perfect re-wetting interval for the depth field. None means no re-wetting.
    wet_required_mm : float, optional
        Suppression threshold for the depth field (default 0.75).
    fire_stopping_precipitation_mm : float or None, optional
        Accumulated precipitation threshold for a hard stop. Default None preserves free burn.
    fire_stopping_window_min : float, optional
        Rolling accumulation window in minutes (default 7200, five days).
    rain_pauses_spread : bool, optional
        Treat the precipitation threshold as a pause instead of a permanent stop: a rained-out
        front waits for the next weather step whose rolling window is below the threshold and then
        continues. Default False preserves the hard stop.
    wind_grids : dict of int to WindNinjaGrid or None, optional
        Spatial wind inputs keyed by domain-average direction. They require
        ``weather_steps`` and select the nearest direction grid for each step.
    wind_multiplier : float, optional
        Multiplier on the ten-metre wind before the FBP surface/crown layer (default 1).
    head_ros_multiplier : float, optional
        Multiplier on the final head rate of spread before growth (default 1).
    spotting : SpottingConfig or None, optional
        Optional seeded spotting model. It requires ``weather_steps``.
    diurnal : DiurnalSchedule or None, optional
        Daily active-spread window. None preserves continuous spread. It requires
        ``weather_steps``, and it suspends spread outside the window without changing the
        elapsed calendar clock.
    rain_aware_traversal : bool, optional
        Apply the precipitation rule inside edge traversal. A hard stop cannot be crossed, so an
        edge that meets one never completes; a pause suspends the traversal and resumes it at the
        next weather step whose rolling window is below the threshold. Default False preserves the
        archived behaviour, in which rain is checked only when a cell is popped and when a paused
        arrival is shifted, so an edge can cross a rain interval.
    final_area_from_arrivals : bool, optional
        Report the final burned area and perimeter from the arrival field at the horizon instead of
        from the last snapshot. Default False preserves the archived behaviour, which truncates the
        final area at the last snapshot time and therefore depends on ``snapshot_interval_min``.
    """

    ignition_cells: tuple[tuple[int, int], ...]
    max_time_min: float = 240.0
    max_burned_area_ha: float | None = None
    snapshot_interval_min: float = 30.0
    allow_diagonal: bool = True
    neighbor_radius: int = 2
    weather_steps: tuple[WeatherStep, ...] | None = None
    wind_patch_end_min: float | None = None
    burning_conditions: BurningConditions | None = None
    containment_start_min: np.ndarray | None = None
    wet_until_min: np.ndarray | None = None
    wet_depth_mm: np.ndarray | None = None
    wet_start_min: float = 0.0
    wet_decay_min: float = 60.0
    wet_interval_min: float | None = None
    wet_required_mm: float = 0.75
    fire_stopping_precipitation_mm: float | None = None
    fire_stopping_window_min: float = 7200.0
    rain_pauses_spread: bool = False
    wind_grids: dict[int, WindNinjaGrid] | None = None
    wind_multiplier: float = 1.0
    head_ros_multiplier: float = 1.0
    spotting: SpottingConfig | None = None
    diurnal: DiurnalSchedule | None = None
    rain_aware_traversal: bool = False
    final_area_from_arrivals: bool = False

    def __post_init__(self) -> None:
        """Validate the growth configuration."""
        if not self.ignition_cells:
            raise FireFuelError("at least one ignition cell is required")
        for cell in self.ignition_cells:
            if len(cell) != 2:
                raise FireFuelError("ignition cells must be (row, col) pairs")
        if _non_negative(self.max_time_min, "max_time_min") <= 0.0:
            raise FireFuelError("max_time_min must be positive")
        if self.max_burned_area_ha is not None and (
            _non_negative(self.max_burned_area_ha, "max_burned_area_ha") <= 0.0
        ):
            raise FireFuelError("max_burned_area_ha must be positive")
        if _non_negative(self.snapshot_interval_min, "snapshot_interval_min") <= 0.0:
            raise FireFuelError("snapshot_interval_min must be positive")
        if isinstance(self.neighbor_radius, bool) or not isinstance(self.neighbor_radius, int):
            raise FireFuelError("neighbor_radius must be an integer")
        if self.neighbor_radius < 1 or self.neighbor_radius > 3:
            raise FireFuelError("neighbor_radius must be between 1 and 3")
        if self.weather_steps is not None:
            if not self.weather_steps:
                raise FireFuelError("weather_steps must not be empty")
            previous = -1.0
            for step in self.weather_steps:
                if not isinstance(step, WeatherStep):
                    raise FireFuelError("weather_steps must contain WeatherStep values")
                if step.start_min <= previous:
                    raise FireFuelError("weather_steps must be ordered by start_min")
                previous = step.start_min
            if self.weather_steps[0].start_min != 0.0:
                raise FireFuelError("the first weather step must start at 0")
        if self.burning_conditions is not None:
            if not isinstance(self.burning_conditions, BurningConditions):
                raise FireFuelError("burning_conditions must be a BurningConditions value")
            if self.weather_steps is None:
                raise FireFuelError("burning_conditions require weather_steps")
            if any(step.relative_humidity_percent is None for step in self.weather_steps):
                raise FireFuelError(
                    "burning_conditions require relative_humidity_percent on every weather step"
                )
        if _non_negative(self.wind_multiplier, "wind_multiplier") <= 0.0:
            raise FireFuelError("wind_multiplier must be positive")
        if _non_negative(self.head_ros_multiplier, "head_ros_multiplier") <= 0.0:
            raise FireFuelError("head_ros_multiplier must be positive")
        if self.diurnal is not None:
            if not isinstance(self.diurnal, DiurnalSchedule):
                raise FireFuelError("diurnal must be a DiurnalSchedule value")
            if self.weather_steps is None:
                raise FireFuelError("diurnal scheduling requires weather_steps")
        if (
            self.fire_stopping_precipitation_mm is not None
            and self.fire_stopping_precipitation_mm <= 0.0
        ):
            raise FireFuelError("fire_stopping_precipitation_mm must be positive")
        if self.fire_stopping_window_min <= 0.0:
            raise FireFuelError("fire_stopping_window_min must be positive")
        if self.wet_decay_min <= 0.0:
            raise FireFuelError("wet_decay_min must be positive")
        if self.wet_interval_min is not None and self.wet_interval_min <= 0.0:
            raise FireFuelError("wet_interval_min must be positive")
        if self.wet_required_mm <= 0.0:
            raise FireFuelError("wet_required_mm must be positive")
        if self.spotting is not None:
            if not isinstance(self.spotting, SpottingConfig):
                raise FireFuelError("spotting must be a SpottingConfig value")
            if self.weather_steps is None:
                raise FireFuelError("spotting requires weather_steps")
        if self.wind_grids is not None:
            if not self.wind_grids:
                raise FireFuelError("wind_grids must not be empty")
            if self.weather_steps is None:
                raise FireFuelError("wind_grids require weather_steps")
            if any(not isinstance(key, int) for key in self.wind_grids):
                raise FireFuelError("wind_grids keys must be integer directions")
            if any(not isinstance(value, WindNinjaGrid) for value in self.wind_grids.values()):
                raise FireFuelError("wind_grids values must be WindNinjaGrid objects")
        if (
            self.wind_patch_end_min is not None
            and _non_negative(self.wind_patch_end_min, "wind_patch_end_min") <= 0.0
        ):
            raise FireFuelError("wind_patch_end_min must be positive")


@dataclass(frozen=True)
class GrowthSnapshot:
    """The burned area and perimeter at one time.

    Attributes
    ----------
    time_min : float
        Simulation time in minutes.
    burned_cells : int
        Number of burned cells.
    area_ha : float
        Burned area in hectares.
    perimeter_m : float
        Exposed burned-cell edge length in metres.
    """

    time_min: float
    burned_cells: int
    area_ha: float
    perimeter_m: float

    def to_dict(self) -> dict[str, float]:
        """Return the snapshot as a JSON-serializable mapping.

        Returns
        -------
        dict
            Time, cell count, area, and perimeter.
        """
        return {
            "time_min": self.time_min,
            "burned_cells": float(self.burned_cells),
            "area_ha": self.area_ha,
            "perimeter_m": self.perimeter_m,
        }


@dataclass(frozen=True)
class FragmentIgnition:
    """The earliest growth-front arrival in one dataset fragment.

    Attributes
    ----------
    fragment_id : int
        The positive dataset fragment id.
    ignition_time_min : float
        The earliest cell ignition time in minutes.
    area_ha : float
        The burned area inside the fragment in hectares.
    burned_cells : int
        The number of burned cells inside the fragment.
    """

    fragment_id: int
    ignition_time_min: float
    area_ha: float
    burned_cells: int

    def to_dict(self) -> dict[str, float]:
        """Return the ignition as a JSON-serializable mapping.

        Returns
        -------
        dict
            Fragment id, ignition time, area, and cell count.
        """
        return {
            "fragment_id": float(self.fragment_id),
            "ignition_time_min": self.ignition_time_min,
            "area_ha": self.area_ha,
            "burned_cells": float(self.burned_cells),
        }


@dataclass(frozen=True)
class FragmentSupport:
    """Area-weighted fragment memberships over a raster grid.

    A cell can belong to more than one dataset fragment. This is the support representation
    for block inventories whose smallest blocks do not fill a raster cell.

    Attributes
    ----------
    rows : int
        Number of raster rows.
    cols : int
        Number of raster columns.
    cell_index : numpy.ndarray
        One-dimensional flattened cell index for each membership.
    fragment_id : numpy.ndarray
        Positive fragment id for each membership.
    weight : numpy.ndarray
        Share of the cell area assigned to each membership.
    """

    rows: int
    cols: int
    cell_index: np.ndarray
    fragment_id: np.ndarray
    weight: np.ndarray

    def __post_init__(self) -> None:
        """Validate and canonicalize the membership arrays."""
        if isinstance(self.rows, bool) or not isinstance(self.rows, int) or self.rows <= 0:
            raise FireFuelError("support rows must be a positive integer")
        if isinstance(self.cols, bool) or not isinstance(self.cols, int) or self.cols <= 0:
            raise FireFuelError("support cols must be a positive integer")
        cells = np.asarray(self.cell_index)
        fragments = np.asarray(self.fragment_id)
        weights = np.asarray(self.weight, dtype=float)
        if cells.ndim != 1 or fragments.ndim != 1 or weights.ndim != 1:
            raise FireFuelError("support arrays must be one-dimensional")
        if not (len(cells) == len(fragments) == len(weights)):
            raise FireFuelError("support arrays must have the same length")
        if not np.issubdtype(cells.dtype, np.integer):
            raise FireFuelError("support cell_index must be an integer array")
        if not np.issubdtype(fragments.dtype, np.integer):
            raise FireFuelError("support fragment_id must be an integer array")
        if bool((cells < 0).any()) or bool((cells >= self.rows * self.cols).any()):
            raise FireFuelError("support cell_index is outside the grid")
        if bool((fragments <= 0).any()):
            raise FireFuelError("support fragment ids must be positive")
        if not bool(np.isfinite(weights).all()) or bool((weights <= 0.0).any()):
            raise FireFuelError("support weights must be finite and positive")
        object.__setattr__(self, "cell_index", cells.astype(np.int64, copy=True))
        object.__setattr__(self, "fragment_id", fragments.astype(np.int64, copy=True))
        object.__setattr__(self, "weight", weights.copy())


@dataclass(frozen=True)
class GrowthResult:
    """The output of one growth run.

    Attributes
    ----------
    grid : SiteGrid
        The site grid.
    config : GrowthConfig
        The growth configuration.
    ignition_time_min : numpy.ndarray
        Ignition time per cell; infinity for unburned cells.
    snapshots : tuple of GrowthSnapshot
        Area and perimeter snapshots.
    burned_area_ha : float
        Final burned area.
    perimeter_m : float
        Final perimeter.
    effective_wind : EffectiveWind
        The slope-adjusted wind.
    head_ros_m_min : float
        The representative head rate of spread used by the ellipse.
    length_to_breadth : float
        The representative ellipse length-to-breadth ratio.
    head_ros_grid : numpy.ndarray or None, optional
        Per-cell head rate of spread for a heterogeneous grid.
    length_to_breadth_grid : numpy.ndarray or None, optional
        Per-cell length-to-breadth ratio for a heterogeneous grid.
    spread_azimuth_deg_grid : numpy.ndarray or None, optional
        Per-cell spread azimuth for a heterogeneous grid.
    spot_ignitions : tuple of SpotIgnition, optional
        Spot ignitions, when spotting is enabled.
    elapsed_min : float, optional
        Elapsed calendar time of the last arrival, in minutes.
    active_spread_min : float or None, optional
        Active-spread minutes accumulated up to ``elapsed_min`` when a diurnal schedule is used;
        None for continuous spread, where it equals ``elapsed_min``.
    """

    grid: SiteGrid
    config: GrowthConfig
    ignition_time_min: np.ndarray
    snapshots: tuple[GrowthSnapshot, ...]
    burned_area_ha: float
    perimeter_m: float
    effective_wind: EffectiveWind
    head_ros_m_min: float
    length_to_breadth: float
    head_ros_grid: np.ndarray | None = None
    length_to_breadth_grid: np.ndarray | None = None
    spread_azimuth_deg_grid: np.ndarray | None = None
    spot_ignitions: tuple[SpotIgnition, ...] = ()
    elapsed_min: float = 0.0
    active_spread_min: float | None = None

    def summary(self) -> dict[str, object]:
        """Return a stable summary of the growth run.

        Returns
        -------
        dict
            The fuel type, effective wind, ellipse, final area and perimeter, and snapshots.
        """
        return {
            "fuel_type": (
                "heterogeneous" if self.grid.fuel_type_grid is not None else self.grid.fuel_type
            ),
            "effective_wind_kmh": self.effective_wind.speed_kmh,
            "spread_azimuth_deg": self.effective_wind.azimuth_deg,
            "head_ros_m_min": self.head_ros_m_min,
            "length_to_breadth": self.length_to_breadth,
            "weather_mode": (
                "time_dependent" if self.config.weather_steps is not None else "constant"
            ),
            "weather_steps": len(self.config.weather_steps or ()),
            "wind_multiplier": self.config.wind_multiplier,
            "head_ros_multiplier": self.config.head_ros_multiplier,
            "burning_conditions": (
                None
                if self.config.burning_conditions is None
                else self.config.burning_conditions.to_dict()
            ),
            "wind_grids": (
                None
                if self.config.wind_grids is None
                else {
                    "directions": sorted(self.config.wind_grids),
                    "method": next(iter(self.config.wind_grids.values())).method,
                    "source": next(iter(self.config.wind_grids.values())).source,
                }
            ),
            "spotting": (None if self.config.spotting is None else self.config.spotting.to_dict()),
            "spot_ignitions": [item.to_dict() for item in self.spot_ignitions],
            "burned_area_ha": self.burned_area_ha,
            "perimeter_m": self.perimeter_m,
            "snapshots": [snapshot.to_dict() for snapshot in self.snapshots],
        }


def _invert_basic_isi(fuel_type: str, rate_of_spread: float) -> float:
    """Invert a simple FBP RSI relation to an ISI."""
    fuel = FBP_FUEL_TYPE_TABLE[fuel_type]
    if fuel.a <= 0.0 or fuel.b <= 0.0 or fuel.c <= 0.0:
        raise FireFuelError(f"fuel type {fuel_type!r} has no invertible RSI relation")
    value = 1.0 - (rate_of_spread / fuel.a) ** (1.0 / fuel.c)
    if value >= 0.01:
        return math.log(value) / (-fuel.b)
    return math.log(0.01) / (-fuel.b)


def _invert_o1_isi(fuel_type: str, rate_of_spread: float, crown_closure_percent: float) -> float:
    """Invert the O1 RSI relation."""
    fuel = FBP_FUEL_TYPE_TABLE[fuel_type]
    cf = (
        0.005 * (math.exp(0.061 * crown_closure_percent) - 1.0)
        if crown_closure_percent < 58.8
        else 0.176 + 0.02 * (crown_closure_percent - 58.8)
    )
    value = 1.0 - (rate_of_spread / (cf * fuel.a)) ** (1.0 / fuel.c)
    if value >= 0.01:
        return math.log(value) / (-fuel.b)
    return math.log(0.01) / (-fuel.b)


def effective_wind(
    fuel_type: str,
    ffmc: float,
    bui: float,
    wind_kmh: float,
    wind_direction_deg: float,
    slope_percent: float,
    aspect_deg: float,
    *,
    conifer_percent: float = 50.0,
    dead_fir_percent: float = 35.0,
    crown_closure_percent: float = 80.0,
) -> EffectiveWind:
    """Fold slope into the wind vector using the FBP slope adjustment.

    Parameters
    ----------
    fuel_type : str
        FBP fuel type.
    ffmc : float
        Fine Fuel Moisture Code.
    bui : float
        Buildup Index.
    wind_kmh : float
        Ten-metre wind speed.
    wind_direction_deg : float
        Direction the wind comes from.
    slope_percent : float
        Ground slope in percent.
    aspect_deg : float
        Slope aspect.
    conifer_percent, dead_fir_percent, crown_closure_percent : optional
        FBP blend and grass parameters.

    Returns
    -------
    EffectiveWind
        The effective wind speed and the spread azimuth.

    Raises
    ------
    FireFuelError
        If an input is invalid or a C6 slope adjustment is requested.
    """
    name = canonical_fuel_type(fuel_type)
    code = _number(ffmc, "ffmc")
    if code < 0.0 or code > 101.0:
        raise FireFuelError("ffmc must be between 0 and 101")
    _non_negative(bui, "bui")
    wind = _non_negative(wind_kmh, "wind_kmh")
    wind_direction = _number(wind_direction_deg, "wind_direction_deg") % 360.0
    slope = _non_negative(slope_percent, "slope_percent")
    aspect = _number(aspect_deg, "aspect_deg") % 360.0
    conifer = _probability(conifer_percent / 100.0, "conifer_percent") * 100.0
    dead_fir = _probability(dead_fir_percent / 100.0, "dead_fir_percent") * 100.0
    closure = _probability(crown_closure_percent / 100.0, "crown_closure_percent") * 100.0
    if slope <= 0.0:
        return EffectiveWind(wind, (wind_direction + 180.0) % 360.0)
    if name == "C6":
        raise FireFuelError("C6 slope adjustment is not implemented; use flat ground")
    slope_factor = 10.0 if slope >= 70.0 else math.exp(3.533 * (slope / 100.0) ** 1.2)
    isz = initial_spread_index(code, 0.0, fbp=True)
    if name in {"M1", "M2"}:
        rsz_c2 = _initial_surface_ros(
            "C2",
            isz,
            conifer_percent=conifer,
            dead_fir_percent=dead_fir,
            crown_closure_percent=closure,
        )
        rsz_d1 = _initial_surface_ros(
            "D1",
            isz,
            conifer_percent=conifer,
            dead_fir_percent=dead_fir,
            crown_closure_percent=closure,
        )
        isf_c2 = _invert_basic_isi("C2", rsz_c2 * slope_factor)
        isf_d1 = _invert_basic_isi("D1", rsz_d1 * slope_factor)
        isf = conifer / 100.0 * isf_c2 + (1.0 - conifer / 100.0) * isf_d1
    elif name in {"M3", "M4"}:
        rsz_base = _initial_surface_ros(
            name,
            isz,
            conifer_percent=conifer,
            dead_fir_percent=100.0,
            crown_closure_percent=closure,
        )
        rsz_d1 = _initial_surface_ros(
            "D1",
            isz,
            conifer_percent=conifer,
            dead_fir_percent=dead_fir,
            crown_closure_percent=closure,
        )
        isf_base = _invert_basic_isi(name, rsz_base * slope_factor)
        isf_d1 = _invert_basic_isi("D1", rsz_d1 * slope_factor)
        isf = dead_fir / 100.0 * isf_base + (1.0 - dead_fir / 100.0) * isf_d1
    elif name in {"O1A", "O1B"}:
        rsz = _initial_surface_ros(
            name,
            isz,
            conifer_percent=conifer,
            dead_fir_percent=dead_fir,
            crown_closure_percent=closure,
        )
        isf = _invert_o1_isi(name, rsz * slope_factor, closure)
    else:
        rsz = _initial_surface_ros(
            name,
            isz,
            conifer_percent=conifer,
            dead_fir_percent=dead_fir,
            crown_closure_percent=closure,
        )
        isf = _invert_basic_isi(name, rsz * slope_factor)
    fm = 147.2772 * (101.0 - code) / (59.5 + code)
    f_fuel = 91.9 * math.exp(-0.1386 * fm) * (1.0 + (fm**5.31) / 49_300_000.0)
    ratio = isf / (0.208 * f_fuel)
    if ratio <= 0.0:
        raise FireFuelError("slope adjustment produced a non-positive effective wind")
    wse = (1.0 / 0.05039) * math.log(ratio)
    if wse > 40.0 and isf < 0.999 * 2.496 * f_fuel:
        inner = 1.0 - isf / (2.496 * f_fuel)
        wse = 112.45 if inner <= 0.0 else 28.0 - (1.0 / 0.0818) * math.log(inner)
    elif wse > 40.0:
        wse = 112.45
    wind_azimuth = math.radians((wind_direction + 180.0) % 360.0)
    slope_azimuth = math.radians((aspect + 180.0) % 360.0)
    wx = wind * math.sin(wind_azimuth) + wse * math.sin(slope_azimuth)
    wy = wind * math.cos(wind_azimuth) + wse * math.cos(slope_azimuth)
    speed = math.hypot(wx, wy)
    if speed <= 0.0:
        return EffectiveWind(0.0, 0.0)
    azimuth = math.degrees(math.acos(max(-1.0, min(1.0, wy / speed))))
    if wx < 0.0:
        azimuth = 360.0 - azimuth
    return EffectiveWind(speed, azimuth % 360.0)


def length_to_breadth(fuel_type: str, effective_wind_kmh: float) -> float:
    """Return the FBP fire ellipse length-to-breadth ratio.

    Parameters
    ----------
    fuel_type : str
        FBP fuel type.
    effective_wind_kmh : float
        Effective wind speed.

    Returns
    -------
    float
        The length-to-breadth ratio.
    """
    name = canonical_fuel_type(fuel_type)
    wind = _non_negative(effective_wind_kmh, "effective_wind_kmh")
    if name in {"O1A", "O1B"}:
        return 1.1 * wind**0.464 if wind >= 1.0 else 1.0
    return float(1.0 + 8.729 * (1.0 - math.exp(-0.03 * wind)) ** 2.155)


def _direction_ros(head_ros: float, length_breadth: float, angle_rad: float) -> float:
    """Return the elliptical ROS in a direction relative to the head."""
    if length_breadth <= 1.0:
        return head_ros
    eccentricity = (length_breadth**2 - 1.0) / (length_breadth**2 + 1.0)
    denominator = 1.0 - eccentricity * math.cos(angle_rad)
    if denominator <= 0.0:
        return 0.0
    return float(head_ros * (1.0 - eccentricity) / denominator)


def directional_ros(head_ros_m_min: float, length_breadth: float, angle_deg: float) -> float:
    """Return the elliptical rate of spread in a direction relative to the head.

    Parameters
    ----------
    head_ros_m_min : float
        Head-fire rate of spread.
    length_breadth : float
        Fire ellipse length-to-breadth ratio.
    angle_deg : float
        Direction relative to the head, in degrees.

    Returns
    -------
    float
        Directional rate of spread in metres per minute.
    """
    return _direction_ros(head_ros_m_min, length_breadth, math.radians(angle_deg))


def _target_is_open(
    closure: np.ndarray | None,
    row: int,
    col: int,
    arrival_min: float,
) -> bool:
    """Return whether a target cell is still open at its arrival time."""
    if closure is None:
        return True
    return not bool(arrival_min >= float(closure[row, col]))


def _target_is_wet(
    wet_until: np.ndarray | None,
    row: int,
    col: int,
    arrival_min: float,
) -> bool:
    """Return whether a target is still wet at its arrival time."""
    if wet_until is None:
        return False
    return bool(arrival_min <= float(wet_until[row, col]))


def _line_is_wet(
    wet_until: np.ndarray | None,
    row: int,
    col: int,
    drow: int,
    dcol: int,
    arrival_min: float,
) -> bool:
    """Return whether any intermediate cell is still wet at arrival."""
    if wet_until is None:
        return False
    steps = max(abs(drow), abs(dcol))
    for step in range(1, steps + 1):
        check_row = row + round(drow * step / steps)
        check_col = col + round(dcol * step / steps)
        if arrival_min <= float(wet_until[check_row, check_col]):
            return True
    return False


def _wet_depth_at(
    depth: np.ndarray | None,
    start_min: float,
    decay_min: float,
    interval_min: float | None,
    required_mm: float,
    row: int,
    col: int,
    time_min: float,
) -> bool:
    """Return whether a cell is wet enough at a given time."""
    if depth is None:
        return False
    age = time_min - start_min
    if age < 0.0:
        return False
    if interval_min is not None:
        age = age % interval_min
    if age > decay_min:
        return False
    value = float(depth[row, col]) * max(0.0, 1.0 - age / decay_min)
    return value >= required_mm


def _line_has_wet_depth(
    depth: np.ndarray | None,
    start_min: float,
    decay_min: float,
    interval_min: float | None,
    required_mm: float,
    row: int,
    col: int,
    drow: int,
    dcol: int,
    arrival_min: float,
) -> bool:
    """Return whether any intermediate cell is wet enough at arrival."""
    if depth is None:
        return False
    steps = max(abs(drow), abs(dcol))
    for step in range(1, steps + 1):
        check_row = row + round(drow * step / steps)
        check_col = col + round(dcol * step / steps)
        if _wet_depth_at(
            depth,
            start_min,
            decay_min,
            interval_min,
            required_mm,
            check_row,
            check_col,
            arrival_min,
        ):
            return True
    return False


def _line_is_open(
    closure: np.ndarray | None,
    row: int,
    col: int,
    drow: int,
    dcol: int,
    arrival_min: float,
) -> bool:
    """Return whether every cell between a source and a target is still open."""
    if closure is None:
        return True
    steps = max(abs(drow), abs(dcol))
    for step in range(1, steps + 1):
        check_row = row + round(drow * step / steps)
        check_col = col + round(dcol * step / steps)
        if arrival_min >= float(closure[check_row, check_col]):
            return False
    return True


def _line_is_burnable(burnable: np.ndarray, row: int, col: int, drow: int, dcol: int) -> bool:
    """Return whether every cell between a source and a target is burnable."""
    steps = max(abs(drow), abs(dcol))
    for step in range(1, steps):
        middle_row = row + round(drow * step / steps)
        middle_col = col + round(dcol * step / steps)
        if not bool(burnable[middle_row, middle_col]):
            return False
    return True


def _neighbor_offsets(allow_diagonal: bool, radius: int) -> list[tuple[int, int]]:
    """Return the primitive neighbour offsets for the growth update."""
    if not allow_diagonal:
        return [(0, 1), (0, -1), (1, 0), (-1, 0)]
    offsets: list[tuple[int, int]] = []
    for drow in range(-radius, radius + 1):
        for dcol in range(-radius, radius + 1):
            if drow == 0 and dcol == 0:
                continue
            if math.gcd(abs(drow), abs(dcol)) != 1:
                continue
            offsets.append((drow, dcol))
    return offsets


def slope_aspect_from_elevation(
    elevation_m: np.ndarray,
    cell_size_m: float,
    *,
    nodata: float | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Derive slope percent and downslope aspect from a north-first elevation grid.

    Parameters
    ----------
    elevation_m : numpy.ndarray
        Elevation in metres. Row zero is the north edge, following the ESRI ASCII grid
        convention used by the observed-fire fixture.
    cell_size_m : float
        Cell side length in metres.
    nodata : float or None, optional
        No-data value. No-data cells are filled with the valid-cell mean before the gradient.

    Returns
    -------
    tuple of numpy.ndarray
        Slope percent in ``[0, 70]`` and downslope aspect in degrees clockwise from north.

    Raises
    ------
    FireFuelError
        If the grid is invalid or has no valid elevation cells.
    """
    elevation = np.asarray(elevation_m, dtype=float)
    if elevation.ndim != 2:
        raise FireFuelError("elevation_m must be two-dimensional")
    cell = _number(cell_size_m, "cell_size_m")
    if cell <= 0.0:
        raise FireFuelError("cell_size_m must be positive")
    valid = np.isfinite(elevation)
    if nodata is not None:
        valid &= elevation != float(nodata)
    if not bool(valid.any()):
        raise FireFuelError("elevation grid has no valid cells")
    filled = elevation.copy()
    filled[~valid] = float(np.mean(elevation[valid]))
    row_gradient, col_gradient = np.gradient(filled, cell)
    north_gradient = -row_gradient
    slope = np.minimum(100.0 * np.hypot(col_gradient, north_gradient), 70.0)
    aspect = np.degrees(np.arctan2(-col_gradient, -north_gradient)) % 360.0
    aspect = np.where(slope > 1e-9, aspect, 0.0)
    slope[~valid] = 0.0
    aspect[~valid] = 0.0
    return slope, aspect


def _cell_behaviour(
    grid: SiteGrid,
    row: int,
    col: int,
    ffmc: float,
    bui: float,
    wind_kmh: float,
    wind_direction_deg: float,
    *,
    wind_multiplier: float = 1.0,
    head_ros_multiplier: float = 1.0,
) -> tuple[float, float, EffectiveWind] | None:
    """Return local head ROS, length-to-breadth, and wind for one cell."""
    fuel = grid.fuel_type if grid.fuel_type_grid is None else grid.fuel_type_grid[row, col]
    if fuel is None:
        return None
    slope = float(np.asarray(grid.slope_percent_grid)[row, col])
    aspect = float(np.asarray(grid.aspect_deg_grid)[row, col])
    elevation = float(np.asarray(grid.elevation_m_grid)[row, col])
    conifer = float(np.asarray(grid.conifer_percent_grid)[row, col])
    dead_fir = float(np.asarray(grid.dead_fir_percent_grid)[row, col])
    closure = float(np.asarray(grid.crown_closure_percent_grid)[row, col])
    wind = effective_wind(
        fuel,
        ffmc,
        bui,
        wind_kmh * wind_multiplier,
        wind_direction_deg,
        slope,
        aspect,
        conifer_percent=conifer,
        dead_fir_percent=dead_fir,
        crown_closure_percent=closure,
    )
    crown = fbp_crown_fire(
        fuel,
        ffmc,
        bui,
        wind.speed_kmh,
        foliar_moisture_percent=grid.foliar_moisture_percent,
        latitude_deg=grid.latitude_deg,
        longitude_deg=grid.longitude_deg,
        elevation_m=elevation,
        julian_day=grid.julian_day,
        conifer_percent=conifer,
        dead_fir_percent=dead_fir,
        crown_closure_percent=closure,
        grass_fuel_load_kg_m2=grid.grass_fuel_load_kg_m2,
    )
    return (
        crown.rate_of_spread_m_min * head_ros_multiplier,
        length_to_breadth(fuel, wind.speed_kmh),
        wind,
    )


def _local_behaviour(
    grid: SiteGrid,
    *,
    wind_multiplier: float = 1.0,
    head_ros_multiplier: float = 1.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, EffectiveWind]:
    """Return per-cell head ROS, length-to-breadth, and spread azimuth."""
    rows, cols = grid.rows, grid.cols
    burnable = np.asarray(grid.burnable, dtype=bool)
    head_grid = np.zeros((rows, cols), dtype=float)
    lb_grid = np.ones((rows, cols), dtype=float)
    azimuth_grid = np.zeros((rows, cols), dtype=float)
    representative: EffectiveWind | None = None
    cache: dict[tuple[int, int], tuple[float, float, EffectiveWind]] = {}
    for row, col in zip(*np.where(burnable), strict=True):
        key = (row, col)
        cached = cache.get(key)
        if cached is None:
            wind_direction = grid.wind_direction_deg
            if grid.wind_direction_patch is not None:
                patch = float(grid.wind_direction_patch[row, col])
                if np.isfinite(patch):
                    wind_direction = patch
            value = _cell_behaviour(
                grid,
                int(row),
                int(col),
                grid.ffmc,
                grid.bui,
                grid.wind_kmh,
                wind_direction,
                wind_multiplier=wind_multiplier,
                head_ros_multiplier=head_ros_multiplier,
            )
            if value is None:
                continue
            cached = value
            cache[key] = cached
        head_grid[row, col], lb_grid[row, col], wind_value = cached
        azimuth_grid[row, col] = wind_value.azimuth_deg
        if representative is None:
            representative = wind_value
    if representative is None:
        raise FireFuelError("grid has no burnable fuel cells")
    return head_grid, lb_grid, azimuth_grid, representative


def _rain_gate(
    time_min: float,
    rain_stopped: Callable[[float], bool] | None,
    rain_resume_time: Callable[[float], float | None] | None,
    rain_pauses_spread: bool,
) -> float | None:
    """Return the time to continue from when rain blocks spread, or infinity for a hard stop.

    Parameters
    ----------
    time_min : float
        Elapsed time at which the traversal is about to spread.
    rain_stopped : callable or None
        Rolling-window precipitation test; None disables the gate.
    rain_resume_time : callable or None
        First later weather step whose rolling window is below the threshold.
    rain_pauses_spread : bool
        Whether a rained-out front pauses instead of stopping.

    Returns
    -------
    float or None
        ``None`` when spread may continue; a resume time when a pause applies; infinity when a
        hard stop ends the traversal.
    """
    if rain_stopped is None or not rain_stopped(time_min):
        return None
    if not rain_pauses_spread:
        return math.inf
    resumed = rain_resume_time(time_min) if rain_resume_time is not None else None
    return math.inf if resumed is None else float(resumed)


def _dynamic_arrival(
    behaviour: Callable[[int, int, int], tuple[float, float, EffectiveWind] | None],
    steps: tuple[WeatherStep, ...],
    starts: list[float],
    row: int,
    col: int,
    distance: float,
    direction: float,
    start_time: float,
    step_index: int,
    *,
    rain_stopped: Callable[[float], bool] | None = None,
    rain_resume_time: Callable[[float], float | None] | None = None,
    rain_pauses_spread: bool = False,
) -> float:
    """Return the first arrival time along an edge with piecewise-constant weather.

    The rain hooks are keyword-only and default to ``None``, which reproduces the archived
    behaviour exactly: rain is not consulted inside the traversal.
    """
    time = start_time
    remaining = distance
    index = step_index
    while index < len(steps):
        gate = _rain_gate(time, rain_stopped, rain_resume_time, rain_pauses_spread)
        if gate is not None:
            if not math.isfinite(gate):
                return math.inf
            time = gate
            index = max(0, bisect.bisect_right(starts, time) - 1)
            continue
        value = behaviour(row, col, index)
        if value is None:
            return math.inf
        head, ratio, wind = value
        step_end = starts[index + 1] if index + 1 < len(starts) else math.inf
        if head <= 0.0:
            time = step_end
            index += 1
            continue
        relative = math.radians(direction - wind.azimuth_deg)
        ros = _direction_ros(head, ratio, relative)
        if ros <= 0.0:
            time = step_end
            index += 1
            continue
        available = step_end - time
        if available <= 1e-9:
            index += 1
            continue
        needed = remaining / ros
        if needed <= available:
            arrival = time + needed
            gate = _rain_gate(arrival, rain_stopped, rain_resume_time, rain_pauses_spread)
            if gate is None:
                return arrival
            return gate if math.isfinite(gate) else math.inf
        remaining -= ros * available
        time = step_end
        index += 1
    return math.inf


def _diurnal_arrival(
    behaviour: Callable[[int, int, int], tuple[float, float, EffectiveWind] | None],
    steps: tuple[WeatherStep, ...],
    starts: list[float],
    row: int,
    col: int,
    distance: float,
    direction: float,
    start_time: float,
    schedule: DiurnalSchedule,
    horizon_min: float,
    *,
    rain_stopped: Callable[[float], bool] | None = None,
    rain_resume_time: Callable[[float], float | None] | None = None,
    rain_pauses_spread: bool = False,
) -> float:
    """Return the first arrival along an edge when spread is suspended outside a daily window.

    The traversal integrates the same piecewise-constant weather as :func:`_dynamic_arrival`, but
    it advances only inside the schedule's active window. Inactive time is skipped, so the
    returned arrival is an elapsed calendar time that always falls inside an active window.

    Parameters
    ----------
    behaviour : callable
        Per-cell, per-step behaviour lookup returning head rate, length-to-breadth and wind.
    steps : tuple of WeatherStep
        The weather steps, ordered by start time.
    starts : list of float
        Weather step start times in elapsed minutes.
    row, col : int
        Source cell.
    distance : float
        Edge length in metres.
    direction : float
        Edge direction in degrees.
    start_time : float
        Elapsed time at which the traversal starts.
    schedule : DiurnalSchedule
        The daily active-spread window.
    horizon_min : float
        Elapsed simulation horizon. The traversal stops at the horizon so that a slow rate of
        spread inside an unbounded final weather step cannot iterate windows without bound.

    Returns
    -------
    float
        Elapsed arrival time, or infinity when the edge never completes inside the horizon.
    """
    time = start_time
    remaining = distance
    while True:
        if time >= horizon_min:
            return math.inf
        gate = _rain_gate(time, rain_stopped, rain_resume_time, rain_pauses_spread)
        if gate is not None:
            if not math.isfinite(gate):
                return math.inf
            time = gate
            continue
        index = bisect.bisect_right(starts, time) - 1
        if index >= len(steps):
            return math.inf
        step_end = starts[index + 1] if index + 1 < len(starts) else math.inf
        active, change_min = _active_window(time, schedule)
        if not active:
            time = change_min
            continue
        segment_end = min(step_end, change_min)
        value = behaviour(row, col, index)
        if value is None:
            return math.inf
        head, ratio, wind = value
        relative = math.radians(direction - wind.azimuth_deg)
        ros = _direction_ros(head, ratio, relative) if head > 0.0 else 0.0
        available = segment_end - time
        if ros <= 0.0 or available <= 1e-9:
            if not math.isfinite(step_end) or segment_end <= time:
                return math.inf
            time = segment_end
            continue
        needed = remaining / ros
        if needed <= available:
            arrival = time + needed
            gate = _rain_gate(arrival, rain_stopped, rain_resume_time, rain_pauses_spread)
            if gate is None:
                return arrival
            return gate if math.isfinite(gate) else math.inf
        remaining -= ros * available
        time = segment_end


def _grow_fire_time_dependent(grid: SiteGrid, config: GrowthConfig) -> GrowthResult:
    """Grow a fire with piecewise-constant weather."""
    steps = config.weather_steps
    if steps is None:
        raise FireFuelError("time-dependent growth needs weather_steps")
    burnable = np.asarray(grid.burnable, dtype=bool)
    summary_head, summary_lb, _summary_az, representative = _local_behaviour(
        grid,
        wind_multiplier=config.wind_multiplier,
        head_ros_multiplier=config.head_ros_multiplier,
    )
    active = burnable & (summary_head > 0.0)
    if not bool(active.any()):
        raise FireFuelError("grid has no burnable fuel cells with a positive rate of spread")
    cache: dict[tuple[int, int, int], tuple[float, float, EffectiveWind] | None] = {}

    def behaviour(row: int, col: int, index: int) -> tuple[float, float, EffectiveWind] | None:
        key = (row, col, index)
        if key in cache:
            return cache[key]
        step = steps[index]
        if config.burning_conditions is not None:
            humidity = step.relative_humidity_percent
            if humidity is None:
                raise FireFuelError(
                    "burning_conditions require relative_humidity_percent on every weather step"
                )
            isi = initial_spread_index(
                grid.ffmc if step.ffmc is None else step.ffmc,
                step.wind_kmh,
                fbp=True,
            )
            if not config.burning_conditions.allows(
                isi=isi,
                wind_kmh=step.wind_kmh,
                relative_humidity_percent=humidity,
            ):
                blocked = (
                    0.0,
                    1.0,
                    EffectiveWind(step.wind_kmh, step.wind_direction_deg),
                )
                cache[key] = blocked
                return blocked
        wind_kmh = step.wind_kmh
        wind_direction = step.wind_direction_deg
        if config.wind_grids is not None:
            wind_kmh, wind_direction = wind_grid_at(
                config.wind_grids,
                row=row,
                col=col,
                direction_deg=step.wind_direction_deg,
            )
        patch_active = (
            config.wind_patch_end_min is None or step.start_min < config.wind_patch_end_min
        )
        if patch_active and grid.wind_direction_patch is not None:
            patch = float(grid.wind_direction_patch[row, col])
            if np.isfinite(patch):
                wind_direction = patch
        value = _cell_behaviour(
            grid,
            row,
            col,
            grid.ffmc if step.ffmc is None else step.ffmc,
            grid.bui if step.bui is None else step.bui,
            wind_kmh,
            wind_direction,
            wind_multiplier=config.wind_multiplier,
            head_ros_multiplier=config.head_ros_multiplier,
        )
        cache[key] = value
        return value

    starts = [step.start_min for step in steps]
    rain_values = [step.precipitation_mm for step in steps]
    rain_cumulative = np.concatenate(([0.0], np.cumsum(rain_values)))

    def rain_stopped(time_min: float) -> bool:
        threshold = config.fire_stopping_precipitation_mm
        if threshold is None:
            return False
        end = bisect.bisect_right(starts, time_min)
        begin = bisect.bisect_left(starts, time_min - config.fire_stopping_window_min)
        return float(rain_cumulative[end] - rain_cumulative[begin]) >= threshold

    def rain_resume_time(time_min: float) -> float | None:
        """Return the first later weather step whose rolling window is below the threshold."""
        threshold = config.fire_stopping_precipitation_mm
        if threshold is None:
            return None
        for index in range(bisect.bisect_right(starts, time_min), len(starts)):
            candidate = starts[index]
            end = bisect.bisect_right(starts, candidate)
            begin = bisect.bisect_left(starts, candidate - config.fire_stopping_window_min)
            if float(rain_cumulative[end] - rain_cumulative[begin]) < threshold:
                return float(candidate)
        return None

    def legacy_arrival(
        row: int, col: int, distance: float, direction: float, time: float, step_index: int
    ) -> float:
        """Return the continuous-weather arrival, rain-gated when configured.

        Parameters
        ----------
        row, col : int
            Source cell.
        distance : float
            Edge length in metres.
        direction : float
            Edge direction in degrees.
        time : float
            Elapsed start time.
        step_index : int
            Weather step index at the start time.

        Returns
        -------
        float
            Elapsed arrival time, or infinity when the edge never completes.
        """
        if config.rain_aware_traversal:
            return _dynamic_arrival(
                behaviour,
                steps,
                starts,
                row,
                col,
                distance,
                direction,
                time,
                step_index,
                rain_stopped=rain_stopped,
                rain_resume_time=rain_resume_time,
                rain_pauses_spread=config.rain_pauses_spread,
            )
        return _dynamic_arrival(
            behaviour, steps, starts, row, col, distance, direction, time, step_index
        )

    def scheduled_arrival(
        row: int, col: int, distance: float, direction: float, time: float
    ) -> float:
        """Return the diurnal arrival, rain-gated when configured.

        Parameters
        ----------
        row, col : int
            Source cell.
        distance : float
            Edge length in metres.
        direction : float
            Edge direction in degrees.
        time : float
            Elapsed start time.

        Returns
        -------
        float
            Elapsed arrival time, or infinity when the edge never completes.
        """
        schedule = config.diurnal
        if schedule is None:
            raise FireFuelError("scheduled_arrival requires a diurnal schedule")
        if config.rain_aware_traversal:
            return _diurnal_arrival(
                behaviour,
                steps,
                starts,
                row,
                col,
                distance,
                direction,
                time,
                schedule,
                config.max_time_min,
                rain_stopped=rain_stopped,
                rain_resume_time=rain_resume_time,
                rain_pauses_spread=config.rain_pauses_spread,
            )
        return _diurnal_arrival(
            behaviour,
            steps,
            starts,
            row,
            col,
            distance,
            direction,
            time,
            schedule,
            config.max_time_min,
        )

    spotting = config.spotting
    rng = np.random.default_rng(spotting.seed) if spotting is not None else None
    spot_ignitions: list[SpotIgnition] = []
    next_spot_min = spotting.interval_min if spotting is not None else math.inf
    ignition = np.full((grid.rows, grid.cols), np.inf, dtype=float)
    queue: list[tuple[float, int, int]] = []
    for row, col in config.ignition_cells:
        ignition[row, col] = 0.0
        heapq.heappush(queue, (0.0, row, col))
    max_cells = (
        None
        if config.max_burned_area_ha is None
        else max(1, math.ceil(config.max_burned_area_ha / grid.cell_area_ha))
    )
    ignited_cells = len(set(config.ignition_cells))
    offsets = _neighbor_offsets(config.allow_diagonal, config.neighbor_radius)
    while queue:
        time, row, col = heapq.heappop(queue)
        if time > config.max_time_min:
            break
        if max_cells is not None and ignited_cells >= max_cells:
            break
        if time > ignition[row, col] + 1e-12:
            continue
        if rain_stopped(time) and not config.rain_pauses_spread:
            break
        if spotting is not None and rng is not None:
            while time + 1e-9 >= next_spot_min:
                active = (
                    burnable
                    & (ignition <= time + 1e-12)
                    & (ignition > time - spotting.interval_min - 1e-12)
                )
                sources = np.argwhere(active)
                if len(sources):
                    probability = (
                        spotting.probability_per_cell_per_hour * spotting.interval_min / 60.0
                    )
                    chosen = rng.random(len(sources)) < probability
                    for source in sources[chosen]:
                        distance = float(
                            rng.uniform(spotting.min_distance_m, spotting.max_distance_m)
                        )
                        angle = math.radians(
                            (
                                grid.wind_direction_deg
                                + 180.0
                                + rng.uniform(
                                    -spotting.downwind_spread_deg,
                                    spotting.downwind_spread_deg,
                                )
                            )
                            % 360.0
                        )
                        target_row = round(
                            float(source[0]) - math.cos(angle) * distance / grid.cell_size_m
                        )
                        target_col = round(
                            float(source[1]) + math.sin(angle) * distance / grid.cell_size_m
                        )
                        if not (0 <= target_row < grid.rows and 0 <= target_col < grid.cols):
                            continue
                        if not bool(burnable[target_row, target_col]):
                            continue
                        if target_row == int(source[0]) and target_col == int(source[1]):
                            continue
                        arrival = time + 1.0
                        if arrival > config.max_time_min:
                            continue
                        if arrival >= ignition[target_row, target_col] - 1e-12:
                            continue
                        ignition[target_row, target_col] = arrival
                        heapq.heappush(queue, (arrival, target_row, target_col))
                        spot_ignitions.append(
                            SpotIgnition(
                                source_row=int(source[0]),
                                source_col=int(source[1]),
                                target_row=target_row,
                                target_col=target_col,
                                time_min=arrival,
                                distance_m=distance,
                            )
                        )
                next_spot_min += spotting.interval_min
        step_index = max(0, bisect.bisect_right(starts, time) - 1)
        for drow, dcol in offsets:
            if max_cells is not None and ignited_cells >= max_cells:
                break
            nrow = row + drow
            ncol = col + dcol
            if nrow < 0 or nrow >= grid.rows or ncol < 0 or ncol >= grid.cols:
                continue
            if not bool(burnable[nrow, ncol]):
                continue
            if not _line_is_burnable(burnable, row, col, drow, dcol):
                continue
            distance = grid.cell_size_m * math.hypot(drow, dcol)
            direction = math.degrees(math.atan2(dcol, -drow)) % 360.0
            if config.diurnal is None:
                arrival = legacy_arrival(row, col, distance, direction, time, step_index)
            else:
                arrival = scheduled_arrival(row, col, distance, direction, time)
            if config.rain_pauses_spread and rain_stopped(arrival):
                shifted = rain_resume_time(arrival)
                if shifted is None:
                    continue
                arrival = shifted
            if (
                math.isfinite(arrival)
                and arrival <= config.max_time_min
                and arrival < ignition[nrow, ncol] - 1e-12
                and _target_is_open(config.containment_start_min, nrow, ncol, arrival)
                and _line_is_open(config.containment_start_min, row, col, drow, dcol, arrival)
                and not _target_is_wet(config.wet_until_min, nrow, ncol, arrival)
                and not _line_is_wet(config.wet_until_min, row, col, drow, dcol, arrival)
                and not _wet_depth_at(
                    config.wet_depth_mm,
                    config.wet_start_min,
                    config.wet_decay_min,
                    config.wet_interval_min,
                    config.wet_required_mm,
                    nrow,
                    ncol,
                    arrival,
                )
                and not _line_has_wet_depth(
                    config.wet_depth_mm,
                    config.wet_start_min,
                    config.wet_decay_min,
                    config.wet_interval_min,
                    config.wet_required_mm,
                    row,
                    col,
                    drow,
                    dcol,
                    arrival,
                )
            ):
                if not math.isfinite(ignition[nrow, ncol]):
                    ignited_cells += 1
                ignition[nrow, ncol] = arrival
                heapq.heappush(queue, (arrival, nrow, ncol))
    snapshots: list[GrowthSnapshot] = []
    time_value = 0.0
    while time_value <= config.max_time_min + 1e-9:
        burned = ignition <= time_value + 1e-12
        area, perimeter = _area_and_perimeter(burned, grid)
        snapshots.append(
            GrowthSnapshot(
                time_min=time_value,
                burned_cells=int(burned.sum()),
                area_ha=area,
                perimeter_m=perimeter,
            )
        )
        time_value += config.snapshot_interval_min
    if config.final_area_from_arrivals:
        burned_final = ignition <= config.max_time_min + 1e-12
        area_final, perimeter_final = _area_and_perimeter(burned_final, grid)
        final = GrowthSnapshot(
            time_min=config.max_time_min,
            burned_cells=int(burned_final.sum()),
            area_ha=area_final,
            perimeter_m=perimeter_final,
        )
    else:
        final = snapshots[-1] if snapshots else GrowthSnapshot(0.0, 0, 0.0, 0.0)
    arrivals = ignition[np.isfinite(ignition)]
    elapsed_min = float(arrivals.max()) if arrivals.size else 0.0
    active_spread_min = (
        accumulated_active_minutes(0.0, elapsed_min, config.diurnal)
        if config.diurnal is not None
        else None
    )
    return GrowthResult(
        grid=grid,
        config=config,
        ignition_time_min=ignition,
        snapshots=tuple(snapshots),
        burned_area_ha=final.area_ha,
        perimeter_m=final.perimeter_m,
        effective_wind=representative,
        head_ros_m_min=float(np.mean(summary_head[active])),
        length_to_breadth=float(np.mean(summary_lb[active])),
        head_ros_grid=summary_head,
        length_to_breadth_grid=summary_lb,
        spread_azimuth_deg_grid=_summary_az,
        spot_ignitions=tuple(spot_ignitions),
        elapsed_min=elapsed_min,
        active_spread_min=active_spread_min,
    )


def grow_fire(grid: SiteGrid, config: GrowthConfig) -> GrowthResult:
    """Grow a fire on a homogeneous site grid.

    Parameters
    ----------
    grid : SiteGrid
        The site grid.
    config : GrowthConfig
        The ignition and snapshot configuration.

    Returns
    -------
    GrowthResult
        Ignition times, snapshots, area, perimeter, and the ellipse parameters.

    Raises
    ------
    FireFuelError
        If an ignition cell is outside the grid or unburnable, or the grid has no burnable
        cells.
    """
    if not isinstance(grid, SiteGrid):
        raise FireFuelError("grid must be a SiteGrid")
    if not isinstance(config, GrowthConfig):
        raise FireFuelError("config must be a GrowthConfig")
    burnable = np.asarray(grid.burnable, dtype=bool)
    if not bool(burnable.any()):
        raise FireFuelError("grid has no burnable cells")
    if (
        config.containment_start_min is not None
        and config.containment_start_min.shape != burnable.shape
    ):
        raise FireFuelError("containment_start_min shape must match the grid")
    if config.wet_until_min is not None and config.wet_until_min.shape != burnable.shape:
        raise FireFuelError("wet_until_min shape must match the grid")
    if config.wet_depth_mm is not None and config.wet_depth_mm.shape != burnable.shape:
        raise FireFuelError("wet_depth_mm shape must match the grid")
    for row, col in config.ignition_cells:
        if row < 0 or row >= grid.rows or col < 0 or col >= grid.cols:
            raise FireFuelError(f"ignition cell ({row}, {col}) is outside the grid")
        if not bool(burnable[row, col]):
            raise FireFuelError(f"ignition cell ({row}, {col}) is unburnable")
    if config.weather_steps is not None:
        return _grow_fire_time_dependent(grid, config)
    head_grid, lb_grid, azimuth_grid, wind = _local_behaviour(
        grid,
        wind_multiplier=config.wind_multiplier,
        head_ros_multiplier=config.head_ros_multiplier,
    )
    active = burnable & (head_grid > 0.0)
    if not bool(active.any()):
        raise FireFuelError("grid has no burnable fuel cells with a positive rate of spread")
    head_ros = float(np.mean(head_grid[active]))
    lb = float(np.mean(lb_grid[active]))
    ignition = np.full((grid.rows, grid.cols), np.inf, dtype=float)
    queue: list[tuple[float, int, int]] = []
    for row, col in config.ignition_cells:
        ignition[row, col] = 0.0
        heapq.heappush(queue, (0.0, row, col))
    max_cells = (
        None
        if config.max_burned_area_ha is None
        else max(1, math.ceil(config.max_burned_area_ha / grid.cell_area_ha))
    )
    ignited_cells = len(set(config.ignition_cells))
    offsets = _neighbor_offsets(config.allow_diagonal, config.neighbor_radius)
    while queue:
        time, row, col = heapq.heappop(queue)
        if time > config.max_time_min:
            break
        if max_cells is not None and ignited_cells >= max_cells:
            break
        if time > ignition[row, col] + 1e-12:
            continue
        for drow, dcol in offsets:
            if max_cells is not None and ignited_cells >= max_cells:
                break
            nrow = row + drow
            ncol = col + dcol
            if nrow < 0 or nrow >= grid.rows or ncol < 0 or ncol >= grid.cols:
                continue
            if not bool(burnable[nrow, ncol]):
                continue
            if not _line_is_burnable(burnable, row, col, drow, dcol):
                continue
            distance = grid.cell_size_m * math.hypot(drow, dcol)
            direction = math.degrees(math.atan2(dcol, -drow)) % 360.0
            relative = math.radians(direction - azimuth_grid[row, col])
            ros = _direction_ros(head_grid[row, col], lb_grid[row, col], relative)
            if ros <= 0.0:
                continue
            arrival = time + distance / ros
            if (
                arrival <= config.max_time_min
                and arrival < ignition[nrow, ncol] - 1e-12
                and _target_is_open(config.containment_start_min, nrow, ncol, arrival)
                and _line_is_open(config.containment_start_min, row, col, drow, dcol, arrival)
                and not _target_is_wet(config.wet_until_min, nrow, ncol, arrival)
                and not _line_is_wet(config.wet_until_min, row, col, drow, dcol, arrival)
                and not _wet_depth_at(
                    config.wet_depth_mm,
                    config.wet_start_min,
                    config.wet_decay_min,
                    config.wet_interval_min,
                    config.wet_required_mm,
                    nrow,
                    ncol,
                    arrival,
                )
                and not _line_has_wet_depth(
                    config.wet_depth_mm,
                    config.wet_start_min,
                    config.wet_decay_min,
                    config.wet_interval_min,
                    config.wet_required_mm,
                    row,
                    col,
                    drow,
                    dcol,
                    arrival,
                )
            ):
                if not math.isfinite(ignition[nrow, ncol]):
                    ignited_cells += 1
                ignition[nrow, ncol] = arrival
                heapq.heappush(queue, (arrival, nrow, ncol))
    snapshots: list[GrowthSnapshot] = []
    time_value = 0.0
    while time_value <= config.max_time_min + 1e-9:
        burned = ignition <= time_value + 1e-12
        area, perimeter = _area_and_perimeter(burned, grid)
        snapshots.append(
            GrowthSnapshot(
                time_min=time_value,
                burned_cells=int(burned.sum()),
                area_ha=area,
                perimeter_m=perimeter,
            )
        )
        time_value += config.snapshot_interval_min
    if config.final_area_from_arrivals:
        burned_final = ignition <= config.max_time_min + 1e-12
        area_final, perimeter_final = _area_and_perimeter(burned_final, grid)
        final = GrowthSnapshot(
            time_min=config.max_time_min,
            burned_cells=int(burned_final.sum()),
            area_ha=area_final,
            perimeter_m=perimeter_final,
        )
    else:
        final = snapshots[-1] if snapshots else GrowthSnapshot(0.0, 0, 0.0, 0.0)
    arrivals = ignition[np.isfinite(ignition)]
    return GrowthResult(
        grid=grid,
        config=config,
        ignition_time_min=ignition,
        snapshots=tuple(snapshots),
        burned_area_ha=final.area_ha,
        perimeter_m=final.perimeter_m,
        effective_wind=wind,
        head_ros_m_min=head_ros,
        length_to_breadth=lb,
        head_ros_grid=head_grid,
        length_to_breadth_grid=lb_grid,
        spread_azimuth_deg_grid=azimuth_grid,
        elapsed_min=float(arrivals.max()) if arrivals.size else 0.0,
    )


def _area_and_perimeter(burned: np.ndarray, grid: SiteGrid) -> tuple[float, float]:
    """Return the area and exposed perimeter of a burned mask."""
    count = int(burned.sum())
    area = count * grid.cell_area_ha
    perimeter_cells = 0
    rows, cols = burned.shape
    for row in range(rows):
        for col in range(cols):
            if not burned[row, col]:
                continue
            if row == 0 or not burned[row - 1, col]:
                perimeter_cells += 1
            if row == rows - 1 or not burned[row + 1, col]:
                perimeter_cells += 1
            if col == 0 or not burned[row, col - 1]:
                perimeter_cells += 1
            if col == cols - 1 or not burned[row, col + 1]:
                perimeter_cells += 1
    return area, perimeter_cells * grid.cell_size_m


def _fragment_grid(value: object, shape: tuple[int, int]) -> np.ndarray:
    """Return a validated fragment-id grid.

    Parameters
    ----------
    value : object
        A two-dimensional integer array; zero means no fragment.
    shape : tuple of int
        The expected array shape.

    Returns
    -------
    numpy.ndarray
        The fragment-id grid.

    Raises
    ------
    FireFuelError
        If the array is not a two-dimensional integer grid of the expected shape or it
        contains a negative id.
    """
    array = np.asarray(value)
    if array.ndim != 2 or array.shape != shape:
        raise FireFuelError("fragment_grid must have the same shape as the growth grid")
    if not np.issubdtype(array.dtype, np.integer):
        raise FireFuelError("fragment_grid must be an integer array")
    if bool((array < 0).any()):
        raise FireFuelError("fragment_grid ids must be non-negative")
    return array.astype(np.int64, copy=False)


def fragment_ignition_times(
    result: GrowthResult,
    fragment_grid: np.ndarray | FragmentSupport,
) -> tuple[FragmentIgnition, ...]:
    """Summarize the growth front by dataset fragment.

    Parameters
    ----------
    result : GrowthResult
        A completed growth run.
    fragment_grid : numpy.ndarray or FragmentSupport
        A two-dimensional integer grid of fragment ids, shape ``(rows, cols)``, or an
        area-weighted support grid. Zero grid cells mean no fragment.

    Returns
    -------
    tuple of FragmentIgnition
        One entry per fragment reached by the front, sorted by ignition time then id.

    Raises
    ------
    FireFuelError
        If the fragment grid or support is invalid.
    """
    if not isinstance(result, GrowthResult):
        raise FireFuelError("result must be a GrowthResult")
    if isinstance(fragment_grid, FragmentSupport):
        if (fragment_grid.rows, fragment_grid.cols) != (
            result.grid.rows,
            result.grid.cols,
        ):
            raise FireFuelError("support shape must match the growth grid")
        flat_times = result.ignition_time_min.ravel()
        times = flat_times[fragment_grid.cell_index]
        reached = np.isfinite(times)
        if not bool(reached.any()):
            return ()
        reached_ids = fragment_grid.fragment_id[reached]
        reached_times = times[reached]
        reached_areas = result.grid.cell_area_ha * fragment_grid.weight[reached]
        entries: list[FragmentIgnition] = []
        for fragment_id in np.unique(reached_ids):
            selected = reached_ids == fragment_id
            entries.append(
                FragmentIgnition(
                    fragment_id=int(fragment_id),
                    ignition_time_min=float(np.min(reached_times[selected])),
                    area_ha=float(np.sum(reached_areas[selected])),
                    burned_cells=int(selected.sum()),
                )
            )
        return tuple(
            sorted(entries, key=lambda entry: (entry.ignition_time_min, entry.fragment_id))
        )
    grid = _fragment_grid(fragment_grid, (result.grid.rows, result.grid.cols))
    burned = np.isfinite(result.ignition_time_min)
    entries = []
    for fragment_id in sorted(int(value) for value in np.unique(grid) if int(value) > 0):
        cells = grid == fragment_id
        reached = cells & burned
        count = int(reached.sum())
        if count == 0:
            continue
        times = result.ignition_time_min[reached]
        entries.append(
            FragmentIgnition(
                fragment_id=fragment_id,
                ignition_time_min=float(np.min(times)),
                area_ha=count * result.grid.cell_area_ha,
                burned_cells=count,
            )
        )
    return tuple(sorted(entries, key=lambda entry: (entry.ignition_time_min, entry.fragment_id)))


def fragment_ignition_events(
    result: GrowthResult,
    fragment_grid: np.ndarray | FragmentSupport,
    *,
    scenario_id: str = "default",
    year: int = 0,
    minutes_per_year: float = 525_600.0,
    process_id: str = "fire",
    fire_id: str = "growth",
) -> tuple[Event, ...]:
    """Convert a growth front to P144 ignition events.

    The events use the P144 ``ws4.ecosystem.events.Event`` record. Growth time is in minutes
    and the event clock is in years, so each ignition is placed at
    ``year + ignition_time_min / minutes_per_year``. The event carries the growth inputs and
    outputs as attributes so the fragment log can be checked against the growth field.

    Parameters
    ----------
    result : GrowthResult
        A completed growth run.
    fragment_grid : numpy.ndarray or FragmentSupport
        A two-dimensional integer grid of fragment ids, or an area-weighted support grid.
    scenario_id : str, optional
        The scenario id stamped on every event (default ``default``).
    year : int, optional
        The annual accounting year (default 0).
    minutes_per_year : float, optional
        The minutes per simulation year (default 525600, 365 days).
    process_id : str, optional
        The process id stamped on every event (default ``fire``).
    fire_id : str, optional
        The fire identifier used in event ids (default ``growth``).

    Returns
    -------
    tuple of Event
        One ignition event per reached fragment, sorted by event time.

    Raises
    ------
    FireFuelError
        If the fragment grid is invalid, the year is not a non-negative integer, the minutes
        per year is not positive, or a growth ignition spans more than one year.
    """
    if isinstance(year, bool) or not isinstance(year, int) or year < 0:
        raise FireFuelError("year must be a non-negative integer")
    if not isinstance(minutes_per_year, (int, float)) or isinstance(minutes_per_year, bool):
        raise FireFuelError("minutes_per_year must be a number")
    if minutes_per_year <= 0.0 or not math.isfinite(float(minutes_per_year)):
        raise FireFuelError("minutes_per_year must be finite and positive")
    if not isinstance(process_id, str) or not process_id.strip():
        raise FireFuelError("process_id must be a non-empty string")
    if not isinstance(fire_id, str) or not fire_id.strip():
        raise FireFuelError("fire_id must be a non-empty string")
    from ws4.ecosystem.events import Event

    events: list[Event] = []
    for ignition in fragment_ignition_times(result, fragment_grid):
        event_time = year + ignition.ignition_time_min / float(minutes_per_year)
        if math.floor(event_time) != year:
            raise FireFuelError("a growth ignition spans more than one simulated year")
        event = Event(
            event_id=f"{fire_id}-fragment-{year}-{ignition.fragment_id}",
            process_id=process_id,
            event_type="fire_ignition",
            time=event_time,
            year=year,
            phase="ignition",
            source=GROWTH_MODEL_VERSION,
            scenario_id=scenario_id,
            fragment_ids=(ignition.fragment_id,),
            magnitude=result.head_ros_m_min,
            area_ha=ignition.area_ha,
            attributes=(
                ("growth_model", GROWTH_MODEL_VERSION),
                ("ignition_time_min", ignition.ignition_time_min),
                ("fuel_type", result.grid.fuel_type),
                ("ffmc", result.grid.ffmc),
                ("bui", result.grid.bui),
                ("wind_kmh", result.grid.wind_kmh),
                ("effective_wind_kmh", result.effective_wind.speed_kmh),
                ("spread_azimuth_deg", result.effective_wind.azimuth_deg),
                ("head_ros_m_min", result.head_ros_m_min),
                ("length_to_breadth", result.length_to_breadth),
                ("slope_percent", result.grid.slope_percent),
                ("aspect_deg", result.grid.aspect_deg),
                ("burned_cells", float(ignition.burned_cells)),
                ("cell_size_m", result.grid.cell_size_m),
            ),
        )
        events.append(event)
    return tuple(events)

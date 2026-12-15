"""Documented fire-weather inputs for the fire-behaviour path.

The fire process has two independent inputs, and this module keeps them apart:

- **behaviour parameterization** is the FBP fuel type and the weather a fire burns under. It sets
  rate of spread, intensity, and the directional edge-crossing rates.
- **regime calibration** is how often fires start and how large they get. It is set by the ignition
  rate and, when a historical sample is supplied, by the escape probability and the burn rate.

A documented FWI scenario table supplies the behaviour inputs. Its ``ws`` column is read as the
ten-metre wind speed in km/h, which is the unit the FBP layer takes.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .fire import FireBehaviourConfig

REQUIRED_COLUMNS: tuple[str, ...] = ("scenario", "ffmc", "bui", "isi", "ws", "fwi")


class FwiScenarioError(ValueError):
    """Raised when a documented FWI scenario table cannot be read."""


@dataclass(frozen=True)
class FwiScenario:
    """One documented fire-weather scenario.

    Parameters
    ----------
    name : str
        The scenario name, such as ``median`` or ``p90``.
    ffmc : float
        Fine Fuel Moisture Code.
    bui : float
        Buildup Index.
    isi : float
        Initial Spread Index.
    wind_kmh : float
        Ten-metre wind speed in km/h.
    fwi : float
        Fire Weather Index.
    """

    name: str
    ffmc: float
    bui: float
    isi: float
    wind_kmh: float
    fwi: float


def _number(value: object, field: str) -> float:
    """Return a finite number from a tabular value.

    Parameters
    ----------
    value : object
        Candidate value.
    field : str
        Field name for the error.

    Returns
    -------
    float
        The value.

    Raises
    ------
    FwiScenarioError
        When the value is not a finite number.
    """
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError) as error:
        raise FwiScenarioError(f"{field} must be a number") from error
    if number != number or number in (float("inf"), float("-inf")):
        raise FwiScenarioError(f"{field} must be finite")
    return number


def load_fwi_scenarios(path: Path) -> dict[str, FwiScenario]:
    """Read a documented FWI scenario table.

    Parameters
    ----------
    path : Path
        The CSV, with ``scenario``, ``ffmc``, ``bui``, ``isi``, ``ws``, and ``fwi`` columns.

    Returns
    -------
    dict of str to FwiScenario
        The scenarios, keyed by name.

    Raises
    ------
    FwiScenarioError
        When a column is missing, a name repeats, or a value is not a finite number.
    """
    frame = pd.read_csv(path)
    missing = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing:
        raise FwiScenarioError(f"FWI scenario table is missing: {', '.join(missing)}")
    scenarios: dict[str, FwiScenario] = {}
    for row in frame.itertuples(index=False):
        name = str(row.scenario).strip()
        if not name:
            raise FwiScenarioError("scenario names must be non-empty")
        if name in scenarios:
            raise FwiScenarioError(f"scenario {name!r} repeats")
        scenarios[name] = FwiScenario(
            name=name,
            ffmc=_number(row.ffmc, "ffmc"),
            bui=_number(row.bui, "bui"),
            isi=_number(row.isi, "isi"),
            wind_kmh=_number(row.ws, "ws"),
            fwi=_number(row.fwi, "fwi"),
        )
    if not scenarios:
        raise FwiScenarioError("FWI scenario table has no rows")
    return scenarios


def behaviour_from_scenario(
    scenario: FwiScenario,
    *,
    fuel_type: str = "C2",
    wind_direction_deg: float = 270.0,
    slope_percent: float = 0.0,
    aspect_deg: float = 0.0,
    time_step_min: float = 60.0,
) -> FireBehaviourConfig:
    """Build the fire-behaviour parameterization of one documented scenario.

    Parameters
    ----------
    scenario : FwiScenario
        The documented scenario.
    fuel_type : str, optional
        The FBP fuel type (default ``C2``).
    wind_direction_deg : float, optional
        The direction the wind comes from (default 270).
    slope_percent : float, optional
        Ground slope in percent (default 0).
    aspect_deg : float, optional
        Slope aspect in degrees (default 0).
    time_step_min : float, optional
        Edge-crossing time step in minutes (default 60).

    Returns
    -------
    FireBehaviourConfig
        The behaviour inputs the fire process reads.
    """
    return FireBehaviourConfig(
        fuel_type=fuel_type,
        ffmc=scenario.ffmc,
        bui=scenario.bui,
        wind_kmh=scenario.wind_kmh,
        wind_direction_deg=wind_direction_deg,
        slope_percent=slope_percent,
        aspect_deg=aspect_deg,
        time_step_min=time_step_min,
    )

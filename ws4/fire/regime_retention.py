"""Size-dependent retention and escape model for fire-regime calibration.

The first version of this model let the escaped component be smaller than the contained
component and fixed the escape-hazard slopes, which left the escape probability almost constant
across fire weather and allowed a fit in which the component names did not match their effect.
This version orders the components by construction: an escaped fire is a multiple of the
contained median for the same potential fire, and the multiple is at least one. It also fits the
escape-hazard slopes, so the probability of escape responds to duration and fire weather.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Final

from .regime_calibration import PotentialFire, RegimeCalibrationError, RegimeMetrics, size_metrics

CONTAINED_MEDIAN_HA_BOUNDS: Final[tuple[float, float]] = (6.25, 2_000.0)
CONTAINED_SIGMA_BOUNDS: Final[tuple[float, float]] = (0.15, 1.5)
CONTAINED_EXPONENT_BOUNDS: Final[tuple[float, float]] = (0.0, 1.0)
ESCAPE_MULTIPLIER_BOUNDS: Final[tuple[float, float]] = (1.0, 50.0)
ESCAPED_SIGMA_BOUNDS: Final[tuple[float, float]] = (0.05, 1.5)
ESCAPE_CAP_BOUNDS: Final[tuple[float, float]] = (5_000.0, 500_000.0)
INTERCEPT_BOUNDS: Final[tuple[float, float]] = (-8.0, -1.0)
DURATION_WEIGHT_BOUNDS: Final[tuple[float, float]] = (0.0, 3.0)
FWI_WEIGHT_BOUNDS: Final[tuple[float, float]] = (0.0, 3.0)
BUI_WEIGHT_BOUNDS: Final[tuple[float, float]] = (0.0, 3.0)
WIND_WEIGHT_BOUNDS: Final[tuple[float, float]] = (0.0, 3.0)
MIN_AREA_HA: Final[float] = 6.25


@dataclass(frozen=True)
class RetentionParameters:
    """Parameters of the ordered retention and escape model.

    Parameters
    ----------
    contained_median_ha : float
        Median contained area at a 1,000 ha potential fire.
    contained_sigma : float
        Log-normal sigma of the contained area.
    contained_exponent : float
        Scaling of the contained median with potential area; zero is independent, one is
        proportional.
    escape_multiplier : float
        Median ratio of escaped area to contained median area for the same potential fire.
        One makes the two components equal in median; larger values make escape larger.
    escaped_sigma : float
        Log-sigma of the escaped area around its median.
    escape_cap_ha : float
        Absolute cap on escaped area.
    intercept : float
        Escape hazard logit intercept.
    duration_weight : float
        Escape logit slope on log(1 + active days).
    fwi_weight : float
        Escape logit slope on FWI above 10, per 10 points.
    bui_weight : float
        Escape logit slope on BUI above 50, per 50 points.
    wind_weight : float
        Escape logit slope on wind above 5 km/h, per 10 km/h.
    """

    contained_median_ha: float
    contained_sigma: float
    contained_exponent: float
    escape_multiplier: float
    escaped_sigma: float
    escape_cap_ha: float
    intercept: float
    duration_weight: float
    fwi_weight: float
    bui_weight: float
    wind_weight: float

    def __post_init__(self) -> None:
        """Validate all parameters against their bounds."""
        for value, field, bounds in (
            (self.contained_median_ha, "contained_median_ha", CONTAINED_MEDIAN_HA_BOUNDS),
            (self.contained_sigma, "contained_sigma", CONTAINED_SIGMA_BOUNDS),
            (self.contained_exponent, "contained_exponent", CONTAINED_EXPONENT_BOUNDS),
            (self.escape_multiplier, "escape_multiplier", ESCAPE_MULTIPLIER_BOUNDS),
            (self.escaped_sigma, "escaped_sigma", ESCAPED_SIGMA_BOUNDS),
            (self.escape_cap_ha, "escape_cap_ha", ESCAPE_CAP_BOUNDS),
            (self.intercept, "intercept", INTERCEPT_BOUNDS),
            (self.duration_weight, "duration_weight", DURATION_WEIGHT_BOUNDS),
            (self.fwi_weight, "fwi_weight", FWI_WEIGHT_BOUNDS),
            (self.bui_weight, "bui_weight", BUI_WEIGHT_BOUNDS),
            (self.wind_weight, "wind_weight", WIND_WEIGHT_BOUNDS),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise RegimeCalibrationError(f"{field} must be a number")
            number = float(value)
            if not math.isfinite(number) or number < bounds[0] or number > bounds[1]:
                raise RegimeCalibrationError(f"{field} is outside its bounds")

    def to_dict(self) -> dict[str, float]:
        """Return the parameters as a JSON-serializable mapping.

        Returns
        -------
        dict of str to float
            Parameter names and values.
        """
        return {
            "contained_median_ha": self.contained_median_ha,
            "contained_sigma": self.contained_sigma,
            "contained_exponent": self.contained_exponent,
            "escape_multiplier": self.escape_multiplier,
            "escaped_sigma": self.escaped_sigma,
            "escape_cap_ha": self.escape_cap_ha,
            "intercept": self.intercept,
            "duration_weight": self.duration_weight,
            "fwi_weight": self.fwi_weight,
            "bui_weight": self.bui_weight,
            "wind_weight": self.wind_weight,
        }

    def contained_median_for(self, potential_ha: float) -> float:
        """Return the contained median area for one potential fire.

        Parameters
        ----------
        potential_ha : float
            Potential fire area in hectares.

        Returns
        -------
        float
            Median contained area in hectares.
        """
        scaled = (max(float(potential_ha), 1.0) / 1_000.0) ** self.contained_exponent
        return float(self.contained_median_ha * scaled)

    def escape_probability(self, record: PotentialFire) -> float:
        """Return the escape probability for one potential fire.

        Parameters
        ----------
        record : PotentialFire
            Potential-fire record.

        Returns
        -------
        float
            Escape probability in ``(0, 1)``.
        """
        logit = (
            self.intercept
            + self.duration_weight * math.log1p(record.active_days)
            + self.fwi_weight * max(0.0, record.fwi - 10.0) / 10.0
            + self.bui_weight * max(0.0, record.bui - 50.0) / 50.0
            + self.wind_weight * max(0.0, record.wind_kmh - 5.0) / 10.0
        )
        return 1.0 / (1.0 + math.exp(-logit))


@dataclass(frozen=True)
class RetentionOutcome:
    """One retained-size outcome.

    Attributes
    ----------
    escaped : bool
        Whether the fire escaped containment.
    target_area_ha : float
        Final area in hectares.
    """

    escaped: bool
    target_area_ha: float


def draw_retention(
    parameters: RetentionParameters,
    rng: random.Random,
    record: PotentialFire,
) -> RetentionOutcome:
    """Draw one retained fire size.

    Parameters
    ----------
    parameters : RetentionParameters
        Model parameters.
    rng : random.Random
        Deterministic random source.
    record : PotentialFire
        Potential-fire record.

    Returns
    -------
    RetentionOutcome
        Escape state and final area.
    """
    potential = float(record.potential_ha)
    contained_median = parameters.contained_median_for(potential)
    escaped = rng.random() < parameters.escape_probability(record)
    if escaped:
        area = (
            contained_median
            * parameters.escape_multiplier
            * math.exp(parameters.escaped_sigma * rng.gauss(0.0, 1.0))
        )
        area = min(potential, parameters.escape_cap_ha, max(MIN_AREA_HA, area))
    else:
        contained = contained_median * math.exp(parameters.contained_sigma * rng.gauss(0.0, 1.0))
        area = min(potential, max(MIN_AREA_HA, contained))
    return RetentionOutcome(escaped=escaped, target_area_ha=area)


def simulate_retention(
    parameters: RetentionParameters,
    records: list[PotentialFire],
    seed: int,
) -> list[float]:
    """Simulate retained sizes with one deterministic draw per record.

    Parameters
    ----------
    parameters : RetentionParameters
        Model parameters.
    records : list of PotentialFire
        Potential-fire records.
    seed : int
        Deterministic seed.

    Returns
    -------
    list of float
        Final areas in hectares.
    """
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise RegimeCalibrationError("seed must be a non-negative integer")
    rng = random.Random(seed)
    return [draw_retention(parameters, rng, record).target_area_ha for record in records]


def retention_candidates(seed: int, count: int = 1_000) -> tuple[RetentionParameters, ...]:
    """Return deterministic candidates inside the retention bounds.

    Parameters
    ----------
    seed : int
        Fixed search seed.
    count : int, optional
        Number of candidates.

    Returns
    -------
    tuple of RetentionParameters
        Candidate parameters.
    """
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise RegimeCalibrationError("seed must be a non-negative integer")
    if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
        raise RegimeCalibrationError("count must be a positive integer")
    rng = random.Random(seed)

    def log_uniform(bounds: tuple[float, float]) -> float:
        return math.pow(10.0, rng.uniform(math.log10(bounds[0]), math.log10(bounds[1])))

    def uniform(bounds: tuple[float, float]) -> float:
        return rng.uniform(bounds[0], bounds[1])

    return tuple(
        RetentionParameters(
            contained_median_ha=log_uniform(CONTAINED_MEDIAN_HA_BOUNDS),
            contained_sigma=uniform(CONTAINED_SIGMA_BOUNDS),
            contained_exponent=uniform(CONTAINED_EXPONENT_BOUNDS),
            escape_multiplier=log_uniform(ESCAPE_MULTIPLIER_BOUNDS),
            escaped_sigma=uniform(ESCAPED_SIGMA_BOUNDS),
            escape_cap_ha=log_uniform(ESCAPE_CAP_BOUNDS),
            intercept=uniform(INTERCEPT_BOUNDS),
            duration_weight=uniform(DURATION_WEIGHT_BOUNDS),
            fwi_weight=uniform(FWI_WEIGHT_BOUNDS),
            bui_weight=uniform(BUI_WEIGHT_BOUNDS),
            wind_weight=uniform(WIND_WEIGHT_BOUNDS),
        )
        for _ in range(count)
    )


def metrics_for(
    parameters: RetentionParameters,
    records: list[PotentialFire],
    seed: int,
) -> RegimeMetrics:
    """Return metrics for five deterministic draws per record.

    Parameters
    ----------
    parameters : RetentionParameters
        Model parameters.
    records : list of PotentialFire
        Potential-fire records.
    seed : int
        Deterministic seed.

    Returns
    -------
    RegimeMetrics
        Pooled metrics for five draws per record.
    """
    values: list[float] = []
    for rep in range(5):
        values.extend(simulate_retention(parameters, records, seed + rep))
    return size_metrics(values)

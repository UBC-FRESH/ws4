"""Per-hectare LANDIS growth must not depend on a cohort's area share."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from ws4.ecosystem.landis import LandisSuccessionConfig, _transition_frame

_CONFIG = LandisSuccessionConfig()
_CAP_T_HA = _CONFIG.default.max_anpp / 100.0


def _frame(cohorts: list[tuple[float, float, int]]) -> pd.DataFrame:
    """Build a one-fragment cohort frame.

    Parameters
    ----------
    cohorts : list of tuple of (float, float, int)
        The area share, live biomass in t/ha, and age of each cohort.

    Returns
    -------
    pandas.DataFrame
        The cohort frame the transition reads.
    """
    return pd.DataFrame(
        [
            {
                "fragment_id": 1,
                "cohort_id": index,
                "species": "PL",
                "age": age,
                "area_fraction": share,
                "biomass_t_ha": biomass,
                "fuel_t_ha": 0.0,
                "snag_t_ha": 0.0,
            }
            for index, (share, biomass, age) in enumerate(cohorts, start=1)
        ]
    )


def _densities(frame: pd.DataFrame) -> np.ndarray:
    """Return the live biomass densities of a cohort frame.

    Parameters
    ----------
    frame : pandas.DataFrame
        The cohort frame.

    Returns
    -------
    numpy.ndarray
        The densities in t/ha, one per cohort.
    """
    return frame["biomass_t_ha"].to_numpy(dtype=float)


def _gain(frame: pd.DataFrame, after: pd.DataFrame, index: int) -> float:
    """Return the one-year density change of one cohort.

    Parameters
    ----------
    frame : pandas.DataFrame
        The frame before the transition.
    after : pandas.DataFrame
        The frame after the transition.
    index : int
        The positional index of the cohort.

    Returns
    -------
    float
        The change in t/ha.
    """
    return float(_densities(after)[index] - _densities(frame)[index])


def test_a_small_cohort_does_not_gain_more_than_max_anpp_per_hectare() -> None:
    frame = _frame([(0.999, 100.0, 40), (0.001, 500.0, 5)])
    after = _transition_frame(frame, _CONFIG, current_time=1)
    assert _gain(frame, after, 1) <= _CAP_T_HA


@pytest.mark.parametrize(
    ("share", "biomass", "age"),
    [
        (0.001, 500.0, 5),
        (0.001, 2140.0, 125),
        (0.01, 1000.0, 60),
        (0.05, 300.0, 30),
        (0.5, 150.0, 80),
        (0.9, 120.0, 40),
    ],
)
def test_growth_per_hectare_is_bounded_for_every_area_share(
    share: float, biomass: float, age: int
) -> None:
    frame = _frame([(1.0 - share, 100.0, 40), (share, biomass, age)])
    after = _transition_frame(frame, _CONFIG, current_time=1)
    assert _gain(frame, after, 1) <= _CAP_T_HA


def test_a_full_site_cohort_stays_within_the_cap() -> None:
    frame = _frame([(1.0, 150.0, 80)])
    after = _transition_frame(frame, _CONFIG, current_time=1)
    assert _gain(frame, after, 0) <= _CAP_T_HA


def test_the_site_mean_gain_is_bounded_by_max_anpp() -> None:
    frame = _frame([(0.9, 120.0, 40), (0.09, 800.0, 20), (0.01, 1500.0, 60)])
    after = _transition_frame(frame, _CONFIG, current_time=1)
    weights = frame["area_fraction"].to_numpy(dtype=float)
    before_mean = float((_densities(frame) * weights).sum())
    after_mean = float((_densities(after) * weights).sum())
    assert after_mean - before_mean <= _CAP_T_HA

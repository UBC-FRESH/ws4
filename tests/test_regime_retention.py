"""Tests for the ordered size-dependent retention and escape model."""

from __future__ import annotations

import random

import pytest
from ws4.fire.regime_calibration import PotentialFire
from ws4.fire.regime_retention import (
    RetentionParameters,
    draw_retention,
    metrics_for,
    retention_candidates,
    simulate_retention,
)


def _parameters() -> RetentionParameters:
    """Return a valid retention parameter point."""
    return RetentionParameters(
        contained_median_ha=20.0,
        contained_sigma=0.2,
        contained_exponent=0.0,
        escape_multiplier=3.0,
        escaped_sigma=0.2,
        escape_cap_ha=20_000.0,
        intercept=-7.0,
        duration_weight=0.5,
        fwi_weight=0.2,
        bui_weight=0.1,
        wind_weight=0.1,
    )


def _records() -> list[PotentialFire]:
    """Return a large-potential sample."""
    return [
        PotentialFire(potential_ha=1_000.0, active_days=2.0, fwi=20.0, bui=60.0, wind_kmh=10.0),
        PotentialFire(potential_ha=5_000.0, active_days=4.0, fwi=28.0, bui=80.0, wind_kmh=12.0),
        PotentialFire(potential_ha=20_000.0, active_days=6.0, fwi=35.0, bui=100.0, wind_kmh=20.0),
    ]


def test_contained_component_can_produce_intermediate_sizes() -> None:
    values = simulate_retention(_parameters(), _records(), seed=3)

    assert len(values) == 3
    assert all(6.25 <= value <= 20_000.0 for value in values)
    assert max(values) > 6.25


def test_draw_is_deterministic_and_bounded() -> None:
    first = draw_retention(_parameters(), random.Random(7), _records()[2])
    second = draw_retention(_parameters(), random.Random(7), _records()[2])

    assert first == second
    assert 6.25 <= first.target_area_ha <= 20_000.0


def test_retained_draw_is_capped_at_potential() -> None:
    parameters = RetentionParameters(
        contained_median_ha=1_000.0,
        contained_sigma=0.15,
        contained_exponent=0.0,
        escape_multiplier=2.0,
        escaped_sigma=0.2,
        escape_cap_ha=20_000.0,
        intercept=-7.0,
        duration_weight=0.0,
        fwi_weight=0.0,
        bui_weight=0.0,
        wind_weight=0.0,
    )
    record = PotentialFire(
        potential_ha=10.0,
        active_days=1.0,
        fwi=20.0,
        bui=60.0,
        wind_kmh=5.0,
    )
    outcome = draw_retention(parameters, random.Random(2), record)

    assert outcome.escaped is False
    assert 6.25 <= outcome.target_area_ha <= 10.0


def test_escaped_draw_is_capped_by_potential_and_cap() -> None:
    parameters = RetentionParameters(
        contained_median_ha=20.0,
        contained_sigma=0.2,
        contained_exponent=0.0,
        escape_multiplier=50.0,
        escaped_sigma=0.05,
        escape_cap_ha=5_000.0,
        intercept=-1.0,
        duration_weight=3.0,
        fwi_weight=3.0,
        bui_weight=3.0,
        wind_weight=3.0,
    )
    record = PotentialFire(
        potential_ha=20_000.0,
        active_days=30.0,
        fwi=40.0,
        bui=120.0,
        wind_kmh=30.0,
    )
    outcome = draw_retention(parameters, random.Random(3), record)

    assert outcome.escaped is True
    assert outcome.target_area_ha <= 5_000.0
    assert outcome.target_area_ha <= record.potential_ha


def test_escaped_component_is_never_smaller_than_the_contained_median() -> None:
    parameters = _parameters()
    record = _records()[1]
    contained_median = parameters.contained_median_for(record.potential_ha)
    escaped_median = contained_median * parameters.escape_multiplier

    assert escaped_median >= contained_median
    assert parameters.escape_multiplier >= 1.0


def test_escape_probability_rises_with_duration_and_weather() -> None:
    parameters = _parameters()
    calm = PotentialFire(potential_ha=1_000.0, active_days=1.0, fwi=8.0, bui=40.0, wind_kmh=3.0)
    severe = PotentialFire(
        potential_ha=1_000.0, active_days=20.0, fwi=45.0, bui=140.0, wind_kmh=35.0
    )

    assert parameters.escape_probability(calm) < parameters.escape_probability(severe)


def test_parameter_validation_rejects_an_inverted_escape_multiplier() -> None:
    with pytest.raises(ValueError, match="escape_multiplier"):
        RetentionParameters(
            contained_median_ha=20.0,
            contained_sigma=0.2,
            contained_exponent=0.0,
            escape_multiplier=0.5,
            escaped_sigma=0.2,
            escape_cap_ha=20_000.0,
            intercept=-7.0,
            duration_weight=0.5,
            fwi_weight=0.2,
            bui_weight=0.1,
            wind_weight=0.1,
        )


def test_parameter_validation_rejects_negative_hazard_slopes() -> None:
    with pytest.raises(ValueError, match="fwi_weight"):
        RetentionParameters(
            contained_median_ha=20.0,
            contained_sigma=0.2,
            contained_exponent=0.0,
            escape_multiplier=2.0,
            escaped_sigma=0.2,
            escape_cap_ha=20_000.0,
            intercept=-7.0,
            duration_weight=0.5,
            fwi_weight=-0.2,
            bui_weight=0.1,
            wind_weight=0.1,
        )


def test_candidates_are_deterministic_and_bounded() -> None:
    first = retention_candidates(9, count=6)
    second = retention_candidates(9, count=6)

    assert first == second
    for parameters in first:
        assert 6.25 <= parameters.contained_median_ha <= 2_000.0
        assert 0.0 <= parameters.contained_exponent <= 1.0
        assert parameters.escape_multiplier >= 1.0
        assert parameters.duration_weight >= 0.0
        assert parameters.fwi_weight >= 0.0
        assert parameters.bui_weight >= 0.0
        assert parameters.wind_weight >= 0.0


def test_metrics_use_five_draws() -> None:
    metrics = metrics_for(_parameters(), _records(), seed=4)

    assert metrics.count == 15


def test_invalid_candidate_inputs_are_rejected() -> None:
    with pytest.raises(ValueError, match="count"):
        retention_candidates(1, count=0)
    with pytest.raises(ValueError, match="seed"):
        retention_candidates(-1)


def test_contained_median_scales_with_potential_area() -> None:
    """The scaling floors the potential area at one hectare before raising it."""
    parameters = RetentionParameters(
        contained_median_ha=100.0,
        contained_sigma=0.2,
        contained_exponent=1.0,
        escape_multiplier=2.0,
        escaped_sigma=0.2,
        escape_cap_ha=20_000.0,
        intercept=-7.0,
        duration_weight=0.5,
        fwi_weight=0.2,
        bui_weight=0.1,
        wind_weight=0.1,
    )

    assert parameters.contained_median_for(1_000.0) == pytest.approx(100.0)
    assert parameters.contained_median_for(10_000.0) == pytest.approx(1_000.0)
    assert parameters.contained_median_for(0.5) == pytest.approx(0.1)


def test_parameter_mapping_round_trips() -> None:
    parameters = _parameters()
    mapping = parameters.to_dict()

    assert set(mapping) == {
        "contained_median_ha",
        "contained_sigma",
        "contained_exponent",
        "escape_multiplier",
        "escaped_sigma",
        "escape_cap_ha",
        "intercept",
        "duration_weight",
        "fwi_weight",
        "bui_weight",
        "wind_weight",
    }
    assert RetentionParameters(**mapping) == parameters


def test_non_numeric_parameters_are_rejected() -> None:
    with pytest.raises(ValueError, match="contained_median_ha"):
        RetentionParameters(
            contained_median_ha="20.0",  # type: ignore[arg-type]
            contained_sigma=0.2,
            contained_exponent=0.0,
            escape_multiplier=2.0,
            escaped_sigma=0.2,
            escape_cap_ha=20_000.0,
            intercept=-7.0,
            duration_weight=0.5,
            fwi_weight=0.2,
            bui_weight=0.1,
            wind_weight=0.1,
        )


def test_simulation_rejects_invalid_seeds() -> None:
    with pytest.raises(ValueError, match="seed"):
        simulate_retention(_parameters(), _records(), seed=-1)
    with pytest.raises(ValueError, match="seed"):
        simulate_retention(_parameters(), _records(), seed=True)

"""Tests for process-driven scenario ensembles."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from ws4.ecosystem.ensemble import (
    ProcessEnsembleConfig,
    ProcessEnsembleError,
    run_process_ensemble,
    run_process_scenario,
)
from ws4.ecosystem.fire import FireConfig, synthetic_grid
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.ecosystem.scenarios import Scenario, ScenarioSet
from ws4.ecosystem.succession import SpeciesGrowth, SuccessionConfig
from ws4.opt.objective import Target


def _config() -> ProcessEnsembleConfig:
    """Return a small process configuration."""
    return ProcessEnsembleConfig(
        horizon_years=2,
        fire=FireConfig(
            ignition_rate_per_fragment_year=1.0,
            base_spread_probability=1.0,
            salvage_delay_years=0,
        ),
        regeneration=RegenerationConfig(establishment_probability=1.0),
    )


def test_one_scenario_writes_process_metrics() -> None:
    _schema, state, edges = synthetic_grid(4, 4)
    result = run_process_scenario(state, edges, _config(), scenario_id="one", seed=5)

    assert set(result.values["account"]) >= {
        "fire.count",
        "fire.burned_area_ha_annual_unique",
        "state.biomass_t",
        "bridge.volume_m3",
    }
    assert result.log.replay_token
    assert result.values["offset"].nunique() == 2


def test_ensemble_risk_aggregation_and_write(tmp_path: Path) -> None:
    _schema, state, edges = synthetic_grid(4, 4)
    scenarios = ScenarioSet(
        (Scenario("low", 5, weight=1.0), Scenario("high", 6, weight=3.0)),
        name="process-test",
    )
    targets = (
        Target(
            account="fire.burned_area_ha_annual_unique", period=1, minimum=0.0, aggregation="mean"
        ),
    )

    result = run_process_ensemble(state, edges, _config(), scenarios, targets)
    result.write(tmp_path / "ensemble")

    assert set(result.values["scenario"]) == {"low", "high"}
    assert not result.aggregated.empty
    assert result.aggregated["account"].iloc[0].startswith("risk.mean")
    assert (tmp_path / "ensemble" / "process_values.csv").is_file()
    assert (tmp_path / "ensemble" / "process_aggregated.csv").is_file()
    assert (tmp_path / "ensemble" / "process_summary.json").is_file()


def test_scenario_replay_is_exact() -> None:
    _schema, state, edges = synthetic_grid(4, 4)
    first = run_process_scenario(state, edges, _config(), scenario_id="one", seed=9)
    second = run_process_scenario(state, edges, _config(), scenario_id="one", seed=9)

    assert first.log.replay_token == second.log.replay_token
    assert first.values.equals(second.values)


def test_common_random_numbers_share_fire_draws() -> None:
    _schema, state, edges = synthetic_grid(4, 4)
    first = run_process_scenario(
        state,
        edges,
        _config(),
        scenario_id="one",
        seed=11,
    )
    second = run_process_scenario(
        state,
        edges,
        ProcessEnsembleConfig(
            horizon_years=2,
            fire=FireConfig(
                ignition_rate_per_fragment_year=1.0,
                base_spread_probability=1.0,
                salvage_delay_years=0,
            ),
            succession=SuccessionConfig(
                species={"PL": SpeciesGrowth(max_biomass_t_ha=120.0, growth_rate=0.2)}
            ),
            regeneration=RegenerationConfig(establishment_probability=1.0),
        ),
        scenario_id="two",
        seed=11,
    )

    first_ignitions = [
        event.event_id for event in first.log.events if event.event_type == "fire_ignition"
    ]
    second_ignitions = [
        event.event_id for event in second.log.events if event.event_type == "fire_ignition"
    ]
    assert first_ignitions
    assert first_ignitions == second_ignitions


def test_ensemble_rejects_bad_horizon() -> None:
    with pytest.raises(ProcessEnsembleError, match="horizon_years"):
        ProcessEnsembleConfig(horizon_years=-1, fire=FireConfig())


def test_ensemble_fire_regime_matches_annual_burned_area() -> None:
    _schema, state, edges = synthetic_grid(4, 4)
    scenarios = ScenarioSet((Scenario("one", 5, weight=1.0), Scenario("two", 6, weight=1.0)))
    result = run_process_ensemble(state, edges, _config(), scenarios)

    summaries = result.fire_regime_summaries(years=2, burnable_area_ha=160.0, cell_size_ha=10.0)

    assert set(summaries) == {"one", "two"}
    for scenario in result.scenarios:
        burned = float(
            scenario.values.loc[
                scenario.values["account"] == "fire.burned_area_ha_event_sum", "value"
            ].sum()
        )
        assert summaries[scenario.scenario_id].total_burned_ha == pytest.approx(burned)
        payload = summaries[scenario.scenario_id].to_dict()
        assert payload["schema_version"] == "ws4.fire-regime-risk.v1"
        assert payload["years"] == 2


def test_ensemble_fire_regime_accepts_zero_fire() -> None:
    _schema, state, edges = synthetic_grid(3, 3)
    scenarios = ScenarioSet((Scenario("quiet", 1, weight=1.0),))
    config = ProcessEnsembleConfig(
        horizon_years=2,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
    )
    result = run_process_ensemble(state, edges, config, scenarios)

    summary = result.fire_regime_summaries(years=2, burnable_area_ha=90.0, cell_size_ha=10.0)[
        "quiet"
    ]

    assert summary.fire_count == 0
    assert summary.total_burned_ha == 0.0
    assert summary.fire_return_interval_years is None


def test_ensemble_fire_regime_artifact(tmp_path: Path) -> None:
    _schema, state, edges = synthetic_grid(4, 4)
    scenarios = ScenarioSet((Scenario("one", 5, weight=1.0), Scenario("two", 6, weight=1.0)))
    result = run_process_ensemble(state, edges, _config(), scenarios)

    summaries = result.write_fire_regime(
        tmp_path / "ensemble", years=2, burnable_area_ha=160.0, cell_size_ha=10.0
    )
    payload = json.loads((tmp_path / "ensemble" / "fire_regime.json").read_text())

    assert payload["schema_version"] == "ws4.process-fire-regime.v1"
    assert set(payload["scenarios"]) == {"one", "two"}
    for scenario, summary in summaries.items():
        assert payload["scenarios"][scenario]["total_burned_ha"] == summary.total_burned_ha
        assert payload["scenarios"][scenario]["fire_count"] == summary.fire_count


def test_ensemble_fire_regime_artifact_zero_fire(tmp_path: Path) -> None:
    _schema, state, edges = synthetic_grid(3, 3)
    scenarios = ScenarioSet((Scenario("quiet", 1, weight=1.0),))
    config = ProcessEnsembleConfig(
        horizon_years=2,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
    )
    result = run_process_ensemble(state, edges, config, scenarios)

    result.write_fire_regime(tmp_path / "quiet", years=2, burnable_area_ha=90.0, cell_size_ha=10.0)
    payload = json.loads((tmp_path / "quiet" / "fire_regime.json").read_text())

    assert payload["scenarios"]["quiet"]["fire_count"] == 0
    assert payload["scenarios"]["quiet"]["fire_return_interval_years"] is None

"""Load a compiled dataset into the process engine and run a schedule."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.ecosystem.dataset import ProcessDataset, ProcessDatasetError
from ws4.ecosystem.fire import FireConfig, FireEdge
from ws4.ecosystem.growth_fire import GrowthFireSource
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.fire.growth import FragmentIgnition, FragmentSupport, GrowthConfig, SiteGrid
from ws4.opt.account_compare import compare_accounts
from ws4.opt.objective import Target
from ws4.opt.process_search import ProcessSearchCandidate
from ws4.sim.engine import Simulator

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"
_ESTATE = Path(__file__).resolve().parents[1] / "examples" / "estate"
_MATRIX = Path(__file__).resolve().parent / "fixtures" / "matrix"


def _dataset(tmp_path: Path) -> Path:
    """Build the synthetic compiled dataset."""
    return build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "dataset"
    )


def test_dataset_loads_fragments_tracks_curves_and_transitions(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))

    assert prepared.state.cohorts["fragment_id"].tolist() == [1, 2]
    assert prepared.state.cohorts["track_id"].tolist() == [1, 1]
    assert prepared.state.cohorts["age"].tolist() == [40, 60]
    assert prepared.state.fragment_areas == {1: 3.0, 2: 2.0}
    assert prepared.block_fragments == {1: (1,), 2: (2,)}
    assert prepared.track_transitions == {(1, "CC"): 2}
    assert prepared.volume_labels == ("feature.Volume",)
    assert sorted(prepared.bridge.track_age_volume_curves) == [1, 2]
    assert prepared.topology is None
    assert prepared.edges == ()


def test_dataset_splits_compiled_species_into_cohorts(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    features = pd.read_parquet(dataset / "features.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    extra_features = pd.DataFrame(
        {
            "track_id": [1, 1],
            "label": ["feature.SpeciesProp.SX", "feature.SpeciesProp.AT"],
            "curve_id": [10, 11],
        }
    )
    extra_curves = pd.DataFrame(
        {
            "curve_id": [10, 10, 11, 11],
            "x": [0.0, 100.0, 0.0, 100.0],
            "y": [0.2, 0.2, 0.8, 0.8],
        }
    )
    pd.concat([features, extra_features], ignore_index=True).to_parquet(
        dataset / "features.parquet", index=False
    )
    pd.concat([curves, extra_curves], ignore_index=True).to_parquet(
        dataset / "curves.parquet", index=False
    )

    prepared = ProcessDataset.from_directory(dataset)
    first = prepared.state.cohorts[prepared.state.cohorts["fragment_id"] == 1]

    assert first["species"].tolist() == ["AT", "SX"]
    assert first["area_fraction"].tolist() == pytest.approx([0.8, 0.2])
    assert first["biomass_t_ha"].tolist() == pytest.approx([90.0, 90.0])
    assert {"AT", "SX"} <= set(prepared.landis_config.species)
    aggregate = prepared.state.aggregate_to_fragments().set_index("fragment_id")
    assert float(str(aggregate.loc[1, "biomass_t_ha"])) == pytest.approx(90.0)
    prepared.state.check_area_conservation()
    evaluation = prepared.evaluate(
        {1: (("CC", 2),)},
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )
    volume = float(
        evaluation.accounts.loc[evaluation.accounts["account"] == "bridge.volume_m3", "value"].iloc[
            0
        ]
    )
    assert volume == pytest.approx(390.0)
    per_fragment = prepared.evaluate(
        {1: (("CC", 2),)},
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        batch_succession=False,
        seed=1,
    )
    pd.testing.assert_frame_equal(evaluation.state.cohorts, per_fragment.state.cohorts)
    partial = prepared.evaluate(
        {1: (("CC", 2),)},
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        harvest_fraction=0.5,
        seed=1,
    )
    partial.state.check_area_conservation()


def test_dataset_biomass_can_be_fixed(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(
        _dataset(tmp_path), biomass_source="fixed", initial_biomass_t_ha=80.0
    )

    assert prepared.state.cohorts["biomass_t_ha"].tolist() == pytest.approx([80.0, 80.0])


def test_dataset_uses_a_compiled_biomass_curve(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    features = pd.read_parquet(dataset / "features.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    extra_features = pd.DataFrame({"track_id": [1], "label": ["feature.Biomass"], "curve_id": [12]})
    extra_curves = pd.DataFrame({"curve_id": [12, 12], "x": [0.0, 100.0], "y": [50.0, 50.0]})
    pd.concat([features, extra_features], ignore_index=True).to_parquet(
        dataset / "features.parquet", index=False
    )
    pd.concat([curves, extra_curves], ignore_index=True).to_parquet(
        dataset / "curves.parquet", index=False
    )

    prepared = ProcessDataset.from_directory(dataset)

    assert prepared.state.cohorts["biomass_t_ha"].tolist() == pytest.approx([50.0, 50.0])


def test_dataset_can_disable_species_composition(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(
        _dataset(tmp_path), species="PL", species_composition=False
    )

    assert prepared.state.cohorts["species"].tolist() == ["PL", "PL"]


def test_dataset_maps_block_topology_to_fragment_fire_edges(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    topology = tmp_path / "topology.csv"
    topology.write_text("src_block,dst_block,distance_m\n1,2,25\n", encoding="utf-8")

    prepared = ProcessDataset.from_directory(dataset, topology=topology)

    assert prepared.topology == topology
    assert prepared.edges == (FireEdge(1, 2, 25.0),)


def test_dataset_run_matches_the_estate_after_a_timed_harvest(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    schedule_path = tmp_path / "schedule.csv"
    pd.DataFrame({"block_id": [1], "treatment": ["CC"], "offset": [2]}).to_csv(
        schedule_path, index=False
    )
    estate = Simulator.from_dataset(dataset).simulate(pd.read_csv(schedule_path), years=5)
    prepared = ProcessDataset.from_directory(dataset)

    evaluation = prepared.evaluate(
        {1: (("CC", 2),)},
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )
    row = compare_accounts(
        evaluation.accounts,
        estate,
        {"bridge.volume_m3": "feature.Volume"},
    ).rows.iloc[0]

    assert row["estate_value"] == pytest.approx(390.0)
    assert row["process_value"] == pytest.approx(390.0)
    assert row["absolute_difference"] == pytest.approx(0.0)


def test_dataset_process_matches_the_estate_across_multiple_blocks(tmp_path: Path) -> None:
    dataset = build_canonical_dataset(
        _ESTATE / "recipe.xml", _ESTATE / "fragments.csv", tmp_path / "estate"
    )
    blocks = (1, 2, 3, 4, 5)
    schedule_path = tmp_path / "schedule.csv"
    pd.DataFrame(
        {"block_id": list(blocks), "treatment": ["CC"] * len(blocks), "offset": [2] * len(blocks)}
    ).to_csv(schedule_path, index=False)
    estate = Simulator.from_dataset(dataset).simulate(pd.read_csv(schedule_path), years=5)
    final = estate[estate["offset"] == 4]
    estate_volume = float(final[final["account"].str.startswith("feature.Volume")]["value"].sum())
    prepared = ProcessDataset.from_directory(dataset, topology=_ESTATE / "topology.csv")

    evaluation = prepared.evaluate(
        dict.fromkeys(blocks, (("CC", 2),)),
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )
    process_volume = float(
        evaluation.accounts.loc[evaluation.accounts["account"] == "bridge.volume_m3", "value"].iloc[
            0
        ]
    )

    assert process_volume == pytest.approx(estate_volume)
    assert len(prepared.edges) > 0


def test_batch_succession_matches_the_per_fragment_process(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))
    schedule = {1: (("CC", 2),)}
    batch = prepared.evaluate(
        schedule,
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )
    per_fragment = prepared.evaluate(
        schedule,
        horizon_years=4,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        batch_succession=False,
        seed=1,
    )

    pd.testing.assert_frame_equal(batch.state.cohorts, per_fragment.state.cohorts)
    batch_volume = float(
        batch.accounts.loc[batch.accounts["account"] == "bridge.volume_m3", "value"].iloc[0]
    )
    per_fragment_volume = float(
        per_fragment.accounts.loc[
            per_fragment.accounts["account"] == "bridge.volume_m3", "value"
        ].iloc[0]
    )
    assert batch_volume == pytest.approx(per_fragment_volume)


def test_fire_off_process_matches_conventional_managed_part_accounting(tmp_path: Path) -> None:
    """With no fire, process and conventional harvest accounts agree on a mixed block."""
    fragments = pd.read_csv(_MATRIX / "fragments.csv")
    fragments.loc[0, "F_AGE"] = 45  # put block 1's managed fragment inside the CC window
    fragments_path = tmp_path / "fragments.csv"
    fragments.to_csv(fragments_path, index=False)
    dataset = build_canonical_dataset(_MATRIX / "recipe.xml", fragments_path, tmp_path / "compiled")
    schedule = pd.DataFrame({"block_id": [1], "treatment": ["CC"], "offset": [0]})
    simulator = Simulator.from_dataset(dataset)
    assert simulator.apply_treatments(schedule, 0) == {1}
    report = simulator.treatment_report[0]
    product = sum(
        float(str(record["value"]))
        for record in simulator._product_values
        if str(record["account"]) == "product.Harvested.CC"
    )
    prepared = ProcessDataset.from_directory(dataset)
    evaluation = prepared.evaluate(
        {1: (("CC", 0),)},
        horizon_years=1,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )
    harvest = next(event for event in evaluation.log.events if event.event_type == "harvest")
    attributes = dict(harvest.attributes)
    assert attributes["scheduled_area_ha"] == pytest.approx(report["scheduled_area_ha"])
    assert attributes["managed_area_ha"] == pytest.approx(report["managed_area_ha"])
    assert attributes["unmanaged_area_ha"] == pytest.approx(report["unmanaged_area_ha"])
    assert attributes["block_refused_area_ha"] == pytest.approx(report["block_refused_area_ha"])
    assert attributes["harvested_area_ha"] == pytest.approx(report["treated_area_ha"])
    assert attributes["product.Harvested.CC"] == pytest.approx(product)
    assert attributes["managed_area_ha"] == pytest.approx(13.75)
    assert attributes["unmanaged_area_ha"] == pytest.approx(1.25)
    accounts = {
        str(row.account): float(str(row.value))
        for row in evaluation.accounts.itertuples(index=False)
    }
    assert accounts["product.Harvested.CC"] == pytest.approx(product)
    assert accounts["harvest.area_ha_total"] == pytest.approx(13.75)
    assert accounts["fire.count_total"] == 0.0
    # The retained unmanaged fragment stays on its treatment-less track.
    unmanaged = evaluation.state.cohorts.loc[
        evaluation.state.cohorts["fragment_id"].astype(str) == "3"
    ]
    assert unmanaged["track_id"].astype(int).tolist() == [3]


def test_dataset_search_carries_track_transitions_into_candidates(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))
    candidate = ProcessSearchCandidate("base", {1: (("CC", 2),)})
    target = Target("bridge.volume_m3", period=4, minimum=390.0, maximum=390.0)

    result = prepared.search(
        (candidate,),
        horizon_years=4,
        targets=(target,),
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=1,
    )

    accounts = {
        str(row.account): float(str(row.value))
        for row in result.best.evaluation.accounts.itertuples(index=False)
    }
    assert accounts["bridge.volume_m3"] == pytest.approx(390.0)
    assert result.best.objective == pytest.approx(0.0)


def test_dataset_search_forwards_a_growth_fire_source(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))
    source = GrowthFireSource(
        {0: (FragmentIgnition(fragment_id=1, ignition_time_min=0.0, area_ha=3.0, burned_cells=1),)}
    )
    result = prepared.search(
        (ProcessSearchCandidate("none", {}),),
        horizon_years=4,
        targets=(Target("state.biomass_t", period=4, maximum=1.0),),
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        fire_source=source,
        seed=1,
    )

    accounts = {
        str(row.account): float(str(row.value))
        for row in result.best.evaluation.accounts.itertuples(index=False)
    }
    assert accounts["fire.burned_area_ha_event_sum_total"] == pytest.approx(3.0)


def test_dataset_optimize_forwards_a_growth_fire_source(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))
    source = GrowthFireSource(
        {0: (FragmentIgnition(fragment_id=1, ignition_time_min=0.0, area_ha=3.0, burned_cells=1),)}
    )
    result = prepared.optimize(
        prepared.grammar(4),
        ProcessSearchCandidate("initial", {}),
        horizon_years=4,
        targets=(Target("state.biomass_t", period=4, maximum=1.0),),
        max_iterations=1,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0),
        fire_source=source,
        seed=1,
    )

    values = result.best.evaluation.values
    assert float(
        values.loc[values["account"] == "fire.burned_area_ha_event_sum", "value"].sum()
    ) == (pytest.approx(3.0))


def test_dataset_grammar_uses_compiled_treatment_windows(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    treatments = pd.read_parquet(dataset / "treatments.parquet")
    treatments.loc[:, "begin"] = 42
    treatments.to_parquet(dataset / "treatments.parquet", index=False)
    prepared = ProcessDataset.from_directory(dataset)

    grammar = prepared.grammar(4)

    assert grammar.treatment_windows == {
        1: {"CC": (2, 4)},
        2: {"CC": (0, 4)},
    }
    grammar.validate({1: (("CC", 2),)})
    with pytest.raises(ValueError, match="CC window"):
        grammar.validate({1: (("CC", 0),)})


def test_dataset_builds_a_growth_source_from_its_fragment_grid(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(
        _dataset(tmp_path), fragment_grid=np.array([[1, 2]], dtype=np.int32)
    )
    grid = SiteGrid(
        fuel_type="C2",
        rows=1,
        cols=2,
        cell_size_m=250.0,
        ffmc=90.0,
        bui=60.0,
        wind_kmh=10.0,
        wind_direction_deg=270.0,
        slope_percent=0.0,
        aspect_deg=0.0,
        burnable=np.ones((1, 2), dtype=bool),
    )

    source = prepared.growth_fire_source(
        grid,
        GrowthConfig(ignition_cells=((0, 0),), max_time_min=10.0, snapshot_interval_min=5.0),
        {0: ((0, 0),)},
    )

    assert source.ignitions[0][0].fragment_id == 1
    assert source.ignitions[0][0].area_ha > 0.0


def test_dataset_accepts_an_area_weighted_fragment_support(tmp_path: Path) -> None:
    support = FragmentSupport(
        rows=1,
        cols=1,
        cell_index=np.array([0, 0]),
        fragment_id=np.array([1, 2]),
        weight=np.array([0.25, 0.75]),
    )
    prepared = ProcessDataset.from_directory(_dataset(tmp_path), fragment_grid=support)
    grid = SiteGrid(
        fuel_type="C2",
        rows=1,
        cols=1,
        cell_size_m=250.0,
        ffmc=90.0,
        bui=60.0,
        wind_kmh=10.0,
        wind_direction_deg=270.0,
        slope_percent=0.0,
        aspect_deg=0.0,
        burnable=np.ones((1, 1), dtype=bool),
    )

    source = prepared.growth_fire_source(
        grid,
        GrowthConfig(ignition_cells=((0, 0),), max_time_min=10.0, snapshot_interval_min=5.0),
        {0: ((0, 0),)},
    )

    assert {entry.fragment_id for entry in source.ignitions[0]} == {1, 2}
    assert sum(entry.area_ha for entry in source.ignitions[0]) == pytest.approx(6.25)


def test_dataset_round_trips_a_fragment_support_sidecar(tmp_path: Path) -> None:
    support = FragmentSupport(
        rows=1,
        cols=1,
        cell_index=np.array([0, 0]),
        fragment_id=np.array([1, 2]),
        weight=np.array([0.25, 0.75]),
    )
    prepared = ProcessDataset.from_directory(_dataset(tmp_path), fragment_grid=support)
    written = prepared.write_fragment_support()

    reloaded = ProcessDataset.from_directory(_dataset(tmp_path))

    assert written.name == "fragment_support.npz"
    assert isinstance(reloaded.fragment_grid, FragmentSupport)
    assert reloaded.fragment_grid.rows == 1
    assert reloaded.fragment_grid.cols == 1
    np.testing.assert_allclose(reloaded.fragment_grid.weight, [0.25, 0.75])


def test_dataset_without_support_cannot_write_a_sidecar(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))

    with pytest.raises(ProcessDatasetError, match="no area-weighted"):
        prepared.write_fragment_support()


def test_dataset_rejects_a_fragment_grid_missing_a_fragment(tmp_path: Path) -> None:
    with pytest.raises(ProcessDatasetError, match="missing dataset fragments"):
        ProcessDataset.from_directory(
            _dataset(tmp_path), fragment_grid=np.array([[1, 0]], dtype=np.int32)
        )
    with pytest.raises(ProcessDatasetError, match="two-dimensional integer"):
        ProcessDataset.from_directory(
            _dataset(tmp_path), fragment_grid=np.array([1, 2], dtype=np.int32)
        )
    with pytest.raises(ProcessDatasetError, match="non-negative"):
        ProcessDataset.from_directory(
            _dataset(tmp_path), fragment_grid=np.array([[1, -2]], dtype=np.int32)
        )
    with pytest.raises(ProcessDatasetError, match="fragment_support is missing"):
        ProcessDataset.from_directory(
            _dataset(tmp_path),
            fragment_grid=FragmentSupport(
                rows=1,
                cols=1,
                cell_index=np.array([0]),
                fragment_id=np.array([1]),
                weight=np.array([1.0]),
            ),
        )


def test_dataset_without_a_fragment_grid_rejects_a_growth_source(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path))
    grid = SiteGrid(
        fuel_type="C2",
        rows=1,
        cols=1,
        cell_size_m=250.0,
        ffmc=90.0,
        bui=60.0,
        wind_kmh=10.0,
        wind_direction_deg=270.0,
        slope_percent=0.0,
        aspect_deg=0.0,
        burnable=np.ones((1, 1), dtype=bool),
    )

    with pytest.raises(ProcessDatasetError, match="no fragment_grid"):
        prepared.growth_fire_source(
            grid,
            GrowthConfig(ignition_cells=((0, 0),), max_time_min=10.0, snapshot_interval_min=5.0),
            {0: ((0, 0),)},
        )


def test_dataset_limit_keeps_a_bounded_run(tmp_path: Path) -> None:
    prepared = ProcessDataset.from_directory(_dataset(tmp_path), max_blocks=1)

    assert list(prepared.block_fragments) == [1]
    assert prepared.state.cohorts["fragment_id"].tolist() == [1]


def test_dataset_rejects_a_missing_feature_curve(tmp_path: Path) -> None:
    dataset = _dataset(tmp_path)
    features = pd.read_parquet(dataset / "features.parquet")
    features.loc[:, "curve_id"] = 999
    features.to_parquet(dataset / "features.parquet", index=False)

    with pytest.raises(ProcessDatasetError, match="curve 999"):
        ProcessDataset.from_directory(dataset)


def test_dataset_rejects_a_non_positive_block_limit(tmp_path: Path) -> None:
    with pytest.raises(ProcessDatasetError, match="max_blocks"):
        ProcessDataset.from_directory(_dataset(tmp_path), max_blocks=0)

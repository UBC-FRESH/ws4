"""Tests for the helper seams of the standalone scripts the coverage gate measures."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import prewarm_tiles
import profile_route
import stochastic_source_queue
import train_fire_surrogate
import tune
import validate_search
import validate_tree_mortality
import vri_canopy_scenario
import water_source_capacity

_POLYGON = {"type": "Polygon", "coordinates": [[[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 0.0]]]}


def test_profile_route_load_schedule_groups_and_orders_events(tmp_path: Path) -> None:
    """A schedule CSV becomes one ordered chain per block."""
    path = tmp_path / "schedule.csv"
    path.write_text(
        "block_id,treatment,offset\n2,CC,10\n1,CC,5\n1,CC,0\n",
        encoding="utf-8",
    )
    chains = profile_route.load_schedule(path)
    assert chains == {1: (("CC", 0), ("CC", 5)), 2: (("CC", 10),)}


def test_tune_seeds_parses_a_list_and_refuses_an_empty_one() -> None:
    """The seed list is parsed, and an empty list is an error rather than a silent run."""
    assert tune._seeds("1, 2,3") == [1, 2, 3]
    with pytest.raises(ValueError, match="at least one seed"):
        tune._seeds(" , ")


def test_validate_search_parse_csv_validates_values() -> None:
    """The comma parser drops blanks and rejects unknown choices."""
    assert validate_search._parse_csv("sa, tabu") == ["sa", "tabu"]
    with pytest.raises(ValueError, match="at least one value"):
        validate_search._parse_csv(" , ")
    with pytest.raises(ValueError, match="unknown value"):
        validate_search._parse_csv("sa,nope", allowed=validate_search.ENGINES)


def test_validate_search_as_float_and_stats() -> None:
    """A non-numeric summary value becomes NaN, and the stats summarise a distribution."""
    assert validate_search._as_float(2) == 2.0
    assert validate_search._as_float("nope") != validate_search._as_float("nope")  # NaN
    assert validate_search._stats([]) == {"runs": 0}
    stats = validate_search._stats([1.0, 3.0])
    assert stats["runs"] == 2
    assert stats["best"] == 1.0
    assert stats["worst"] == 3.0


class _FakeRunner:
    """An optimizer stand-in that writes nothing and returns a fixed summary."""

    def __init__(self, summary: dict[str, object]) -> None:
        self.summary = summary

    def run(self, out_dir: Path) -> dict[str, object]:
        """Return the fixed summary.

        Parameters
        ----------
        out_dir : Path
            The directory the harness asked for.

        Returns
        -------
        dict of str to object
            The summary.
        """
        out_dir.mkdir(parents=True, exist_ok=True)
        return self.summary


def test_validate_search_run_validation_reports_bounds(tmp_path: Path) -> None:
    """A fake runner produces records, per-engine stats, bounds and Markdown."""
    summary = {
        "incumbent_objective": 1.5,
        "bound": 1.0,
        "gap": 0.5,
        "bound_status": "optimal",
        "lp_bound": 0.5,
        "lp_gap": 2.0,
        "lp_status": "optimal",
    }
    report = validate_search.run_validation(
        dataset=tmp_path / "dataset",
        targets=tmp_path / "targets.yaml",
        engines=("sa",),
        seeds=(1,),
        iterations=1,
        years=1,
        workdir=tmp_path / "work",
        runner_factory=lambda dataset, config: _FakeRunner(summary),
    )
    records = report["records"]
    assert isinstance(records, list)
    record = records[0]
    assert isinstance(record, dict)
    assert record["engine"] == "sa"
    assert record["bound"] == 1.0
    assert record["lp_bound"] == 0.5
    assert record["zero_penalty"] is False
    summary_by_engine = report["summary"]
    assert isinstance(summary_by_engine, dict)
    sa_stats = summary_by_engine["sa"]
    assert isinstance(sa_stats, dict)
    assert sa_stats["runs"] == 1
    assert "sa" in str(report["markdown"])


def test_validate_search_run_validation_rejects_bad_arguments(tmp_path: Path) -> None:
    """Empty engine or seed lists, and unknown engines, are refused."""

    def factory(dataset: Path, config: object) -> _FakeRunner:
        """Return a runner that never runs anything."""
        return _FakeRunner({})

    with pytest.raises(ValueError, match="at least one engine"):
        validate_search.run_validation(
            dataset=tmp_path / "dataset",
            targets=tmp_path / "targets.yaml",
            engines=(),
            seeds=(1,),
            runner_factory=factory,
        )
    with pytest.raises(ValueError, match="unknown engine"):
        validate_search.run_validation(
            dataset=tmp_path / "dataset",
            targets=tmp_path / "targets.yaml",
            engines=("nope",),
            seeds=(1,),
            runner_factory=factory,
        )
    with pytest.raises(ValueError, match="at least one seed"):
        validate_search.run_validation(
            dataset=tmp_path / "dataset",
            targets=tmp_path / "targets.yaml",
            engines=("sa",),
            seeds=(),
            runner_factory=factory,
        )


def test_vri_canopy_scenario_features_filters_incomplete_polygons() -> None:
    """Only complete VRI forest polygons with a crown closure are kept."""
    payload: dict[str, object] = {
        "features": [
            {"properties": {"BCLCS_LEVEL_1": "V", "CROWN_CLOSURE": 55}, "geometry": _POLYGON},
            "not-a-feature",
            {"properties": [], "geometry": _POLYGON},
            {"properties": {"BCLCS_LEVEL_1": "N", "CROWN_CLOSURE": 10}, "geometry": _POLYGON},
            {"properties": {"BCLCS_LEVEL_1": "V"}, "geometry": _POLYGON},
        ]
    }
    features = vri_canopy_scenario._features(payload)
    assert len(features) == 1
    assert features[0][0] == 55.0


def test_vri_canopy_scenario_features_rejects_unusable_input() -> None:
    """A payload without features, or without a usable polygon, is an error."""
    with pytest.raises(ValueError, match="no feature list"):
        vri_canopy_scenario._features({})
    with pytest.raises(ValueError, match="no complete VRI forest polygons"):
        vri_canopy_scenario._features({"features": []})


def test_prewarm_parse_helpers() -> None:
    """The tile-warmer's parsers accept their documented forms and refuse the rest."""
    assert prewarm_tiles._parse_csv("a, b") == ["a", "b"]
    with pytest.raises(ValueError, match="at least one value"):
        prewarm_tiles._parse_csv(" , ")

    assert prewarm_tiles.parse_zooms("0-2") == (0, 1, 2)
    assert prewarm_tiles.parse_zooms("0,2,2") == (0, 2)
    with pytest.raises(ValueError, match="reversed zoom range"):
        prewarm_tiles.parse_zooms("3-1")
    with pytest.raises(ValueError, match="between 0 and 22"):
        prewarm_tiles.parse_zooms("30")

    assert prewarm_tiles.parse_bbox("1,2,3,4") == (1.0, 2.0, 3.0, 4.0)
    with pytest.raises(ValueError, match="west,south,east,north"):
        prewarm_tiles.parse_bbox("1,2,3")


def test_prewarm_geometry_bounds(tmp_path: Path) -> None:
    """Bounds are read from nested coordinates, and a file without any is an error."""
    good = tmp_path / "geometry.geojson"
    good.write_text(
        '{"type": "FeatureCollection", "features": [{"geometry": {"type": "Polygon", '
        '"coordinates": [[[0.0, 0.0], [2.0, 0.0], [2.0, 3.0], [0.0, 0.0]]]}}]}',
        encoding="utf-8",
    )
    assert prewarm_tiles.geometry_bounds(good) == (0.0, 0.0, 2.0, 3.0)

    empty = tmp_path / "empty.geojson"
    empty.write_text('{"type": "FeatureCollection", "features": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="has no coordinates"):
        prewarm_tiles.geometry_bounds(empty)


def test_prewarm_periods() -> None:
    """The period walk returns one request per year, or per accounting period."""
    assert prewarm_tiles.periods(3, 1) == [(0, None), (1, None), (2, None)]
    assert prewarm_tiles.periods(4, 2) == [(1, 0), (3, 2)]


def test_prewarm_refuses_bad_arguments(tmp_path: Path) -> None:
    """The warmer validates its arguments before it touches the filesystem."""
    with pytest.raises(ValueError, match="unknown layer"):
        prewarm_tiles.prewarm(
            dataset=tmp_path / "dataset",
            runs=tmp_path / "runs",
            geometry=tmp_path / "geometry.geojson",
            tile_cache=tmp_path / "tiles",
            bbox=(0.0, 0.0, 1.0, 1.0),
            layers=("nope",),
        )
    with pytest.raises(ValueError, match="at least one zoom"):
        prewarm_tiles.prewarm(
            dataset=tmp_path / "dataset",
            runs=tmp_path / "runs",
            geometry=tmp_path / "geometry.geojson",
            tile_cache=tmp_path / "tiles",
            bbox=(0.0, 0.0, 1.0, 1.0),
            zooms=(),
        )
    with pytest.raises(ValueError, match="compare layer needs compare_against"):
        prewarm_tiles.prewarm(
            dataset=tmp_path / "dataset",
            runs=tmp_path / "runs",
            geometry=tmp_path / "geometry.geojson",
            tile_cache=tmp_path / "tiles",
            bbox=(0.0, 0.0, 1.0, 1.0),
            layers=("compare",),
        )
    with pytest.raises(ValueError, match="max_tiles must be positive"):
        prewarm_tiles.prewarm(
            dataset=tmp_path / "dataset",
            runs=tmp_path / "runs",
            geometry=tmp_path / "geometry.geojson",
            tile_cache=tmp_path / "tiles",
            bbox=(0.0, 0.0, 1.0, 1.0),
            max_tiles=0,
        )


def test_train_fire_surrogate_mask_iou() -> None:
    """Two empty masks agree perfectly; overlapping masks report their intersection over union."""
    assert train_fire_surrogate._mask_iou(np.zeros(3, dtype=bool), np.zeros(3, dtype=bool)) == 1.0
    first = np.array([True, False])
    second = np.array([True, True])
    assert train_fire_surrogate._mask_iou(first, second) == 0.5


def test_water_source_capacity_refuses_a_non_positive_source_count() -> None:
    """A source count below one is an error, not a division by zero."""
    assert (
        water_source_capacity.minimum_refill_l_min(sorties_per_hour=2.0, payload_l=600.0, sources=1)
        == 20.0
    )
    with pytest.raises(ValueError, match="sources must be positive"):
        water_source_capacity.minimum_refill_l_min(sorties_per_hour=2.0, payload_l=600.0, sources=0)


def test_stochastic_source_queue_percentile_bounds() -> None:
    """The percentile helper refuses a fraction outside [0, 1]."""
    assert stochastic_source_queue.percentile([1.0, 2.0, 3.0], 0.5) == 2.0
    with pytest.raises(ValueError, match=r"fraction must be in \[0, 1\]"):
        stochastic_source_queue.percentile([1.0], 1.5)


def test_validate_tree_mortality_scores_an_empty_frame() -> None:
    """An empty subset reports a null score rather than raising."""
    empty = pd.DataFrame({"observed": [], "predicted": []})
    assert validate_tree_mortality.score(empty) == {
        "n": 0,
        "prevalence": None,
        "auc": None,
        "brier": None,
        "brier_skill": None,
    }

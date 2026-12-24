"""Tests for the state-engine seed handling and the defined-yield candidate filter."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from ws4.build.compiler import build_canonical_dataset
from ws4.cli import (
    _filter_seed,
    _index_fingerprint,
    _parse_time_limit,
    _state_unsupported_options,
)
from ws4.opt.engine import OptimizeConfig, Optimizer
from ws4.opt.model2_index import CandidateIndex
from ws4.sim.engine import Simulator

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


def _index() -> CandidateIndex:
    """A small index: block 1 has two options, block 2 has one, block 3 has none."""
    return CandidateIndex.build(
        {
            1: [(("CC", 0),), (("CC", 10),)],
            2: [(("CC", 20),)],
            3: [],
        }
    )


def test_filter_seed_keeps_published_chains_verbatim() -> None:
    """A seed chain the index does not list is still kept exactly as published."""
    index = _index()
    seed = {1: (("CC", 37),), 2: (("CC", 20), ("CC", 90))}
    kept, stats = _filter_seed(index, seed)
    assert kept == seed
    assert stats == {"seed_blocks": 2, "seed_dropped": 0}


def test_filter_seed_drops_blocks_the_index_cannot_move() -> None:
    """A block with no candidate option, or none at all, is dropped."""
    index = _index()
    kept, stats = _filter_seed(index, {2: (("CC", 20),), 3: (("CC", 5),), 9: (("CC", 5),)})
    assert set(kept) == {2}
    assert stats == {"seed_blocks": 1, "seed_dropped": 2}


def test_filter_seed_drops_empty_chains() -> None:
    """A seed entry with no events carries no schedule and is dropped."""
    index = _index()
    kept, stats = _filter_seed(index, {1: (), 2: (("CC", 20),)})
    assert set(kept) == {2}
    assert stats["seed_dropped"] == 1


def test_index_fingerprint_tracks_dataset_and_horizon(tmp_path: Path) -> None:
    """The fingerprint changes with the dataset contents and with the horizon."""
    first = tmp_path / "a"
    second = tmp_path / "b"
    for root, area in ((first, 1.0), (second, 2.0)):
        root.mkdir()
        pd.DataFrame({"block_id": [1], "area_ha": [area]}).to_parquet(root / "fragments.parquet")
    assert _index_fingerprint(first, 200) == _index_fingerprint(first, 200)
    assert _index_fingerprint(first, 200) != _index_fingerprint(first, 100)
    assert _index_fingerprint(first, 200) != _index_fingerprint(second, 200)


def test_age_is_defined_clamps_beyond_the_table() -> None:
    """Ages beyond the table read the last column, as the curve table does."""
    mask = np.asarray([True, True, False])
    assert Optimizer._age_is_defined(mask, 0) is True
    assert Optimizer._age_is_defined(mask, 2) is False
    assert Optimizer._age_is_defined(mask, 99) is False
    assert Optimizer._age_is_defined(None, 99) is True


def _optimizer(years: int) -> Optimizer:
    """An optimizer shell with only the configuration the chain builder reads."""
    optimizer = Optimizer.__new__(Optimizer)
    optimizer.cfg = OptimizeConfig(years=years)
    return optimizer


def _simulator(tmp_path: Path, treatments: list[tuple[int, str, int, int, int, int]]) -> Simulator:
    """Compile the synthetic fixture with a treatments table.

    Parameters
    ----------
    tmp_path : Path
        The temporary directory.
    treatments : list of tuple
        Each row is ``(track_id, treatment, begin, end, new_track, offset)``.

    Returns
    -------
    Simulator
        A simulator whose resolver reads those windows.
    """
    dataset = build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "compiled"
    )
    frame = pd.DataFrame(
        [
            {
                "track_id": track,
                "treatment": name,
                "begin": begin,
                "end": end,
                "new_track": new_track,
                "offset": offset,
                "relative": 0,
                "retain": 0,
            }
            for track, name, begin, end, new_track, offset in treatments
        ]
    )
    frame.to_parquet(dataset / "treatments.parquet", index=False)
    products = pd.DataFrame(
        [{"track_id": 1, "treatment": "CC", "label": "product.Volume", "curve_id": 2}]
    )
    products.to_parquet(dataset / "products.parquet", index=False)
    return Simulator.from_dataset(dataset)


def test_chains_skip_ages_without_defined_products(tmp_path: Path) -> None:
    """A treatment year whose product curves are undefined is not a candidate."""
    optimizer = _optimizer(100)
    simulator = _simulator(tmp_path, [(1, "CC", 10, 1000, 1, 0)])
    by_track = {1: [("CC", 10, 1000, 1, 0)]}
    defined = {(1, "CC"): np.asarray([True] * 30 + [False] * 71)}
    chains = optimizer._block_chains(simulator, [(1, 0)], by_track, 1, defined)
    years = [chain[0][1] for chain in chains]
    assert years == list(range(10, 30))


def test_chains_keep_every_year_when_products_are_defined(tmp_path: Path) -> None:
    """With no mask the chain builder is unchanged."""
    optimizer = _optimizer(100)
    simulator = _simulator(tmp_path, [(1, "CC", 10, 1000, 1, 0)])
    by_track = {1: [("CC", 10, 1000, 1, 0)]}
    chains = optimizer._block_chains(simulator, [(1, 0)], by_track, 1, None)
    years = [chain[0][1] for chain in chains]
    assert years == list(range(10, 100))


def test_later_rotations_respect_the_defined_mask(tmp_path: Path) -> None:
    """A second rotation is filtered on the track and age it actually reaches."""
    optimizer = _optimizer(200)
    simulator = _simulator(tmp_path, [(1, "CC", 10, 1000, 2, 0), (2, "CC", 10, 1000, 2, 0)])
    by_track = {
        1: [("CC", 10, 1000, 2, 0)],
        2: [("CC", 10, 1000, 2, 0)],
    }
    # Track 1 is defined everywhere; on track 2 only ages below 20 are defined.
    defined = {
        (1, "CC"): np.asarray([True] * 351),
        (2, "CC"): np.asarray([True] * 20 + [False] * 331),
    }
    chains = optimizer._block_chains(simulator, [(1, 0)], by_track, 2, defined)
    second = [(chain[0][1], chain[1][1]) for chain in chains if len(chain) == 2]
    assert second, "expected multi-rotation chains"
    # The second event is priced on track 2 at the age it reaches, so the gap
    # between the two events must stay inside the defined ages of track 2.
    assert all(10 <= later - first < 20 for first, later in second)


def test_parse_time_limit_reads_hours_minutes_seconds() -> None:
    """The state path uses --time-limit as its wall-clock cap."""
    assert _parse_time_limit("01:00:00") == 3600.0
    assert _parse_time_limit("00:00:30") == 30.0
    assert _parse_time_limit("nonsense") is None


def test_the_state_guard_reports_only_what_contradicts_the_state_path() -> None:
    """A parallel request is reported; a default, a single thread and a topology are not."""
    assert _state_unsupported_options({"threads": 8}) == []  # the declared default
    assert _state_unsupported_options({"threads": 1}) == []  # exactly what the state path does
    # topology, patch accounts and route accounts are priced by the move terms now, so the
    # static guard no longer reports them; a configuration the terms cannot price is
    # reported by build_state_terms instead.
    assert _state_unsupported_options({"topology": Path("topology.csv")}) == []
    assert _state_unsupported_options({"patch_accounts": Path("patches.yaml")}) == []

    assert _state_unsupported_options({"threads": 2}) == ["threads"]
    assert _state_unsupported_options({"carbon_package": Path("carbon")}) == ["carbon_package"]

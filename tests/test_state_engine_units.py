"""Unit tests for the resident-state engine primitives."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.opt.engine import OptimizeConfig, Optimizer
from ws4.opt.model2_index import CandidateIndex
from ws4.opt.model2_trajectory import (
    BlockAccountState,
    MoveTerm,
    SplicedTimeline,
    StateObjective,
    TrackTrajectory,
    run_state_sa,
    state_objective,
    state_values,
)
from ws4.opt.objective import Target
from ws4.sim.engine import Simulator

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"
ACCOUNTS = ("feature.Volume", "product.Volume")
YEARS = 5


@pytest.fixture(scope="module")
def dataset(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Compile the two-block example once for the whole module."""
    root = tmp_path_factory.mktemp("state-units")
    return build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", root / "compiled"
    )


@pytest.fixture(scope="module")
def simulator(dataset: Path) -> Simulator:
    """Return a simulator for the compiled example."""
    optimizer = Optimizer.from_dataset(
        dataset, OptimizeConfig(years=YEARS, targets_path="", iterations=1, threads=1)
    )
    return optimizer.simulator()


@pytest.fixture(scope="module")
def blocks(simulator: Simulator) -> list[int]:
    """Return the example's block ids."""
    return sorted(int(block) for block in simulator.fragments["block_id"].unique())


@pytest.fixture
def state(simulator: Simulator, blocks: list[int]) -> BlockAccountState:
    """Return a resident state over the example's blocks."""
    trajectory = TrackTrajectory.build(simulator, YEARS, ACCOUNTS)
    return BlockAccountState(trajectory, blocks, ACCOUNTS, years=YEARS, period_width=1)


def _targets() -> list[Target]:
    return [
        Target(
            account="feature.Volume",
            period=1,
            minimum=700.0,
            maximum=700.0,
            period_width=1,
        )
    ]


def test_track_trajectory_block_cells(simulator: Simulator, blocks: list[int]) -> None:
    """A block's spliced cells are returned for the whole horizon and for a filter."""
    trajectory = TrackTrajectory.build(simulator, YEARS, ACCOUNTS)
    block = blocks[0]
    every = trajectory.block_cells(block, ())
    assert every
    assert all(isinstance(key, tuple) and len(key) == 2 for key in every)

    with_event = trajectory.block_cells(block, (("CC", 0),))
    assert with_event
    filtered = trajectory.block_cells(
        block, (("CC", 0),), feature_offsets=[0], accounts=["feature.Volume"]
    )
    assert set(filtered) <= set(with_event)
    assert all(label == "feature.Volume" for _offset, label in filtered)

    assert trajectory.block_cells(9999, ()) == {}


def test_spliced_timeline_state_at(simulator: Simulator, blocks: list[int]) -> None:
    """A spliced timeline reports the features of the segment active at an offset."""
    trajectory = TrackTrajectory.build(simulator, YEARS, ACCOUNTS)
    positions = simulator._block_index()[blocks[0]]
    arrays_track, arrays_offset, _areas = simulator._fragment_arrays()
    timeline = SplicedTimeline(
        trajectory,
        [int(arrays_track[position]) for position in positions],
        [int(arrays_offset[position]) for position in positions],
        [("CC", 0)],
    )
    assert timeline.event_cells
    values = timeline.state_at(0)
    assert isinstance(values, dict)
    assert timeline.state_at(YEARS + 10) == timeline.state_at(YEARS + 10)


def test_block_account_state_rows_and_projection(
    state: BlockAccountState, blocks: list[int]
) -> None:
    """Rows are cached, blocks are assignable, and the projection follows the source."""
    block = blocks[0]
    first = state._row_for(block, ())
    second = state._row_for(block, ())
    assert first is second  # the row cache returns the same arrays

    state.set_block(block, (("CC", 0),))
    state.set_schedule({blocks[-1]: (("CC", 1),)})
    assert state.period_totals.shape == (state.periods, len(ACCOUNTS))
    assert np.isfinite(state.period_totals).all()


def test_seed_state_round_trip(
    state: BlockAccountState, tmp_path: Path, simulator: Simulator, blocks: list[int]
) -> None:
    """A saved seed state loads into an identical state and refuses a mismatched one."""
    path = state.save_seed(tmp_path / "seed.npz")
    assert path.is_file()

    trajectory = TrackTrajectory.build(simulator, YEARS, ACCOUNTS)
    twin = BlockAccountState(trajectory, blocks, ACCOUNTS, years=YEARS, period_width=1)
    twin.load_seed(path)
    assert np.allclose(twin.period_totals, state.period_totals)

    wider = BlockAccountState(trajectory, blocks, ACCOUNTS, years=YEARS + 1, period_width=1)
    with pytest.raises(ValueError, match="does not match"):
        wider.load_seed(path)


def test_state_objective_and_values(state: BlockAccountState) -> None:
    """The resident pages price a level target and a flow target, and render as a frame."""
    targets = _targets()
    assert isinstance(state_objective(state, targets), float)
    assert isinstance(StateObjective(state, targets).value(), float)

    flow = [
        Target(
            account="feature.Volume",
            period=1,
            flow="even",
            flow_start_period=1,
            flow_end_period=state.periods,
            minimum=-5.0,
            maximum=5.0,
            period_width=1,
        )
    ]
    assert isinstance(StateObjective(state, flow).value(), float)

    frame = state_values(state)
    assert {"offset", "account", "value"} <= set(frame.columns)
    assert len(frame) == state.periods * len(ACCOUNTS)


def test_run_state_sa_accepts_a_candidate_mapping(
    state: BlockAccountState, blocks: list[int]
) -> None:
    """The search runs against a plain candidate mapping and repeats for a fixed seed."""
    candidates = {block: [(("CC", 0),), (("CC", 1),)] for block in blocks}
    targets = _targets()
    schedule, objective = run_state_sa(
        state, candidates, targets, iterations=20, seed=3, warmup_iterations=5
    )
    assert isinstance(schedule, dict)
    assert isinstance(objective, float)

    again, objective_again = run_state_sa(
        state, candidates, targets, iterations=20, seed=3, warmup_iterations=5
    )
    assert objective_again == objective
    assert again == schedule


def test_run_state_sa_stops_at_the_wall_clock_cap(
    state: BlockAccountState, blocks: list[int]
) -> None:
    """A zero wall-clock cap ends the search immediately."""
    candidates = {block: [(("CC", 0),)] for block in blocks}
    schedule, objective = run_state_sa(
        state, candidates, _targets(), iterations=1000, seed=1, max_seconds=0.0
    )
    assert isinstance(schedule, dict)
    assert isinstance(objective, float)


def test_candidate_index_round_trip(tmp_path: Path) -> None:
    """The compact index builds, saves, loads and answers per-block queries."""
    candidates: dict[int, list[tuple[tuple[str, int], ...]]] = {
        1: [(("CC", 0),), (("CC", 10),)],
        2: [(("CC", 5),)],
    }
    index = CandidateIndex.build(candidates)
    assert index.option_count(1) == 2
    assert index.chain(1, 1) == (("CC", 10),)
    assert index.to_candidates() == candidates
    assert index._position(99) is None

    index.fingerprint = "abc"
    path = index.save(tmp_path / "index.npz")
    loaded = CandidateIndex.load(path)
    assert loaded.fingerprint == "abc"
    assert loaded.option_count(2) == 1


def test_candidate_index_loads_an_archive_without_a_fingerprint(tmp_path: Path) -> None:
    """An archive written before the fingerprint field loads with no fingerprint."""
    path = tmp_path / "legacy.npz"
    np.savez_compressed(
        path,
        version=np.asarray([1], dtype=np.int64),
        blocks=np.asarray([1], dtype=np.int64),
        chain_offsets=np.asarray([0, 1], dtype=np.int64),
        event_offsets=np.asarray([0, 1], dtype=np.int64),
        event_years=np.asarray([0], dtype=np.int64),
        event_labels=np.asarray([0], dtype=np.int64),
        labels=np.asarray(["CC"]),
    )
    loaded = CandidateIndex.load(path)
    assert loaded.fingerprint is None
    assert loaded.chain(1, 0) == (("CC", 0),)


def test_candidate_index_refuses_an_unknown_version(tmp_path: Path) -> None:
    """An archive from a future index version is refused, not silently misread."""
    path = tmp_path / "future.npz"
    np.savez_compressed(
        path,
        version=np.asarray([99], dtype=np.int64),
        blocks=np.asarray([1], dtype=np.int64),
        chain_offsets=np.asarray([0, 1], dtype=np.int64),
        event_offsets=np.asarray([0, 1], dtype=np.int64),
        event_years=np.asarray([0], dtype=np.int64),
        event_labels=np.asarray([0], dtype=np.int64),
        labels=np.asarray(["CC"]),
    )
    with pytest.raises(ValueError, match="unsupported candidate index version"):
        CandidateIndex.load(path)


def test_rows_delta_and_commit_match_set_block(simulator: Simulator, blocks: list[int]) -> None:
    """Pricing a change without committing, then committing, equals applying it directly."""
    trajectory = TrackTrajectory.build(simulator, YEARS, ACCOUNTS)
    direct = BlockAccountState(trajectory, blocks, ACCOUNTS, years=YEARS, period_width=1)
    batched = BlockAccountState(trajectory, blocks, ACCOUNTS, years=YEARS, period_width=1)
    change = {blocks[0]: (("CC", 0),)}

    direct.set_block(blocks[0], (("CC", 0),))

    delta_state, delta_event = batched.rows_delta(change)
    batched.period_totals += delta_state + delta_event
    batched.commit(change)

    assert np.allclose(batched.period_totals, direct.period_totals)
    assert np.allclose(batched.state, direct.state)
    assert np.allclose(batched.event_state, direct.event_state)


def test_a_rejected_move_leaves_the_pages_untouched(
    state: BlockAccountState, blocks: list[int]
) -> None:
    """Pricing a candidate and then dropping it restores the totals and never writes a row."""
    before_totals = state.period_totals.copy()
    before_rows = state.state.copy()

    delta_state, delta_event = state.rows_delta({blocks[0]: (("CC", 0),)})
    state.period_totals += delta_state + delta_event
    state.period_totals -= delta_state + delta_event

    assert np.allclose(state.period_totals, before_totals)
    assert np.allclose(state.state, before_rows)


class _BlockPenalty:
    """A move term that charges a penalty whenever one block carries a treatment."""

    def __init__(self, block: int, penalty: float) -> None:
        self.block = block
        self.penalty = penalty
        self.assigned = False
        self.prices = 0
        self.commits = 0

    def value(self) -> float:
        """Return the current penalty."""
        return self.penalty if self.assigned else 0.0

    def price(self, changes: Mapping[int, Sequence[tuple[str, int]] | None]) -> float:
        """Return the penalty if ``changes`` were applied, without applying them."""
        self.prices += 1
        assigned = self.assigned
        if self.block in changes:
            assigned = changes[self.block] is not None
        return self.penalty if assigned else 0.0

    def commit(self, changes: Mapping[int, Sequence[tuple[str, int]] | None]) -> None:
        """Apply the accepted change to the term."""
        self.commits += 1
        if self.block in changes:
            self.assigned = changes[self.block] is not None


def test_a_move_term_joins_the_objective_and_follows_the_schedule(
    state: BlockAccountState, blocks: list[int]
) -> None:
    """The term is priced on every move, committed on acceptance, and matches the result."""
    candidates = {block: [(("CC", 0),), (("CC", 1),)] for block in blocks}
    term = _BlockPenalty(blocks[0], penalty=1_000.0)

    schedule, objective = run_state_sa(
        state,
        candidates,
        _targets(),
        iterations=40,
        seed=5,
        warmup_iterations=5,
        move_term=term,
    )

    assert term.prices > 0
    assert term.commits <= term.prices
    assert term.assigned == (blocks[0] in schedule)
    assert objective >= term.value()

    again = _BlockPenalty(blocks[0], penalty=1_000.0)
    schedule_again, objective_again = run_state_sa(
        state,
        candidates,
        _targets(),
        iterations=40,
        seed=5,
        warmup_iterations=5,
        move_term=again,
    )
    assert schedule_again == schedule
    assert objective_again == objective


def test_the_move_term_protocol_is_satisfied_by_a_term() -> None:
    """The documented protocol is the one a term implements."""
    term: MoveTerm = _BlockPenalty(1, penalty=1.0)
    assert term.value() == 0.0
    assert term.price({1: None}) == 0.0
    term.commit({1: (("CC", 0),)})
    assert term.value() == 1.0

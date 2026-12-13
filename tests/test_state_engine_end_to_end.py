"""End-to-end tests for the default resident-state optimizer engine."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner
from ws4.build.compiler import build_canonical_dataset
from ws4.cli import app

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


def _dataset(tmp_path: Path) -> Path:
    return build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "compiled"
    )


def _targets(tmp_path: Path) -> Path:
    path = tmp_path / "targets.yaml"
    path.write_text(
        "targets:\n"
        "  - account: feature.Volume\n"
        "    period: 1\n"
        "    minimum: 700\n"
        "    maximum: 700\n"
        "    period_width: 1\n",
        encoding="utf-8",
    )
    return path


def test_optimize_defaults_to_the_state_engine(tmp_path: Path) -> None:
    """The default engine is state-sa, and it verifies its own objective."""
    dataset = _dataset(tmp_path)
    out = tmp_path / "opt"
    result = CliRunner().invoke(
        app,
        [
            "optimize",
            "--dataset",
            str(dataset),
            "--targets",
            str(_targets(tmp_path)),
            "--years",
            "5",
            "--iterations",
            "50",
            "--seed",
            "7",
            "--out",
            str(out),
        ],
    )
    assert result.exit_code == 0, result.output
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["engine"] == "state-sa"
    assert summary["exact_match"] is True
    assert summary["seed"] == 7
    assert summary["period_width"] == 1
    assert summary["iterations"] == 50
    for name in (
        "schedule.csv",
        "account_values.csv",
        "product_values.csv",
        "report_targets.csv",
        "report_accounts.csv",
        "ending_inventory.csv",
        "state-watch.json",
    ):
        assert (out / name).is_file(), name


def test_the_state_engine_reuses_a_candidate_index_and_a_seed(tmp_path: Path) -> None:
    """A written candidate index and seed schedule are read back on the next run."""
    dataset = _dataset(tmp_path)
    targets = _targets(tmp_path)
    index = tmp_path / "candidates.npz"
    seed_state = tmp_path / "seed-state.npz"

    schedule = tmp_path / "seed.csv"
    schedule.write_text("block_id,treatment,offset\n1,CC,0\n", encoding="utf-8")

    first = CliRunner().invoke(
        app,
        [
            "optimize",
            "--dataset",
            str(dataset),
            "--targets",
            str(targets),
            "--years",
            "5",
            "--iterations",
            "10",
            "--initial-schedule",
            str(schedule),
            "--candidate-index",
            str(index),
            "--write-seed-state",
            str(seed_state),
            "--out",
            str(tmp_path / "first"),
        ],
    )
    assert first.exit_code == 0, first.output
    assert index.is_file()
    assert seed_state.is_file()
    first_summary = json.loads((tmp_path / "first" / "summary.json").read_text(encoding="utf-8"))
    assert first_summary["index_source"] == "rebuilt"
    assert first_summary["seed_blocks"] == 1

    second = CliRunner().invoke(
        app,
        [
            "optimize",
            "--dataset",
            str(dataset),
            "--targets",
            str(targets),
            "--years",
            "5",
            "--iterations",
            "10",
            "--candidate-index",
            str(index),
            "--seed-state",
            str(seed_state),
            "--out",
            str(tmp_path / "second"),
        ],
    )
    assert second.exit_code == 0, second.output
    second_summary = json.loads((tmp_path / "second" / "summary.json").read_text(encoding="utf-8"))
    assert second_summary["index_source"] == "cache"
    assert second_summary["exact_match"] is True


def test_the_legacy_engine_is_still_available(tmp_path: Path) -> None:
    """``--engine sa`` still runs the operator-registry metaheuristic."""
    dataset = _dataset(tmp_path)
    out = tmp_path / "legacy"
    result = CliRunner().invoke(
        app,
        [
            "optimize",
            "--engine",
            "sa",
            "--dataset",
            str(dataset),
            "--targets",
            str(_targets(tmp_path)),
            "--years",
            "5",
            "--iterations",
            "10",
            "--threads",
            "1",
            "--out",
            str(out),
        ],
    )
    assert result.exit_code == 0, result.output
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["metaheuristic"] == "sa"


def test_a_mixed_period_width_is_refused(tmp_path: Path) -> None:
    """The state engine prices one period width at a time and says so."""
    dataset = _dataset(tmp_path)
    targets = tmp_path / "mixed.yaml"
    targets.write_text(
        "targets:\n"
        "  - account: feature.Volume\n"
        "    period: 1\n"
        "    minimum: 700\n"
        "    period_width: 1\n"
        "  - account: feature.Volume\n"
        "    period: 1\n"
        "    minimum: 700\n"
        "    period_width: 5\n",
        encoding="utf-8",
    )
    result = CliRunner().invoke(
        app,
        [
            "optimize",
            "--dataset",
            str(dataset),
            "--targets",
            str(targets),
            "--years",
            "10",
            "--iterations",
            "5",
            "--out",
            str(tmp_path / "mixed"),
        ],
    )
    # The rendered usage panel wraps and truncates the message, so the CLI test only
    # checks that the run is refused.
    assert result.exit_code != 0


def test_the_state_engine_refuses_options_it_cannot_honour(tmp_path: Path) -> None:
    """A constraint or parallel-search option the state path cannot honour is refused."""
    dataset = _dataset(tmp_path)
    result = CliRunner().invoke(
        app,
        [
            "optimize",
            "--dataset",
            str(dataset),
            "--targets",
            str(_targets(tmp_path)),
            "--years",
            "5",
            "--iterations",
            "5",
            "--threads",
            "2",
            "--out",
            str(tmp_path / "refused"),
        ],
    )
    # The message is asserted in tests/test_state_seed_and_candidates.py; the rendered
    # usage panel wraps and truncates it, so the CLI test only checks the refusal.
    assert result.exit_code != 0

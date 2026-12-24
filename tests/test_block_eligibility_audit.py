"""Unit tests for the whole-block eligibility audit script."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pandas as pd
import pytest
from ws4.build.compiler import build_canonical_dataset
from ws4.sim.engine import Simulator

import block_eligibility_audit as audit

_FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


def _dataset(tmp_path: Path) -> Path:
    """Compile the synthetic fixture with three blocks of mixed status."""
    dataset = build_canonical_dataset(
        _FIXTURE / "recipe.xml", _FIXTURE / "fragments.csv", tmp_path / "compiled"
    )
    pd.DataFrame(
        [
            {
                "track_id": 1,
                "treatment": "CC",
                "begin": 40,
                "end": 50,
                "new_track": 2,
                "offset": 0,
                "relative": 0,
                "retain": 0,
            },
            {
                "track_id": 2,
                "treatment": "FT",
                "begin": 40,
                "end": 50,
                "new_track": 2,
                "offset": 0,
                "relative": 0,
                "retain": 0,
            },
        ]
    ).to_parquet(dataset / "treatments.parquet", index=False)
    pd.DataFrame(
        [
            {
                "track_id": 1,
                "treatment": "CC",
                "label": "product.HarvestedVolume.managed.Total.CC",
                "curve_id": 2,
            },
            {
                "track_id": 2,
                "treatment": "CC",
                "label": "product.HarvestedVolume.managed.Total.CC",
                "curve_id": 2,
            },
        ]
    ).to_parquet(dataset / "products.parquet", index=False)
    pd.DataFrame(
        [
            {"fragment_id": 1, "block_id": 1, "area_ha": 3.0, "age": 40, "track_id": 1},
            {"fragment_id": 2, "block_id": 1, "area_ha": 2.0, "age": 60, "track_id": 1},
            {"fragment_id": 3, "block_id": 2, "area_ha": 3.0, "age": 40, "track_id": 1},
            {"fragment_id": 4, "block_id": 2, "area_ha": 1.0, "age": 40, "track_id": 2},
            {"fragment_id": 5, "block_id": 3, "area_ha": 4.0, "age": 40, "track_id": 1},
        ]
    ).to_parquet(dataset / "fragments.parquet", index=False)
    return dataset


def test_block_status_classifies_operable_mixed_and_missing(tmp_path: Path) -> None:
    """A block's managed part is operable only when every managed fragment is."""
    simulator = Simulator.from_dataset(_dataset(tmp_path))
    fragments = audit.block_fragments(simulator)
    assert len(fragments) == 3
    rows = audit.block_status(simulator, fragments, "CC")
    by_block = {row["block_id"]: row for row in rows}
    assert by_block[1]["operable"] is False
    assert by_block[1]["veto"] == "outside"
    assert by_block[1]["inoperable_fragment_area_ha"] == 2.0
    assert by_block[2]["operable"] is False
    assert by_block[2]["veto"] == "absent"
    assert by_block[2]["managed_area_ha"] == 4.0
    assert by_block[3]["operable"] is True
    assert by_block[3]["operable_fragment_area_ha"] == 4.0


def test_summarise_counts_blocks_and_areas_by_class(tmp_path: Path) -> None:
    """The summary separates operable, vetoed managed area, and mixed-status blocks."""
    simulator = Simulator.from_dataset(_dataset(tmp_path))
    rows = audit.block_status(simulator, audit.block_fragments(simulator), "CC")
    summary = audit.summarise(rows)
    assert summary["blocks"] == 3
    assert summary["blocks_operable"] == 1
    assert summary["blocks_vetoed"] == 2
    assert summary["blocks_unmanaged"] == 0
    assert summary["blocks_vetoed_age"] == 1
    assert summary["blocks_vetoed_missing"] == 1
    assert summary["blocks_mixed_status"] == 2
    assert summary["area_total_ha"] == 13.0
    assert summary["area_managed_ha"] == 13.0
    assert summary["area_unmanaged_ha"] == 0.0
    assert summary["area_operable_ha"] == 4.0
    assert summary["area_vetoed_ha"] == 9.0


def test_veto_examples_list_fragments_and_windows(tmp_path: Path) -> None:
    """Each refused block is listed fragment by fragment with its window and status."""
    simulator = Simulator.from_dataset(_dataset(tmp_path))
    fragments = audit.block_fragments(simulator)
    rows = audit.block_status(simulator, fragments, "CC")
    examples = audit.veto_examples(simulator, fragments, "CC", rows, 2)
    assert {row["block_id"] for row in examples} == {1, 2}
    first = [row for row in examples if row["block_id"] == 1]
    assert {row["fragment_id"] for row in first} == {1, 2}
    eligible = next(row for row in first if row["fragment_id"] == 1)
    assert eligible["status"] == "single"
    assert eligible["window_begin"] == "40"
    assert eligible["managed"] is True
    missing = next(row for row in examples if row["fragment_id"] == 4)
    assert missing["window_begin"] == ""
    assert missing["status"] == "absent"
    assert missing["managed"] is True


def test_replay_schedule_refuses_the_inoperable_block(tmp_path: Path) -> None:
    """A schedule naming a refused block produces no product and reports the refused area."""
    dataset = _dataset(tmp_path)
    schedule = tmp_path / "schedule.csv"
    pd.DataFrame([(1, "CC", 0)], columns=["block_id", "treatment", "offset"]).to_csv(
        schedule, index=False
    )
    result = audit.replay_schedule(Simulator.from_dataset(dataset), schedule, 10, tmp_path / "run")
    assert result["refused_area_ha"] == 5.0
    assert result["treated_area_ha"] == 0.0
    assert result["harvested_volume_m3"] == 0.0
    assert result["decade1_m3"] == 0.0
    assert result["spatial_checks"] == "unavailable"
    assert result["opening_violations"] == "unavailable"
    assert result["green_up_violations"] == "unavailable"


def test_replay_schedule_checks_spatial_constraints_with_topology(tmp_path: Path) -> None:
    """With a topology the replay reports realized opening and green-up violations."""
    dataset = _dataset(tmp_path)
    schedule = tmp_path / "schedule.csv"
    pd.DataFrame(
        [(3, "CC", 0), (4, "CC", 0)],
        columns=["block_id", "treatment", "offset"],
    ).to_csv(schedule, index=False)
    topology = tmp_path / "topology.csv"
    topology.write_text("src_block,dst_block,distance_m\n3,4,10\n", encoding="utf-8")
    # Add a 50 ha eligible block 4 adjacent to block 3 (4 ha): the opening exceeds 40 ha and
    # treating both in year 0 violates green-up.
    fragments = pd.read_parquet(dataset / "fragments.parquet")
    extra = pd.DataFrame(
        [{"fragment_id": 6, "block_id": 4, "area_ha": 50.0, "age": 40, "track_id": 1}]
    )
    pd.concat([fragments, extra], ignore_index=True).to_parquet(
        dataset / "fragments.parquet", index=False
    )
    result = audit.replay_schedule(
        Simulator.from_dataset(dataset), schedule, 10, tmp_path / "run", topology=topology
    )
    assert result["treated_area_ha"] == 54.0
    assert result["spatial_checks"] == "performed"
    assert result["opening_violations"] == 1
    assert result["green_up_violations"] == 1


def test_replay_schedule_retains_a_partial_final_period(tmp_path: Path) -> None:
    """Harvest in the final partial period is counted in the total and its period bucket."""
    dataset = _dataset(tmp_path)
    fragments = pd.read_parquet(dataset / "fragments.parquet")
    extra = pd.DataFrame(
        [{"fragment_id": 6, "block_id": 4, "area_ha": 2.0, "age": 30, "track_id": 1}]
    )
    pd.concat([fragments, extra], ignore_index=True).to_parquet(
        dataset / "fragments.parquet", index=False
    )
    schedule = tmp_path / "schedule.csv"
    pd.DataFrame([(4, "CC", 12)], columns=["block_id", "treatment", "offset"]).to_csv(
        schedule, index=False
    )
    result = audit.replay_schedule(Simulator.from_dataset(dataset), schedule, 15, tmp_path / "run")
    # At year 12 the age is 42; the product curve is 0 at 0, 120 at 40 and 220 at 80
    # (125 ha-equivalent m3 per ha at 42), so 2 ha yields 250 m3 in the partial second period.
    assert result["complete_periods"] == 1
    assert result["decade1_m3"] == 0.0
    assert result["decade2_m3"] == pytest.approx(250.0)
    assert result["harvested_volume_m3"] == pytest.approx(250.0)


def test_main_writes_the_tables(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The command line writes the summary, the block table, the examples and the replay."""
    dataset = _dataset(tmp_path)
    manifest = tmp_path / "portfolio.csv"
    schedule = tmp_path / "sched.csv"
    pd.DataFrame([(3, "CC", 0)], columns=["block_id", "treatment", "offset"]).to_csv(
        schedule, index=False
    )
    manifest.write_text(
        "candidate,spatial,band_m3,schedule\nX,open,480.0,sched.csv\n", encoding="utf-8"
    )
    out = tmp_path / "audit"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "block_eligibility_audit.py",
            "--dataset",
            str(dataset),
            "--out",
            str(out),
            "--portfolio",
            str(manifest),
            "--years",
            "10",
        ],
    )
    audit.main()
    summary = list(csv.DictReader((out / "block_eligibility_summary.csv").open(encoding="utf-8")))
    assert int(summary[0]["blocks_operable"]) == 1
    assert (out / "block_eligibility_by_block_CC.csv").is_file()
    assert (out / "block_veto_examples.csv").is_file()
    replay = list(csv.DictReader((out / "old_schedules_replay.csv").open(encoding="utf-8")))
    assert replay[0]["candidate"] == "X"
    assert float(replay[0]["treated_area_ha"]) == 4.0
    assert float(replay[0]["decade1_m3"]) == pytest.approx(480.0)
    assert replay[0]["decades_within_band"] == "True"
    assert replay[0]["spatial_checks"] == "unavailable"
    assert replay[0]["opening_violations"] == "unavailable"
    assert replay[0]["green_up_violations"] == "unavailable"

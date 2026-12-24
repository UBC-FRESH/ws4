#!/usr/bin/env python3
r"""Audit whole-block treatment eligibility on the managed part and replay schedules.

For one compiled dataset this script reports, at the base year, which blocks are operable for a
treatment under the whole-block rule and why the others are refused, with fragment-level
evidence for the refused blocks. Treatment eligibility is tested on the block's managed part:
fragments on a track that offers at least one compiled treatment. Fragments on a track with no
treatments are the unmanaged part, are outside the intersection and are reported separately.
When a portfolio manifest is given it replays every schedule under the same rule and reports the
refused area, the products, the decadal harvest against the band, and the realized opening and
green-up violations when a topology is supplied. Without a topology the spatial checks are
reported as unavailable, never as zero. Product volume is summed over the whole horizon; a final
partial period (when ``years`` is not a multiple of ten) is retained in its period bucket and in
``harvested_volume_m3`` and is excluded from the full-decade band check (``complete_periods``
full decades participate).

Command-line usage::

    python scripts/block_eligibility_audit.py --dataset path/to/subset --out path/to/audit \\
        --portfolio path/to/portfolio.csv --topology path/to/topology.csv --years 30 \\
        --examples 40
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from ws4.sim.engine import Simulator
from ws4.sim.treatment_windows import BLOCK, ELIGIBLE_STATUSES

HARVEST_ACCOUNT: str = "product.HarvestedVolume.managed.Total.CC"
PERIOD_WIDTH: int = 10
BAND: float = 0.05
MAX_OPENING_HA: float = 40.0
MIN_GREEN_UP_YEARS: int = 10


def _num(value: object) -> float:
    """Return a float from a row value.

    Parameters
    ----------
    value : object
        The candidate value.

    Returns
    -------
    float
        The float value.
    """
    return float(str(value))


def _int(value: object) -> int:
    """Return an integer from a row value.

    Parameters
    ----------
    value : object
        The candidate value.

    Returns
    -------
    int
        The integer value.
    """
    return int(str(value))


def read_rows(path: Path) -> list[dict[str, str]]:
    """Read a CSV into row mappings.

    Parameters
    ----------
    path : Path
        The CSV file.

    Returns
    -------
    list of dict of str to str
        The rows.
    """
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def treatment_labels(simulator: Simulator) -> list[str]:
    """Return the treatment labels of a compiled dataset.

    Parameters
    ----------
    simulator : Simulator
        The simulator.

    Returns
    -------
    list of str
        The sorted labels.
    """
    return sorted({str(value) for value in simulator.treatments["treatment"].unique()})


def block_fragments(simulator: Simulator) -> dict[int, list[tuple[int, float, int, int]]]:
    """Return each block's fragments as ``(fragment_id, area_ha, age, track_id)``.

    Parameters
    ----------
    simulator : Simulator
        The simulator.

    Returns
    -------
    dict of int to list of tuple
        The fragments of each block.
    """
    rows: dict[int, list[tuple[int, float, int, int]]] = defaultdict(list)
    frame = simulator.fragments
    for row in frame.itertuples(index=False):
        rows[int(str(row.block_id))].append(
            (
                int(str(row.fragment_id)),
                float(str(row.area_ha)),
                int(str(row.age)),
                int(str(row.track_id)),
            )
        )
    return dict(rows)


def block_status(
    simulator: Simulator, fragments: dict[int, list[tuple[int, float, int, int]]], label: str
) -> list[dict[str, object]]:
    """Classify every block for one treatment on its managed part.

    Parameters
    ----------
    simulator : Simulator
        The simulator, in its initial state.
    fragments : dict of int to list of tuple
        The fragments of each block.
    label : str
        The treatment name.

    Returns
    -------
    list of dict of str to object
        One row per block: its total, managed and unmanaged area, whether its managed part is
        operable, and the veto reasons from its managed fragments. A block with no managed
        area has ``veto = 'unmanaged'`` and is not operable.
    """
    rows: list[dict[str, object]] = []
    for block in sorted(fragments):
        members = fragments[block]
        area = sum(member[1] for member in members)
        managed_members = [member for member in members if member[3] in simulator._managed_tracks]
        managed_area = sum(member[1] for member in managed_members)
        unmanaged_area = area - managed_area
        operable_area = 0.0
        reasons: set[str] = set()
        for _fragment, fragment_area, age, track in managed_members:
            status = simulator._status_for(track, label, age)
            if status in ELIGIBLE_STATUSES:
                operable_area += fragment_area
            else:
                reasons.add(status)
        veto = "unmanaged" if not managed_members else ";".join(sorted(reasons))
        rows.append(
            {
                "block_id": block,
                "fragments": len(members),
                "area_ha": round(area, 6),
                "managed_area_ha": round(managed_area, 6),
                "unmanaged_area_ha": round(unmanaged_area, 6),
                "treatment": label,
                "operable": bool(managed_members) and not reasons,
                "veto": veto,
                "operable_fragment_area_ha": round(operable_area, 6),
                "inoperable_fragment_area_ha": round(managed_area - operable_area, 6),
                "unmanaged_fragment_area_ha": round(unmanaged_area, 6),
            }
        )
    return rows


def veto_examples(
    simulator: Simulator,
    fragments: dict[int, list[tuple[int, float, int, int]]],
    label: str,
    status_rows: list[dict[str, object]],
    limit: int,
) -> list[dict[str, object]]:
    """Return fragment-level evidence for the first refused blocks.

    Parameters
    ----------
    simulator : Simulator
        The simulator.
    fragments : dict of int to list of tuple
        The fragments of each block.
    label : str
        The treatment name.
    status_rows : list of dict of str to object
        The block classification.
    limit : int
        The most refused blocks to list.

    Returns
    -------
    list of dict of str to object
        One row per fragment of each listed refused block.
    """
    refused = [row for row in status_rows if not row["operable"] and row["veto"] != "unmanaged"][
        : max(0, limit)
    ]
    windows = simulator._treatment_windows
    rows: list[dict[str, object]] = []
    for status_row in refused:
        block = _int(status_row["block_id"])
        for fragment, area, age, track in fragments[block]:
            status = simulator._status_for(track, label, age)
            bounds = windows.windows(track, label) if windows is not None else ()
            rows.append(
                {
                    "block_id": block,
                    "fragment_id": fragment,
                    "area_ha": round(area, 6),
                    "age": age,
                    "track_id": track,
                    "managed": track in simulator._managed_tracks,
                    "treatment": label,
                    "window_begin": ";".join(str(window.begin) for window in bounds),
                    "window_end": ";".join(str(window.end) for window in bounds),
                    "status": status,
                    "veto": str(status_row["veto"]),
                }
            )
    return rows


def summarise(rows: list[dict[str, object]]) -> dict[str, object]:
    """Summarise the block classification of one treatment.

    Parameters
    ----------
    rows : list of dict of str to object
        The block classification.

    Returns
    -------
    dict of str to object
        Counts and areas by class.
    """
    total_area = sum(_num(row["area_ha"]) for row in rows)
    managed_area = sum(_num(row["managed_area_ha"]) for row in rows)
    unmanaged_area = sum(_num(row["unmanaged_area_ha"]) for row in rows)
    operable = [row for row in rows if row["operable"]]
    unmanaged = [row for row in rows if str(row["veto"]) == "unmanaged"]
    vetoed = [row for row in rows if not row["operable"] and str(row["veto"]) != "unmanaged"]
    mixed = [
        row
        for row in rows
        if 0.0 < _num(row["operable_fragment_area_ha"]) < _num(row["managed_area_ha"])
    ]
    return {
        "treatment": rows[0]["treatment"] if rows else "",
        "blocks": len(rows),
        "blocks_operable": len(operable),
        "blocks_vetoed": len(vetoed),
        "blocks_unmanaged": len(unmanaged),
        "blocks_vetoed_missing": sum(1 for row in vetoed if "absent" in str(row["veto"])),
        "blocks_vetoed_age": sum(1 for row in vetoed if "outside" in str(row["veto"])),
        "blocks_vetoed_conflict": sum(1 for row in vetoed if "conflict" in str(row["veto"])),
        "blocks_mixed_status": len(mixed),
        "area_total_ha": round(total_area, 3),
        "area_managed_ha": round(managed_area, 3),
        "area_unmanaged_ha": round(unmanaged_area, 3),
        "area_operable_ha": round(sum(_num(row["managed_area_ha"]) for row in operable), 3),
        "area_vetoed_ha": round(sum(_num(row["managed_area_ha"]) for row in vetoed), 3),
    }


def replay_schedule(
    simulator: Simulator,
    schedule: Path,
    years: int,
    out_dir: Path,
    topology: Path | None = None,
) -> dict[str, object]:
    """Replay one schedule under the whole-block rule and summarise the outcome.

    Parameters
    ----------
    simulator : Simulator
        A fresh simulator in its initial state.
    schedule : Path
        The schedule CSV.
    years : int
        The horizon.
    out_dir : Path
        The run directory to write.
    topology : Path or None, optional
        The pinned block topology. When given, the opening and green-up constraints are checked
        against it; otherwise the spatial checks are reported as unavailable, not as zero.

    Returns
    -------
    dict of str to object
        Refused and treated areas, the harvested volume over the whole horizon, the full-decade
        and any partial-period harvests, the spatial check status and the opening and green-up
        violations of the treated blocks.
    """
    run_options: dict[str, object] = {
        "schedule_csv": schedule,
        "years": years,
        "out_dir": out_dir,
        "treatment_report": out_dir / "treatment_report.csv",
        "max_opening_ha": MAX_OPENING_HA,
        "min_green_up_years": MIN_GREEN_UP_YEARS,
    }
    if topology is not None:
        run_options["topology_csv"] = topology
    simulator.run(**run_options)  # type: ignore[arg-type]
    areas: dict[str, float] = defaultdict(float)
    for row in read_rows(out_dir / "treatment_report.csv"):
        for key, value in row.items():
            if key.endswith("_area_ha") and value:
                areas[key] += float(value)
    periods = (max(0, years) + PERIOD_WIDTH - 1) // PERIOD_WIDTH
    decades = [0.0] * periods
    for row in read_rows(out_dir / "product_values.csv"):
        if row["account"] != HARVEST_ACCOUNT:
            continue
        offset = int(row["offset"])
        index = offset // PERIOD_WIDTH
        if 0 <= offset < years and 0 <= index < periods:
            decades[index] += float(row["value"])
    violations = out_dir / "spatial_violations.csv"
    if topology is not None and violations.is_file():
        spatial_checks = "performed"
        opening_count = 0
        green_up_count = 0
        for row in read_rows(violations):
            kind = str(row.get("kind", row.get("rule", "")))
            if "opening" in kind:
                opening_count += 1
            elif "green" in kind:
                green_up_count += 1
        openings: object = opening_count
        green_up: object = green_up_count
    else:
        spatial_checks = "unavailable"
        openings = "unavailable"
        green_up = "unavailable"
    return {
        "scheduled_area_ha": round(areas["scheduled_area_ha"], 3),
        "treated_area_ha": round(areas["treated_area_ha"], 3),
        "refused_area_ha": round(areas["block_refused_area_ha"], 3),
        "unmanaged_area_ha": round(areas["unmanaged_area_ha"], 3),
        "managed_area_ha": round(areas["managed_area_ha"], 3),
        "ineligible_managed_area_ha": round(areas["ineligible_managed_area_ha"], 3),
        "harvested_volume_m3": round(sum(decades), 3),
        "complete_periods": max(0, years) // PERIOD_WIDTH,
        **{f"decade{index + 1}_m3": round(value, 1) for index, value in enumerate(decades)},
        "spatial_checks": spatial_checks,
        "opening_violations": openings,
        "green_up_violations": green_up,
    }


def main() -> None:
    """Write the audit tables for one dataset and an optional portfolio.

    Returns
    -------
    None
        The tables are written to the output directory.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path, help="compiled dataset directory")
    parser.add_argument("--out", required=True, type=Path, help="output directory")
    parser.add_argument("--portfolio", type=Path, default=None, help="portfolio manifest CSV")
    parser.add_argument(
        "--topology",
        type=Path,
        default=None,
        help="block topology CSV for realized opening and green-up checks",
    )
    parser.add_argument("--years", type=int, default=30, help="replay horizon")
    parser.add_argument("--examples", type=int, default=40, help="refused blocks to list")
    parser.add_argument(
        "--replay-dir",
        type=Path,
        default=None,
        help="directory for the replay runs; defaults to the output directory",
    )
    args = parser.parse_args()

    simulator = Simulator.from_dataset(args.dataset)
    fragments = block_fragments(simulator)
    args.out.mkdir(parents=True, exist_ok=True)

    summaries: list[dict[str, object]] = []
    examples: list[dict[str, object]] = []
    for label in treatment_labels(simulator):
        rows = block_status(simulator, fragments, label)
        summaries.append(summarise(rows))
        examples.extend(veto_examples(simulator, fragments, label, rows, args.examples))
        with (args.out / f"block_eligibility_by_block_{label}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    with (args.out / "block_eligibility_summary.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summaries[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summaries)
    if examples:
        with (args.out / "block_veto_examples.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(examples[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(examples)

    print(f"blocks {len(fragments)} -> {args.out / 'block_eligibility_summary.csv'}")
    for row in summaries:
        print(
            f"  {row['treatment']}: operable {row['blocks_operable']} of {row['blocks']} blocks, "
            f"area {row['area_operable_ha']} of {row['area_total_ha']} ha; "
            f"vetoed missing {row['blocks_vetoed_missing']}, age {row['blocks_vetoed_age']}, "
            f"mixed {row['blocks_mixed_status']}"
        )

    if args.portfolio is None:
        return
    manifest = read_rows(args.portfolio)
    replay_rows: list[dict[str, object]] = []
    for entry in manifest:
        candidate = entry["candidate"]
        schedule = args.portfolio.parent / entry["schedule"]
        band = float(entry.get("band_m3", 0.0) or 0.0)
        fresh = Simulator.from_dataset(args.dataset, treatment_eligibility=BLOCK)
        replay_root = args.out if args.replay_dir is None else args.replay_dir
        result = replay_schedule(
            fresh,
            schedule,
            args.years,
            replay_root / f"replay_{candidate}",
            topology=args.topology,
        )
        complete_periods = int(str(result["complete_periods"]))
        within = [
            band * (1.0 - BAND) <= _num(result[f"decade{index + 1}_m3"]) <= band * (1.0 + BAND)
            for index in range(complete_periods)
        ]
        replay_rows.append(
            {
                "candidate": candidate,
                "spatial": entry.get("spatial", ""),
                "band_m3": round(band, 1),
                "band_periods_checked": complete_periods,
                **result,
                "decades_within_band": all(within),
            }
        )
        print(
            f"  {candidate:<20} treated {result['treated_area_ha']:>8.1f} ha "
            f"refused {result['refused_area_ha']:>8.1f} ha "
            f"harvest {result['harvested_volume_m3']:>10,.0f} m3 "
            f"within band {all(within)}"
        )
    with (args.out / "old_schedules_replay.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(replay_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(replay_rows)
    print(f"replayed {len(replay_rows)} schedules -> {args.out / 'old_schedules_replay.csv'}")


if __name__ == "__main__":
    main()

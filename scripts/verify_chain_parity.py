#!/usr/bin/env python3
"""Compare the per-block chain prediction with an independent full replay of one schedule.

The optimizer prices a candidate by summing per-block chain values, so its prediction is only
right when (a) each chain helper returns what the replay records for that block and (b) blocks do
not interact. This script checks both against one full replay of the same schedule, under a named
eligibility policy, and writes the residuals.

It compares four things:

- **product accounts** - the sum over blocks of ``block_chain_products`` against the replay;
- **feature accounts** - the sum over blocks of ``block_chain`` against the replay;
- **treatment areas** - a block-isolated walk that resolves each fragment's treatment with the
  shared resolver, against the replay's per-block treatment report;
- **final state** - that same walk's final track and age per fragment, against the replay.

Command-line usage::

    python scripts/verify_chain_parity.py --dataset runtime/subset_1000 \
        --schedule experiments/portfolio/sched_L120-open-s42.csv --years 30 \
        --eligibility strict --out /tmp/parity.csv
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path
from typing import TypeVar

import numpy as np
import pandas as pd
from ws4.sim.engine import Simulator

_Key = TypeVar("_Key")


def read_schedule(path: Path) -> pd.DataFrame:
    """Read a schedule CSV.

    Parameters
    ----------
    path : Path
        The schedule file.

    Returns
    -------
    pandas.DataFrame
        The schedule, with ``block_id``, ``treatment``, and ``offset`` columns.
    """
    return pd.read_csv(path)


def chains_of(schedule: pd.DataFrame) -> dict[int, list[tuple[str, int]]]:
    """Return each block's chain in schedule order.

    Parameters
    ----------
    schedule : pandas.DataFrame
        The schedule.

    Returns
    -------
    dict of int to list of tuple of (str, int)
        The treatments and years of each block, in the order the file lists them.
    """
    chains: dict[int, list[tuple[str, int]]] = defaultdict(list)
    for row in schedule.itertuples(index=False):
        chains[int(str(row.block_id))].append((str(row.treatment), int(str(row.offset))))
    return dict(chains)


def predicted_cells(
    simulator: Simulator, chains: dict[int, list[tuple[str, int]]], years: int
) -> tuple[dict[tuple[int, str], float], dict[tuple[int, str], float]]:
    """Return the predicted product and feature cells of every block.

    Parameters
    ----------
    simulator : Simulator
        The simulator, in its initial state.
    chains : dict of int to list of tuple of (str, int)
        Each block's chain.
    years : int
        The horizon.

    Returns
    -------
    tuple of (dict of (int, str) to float, dict of (int, str) to float)
        The summed product cells and the summed feature cells.
    """
    products: dict[tuple[int, str], float] = defaultdict(float)
    features: dict[tuple[int, str], float] = defaultdict(float)
    product_labels = simulator._product_labels
    # Every block contributes: an untreated block contributes its empty-chain base, which is what
    # makes the sum comparable with a replay of the whole estate.
    for block in simulator._block_index():
        chain = chains.get(int(block), [])
        for cell, value in simulator.block_chain_products(block, chain).items():
            products[cell] += value
        for cell, value in simulator.block_chain(block, chain, years).items():
            if cell[1] in product_labels:
                products[cell] += 0.0  # keep the key so a missing cell is a difference, not a gap
            else:
                features[cell] += value
    return dict(products), dict(features)


def replayed_cells(
    simulator: Simulator, schedule: pd.DataFrame, years: int
) -> dict[tuple[int, str], float]:
    """Return the account cells an independent full replay records.

    Parameters
    ----------
    simulator : Simulator
        The simulator, in its initial state.
    schedule : pandas.DataFrame
        The schedule.
    years : int
        The horizon.

    Returns
    -------
    dict of (int, str) to float
        The value of each account cell, products included.
    """
    values = simulator.simulate(schedule, years)
    cells: dict[tuple[int, str], float] = defaultdict(float)
    for row in values.itertuples(index=False):
        cells[(int(str(row.offset)), str(row.account))] += float(str(row.value))
    return dict(cells)


def isolated_walk(
    simulator: Simulator, chains: dict[int, list[tuple[str, int]]], years: int
) -> tuple[dict[str, float], dict[int, tuple[int, int]]]:
    """Resolve every block's chain on its own fragments, without a replay.

    Parameters
    ----------
    simulator : Simulator
        The simulator, in its initial state.
    chains : dict of int to list of tuple of (str, int)
        Each block's chain.
    years : int
        The horizon.

    Returns
    -------
    tuple of (dict of str to float, dict of int to tuple of (int, int))
        The summed areas by reason, and each fragment's final track and age.
    """
    arrays_track, arrays_offset, _areas = simulator._fragment_arrays()
    fragment_ids_all = simulator.fragments["fragment_id"].to_numpy()
    fragment_areas = simulator.fragments["area_ha"].to_numpy()
    areas: dict[str, float] = defaultdict(float)
    state: dict[int, tuple[int, int]] = {}
    for block, positions in simulator._block_index().items():
        chain = chains.get(int(block), [])
        tracks = [int(arrays_track[position]) for position in positions]
        ages = [int(arrays_offset[position]) for position in positions]
        fragment_ids = [int(fragment_ids_all[position]) for position in positions]
        block_area = [float(fragment_areas[position]) for position in positions]
        by_year: dict[int, list[str]] = defaultdict(list)
        for treatment, year in chain:
            by_year[int(year)].append(str(treatment))
        cursor = 0
        for year in sorted(by_year):
            if year >= years:
                break
            # Every fragment ages one year per step, so the pre-event age is the age at the
            # previous event plus the years since.
            ages = [age + (year - cursor) for age in ages]
            cursor = year
            for treatment in by_year[year]:
                refused_block = simulator._block_refused(
                    np.asarray(tracks, dtype=np.int64),
                    np.asarray(ages, dtype=np.int64),
                    treatment,
                )
                for index in range(len(positions)):
                    status = simulator._status_for(tracks[index], treatment, ages[index])
                    managed = tracks[index] in simulator._managed_tracks
                    transition = (
                        None
                        if refused_block or not managed
                        else simulator._transition_for(tracks[index], treatment, ages[index])
                    )
                    areas[f"status_{status}_area_ha"] += block_area[index]
                    areas["scheduled_area_ha"] += block_area[index]
                    if not managed:
                        areas["unmanaged_area_ha"] += block_area[index]
                    else:
                        areas["managed_area_ha"] += block_area[index]
                        if status not in ("single", "equivalent"):
                            areas["ineligible_managed_area_ha"] += block_area[index]
                        if refused_block:
                            areas["block_refused_area_ha"] += block_area[index]
                    if transition is None:
                        continue
                    areas["treated_area_ha"] += block_area[index]
                    tracks[index] = transition[0]
                    ages[index] = ages[index] + transition[1] if transition[2] else transition[1]
        ages = [age + (years - cursor) for age in ages]
        for index, fragment in enumerate(fragment_ids):
            state[fragment] = (tracks[index], ages[index])
    return dict(areas), state


def residual(left: Mapping[_Key, float], right: Mapping[_Key, float]) -> tuple[float, int]:
    """Return the largest difference between two cell maps and the number of cells compared.

    Parameters
    ----------
    left : mapping of _Key to float
        The first map.
    right : mapping of _Key to float
        The second map.

    Returns
    -------
    tuple of (float, int)
        The largest absolute difference and the number of cells compared.
    """
    keys = set(left) | set(right)
    return (
        max((abs(left.get(key, 0.0) - right.get(key, 0.0)) for key in keys), default=0.0),
        len(keys),
    )


def main() -> None:
    """Compare the prediction with the replay and write the residuals.

    Returns
    -------
    None
        The residual table is written to the output path.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, type=Path, help="compiled dataset directory")
    parser.add_argument("--schedule", required=True, type=Path, help="schedule CSV")
    parser.add_argument("--years", type=int, default=30, help="horizon in years")
    parser.add_argument(
        "--eligibility",
        default="strict",
        choices=("strict", "legacy", "block"),
        help="eligibility policy",
    )
    parser.add_argument("--out", required=True, type=Path, help="residual CSV to write")
    args = parser.parse_args()

    schedule = read_schedule(args.schedule)
    chains = chains_of(schedule)
    simulator = Simulator.from_dataset(args.dataset, treatment_eligibility=args.eligibility)
    predicted_products, predicted_features = predicted_cells(simulator, chains, args.years)
    predicted_areas, predicted_state = isolated_walk(simulator, chains, args.years)

    replay = Simulator.from_dataset(args.dataset, treatment_eligibility=args.eligibility)
    replayed = replayed_cells(replay, schedule, args.years)
    replayed_products = {
        cell: value for cell, value in replayed.items() if cell[1] in replay._product_labels
    }
    replayed_features = {
        cell: value for cell, value in replayed.items() if cell[1] not in replay._product_labels
    }
    replayed_areas: dict[str, float] = defaultdict(float)
    for row in replay.treatment_report:
        for key, value in row.items():
            if isinstance(value, (int, float)) and key.endswith("_area_ha"):
                replayed_areas[key] += float(value)
    replayed_state = {
        int(str(row.fragment_id)): (int(str(row.track_id)), int(str(row.offset)))
        for row in replay.fragments.itertuples(index=False)
    }

    rows: list[dict[str, object]] = []
    product_largest, product_cells = residual(predicted_products, replayed_products)
    rows.append(
        {
            "metric": "product_accounts",
            "cells_compared": product_cells,
            "max_abs_difference": round(product_largest, 9),
            "predicted_total": round(sum(predicted_products.values()), 6),
            "replayed_total": round(sum(replayed_products.values()), 6),
        }
    )
    feature_largest, feature_cells = residual(predicted_features, replayed_features)
    rows.append(
        {
            "metric": "feature_accounts",
            "cells_compared": feature_cells,
            "max_abs_difference": round(feature_largest, 9),
            "predicted_total": round(sum(predicted_features.values()), 6),
            "replayed_total": round(sum(replayed_features.values()), 6),
        }
    )
    area_largest, area_cells = residual(predicted_areas, dict(replayed_areas))
    rows.append(
        {
            "metric": "treatment_areas",
            "cells_compared": area_cells,
            "max_abs_difference": round(area_largest, 9),
            "predicted_total": round(sum(predicted_areas.values()), 6),
            "replayed_total": round(sum(replayed_areas.values()), 6),
        }
    )
    state_keys = set(predicted_state) & set(replayed_state)
    state_difference = max(
        (
            max(
                abs(predicted_state[key][0] - replayed_state[key][0]),
                abs(predicted_state[key][1] - replayed_state[key][1]),
            )
            for key in state_keys
        ),
        default=0,
    )
    rows.append(
        {
            "metric": "final_state",
            "cells_compared": len(state_keys),
            "max_abs_difference": state_difference,
            "predicted_total": len(predicted_state),
            "replayed_total": len(replayed_state),
        }
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{args.schedule.name} [{args.eligibility}] -> {args.out}")
    for row in rows:
        print(
            f"  {row['metric']:<18} cells {row['cells_compared']:>6} "
            f"max |difference| {row['max_abs_difference']}"
        )


if __name__ == "__main__":
    main()

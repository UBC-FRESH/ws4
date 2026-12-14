"""Shard a full-estate process optimization across 36 workers, then evaluate the aggregate."""

from __future__ import annotations

import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ws4.ecosystem.dataset import ProcessDataset
from ws4.ecosystem.fire import FireConfig
from ws4.ecosystem.growth_fire import SurvivalIgnition, build_relative_fire_source
from ws4.ecosystem.landis import LandisBatchSuccessionProcess
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.ecosystem.state import CohortState
from ws4.fire.growth import FragmentSupport, GrowthConfig, WeatherStep
from ws4.opt.objective import Target
from ws4.opt.process_optimization import optimize_process_schedule
from ws4.opt.process_search import ProcessSearchCandidate
from ws4.opt.schedule_grammar import ScheduleMoveGrammar, schedule_id

from risk_ensemble import _configs, _full_grid, _support

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "work" / "fire_regime" / "results"
COMPILED = Path("/srv/shared-data/gep/ws4/tmp/tsa24-public-artifact/compiled")
HORIZON = 5
MAX_BLOCKS = 20
MAX_ITERATIONS = 2
WORKERS = 36


@dataclass(frozen=True)
class RegionTask:
    """One independently optimized 30 km estate tile."""

    tile_id: str
    state: CohortState
    edges: tuple[Any, ...]
    grammar: ScheduleMoveGrammar
    block_fragments: dict[int, tuple[int, ...]]
    target: Target
    initial: ProcessSearchCandidate
    bridge: Any
    landis_config: Any
    track_transitions: dict[tuple[int, str], int]
    fire_source: Any
    seed: int


def _window(
    first: pd.DataFrame,
    treatment_windows: dict[tuple[int, str], tuple[int, int]],
    block_fragments: tuple[int, ...],
) -> tuple[int, int] | None:
    """Return the common CC window for all fragments in a block."""
    starts: list[int] = []
    ends: list[int] = []
    for fragment in block_fragments:
        row = first.loc[fragment]
        track = int(str(row["track_id"]))
        age = int(str(row["age"]))
        window = treatment_windows.get((track, "CC"))
        if window is None:
            return None
        begin, end = window
        start = max(0, begin - age)
        stop = min(HORIZON, end - age + 1)
        if start >= stop:
            return None
        starts.append(start)
        ends.append(stop)
    return max(starts), min(ends)


def _tasks(
    support: FragmentSupport,
    prepared: ProcessDataset,
    tile_grid: np.ndarray,
    source: Any,
) -> tuple[list[RegionTask], dict[int, str]]:
    """Build one bounded optimizer task per non-empty tile."""
    tasks: list[RegionTask] = []
    tile_names: dict[int, str] = {}
    first = prepared.state.cohorts.groupby("fragment_id", sort=False).head(1).set_index("fragment_id")
    first = first[~first.index.duplicated(keep="first")]
    fragment_to_tile = {
        int(fragment): int(tile_grid.ravel()[int(cell)])
        for cell, fragment in zip(support.cell_index, support.fragment_id, strict=True)
    }
    blocks_by_tile: dict[int, list[tuple[int, tuple[int, ...]]]] = {}
    for block, block_fragments in prepared.block_fragments.items():
        tile_area: dict[int, float] = {}
        for fragment in block_fragments:
            tile = fragment_to_tile.get(fragment, 0)
            if tile > 0:
                tile_area[tile] = tile_area.get(tile, 0.0) + prepared.state.fragment_areas[fragment]
        if tile_area:
            primary = max(tile_area, key=lambda value: (tile_area[value], -value))
            blocks_by_tile.setdefault(primary, []).append((block, block_fragments))
    for tile_id in range(1, int(tile_grid.max()) + 1):
        candidates: list[tuple[int, tuple[int, ...], tuple[int, int]]] = []
        for block, block_fragments in blocks_by_tile.get(tile_id, ()):
            window = _window(first, prepared.treatment_windows, block_fragments)
            if window is not None:
                candidates.append((block, block_fragments, window))
        if not candidates:
            continue
        candidates.sort(
            key=lambda item: sum(
                prepared.state.fragment_areas[fragment] for fragment in item[1]
            ),
            reverse=True,
        )
        selected = candidates[:MAX_BLOCKS]
        selected_fragments = {
            fragment for _block, block_fragments, _window_value in selected for fragment in block_fragments
        }
        selected_area = sum(prepared.state.fragment_areas[fragment] for fragment in selected_fragments)
        if selected_area <= 0.0:
            continue
        block_fragments = {
            block: block_fragments for block, block_fragments, _window_value in selected
        }
        grammar = ScheduleMoveGrammar(
            blocks=tuple(sorted(block_fragments)),
            treatments=("CC",),
            horizon_years=HORIZON,
            max_events_per_block=1,
            treatment_windows={
                block: {"CC": window_value}
                for block, _block_fragments, window_value in selected
            },
        )
        cohorts = prepared.state.cohorts
        state = CohortState(
            cohorts=cohorts[cohorts["fragment_id"].astype(int).isin(selected_fragments)].copy(),
            schema=prepared.state.schema,
            fragment_areas={
                fragment: prepared.state.fragment_areas[fragment]
                for fragment in selected_fragments
            },
        )
        edges = tuple(
            edge
            for edge in prepared.edges
            if edge.source in selected_fragments and edge.target in selected_fragments
        )
        tasks.append(
            RegionTask(
                tile_id=f"tile-{tile_id:03d}",
                state=state,
                edges=edges,
                grammar=grammar,
                block_fragments=block_fragments,
                target=Target(
                    account="harvest.area_ha_total",
                    period=1,
                    period_width=HORIZON,
                    minimum=0.1 * selected_area,
                ),
                initial=ProcessSearchCandidate(schedule_id({}), {}),
                bridge=prepared.bridge,
                landis_config=prepared.landis_config,
                track_transitions=prepared.track_transitions,
                fire_source=source,
                seed=20261122 + tile_id,
            )
        )
        tile_names[tile_id] = f"tile-{tile_id:03d}"
    return tasks, tile_names


def optimize_region(task: RegionTask) -> dict[str, Any]:
    """Run one regional optimizer and return its best schedule and accounting."""
    started = time.time()
    result = optimize_process_schedule(
        task.state,
        task.edges,
        task.grammar,
        task.initial,
        task.block_fragments,
        horizon_years=HORIZON,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0, batch_fire=True),
        targets=(task.target,),
        max_iterations=MAX_ITERATIONS,
        regeneration=RegenerationConfig(establishment_probability=0.0),
        succession_process=LandisBatchSuccessionProcess(task.landis_config),
        bridge=task.bridge,
        fire_source=None,
        track_transitions=task.track_transitions,
        seed=task.seed,
    )
    return {
        "tile": task.tile_id,
        "iterations": result.search.iterations,
        "evaluated": len(result.search.evaluations),
        "seconds": round(time.time() - started, 1),
        "best_objective": result.best.objective,
        "schedule": {
            int(block): [[treatment, int(offset)] for treatment, offset in events]
            for block, events in result.best.candidate.schedule.items()
        },
        "accounts": {
            str(row.account): float(row.value)
            for row in result.best.evaluation.accounts.itertuples(index=False)
        },
    }


def main() -> None:
    """Build, optimize, aggregate, and evaluate the full estate."""
    started = time.time()
    support, support_mask = _support()
    grid, burnable, _forest = _full_grid(support_mask)
    configs, config_regions = _configs()
    # Three calibrated ignitions, one in each of three regions, for the aggregate run.
    cells = {}
    for region in (1, 13, 22):
        region_cells = np.flatnonzero((config_regions == region) & burnable)
        if len(region_cells):
            index = int(region_cells[len(region_cells) // 2])
            cells[region] = divmod(index, support.cols)
    ignitions = {
        year: [
            SurvivalIgnition(
                cell=cells[list(cells)[year % len(cells)]],
                active_days=2,
                fwi=30,
                bui=80,
                wind_kmh=10,
                active_hours_per_day=10,
            )
        ]
        for year in range(3)
    }
    growth = GrowthConfig(
        ignition_cells=((0, 0),),
        max_time_min=2 * 10 * 60,
        snapshot_interval_min=240,
        weather_steps=(
            WeatherStep(
                start_min=0,
                wind_kmh=10,
                wind_direction_deg=270,
                ffmc=92,
                bui=80,
                relative_humidity_percent=30,
                precipitation_mm=0,
            ),
        ),
    )
    source = build_relative_fire_source(
        grid,
        growth,
        support,
        ignitions,
        configs,
        region_grid=config_regions,
        seed=20261122,
    )
    print(f"source_events={sum(len(v) for v in source.ignitions.values())}", flush=True)
    prepared = ProcessDataset.from_directory(COMPILED, fragment_grid=support)

    full_layers = json.loads(
        (ROOT / "work" / "fire_regime" / "data" / "tsa24-full-layers" / "manifest.json").read_text()
    )["tiles"]
    tile_grid = np.zeros(support_mask.shape, dtype=np.int16)
    for index, tile in enumerate(full_layers, start=1):
        c0 = int(round((tile["minx"] - 834450.0) / 250.0))
        r0 = int(round((1367370.0 - tile["maxy"]) / 250.0))
        tile_grid[r0 : r0 + 120, c0 : c0 + 120] = index
    tasks, _tile_names = _tasks(support, prepared, tile_grid, source)
    print(f"tasks={len(tasks)}", flush=True)

    schedules: dict[int, tuple[tuple[str, int], ...]] = {}
    runs: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for count, result in enumerate(pool.map(optimize_region, tasks), start=1):
            runs.append(result)
            for block, events in result["schedule"].items():
                schedules[int(block)] = tuple((str(treatment), int(offset)) for treatment, offset in events)
            if count % 20 == 0:
                print(f"optimized={count}/{len(tasks)}", flush=True)
    print(f"schedule_events={sum(len(v) for v in schedules.values())}", flush=True)

    evaluation = prepared.evaluate(
        schedules,
        horizon_years=HORIZON,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0, batch_fire=True),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        fire_source=source,
        seed=20261122,
    )
    accounts = {
        str(row.account): float(row.value)
        for row in evaluation.accounts.itertuples(index=False)
    }
    output = {
        "workers": WORKERS,
        "horizon_years": HORIZON,
        "tiles": len(tasks),
        "max_blocks_per_tile": MAX_BLOCKS,
        "max_iterations": MAX_ITERATIONS,
        "source_events": sum(len(v) for v in source.ignitions.values()),
        "optimized_tiles": len(runs),
        "schedule_events": sum(len(v) for v in schedules.values()),
        "schedule_blocks": len(schedules),
        "elapsed_seconds": round(time.time() - started, 1),
        "accounts": accounts,
        "runs": runs,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "optimizer-full-estate-fireblind.json").write_text(json.dumps(output, indent=2))
    with (RESULTS / "optimizer-full-estate-fireblind-schedule.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("block_id", "treatment", "offset"))
        for block, events in sorted(schedules.items()):
            for treatment, offset in sorted(events, key=lambda item: (item[1], item[0])):
                writer.writerow((block, treatment, offset))
    print(json.dumps({key: output[key] for key in ("tiles", "schedule_events", "schedule_blocks", "elapsed_seconds", "accounts")}, indent=2), flush=True)


if __name__ == "__main__":
    main()

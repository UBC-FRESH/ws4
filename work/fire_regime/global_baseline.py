"""Global baseline over the same 179-block decision set used by the sharded run."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np

from full_estate_optimizer import HORIZON, _tasks
from risk_ensemble import _configs, _full_grid, _support
from ws4.ecosystem.dataset import ProcessDataset
from ws4.ecosystem.fire import FireConfig
from ws4.ecosystem.growth_fire import SurvivalIgnition, build_relative_fire_source
from ws4.ecosystem.landis import LandisBatchSuccessionProcess
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.ecosystem.state import CohortState
from ws4.fire.growth import GrowthConfig, WeatherStep
from ws4.opt.objective import Target
from ws4.opt.process_optimization import optimize_process_schedule
from ws4.opt.process_search import ProcessSearchCandidate
from ws4.opt.schedule_grammar import ScheduleMoveGrammar, schedule_id

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "work" / "fire_regime" / "results"
COMPILED = Path("/srv/shared-data/gep/ws4/tmp/tsa24-public-artifact/compiled")
MAX_ITERATIONS = 2


def main() -> None:
    """Build the same selected-block set, optimize globally, and evaluate the full estate."""
    started = time.time()
    support, support_mask = _support()
    grid, burnable, _forest = _full_grid(support_mask)
    configs, config_regions = _configs()
    cells = {}
    for region in (1, 13, 22):
        region_cells = np.flatnonzero((config_regions == region) & burnable)
        if len(region_cells):
            cells[region] = divmod(int(region_cells[len(region_cells) // 2]), support.cols)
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
    prepared = ProcessDataset.from_directory(COMPILED, fragment_grid=support)
    layers = json.loads(
        (ROOT / "work" / "fire_regime" / "data" / "tsa24-full-layers" / "manifest.json").read_text()
    )["tiles"]
    tile_grid = np.zeros(support_mask.shape, dtype=np.int16)
    for index, tile in enumerate(layers, start=1):
        c0 = int(round((tile["minx"] - 834450.0) / 250.0))
        r0 = int(round((1367370.0 - tile["maxy"]) / 250.0))
        tile_grid[r0 : r0 + 120, c0 : c0 + 120] = index
    tasks, _ = _tasks(support, prepared, tile_grid, source)
    blocks: dict[int, tuple[int, ...]] = {}
    windows: dict[int, dict[str, tuple[int, int]]] = {}
    for task in tasks:
        blocks.update(task.block_fragments)
        windows.update(task.grammar.treatment_windows)
    fragments = {fragment for values in blocks.values() for fragment in values}
    state = CohortState(
        cohorts=prepared.state.cohorts[
            prepared.state.cohorts["fragment_id"].astype(int).isin(fragments)
        ].copy(),
        schema=prepared.state.schema,
        fragment_areas={fragment: prepared.state.fragment_areas[fragment] for fragment in fragments},
    )
    edges = tuple(
        edge for edge in prepared.edges if edge.source in fragments and edge.target in fragments
    )
    selected_area = sum(prepared.state.fragment_areas[fragment] for fragment in fragments)
    grammar = ScheduleMoveGrammar(
        blocks=tuple(sorted(blocks)),
        treatments=("CC",),
        horizon_years=HORIZON,
        max_events_per_block=1,
        treatment_windows=windows,
    )
    targets = (
        Target(
            account="harvest.area_ha_total",
            period=1,
            period_width=HORIZON,
            minimum=0.1 * selected_area,
        ),
        Target(
            account="fire.burned_area_ha_total",
            period=1,
            period_width=HORIZON,
            maximum=0.0,
            max_weight=10.0,
        ),
    )
    initial = ProcessSearchCandidate(schedule_id({}), {})
    print(f"blocks={len(blocks)} fragments={len(fragments)} area_ha={selected_area:.1f}", flush=True)
    t = time.time()
    result = optimize_process_schedule(
        state,
        edges,
        grammar,
        initial,
        blocks,
        horizon_years=HORIZON,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0, batch_fire=True),
        targets=targets,
        max_iterations=MAX_ITERATIONS,
        regeneration=RegenerationConfig(establishment_probability=0.0),
        succession_process=LandisBatchSuccessionProcess(prepared.landis_config),
        bridge=prepared.bridge,
        fire_source=source,
        track_transitions=prepared.track_transitions,
        seed=20261122,
    )
    optimize_seconds = time.time() - t
    schedule = {
        int(block): tuple((str(treatment), int(offset)) for treatment, offset in events)
        for block, events in result.best.candidate.schedule.items()
    }
    evaluation = prepared.evaluate(
        schedule,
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
    output: dict[str, Any] = {
        "decision_set_blocks": len(blocks),
        "decision_set_fragments": len(fragments),
        "decision_set_area_ha": selected_area,
        "iterations": result.search.iterations,
        "evaluated": len(result.search.evaluations),
        "optimize_seconds": round(optimize_seconds, 1),
        "wall_seconds": round(time.time() - started, 1),
        "objective": result.best.objective,
        "targets": {"harvest_minimum_ha": 0.1 * selected_area, "burned_maximum_ha": 0.0},
        "schedule_events": sum(len(value) for value in schedule.values()),
        "accounts": accounts,
        "best_schedule": {
            str(block): [[treatment, offset] for treatment, offset in events]
            for block, events in sorted(schedule.items())
        },
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "optimizer-global-baseline.json").write_text(json.dumps(output, indent=2))
    print(json.dumps({key: output[key] for key in ("decision_set_blocks", "iterations", "evaluated", "objective", "optimize_seconds", "wall_seconds", "schedule_events", "accounts")}, indent=2), flush=True)


if __name__ == "__main__":
    main()

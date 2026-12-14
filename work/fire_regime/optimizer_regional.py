"""Run a bounded optimizer case in one calibrated region with the full-layer fire source."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np

from ws4.ecosystem.dataset import ProcessDataset
from ws4.ecosystem.fire import FireConfig
from ws4.ecosystem.growth_fire import SurvivalIgnition, build_relative_fire_source
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.ecosystem.landis import LandisBatchSuccessionProcess
from ws4.ecosystem.state import CohortState
from ws4.fire.growth import GrowthConfig, WeatherStep
from ws4.opt.objective import Target
from ws4.opt.process_optimization import optimize_process_schedule
from ws4.opt.process_search import ProcessSearchCandidate
from ws4.opt.schedule_grammar import ScheduleMoveGrammar, schedule_id

from risk_ensemble import _configs, _full_grid, _support

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "work" / "fire_regime" / "results"
COMPILED = Path("/srv/shared-data/gep/ws4/tmp/tsa24-public-artifact/compiled")
REGION_ID = 13
HORIZON = 5
MAX_BLOCKS = 20
MAX_ITERATIONS = 3


def main() -> None:
    """Run and write the regional optimizer case."""
    started = time.time()
    support, support_mask = _support()
    grid, burnable, _forest = _full_grid(support_mask)
    configs, region_grid = _configs()
    prepared = ProcessDataset.from_directory(COMPILED, fragment_grid=support)

    region_fragments: set[int] = set()
    _, support_cols = support_mask.shape
    for cell, fragment in zip(support.cell_index, support.fragment_id, strict=True):
        row, col = divmod(int(cell), support_cols)
        if region_grid[row, col] == REGION_ID:
            region_fragments.add(int(fragment))
    region_blocks = {
        block: fragments
        for block, fragments in prepared.block_fragments.items()
        if all(fragment in region_fragments for fragment in fragments)
    }
    if not region_blocks:
        raise RuntimeError("no blocks found in the selected region")
    grammar_all = prepared.grammar(HORIZON, treatments=("CC",))
    eligible = [
        block
        for block in grammar_all.blocks
        if block in region_blocks
    ]
    if not eligible:
        raise RuntimeError("no eligible CC blocks in the selected region")
    eligible.sort(
        key=lambda block: sum(prepared.state.fragment_areas[fragment] for fragment in region_blocks[block]),
        reverse=True,
    )
    selected = tuple(sorted(eligible[:MAX_BLOCKS]))
    selected_fragments = {
        fragment for block in selected for fragment in region_blocks[block]
    }
    block_fragments = {
        block: region_blocks[block] for block in selected
    }
    grammar = ScheduleMoveGrammar(
        blocks=selected,
        treatments=grammar_all.treatments,
        horizon_years=HORIZON,
        max_events_per_block=1,
        treatment_windows={
            block: grammar_all.treatment_windows[block]
            for block in selected
        },
    )
    selected_area = sum(
        prepared.state.fragment_areas[fragment] for fragment in selected_fragments
    )
    # One ignition inside the selected region, in a cell that carries a selected fragment.
    cell_by_fragment = {
        int(fragment): int(cell)
        for cell, fragment in zip(support.cell_index, support.fragment_id, strict=True)
        if int(fragment) in selected_fragments
    }
    ignition_cell = next(
        (divmod(cell, support_cols) for cell in cell_by_fragment.values() if cell is not None),
        None,
    )
    if ignition_cell is None:
        raise RuntimeError("no ignition cell in the selected region")
    source = build_relative_fire_source(
        grid,
        GrowthConfig(
            ignition_cells=(ignition_cell,),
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
        ),
        support,
        {0: [SurvivalIgnition(cell=ignition_cell, active_days=2, fwi=30, bui=80, wind_kmh=10, active_hours_per_day=10)]},
        configs,
        region_grid=region_grid,
        seed=20261122,
    )
    print(
        f"region_blocks={len(region_blocks)} eligible={len(eligible)} selected={len(selected)} "
        f"area={selected_area:.1f} source_events={sum(len(v) for v in source.ignitions.values())}",
        flush=True,
    )
    cohorts = prepared.state.cohorts
    selected_cohorts = cohorts[cohorts["fragment_id"].astype(int).isin(selected_fragments)].copy()
    state = CohortState(
        cohorts=selected_cohorts,
        schema=prepared.state.schema,
        fragment_areas={
            fragment: prepared.state.fragment_areas[fragment]
            for fragment in selected_fragments
        },
    )
    edges = tuple(
        edge for edge in prepared.edges
        if edge.source in selected_fragments and edge.target in selected_fragments
    )
    targets = (
        Target(
            account="harvest.area_ha_total",
            period=1,
            period_width=HORIZON,
            minimum=0.1 * selected_area,
        ),
    )
    initial = ProcessSearchCandidate(schedule_id({}), {})
    optimize_started = time.time()
    result = optimize_process_schedule(
        state,
        edges,
        grammar,
        initial,
        block_fragments,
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
    elapsed = time.time() - started
    output = {
        "region_id": REGION_ID,
        "horizon_years": HORIZON,
        "selected_blocks": list(selected),
        "selected_area_ha": selected_area,
        "source_events": sum(len(v) for v in source.ignitions.values()),
        "max_iterations": MAX_ITERATIONS,
        "elapsed_seconds": round(elapsed, 1),
        "optimize_seconds": round(time.time() - optimize_started, 1),
        "iterations": result.search.iterations,
        "evaluated": len(result.search.evaluations),
        "best_candidate": result.best.candidate.candidate_id,
        "best_objective": result.best.objective,
        "best_schedule": {
            str(block): [[treatment, offset] for treatment, offset in events]
            for block, events in sorted(result.best.candidate.schedule.items())
        },
        "best_accounts": {
            str(row.account): float(row.value)
            for row in result.best.evaluation.accounts.itertuples(index=False)
        },
        "initial_accounts": {
            str(row.account): float(row.value)
            for row in result.search.evaluations[0].evaluation.accounts.itertuples(index=False)
        },
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    result.write(RESULTS / "optimizer-regional")
    (RESULTS / "optimizer-regional.json").write_text(json.dumps(output, indent=2))
    print(json.dumps({key: output[key] for key in ("iterations", "evaluated", "best_objective", "elapsed_seconds", "optimize_seconds")}, indent=2), flush=True)


if __name__ == "__main__":
    main()

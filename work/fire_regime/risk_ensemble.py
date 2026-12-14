"""Run the calibrated fire-risk ensemble on the full-layer 5-year estate case."""

from __future__ import annotations

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ws4.ecosystem.dataset import ProcessDataset
from ws4.ecosystem.fire import FireConfig
from ws4.ecosystem.growth_fire import GrowthFireSource, SurvivalIgnition, build_relative_fire_source
from ws4.ecosystem.regeneration import RegenerationConfig
from ws4.fire.growth import FragmentSupport, GrowthConfig, SiteGrid, WeatherStep
from ws4.fire.survival import RelativeSuppressionConfig

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "work" / "fire_regime" / "data"
LAYERS = DATA / "tsa24-full-layers"
RESULTS = ROOT / "work" / "fire_regime" / "results"
SUPPORT_PATH = DATA / "tsa24-full-250m-support.npz"
CALIBRATION_PATH = RESULTS / "region-calibration.json"
COMPILED = Path("/srv/shared-data/gep/ws4/tmp/tsa24-public-artifact/compiled")
SCHEDULE_CSV = Path(
    "/srv/shared-data/gep/ws4/femic/external/femic-tsa24-instance/runtime/tsa24-ltsy-schedule.csv"
)
HORIZON = 5
SEEDS = (20261122, 20261123, 20261124, 20261125, 20261126)
SOURCE_WORKERS = 5
ORIGIN_X = 834450.0
ORIGIN_Y = 1367370.0
CELL_SIZE_M = 250.0


def _support() -> tuple[FragmentSupport, np.ndarray]:
    payload = np.load(SUPPORT_PATH)
    support = FragmentSupport(
        rows=int(payload["rows"]),
        cols=int(payload["cols"]),
        cell_index=payload["cell_index"],
        fragment_id=payload["fragment_id"],
        weight=payload["weight"],
    )
    support_mask = np.zeros((support.rows, support.cols), dtype=bool)
    support_mask.ravel()[support.cell_index] = True
    return support, support_mask


def _full_grid(support_mask: np.ndarray) -> tuple[SiteGrid, np.ndarray, np.ndarray]:
    manifest = json.loads((LAYERS / "manifest.json").read_text())["tiles"]
    rows, cols = support_mask.shape
    fuel = np.empty((rows, cols), dtype=object)
    fuel[:] = None
    forest = np.zeros((rows, cols), dtype=bool)
    wet = np.zeros((rows, cols), dtype=bool)
    crown = np.zeros((rows, cols), dtype=float)
    conifer = np.zeros((rows, cols), dtype=float)
    dem = np.zeros((rows, cols), dtype=float)
    slope = np.zeros((rows, cols), dtype=float)
    aspect = np.zeros((rows, cols), dtype=float)
    for tile in manifest:
        with np.load(LAYERS / f"{tile['tile_id']}.npz", allow_pickle=True) as payload:
            c0 = int(round((tile["minx"] - ORIGIN_X) / CELL_SIZE_M))
            r0 = int(round((ORIGIN_Y - tile["maxy"]) / CELL_SIZE_M))
            height = min(120, rows - r0)
            width = min(120, cols - c0)
            fuel[r0 : r0 + height, c0 : c0 + width] = payload["fuel"][:height, :width]
            forest[r0 : r0 + height, c0 : c0 + width] = payload["forest"][:height, :width]
            wet[r0 : r0 + height, c0 : c0 + width] = payload["wet"][:height, :width]
            crown[r0 : r0 + height, c0 : c0 + width] = payload["crown"][:height, :width]
            conifer[r0 : r0 + height, c0 : c0 + width] = payload["conifer"][:height, :width]
            dem[r0 : r0 + height, c0 : c0 + width] = payload["dem"][:height, :width]
            slope[r0 : r0 + height, c0 : c0 + width] = payload["slope"][:height, :width]
            aspect[r0 : r0 + height, c0 : c0 + width] = payload["aspect"][:height, :width]
    burnable = forest & support_mask
    grid = SiteGrid(
        fuel_type="C2",
        rows=rows,
        cols=cols,
        cell_size_m=CELL_SIZE_M,
        ffmc=92.0,
        bui=80.0,
        wind_kmh=10.0,
        wind_direction_deg=270.0,
        slope_percent=0.0,
        aspect_deg=0.0,
        fuel_type_grid=fuel,
        burnable=burnable,
        crown_closure_percent_grid=crown,
        conifer_percent_grid=conifer,
        dead_fir_percent_grid=np.zeros((rows, cols)),
        slope_percent_grid=slope,
        aspect_deg_grid=aspect,
        elevation_m_grid=dem,
    )
    return grid, burnable, forest


def _configs() -> tuple[dict[int, RelativeSuppressionConfig], np.ndarray]:
    raw = json.loads(CALIBRATION_PATH.read_text())
    tiles = json.loads((ROOT / "scripts" / "fire_regime" / "tiles.json").read_text())["tiles"]
    rows, cols = _support()[1].shape
    region_grid = np.zeros((rows, cols), dtype=np.int32)
    for index, tile in enumerate(tiles, start=1):
        c0 = max(0, int((tile["minx"] - ORIGIN_X) // CELL_SIZE_M))
        c1 = min(cols, int((tile["maxx"] - ORIGIN_X) // CELL_SIZE_M) + 1)
        r0 = max(0, int((ORIGIN_Y - tile["maxy"]) // CELL_SIZE_M))
        r1 = min(rows, int((ORIGIN_Y - tile["miny"]) // CELL_SIZE_M) + 1)
        region_grid[r0:r1, c0:c1] = index

    def make(parameters: dict[str, float]) -> RelativeSuppressionConfig:
        return RelativeSuppressionConfig(
            contained_fraction_median=parameters["contained_fraction_median"],
            contained_fraction_sigma=parameters["contained_fraction_sigma"],
            escaped_fraction_median=parameters["escaped_fraction_median"],
            escaped_fraction_sigma=parameters["escaped_fraction_sigma"],
            escape_cap_ha=parameters["escape_cap_ha"],
            min_area_ha=6.25,
            intercept=parameters["intercept"],
            contained_median_ha=parameters.get("contained_median_ha"),
            contained_exponent=parameters.get("contained_exponent", 0.0),
        )

    median = {
        key: float(np.median([value["parameters"][key] for value in raw.values()]))
        for key in raw["t01"]["parameters"]
    }
    configs = {0: make(median)}
    for index, tile in enumerate(tiles, start=1):
        configs[index] = make(raw[tile["id"]]["parameters"]) if tile["id"] in raw else configs[0]
    return configs, region_grid


def _ignitions(grid_burnable: np.ndarray, region_grid: np.ndarray) -> dict[int, list[SurvivalIgnition]]:
    rows, cols = grid_burnable.shape
    region_cells: dict[int, tuple[int, int]] = {}
    for region in range(1, 25):
        cells = np.flatnonzero((region_grid == region) & grid_burnable)
        if len(cells):
            index = int(cells[len(cells) // 2])
            region_cells[region] = (index // cols, index % cols)
    order = [1, 4, 7, 10, 13, 16, 19, 22, 24]
    ignitions: dict[int, list[SurvivalIgnition]] = {}
    for year in range(HORIZON):
        cells = []
        for region in order[year % len(order) : year % len(order) + 3]:
            if region in region_cells:
                cells.append(
                    SurvivalIgnition(
                        cell=region_cells[region],
                        active_days=2,
                        fwi=30,
                        bui=80,
                        wind_kmh=10,
                        active_hours_per_day=10,
                    )
                )
        ignitions[year] = cells
    return ignitions


def build_source(seed: int) -> tuple[int, GrowthFireSource, float]:
    """Build one full-layer fire source for a seed."""
    started = time.time()
    support, support_mask = _support()
    grid, burnable, _ = _full_grid(support_mask)
    configs, region_grid = _configs()
    weather = WeatherStep(
        start_min=0,
        wind_kmh=10,
        wind_direction_deg=270,
        ffmc=92,
        bui=80,
        relative_humidity_percent=30,
        precipitation_mm=0,
    )
    base = GrowthConfig(
        ignition_cells=((0, 0),),
        max_time_min=2 * 10 * 60,
        snapshot_interval_min=240,
        weather_steps=(weather,),
    )
    source = build_relative_fire_source(
        grid,
        base,
        support,
        _ignitions(burnable, region_grid),
        configs,
        region_grid=region_grid,
        seed=seed,
    )
    return seed, source, round(time.time() - started, 1)


def account(accounts: pd.DataFrame, name: str) -> float:
    """Return one final account value."""
    row = accounts.loc[accounts["account"] == name, "value"]
    if len(row) != 1:
        raise ValueError(f"expected one account {name!r}")
    return float(row.iloc[0])


def main() -> None:
    """Run the ensemble and write the risk result."""
    started = time.time()
    with ProcessPoolExecutor(max_workers=SOURCE_WORKERS) as pool:
        futures = [pool.submit(build_source, seed) for seed in SEEDS]
        built = [future.result() for future in futures]
    print("sources", [(seed, seconds, sum(len(v) for v in source.ignitions.values())) for seed, source, seconds in built], flush=True)

    support, support_mask = _support()
    prepared = ProcessDataset.from_directory(COMPILED, fragment_grid=support)
    schedule_frame = pd.read_csv(SCHEDULE_CSV)
    schedule_frame = schedule_frame[schedule_frame["offset"] < HORIZON]
    schedule: dict[int, list[tuple[str, int]]] = {}
    for block, treatment, offset in schedule_frame.itertuples(index=False):
        schedule.setdefault(int(block), []).append((str(treatment), int(offset)))
    known = {int(key) for key in prepared.block_fragments}
    schedule = {key: value for key, value in schedule.items() if key in known}
    for value in schedule.values():
        value.sort(key=lambda item: item[1])
    print(f"schedule_blocks={len(schedule)}", flush=True)

    baseline = prepared.evaluate(
        schedule,
        horizon_years=HORIZON,
        fire=FireConfig(ignition_rate_per_fragment_year=0.0, batch_fire=True),
        regeneration=RegenerationConfig(establishment_probability=0.0),
        seed=0,
    )
    baseline_volume = account(baseline.accounts, "bridge.volume_m3")
    print(f"baseline_volume={baseline_volume}", flush=True)

    runs: list[dict[str, Any]] = []
    for seed, source, source_seconds in built:
        run_started = time.time()
        evaluation = prepared.evaluate(
            schedule,
            horizon_years=HORIZON,
            fire=FireConfig(ignition_rate_per_fragment_year=0.0, batch_fire=True),
            regeneration=RegenerationConfig(establishment_probability=0.0),
            fire_source=source,
            seed=seed,
        )
        volume = account(evaluation.accounts, "bridge.volume_m3")
        burned = account(evaluation.accounts, "fire.burned_area_ha_total")
        runs.append(
            {
                "seed": seed,
                "source_seconds": source_seconds,
                "evaluate_seconds": round(time.time() - run_started, 1),
                "source_events": sum(len(entries) for entries in source.ignitions.values()),
                "burned_area_ha": burned,
                "volume_m3": volume,
                "volume_loss_m3": baseline_volume - volume,
                "accounts": evaluation.accounts.to_dict(orient="records"),
            }
        )
        print(
            f"seed={seed} burned={burned:.1f} volume={volume:.0f} loss={baseline_volume - volume:.0f}",
            flush=True,
        )

    burned_values = sorted(run["burned_area_ha"] for run in runs)
    losses = sorted(run["volume_loss_m3"] for run in runs)
    tail = max(1, math.ceil(0.05 * len(losses)))
    output = {
        "horizon_years": HORIZON,
        "seeds": list(SEEDS),
        "layer_coverage": "full",
        "support_cells": int(support_mask.sum()),
        "baseline_volume_m3": baseline_volume,
        "burned_area_ha": {
            "median": burned_values[len(burned_values) // 2],
            "p90": burned_values[math.ceil(0.9 * len(burned_values)) - 1],
            "max": burned_values[-1],
        },
        "volume_loss_m3": {
            "median": losses[len(losses) // 2],
            "worst": losses[-1],
            "cvar95": sum(losses[-tail:]) / tail,
            "tail_count": tail,
        },
        "runs": runs,
        "elapsed_seconds": round(time.time() - started, 1),
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "risk-ensemble-5seed.json").write_text(json.dumps(output, indent=2))
    print(json.dumps({key: output[key] for key in ("burned_area_ha", "volume_loss_m3", "elapsed_seconds")}, indent=2), flush=True)


if __name__ == "__main__":
    main()

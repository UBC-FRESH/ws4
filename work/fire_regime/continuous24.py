"""Continuous containment calibration on the 24 real-layer TSA24 tiles."""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regime24 import COLS, DEFAULT_DURATIONS, ROWS, TILES, load_or_build, weather
from ws4.fire.growth import GrowthConfig, SiteGrid, WeatherStep, grow_fire

OUT = Path(__file__).resolve().parent / "data" / "tsa24-regime24"
CELL = 250.0


def run_continuous(
    layers: dict[str, object],
    daily,
    states,
    directions,
    *,
    count: int,
    seed: int,
) -> list[float]:
    """Run a continuous containment-area ensemble on one tile."""
    fuel = layers["fuel"]
    forest = np.asarray(layers["forest"], dtype=bool)
    ys, xs = np.nonzero(forest)
    depth = np.zeros((ROWS, COLS))
    depth[np.asarray(layers["wet"], dtype=bool)] = 1.0
    rng = random.Random(seed)
    sizes = []
    for _ in range(count):
        index = rng.randrange(len(xs))
        ignition = (int(ys[index]), int(xs[index]))
        if daily:
            start = rng.randrange(0, max(1, len(daily) - 3))
            steps = []
            for offset in range(0, min(10, 10)):
                day = daily[min(start + offset, len(daily) - 1)]
                state = states[min(start + offset, len(states) - 1)]
                steps.append(
                    WeatherStep(
                        start_min=offset * 1440.0,
                        wind_kmh=day.wind_kmh,
                        wind_direction_deg=directions[min(start + offset, len(directions) - 1)],
                        ffmc=state.ffmc,
                        bui=state.bui,
                        relative_humidity_percent=day.relative_humidity_percent,
                        precipitation_mm=day.precipitation_mm,
                    )
                )
        else:
            steps = [
                WeatherStep(
                    start_min=0.0,
                    wind_kmh=6.8,
                    wind_direction_deg=270.0,
                    ffmc=93.8,
                    bui=108.2,
                    relative_humidity_percent=30.0,
                    precipitation_mm=0.0,
                )
            ]
        grid = SiteGrid(
            fuel_type="C2",
            rows=ROWS,
            cols=COLS,
            cell_size_m=CELL,
            ffmc=steps[0].ffmc or 90.0,
            bui=steps[0].bui or 60.0,
            wind_kmh=steps[0].wind_kmh,
            wind_direction_deg=steps[0].wind_direction_deg,
            slope_percent=0.0,
            aspect_deg=0.0,
            fuel_type_grid=fuel,
            burnable=forest,
            crown_closure_percent_grid=layers["crown"],
            conifer_percent_grid=layers["conifer"],
            dead_fir_percent_grid=np.zeros((ROWS, COLS)),
            slope_percent_grid=layers["slope"],
            aspect_deg_grid=layers["aspect"],
            elevation_m_grid=layers["dem"],
        )
        duration_days = float(rng.choice(DEFAULT_DURATIONS))
        # Continuous target containment area, conditioned on duration and weather.
        mean_log = (
            math.log(35.0)
            + 0.55 * math.log(1.0 + duration_days)
            + 0.20 * (float(steps[0].bui or 100.0) - 100.0) / 20.0
            + 0.15 * (float(steps[0].wind_kmh) - 5.0) / 5.0
        )
        target_area = math.exp(mean_log + 1.15 * rng.gauss(0.0, 1.0))
        if rng.random() < 0.05 or target_area > 5000.0:
            containment = None
            target_area = 0.0
        else:
            radius = math.sqrt(max(target_area, CELL * CELL / 10000.0) / (math.pi * 6.25))
            rr = np.sqrt(
                (np.arange(ROWS)[:, None] - ignition[0]) ** 2
                + (np.arange(COLS)[None, :] - ignition[1]) ** 2
            )
            ring = (rr >= max(0.75, radius - 0.75)) & (rr < radius + 0.75)
            close = float(max(0.0, rng.gauss(30.0, 60.0)))
            containment = np.full((ROWS, COLS), np.inf)
            containment[ring] = close
        config = GrowthConfig(
            ignition_cells=(ignition,),
            max_time_min=duration_days * 1440.0,
            snapshot_interval_min=240.0,
            weather_steps=tuple(steps),
            wet_depth_mm=depth,
            wet_start_min=0.0,
            wet_decay_min=1440.0,
            wet_required_mm=0.75,
            containment_start_min=containment,
        )
        sizes.append(grow_fire(grid, config).burned_area_ha)
    return sizes


def summarize(values: list[float]) -> dict[str, float]:
    """Return size statistics."""
    a = np.asarray(values)
    return {
        "count": int(a.size),
        "mean": float(a.mean()),
        "median": float(np.median(a)),
        "p90": float(np.quantile(a, 0.9)),
        "p95": float(np.quantile(a, 0.95)),
        "p99": float(np.quantile(a, 0.99)),
        "max": float(a.max()),
        "over_100": float((a > 100).mean()),
        "over_500": float((a > 500).mean()),
        "over_1000": float((a > 1000).mean()),
        "over_5000": float((a > 5000).mean()),
    }


def main() -> None:
    """Run the 24-tile continuous calibration."""
    summary = {row["tile"]: row for row in json.loads((OUT / "summary.json").read_text())}
    transformer = Transformer.from_crs(3005, 4326, always_xy=True)
    simulated = []
    historical = []
    for name, minx, miny, maxx, maxy in TILES:
        layers, _, _ = load_or_build(name, (minx, miny, maxx, maxy))
        lon, lat = transformer.transform((minx + maxx) / 2, (miny + maxy) / 2)
        daily, states, directions = weather(name, (minx, miny, maxx, maxy), lat, lon)
        sizes = run_continuous(layers, daily, states, directions, count=30, seed=20261120)
        simulated.extend(sizes)
        historical.extend(summary[name]["historical_sizes"])
        print(name, summarize(sizes), flush=True)
    print("HISTORICAL", summarize(historical), flush=True)
    print("SIMULATED", summarize(simulated), flush=True)
    (OUT / "continuous.json").write_text(
        json.dumps({"simulated": simulated, "historical": historical}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()

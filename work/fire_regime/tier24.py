"""Three-tier suppression calibration on the 24 real-layer TSA24 tiles."""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regime24 import (
    COLS,
    DEFAULT_DURATIONS,
    ROWS,
    TILES,
    load_or_build,
    weather,
)
from ws4.fire.growth import GrowthConfig, SiteGrid, WeatherStep, grow_fire

OUT = Path(__file__).resolve().parent / "data" / "tsa24-regime24"
CELL = 250.0


def run_tiers(
    layers: dict[str, object],
    durations: list[float],
    daily,
    states,
    directions,
    *,
    initial: tuple[float, float, float],
    medium: tuple[float, float, float],
    escape_fraction: float,
    count: int,
    seed: int,
) -> list[float]:
    """Run a three-tier suppression ensemble on one tile."""
    fuel = layers["fuel"]
    forest = np.asarray(layers["forest"], dtype=bool)
    ys, xs = np.nonzero(forest)
    depth = np.zeros((ROWS, COLS))
    depth[np.asarray(layers["wet"], dtype=bool)] = 1.0
    rng = random.Random(seed)
    sizes = []
    p_initial, p_medium = initial[0], medium[0]
    if abs((p_initial + p_medium + escape_fraction) - 1.0) > 1e-9:
        raise ValueError("tier probabilities must sum to one")
    for _ in range(count):
        index = rng.randrange(len(xs))
        ignition = (int(ys[index]), int(xs[index]))
        if daily:
            start = rng.randrange(0, max(1, len(daily) - 3))
            steps = []
            for offset in range(0, min(10, max(2, math.ceil(max(durations)) + 1))):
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
        rr = np.sqrt(
            (np.arange(ROWS)[:, None] - ignition[0]) ** 2
            + (np.arange(COLS)[None, :] - ignition[1]) ** 2
        )
        draw = rng.random()
        if draw < p_initial:
            _, low, high = initial
            ring = (rr >= low) & (rr < high)
            close = rng.choice([0, 15, 30])
        elif draw < p_initial + p_medium:
            _, low, high = medium
            ring = (rr >= low) & (rr < high)
            close = rng.choice([0, 30, 60, 90])
        else:
            ring = None
            close = 0
        containment = None
        if ring is not None:
            containment = np.full((ROWS, COLS), np.inf)
            containment[ring] = float(close)
        duration = float(rng.choice(durations)) * 1440.0
        config = GrowthConfig(
            ignition_cells=(ignition,),
            max_time_min=duration,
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
    """Run one three-tier parameter set."""
    summary = {row["tile"]: row for row in json.loads((OUT / "summary.json").read_text())}
    results = []
    simulated = []
    historical = []
    transformer = Transformer.from_crs(3005, 4326, always_xy=True)
    for name, minx, miny, maxx, maxy in TILES:
        layers, _, _ = load_or_build(name, (minx, miny, maxx, maxy))
        lon, lat = transformer.transform((minx + maxx) / 2, (miny + maxy) / 2)
        daily, states, directions = weather(name, (minx, miny, maxx, maxy), lat, lon)
        row = summary[name]
        durations = DEFAULT_DURATIONS
        sizes = run_tiers(
            layers,
            durations,
            daily,
            states,
            directions,
            initial=(0.55, 1.5, 3.5),
            medium=(0.30, 4.0, 8.0),
            escape_fraction=0.15,
            count=30,
            seed=20261119,
        )
        simulated.extend(sizes)
        historical.extend(row["historical_sizes"])
        results.append({"tile": name, "simulated": summarize(sizes)})
        print(name, results[-1]["simulated"], flush=True)
    print("HISTORICAL", summarize(historical), flush=True)
    print("SIMULATED", summarize(simulated), flush=True)
    (OUT / "three_tier.json").write_text(
        json.dumps({"tiles": results, "simulated": simulated, "historical": historical}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main()

"""50 m fire-grid calibration subset on six TSA24 tiles."""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regime24 import TILES, load_or_build, weather
from ws4.fire.growth import GrowthConfig, SiteGrid, WeatherStep, grow_fire

OUT = Path(__file__).resolve().parent / "data" / "tsa24-regime24"
CELL = 50.0
SCALE = 5
TILE_IDS = ("t01", "t03", "t06", "t07", "t08", "t14")


def upsample(layers: dict[str, object]) -> dict[str, object]:
    """Repeat 250 m layers onto a 50 m grid."""
    result = {}
    for key, value in layers.items():
        array = np.asarray(value)
        if array.ndim == 2:
            result[key] = np.repeat(np.repeat(array, SCALE, axis=0), SCALE, axis=1)
        else:
            result[key] = value
    return result


def run_fine(
    layers: dict[str, object],
    daily,
    states,
    directions,
    count: int,
    seed: int,
    weights=None,
    target_median=35.0,
    sigma=0.85,
    escape=0.02,
    cap=3000.0,
    escape_threshold=None,
    durations=None,
    active_weather=False,
    escape_target_median=1000.0,
    escape_sigma=0.70,
    escape_cap=12000.0,
):
    """Run continuous containment fires on one 50 m tile."""
    fuel = layers["fuel"]
    forest = np.asarray(layers["forest"], dtype=bool)
    rows, cols = forest.shape
    ys, xs = np.nonzero(forest)
    depth = np.zeros((rows, cols))
    depth[np.asarray(layers["wet"], dtype=bool)] = 1.0
    rng = random.Random(seed)
    sizes = []
    for _ in range(count):
        index = rng.randrange(len(xs))
        ignition = (int(ys[index]), int(xs[index]))
        if weights is None:
            start = rng.randrange(0, max(1, len(daily) - 3))
        else:
            start = rng.choices(
                range(max(1, len(daily) - 3)), weights=weights[: max(1, len(daily) - 3)], k=1
            )[0]
        steps = []
        for offset in range(0, 10):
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
        grid = SiteGrid(
            fuel_type="C2",
            rows=rows,
            cols=cols,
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
            dead_fir_percent_grid=np.zeros((rows, cols)),
            slope_percent_grid=layers["slope"],
            aspect_deg_grid=layers["aspect"],
            elevation_m_grid=layers["dem"],
        )
        if active_weather:
            end = start
            for day_index in range(start, min(start + 7, len(daily))):
                if daily[day_index].precipitation_mm >= 2.0:
                    break
                end = day_index
            duration_days = max(0.5, float(end - start + 1))
        else:
            duration_days = float(rng.choice(durations or [0.13, 0.21, 0.31, 1.17, 1.46]))
        severity = (
            0.8 * math.log(1.0 + duration_days)
            + 0.04 * (float(steps[0].ffmc or 90.0) - 90.0)
            + 0.02 * (float(steps[0].bui or 60.0) - 50.0)
            + 0.05 * (float(steps[0].wind_kmh) - 5.0)
        )
        escaped = rng.random() < escape or (
            escape_threshold is not None and severity >= escape_threshold
        )
        if escaped:
            mean_log = (
                math.log(escape_target_median)
                + 0.55 * math.log(1.0 + duration_days)
                + 0.20 * (float(steps[0].bui or 100.0) - 100.0) / 20.0
                + 0.15 * (float(steps[0].wind_kmh) - 5.0) / 5.0
            )
            target_area = math.exp(mean_log + escape_sigma * rng.gauss(0.0, 1.0))
            target_area = min(target_area, escape_cap)
        else:
            mean_log = (
                math.log(target_median)
                + 0.55 * math.log(1.0 + duration_days)
                + 0.20 * (float(steps[0].bui or 100.0) - 100.0) / 20.0
                + 0.15 * (float(steps[0].wind_kmh) - 5.0) / 5.0
            )
            target_area = math.exp(mean_log + sigma * rng.gauss(0.0, 1.0))
            target_area = min(target_area, cap)
        if escaped:
            containment = None
        else:
            radius = math.sqrt(max(target_area, 0.25) / (math.pi * 0.25))
            rr = np.sqrt(
                (np.arange(rows)[:, None] - ignition[0]) ** 2
                + (np.arange(cols)[None, :] - ignition[1]) ** 2
            )
            ring = (rr >= max(1.0, radius - 1.5)) & (rr < radius + 1.5)
            containment = np.full((rows, cols), np.inf)
            containment[ring] = 0.0
        config = GrowthConfig(
            ignition_cells=(ignition,),
            max_time_min=duration_days * 1440.0,
            max_burned_area_ha=target_area,
            snapshot_interval_min=240.0,
            weather_steps=tuple(steps),
            wet_depth_mm=depth,
            wet_start_min=0.0,
            wet_decay_min=1440.0,
            wet_required_mm=0.75,
            fire_stopping_precipitation_mm=2.0 if active_weather else None,
            fire_stopping_window_min=1440.0,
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
        "max": float(a.max()),
        "over_100": float((a > 100).mean()),
        "over_500": float((a > 500).mean()),
        "over_1000": float((a > 1000).mean()),
    }


def main() -> None:
    """Run the 50 m subset."""
    summary = {row["tile"]: row for row in json.loads((OUT / "summary.json").read_text())}
    transformer = Transformer.from_crs(3005, 4326, always_xy=True)
    simulated = []
    historical = []
    for name, minx, miny, maxx, maxy in TILES:
        if name not in TILE_IDS:
            continue
        coarse, _, _ = load_or_build(name, (minx, miny, maxx, maxy))
        layers = upsample(coarse)
        lon, lat = transformer.transform((minx + maxx) / 2, (miny + maxy) / 2)
        daily, states, directions = weather(name, (minx, miny, maxx, maxy), lat, lon)
        sizes = run_fine(layers, daily, states, directions, 20, 20261121)
        simulated.extend(sizes)
        historical.extend(summary[name]["historical_sizes"])
        print(name, summarize(sizes), flush=True)
    print("HISTORICAL", summarize(historical), flush=True)
    print("SIMULATED", summarize(simulated), flush=True)
    (OUT / "fine50.json").write_text(
        json.dumps({"simulated": simulated, "historical": historical}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()

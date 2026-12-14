"""Run a 24-tile real-layer fire-regime calibration across TSA24."""

from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from pyproj import Transformer
from shapely.geometry import box, shape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from six_tiles import build_layers
from ws4.fire.fwi import DailyWeather, fwi_sequence
from ws4.fire.growth import GrowthConfig, SiteGrid, WeatherStep, grow_fire

CELL = 250.0
ROWS = COLS = 120
OUT = Path(__file__).resolve().parent / "data" / "tsa24-regime24"
OUT.mkdir(exist_ok=True)
SIX = Path(__file__).resolve().parent / "data" / "tsa24-six-tiles"
HIST_URL = (
    "https://maps.gov.bc.ca/arcgis/rest/services/whse/"
    "bcgw_pub_whse_land_and_natural_resource/MapServer/5/query"
)
INC_URL = (
    "https://delivery.maps.gov.bc.ca/arcgis/rest/services/whse/"
    "bcgw_pub_whse_land_and_natural_resource/MapServer/22/query"
)
TILES = [
    ("t01", 1156607, 991274, 1186607, 1021274),
    ("t02", 1198922, 962061, 1228922, 992061),
    ("t03", 1242227, 941971, 1272227, 971971),
    ("t04", 1273620, 947325, 1303620, 977325),
    ("t05", 1234506, 978360, 1264506, 1008360),
    ("t06", 1333475, 981150, 1363475, 1011150),
    ("t07", 1080960, 1081070, 1110960, 1111070),
    ("t08", 988590, 1172639, 1018590, 1202639),
    ("t09", 1278964, 981589, 1308964, 1011589),
    ("t10", 977300, 1131311, 1007300, 1161311),
    ("t11", 1032735, 1159237, 1062735, 1189237),
    ("t12", 1176904, 1020739, 1206904, 1050739),
    ("t13", 1142332, 963919, 1172332, 993919),
    ("t14", 1233204, 1013247, 1263204, 1043247),
    ("t15", 1183125, 1088208, 1213125, 1118208),
    ("t16", 1089662, 928127, 1119662, 958127),
    ("t17", 1064808, 987905, 1094808, 1017905),
    ("t18", 1031549, 1110594, 1061549, 1140594),
    ("t19", 1090662, 969373, 1120662, 999373),
    ("t20", 1177358, 923633, 1207358, 953633),
    ("t21", 1190290, 1051926, 1220290, 1081926),
    ("t22", 1092075, 891691, 1122075, 921691),
    ("t23", 1274129, 1023739, 1304129, 1053739),
    ("t24", 894855, 1267001, 924855, 1297001),
]
DEFAULT_DURATIONS = [0.13, 0.21, 0.31, 1.17, 1.46]
CACHE_NAMES = {
    "t01": "central-west",
    "t03": "south-east",
    "t06": "far-east",
    "t07": "north-west",
    "t08": "far-north",
    "t14": "central-east",
}


def load_or_build(
    name: str, bbox: tuple[float, float, float, float]
) -> tuple[dict[str, object], int, str]:
    """Return cached or freshly built layers and the source label."""
    path = SIX / f"{CACHE_NAMES.get(name, name)}.npz"
    if path.is_file():
        with np.load(path, allow_pickle=True) as payload:
            layers = {
                key: payload[key]
                for key in (
                    "fuel",
                    "forest",
                    "water",
                    "wet",
                    "dem",
                    "slope",
                    "aspect",
                    "crown",
                    "conifer",
                )
            }
        return layers, 0, "cache"
    layers = build_layers(*bbox)
    np.savez_compressed(
        SIX / f"{name}.npz",
        **{
            key: layers[key]
            for key in (
                "fuel",
                "forest",
                "water",
                "wet",
                "dem",
                "slope",
                "aspect",
                "crown",
                "conifer",
            )
        },
    )
    return layers, int(layers["n_features"]), "fetched"


def historical(
    name: str, bbox: tuple[float, float, float, float]
) -> tuple[list[float], list[float]]:
    """Fetch historical fire sizes and incident durations for one tile."""
    minx, miny, maxx, maxy = bbox
    rectangle = box(minx, miny, maxx, maxy)
    sizes = []
    for offset in range(0, 5000, 1000):
        params = {
            "where": "1=1",
            "geometry": f"{minx},{miny},{maxx},{maxy}",
            "geometryType": "esriGeometryEnvelope",
            "inSR": "3005",
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "FIRE_NUMBER,FIRE_YEAR,FIRE_SIZE_HECTARES",
            "returnGeometry": "true",
            "outSR": "3005",
            "f": "geojson",
            "resultOffset": offset,
            "resultRecordCount": 1000,
        }
        response = requests.get(HIST_URL, params=params, timeout=120)
        response.raise_for_status()
        features = response.json().get("features", [])
        for feature in features:
            clipped = shape(feature["geometry"]).intersection(rectangle)
            if clipped.is_empty:
                continue
            area = clipped.area / 10000.0
            year = feature["properties"].get("FIRE_YEAR")
            if year is not None and 1950 <= int(year) <= 2024 and area > 0.01:
                sizes.append(float(area))
        if len(features) < 1000:
            break
    durations = []
    for offset in range(0, 3000, 1000):
        params = {
            "where": "1=1",
            "geometry": f"{minx},{miny},{maxx},{maxy}",
            "geometryType": "esriGeometryEnvelope",
            "inSR": "3005",
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "FIRE_YEAR,IGNITION_DATE,FIRE_OUT_DATE,FIRE_TYPE",
            "returnGeometry": "false",
            "f": "json",
            "resultOffset": offset,
            "resultRecordCount": 1000,
        }
        response = requests.get(INC_URL, params=params, timeout=120)
        response.raise_for_status()
        features = response.json().get("features", [])
        for feature in features:
            attributes = feature["attributes"]
            if str(attributes.get("FIRE_TYPE", "")).lower() != "fire":
                continue
            if attributes.get("IGNITION_DATE") is None or attributes.get("FIRE_OUT_DATE") is None:
                continue
            days = (attributes["FIRE_OUT_DATE"] - attributes["IGNITION_DATE"]) / 86_400_000.0
            if 0.05 <= days <= 30.0:
                durations.append(float(days))
        if len(features) < 1000:
            break
    if len(durations) < 2:
        durations = DEFAULT_DURATIONS
    return sizes, durations


def weather(name: str, bbox: tuple[float, float, float, float], latitude: float, longitude: float):
    """Fetch 2023 daily FWI weather for one tile."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": "2023-05-01",
        "end_date": "2023-09-30",
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,precipitation",
        "timezone": "America/Vancouver",
    }
    try:
        response = requests.get(
            "https://archive-api.open-meteo.com/v1/archive", params=params, timeout=120
        )
        response.raise_for_status()
        hourly = response.json()["hourly"]
        frame = pd.DataFrame(
            {
                "time": pd.to_datetime(hourly["time"]),
                "temp": hourly["temperature_2m"],
                "rh": hourly["relative_humidity_2m"],
                "ws": hourly["wind_speed_10m"],
                "wd": hourly["wind_direction_10m"],
                "prec": hourly["precipitation"],
            }
        ).dropna()
        daily = []
        directions = []
        for date, group in frame.groupby(frame["time"].dt.date, sort=True):
            noon = group[group["time"].dt.hour == 13]
            if noon.empty:
                continue
            row = noon.iloc[0]
            previous = frame[
                (frame["time"] > row["time"] - pd.Timedelta(hours=24))
                & (frame["time"] <= row["time"])
            ]
            daily.append(
                DailyWeather(
                    year=int(row["time"].year),
                    month=int(row["time"].month),
                    day=int(row["time"].day),
                    temperature_c=float(row["temp"]),
                    relative_humidity_percent=float(row["rh"]),
                    wind_kmh=float(row["ws"]),
                    precipitation_mm=float(previous["prec"].sum()),
                    latitude_deg=latitude,
                )
            )
            directions.append(float(row["wd"]))
        states = fwi_sequence(daily)
        return daily, states, directions
    except Exception:
        return [], [], []


def run_regime(
    layers: dict[str, object], durations: list[float], daily, states, directions, count: int
):
    """Run a two-tier suppression fire ensemble on one tile."""
    fuel = layers["fuel"]
    forest = np.asarray(layers["forest"], dtype=bool)
    burnable = forest
    ys, xs = np.nonzero(burnable)
    depth = np.zeros((ROWS, COLS))
    depth[np.asarray(layers["wet"], dtype=bool)] = 1.0
    rng = random.Random(20261118)
    sizes = []
    for _ in range(count):
        index = rng.randrange(len(xs))
        ignition = (int(ys[index]), int(xs[index]))
        if daily:
            start = rng.randrange(0, max(1, len(daily) - 3))
            steps = []
            for offset in range(0, min(10, max(2, math.ceil(max(durations) / 1.0) + 1))):
                day_index = min(start + offset, len(daily) - 1)
                day = daily[day_index]
                state = states[day_index]
                steps.append(
                    WeatherStep(
                        start_min=offset * 1440.0,
                        wind_kmh=day.wind_kmh,
                        wind_direction_deg=directions[day_index],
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
            burnable=burnable,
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
        if rng.random() < 0.75:
            ring = (rr >= 1.5) & (rr < 3.5)
            close = rng.choice([0, 15, 30])
        else:
            ring = (rr >= 6.5) & (rr < 8.5)
            close = rng.choice([0, 30, 60, 90, 120, 180])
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
    """Return stable size statistics."""
    if not values:
        return {"count": 0}
    array = np.asarray(values)
    return {
        "count": int(array.size),
        "mean": float(array.mean()),
        "median": float(np.median(array)),
        "p90": float(np.quantile(array, 0.9)),
        "max": float(array.max()),
    }


def main() -> None:
    """Run the 24-tile pilot."""
    cache_summary = {}
    summary_path = SIX / "summary.json"
    if summary_path.is_file():
        for row in json.loads(summary_path.read_text()):
            cache_summary[row["tile"]] = row
    transformer = Transformer.from_crs(3005, 4326, always_xy=True)
    records = []
    for name, minx, miny, maxx, maxy in TILES:
        started = time.time()
        bbox = (minx, miny, maxx, maxy)
        layers, features, source = load_or_build(name, bbox)
        lon, lat = transformer.transform((minx + maxx) / 2, (miny + maxy) / 2)
        sizes, durations = historical(name, bbox)
        daily, states, directions = weather(name, bbox, lat, lon)
        simulated = run_regime(layers, durations, daily, states, directions, 30)
        record = {
            "tile": name,
            "bbox": bbox,
            "layer_source": source,
            "vri_features": features,
            "historical": summarize(sizes),
            "durations": len(durations),
            "weather_days": len(daily),
            "simulated": summarize(simulated),
            "simulated_sizes": simulated,
            "historical_sizes": sizes,
            "seconds": time.time() - started,
        }
        records.append(record)
        print(
            json.dumps({k: v for k, v in record.items() if not k.endswith("_sizes")}, default=str),
            flush=True,
        )
    (OUT / "summary.json").write_text(json.dumps(records, indent=2, default=str) + "\n")
    all_hist = [value for row in records for value in row["historical_sizes"]]
    all_sim = [value for row in records for value in row["simulated_sizes"]]
    print("aggregate historical", summarize(all_hist))
    print("aggregate simulated", summarize(all_sim))


if __name__ == "__main__":
    main()

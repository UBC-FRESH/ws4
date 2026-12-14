"""Fetch six real-layer TSA24 tiles and run real versus homogeneous FBP fires."""

from __future__ import annotations

import gzip
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from rasterio.crs import CRS
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject
from scipy.ndimage import binary_dilation
from ws4.fire.growth import GrowthConfig, SiteGrid, WeatherStep, grow_fire
from ws4.fire.vri import VriError, map_vri_table

CELL = 250.0
ROWS = COLS = 120
OUT = Path(__file__).resolve().parent / "data" / "tsa24-six-tiles"
OUT.mkdir(exist_ok=True)
DEM_DIR = Path(__file__).resolve().parent / "data" / "dem"
DEM_DIR.mkdir(exist_ok=True)

ALIAS = {"PLI": "PL", "FDI": "FD", "ACT": "AC", "SB": "SX", "BB": "AT", "LW": "LT"}
DECIDUOUS = {"AT", "AC", "DR", "EP", "MB", "QA", "BG", "AX"}

TILES = [
    ("central-west", 1156607, 991274, 1186607, 1021274),
    ("south-east", 1242227, 941971, 1272227, 971971),
    ("far-east", 1333475, 981150, 1363475, 1011150),
    ("north-west", 1080960, 1081070, 1110960, 1111070),
    ("far-north", 988590, 1172639, 1018590, 1202639),
    ("central-east", 1233204, 1013247, 1263204, 1043247),
]


def fetch_vri(minx: float, miny: float, maxx: float, maxy: float) -> dict[str, object]:
    """Fetch VRI features for one bbox, splitting if the server caps the response."""
    url = "https://openmaps.gov.bc.ca/geo/pub/WHSE_FOREST_VEGETATION.VEG_COMP_LYR_R1_POLY/ows"
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": "WHSE_FOREST_VEGETATION.VEG_COMP_LYR_R1_POLY",
        "outputFormat": "application/json",
        "bbox": f"{minx},{miny},{maxx},{maxy},EPSG:3005",
        "maxFeatures": "10000",
    }
    response = requests.get(url, params=params, timeout=300)
    response.raise_for_status()
    payload = response.json()
    features = payload.get("features", [])
    if len(features) < 10000:
        return payload
    mx = (minx + maxx) / 2.0
    my = (miny + maxy) / 2.0
    merged: list[dict[str, object]] = []
    for box in (
        (minx, miny, mx, my),
        (mx, miny, maxx, my),
        (minx, my, mx, maxy),
        (mx, my, maxx, maxy),
    ):
        merged.extend(fetch_vri(*box)["features"])
    return {"type": "FeatureCollection", "features": merged}


def stand_rows(features: list[dict[str, object]]) -> pd.DataFrame:
    """Build the VRI stand table used by the fuel mapping."""
    rows = []
    for feature in features:
        props = feature["properties"]
        leading = str(props.get("SPECIES_CD_1") or "").strip().upper()
        leading = ALIAS.get(leading, leading) or None
        conifer = deciduous = 0.0
        for index in range(1, 7):
            code = props.get(f"SPECIES_CD_{index}")
            percent = props.get(f"SPECIES_PCT_{index}")
            if not code or percent is None:
                continue
            code = ALIAS.get(str(code).strip().upper(), str(code).strip().upper())
            if code in DECIDUOUS:
                deciduous += float(percent)
            else:
                conifer += float(percent)
        total = conifer + deciduous
        if total <= 0.0:
            conifer, deciduous = (0.0, 1.0) if leading in DECIDUOUS else (1.0, 0.0)
        else:
            conifer /= total
            deciduous /= total
        rows.append(
            {
                "stand_id": str(props.get("FEATURE_ID")),
                "leading_species": leading,
                "conifer_fraction": conifer,
                "deciduous_fraction": deciduous,
                "crown_closure_percent": float(props.get("CROWN_CLOSURE") or 0.0),
                "age_years": int(props.get("PROJ_AGE_1") or 0),
                "height_m": float(props.get("PROJ_HEIGHT_1") or 0.0) or None,
                "land_cover": "forest" if props.get("BCLCS_LEVEL_1") == "V" else "non-forest",
            }
        )
    return pd.DataFrame(rows)


def build_layers(minx: float, miny: float, maxx: float, maxy: float) -> dict[str, object]:
    """Build the 250 m VRI, water, and DEM layers for one tile."""
    transform = from_origin(minx, maxy, CELL, CELL)
    payload = fetch_vri(minx, miny, maxx, maxy)
    features = payload["features"]
    frame = stand_rows(features)
    forest_mask = (frame["land_cover"] == "forest") & frame["leading_species"].notna()
    assignments = {}
    for row in frame[forest_mask].itertuples(index=False):
        try:
            mapped = map_vri_table(pd.DataFrame([row._asdict()])).iloc[0]
        except VriError:
            continue
        assignments[str(row.stand_id)] = mapped
    codes = []
    fuels: dict[int, str] = {}
    closure: dict[int, float] = {}
    conifer: dict[int, float] = {}
    next_code = 1
    for feature in features:
        fid = str(feature["properties"].get("FEATURE_ID"))
        assignment = assignments.get(fid)
        if assignment is None or not assignment.is_burnable:
            continue
        codes.append((feature["geometry"], next_code))
        fuels[next_code] = assignment.fuel_type
        props = feature["properties"]
        closure[next_code] = float(props.get("CROWN_CLOSURE") or 0.0)
        row = frame[frame["stand_id"] == fid].iloc[0]
        conifer[next_code] = 100.0 * float(row["conifer_fraction"])
        next_code += 1
    code_grid = rasterize(codes, out_shape=(ROWS, COLS), transform=transform, fill=0, dtype="int32")
    fuel = np.empty((ROWS, COLS), dtype=object)
    fuel[:] = None
    crown_grid = np.zeros((ROWS, COLS), dtype=float)
    conifer_grid = np.zeros((ROWS, COLS), dtype=float)
    for code, fuel_type in fuels.items():
        mask = code_grid == code
        fuel[mask] = fuel_type
        crown_grid[mask] = closure[code]
        conifer_grid[mask] = conifer[code]
    forest = fuel != None  # noqa: E711
    water_shapes = []
    for feature in features:
        props = feature["properties"]
        if props.get("BCLCS_LEVEL_1") != "N":
            continue
        if props.get("NON_VEG_COVER_TYPE_1") in {"LA", "RI", "RE", "LS"}:
            water_shapes.append((feature["geometry"], 1))
    water = rasterize(
        water_shapes, out_shape=(ROWS, COLS), transform=transform, fill=0, dtype="uint8"
    ).astype(bool)
    wet = binary_dilation(water) & forest
    dem = dem_layer(minx, miny, maxx, maxy, transform)
    dy, dx = np.gradient(dem, CELL)
    slope = np.sqrt(dx * dx + dy * dy) * 100.0
    aspect = np.degrees(np.arctan2(-dx, dy)) % 360.0
    return {
        "fuel": fuel,
        "forest": forest,
        "water": water,
        "wet": wet,
        "dem": dem,
        "slope": slope,
        "aspect": aspect,
        "crown": crown_grid,
        "conifer": conifer_grid,
        "n_features": len(features),
        "fuel_counts": {key: int((fuel == key).sum()) for key in sorted(fuels.values())},
    }


def dem_layer(minx: float, miny: float, maxx: float, maxy: float, transform) -> np.ndarray:
    """Download the needed SRTM tiles and reproject them to the destination grid."""
    from pyproj import Transformer

    transformer = Transformer.from_crs(3005, 4326, always_xy=True)
    corners = [transformer.transform(x, y) for x in (minx, maxx) for y in (miny, maxy)]
    min_lon = min(lon for lon, _ in corners)
    max_lon = max(lon for lon, _ in corners)
    min_lat = min(lat for _, lat in corners)
    max_lat = max(lat for _, lat in corners)
    destination = np.full((ROWS, COLS), np.nan, dtype=float)
    for lat in range(math.floor(min_lat), math.floor(max_lat) + 1):
        for west in range(math.ceil(-max_lon), math.ceil(-min_lon) + 1):
            name = f"N{lat:02d}W{west:03d}"
            path = DEM_DIR / f"{name}.hgt"
            if not path.is_file():
                url = (
                    f"https://s3.amazonaws.com/elevation-tiles-prod/skadi/N{lat:02d}/{name}.hgt.gz"
                )
                response = requests.get(url, timeout=120)
                if response.status_code != 200:
                    continue
                path.write_bytes(gzip.decompress(response.content))
            source = np.fromfile(path, dtype=">i2").reshape(3601, 3601).astype(float)
            source[source < -1000] = np.nan
            temporary = np.full((ROWS, COLS), np.nan, dtype=float)
            reproject(
                source,
                temporary,
                src_transform=from_origin(-west, lat + 1, 1 / 1200, 1 / 1200),
                src_crs=CRS.from_epsg(4326),
                dst_transform=transform,
                dst_crs=CRS.from_epsg(3005),
                resampling=Resampling.bilinear,
                src_nodata=np.nan,
                dst_nodata=np.nan,
            )
            valid = np.isfinite(temporary)
            destination[valid] = temporary[valid]
    if not np.isfinite(destination).any():
        raise RuntimeError("no DEM coverage")
    destination[~np.isfinite(destination)] = np.nanmean(destination)
    return destination


def run_case(layers: dict[str, object], real: bool) -> tuple[float, float]:
    """Run one fire case and return burned area and head ROS."""
    fuel = layers["fuel"]
    forest = layers["forest"]
    burnable = np.asarray(forest, dtype=bool)
    ys, xs = np.nonzero(burnable)
    index = len(xs) // 2
    ignition = (int(ys[index]), int(xs[index]))
    if real:
        grid = SiteGrid(
            fuel_type="C2",
            rows=ROWS,
            cols=COLS,
            cell_size_m=CELL,
            ffmc=93.8,
            bui=108.2,
            wind_kmh=6.8,
            wind_direction_deg=270.0,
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
    else:
        grid = SiteGrid(
            fuel_type="C2",
            rows=ROWS,
            cols=COLS,
            cell_size_m=CELL,
            ffmc=93.8,
            bui=108.2,
            wind_kmh=6.8,
            wind_direction_deg=270.0,
            slope_percent=0.0,
            aspect_deg=0.0,
            burnable=burnable,
        )
    depth = np.zeros((ROWS, COLS))
    depth[np.asarray(layers["wet"], dtype=bool)] = 1.0
    config = GrowthConfig(
        ignition_cells=(ignition,),
        max_time_min=240.0,
        snapshot_interval_min=60.0,
        weather_steps=(
            WeatherStep(
                start_min=0.0,
                wind_kmh=6.8,
                wind_direction_deg=270.0,
                ffmc=93.8,
                bui=108.2,
                relative_humidity_percent=30.0,
                precipitation_mm=0.0,
            ),
        ),
        wet_depth_mm=depth,
        wet_start_min=0.0,
        wet_decay_min=1440.0,
        wet_required_mm=0.75,
    )
    result = grow_fire(grid, config)
    return result.burned_area_ha, result.head_ros_m_min


def main() -> None:
    """Run the six-tile pilot."""
    records = []
    for name, minx, miny, maxx, maxy in TILES:
        print(f"tile {name}", flush=True)
        started = time.time()
        layers = build_layers(minx, miny, maxx, maxy)
        real_area, real_ros = run_case(layers, True)
        homogeneous_area, homogeneous_ros = run_case(layers, False)
        records.append(
            {
                "tile": name,
                "minx": minx,
                "miny": miny,
                "maxx": maxx,
                "maxy": maxy,
                "features": layers["n_features"],
                "forest_cells": int(np.asarray(layers["forest"]).sum()),
                "water_cells": int(np.asarray(layers["water"]).sum()),
                "wet_cells": int(np.asarray(layers["wet"]).sum()),
                "real_burned_ha": real_area,
                "homogeneous_burned_ha": homogeneous_area,
                "real_head_ros_m_min": real_ros,
                "homogeneous_head_ros_m_min": homogeneous_ros,
                "fuel_counts": layers["fuel_counts"],
                "seconds": time.time() - started,
            }
        )
        print(json.dumps(records[-1], default=str), flush=True)
        np.savez_compressed(
            OUT / f"{name}.npz",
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
    (OUT / "summary.json").write_text(json.dumps(records, indent=2, default=str) + "\n")
    print("wrote", OUT / "summary.json")


if __name__ == "__main__":
    main()

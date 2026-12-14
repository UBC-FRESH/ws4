"""Build the full TSA24 250 m real-layer tile cache with 36 workers.

The script is resumable. It writes one compressed NPZ per aligned 30 km tile and
updates the manifest after every completed tile. Failed tiles are retried.
"""

from __future__ import annotations

import json
import os
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from six_tiles import build_layers

ORIGIN_X = 834450.0
ORIGIN_Y = 1367370.0
CELL_SIZE_M = 250.0
TILE_CELLS = 120
WORKERS = 36
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SUPPORT_PATH = DATA / "tsa24-full-250m-support.npz"
OUT = DATA / "tsa24-full-layers"
MANIFEST = OUT / "manifest.json"
DEM_LOCK = DATA / "dem" / ".download.lock"
_DEM_WRAPPED = False


@dataclass(frozen=True)
class Tile:
    """One aligned 30 km tile."""

    row: int
    col: int
    minx: float
    miny: float
    maxx: float
    maxy: float

    @property
    def tile_id(self) -> str:
        return f"b{self.row:02d}_c{self.col:02d}"

    @property
    def path(self) -> Path:
        return OUT / f"{self.tile_id}.npz"


def support_bins() -> list[Tile]:
    """Return the aligned 30 km tiles that contain at least one support cell."""
    payload = np.load(SUPPORT_PATH)
    cols = int(payload["cols"])
    cell_index = np.unique(payload["cell_index"].astype(np.int64))
    bins = sorted({(int(index) // cols // TILE_CELLS, int(index) % cols // TILE_CELLS) for index in cell_index})
    tiles: list[Tile] = []
    for row, col in bins:
        minx = ORIGIN_X + col * TILE_CELLS * CELL_SIZE_M
        maxy = ORIGIN_Y - row * TILE_CELLS * CELL_SIZE_M
        tiles.append(
            Tile(
                row=row,
                col=col,
                minx=minx,
                miny=maxy - TILE_CELLS * CELL_SIZE_M,
                maxx=minx + TILE_CELLS * CELL_SIZE_M,
                maxy=maxy,
            )
        )
    return tiles


def _lock_dem_downloads() -> None:
    """Serialise DEM downloads between worker processes."""
    global _DEM_WRAPPED
    if _DEM_WRAPPED:
        return
    import fcntl
    import six_tiles

    original = six_tiles.dem_layer
    _DEM_WRAPPED = True
    DEM_LOCK.parent.mkdir(parents=True, exist_ok=True)

    def locked_dem_layer(*args: Any, **kwargs: Any) -> np.ndarray:
        with DEM_LOCK.open("a+") as handle:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                return original(*args, **kwargs)
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

    six_tiles.dem_layer = locked_dem_layer


def build_tile(tile: Tile) -> dict[str, Any]:
    """Build one tile and return its manifest entry."""
    _lock_dem_downloads()
    started = time.time()
    layers = build_layers(tile.minx, tile.miny, tile.maxx, tile.maxy)
    temporary = tile.path.with_suffix(f".{os.getpid()}.tmp.npz")
    np.savez(
        temporary,
        fuel=layers["fuel"],
        forest=layers["forest"],
        water=layers["water"],
        wet=layers["wet"],
        dem=layers["dem"],
        slope=layers["slope"],
        aspect=layers["aspect"],
        crown=layers["crown"],
        conifer=layers["conifer"],
    )
    os.replace(temporary, tile.path)
    return {
        "tile_id": tile.tile_id,
        "row": tile.row,
        "col": tile.col,
        "minx": tile.minx,
        "miny": tile.miny,
        "maxx": tile.maxx,
        "maxy": tile.maxy,
        "path": str(tile.path.relative_to(ROOT)),
        "n_features": int(layers["n_features"]),
        "fuel_counts": layers["fuel_counts"],
        "forest_cells": int(np.asarray(layers["forest"]).sum()),
        "wet_cells": int(np.asarray(layers["wet"]).sum()),
        "seconds": round(time.time() - started, 1),
        "bytes": tile.path.stat().st_size,
    }


def write_manifest(entries: dict[str, dict[str, Any]], started: str) -> None:
    """Write the current manifest atomically."""
    payload = {
        "generated_utc": started,
        "updated_utc": datetime.now(timezone.utc).isoformat(),
        "origin_x": ORIGIN_X,
        "origin_y": ORIGIN_Y,
        "cell_size_m": CELL_SIZE_M,
        "tile_cells": TILE_CELLS,
        "support_path": str(SUPPORT_PATH.relative_to(ROOT)),
        "tiles": [entries[key] for key in sorted(entries)],
    }
    temporary = MANIFEST.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2))
    os.replace(temporary, MANIFEST)


def main() -> None:
    """Build all tiles, retrying failures."""
    OUT.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    tiles = support_bins()
    entries: dict[str, dict[str, Any]] = {}
    pending: list[Tile] = []
    for tile in tiles:
        if tile.path.is_file():
            try:
                with np.load(tile.path, allow_pickle=True) as payload:
                    required = {"fuel", "forest", "water", "wet", "dem", "slope", "aspect", "crown", "conifer"}
                    if required.issubset(payload.files):
                        entries[tile.tile_id] = {
                            "tile_id": tile.tile_id,
                            "row": tile.row,
                            "col": tile.col,
                            "minx": tile.minx,
                            "miny": tile.miny,
                            "maxx": tile.maxx,
                            "maxy": tile.maxy,
                            "path": str(tile.path.relative_to(ROOT)),
                            "n_features": None,
                            "fuel_counts": {},
                            "forest_cells": int(np.asarray(payload["forest"]).sum()),
                            "wet_cells": int(np.asarray(payload["wet"]).sum()),
                            "seconds": None,
                            "bytes": tile.path.stat().st_size,
                        }
                        continue
            except Exception:
                pass
        pending.append(tile)
    write_manifest(entries, started)
    print(f"tiles={len(tiles)} cached={len(entries)} pending={len(pending)}", flush=True)

    remaining = pending
    for attempt in range(1, 4):
        if not remaining:
            break
        print(f"attempt={attempt} submitting={len(remaining)} workers={WORKERS}", flush=True)
        failures: list[Tile] = []
        with ProcessPoolExecutor(max_workers=WORKERS) as pool:
            futures = {pool.submit(build_tile, tile): tile for tile in remaining}
            for count, future in enumerate(as_completed(futures), start=1):
                tile = futures[future]
                try:
                    entry = future.result()
                except Exception:
                    print(f"FAILED {tile.tile_id}:\n{traceback.format_exc()}", flush=True)
                    failures.append(tile)
                    continue
                entries[tile.tile_id] = entry
                write_manifest(entries, started)
                print(
                    f"[{count}/{len(remaining)}] {tile.tile_id} "
                    f"{entry['seconds']}s features={entry['n_features']} "
                    f"forest={entry['forest_cells']} total={len(entries)}/{len(tiles)}",
                    flush=True,
                )
        remaining = failures
    write_manifest(entries, started)
    missing = sorted(set(tile.tile_id for tile in tiles) - set(entries))
    print(f"done cached={len(entries)} missing={missing}", flush=True)
    if missing:
        raise SystemExit(f"missing tiles: {missing}")


if __name__ == "__main__":
    main()

"""Export a realized cohort state as a compiled management dataset.

The compiled dataset is the estate contract, and it describes a fragment with one age and one
track. A realized ecological state carries several cohorts per fragment, each with its own age,
track, and area. This module writes a compiled dataset that carries the realized structure: a
fragment whose cohorts differ in age or track is split into one exported fragment per
``(track, age)`` group, so area, age, and track survive exactly and a conventional optimizer can
start from the realized landscape.

What the management schema cannot carry is not exported. Biomass, fuel, and snags are not columns
of the compiled dataset, so a restart re-derives them from the compiled curves at the exported age
and track. Species composition is re-derived from the track's species-proportion features. The
report returned by :func:`export_management_dataset` records both.
"""

from __future__ import annotations

import json
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .state import CohortState

PRESERVED_FIELDS: tuple[str, ...] = ("area_ha", "age", "track_id", "block_id", "group")
LOST_FIELDS: tuple[str, ...] = ("biomass_t_ha", "fuel_t_ha", "snag_t_ha", "species composition")
COPIED_TABLES: tuple[str, ...] = (
    "tracks",
    "strata",
    "treatments",
    "curves",
    "features",
    "products",
    "protoaccounts",
    "accounts",
    "messages",
)


class RestartError(ValueError):
    """Raised when a realized state cannot be written as a compiled dataset."""


@dataclass(frozen=True)
class ExportReport:
    """What an export wrote and what it could not carry.

    Parameters
    ----------
    source_dir : str
        The compiled dataset the state came from.
    out_dir : str
        The dataset that was written.
    fragments_in : int
        Fragments in the realized state.
    fragments_out : int
        Fragments in the written dataset.
    split_fragments : int
        Source fragments that had to be split into several exported fragments.
    area_in_ha : float
        Total area of the realized state.
    area_out_ha : float
        Total area written.
    fragment_map : mapping of int to tuple of int
        Source fragment to the exported fragment identifiers that carry it.
    preserved : tuple of str
        The state fields the export carries exactly.
    lost : tuple of str
        The state fields the management schema cannot carry.
    """

    source_dir: str
    out_dir: str
    fragments_in: int
    fragments_out: int
    split_fragments: int
    area_in_ha: float
    area_out_ha: float
    fragment_map: Mapping[int, tuple[int, ...]]
    preserved: tuple[str, ...] = PRESERVED_FIELDS
    lost: tuple[str, ...] = LOST_FIELDS

    def to_dict(self) -> dict[str, object]:
        """Return the report as a JSON-serializable mapping.

        Returns
        -------
        dict of str to object
            The report fields, with the fragment map keyed by string.
        """
        return {
            "source_dir": self.source_dir,
            "out_dir": self.out_dir,
            "fragments_in": self.fragments_in,
            "fragments_out": self.fragments_out,
            "split_fragments": self.split_fragments,
            "area_in_ha": self.area_in_ha,
            "area_out_ha": self.area_out_ha,
            "fragment_map": {str(key): list(value) for key, value in self.fragment_map.items()},
            "preserved": list(self.preserved),
            "lost": list(self.lost),
        }


def _as_int(value: object, field: str) -> int:
    """Return an integer from a tabular value.

    Parameters
    ----------
    value : object
        Candidate value.
    field : str
        Field name for the error.

    Returns
    -------
    int
        The integer value.

    Raises
    ------
    RestartError
        When the value is not an integer.
    """
    try:
        return int(str(value).strip())
    except (TypeError, ValueError) as error:
        raise RestartError(f"{field} must be an integer") from error


def _as_float(value: object, field: str) -> float:
    """Return a float from a tabular value.

    Parameters
    ----------
    value : object
        Candidate value.
    field : str
        Field name for the error.

    Returns
    -------
    float
        The float value.

    Raises
    ------
    RestartError
        When the value is not a number.
    """
    try:
        return float(str(value).strip())
    except (TypeError, ValueError) as error:
        raise RestartError(f"{field} must be a number") from error


def realized_groups(state: CohortState) -> dict[tuple[int, int, int], float]:
    """Return the area of each ``(fragment, track, age)`` group of a state.

    Parameters
    ----------
    state : CohortState
        The realized cohort state.

    Returns
    -------
    dict of tuple of (int, int, int) to float
        The area in hectares of each group.

    Raises
    ------
    RestartError
        When the state has no track column.
    """
    frame = state.cohorts
    if "track_id" not in frame.columns:
        raise RestartError("the state has no track_id column, so it cannot be exported")
    groups: dict[tuple[int, int, int], float] = {}
    for row in frame.itertuples(index=False):
        fragment = _as_int(row.fragment_id, "fragment_id")
        track = _as_int(row.track_id, "track_id")
        age = _as_int(row.age, "age")
        area = _as_float(row.area_fraction, "area_fraction") * float(
            state.fragment_areas.get(fragment, 0.0)
        )
        key = (fragment, track, age)
        groups[key] = groups.get(key, 0.0) + area
    return groups


def export_management_dataset(
    state: CohortState,
    source_dir: Path,
    out_dir: Path,
) -> ExportReport:
    """Write a compiled management dataset that carries a realized cohort state.

    A source fragment whose cohorts share one track and age keeps its identifier. A fragment
    whose cohorts differ is split into one exported fragment per ``(track, age)`` group, with new
    identifiers above the source range, so no area, age, or track is lost.

    Parameters
    ----------
    state : CohortState
        The realized cohort state.
    source_dir : Path
        The compiled dataset the state came from. Its block mapping, groups, and every table
        other than ``fragments``, ``blocks``, and ``groups`` are carried over unchanged.
    out_dir : Path
        The directory to write. It must not exist.

    Returns
    -------
    ExportReport
        What was written and what the management schema could not carry.

    Raises
    ------
    RestartError
        When a source block has more than one group, or when the state has no track column.
    FileExistsError
        When ``out_dir`` already exists.
    """
    if out_dir.exists():
        raise FileExistsError(f"{out_dir} already exists")
    groups = realized_groups(state)
    source_fragments = pd.read_parquet(source_dir / "fragments.parquet")
    block_of = {
        _as_int(row.fragment_id, "fragment_id"): _as_int(row.block_id, "block_id")
        for row in source_fragments.itertuples(index=False)
    }
    source_groups = pd.read_parquet(source_dir / "groups.parquet")
    group_of: dict[int, str] = {}
    for row in source_groups.itertuples(index=False):
        block = _as_int(row.block_id, "block_id")
        name = str(row.group)
        if block in group_of and group_of[block] != name:
            raise RestartError(f"block {block} has more than one group")
        group_of[block] = name

    by_fragment: dict[int, list[tuple[int, int]]] = {}
    for fragment, track, age in groups:
        by_fragment.setdefault(fragment, []).append((track, age))
    next_id = max(block_of) + 1 if block_of else 1

    fragment_rows: list[dict[str, object]] = []
    block_rows: list[dict[str, object]] = []
    group_rows: list[dict[str, object]] = []
    fragment_map: dict[int, tuple[int, ...]] = {}
    split = 0
    for fragment in sorted(by_fragment):
        block_id = block_of.get(fragment)
        if block_id is None:
            raise RestartError(f"fragment {fragment} is not in the source dataset")
        name = group_of.get(block_id, "")
        members = sorted(by_fragment[fragment])
        if len(members) > 1:
            split += 1
        identifiers: list[int] = []
        for index, (track, age) in enumerate(members):
            identifier = fragment if index == 0 else next_id
            if index > 0:
                next_id += 1
            identifiers.append(identifier)
            area = groups[(fragment, track, age)]
            fragment_rows.append(
                {
                    "fragment_id": identifier,
                    "block_id": block_id,
                    "area_ha": area,
                    "age": age,
                    "track_id": track,
                }
            )
            block_rows.append(
                {"block_id": block_id, "track_id": track, "offset": age, "area_ha": area}
            )
            group_rows.append({"block_id": block_id, "group": name})
        fragment_map[fragment] = tuple(identifiers)

    out_dir.mkdir(parents=True)
    pd.DataFrame(
        fragment_rows, columns=["fragment_id", "block_id", "area_ha", "age", "track_id"]
    ).to_parquet(out_dir / "fragments.parquet", index=False)
    pd.DataFrame(block_rows, columns=["block_id", "track_id", "offset", "area_ha"]).to_parquet(
        out_dir / "blocks.parquet", index=False
    )
    pd.DataFrame(group_rows, columns=["block_id", "group"]).to_parquet(
        out_dir / "groups.parquet", index=False
    )
    for table in COPIED_TABLES:
        shutil.copy2(source_dir / f"{table}.parquet", out_dir / f"{table}.parquet")
    if (source_dir / "manifest.json").is_file():
        shutil.copy2(source_dir / "manifest.json", out_dir / "manifest.json")

    area_in = float(sum(state.fragment_areas.values()))
    area_out = float(sum(groups.values()))
    report = ExportReport(
        source_dir=str(source_dir),
        out_dir=str(out_dir),
        fragments_in=len(by_fragment),
        fragments_out=len(fragment_rows),
        split_fragments=split,
        area_in_ha=area_in,
        area_out_ha=area_out,
        fragment_map=fragment_map,
    )
    (out_dir / "state_export.json").write_text(
        json.dumps(report.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return report

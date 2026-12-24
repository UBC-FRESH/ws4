"""Annual-step simulator over the compiled matrix dataset.

The simulator reads only the compiled dataset. Each year it applies the scheduled
treatments (only where the fragment's track offers the treatment, which is the
Model II operability rule), records the feature accounts, and advances every
fragment's offset age by one year. A schedule replays deterministically.
"""

from __future__ import annotations

import json
import shutil
import warnings
from collections.abc import Collection, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from ..dhi import DhiAccount
from ..model.checks import area_products_with_rate_curves, duplicate_product_keys
from ..model.schema import dataset_reference
from ..patch.accounts import PatchAccount, PatchLedger, load_patch_edges, load_patch_edges_detailed
from ..patch.constraints import (
    core_area_violations,
    green_up_violations,
    opening_violations,
    schedule_years,
)
from ..patch.edge import EdgeElement, edge_values
from ..patch.metrics import patch_metrics
from ..resilience import (
    ResilienceMetadata,
    compute_resilience,
    write_resilience_metadata,
)
from ..roads.accounts import (
    DuplicateAccount,
    MaintenanceCharge,
    ProductAllocation,
    RouteAccount,
    RouteCostLedger,
    RouteModel,
    resolve_account_values,
    resolve_allocation_values,
)
from ..roads.network import Route, RouteNetwork
from ..schedule import schedule_offset_frame
from ..spread.accounts import (
    Point,
    SpreadAccount,
    load_block_coordinates,
    spread_account_values,
)
from ..structure_habitat import StructureHabitatAccount
from .curve import CurveTable
from .kernels import HAVE_NUMBA, ProductKernel
from .treatment_windows import (
    ABSENT,
    BLOCK,
    CONFLICT,
    EQUIVALENT,
    LEGACY,
    OUTSIDE,
    SINGLE,
    STRICT,
    TreatmentWindowError,
    TreatmentWindows,
)

#: One routed product: year, block, product, volume, destination, and route.
RouteEvent = tuple[int, int, str, float, str, Route | None]


def _as_int(value: object) -> int:
    """Convert a pandas scalar to an int."""
    return int(float(str(value)))


def _as_float(value: object) -> float:
    """Convert a pandas scalar to a float."""
    return float(str(value))


class Simulator:
    """Annual-step simulator over fragments and tracks.

    Parameters
    ----------
    dataset_dir : Path
        A compiled matrix dataset directory.
    treatment_eligibility : str, optional
        ``block`` (default) is whole-block operability over the managed part; ``strict``
        (nonstandard) treats eligible fragments and skips the rest; ``legacy`` (nonstandard)
        applies the last compiled row of the key at any age.
    """

    def __init__(self, dataset_dir: Path, treatment_eligibility: str = BLOCK) -> None:
        """Load the compiled dataset and initialize each fragment's offset age.

        Parameters
        ----------
        dataset_dir : Path
            The compiled dataset directory.
        treatment_eligibility : str, optional
            ``block`` (default) is whole-block operability over the managed part: a treatment
            applies only when every managed constituent fragment's track offers it, its own
            pre-event age lies inside a compiled window of that track, and the eligible rows
            agree; otherwise the whole block is refused and keeps its state. Fragments on a
            track with no treatments are the block's unmanaged part: they are outside the test
            and remain unchanged. ``strict`` (nonstandard, historical audit) treats the eligible
            fragments of a block and skips the rest. ``legacy`` (nonstandard, historical audit)
            applies the last compiled row of the key at any age.

        Raises
        ------
        ValueError
            When the policy is unknown, or ``strict`` is asked of a table without age windows.
        """
        if treatment_eligibility not in (STRICT, LEGACY, BLOCK):
            raise ValueError(f"treatment_eligibility must be {STRICT}, {LEGACY}, or {BLOCK}")
        self.treatment_eligibility = treatment_eligibility
        self.dataset_dir = Path(dataset_dir)
        self.fragments = pd.read_parquet(self.dataset_dir / "fragments.parquet")
        self.tracks = pd.read_parquet(self.dataset_dir / "tracks.parquet")
        self.treatments = pd.read_parquet(self.dataset_dir / "treatments.parquet")
        if "relative" not in self.treatments.columns:
            # Datasets compiled before relative age adjustment existed are absolute.
            self.treatments = self.treatments.assign(relative=0)
        else:
            self.treatments["relative"] = (
                pd.to_numeric(self.treatments["relative"], errors="coerce")
                .fillna(0)
                .astype("int64")
            )
        self.curves = pd.read_parquet(self.dataset_dir / "curves.parquet")
        self.features = pd.read_parquet(self.dataset_dir / "features.parquet")
        self.products = pd.read_parquet(self.dataset_dir / "products.parquet")
        self.accounts = pd.read_parquet(self.dataset_dir / "accounts.parquet")
        self._warn_on_dataset_defects()
        self.fragments["offset"] = self.fragments["age"].astype(int)
        self._initial_track = self.fragments["track_id"].to_numpy(copy=True)
        self._initial_offset = self.fragments["offset"].to_numpy(copy=True)
        self._arrays: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None
        self._product_kernel: ProductKernel | None = None
        # Filtered feature/product lists per tracked account set. A block-chain call that
        # reads three accounts should not scan all fourteen features and eighteen products
        # of every track it touches.
        self._feature_list_cache: dict[frozenset[str], dict[int, list[tuple[int, str]]]] = {}
        self._product_list_cache: dict[
            frozenset[str], dict[tuple[int, str], list[tuple[int, str]]]
        ] = {}
        # The same lists with each curve resolved to its integer table row, for the
        # single-event fast path (no per-call curve-id lookup).
        self._feature_row_cache: dict[frozenset[str] | None, dict[int, list[tuple[int, str]]]] = {}
        self._product_row_cache: dict[
            tuple[frozenset[str] | None, str], dict[int, list[tuple[int, str]]]
        ] = {}
        self._product_values: list[dict[str, object]] = []
        self._route_values: list[dict[str, object]] = []
        self._edge_values: list[dict[str, object]] = []
        self._spread_values: list[dict[str, object]] = []
        self._spread_membership: list[dict[str, object]] = []
        self._resilience_values: list[dict[str, object]] = []
        # An integer-age table for gather-based evaluation (see :class:`CurveTable`).
        self._curve_table = CurveTable.from_curves(self.curves)
        # Index the treatments, products, and fragments once, so a year's treatments do not
        # index the frames row by row.
        self._treatment_by_key: dict[tuple[int, str], tuple[int, int]] = {
            (_as_int(row.track_id), str(row.treatment)): (
                _as_int(row.new_track),
                _as_int(row.offset),
            )
            for row in self.treatments.itertuples(index=False)
        }
        # A track that offers any treatment is part of a block's managed part. A track with
        # no treatment rows is the unmanaged (for example retained) part: no treatment is
        # eligible there, so it neither vetoes a block treatment nor transitions.
        self._managed_tracks: frozenset[int] = frozenset(
            track for track, _treatment in self._treatment_by_key
        )
        # Every compiled treatment row with its age window, which is what the strict policy
        # resolves against the fragment's pre-event age.
        try:
            self._treatment_windows: TreatmentWindows | None = TreatmentWindows.from_frame(
                self.treatments
            )
        except TreatmentWindowError:
            self._treatment_windows = None
        if self.treatment_eligibility in (STRICT, BLOCK) and self._treatment_windows is None:
            raise ValueError(
                "the compiled treatments table has no begin/end columns, so the strict and "
                "whole-block policies cannot be applied; use treatment_eligibility='legacy'"
            )
        # One row per applied treatment, for the eligibility report.
        self.treatment_report: list[dict[str, object]] = []
        # Age adjustment mode per treatment: relative adds the offset to the fragment's
        # current age, absolute sets it. Kept separate so the transition tuple stays a
        # pair for every existing consumer.
        self._treatment_relative: dict[tuple[int, str], bool] = {
            (_as_int(row.track_id), str(row.treatment)): bool(_as_int(row.relative))
            for row in self.treatments.itertuples(index=False)
        }
        self._products_by_key: dict[tuple[int, str], list[tuple[int, str]]] = {}
        # The labels the products table holds, which are not features: their curves are windows
        # over a track's age rather than levels at a fragment's own age, and the product is produced
        # in the year its treatment is applied.
        # What each block produced in the year last applied, and over how much area, per product
        # label. A product criterion is read from this rather than from the feature join, which
        # holds no product at all; it is per-year state, so a reset clears it with the tracks too.
        self._produced: dict[str, dict[int, float]] = {}
        self._produced_area: dict[str, dict[int, float]] = {}
        self._product_labels: set[str] = {
            str(record.label) for record in self.products.itertuples(index=False)
        }
        for product in self.products.itertuples(index=False):
            key = (_as_int(product.track_id), str(product.treatment))
            self._products_by_key.setdefault(key, []).append(
                (_as_int(product.curve_id), str(product.label))
            )
        self._track_features: dict[int, list[tuple[int, str]]] = {}
        for feature in self.features.itertuples(index=False):
            self._track_features.setdefault(_as_int(feature.track_id), []).append(
                (_as_int(feature.curve_id), str(feature.label))
            )
        # The curve table row of the first feature with a given (track, label), so a
        # criterion series is a gather rather than a per-curve interpolation.
        self._label_row: dict[tuple[int, str], int] = {}
        for track, features in self._track_features.items():
            for curve_id, feature_name in features:
                row = self._curve_table.row(curve_id)
                if row is not None:
                    self._label_row.setdefault((track, feature_name), row)
        # The fragment-position index is rebuilt lazily (the caller may replace the frame).
        self._fragments_index_id = -1
        self._fragments_by_block: dict[int, list[int]] = {}
        # The fragment-to-feature join is precomputed as arrays and rebuilt only when a
        # treatment changes a fragment's track (or the frame is replaced).
        self._join_dirty = True
        self._join_frame_id = -1
        self._pair_frag = np.empty(0, dtype=np.int64)
        self._pair_label = np.empty(0, dtype=np.int64)
        self._pair_row = np.empty(0, dtype=np.int64)
        self._labels: list[str] = []
        # Precompute the feature side of the join once (the features table never changes):
        # the feature rows sorted by track code, with each curve's table row and the label
        # code resolved, so a rebuild is only a searchsorted and a vectorized expansion.
        self._track_ids = np.unique(self.tracks["track_id"].to_numpy(dtype=np.int64))
        feature_track = self.features["track_id"].to_numpy(dtype=np.int64)
        feature_curve = self.features["curve_id"].to_numpy(dtype=np.int64)
        feature_label = self.features["label"].astype(str).to_numpy()
        label_names, feature_label_code = np.unique(feature_label, return_inverse=True)
        self._labels = [str(name) for name in label_names]
        feature_codes = np.searchsorted(self._track_ids, feature_track)
        self._feature_order = np.argsort(feature_codes, kind="stable")
        self._feature_per_code = np.bincount(feature_codes, minlength=self._track_ids.size)
        self._feature_starts = np.zeros(self._track_ids.size, dtype=np.int64)
        if self._track_ids.size:
            self._feature_starts[1:] = np.cumsum(self._feature_per_code)[:-1]
        sorted_curve = feature_curve[self._feature_order]
        self._sorted_label_code = feature_label_code[self._feature_order]
        unique_curve, curve_inverse = np.unique(sorted_curve, return_inverse=True)
        row_lookup = np.zeros(unique_curve.size, dtype=np.int64)
        for index, curve_id in enumerate(unique_curve):
            curve_row = self._curve_table.row(int(curve_id))
            if curve_row is not None:
                row_lookup[index] = curve_row
        self._sorted_row = row_lookup[curve_inverse]
        # Per-label joins for the patch/edge criteria, rebuilt when the frame changes.
        self._criteria_cache: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        self._criteria_frame_id = -1

    def _rebuild_join(self) -> None:
        """Precompute the fragment-to-feature join as flat arrays.

        The join is ``(fragment position, curve row, label code)`` per feature of the
        fragment's track, so a year's account values are a vectorized gather. The feature
        side is precomputed once; only the fragment tracks change between rebuilds.
        """
        fragment_track = self.fragments["track_id"].to_numpy(dtype=np.int64)
        fragment_count = fragment_track.size
        if fragment_count == 0 or self._feature_order.size == 0:
            self._pair_frag = np.empty(0, dtype=np.int64)
            self._pair_label = np.empty(0, dtype=np.int64)
            self._pair_row = np.empty(0, dtype=np.int64)
            self._join_dirty = False
            self._join_frame_id = id(self.fragments)
            return
        fragment_codes = np.searchsorted(self._track_ids, fragment_track)
        per_fragment = self._feature_per_code[fragment_codes]
        pair_frag = np.repeat(np.arange(fragment_count, dtype=np.int64), per_fragment)
        cumulative = np.cumsum(per_fragment)
        block_start = cumulative - per_fragment
        within = np.arange(pair_frag.size, dtype=np.int64) - np.repeat(block_start, per_fragment)
        feature_rows = self._feature_starts[np.repeat(fragment_codes, per_fragment)] + within
        self._pair_frag = pair_frag
        self._pair_row = self._sorted_row[feature_rows]
        self._pair_label = self._sorted_label_code[feature_rows]
        self._join_dirty = False
        self._join_frame_id = id(self.fragments)

    def _block_index(self) -> dict[int, list[int]]:
        """Return the fragment positions per block, rebuilt when the frame is replaced."""
        if self._fragments_index_id != id(self.fragments):
            by_block: dict[int, list[int]] = {}
            for index, block in enumerate(self.fragments["block_id"].to_numpy()):
                by_block.setdefault(int(block), []).append(index)
            self._fragments_by_block = by_block
            self._fragments_index_id = id(self.fragments)
        return self._fragments_by_block

    def _curve_value(self, curve_id: int, x: float) -> float:
        """Evaluate a curve at one point: exact for integer ages, linear between them."""
        return self._curve_table.value(curve_id, x)

    def _warn_on_dataset_defects(self) -> None:
        """Warn when the product table would multiply or misname an account.

        A product row is recorded once per treated fragment, so an exact repeat multiplies its
        account. A repeated key with more than one curve is a sum of components and is left alone.
        An area-shaped label whose curve exceeds 1.0 is not a share of the block, so its account is
        not hectares.
        """
        duplicates = duplicate_product_keys(self.products)
        if not duplicates.empty:
            redundant = int((duplicates["rows"] - duplicates["curves"]).sum())
            affected = duplicates.loc[duplicates["rows"] > duplicates["curves"], "label"].unique()
            if redundant and len(affected):
                labels = ", ".join(sorted(str(label) for label in affected)[:5])
                warnings.warn(
                    f"{self.dataset_dir.name}: {redundant} redundant product rows across "
                    f"{len(duplicates)} repeated keys; a row is recorded once per treated "
                    "fragment, "
                    f"so an exact repeat multiplies the account. Labels: {labels}. "
                    "Recompile with a "
                    "builder that drops exact duplicate rows.",
                    UserWarning,
                    stacklevel=3,
                )
        rate_curves = area_products_with_rate_curves(self.products, self.curves)
        if not rate_curves.empty:
            labels = ", ".join(sorted(str(label) for label in rate_curves["label"].unique())[:5])
            warnings.warn(
                f"{self.dataset_dir.name}: {len(rate_curves)} area-shaped product rows have a "
                "curve "
                f"above 1.0 (max {float(rate_curves['max_y'].max()):.3f}); their account is not a "
                f"share of the block. Labels: {labels}.",
                UserWarning,
                stacklevel=3,
            )

    @classmethod
    def from_dataset(cls, dataset_dir: Path, treatment_eligibility: str = BLOCK) -> Simulator:
        """Build a simulator that reads the given compiled dataset.

        Parameters
        ----------
        dataset_dir : Path
            The compiled dataset directory.
        treatment_eligibility : str, optional
            ``block`` (default), ``strict``, or ``legacy``; see :class:`Simulator`.

        Returns
        -------
        Simulator
            The simulator for that dataset.
        """
        return cls(dataset_dir, treatment_eligibility=treatment_eligibility)

    def _transition_for(
        self, track: int, treatment: str, age: float
    ) -> tuple[int, int, bool] | None:
        """Return the transition a policy applies to a fragment, or None.

        Parameters
        ----------
        track : int
            The fragment's track before the event.
        treatment : str
            The treatment name.
        age : float
            The fragment's age before the event.

        Returns
        -------
        tuple of (int, int, bool) or None
            The destination track, the age offset, and whether the offset is relative to the
            pre-event age. None when the policy does not apply the treatment.
        """
        key = (int(track), str(treatment))
        if self._treatment_windows is None or self.treatment_eligibility == LEGACY:
            transition = self._treatment_by_key.get(key)
            if transition is None:
                return None
            return (transition[0], transition[1], bool(self._treatment_relative.get(key, False)))
        window = self._treatment_windows.resolve(int(track), str(treatment), age).window
        if window is None:
            return None
        return (window.new_track, window.new_offset, window.relative)

    def _block_refused(
        self,
        tracks: Sequence[int] | np.ndarray,
        offsets: Sequence[int] | np.ndarray,
        treatment: str,
    ) -> bool:
        """Return whether the whole-block policy refuses this treatment on these fragments.

        Operability is tested on the block's managed part: the fragments whose track offers at
        least one compiled treatment. Every managed fragment must be operable for the proposed
        treatment: its own track must offer the treatment, its own pre-event age must fall
        inside a compiled window of that track, and the eligible rows must agree. A missing
        treatment on a managed fragment vetoes the block as surely as an age outside its
        window. Fragments on tracks with no treatments are the block's unmanaged part and are
        outside the test.

        Parameters
        ----------
        tracks : numpy.ndarray
            The fragments' tracks before the event.
        offsets : numpy.ndarray
            The fragments' ages before the event.
        treatment : str
            The treatment name.

        Returns
        -------
        bool
            True when the policy is ``block`` and at least one managed fragment is inoperable
            for the treatment, for any reason.
        """
        if self.treatment_eligibility != BLOCK:
            return False
        return any(
            self._status_for(int(track), treatment, int(offset)) not in (SINGLE, EQUIVALENT)
            for track, offset in zip(tracks, offsets, strict=True)
            if int(track) in self._managed_tracks
        )

    def _status_for(self, track: int, treatment: str, age: float) -> str:
        """Return the eligibility status of a treatment on a fragment.

        Parameters
        ----------
        track : int
            The fragment's track before the event.
        treatment : str
            The treatment name.
        age : float
            The fragment's age before the event.

        Returns
        -------
        str
            One of ``absent``, ``outside``, ``single``, ``equivalent``, or ``conflict``.
        """
        if self._treatment_windows is None:
            return (
                ABSENT
                if self._treatment_by_key.get((int(track), str(treatment))) is None
                else SINGLE
            )
        return self._treatment_windows.resolve(int(track), str(treatment), age).status

    def reset(self) -> None:
        """Restore the mutable state (tracks and offsets) to the construction state.

        The static caches (curves, feature joins, treatment and product indexes) are kept,
        so a search can reuse one simulator across evaluations instead of reloading the
        dataset each time. The join is only invalidated when the tracks actually changed.
        """
        if not np.array_equal(self.fragments["track_id"].to_numpy(), self._initial_track):
            self.fragments["track_id"] = self._initial_track
            self._join_dirty = True
        self.fragments["offset"] = self._initial_offset
        self._criteria_frame_id = -1
        self._produced.clear()
        self._produced_area.clear()
        self._invalidate_state()

    def _invalidate_state(self) -> None:
        """Drop the cached fragment arrays and the prepared kernel after a state change."""
        self._arrays = None
        self._product_kernel = None

    def _spread_block_area(self) -> dict[int, float]:
        """Return each block's whole area, which is what a patch contribution is weighted by.

        Returns
        -------
        dict of int to float
            The area per block, in hectares, summed over its fragments.
        """
        grouped = self.fragments.groupby("block_id")["area_ha"].sum()
        areas = grouped.to_numpy(dtype=float)
        return {
            int(block): float(areas[index]) for index, block in enumerate(grouped.index.to_numpy())
        }

    def _fragment_arrays(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return (and cache) the fragments' track, offset, and area arrays.

        The arrays are rebuilt after any state change (a reset, a treatment, or an age
        step), so a search that prices many blocks reuses one set.

        Returns
        -------
        tuple of numpy.ndarray
            ``(track_id, offset, area_ha)`` as int64, int64, and float64 arrays.
        """
        cached = self._arrays
        if cached is None:
            cached = (
                self.fragments["track_id"].to_numpy(dtype=np.int64),
                self.fragments["offset"].to_numpy(dtype=np.int64),
                self.fragments["area_ha"].to_numpy(dtype=float),
            )
            self._arrays = cached
        return cached

    def _delivery_overrides(
        self, schedule: pd.DataFrame, offset: int, route_model: RouteModel
    ) -> dict[tuple[int, str], str]:
        """Return what a year's delivery targets decide, for the blocks nearest each of them.

        The reference declares an annual volume a mill must receive (``setMinimumAnnual``), and its
        own report states a period's figure as that annual volume times the period width — 80,000
        a year reads 800,000 over ten. Its achieved volume sits *just above* the figure in most
        periods, which is what filling a volume from whole blocks looks like. So each target takes
        the blocks that can reach it, **nearest first by haul cost**, until it has its volume;
        every block it does not take is left to the cost rule.

        Parameters
        ----------
        schedule : pandas.DataFrame
            The schedule, with ``block_id``, ``treatment`` and ``offset`` columns.
        offset : int
            The simulation offset the treatments are applied in.
        route_model : RouteModel
            The route model, whose delivery targets are filled.

        Returns
        -------
        dict of (int, str) to str
            The destination per ``(block, product)`` the targets decide.
        """
        overrides: dict[tuple[int, str], str] = {}
        tracks, offsets, areas = self._fragment_arrays()
        tracks = np.asarray(tracks)
        offsets = np.asarray(offsets)
        areas = np.asarray(areas)
        by_block = self._block_index()
        rows = list(schedule[schedule["offset"] == offset].itertuples(index=False))
        for delivery in route_model.delivery:
            if delivery.destination not in route_model.eligible(delivery.product):
                continue
            candidates: list[tuple[float, int, float]] = []
            for row in rows:
                block_id = _as_int(row.block_id)
                label = str(row.treatment)
                route = route_model.network.route(block_id, delivery.destination)
                if route is None:
                    continue
                produced = 0.0
                for index in by_block.get(block_id, []):
                    key = (int(tracks[index]), label)
                    if self._transition_for(key[0], key[1], int(offsets[index])) is None:
                        continue
                    fragment_offset = int(offsets[index])
                    area = float(areas[index])
                    for curve_id, product_label in self._products_by_key.get(key, []):
                        if product_label == delivery.product:
                            produced += area * self._curve_value(curve_id, fragment_offset)
                if produced > 0.0:
                    candidates.append((route.haul_cost, block_id, produced))
            candidates.sort()
            filled = 0.0
            for _cost, block_id, produced in candidates:
                if filled >= delivery.per_year:
                    break
                overrides[(block_id, delivery.product)] = delivery.destination
                filled += produced
        return overrides

    def apply_treatments(
        self,
        schedule: pd.DataFrame,
        offset: int,
        route_model: RouteModel | None = None,
        ledger: RouteCostLedger | None = None,
    ) -> set[int]:
        """Apply the treatments scheduled for a year and record their products.

        A product is produced when its treatment is applied to a fragment on the
        product's track; the yield is the fragment's area times the product curve at
        the pre-treatment offset. When a route model is given, each product is sent to an
        eligible destination (exclusive per product per block) and the route cost is
        recorded.

        Parameters
        ----------
        schedule : pandas.DataFrame
            The schedule, with ``block_id``, ``treatment``, and ``offset`` columns.
        offset : int
            The simulation offset to apply.
        route_model : RouteModel or None, optional
            The route model (destinations, eligibility, surplus) for routing products.
        ledger : RouteCostLedger or None, optional
            The route cost ledger to record the routed products into.

        Returns
        -------
        set of int
            The blocks that had at least one fragment treated.
        """
        if route_model is not None and route_model.delivery:
            route_model.set_overrides(self._delivery_overrides(schedule, offset, route_model))
        disturbed: set[int] = set()
        # What a product criterion reads is *this* year's production, so it starts empty each year:
        # left to accumulate, a criterion would select every block ever harvested rather than the
        # ones harvested now, which is a different patch.
        self._produced.clear()
        self._produced_area.clear()
        tracks = self.fragments["track_id"].to_numpy(copy=True)
        offsets = self.fragments["offset"].to_numpy(copy=True)
        areas = self.fragments["area_ha"].to_numpy(copy=True)
        by_block = self._block_index()
        changed = False
        report: dict[tuple[int, int, str], dict[str, float]] = {}
        for row in schedule[schedule["offset"] == offset].itertuples(index=False):
            block_id = _as_int(row.block_id)
            label = str(row.treatment)
            indices = by_block.get(block_id, [])
            track_ids = [int(tracks[index]) for index in indices]
            fragment_offsets = [int(offsets[index]) for index in indices]
            managed = [track in self._managed_tracks for track in track_ids]
            statuses = [
                self._status_for(track, label, fragment_offset)
                for track, fragment_offset in zip(track_ids, fragment_offsets, strict=True)
            ]
            refused_block = self._block_refused(
                tracks[indices] if indices else tracks[:0],
                offsets[indices] if indices else offsets[:0],
                label,
            )
            for position, index in enumerate(indices):
                track = track_ids[position]
                key = (track, label)
                fragment_offset = fragment_offsets[position]
                area = float(areas[index])
                status = statuses[position]
                is_managed = managed[position]
                transition = (
                    None
                    if refused_block or not is_managed
                    else self._transition_for(track, label, fragment_offset)
                )
                bucket = report.setdefault(
                    (int(offset), block_id, label),
                    {
                        "scheduled_area_ha": 0.0,
                        "treated_area_ha": 0.0,
                        "managed_area_ha": 0.0,
                        "ineligible_managed_area_ha": 0.0,
                        "unmanaged_area_ha": 0.0,
                        "block_refused_area_ha": 0.0,
                        f"status_{ABSENT}_area_ha": 0.0,
                        f"status_{OUTSIDE}_area_ha": 0.0,
                        f"status_{SINGLE}_area_ha": 0.0,
                        f"status_{EQUIVALENT}_area_ha": 0.0,
                        f"status_{CONFLICT}_area_ha": 0.0,
                    },
                )
                bucket["scheduled_area_ha"] += area
                bucket[f"status_{status}_area_ha"] += area
                if not is_managed:
                    bucket["unmanaged_area_ha"] += area
                else:
                    bucket["managed_area_ha"] += area
                    if status not in (SINGLE, EQUIVALENT):
                        bucket["ineligible_managed_area_ha"] += area
                    if refused_block:
                        bucket["block_refused_area_ha"] += area
                if transition is None:
                    continue
                bucket["treated_area_ha"] += area
                for curve_id, product_label in self._products_by_key.get(key, []):
                    value = area * self._curve_value(curve_id, fragment_offset)
                    self._product_values.append(
                        {"offset": offset, "account": product_label, "value": value}
                    )
                    produced = self._produced.setdefault(product_label, {})
                    produced[block_id] = produced.get(block_id, 0.0) + value
                    covered = self._produced_area.setdefault(product_label, {})
                    covered[block_id] = covered.get(block_id, 0.0) + area
                    if route_model is not None and route_model.delivers(product_label):
                        destination, route = route_model.assign(block_id, product_label)
                        if ledger is not None:
                            ledger.record(
                                offset, block_id, product_label, value, destination, route
                            )
                        self._route_values.append(
                            {
                                "offset": offset,
                                "block_id": block_id,
                                "destination": destination,
                                "product": product_label,
                                "volume": value,
                                "length_m": route.length_m if route is not None else 0.0,
                                "haul_cost": route.haul_cost if route is not None else 0.0,
                            }
                        )
                tracks[index] = transition[0]
                if transition[2]:
                    offsets[index] = offsets[index] + transition[1]
                else:
                    offsets[index] = transition[1]
                changed = True
                disturbed.add(block_id)
        for (row_offset, row_block, row_label), bucket in sorted(report.items()):
            self.treatment_report.append(
                {
                    "offset": row_offset,
                    "block_id": row_block,
                    "treatment": row_label,
                    **{name: round(value, 6) for name, value in bucket.items()},
                }
            )
        if changed:
            self.fragments["track_id"] = tracks
            self.fragments["offset"] = offsets
            self._invalidate_state()
            self._join_dirty = True
        return disturbed

    def account_values(self, offset: int) -> list[dict[str, object]]:
        """Compute the feature account values for the current state.

        A feature label may appear on several tracks; the value is the sum of the area
        times the feature curve at the fragment's offset, over the precomputed join. The
        curves are evaluated with a single integer-age table gather.

        Parameters
        ----------
        offset : int
            The simulation offset to label the values with.

        Returns
        -------
        list of dict
            One ``{"offset", "account", "value"}`` record per feature account.
        """
        if self._join_dirty or self._join_frame_id != id(self.fragments):
            self._rebuild_join()
        if self._pair_frag.size == 0:
            return []
        offsets = self.fragments["offset"].to_numpy(dtype=float)
        areas = self.fragments["area_ha"].to_numpy(dtype=float)
        yields = self._curve_table.gather(self._pair_row, offsets[self._pair_frag])
        values = areas[self._pair_frag] * yields
        totals = np.bincount(self._pair_label, weights=values, minlength=len(self._labels))
        return [
            {"offset": offset, "account": self._labels[index], "value": float(total)}
            for index, total in enumerate(totals)
        ]

    def block_criteria(self, label: str) -> dict[int, float]:
        """Return the per-block value of a criterion label.

        A **feature** is a level: the area-weighted mean of its curve over the block's fragments,
        so a half disturbed block has a value of 0.5. A **product** is a flow: what the block
        produced in the year last applied, because a product's curve is the window over a track's
        age in which its treatment may be applied, and what it yields is produced in the year of
        the treatment. A
        product is not a feature, and asking the feature join for one returns nothing at all — which
        is how a harvested patch criterion once produced every cell zero. Both are the patch
        membership criterion of the patch accounts (see ``ws4.patch.accounts``).

        Parameters
        ----------
        label : str
            The criterion label: a feature (for example ``feature.Seral.young``) or a product (for
            example ``product.harvested``).

        Returns
        -------
        dict of int to float
            The criterion value per block.
        """
        if label in self._product_labels:
            # A criterion is a share of the **block**, so the denominator is the block's whole area,
            # not the area the treatment happened to cover: a block whose managed portion was
            # treated
            # and whose unmanaged portion was not has a criterion of the managed share, and its
            # contribution to a patch is that share of its area. Dividing by the treated area
            # instead
            # made every treated block count as wholly harvested, which put the harvested family at
            # 1.38 times the reference's area — the unmanaged fraction, to the third decimal.
            produced = self._produced.get(label, {})
            areas = self.fragments["area_ha"].to_numpy(dtype=float)
            blocks = self.fragments["block_id"].to_numpy(dtype=np.int64)
            unique, inverse = np.unique(blocks, return_inverse=True)
            whole = np.bincount(inverse, weights=areas, minlength=unique.size)
            by_block = {int(block): float(whole[index]) for index, block in enumerate(unique)}
            return {
                block: (value / by_block[block]) if by_block.get(block, 0.0) > 0.0 else 0.0
                for block, value in produced.items()
            }
        pair_frag, pair_row = self._criteria_join(label)
        if pair_frag.size == 0:
            return {}
        offsets = self.fragments["offset"].to_numpy(dtype=float)
        areas = self.fragments["area_ha"].to_numpy(dtype=float)
        yields = self._curve_table.gather(pair_row, offsets[pair_frag])
        frag_area = areas[pair_frag]
        weighted = frag_area * yields
        blocks = self.fragments["block_id"].to_numpy(dtype=np.int64)[pair_frag]
        unique, inverse = np.unique(blocks, return_inverse=True)
        numerator = np.bincount(inverse, weights=weighted, minlength=unique.size)
        denominator = np.bincount(inverse, weights=frag_area, minlength=unique.size)
        return {
            int(block): float(numerator[index] / denominator[index])
            if denominator[index] > 0.0
            else 0.0
            for index, block in enumerate(unique)
        }

    def block_criteria_series(
        self, block_id: int, events: Sequence[tuple[str, int]], label: str, years: int
    ) -> dict[int, float]:
        """Return one block's area-weighted criterion value per year under a chain.

        The criterion is the area-weighted mean of the label's curve over the block's
        fragments, isolated as in :meth:`block_chain`. A block's value depends only on its
        own chain, so this is cacheable per ``(block, chain, label)`` and never needs the
        whole schedule's state. The years are evaluated as one gather over the curve table
        rather than a curve call per year.

        Parameters
        ----------
        block_id : int
            The block.
        events : sequence of (str, int)
            The treatments and the year each is applied.
        label : str
            The criterion feature label.
        years : int
            The horizon, in years.

        Returns
        -------
        dict of int to float
            The criterion value per year.
        """
        positions = self._block_index().get(int(block_id), [])
        if not positions:
            return {}
        # A year can carry more than one treatment, applied in chain order; keying by year alone
        # dropped all but the last, so the series priced neither the first treatment's products
        # nor its transition.
        by_year: dict[int, list[str]] = {}
        for treatment, year in events:
            by_year.setdefault(int(year), []).append(str(treatment))
        arrays_track, arrays_offset, arrays_area = self._fragment_arrays()
        tracks = np.asarray(arrays_track[positions], dtype=np.int64)
        offsets = np.asarray(arrays_offset[positions], dtype=np.int64)
        areas = np.asarray(arrays_area[positions], dtype=np.float64)
        total_area = float(areas.sum())
        if total_area <= 0.0 or self._curve_table.table.shape[0] == 0:
            return dict.fromkeys(range(years), 0.0)
        count = len(positions)
        if label in self._product_labels:
            # A product is not a feature. A feature's curve is a level read at the fragment's own
            # age; a product's curve is the window over the **track's** age in which its treatment
            # may be applied, and the product is produced **in the year the treatment is applied**.
            # So a product criterion is a flow, computed here the way `apply_treatments` computes
            # the product accounts — same lookup, same curve, same year — rather than a level at the
            # fragment's age, which once put a block's harvested value ten years after it was
            # harvested. Reading it as a level is not a small error but a different quantity.
            flow = np.zeros(years, dtype=np.float64)
            cursor = 0
            for event_year, treatments in sorted(by_year.items()):
                if event_year >= years:
                    break
                if event_year > cursor:
                    offsets = offsets + (event_year - cursor)
                    cursor = event_year
                produced = 0.0
                for treatment in treatments:
                    if self._block_refused(tracks, offsets, treatment):
                        continue
                    for index in range(count):
                        key = (int(tracks[index]), treatment)
                        transition = self._transition_for(key[0], key[1], int(offsets[index]))
                        if transition is None:
                            continue
                        offset = int(offsets[index])
                        for curve_id, product_label in self._products_by_key.get(key, []):
                            if product_label == label:
                                produced += float(areas[index]) * self._curve_value(
                                    curve_id, offset
                                )
                        tracks[index] = transition[0]
                        offsets[index] = (
                            offsets[index] + transition[1] if transition[2] else transition[1]
                        )
                # The criterion is a share of the block, as in ``block_criteria``: the
                # denominator is the block's whole area, not the area the treatments covered.
                flow[event_year] = produced / total_area
            return dict(enumerate(flow.tolist()))
        label_row = self._label_row
        rows = np.zeros((years, count), dtype=np.int64)
        ages = np.empty((years, count), dtype=np.int64)
        present = np.zeros((years, count), dtype=bool)
        current = np.zeros(count, dtype=np.int64)
        has = np.zeros(count, dtype=bool)
        for index in range(count):
            row = label_row.get((int(tracks[index]), label))
            if row is not None:
                current[index] = row
                has[index] = True

        steps = np.arange(years, dtype=np.int64)

        def fill(start: int, stop: int, offset_vec: np.ndarray) -> None:
            """Record the constant track and the age trajectory over ``[start, stop)``."""
            if stop <= start:
                return
            rows[start:stop] = current
            # ``offset_vec`` holds each fragment's age at ``start``; the trajectory runs from
            # there, so the years after an event read the curve at the age the stand really has.
            ages[start:stop] = offset_vec + (steps[start:stop, None] - start)
            present[start:stop] = has

        cursor = 0
        for event_year, treatments in sorted(by_year.items()):
            if event_year >= years:
                break
            fill(cursor, event_year, offsets)
            offsets = offsets + (event_year - cursor)
            for treatment in treatments:
                if self._block_refused(tracks, offsets, treatment):
                    continue
                for index in range(count):
                    key = (int(tracks[index]), treatment)
                    transition = self._transition_for(key[0], key[1], int(offsets[index]))
                    if transition is not None:
                        tracks[index] = transition[0]
                        offsets[index] = (
                            offsets[index] + transition[1] if transition[2] else transition[1]
                        )
                        row = label_row.get((transition[0], label))
                        current[index] = 0 if row is None else row
                        has[index] = row is not None
            cursor = event_year
        fill(cursor, years, offsets)
        values = self._curve_table.gather(rows.reshape(-1), ages.reshape(-1)).reshape(years, count)
        if not present.all():  # the common case is every fragment carrying the label
            values[~present] = 0.0
        series = values @ areas / total_area
        return dict(enumerate(series.tolist()))

    def block_chain(
        self,
        block_id: int,
        events: Sequence[tuple[str, int]],
        years: int,
        feature_offsets: Collection[int] | None = None,
        accounts: Collection[str] | None = None,
    ) -> dict[tuple[int, str], float]:
        """Return one block's account values over a horizon under a chain of treatments.

        The block's fragments are simulated in isolation: each ``(treatment, year)`` event
        is applied in its year (a no-op where the fragment's track does not offer it), and
        every fragment's offset advances one year per step. The result is
        ``(year, label) -> value``, so a schedule's account values are the empty-schedule
        base plus a per-block delta. A block may be treated more than once (rotations);
        events are applied in year order.

        Parameters
        ----------
        block_id : int
            The block.
        events : sequence of (str, int)
            The treatments and the year each is applied.
        years : int
            The horizon, in years.
        feature_offsets : collection of int, optional
            Return feature cells only at these years. Products are always returned at their
            treatment years. ``None`` returns every feature year.
        accounts : collection of str, optional
            Restrict feature and product labels to these accounts. ``None`` returns all
            labels carried by the block's tracks.

        Returns
        -------
        dict of (int, str) to float
            The account value per year and label (non-zero entries only). Feature labels
            and the product labels produced by the treatments are both included.
        """
        positions = self._block_index().get(int(block_id), [])
        if not positions:
            return {}
        if feature_offsets is not None and len(events) <= 1:
            return self._block_chain_short(positions, events, years, feature_offsets, accounts)
        # A year can carry more than one treatment (a thinning and its surface-fuel follow-up
        # are commonly scheduled in the same year). Keying by offset alone silently dropped all
        # but the last, so the chain priced neither the first treatment's products nor its
        # transition.
        by_offset: dict[int, list[str]] = {}
        for treatment, offset in events:
            by_offset.setdefault(int(offset), []).append(str(treatment))
        arrays_track, arrays_offset, arrays_area = self._fragment_arrays()
        tracks = arrays_track[positions]
        offsets = arrays_offset[positions]
        areas = arrays_area[positions]
        wanted = None if feature_offsets is None else set(feature_offsets)
        wanted_accounts = None if accounts is None else set(accounts)
        if wanted_accounts is None:
            features = self._track_features
            products = self._products_by_key
        else:
            accounts_key = frozenset(wanted_accounts)
            features = self._feature_lists(accounts_key)
            products = self._product_lists(accounts_key)
        totals: dict[tuple[int, str], float] = {}
        # Offset -1 is the pre-simulation snapshot.
        if wanted is None or -1 in wanted:
            for index in range(len(positions)):
                area = float(areas[index])
                offset = int(offsets[index])
                for curve_id, label in features.get(int(tracks[index]), ()):
                    value = area * self._curve_value(curve_id, offset)
                    key = (-1, label)
                    totals[key] = totals.get(key, 0.0) + value
        if wanted is not None:
            # A target usually reads a feature at a handful of period ends. Jump between
            # treatment years and those checkpoints instead of stepping every feature
            # curve through all 200 years.
            checkpoints = sorted({step for step in wanted if step >= 0} | set(by_offset))
            current_year = 0
            for step in checkpoints:
                if step >= years:
                    break
                if step > current_year:
                    offsets += step - current_year
                    current_year = step
                step_treatments = by_offset.get(step)
                if step_treatments:
                    for treatment_label in step_treatments:
                        if self._block_refused(tracks, offsets, treatment_label):
                            continue
                        for index in range(len(positions)):
                            current = int(tracks[index])
                            transition = self._transition_for(
                                current, treatment_label, int(offsets[index])
                            )
                            if transition is not None:
                                area = float(areas[index])
                                offset = int(offsets[index])
                                for curve_id, product_label in products.get(
                                    (current, treatment_label), ()
                                ):
                                    value = area * self._curve_value(curve_id, offset)
                                    key = (step, product_label)
                                    totals[key] = totals.get(key, 0.0) + value
                                tracks[index] = transition[0]
                                offsets[index] = (
                                    offsets[index] + transition[1]
                                    if transition[2]
                                    else transition[1]
                                )
                if step in wanted:
                    for index in range(len(positions)):
                        area = float(areas[index])
                        offset = int(offsets[index])
                        for curve_id, label in features.get(int(tracks[index]), ()):
                            value = area * self._curve_value(curve_id, offset)
                            key = (step, label)
                            totals[key] = totals.get(key, 0.0) + value
            return totals
        for step in range(years):
            treatments = by_offset.get(step)
            if treatments:
                for treatment in treatments:
                    if self._block_refused(tracks, offsets, treatment):
                        continue
                    for index in range(len(positions)):
                        current = int(tracks[index])
                        transition = self._transition_for(current, treatment, int(offsets[index]))
                        if transition is not None:
                            area = float(areas[index])
                            offset = int(offsets[index])
                            for curve_id, product_label in products.get((current, treatment), ()):
                                value = area * self._curve_value(curve_id, offset)
                                key = (step, product_label)
                                totals[key] = totals.get(key, 0.0) + value
                            tracks[index] = transition[0]
                            offsets[index] = (
                                offsets[index] + transition[1] if transition[2] else transition[1]
                            )
            for index in range(len(positions)):
                area = float(areas[index])
                offset = int(offsets[index])
                for curve_id, label in features.get(int(tracks[index]), ()):
                    value = area * self._curve_value(curve_id, offset)
                    key = (step, label)
                    totals[key] = totals.get(key, 0.0) + value
            offsets += 1
        return totals

    def _feature_lists(self, accounts: frozenset[str]) -> dict[int, list[tuple[int, str]]]:
        """Return the cached feature rows per track, filtered to the tracked accounts."""
        cached = self._feature_list_cache.get(accounts)
        if cached is not None:
            return cached
        index = {
            track: [item for item in items if item[1] in accounts]
            for track, items in self._track_features.items()
        }
        self._feature_list_cache[accounts] = index
        return index

    def _product_lists(
        self, accounts: frozenset[str]
    ) -> dict[tuple[int, str], list[tuple[int, str]]]:
        """Return the cached product rows per (track, treatment), filtered to the accounts."""
        cached = self._product_list_cache.get(accounts)
        if cached is not None:
            return cached
        index = {
            key: [item for item in items if item[1] in accounts]
            for key, items in self._products_by_key.items()
        }
        self._product_list_cache[accounts] = index
        return index

    def _table_value(self, row: int, age: int) -> float:
        """Return a precomputed curve row's value at an integer age (clamped)."""
        table = self._curve_table.table
        if age >= self._curve_table.age_max:
            return float(table[row, self._curve_table.age_max])
        if age <= 0:
            return float(table[row, 0])
        return float(table[row, age])

    def _feature_rows(self, accounts: Collection[str] | None) -> dict[int, list[tuple[int, str]]]:
        """Return the cached table rows per track, filtered to the tracked accounts."""
        key = None if accounts is None else frozenset(accounts)
        cached = self._feature_row_cache.get(key)
        if cached is not None:
            return cached
        index: dict[int, list[tuple[int, str]]] = {}
        for track, items in self._track_features.items():
            rows: list[tuple[int, str]] = []
            for curve_id, label in items:
                if key is not None and label not in key:
                    continue
                row = self._curve_table.row(curve_id)
                if row is not None:
                    rows.append((row, label))
            if rows:
                index[track] = rows
        self._feature_row_cache[key] = index
        return index

    def _product_rows(
        self, accounts: Collection[str] | None, treatment: str
    ) -> dict[int, list[tuple[int, str]]]:
        """Return the cached product table rows per track for one treatment."""
        key = (None if accounts is None else frozenset(accounts), treatment)
        cached = self._product_row_cache.get(key)
        if cached is not None:
            return cached
        accounts_key = key[0]
        index: dict[int, list[tuple[int, str]]] = {}
        for (track, treat), items in self._products_by_key.items():
            if treat != treatment:
                continue
            rows: list[tuple[int, str]] = []
            for curve_id, label in items:
                if accounts_key is not None and label not in accounts_key:
                    continue
                row = self._curve_table.row(curve_id)
                if row is not None:
                    rows.append((row, label))
            if rows:
                index[track] = rows
        self._product_row_cache[key] = index
        return index

    def _block_chain_short(
        self,
        positions: Sequence[int],
        events: Sequence[tuple[str, int]],
        years: int,
        feature_offsets: Collection[int],
        accounts: Collection[str] | None,
    ) -> dict[tuple[int, str], float]:
        """Price a block with no treatment or one treatment, without the checkpoint loop.

        This is the shape almost every candidate chain has, so it is worth a direct path:
        advance to the event year once, record the products on the pre-treatment track,
        then read the features at each target checkpoint on the right side of the event.
        """
        arrays_track, arrays_offset, arrays_area = self._fragment_arrays()
        features = self._feature_rows(accounts)
        wanted = frozenset(feature_offsets)
        snapshot = -1 in wanted
        event = events[0] if events else None
        treatment = str(event[0]) if event is not None else None
        event_year = int(event[1]) if event is not None else -1
        applied = event is not None and event_year < years
        products = self._product_rows(accounts, treatment) if applied and treatment else {}
        refused = False
        if applied and treatment is not None:
            event_tracks = np.asarray(
                [int(arrays_track[position]) for position in positions], dtype=np.int64
            )
            event_offsets = np.asarray(
                [int(arrays_offset[position]) + event_year for position in positions],
                dtype=np.int64,
            )
            refused = self._block_refused(event_tracks, event_offsets, treatment)
        totals: dict[tuple[int, str], float] = {}
        for position in positions:
            track = int(arrays_track[position])
            offset = int(arrays_offset[position])
            area = float(arrays_area[position])
            if snapshot:
                for row, label in features.get(track, ()):
                    key = (-1, label)
                    totals[key] = totals.get(key, 0.0) + area * self._table_value(row, offset)
            after_track = -1
            after_offset = 0
            if applied and treatment is not None and not refused:
                produced_at = offset + event_year
                transition = self._transition_for(track, treatment, produced_at)
                if transition is not None:
                    after_track = transition[0]
                    after_offset = produced_at + transition[1] if transition[2] else transition[1]
                    for row, label in products.get(track, ()):
                        key = (event_year, label)
                        totals[key] = totals.get(key, 0.0) + area * self._table_value(
                            row, produced_at
                        )
            for year in wanted:
                if year < 0 or year >= years:
                    continue
                if after_track >= 0 and year >= event_year:
                    track_at = after_track
                    offset_at = after_offset + (year - event_year)
                else:
                    track_at = track
                    offset_at = offset + year
                for row, label in features.get(track_at, ()):
                    key = (year, label)
                    totals[key] = totals.get(key, 0.0) + area * self._table_value(row, offset_at)
        return totals

    def block_chain_products(
        self, block_id: int, events: Sequence[tuple[str, int]]
    ) -> dict[tuple[int, str], float]:
        """Return the product cells a treatment chain makes on a block.

        The value at each event is the fragment area times the product curve at the
        fragment's offset in that event's year: the fragment ages between events and resets
        on each treatment. This is the product part of :meth:`block_chain` without stepping
        every year, so it costs O(fragments x events).

        Parameters
        ----------
        block_id : int
            The block.
        events : sequence of (str, int)
            The treatments and the year each is applied.

        Returns
        -------
        dict of (int, str) to float
            The product value per ``(year, label)`` cell (non-zero entries only).
        """
        positions = self._block_index().get(int(block_id), [])
        if not positions or not events:
            return {}
        if HAVE_NUMBA:
            kernel = self._product_kernel
            if kernel is None or kernel.policy != self.treatment_eligibility:
                kernel = ProductKernel(self)
                self._product_kernel = kernel
            return kernel.products(block_id, events)
        by_offset: dict[int, list[str]] = {}
        for treatment, offset in events:
            by_offset.setdefault(int(offset), []).append(str(treatment))
        arrays_track, arrays_offset, arrays_area = self._fragment_arrays()
        tracks = arrays_track[positions]
        offsets = arrays_offset[positions]
        areas = arrays_area[positions]
        totals: dict[tuple[int, str], float] = {}
        current = 0
        for offset in sorted(by_offset):
            gap = offset - current
            if gap:
                offsets = offsets + gap
                current = offset
            for treatment in by_offset[offset]:
                if self._block_refused(tracks, offsets, treatment):
                    continue
                for index in range(len(positions)):
                    key = (int(tracks[index]), treatment)
                    transition = self._transition_for(key[0], key[1], int(offsets[index]))
                    if transition is None:
                        continue
                    area = float(areas[index])
                    fragment_offset = int(offsets[index])
                    for curve_id, product_label in self._products_by_key.get(key, []):
                        value = area * self._curve_value(curve_id, fragment_offset)
                        cell = (offset, product_label)
                        totals[cell] = totals.get(cell, 0.0) + value
                    tracks[index] = transition[0]
                    offsets[index] = (
                        offsets[index] + transition[1] if transition[2] else transition[1]
                    )
        return totals

    def block_trajectory(
        self, block_id: int, treatment: str | None, year: int, years: int
    ) -> dict[tuple[int, str], float]:
        """Return one block's account values over a horizon under a single treatment.

        This is :meth:`block_chain` with at most one event; see it for the semantics.

        Parameters
        ----------
        block_id : int
            The block.
        treatment : str or None
            The treatment to apply, or None for no treatment.
        year : int
            The year to apply the treatment.
        years : int
            The horizon, in years.

        Returns
        -------
        dict of (int, str) to float
            The account value per year and label (non-zero entries only).
        """
        events: list[tuple[str, int]] = [] if treatment is None else [(str(treatment), int(year))]
        return self.block_chain(block_id, events, years)

    def block_products(self, block_id: int, treatment: str, year: int) -> dict[str, float]:
        """Return the product values a treatment makes on a block.

        The value is the fragment area times the product curve at the pre-treatment
        offset **at the treatment year** (the fragment ages ``year`` steps before the
        treatment), summed over the block's fragments. This is the product part of
        :meth:`block_trajectory` without stepping the horizon, so it costs O(fragments)
        rather than O(fragments x years).

        Parameters
        ----------
        block_id : int
            The block.
        treatment : str
            The treatment to apply.
        year : int
            The year the treatment is applied.

        Returns
        -------
        dict of str to float
            The product value per product label (non-zero entries only).
        """
        positions = self._block_index().get(int(block_id), [])
        if not positions:
            return {}
        tracks = self.fragments["track_id"].to_numpy()
        offsets = self.fragments["offset"].to_numpy()
        areas = self.fragments["area_ha"].to_numpy(dtype=float)
        totals: dict[str, float] = {}
        for index in positions:
            key = (int(tracks[index]), str(treatment))
            offset = int(offsets[index]) + int(year)
            if self._transition_for(key[0], key[1], offset) is None:
                continue
            area = float(areas[index])
            for curve_id, product_label in self._products_by_key.get(key, []):
                value = area * self._curve_value(curve_id, offset)
                totals[product_label] = totals.get(product_label, 0.0) + value
        return totals

    def block_route_events(
        self,
        block_id: int,
        events: Sequence[tuple[str, int]],
        years: int,
        route_model: RouteModel,
    ) -> tuple[RouteEvent, ...]:
        """Return one block's routed products over a horizon under a treatment chain.

        The block's fragments are simulated in isolation (like :meth:`block_chain`), and
        each produced product that the route model delivers is returned as
        ``(year, block, product, volume, destination, route)``. The events are independent
        of the rest of the schedule when every road is open and no delivery target is set,
        which is what lets the optimizer cache and replay them.

        Parameters
        ----------
        block_id : int
            The block.
        events : sequence of (str, int)
            The treatments and the year each is applied.
        years : int
            The horizon, in years.
        route_model : RouteModel
            The route model (destinations, eligibility, surplus).

        Returns
        -------
        tuple of (int, int, str, float, str, Route or None)
            The routed products, in simulation order.
        """
        positions = self._block_index().get(int(block_id), [])
        if not positions:
            return ()
        by_offset: dict[int, list[str]] = {}
        for treatment, offset in events:
            by_offset.setdefault(int(offset), []).append(str(treatment))
        tracks = self.fragments["track_id"].to_numpy()[positions].astype(np.int64)
        offsets = self.fragments["offset"].to_numpy()[positions].astype(np.int64)
        areas = self.fragments["area_ha"].to_numpy()[positions].astype(float)
        routed: list[RouteEvent] = []
        for step in range(years):
            treatments = by_offset.get(step)
            if treatments:
                for treatment in treatments:
                    for index in range(len(positions)):
                        key = (int(tracks[index]), treatment)
                        transition = self._transition_for(key[0], key[1], int(offsets[index]))
                        if transition is None:
                            continue
                        offset = int(offsets[index])
                        area = float(areas[index])
                        for curve_id, product_label in self._products_by_key.get(key, []):
                            value = area * self._curve_value(curve_id, offset)
                            if route_model.delivers(product_label):
                                destination, route = route_model.assign(
                                    int(block_id), product_label
                                )
                                routed.append(
                                    (
                                        step,
                                        int(block_id),
                                        product_label,
                                        value,
                                        destination,
                                        route,
                                    )
                                )
                        tracks[index] = transition[0]
                        offsets[index] = (
                            offsets[index] + transition[1] if transition[2] else transition[1]
                        )
            offsets += 1
        return tuple(routed)

    def block_route_chain(
        self,
        block_id: int,
        events: Sequence[tuple[str, int]],
        years: int,
        route_model: RouteModel,
        route_accounts: Sequence[RouteAccount],
    ) -> dict[tuple[int, str], float]:
        """Return one block's route-account values over a horizon under a treatment chain.

        The block's fragments are simulated in isolation (like :meth:`block_chain`), but its
        produced products are routed with ``route_model`` and recorded into a fresh summary
        ledger; the ledger's account values are returned as ``(year, account) -> value``.
        This is the additive view used when no per-segment account needs the whole schedule;
        the optimizer replays :meth:`block_route_events` when build or maintenance is priced.

        Parameters
        ----------
        block_id : int
            The block.
        events : sequence of (str, int)
            The treatments and the year each is applied.
        years : int
            The horizon, in years.
        route_model : RouteModel
            The route model (destinations, eligibility, surplus).
        route_accounts : sequence of RouteAccount
            The route accounts to resolve.

        Returns
        -------
        dict of (int, str) to float
            The route account value per year and account (non-zero entries only).
        """
        if not route_accounts:
            return {}
        ledger = RouteCostLedger(route_model.network, collect=False)
        for event in self.block_route_events(block_id, events, years, route_model):
            ledger.record(*event)
        frame = ledger.account_values(route_accounts)
        return {
            (int(str(row.offset)), str(row.account)): float(str(row.value))
            for row in frame.itertuples(index=False)
        }

    def block_route_accounts(
        self,
        block_id: int,
        treatment: str | None,
        year: int,
        years: int,
        route_model: RouteModel,
        route_accounts: Sequence[RouteAccount],
    ) -> dict[tuple[int, str], float]:
        """Return one block's route-account values under a single treatment.

        This is :meth:`block_route_chain` with at most one event; see it for the semantics.

        Parameters
        ----------
        block_id : int
            The block.
        treatment : str or None
            The treatment to apply, or None.
        year : int
            The year to apply the treatment.
        years : int
            The horizon, in years.
        route_model : RouteModel
            The route model.
        route_accounts : sequence of RouteAccount
            The route accounts to resolve.

        Returns
        -------
        dict of (int, str) to float
            The route account value per year and account (non-zero entries only).
        """
        events: list[tuple[str, int]] = [] if treatment is None else [(str(treatment), int(year))]
        return self.block_route_chain(block_id, events, years, route_model, route_accounts)

    def _criteria_join(self, label: str) -> tuple[np.ndarray, np.ndarray]:
        """Return the fragment positions and curve-table rows for a feature label."""
        if self._criteria_frame_id != id(self.fragments):
            self._criteria_cache = {}
            self._criteria_frame_id = id(self.fragments)
        cached = self._criteria_cache.get(label)
        if cached is not None:
            return cached
        feature = self.features[self.features["label"] == label]
        by_track: dict[int, list[int]] = {}
        for track, curve in zip(
            feature["track_id"].to_numpy(), feature["curve_id"].to_numpy(), strict=True
        ):
            by_track.setdefault(int(track), []).append(self._curve_table.row(int(curve)) or 0)
        pair_frag: list[int] = []
        pair_row: list[int] = []
        for position, track in enumerate(self.fragments["track_id"].to_numpy()):
            for row in by_track.get(int(track), ()):
                pair_frag.append(position)
                pair_row.append(row)
        result = (
            np.asarray(pair_frag, dtype=np.int64),
            np.asarray(pair_row, dtype=np.int64),
        )
        self._criteria_cache[label] = result
        return result

    def simulate(
        self,
        schedule: pd.DataFrame,
        years: int,
        network: RouteNetwork | None = None,
        route_model: RouteModel | None = None,
        ledger: RouteCostLedger | None = None,
        edge_elements: Sequence[EdgeElement] = (),
        edges: Sequence[tuple[int, int, float]] = (),
        spread_accounts: Sequence[SpreadAccount] = (),
        spread_edges: Sequence[tuple[int, int, float]] = (),
        spread_points: Mapping[int, Point] | None = None,
        dhi_account: DhiAccount | None = None,
        structure_habitat_account: StructureHabitatAccount | None = None,
        resilience: bool = False,
    ) -> pd.DataFrame:
        """Replay a schedule and return the account values, without writing files.

        Parameters
        ----------
        schedule : pandas.DataFrame
            The schedule, with ``block_id``, ``treatment``, and ``offset`` columns.
        years : int
            The number of annual steps.
        network : RouteNetwork or None, optional
            The road network for routing products to destinations.
        route_model : RouteModel or None, optional
            The route model. When omitted but ``network`` is given, a default model over
            that network is used.
        ledger : RouteCostLedger or None, optional
            The route cost ledger to record routed products into.
        edge_elements : sequence of EdgeElement, optional
            Edge contrast elements. When given with ``edges``, an edge contrast account
            value per element per year is added to the account values.
        edges : sequence of (int, int, float), optional
            The adjacency edges ``(src, dst, shared_length)`` for the edge contrast.
        spread_accounts : sequence of SpreadAccount, optional
            Spread-connectivity accounts to compute per year. They need ``spread_edges`` and
            ``spread_points``, and are appended to the account values like the edge accounts.
        spread_edges : sequence of (int, int, float), optional
            The topology edges with their distances ``(src, dst, distance_m)``, which is what a
            spread bearing is read from.
        spread_points : mapping of int to tuple of float or None, optional
            The ``(x, y)`` centroid of each block in metres.
        dhi_account : DhiAccount or None, optional
            Static Dynamic Habitat Index values per block. When given, the
            simulator records the DHI total and area-weighted mean for the
            blocks not yet treated. The account does not change growth.
        structure_habitat_account : StructureHabitatAccount or None, optional
            Static Coops et al. (2016) structure habitat metrics per block. When
            given, the simulator records component means and class areas for the
            blocks not yet treated. The account does not change growth.
        resilience : bool, optional
            When True, compute the descriptive connectivity, age-class, and
            fragmentation metrics from the topology and the simulated ages.
            Requires ``edges`` and does not change growth or the objective.

        Returns
        -------
        pandas.DataFrame
            The account values, with ``year``, ``account``, and ``value`` columns. Feature
            and product accounts are both included: a treatment's products are recorded as
            account values in the year they are produced, so every simulated account is
            scoreable.
        """
        model = route_model
        if model is None and network is not None:
            model = RouteModel(network)
        records: list[dict[str, object]] = []
        self.treatment_report = []
        self._product_values = []
        self._route_values = []
        self._edge_values = []
        self._spread_values = []
        self._spread_membership = []
        self._resilience_values = []
        spread_labels = sorted({account.criteria for account in spread_accounts})
        criteria_labels = sorted(
            {element.attribute1 for element in edge_elements}
            | {element.attribute2 for element in edge_elements}
            | set(spread_labels)
        )
        # Offset -1 is the instantaneous pre-simulation snapshot. Record it before any
        # treatment is applied; the first treatment offset (0) is the first simulation
        # step, and period 1 covers offsets 0 through period_width - 1.
        records.extend(self.account_values(-1))
        resilience_area: dict[int, float] = {}
        resilience_edges: list[tuple[int, int, float]] = []
        if resilience:
            if not edges:
                raise ValueError("resilience metrics need a topology (set edges or topology_csv)")
            resilience_area = self._spread_block_area()
            resilience_edges = list(edges)
            resilience_fragment_ages = [
                (float(age), float(area))
                for age, area in zip(
                    self.fragments["offset"], self.fragments["area_ha"], strict=True
                )
            ]
            initial_metrics = compute_resilience(
                resilience_fragment_ages,
                resilience_edges,
                resilience_area,
                untreated_blocks=set(resilience_area),
            )
            records.extend(
                {"offset": -1, "account": account, "value": value}
                for account, value in initial_metrics.items()
            )
            self._resilience_values.extend(
                {"offset": -1, "account": account, "value": value}
                for account, value in initial_metrics.items()
            )
        dhi_area: dict[int, float] = {}
        if dhi_account is not None:
            dhi_area = self._spread_block_area()
            dhi_account.validate(dhi_area)
            records.extend(
                {"offset": -1, "account": account, "value": value}
                for account, value in dhi_account.account_values(dhi_area).items()
            )
        structure_area: dict[int, float] = {}
        if structure_habitat_account is not None:
            structure_area = self._spread_block_area()
            structure_habitat_account.validate(structure_area)
            records.extend(
                {"offset": -1, "account": account, "value": value}
                for account, value in structure_habitat_account.account_values(
                    structure_area
                ).items()
            )
        disturbed_blocks: set[int] = set()
        for offset in range(years):
            products_before = len(self._product_values)
            current_disturbed = self.apply_treatments(schedule, offset, model, ledger)
            disturbed_blocks.update(current_disturbed)
            records.extend(self.account_values(offset))
            if dhi_account is not None:
                records.extend(
                    {"offset": offset, "account": account, "value": value}
                    for account, value in dhi_account.account_values(
                        dhi_area, excluded_blocks=disturbed_blocks
                    ).items()
                )
            if structure_habitat_account is not None:
                records.extend(
                    {"offset": offset, "account": account, "value": value}
                    for account, value in structure_habitat_account.account_values(
                        structure_area, excluded_blocks=disturbed_blocks
                    ).items()
                )
            if resilience:
                fragment_ages = [
                    (float(age), float(area))
                    for age, area in zip(
                        self.fragments["offset"], self.fragments["area_ha"], strict=True
                    )
                ]
                metrics = compute_resilience(
                    fragment_ages,
                    resilience_edges,
                    resilience_area,
                    untreated_blocks=set(resilience_area) - disturbed_blocks,
                    disturbed_blocks=current_disturbed,
                )
                records.extend(
                    {"offset": offset, "account": account, "value": value}
                    for account, value in metrics.items()
                )
                self._resilience_values.extend(
                    {"offset": offset, "account": account, "value": value}
                    for account, value in metrics.items()
                )
            produced: dict[str, float] = {}
            for record in self._product_values[products_before:]:
                account = str(record["account"])
                produced[account] = produced.get(account, 0.0) + float(str(record["value"]))
            records.extend(
                {"offset": offset, "account": account, "value": value}
                for account, value in produced.items()
            )
            if spread_accounts and spread_points:
                spread_criteria = {label: self.block_criteria(label) for label in spread_labels}
                for spread in spread_accounts:
                    membership: list[dict[str, object]] = []
                    cells = spread_account_values(
                        spread,
                        spread_criteria.get(spread.criteria, {}),
                        list(spread_edges),
                        spread_points,
                        self._spread_block_area(),
                        membership=membership,
                    )
                    for row in membership:
                        row["offset"] = offset
                        self._spread_membership.append(row)
                    for account, value in cells.items():
                        record = {"offset": offset, "account": account, "value": value}
                        records.append(record)
                        self._spread_values.append(dict(record))
            if edge_elements:
                criteria = {label: self.block_criteria(label) for label in criteria_labels}
                for row in edge_values(edge_elements, list(edges), criteria):
                    record = {"offset": offset, "account": row["account"], "value": row["value"]}
                    records.append(record)
                    self._edge_values.append(dict(record))
            self.fragments["offset"] = self.fragments["offset"].astype(int) + 1
            self._invalidate_state()
        return pd.DataFrame(records, columns=["offset", "account", "value"])

    def run(
        self,
        schedule_csv: Path,
        years: int,
        out_dir: Path,
        topology_csv: Path | None = None,
        patch_breaks: Sequence[float] = (5.0, 10.0, 50.0),
        network: RouteNetwork | None = None,
        route_model: RouteModel | None = None,
        route_accounts: Sequence[RouteAccount] = (),
        duplicate_accounts: Sequence[DuplicateAccount] = (),
        product_allocations: Sequence[ProductAllocation] = (),
        period_width: int = 1,
        maintenance: MaintenanceCharge | None = None,
        max_opening_ha: float | None = None,
        min_green_up_years: int | None = None,
        patch_accounts: Sequence[PatchAccount] = (),
        patch_membership: bool = False,
        edge_elements: Sequence[EdgeElement] = (),
        spread_accounts: Sequence[SpreadAccount] = (),
        block_coordinates: Path | None = None,
        core_buffer_m: float | None = None,
        min_core_area_ha: float | None = None,
        dhi_account: DhiAccount | None = None,
        structure_habitat_account: StructureHabitatAccount | None = None,
        resilience: bool = False,
        treatment_report: Path | None = None,
        final_state: Path | None = None,
    ) -> pd.DataFrame:
        """Replay a schedule for the given horizon and write the run outputs.

        Parameters
        ----------
        schedule_csv : Path
            A CSV with ``block_id``, ``treatment``, and ``offset`` columns.
        years : int
            The number of annual steps.
        out_dir : Path
            Directory to write the run outputs into.
        topology_csv : Path or None, optional
            A block topology edge list. When given, per-year patch metrics are written
            to ``patch_metrics.csv``.
        patch_breaks : sequence of float, optional
            The patch size-class upper bounds, in hectares.
        network : RouteNetwork or None, optional
            The road network for routing products.
        route_model : RouteModel or None, optional
            The route model (destinations, eligibility, surplus). When omitted but
            ``network`` is given, a default model over that network is used.
        route_accounts : sequence of RouteAccount, optional
            The route accounts to resolve into the account values.
        duplicate_accounts : sequence of DuplicateAccount, optional
            The duplicate accounts to apply to the account values.
        product_allocations : sequence of ProductAllocation, optional
            Master products to partition across the destinations they were routed to, with an
            account for whatever did not move.
        period_width : int, optional
            The model's planning-period width, in years, which is what the route cost report
            is folded into (default 1, one row per year).
        maintenance : MaintenanceCharge or None, optional
            How a used road's maintenance is charged. The default is the reference's own
            reading; a divergence from it has to be asked for by name.
        max_opening_ha : float or None, optional
            The maximum opening size. When given, ``spatial_violations.csv`` reports the
            patches over it.
        min_green_up_years : int or None, optional
            The green-up interval. When given, ``spatial_violations.csv`` reports the
            adjacent pairs disturbed within it.
        patch_accounts : sequence of PatchAccount, optional
            Patch account definitions. When given with a topology, ``patch_accounts.csv``
            is written.
        patch_membership : bool, optional
            When True and patch accounts are given, ``patch_membership.csv`` is written as well:
            which blocks formed which patch, in which period.
        spread_accounts : sequence of SpreadAccount, optional
            Spread-connectivity accounts. When given with a topology and a coordinate table,
            they are computed per year, added to the account values, and written to
            ``spread_metrics.csv``.
        dhi_account : DhiAccount or None, optional
            Static Dynamic Habitat Index values per block. When given, the DHI
            accounts are added to ``account_values.csv`` and the run-local
            values/metadata are written for reports and the web API.
        structure_habitat_account : StructureHabitatAccount or None, optional
            Static Coops et al. (2016) structure metrics per block. When given,
            the structure accounts are added to ``account_values.csv`` and the
            run-local stand table, landscape summary, and metadata are written.
        resilience : bool, optional
            When True and ``topology_csv`` is given, compute the descriptive
            connectivity, age-class, and fragmentation accounts and write
            ``resilience_metrics.csv`` plus ``resilience_metadata.json``.
        block_coordinates : Path or None, optional
            A CSV of block centroids (a block id, an ``x`` and a ``y``), which a spread bearing
            is read from. Required with ``spread_accounts``.
        edge_elements : sequence of EdgeElement, optional
            Edge contrast elements. When given with a topology, an edge contrast account
            value per element per year is added to the account values and written to
            ``edge_metrics.csv``.
        core_buffer_m : float or None, optional
            The core-area buffer width, in metres. When given with ``min_core_area_ha``,
            ``spatial_violations.csv`` reports patches whose core area is below it.
        min_core_area_ha : float or None, optional
            The minimum core area, in hectares.
        treatment_report : Path or None, optional
            When given, write the per-block treatment eligibility report of the replay to this
            CSV: the area scheduled, treated, and refused by reason for every block and year.
        final_state : Path or None, optional
            When given, write each fragment's final track and age to this CSV.

        Returns
        -------
        pandas.DataFrame
            The account values, with ``year``, ``account``, and ``value`` columns.
        """
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        schedule = schedule_offset_frame(pd.read_csv(schedule_csv))

        model = route_model
        if model is None and network is not None:
            model = RouteModel(network)
        ledger = (
            RouteCostLedger(model.network, period_width=period_width, maintenance=maintenance)
            if model is not None
            else None
        )
        if resilience and topology_csv is None:
            raise ValueError("resilience metrics need a topology (set topology_csv)")
        graph = load_patch_edges(topology_csv) if topology_csv is not None else []
        spread_edges: list[tuple[int, int, float]] = []
        points: dict[int, Point] = {}
        if spread_accounts:
            if topology_csv is None:
                raise ValueError("spread accounts need a topology (set topology_csv)")
            if block_coordinates is None:
                raise ValueError(
                    "spread accounts need a bearing, and a bearing needs block coordinates "
                    "(set block_coordinates)"
                )
            spread_edges = [
                (source, target, distance)
                for source, target, _length, distance in load_patch_edges_detailed(topology_csv)
            ]
            points = load_block_coordinates(block_coordinates)

        values = self.simulate(
            schedule,
            years,
            route_model=model,
            ledger=ledger,
            edge_elements=edge_elements,
            spread_accounts=spread_accounts,
            spread_edges=spread_edges,
            spread_points=points,
            edges=graph,
            dhi_account=dhi_account,
            structure_habitat_account=structure_habitat_account,
            resilience=resilience,
        )
        if ledger is not None and route_accounts:
            values = resolve_account_values(
                values, ledger.account_values(route_accounts), duplicate_accounts
            )
        elif duplicate_accounts:
            values = resolve_account_values(values, None, duplicate_accounts)
        if ledger is not None and product_allocations:
            # a master product partitioned across the destinations it was routed to, with an account
            # for the rest: the reference's own shape for its mill products
            shares = resolve_allocation_values(
                values, ledger.product_volumes(), product_allocations
            )
            if not shares.empty:
                values = pd.concat([values, shares], ignore_index=True)
        values.to_csv(out_dir / "account_values.csv", index=False)
        if dhi_account is not None:
            dhi_account.write(out_dir)
        if structure_habitat_account is not None:
            structure_habitat_account.write(out_dir, self._spread_block_area())
        if resilience:
            pd.DataFrame(self._resilience_values, columns=["offset", "account", "value"]).to_csv(
                out_dir / "resilience_metrics.csv", index=False
            )
            write_resilience_metadata(
                ResilienceMetadata(topology=str(topology_csv)),
                out_dir / "resilience_metadata.json",
            )
        pd.DataFrame(self._product_values, columns=["offset", "account", "value"]).to_csv(
            out_dir / "product_values.csv", index=False
        )
        if edge_elements:
            pd.DataFrame(self._edge_values, columns=["offset", "account", "value"]).to_csv(
                out_dir / "edge_metrics.csv", index=False
            )
        if spread_accounts:
            pd.DataFrame(self._spread_values, columns=["offset", "account", "value"]).to_csv(
                out_dir / "spread_metrics.csv", index=False
            )
            if self._spread_membership:
                pd.DataFrame(
                    self._spread_membership,
                    columns=[
                        "offset",
                        "account",
                        "compartment",
                        "compartment_class",
                        "block",
                        "area_ha",
                        "compartment_area_ha",
                    ],
                ).to_csv(out_dir / "spread_membership.csv", index=False)
        if ledger is not None:
            ledger.write(out_dir)
        elif self._route_values:
            pd.DataFrame(
                self._route_values,
                columns=[
                    "offset",
                    "block_id",
                    "destination",
                    "product",
                    "volume",
                    "length_m",
                    "haul_cost",
                ],
            ).to_csv(out_dir / "route_values.csv", index=False)
        if treatment_report is not None:
            pd.DataFrame(self.treatment_report).to_csv(treatment_report, index=False)
        if final_state is not None:
            self.fragments[["fragment_id", "block_id", "track_id", "offset", "area_ha"]].to_csv(
                final_state, index=False
            )
        if topology_csv is not None:
            # A fresh simulator: ``simulate`` above already advanced this one's state.
            Simulator.from_dataset(
                self.dataset_dir, treatment_eligibility=self.treatment_eligibility
            ).write_patch_metrics(
                schedule,
                years,
                topology_csv,
                patch_breaks,
                out_dir,
                max_opening_ha=max_opening_ha,
                min_green_up_years=min_green_up_years,
                patch_accounts=patch_accounts,
                patch_membership=True,
                core_buffer_m=core_buffer_m,
                min_core_area_ha=min_core_area_ha,
            )
        (out_dir / "dataset.json").write_text(
            json.dumps(dataset_reference(self.dataset_dir), indent=2) + "\n", encoding="utf-8"
        )
        # a run records the schedule it replayed, as it records the dataset it read; a run written
        # into the schedule's own directory already holds it
        recorded_schedule = out_dir / "schedule.csv"
        if Path(schedule_csv).resolve() != recorded_schedule.resolve():
            shutil.copyfile(schedule_csv, recorded_schedule)
        return values

    def write_patch_metrics(
        self,
        schedule: pd.DataFrame,
        years: int,
        topology_csv: Path,
        patch_breaks: Sequence[float],
        out_dir: Path,
        max_opening_ha: float | None = None,
        min_green_up_years: int | None = None,
        patch_accounts: Sequence[PatchAccount] = (),
        patch_membership: bool = False,
        core_buffer_m: float | None = None,
        min_core_area_ha: float | None = None,
    ) -> None:
        """Replay a schedule and write per-year patch metrics and patch accounts.

        Parameters
        ----------
        schedule : pandas.DataFrame
            The schedule, with ``block_id``, ``treatment``, and ``offset`` columns.
        years : int
            The number of annual steps.
        topology_csv : Path
            The block topology edge list.
        patch_breaks : sequence of float
            The size-class upper bounds, in hectares, for ``patch_metrics.csv``.
        out_dir : Path
            The directory to write the outputs into.
        max_opening_ha : float or None, optional
            The maximum opening size, in hectares, for the violation record.
        min_green_up_years : int or None, optional
            The green-up interval, for the violation record.
        patch_accounts : sequence of PatchAccount, optional
            The patch accounts to accumulate over the run.
        patch_membership : bool, optional
            When True and patch accounts are given, ``patch_membership.csv`` is written as well:
            which blocks formed which patch, in which period. A run wants it; a search prices the
            accounts alone.
        core_buffer_m : float or None, optional
            The core-area buffer distance, in metres.
        min_core_area_ha : float or None, optional
            The minimum core area, in hectares.
        """
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        graph = load_patch_edges(topology_csv)
        detailed = load_patch_edges_detailed(topology_csv)
        edges = [(source, target) for source, target, _ in graph]
        block_area = {
            _as_int(block): _as_float(area)
            for block, area in self.fragments.groupby("block_id")["area_ha"].sum().items()
        }
        ledger = (
            PatchLedger(patch_accounts, detailed, block_area, membership=patch_membership)
            if patch_accounts
            else None
        )
        criteria_labels = sorted({account.criteria for account in patch_accounts})
        patch_records: list[dict[str, object]] = []
        schedule_pairs: list[tuple[int, int]] = []
        self.fragments["offset"] = self.fragments["age"].astype(int)
        self.treatment_report = []
        for offset in range(years):
            disturbed = self.apply_treatments(schedule, offset)
            if ledger is not None:
                criteria = {label: self.block_criteria(label) for label in criteria_labels}
                ledger.record(offset, criteria)
            if disturbed:
                schedule_pairs.extend((int(block), offset) for block in disturbed)
                patch_records.append(
                    {"offset": offset, **patch_metrics(disturbed, edges, block_area, patch_breaks)}
                )
            self.fragments["offset"] = self.fragments["offset"].astype(int) + 1
            self._invalidate_state()
        pd.DataFrame(patch_records).to_csv(out_dir / "patch_metrics.csv", index=False)
        if ledger is not None:
            ledger.write(out_dir)
        if (
            max_opening_ha is not None
            or min_green_up_years is not None
            or min_core_area_ha is not None
        ):
            selected_by_year, disturbance_years = schedule_years(schedule_pairs)
            violations: list[dict[str, object]] = []
            if max_opening_ha is not None:
                violations.extend(
                    opening_violations(selected_by_year, edges, block_area, max_opening_ha)
                )
            if min_green_up_years is not None:
                violations.extend(green_up_violations(disturbance_years, edges, min_green_up_years))
            if min_core_area_ha is not None and core_buffer_m is not None:
                violations.extend(
                    core_area_violations(
                        selected_by_year, graph, block_area, core_buffer_m, min_core_area_ha
                    )
                )
            pd.DataFrame(
                violations,
                columns=["kind", "year", "area_ha", "limit", "block_a", "block_b", "years"],
            ).to_csv(out_dir / "spatial_violations.csv", index=False)

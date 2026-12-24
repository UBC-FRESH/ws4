"""Compiled treatment and product definitions for the process path.

The conventional simulator reads the compiled ``treatments`` and ``products`` tables directly.
This module carries the same definitions into the process engine, so a harvest event can report
what its treatment produces on the realized pre-treatment cohort state instead of only the area
it removes.

Resolution follows :mod:`ws4.sim.treatment_windows`. Under the default ``block`` policy a
block treatment applies only when every managed cohort (a cohort whose track offers treatments)
is eligible; unmanaged cohorts stay unchanged. Under the nonstandard ``strict`` policy a managed
cohort is treated only when its pre-event age falls inside a compiled window of its track's
treatment and the eligible rows agree; an ineligible managed cohort keeps its state, produces
nothing, and is reported as skipped. Under the nonstandard ``legacy`` policy the last row of a
``(track_id, treatment)`` key wins and applies at any age, which is what the simulator did before
`UBC-FRESH/ws4#1439` was fixed; it exists so an existing replay can be reproduced.

The compiled ``products`` table is keyed by ``(track_id, treatment)`` and carries no age window,
so product pricing is the same for every window of a key. Only the destination track and age
offset differ between windows.

Treatment eligibility is evaluated on the block's managed part: the cohorts whose track offers at
least one compiled treatment. Cohorts on a track with no treatment rows are the unmanaged part;
they stay unchanged and are outside the block's operability intersection.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import pandas as pd

from ..sim.curve import CurveTable
from ..sim.treatment_windows import (
    ABSENT,
    BLOCK,
    CONFLICT,
    EQUIVALENT,
    LEGACY,
    OUTSIDE,
    SINGLE,
    STRICT,
    Resolution,
    TreatmentWindow,
    TreatmentWindowError,
    TreatmentWindows,
)
from .state import CohortState

ELIGIBILITY_POLICIES = (STRICT, LEGACY, BLOCK)
# A block counts as partly treated when its treated area falls short of its scheduled area by
# more than this, in hectares; it absorbs floating-point noise in the area fractions.
PARTIAL_TOLERANCE: float = 1e-9


class CompiledTreatmentsError(ValueError):
    """Raised when the compiled treatment or product tables cannot be read."""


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
    CompiledTreatmentsError
        When the value is not a number.
    """
    try:
        return float(str(value).strip())
    except (TypeError, ValueError) as error:
        raise CompiledTreatmentsError(f"{field} must be a number") from error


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
    CompiledTreatmentsError
        When the value is not an integer.
    """
    try:
        return int(str(value).strip())
    except (TypeError, ValueError) as error:
        raise CompiledTreatmentsError(f"{field} must be an integer") from error


@dataclass(frozen=True)
class TreatmentDefinition:
    """One compiled treatment on one track.

    Parameters
    ----------
    new_track : int
        The track a treated cohort moves to.
    new_offset : int
        The age a treated cohort takes, absolute or relative to its current age.
    relative : bool
        Whether ``new_offset`` is added to the cohort's current age.
    products : tuple of tuple of (int, str)
        The ``(curve_id, label)`` pairs the treatment produces on this track.
    begin : int
        First age of the compiled window in which the optimizer may schedule the treatment.
    end : int
        Last age of that window. The legacy policy applies a treatment wherever the track
        offers it and does not read the window; the strict policy requires the age to be
        inside it.
    retain : int
        Compiled retention value. Neither the simulator nor the process path reads it.
    """

    new_track: int
    new_offset: int
    relative: bool
    products: tuple[tuple[int, str], ...]
    begin: int = 0
    end: int = 0
    retain: int = 0


@dataclass(frozen=True)
class CompiledTreatments:
    """The compiled treatment and product definitions of one dataset.

    Parameters
    ----------
    definitions : mapping of (int, str) to TreatmentDefinition
        Keyed by ``(track_id, treatment)``; the last compiled row of a key, which the legacy
        policy applies.
    curves : CurveTable
        The compiled curves, evaluated exactly as the conventional simulator evaluates them.
    windows : TreatmentWindows or None
        Every compiled row with its age window. None when the table carries no age bounds, in
        which case only the legacy policy is available.
    managed_tracks : frozenset of int
        The tracks that offer at least one compiled treatment. A cohort on any other track is
        part of the block's unmanaged area and no treatment is eligible there.
    """

    definitions: Mapping[tuple[int, str], TreatmentDefinition]
    curves: CurveTable
    windows: TreatmentWindows | None = None
    managed_tracks: frozenset[int] = frozenset()

    @classmethod
    def from_tables(
        cls, treatments: pd.DataFrame, products: pd.DataFrame, curves: pd.DataFrame
    ) -> CompiledTreatments:
        """Build the definitions from the compiled tables.

        Parameters
        ----------
        treatments : pandas.DataFrame
            The ``treatments`` table.
        products : pandas.DataFrame
            The ``products`` table.
        curves : pandas.DataFrame
            The ``curves`` table.

        Returns
        -------
        CompiledTreatments
            The definitions and the curve table.

        Raises
        ------
        CompiledTreatmentsError
            When a required column is missing.
        """
        required = {"track_id", "treatment", "new_track", "offset"}
        missing = required - set(treatments.columns)
        if missing:
            raise CompiledTreatmentsError(f"treatments is missing: {', '.join(sorted(missing))}")
        product_required = {"track_id", "treatment", "label", "curve_id"}
        product_missing = product_required - set(products.columns)
        if product_missing:
            raise CompiledTreatmentsError(
                f"products is missing: {', '.join(sorted(product_missing))}"
            )
        by_key: dict[tuple[int, str], list[tuple[int, str]]] = {}
        for row in products.itertuples(index=False):
            key = (_as_int(row.track_id, "track_id"), str(row.treatment))
            by_key.setdefault(key, []).append((_as_int(row.curve_id, "curve_id"), str(row.label)))
        if "relative" in treatments.columns:
            # Datasets compiled before relative age adjustment existed are absolute, and a
            # compiled column may carry nulls; the simulator reads both as 0.
            relative_flags = [
                int(value)
                for value in pd.to_numeric(treatments["relative"], errors="coerce")
                .fillna(0)
                .tolist()
            ]
        else:
            relative_flags = [0] * len(treatments)
        definitions: dict[tuple[int, str], TreatmentDefinition] = {}
        for row, relative in zip(treatments.itertuples(index=False), relative_flags, strict=True):
            key = (_as_int(row.track_id, "track_id"), str(row.treatment))
            definitions[key] = TreatmentDefinition(
                new_track=_as_int(row.new_track, "new_track"),
                new_offset=_as_int(row.offset, "offset"),
                relative=bool(relative),
                products=tuple(by_key.get(key, ())),
                begin=_as_int(getattr(row, "begin", 0), "begin"),
                end=_as_int(getattr(row, "end", 0), "end"),
                retain=_as_int(getattr(row, "retain", 0), "retain"),
            )
        try:
            windows: TreatmentWindows | None = TreatmentWindows.from_frame(treatments)
        except TreatmentWindowError:
            # A table without age bounds cannot be resolved by age; the legacy policy stays
            # available and the strict policy is refused rather than guessed.
            windows = None
        managed_tracks = frozenset(
            _as_int(row.track_id, "track_id") for row in treatments.itertuples(index=False)
        )
        return cls(
            definitions=definitions,
            curves=CurveTable.from_curves(curves),
            windows=windows,
            managed_tracks=managed_tracks,
        )

    @property
    def strict_available(self) -> bool:
        """Return whether the compiled table carries age windows.

        Returns
        -------
        bool
            True when age-aware resolution is possible.
        """
        return self.windows is not None

    def is_managed(self, track: int) -> bool:
        """Return whether a track offers any compiled treatment.

        Parameters
        ----------
        track : int
            The track identifier.

        Returns
        -------
        bool
            True when the track is part of a block's managed part; False when the cohort is
            part of the unmanaged area and no treatment is eligible there.
        """
        return int(track) in self.managed_tracks

    def offers(self, track: int, treatment: str) -> bool:
        """Return whether a track offers a treatment.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.

        Returns
        -------
        bool
            True when the compiled tables define the treatment on the track.
        """
        return (int(track), treatment) in self.definitions

    def definition(self, track: int, treatment: str) -> TreatmentDefinition | None:
        """Return the legacy definition of a treatment on a track.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.

        Returns
        -------
        TreatmentDefinition or None
            The last compiled row of the key, or None when the track does not offer it.
        """
        return self.definitions.get((int(track), treatment))

    def resolve(self, track: int, treatment: str, age: float) -> Resolution:
        """Resolve a treatment against a cohort's pre-event age.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.
        age : float
            The cohort's age before the event.

        Returns
        -------
        Resolution
            The status and the window to apply.

        Raises
        ------
        CompiledTreatmentsError
            When the compiled table carries no age windows.
        """
        if self.windows is None:
            raise CompiledTreatmentsError(
                "the compiled treatments table has no begin/end columns, so a treatment "
                "cannot be resolved by age; use the legacy policy"
            )
        return self.windows.resolve(track, treatment, age)

    def definition_for(
        self, track: int, treatment: str, age: float, eligibility: str = BLOCK
    ) -> tuple[TreatmentDefinition | None, Resolution | None]:
        """Return the definition a policy applies to a cohort, and its resolution.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.
        age : float
            The cohort's age before the event.
        eligibility : str, optional
            ``block`` (default), ``strict``, or ``legacy``.

        Returns
        -------
        tuple of (TreatmentDefinition or None, Resolution or None)
            The definition to apply, and the age resolution when the table has windows.

        Raises
        ------
        CompiledTreatmentsError
            When the policy is unknown, or strict is asked of a table without windows.
        """
        if eligibility not in ELIGIBILITY_POLICIES:
            raise CompiledTreatmentsError(
                f"eligibility must be one of {', '.join(ELIGIBILITY_POLICIES)}"
            )
        if eligibility == LEGACY:
            resolution = (
                self.windows.resolve(track, treatment, age) if self.windows is not None else None
            )
            return self.definitions.get((int(track), treatment)), resolution
        resolution = self.resolve(track, treatment, age)
        window = resolution.window
        if window is None:
            return None, resolution
        return self._definition_from_window(window), resolution

    def _definition_from_window(self, window: TreatmentWindow) -> TreatmentDefinition:
        """Return the definition a resolved window implies.

        The compiled products table is keyed by ``(track_id, treatment)`` and carries no age
        window, so the products of a key are the same for every window of that key.

        Parameters
        ----------
        window : TreatmentWindow
            The resolved window.

        Returns
        -------
        TreatmentDefinition
            The definition, with the products of its key.
        """
        legacy = self.definitions.get((window.track_id, window.treatment))
        products = () if legacy is None else legacy.products
        return TreatmentDefinition(
            new_track=window.new_track,
            new_offset=window.new_offset,
            relative=window.relative,
            products=tuple(products),
            begin=window.begin,
            end=window.end,
            retain=window.retain,
        )

    def harvest_report(
        self,
        state: CohortState,
        fragments: Iterable[int],
        treatment: str,
        fraction: float = 1.0,
        eligibility: str = BLOCK,
        block_of_fragment: Mapping[int, int] | None = None,
    ) -> tuple[dict[str, float], dict[str, float]]:
        """Return the product values a treatment makes and the areas it acts on.

        A cohort contributes its area, which is its area fraction times the fragment area times
        the harvested fraction, times the product curve at the cohort's current age. Treatment
        eligibility and operability are tested on the managed part: cohorts on tracks that offer
        at least one compiled treatment. Cohorts on a track with no treatments are the unmanaged
        part; they remain unchanged and are reported as unmanaged area.

        Under the default block policy a treatment applies to a block only when every managed
        cohort is operable for it: its track offers the treatment, its age resolves to a
        compiled window and the eligible rows agree. Any failure vetoes the whole block. Under
        the nonstandard strict policy a managed cohort contributes only when its age resolves
        to a compiled window; the nonstandard legacy policy applies the last compiled row.

        Parameters
        ----------
        state : CohortState
            The pre-treatment cohort state.
        fragments : iterable of int
            The fragments the event covers.
        treatment : str
            The treatment name.
        fraction : float, optional
            The harvested fraction of each cohort (default 1.0).
        eligibility : str, optional
            ``block`` (default), ``strict``, or ``legacy``.
        block_of_fragment : mapping of int to int or None, optional
            Fragment to block, so a block that was only partly treated can be flagged. When
            omitted, ``partial_block_count`` is 0.

        Returns
        -------
        tuple of (dict of str to float, dict of str to float)
            The value of each product label, and the areas the treatment acts on, including
            ``partial_block_count``: the blocks whose treated area is below the area the event
            scheduled on them.
            ``scheduled_area_ha``, ``eligible_area_ha``, ``harvested_area_ha``,
            ``skipped_area_ha``, ``skipped_outside_window_area_ha``,
            ``skipped_conflict_area_ha``, ``outside_window_area_ha`` (the legacy last-row
            diagnostic), ``outside_window_union_area_ha`` (outside every window of the key),
            ``managed_area_ha``, ``ineligible_managed_area_ha``, ``unmanaged_area_ha``,
            ``block_refused_area_ha``, and one ``status_<name>_area_ha`` per resolution status.

        Raises
        ------
        CompiledTreatmentsError
            When the policy is unknown, or strict is asked of a table without windows.
        """
        if eligibility not in ELIGIBILITY_POLICIES:
            raise CompiledTreatmentsError(
                f"eligibility must be one of {', '.join(ELIGIBILITY_POLICIES)}"
            )
        if eligibility in (STRICT, BLOCK) and self.windows is None:
            raise CompiledTreatmentsError(
                "the compiled treatments table has no begin/end columns, so the strict "
                "and whole-block policies cannot be applied"
            )
        wanted = {int(fragment) for fragment in fragments}
        frame = state.cohorts
        areas = {
            "scheduled_area_ha": 0.0,
            "eligible_area_ha": 0.0,
            "harvested_area_ha": 0.0,
            "skipped_area_ha": 0.0,
            "skipped_outside_window_area_ha": 0.0,
            "skipped_conflict_area_ha": 0.0,
            "outside_window_area_ha": 0.0,
            "outside_window_union_area_ha": 0.0,
            "managed_area_ha": 0.0,
            "ineligible_managed_area_ha": 0.0,
            "unmanaged_area_ha": 0.0,
            "block_refused_area_ha": 0.0,
            f"status_{ABSENT}_area_ha": 0.0,
            f"status_{OUTSIDE}_area_ha": 0.0,
            f"status_{SINGLE}_area_ha": 0.0,
            f"status_{EQUIVALENT}_area_ha": 0.0,
            f"status_{CONFLICT}_area_ha": 0.0,
            "partial_block_count": 0.0,
        }
        scheduled_by_block: dict[int, float] = {}
        treated_by_block: dict[int, float] = {}
        totals: dict[str, float] = {}
        if frame.empty or not wanted:
            return totals, areas
        # The whole-block policy refuses a block when one managed cohort (a cohort whose track
        # offers treatments) is ineligible; unmanaged cohorts are outside the test.
        refused_blocks: set[int] = set()
        windows = self.windows
        if eligibility == BLOCK and windows is not None:
            for row in frame.itertuples(index=False):
                fragment = int(str(row.fragment_id))
                if fragment not in wanted:
                    continue
                block = None if block_of_fragment is None else block_of_fragment.get(fragment)
                if block is None or block in refused_blocks:
                    continue
                track = _as_int(row.track_id, "track_id")
                if not self.is_managed(track):
                    continue
                if self.definitions.get((track, treatment)) is None:
                    refused_blocks.add(block)
                    continue
                status = windows.resolve(track, treatment, _as_float(row.age, "age")).status
                if status not in (SINGLE, EQUIVALENT):
                    refused_blocks.add(block)
        for row in frame.itertuples(index=False):
            fragment = int(str(row.fragment_id))
            if fragment not in wanted:
                continue
            area = float(state.fragment_areas.get(fragment, 0.0))
            cohort_area = _as_float(row.area_fraction, "area_fraction") * area
            areas["scheduled_area_ha"] += cohort_area
            block = None if block_of_fragment is None else block_of_fragment.get(fragment)
            if block is not None:
                scheduled_by_block[block] = scheduled_by_block.get(block, 0.0) + cohort_area
            track = _as_int(row.track_id, "track_id")
            age = _as_float(row.age, "age")
            legacy = self.definitions.get((track, treatment))
            resolution = (
                self.windows.resolve(track, treatment, age)
                if self.windows is not None
                else Resolution(ABSENT if legacy is None else SINGLE, None, ())
            )
            areas[f"status_{resolution.status}_area_ha"] += cohort_area
            if not self.is_managed(track):
                areas["skipped_area_ha"] += cohort_area
                areas["unmanaged_area_ha"] += cohort_area
                continue
            areas["managed_area_ha"] += cohort_area
            if resolution.status not in (SINGLE, EQUIVALENT):
                areas["ineligible_managed_area_ha"] += cohort_area
            if block is not None and block in refused_blocks:
                areas["block_refused_area_ha"] += cohort_area
            weight = cohort_area * float(fraction)
            outside_union = resolution.status == OUTSIDE
            if outside_union:
                areas["outside_window_union_area_ha"] += weight
            if legacy is not None and (age < legacy.begin or age > legacy.end):
                areas["outside_window_area_ha"] += weight
            if block is not None and block in refused_blocks:
                continue
            if eligibility in (STRICT, BLOCK):
                if not resolution.eligible or resolution.window is None:
                    if resolution.status == OUTSIDE:
                        areas["skipped_outside_window_area_ha"] += cohort_area
                    elif resolution.status == CONFLICT:
                        areas["skipped_conflict_area_ha"] += cohort_area
                    continue
                definition = self._definition_from_window(resolution.window)
            else:
                if legacy is None:
                    continue
                definition = legacy
            areas["eligible_area_ha"] += cohort_area
            if block is not None:
                treated_by_block[block] = treated_by_block.get(block, 0.0) + cohort_area
            if weight <= 0.0:
                continue
            areas["harvested_area_ha"] += weight
            for curve_id, label in definition.products:
                value = weight * self.curves.value(curve_id, age)
                totals[label] = totals.get(label, 0.0) + value
        areas["partial_block_count"] = float(
            sum(
                1
                for block, scheduled in scheduled_by_block.items()
                if scheduled > 0.0
                and treated_by_block.get(block, 0.0) < scheduled - PARTIAL_TOLERANCE
            )
        )
        return totals, areas

    def refused_blocks(
        self,
        state: CohortState,
        fragments: Iterable[int],
        treatment: str,
        block_of_fragment: Mapping[int, int] | None,
    ) -> set[int]:
        """Return the blocks the whole-block policy refuses for a treatment.

        Only managed cohorts (whose track offers at least one treatment) are part of the test;
        a cohort on a track with no treatments is the unmanaged part and does not veto.

        Parameters
        ----------
        state : CohortState
            The pre-treatment cohort state.
        fragments : iterable of int
            The fragments the event covers.
        treatment : str
            The treatment name.
        block_of_fragment : mapping of int to int or None
            Fragment to block; without it no block can be refused.

        Returns
        -------
        set of int
            The refused blocks.
        """
        windows = self.windows
        if windows is None or block_of_fragment is None:
            return set()
        wanted = {int(fragment) for fragment in fragments}
        refused: set[int] = set()
        frame = state.cohorts
        if frame.empty:
            return refused
        for row in frame.itertuples(index=False):
            fragment = int(str(row.fragment_id))
            if fragment not in wanted:
                continue
            block = block_of_fragment.get(fragment)
            if block is None or block in refused:
                continue
            track = _as_int(row.track_id, "track_id")
            if not self.is_managed(track):
                continue
            if self.definitions.get((track, treatment)) is None:
                refused.add(block)
                continue
            status = windows.resolve(track, treatment, _as_float(row.age, "age")).status
            if status not in (SINGLE, EQUIVALENT):
                refused.add(block)
        return refused

    def harvest_products(
        self,
        state: CohortState,
        fragments: Iterable[int],
        treatment: str,
        fraction: float = 1.0,
        eligibility: str = BLOCK,
    ) -> dict[str, float]:
        """Return the product values a treatment makes on the realized state.

        Parameters
        ----------
        state : CohortState
            The pre-treatment cohort state.
        fragments : iterable of int
            The fragments the event covers.
        treatment : str
            The treatment name.
        fraction : float, optional
            The harvested fraction of each cohort (default 1.0).
        eligibility : str, optional
            ``block`` (default), ``strict``, or ``legacy``.

        Returns
        -------
        dict of str to float
            The value of each product label the treatment produces.
        """
        products, _areas = self.harvest_report(state, fragments, treatment, fraction, eligibility)
        return products

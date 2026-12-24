"""Schedule-driven management events for the ecological cohort state.

This is the first management bridge: a block-level schedule is mapped to fragments, a
treatment emits one controlled harvest event per fragment, and applying the event removes a
fraction of the live cohorts and replaces that area with bare age-zero cohorts. It is a
simplified bridge, not a replacement for the compiled treatment semantics.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

import pandas as pd

from ..schedule import period_alias_error
from ..sim.treatment_windows import BLOCK, LEGACY, STRICT
from .events import Attribute, Event
from .process import DecisionSource, ProcessContext
from .state import CohortState
from .treatments import CompiledTreatments, TreatmentDefinition

MANAGEMENT_PROCESS_ID: Final[str] = "management"
MANAGEMENT_SOURCE: Final[str] = "ws4.ecosystem.management"
FRACTION_TOLERANCE: Final[float] = 1e-6


class ManagementError(RuntimeError):
    """Raised when a schedule or harvest event is invalid."""


def _probability(value: object, field: str) -> float:
    """Return a finite probability in [0, 1]."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ManagementError(f"{field} must be a number")
    number = float(value)
    if not math.isfinite(number) or number < 0.0 or number > 1.0:
        raise ManagementError(f"{field} must be between 0 and 1")
    return number


def _track_key(value: object) -> int:
    """Return a non-negative integer track id from a table value."""
    if isinstance(value, bool):
        raise ManagementError("track_id must be a non-negative integer")
    try:
        number = float(str(value).strip())
    except ValueError as error:
        raise ManagementError("track_id must be a non-negative integer") from error
    if not math.isfinite(number) or not number.is_integer() or number < 0.0:
        raise ManagementError("track_id must be a non-negative integer")
    return int(number)


def load_schedule(path: str | Path) -> dict[int, tuple[tuple[str, int], ...]]:
    """Load a ``block_id,treatment,offset`` schedule CSV.

    Parameters
    ----------
    path : str or Path
        The schedule CSV.

    Returns
    -------
    dict
        Block id to ordered ``(treatment, offset)`` entries.

    Raises
    ------
    ManagementError
        If a required column is missing, a row is invalid, or a duplicate event exists.
    """
    source = Path(path)
    if not source.is_file():
        raise ManagementError(f"schedule does not exist: {source}")
    frame = pd.read_csv(source)
    required = {"block_id", "treatment", "offset"}
    missing = required - set(frame.columns)
    if missing:
        if missing == {"offset"} and "period" in frame.columns:
            raise ManagementError(period_alias_error())
        raise ManagementError(f"schedule is missing: {', '.join(sorted(missing))}")
    grouped: dict[int, list[tuple[str, int]]] = {}
    for row in frame.itertuples(index=False):
        block = int(str(row.block_id))
        treatment = str(row.treatment).strip()
        offset = int(str(row.offset))
        if block <= 0:
            raise ManagementError("block_id must be positive")
        if not treatment:
            raise ManagementError("treatment must be non-empty")
        if offset < 0:
            raise ManagementError("offset must be non-negative")
        grouped.setdefault(block, []).append((treatment, offset))
    result: dict[int, tuple[tuple[str, int], ...]] = {}
    for block, items in grouped.items():
        if len(set(items)) != len(items):
            raise ManagementError(f"block {block} has duplicate treatment events")
        result[block] = tuple(sorted(items, key=lambda item: (item[1], item[0])))
    return result


def load_block_fragments(path: str | Path) -> dict[int, tuple[int, ...]]:
    """Load a ``block_id,fragment_id`` mapping CSV.

    Parameters
    ----------
    path : str or Path
        The mapping CSV.

    Returns
    -------
    dict
        Block id to ordered fragment ids.

    Raises
    ------
    ManagementError
        If the mapping is missing, duplicated, or invalid.
    """
    source = Path(path)
    if not source.is_file():
        raise ManagementError(f"fragment mapping does not exist: {source}")
    frame = pd.read_csv(source)
    required = {"block_id", "fragment_id"}
    missing = required - set(frame.columns)
    if missing:
        raise ManagementError(f"fragment mapping is missing: {', '.join(sorted(missing))}")
    grouped: dict[int, list[int]] = {}
    seen: set[tuple[int, int]] = set()
    for row in frame.itertuples(index=False):
        block = int(str(row.block_id))
        fragment = int(str(row.fragment_id))
        if block <= 0 or fragment <= 0:
            raise ManagementError("block and fragment ids must be positive")
        pair = (block, fragment)
        if pair in seen:
            raise ManagementError(f"duplicate block/fragment pair: {pair}")
        seen.add(pair)
        grouped.setdefault(block, []).append(fragment)
    return {block: tuple(sorted(fragments)) for block, fragments in sorted(grouped.items())}


@dataclass(frozen=True)
class ScheduleSource(DecisionSource):
    """Emit and apply harvest events from a block-level schedule.

    Parameters
    ----------
    schedule : mapping of int to sequence of (str, int)
        Block to ordered treatment/offset entries.
    block_fragments : mapping of int to sequence of int
        Block to fragment ids.
    harvest_fraction : float, optional
        Fraction of each live cohort removed (default 1.0, a clearcut).
    scenario_id : str, optional
        Scenario id stamped on events.
    track_transitions : mapping of (int, str) to int, optional
        Compiled ``(source_track, treatment)`` to target track transitions. Newly created
        cohorts take the target track; survivors keep the source track.
    treatments : CompiledTreatments or None, optional
        Compiled treatment and product definitions. When given, a harvest applies only to the
        cohorts whose track offers the treatment, takes the compiled target track and age, and
        reports the product values it makes on the pre-treatment state.
    eligibility : str, optional
        ``block`` (default) is whole-block operability over the managed part: a block is
        treated only when every positive-area managed cohort (one whose track offers treatments)
        is operable for the treatment. A managed cohort whose track does not offer the treatment
        vetoes the block as surely as one outside its window; unmanaged cohorts stay unchanged
        and are outside the test. ``strict`` (nonstandard, historical audit) treats the eligible
        managed cohorts and skips the rest; ``legacy`` (nonstandard, historical audit) applies
        the last compiled row at any age.
    batch : bool, optional
        Emit one event per treatment and year instead of one event per fragment (default
        True). The batch event names its blocks and applies the harvest in one vectorized
        pass.
    process_id : str
        Process id used by the executor.
    phases : tuple of str
        The executor phase this source participates in.
    state_reads, state_writes : frozenset of str
        Declared cohort-state variables.
    """

    schedule: Mapping[int, Sequence[tuple[str, int]]]
    block_fragments: Mapping[int, Sequence[int]]
    harvest_fraction: float = 1.0
    scenario_id: str = "management"
    track_transitions: Mapping[tuple[int, str], int] = field(default_factory=dict)
    batch: bool = True
    treatments: CompiledTreatments | None = None
    eligibility: str = BLOCK
    # Fragment to block, built once from ``block_fragments`` so a harvest event can flag the
    # blocks it only partly treated.
    _block_of_fragment: Mapping[int, int] = field(default_factory=dict, init=False, repr=False)

    process_id: str = MANAGEMENT_PROCESS_ID
    phases: tuple[str, ...] = ("treatment",)
    state_reads: frozenset[str] = frozenset(
        {"area_fraction", "biomass_t_ha", "fuel_t_ha", "snag_t_ha", "track_id"}
    )
    state_writes: frozenset[str] = frozenset(
        {"area_fraction", "age", "biomass_t_ha", "fuel_t_ha", "snag_t_ha", "track_id"}
    )

    def __post_init__(self) -> None:
        """Validate the schedule, mapping, fraction, and scenario."""
        if not self.scenario_id.strip():
            raise ManagementError("scenario_id must be non-empty")
        if not isinstance(self.batch, bool):
            raise ManagementError("batch must be a boolean")
        object.__setattr__(
            self, "harvest_fraction", _probability(self.harvest_fraction, "harvest_fraction")
        )
        if self.eligibility not in (STRICT, LEGACY, BLOCK):
            raise ManagementError(f"eligibility must be {STRICT}, {LEGACY}, or {BLOCK}")
        if (
            self.eligibility in (STRICT, BLOCK)
            and self.treatments is not None
            and not self.treatments.strict_available
        ):
            raise ManagementError(
                "the compiled treatments table has no begin/end columns, so the strict "
                "eligibility policy cannot be applied"
            )
        cleaned: dict[int, tuple[tuple[str, int], ...]] = {}
        for block, items in self.schedule.items():
            if block <= 0:
                raise ManagementError("schedule block ids must be positive")
            events: list[tuple[str, int]] = []
            for treatment, offset in items:
                if not str(treatment).strip():
                    raise ManagementError("treatment must be non-empty")
                if int(offset) < 0:
                    raise ManagementError("offset must be non-negative")
                events.append((str(treatment).strip(), int(offset)))
            cleaned[int(block)] = tuple(sorted(events, key=lambda item: (item[1], item[0])))
        object.__setattr__(self, "schedule", cleaned)
        transitions: dict[tuple[int, str], int] = {}
        for (raw_track, raw_treatment), target in self.track_transitions.items():
            if isinstance(raw_track, bool) or not isinstance(raw_track, int) or raw_track < 0:
                raise ManagementError(
                    "track transition source tracks must be non-negative integers"
                )
            treatment = str(raw_treatment).strip()
            if not treatment:
                raise ManagementError("track transition treatments must be non-empty")
            if isinstance(target, bool) or not isinstance(target, int) or target < 0:
                raise ManagementError("track transition targets must be non-negative integers")
            transitions[(raw_track, treatment)] = target
        object.__setattr__(self, "track_transitions", transitions)
        mapping: dict[int, tuple[int, ...]] = {}
        for block, fragments in self.block_fragments.items():
            values = tuple(sorted(int(fragment) for fragment in fragments))
            if not values:
                raise ManagementError(f"block {block} has no fragments")
            if any(fragment <= 0 for fragment in values):
                raise ManagementError("fragment ids must be positive")
            mapping[int(block)] = values
        object.__setattr__(self, "block_fragments", mapping)
        unknown = sorted(set(cleaned) - set(mapping))
        if unknown:
            raise ManagementError(f"schedule blocks have no fragment mapping: {unknown}")
        object.__setattr__(
            self,
            "_block_of_fragment",
            {fragment: block for block, fragments in mapping.items() for fragment in fragments},
        )

    def _harvest_event_parts(
        self, state: CohortState, treatment: str, fragments: Sequence[int]
    ) -> tuple[float, tuple[Attribute, ...]]:
        """Return the harvested area and the attributes of one harvest event.

        With compiled treatment definitions the area is the area of the cohorts the treatment
        actually acts on, and the attributes carry the product values and the areas the
        treatment scheduled, harvested, skipped by reason, and exposed outside the compiled
        age windows. Without them the area is the area of the fragments the event covers.

        Parameters
        ----------
        state : CohortState
            The pre-treatment cohort state.
        treatment : str
            The treatment name.
        fragments : sequence of int
            The fragments the event covers.

        Returns
        -------
        tuple of (float, tuple of Attribute)
            The harvested area in hectares and the event attributes.
        """
        attributes: list[Attribute] = [
            ("treatment", treatment),
            ("harvest_fraction", self.harvest_fraction),
        ]
        if self.treatments is None:
            area = float(sum(state.fragment_areas[fragment] for fragment in fragments))
            return area, tuple(attributes)
        products, areas = self.treatments.harvest_report(
            state,
            fragments,
            treatment,
            self.harvest_fraction,
            self.eligibility,
            self._block_of_fragment,
        )
        attributes.extend((label, float(value)) for label, value in sorted(products.items()))
        attributes.extend((name, float(value)) for name, value in sorted(areas.items()))
        return float(areas["harvested_area_ha"]), tuple(attributes)

    def events(self, state: CohortState, context: ProcessContext) -> tuple[Event, ...]:
        """Emit harvest events scheduled for the current offset.

        Parameters
        ----------
        state : CohortState
            The current state; unused beyond validation.
        context : ProcessContext
            The annual context; ``year`` is the schedule offset.

        Returns
        -------
        tuple of Event
            Harvest events not already in the current year.
        """
        existing = {event.event_id for event in context.year_events}
        if self.batch:
            by_treatment: dict[str, list[int]] = {}
            for block, items in sorted(self.schedule.items()):
                for treatment, offset in items:
                    if offset == context.year:
                        by_treatment.setdefault(treatment, []).append(block)
            events: list[Event] = []
            for treatment, blocks in sorted(by_treatment.items()):
                event_id = f"harvest-{context.year}-batch-{treatment}"
                if event_id in existing:
                    continue
                ordered = tuple(sorted(blocks))
                covered = [
                    fragment for block in ordered for fragment in self.block_fragments[block]
                ]
                area, attributes = self._harvest_event_parts(state, treatment, covered)
                events.append(
                    Event(
                        event_id=event_id,
                        process_id=self.process_id,
                        event_type="harvest",
                        time=float(context.year) + 0.4,
                        year=context.year,
                        phase="treatment",
                        source=MANAGEMENT_SOURCE,
                        scenario_id=context.scenario_id,
                        block_ids=ordered,
                        area_ha=area,
                        attributes=(("batch", True), *attributes),
                    )
                )
            return tuple(events)
        events = []
        for block, items in sorted(self.schedule.items()):
            for treatment, offset in items:
                if offset != context.year:
                    continue
                for fragment in self.block_fragments[block]:
                    event_id = f"harvest-{context.year}-{block}-{fragment}"
                    if event_id in existing:
                        continue
                    area, attributes = self._harvest_event_parts(state, treatment, [fragment])
                    events.append(
                        Event(
                            event_id=event_id,
                            process_id=self.process_id,
                            event_type="harvest",
                            time=float(context.year) + 0.4,
                            year=context.year,
                            phase="treatment",
                            source=MANAGEMENT_SOURCE,
                            scenario_id=context.scenario_id,
                            fragment_ids=(fragment,),
                            block_ids=(block,),
                            area_ha=area,
                            attributes=attributes,
                        )
                    )
        return tuple(events)

    def apply(self, state: CohortState, event: Event) -> CohortState:
        """Remove a fraction of the fragment's live cohorts and create bare cohorts.

        Parameters
        ----------
        state : CohortState
            The current state.
        event : Event
            A harvest event.

        Returns
        -------
        CohortState
            The updated state; other event types are returned unchanged.
        """
        if event.event_type != "harvest":
            return state
        fragments = set(event.fragment_ids)
        for block in event.block_ids:
            fragments.update(self.block_fragments.get(block, ()))
        if not fragments:
            return state
        fraction = self.harvest_fraction
        treatment = ""
        for key, value in event.attributes:
            if key == "harvest_fraction" and isinstance(value, (int, float)):
                fraction = float(value)
            elif key == "treatment" and isinstance(value, str):
                treatment = value.strip()
        frame = state.cohorts.copy()
        has_track = "track_id" in frame.columns
        if self.track_transitions and not has_track:
            frame["track_id"] = 0
            has_track = True
        mask = frame["fragment_id"].isin(fragments)
        group = frame.loc[mask]
        if group.empty:
            return state
        source_tracks = (
            [_track_key(value) if pd.notna(value) else 0 for value in group["track_id"].tolist()]
            if has_track
            else []
        )
        source_ages = [int(value) for value in group["age"].tolist()]
        definitions: list[TreatmentDefinition | None] = []
        if self.treatments is not None:
            if not has_track:
                raise ManagementError("compiled treatments need cohort track ids")
            refused: set[int] = set()
            if self.eligibility == BLOCK:
                refused = self.treatments.refused_blocks(
                    state, fragments, treatment, self._block_of_fragment
                )
            # The policy decides which cohorts the treatment acts on, from the same pre-event
            # state the products are priced on: a cohort outside every compiled window keeps
            # its state under the strict policy and is treated under the legacy one.
            definitions = [
                self.treatments.definition_for(track, treatment, age, self.eligibility)[0]
                for track, age in zip(source_tracks, source_ages, strict=True)
            ]
            keep = [
                definition is not None
                and self._block_of_fragment.get(int(str(row.fragment_id))) not in refused
                for definition, row in zip(definitions, group.itertuples(index=False), strict=True)
            ]
            group = group.loc[
                [index for index, flag in zip(group.index, keep, strict=True) if flag]
            ]
            source_tracks = [track for track, flag in zip(source_tracks, keep, strict=True) if flag]
            source_ages = [age for age, flag in zip(source_ages, keep, strict=True) if flag]
            definitions = [
                definition for definition, flag in zip(definitions, keep, strict=True) if flag
            ]
            if group.empty:
                return state
        removed = group["area_fraction"].astype(float) * fraction
        survivor = group["area_fraction"].astype(float) - removed
        frame.loc[group.index, "area_fraction"] = survivor
        drop = group.index[survivor <= FRACTION_TOLERANCE]
        new = group.loc[removed > FRACTION_TOLERANCE].copy()
        if not new.empty:
            created = (removed > FRACTION_TOLERANCE).tolist()
            new_ages = [age for age, flag in zip(source_ages, created, strict=True) if flag]
            new_tracks = (
                [track for track, flag in zip(source_tracks, created, strict=True) if flag]
                if has_track
                else []
            )
            new_definitions = (
                [definition for definition, flag in zip(definitions, created, strict=True) if flag]
                if self.treatments is not None
                else []
            )
            new["age"] = 0
            new["area_fraction"] = removed.loc[new.index]
            new["biomass_t_ha"] = 0.0
            new["fuel_t_ha"] = 0.0
            new["snag_t_ha"] = 0.0
            new["attributes_json"] = "{}"
            if has_track:
                if self.treatments is not None:
                    new["track_id"] = [
                        definition.new_track if definition is not None else track
                        for track, definition in zip(new_tracks, new_definitions, strict=True)
                    ]
                    new["age"] = [
                        age + definition.new_offset
                        if definition is not None and definition.relative
                        else (definition.new_offset if definition is not None else 0)
                        for age, definition in zip(new_ages, new_definitions, strict=True)
                    ]
                else:
                    new["track_id"] = [
                        self.track_transitions.get((track, treatment), track)
                        for track in new_tracks
                    ]
            maximum = group.groupby("fragment_id")["cohort_id"].max()
            new["cohort_id"] = (
                new.groupby("fragment_id").cumcount() + new["fragment_id"].map(maximum) + 1
            )
            new = new.reindex(columns=frame.columns)
        if len(drop):
            frame = frame.drop(index=drop)
        if not new.empty:
            frame = pd.concat([frame, new], ignore_index=True)
        return CohortState(
            cohorts=frame.reset_index(drop=True),
            schema=state.schema,
            fragment_areas=state.fragment_areas,
        )

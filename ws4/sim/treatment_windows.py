"""Age-window resolution for compiled treatments, shared by every engine.

A compiled ``treatments`` table may carry several rows for one ``(track_id, treatment)`` key,
each with its own ``[begin, end]`` age window, destination track, and age offset. The
conventional simulator and the process path used to index that table by key alone, so the last
row won and a treatment with several windows applied the last window's destination at any age
(`UBC-FRESH/ws4#1439`). This module resolves a treatment against the age a fragment or cohort
actually has before the event, and reports why it did or did not apply.

Two policies are named:

``strict``
    A treatment applies only when the managed fragment's pre-event age falls inside a compiled
    window and the eligible rows agree. A managed cohort outside every window keeps its state,
    produces nothing, and is reported as skipped; unmanaged fragments are skipped too.
    Conflicting eligible rows are refused rather than guessed.

``legacy``
    The historical behaviour: the last row for the key wins and applies at any age. It exists
    so an existing schedule replay can be reproduced; it is not the strict result.

``block``
    Whole-block eligibility, the default. A block's managed part is the fragments whose track
    offers at least one compiled treatment; fragments on a track with no treatments are the
    unmanaged part, are outside the test and remain unchanged. The block is operable for a
    treatment only when every managed fragment is: its own track must offer the treatment, its
    own pre-event age must fall inside a compiled window of that track, and the eligible rows
    must agree. A managed fragment whose track does not offer the treatment vetoes the block as
    surely as one outside its window. A refused block keeps its state and produces nothing.
    A block with no managed fragments has no operable treatment.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import pandas as pd

ABSENT = "absent"
OUTSIDE = "outside"
SINGLE = "single"
EQUIVALENT = "equivalent"
CONFLICT = "conflict"

STRICT = "strict"
LEGACY = "legacy"
BLOCK = "block"

ELIGIBLE_STATUSES = frozenset({SINGLE, EQUIVALENT})
STATUSES = (ABSENT, OUTSIDE, SINGLE, EQUIVALENT, CONFLICT)


class TreatmentWindowError(ValueError):
    """Raised when a compiled treatments table cannot be resolved by age."""


def _as_int(value: object, field: str) -> int:
    """Return an integer from a tabular value.

    Parameters
    ----------
    value : object
        Candidate value.
    field : str
        Field name used in the error message.

    Returns
    -------
    int
        The integer value.

    Raises
    ------
    TreatmentWindowError
        When the value is not an integer.
    """
    try:
        return int(str(value).strip())
    except (TypeError, ValueError) as error:
        raise TreatmentWindowError(f"{field} must be an integer") from error


@dataclass(frozen=True)
class TreatmentWindow:
    """One compiled row of the treatments table.

    Parameters
    ----------
    track_id : int
        The track the treatment is offered on.
    treatment : str
        The treatment name.
    begin : int
        First age of the window, inclusive.
    end : int
        Last age of the window, inclusive.
    new_track : int
        The track a treated cohort moves to.
    new_offset : int
        The age a treated cohort takes, absolute or relative to its pre-event age.
    relative : bool
        Whether ``new_offset`` is added to the pre-event age.
    retain : int
        The compiled retention value, carried for reporting.
    """

    track_id: int
    treatment: str
    begin: int
    end: int
    new_track: int
    new_offset: int
    relative: bool
    retain: int

    def contains(self, age: float) -> bool:
        """Return whether an age falls inside this window.

        Parameters
        ----------
        age : float
            The pre-event age.

        Returns
        -------
        bool
            True when ``begin <= age <= end``.
        """
        return float(self.begin) <= float(age) <= float(self.end)

    def same_transition(self, other: TreatmentWindow) -> bool:
        """Return whether two windows send a treated cohort to the same place.

        Parameters
        ----------
        other : TreatmentWindow
            The window to compare with.

        Returns
        -------
        bool
            True when destination track, age offset, relative flag, and retention agree.
        """
        return (
            self.new_track == other.new_track
            and self.new_offset == other.new_offset
            and self.relative == other.relative
            and self.retain == other.retain
        )


@dataclass(frozen=True)
class Resolution:
    """The outcome of resolving one treatment against one pre-event age.

    Parameters
    ----------
    status : str
        One of ``absent``, ``outside``, ``single``, ``equivalent``, or ``conflict``.
    window : TreatmentWindow or None
        The window to apply, or None when the treatment does not apply.
    candidates : tuple of TreatmentWindow
        Every compiled row of the key whose window contains the age.
    """

    status: str
    window: TreatmentWindow | None
    candidates: tuple[TreatmentWindow, ...]

    @property
    def eligible(self) -> bool:
        """Return whether the treatment applies under the strict policy.

        Returns
        -------
        bool
            True for ``single`` and ``equivalent``.
        """
        return self.status in ELIGIBLE_STATUSES


class TreatmentWindows:
    """Every compiled treatment row, indexed by ``(track_id, treatment)``.

    Parameters
    ----------
    rows : mapping of (int, str) to tuple of TreatmentWindow
        The windows of each key, in compiled row order.
    """

    def __init__(self, rows: Mapping[tuple[int, str], tuple[TreatmentWindow, ...]]) -> None:
        self._rows: dict[tuple[int, str], tuple[TreatmentWindow, ...]] = {
            (int(track), str(treatment)): tuple(windows)
            for (track, treatment), windows in rows.items()
        }

    @classmethod
    def from_frame(cls, treatments: pd.DataFrame) -> TreatmentWindows:
        """Build the windows from a compiled treatments table.

        Parameters
        ----------
        treatments : pandas.DataFrame
            The ``treatments`` table. ``begin`` and ``end`` are required: a table without
            them carries no age bounds, and this module does not invent any.

        Returns
        -------
        TreatmentWindows
            The indexed windows.

        Raises
        ------
        TreatmentWindowError
            When a required column is missing or a window is inverted.
        """
        required = {"track_id", "treatment", "new_track", "offset", "begin", "end"}
        missing = required - set(treatments.columns)
        if missing:
            raise TreatmentWindowError(f"treatments is missing: {', '.join(sorted(missing))}")
        relative_flags = (
            [
                int(value)
                for value in pd.to_numeric(treatments["relative"], errors="coerce")
                .fillna(0)
                .tolist()
            ]
            if "relative" in treatments.columns
            else [0] * len(treatments)
        )
        rows: dict[tuple[int, str], list[TreatmentWindow]] = {}
        for row, relative in zip(treatments.itertuples(index=False), relative_flags, strict=True):
            begin = _as_int(row.begin, "begin")
            end = _as_int(row.end, "end")
            if begin < 0 or end < begin:
                raise TreatmentWindowError("treatment age windows must satisfy 0 <= begin <= end")
            key = (_as_int(row.track_id, "track_id"), str(row.treatment))
            rows.setdefault(key, []).append(
                TreatmentWindow(
                    track_id=key[0],
                    treatment=key[1],
                    begin=begin,
                    end=end,
                    new_track=_as_int(row.new_track, "new_track"),
                    new_offset=_as_int(row.offset, "offset"),
                    relative=bool(relative),
                    retain=_as_int(getattr(row, "retain", 0), "retain"),
                )
            )
        return cls({key: tuple(windows) for key, windows in rows.items()})

    def offers(self, track: int, treatment: str) -> bool:
        """Return whether a track offers a treatment at any age.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.

        Returns
        -------
        bool
            True when the compiled table has at least one row for the key.
        """
        return (int(track), str(treatment)) in self._rows

    def windows(self, track: int, treatment: str) -> tuple[TreatmentWindow, ...]:
        """Return every window of a key in compiled row order.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.

        Returns
        -------
        tuple of TreatmentWindow
            The windows, empty when the track does not offer the treatment.
        """
        return self._rows.get((int(track), str(treatment)), ())

    def legacy(self, track: int, treatment: str) -> TreatmentWindow | None:
        """Return the last compiled row of a key, which the legacy policy applies.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.

        Returns
        -------
        TreatmentWindow or None
            The last row, or None when the track does not offer the treatment.
        """
        windows = self.windows(track, treatment)
        return windows[-1] if windows else None

    def resolve(self, track: int, treatment: str, age: float) -> Resolution:
        """Resolve a treatment against a pre-event age.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.
        age : float
            The age the fragment or cohort has before the event.

        Returns
        -------
        Resolution
            The status, the window to apply under the strict policy, and the eligible rows.
        """
        windows = self.windows(track, treatment)
        if not windows:
            return Resolution(ABSENT, None, ())
        candidates = tuple(window for window in windows if window.contains(age))
        if not candidates:
            return Resolution(OUTSIDE, None, ())
        if len(candidates) == 1:
            return Resolution(SINGLE, candidates[0], candidates)
        first = candidates[0]
        if all(first.same_transition(other) for other in candidates[1:]):
            return Resolution(EQUIVALENT, first, candidates)
        return Resolution(CONFLICT, None, candidates)

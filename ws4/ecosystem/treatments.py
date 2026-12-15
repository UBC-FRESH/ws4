"""Compiled treatment and product definitions for the process path.

The conventional simulator reads the compiled ``treatments`` and ``products`` tables directly.
This module carries the same definitions into the process engine, so a harvest event can report
what its treatment produces on the realized pre-treatment cohort state instead of only the area
it removes.

The lookup follows the simulator: a treatment is keyed by ``(track_id, treatment)`` and the last
row for a key wins, so a treatment with several age windows resolves the way ``ws4 simulate``
resolves it. The optimizer honours the age windows separately; that difference is not resolved
here.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import pandas as pd

from ..sim.curve import CurveTable
from .state import CohortState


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
        Last age of that window. The simulator and the process path apply a treatment
        wherever the track offers it and do not read the window; the optimizer does.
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
        Keyed by ``(track_id, treatment)``.
    curves : CurveTable
        The compiled curves, evaluated exactly as the conventional simulator evaluates them.
    """

    definitions: Mapping[tuple[int, str], TreatmentDefinition]
    curves: CurveTable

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
        return cls(definitions=definitions, curves=CurveTable.from_curves(curves))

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
        """Return the definition of a treatment on a track.

        Parameters
        ----------
        track : int
            The track identifier.
        treatment : str
            The treatment name.

        Returns
        -------
        TreatmentDefinition or None
            The definition, or None when the track does not offer the treatment.
        """
        return self.definitions.get((int(track), treatment))

    def harvest_report(
        self,
        state: CohortState,
        fragments: Iterable[int],
        treatment: str,
        fraction: float = 1.0,
    ) -> tuple[dict[str, float], dict[str, float]]:
        """Return the product values a treatment makes and the areas it acts on.

        A cohort contributes its area, which is its area fraction times the fragment area times
        the harvested fraction, times the product curve at the cohort's current age. A cohort
        whose track does not offer the treatment contributes nothing, which is what the
        simulator does with a fragment whose track does not offer the treatment.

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

        Returns
        -------
        tuple of (dict of str to float, dict of str to float)
            The value of each product label, and the areas the treatment acts on:
            ``scheduled_area_ha``, ``harvested_area_ha``, ``skipped_area_ha``, and
            ``outside_window_area_ha``.
        """
        wanted = {int(fragment) for fragment in fragments}
        frame = state.cohorts
        areas = {
            "scheduled_area_ha": 0.0,
            "harvested_area_ha": 0.0,
            "skipped_area_ha": 0.0,
            "outside_window_area_ha": 0.0,
        }
        totals: dict[str, float] = {}
        if frame.empty or not wanted:
            return totals, areas
        for row in frame.itertuples(index=False):
            fragment = int(str(row.fragment_id))
            if fragment not in wanted:
                continue
            area = float(state.fragment_areas.get(fragment, 0.0))
            cohort_area = _as_float(row.area_fraction, "area_fraction") * area
            areas["scheduled_area_ha"] += cohort_area
            definition = self.definition(_as_int(row.track_id, "track_id"), treatment)
            if definition is None:
                areas["skipped_area_ha"] += cohort_area
                continue
            weight = cohort_area * float(fraction)
            if weight <= 0.0:
                continue
            areas["harvested_area_ha"] += weight
            age = _as_float(row.age, "age")
            if age < definition.begin or age > definition.end:
                areas["outside_window_area_ha"] += weight
            for curve_id, label in definition.products:
                value = weight * self.curves.value(curve_id, age)
                totals[label] = totals.get(label, 0.0) + value
        return totals, areas

    def harvest_products(
        self,
        state: CohortState,
        fragments: Iterable[int],
        treatment: str,
        fraction: float = 1.0,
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

        Returns
        -------
        dict of str to float
            The value of each product label the treatment produces.
        """
        products, _areas = self.harvest_report(state, fragments, treatment, fraction)
        return products

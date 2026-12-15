"""Burned-area measures that keep the accounting distinctions explicit.

A fire event carries the full area of the fragment it touches, so summing event areas counts a
fragment once per propagation event. This module separates the measures a disturbance account can
mean, so a reader never has to guess which one a number is:

- ``fire.burned_area_ha_event_sum``: the sum of the areas the fire events carry.
- ``fire.burned_area_ha_annual_unique``: the area of the distinct fragments burned in the year.
- ``fire.burned_area_ha_partial``: the area actually burned inside those fragments, which
  combines repeated events on one fragment the way the batch fire transition does.
- ``fire.burned_area_ha_cumulative_annual``: the running sum of the annual unique area.
- ``fire.burned_area_ha_footprint``: the area of the fragments burned in any year so far.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from .events import Event

EVENT_SUM_ACCOUNT: str = "fire.burned_area_ha_event_sum"
ANNUAL_UNIQUE_ACCOUNT: str = "fire.burned_area_ha_annual_unique"
PARTIAL_ACCOUNT: str = "fire.burned_area_ha_partial"
CUMULATIVE_ANNUAL_ACCOUNT: str = "fire.burned_area_ha_cumulative_annual"
FOOTPRINT_ACCOUNT: str = "fire.burned_area_ha_footprint"


def fire_events(events: Iterable[Event]) -> list[Event]:
    """Return the fire events of an event sequence.

    Parameters
    ----------
    events : iterable of Event
        The events to filter.

    Returns
    -------
    list of Event
        The events whose type is ``fire``.
    """
    return [event for event in events if event.event_type == "fire"]


def event_summed_area(events: Iterable[Event]) -> float:
    """Return the sum of the areas the fire events carry.

    Parameters
    ----------
    events : iterable of Event
        The events of one year.

    Returns
    -------
    float
        The summed event area in hectares. A fragment that receives several events contributes
        its area once per event.
    """
    return float(
        sum(float(event.area_ha) for event in fire_events(events) if event.area_ha is not None)
    )


def annual_unique_area(events: Iterable[Event], fragment_areas: Mapping[int, float]) -> float:
    """Return the area of the distinct fragments the fire events touch.

    Parameters
    ----------
    events : iterable of Event
        The events of one year.
    fragment_areas : mapping of int to float
        The area of each fragment in hectares.

    Returns
    -------
    float
        The area in hectares, counting each fragment once however many events touched it.
    """
    fragments = {fragment for event in fire_events(events) for fragment in event.fragment_ids}
    return float(sum(float(fragment_areas.get(fragment, 0.0)) for fragment in fragments))


def burned_share_by_fragment(events: Iterable[Event]) -> dict[int, float]:
    """Return the burned share of each fragment the fire events touch.

    A fragment that receives several events in one year burns the combined share
    ``1 - product(1 - mortality)``, which is the rule the batch fire transition applies.

    Parameters
    ----------
    events : iterable of Event
        The events of one year.

    Returns
    -------
    dict of int to float
        The burned share in [0, 1] of each fragment that carries a mortality fraction.
    """
    survival: dict[int, float] = {}
    for event in fire_events(events):
        if event.magnitude is None:
            continue
        mortality = min(1.0, max(0.0, float(event.magnitude)))
        for fragment in event.fragment_ids:
            survival[fragment] = survival.get(fragment, 1.0) * (1.0 - mortality)
    return {fragment: 1.0 - share for fragment, share in survival.items()}


def partial_burned_area(events: Iterable[Event], fragment_areas: Mapping[int, float]) -> float:
    """Return the area actually burned inside the fragments the fire events touch.

    Parameters
    ----------
    events : iterable of Event
        The events of one year.
    fragment_areas : mapping of int to float
        The area of each fragment in hectares.

    Returns
    -------
    float
        The burned area in hectares. It never exceeds the annual unique area.
    """
    return float(
        sum(
            float(fragment_areas.get(fragment, 0.0)) * share
            for fragment, share in burned_share_by_fragment(events).items()
        )
    )


class BurnedAreaLedger:
    """Track the burned-area measures of a fire sequence year by year.

    Parameters
    ----------
    fragment_areas : mapping of int to float
        The area of each fragment in hectares. Fragment area is conserved by the process
        transitions, so one mapping serves the whole horizon.
    """

    def __init__(self, fragment_areas: Mapping[int, float]) -> None:
        """Start a ledger with an empty footprint and no cumulative area."""
        self._fragment_areas = fragment_areas
        self._footprint: set[int] = set()
        self._cumulative_annual = 0.0

    def year(self, events: Iterable[Event]) -> dict[str, float]:
        """Return the burned-area accounts of one year and advance the running measures.

        Parameters
        ----------
        events : iterable of Event
            The events of the year.

        Returns
        -------
        dict of str to float
            The five burned-area accounts of the year.
        """
        fires = fire_events(events)
        annual = annual_unique_area(fires, self._fragment_areas)
        self._cumulative_annual += annual
        self._footprint.update(fragment for event in fires for fragment in event.fragment_ids)
        footprint_area = float(
            sum(float(self._fragment_areas.get(fragment, 0.0)) for fragment in self._footprint)
        )
        return {
            EVENT_SUM_ACCOUNT: event_summed_area(fires),
            ANNUAL_UNIQUE_ACCOUNT: annual,
            PARTIAL_ACCOUNT: partial_burned_area(fires, self._fragment_areas),
            CUMULATIVE_ANNUAL_ACCOUNT: self._cumulative_annual,
            FOOTPRINT_ACCOUNT: footprint_area,
        }

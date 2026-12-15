"""Burned-area measures and their conservation relations."""

from __future__ import annotations

from ws4.ecosystem.burned_area import (
    ANNUAL_UNIQUE_ACCOUNT,
    CUMULATIVE_ANNUAL_ACCOUNT,
    EVENT_SUM_ACCOUNT,
    FOOTPRINT_ACCOUNT,
    PARTIAL_ACCOUNT,
    BurnedAreaLedger,
    annual_unique_area,
    event_summed_area,
    partial_burned_area,
)
from ws4.ecosystem.events import Event

FRAGMENT_AREAS: dict[int, float] = {1: 10.0, 2: 4.0, 3: 6.0}
ESTATE_AREA: float = 20.0


def _fire(fragment: int, area: float, mortality: float, year: int = 0) -> Event:
    """Build one fire event on one fragment.

    Parameters
    ----------
    fragment : int
        The fragment the event touches.
    area : float
        The area the event carries, which is the fragment's full area.
    mortality : float
        The mortality fraction of the event.
    year : int, optional
        The accounting year of the event (default 0).

    Returns
    -------
    Event
        The fire event.
    """
    return Event(
        event_id=f"fire-{year}-{fragment}-{mortality}",
        process_id="fire",
        event_type="fire",
        time=float(year) + 0.1,
        year=year,
        phase="propagation",
        source="ws4.ecosystem.fire",
        fragment_ids=(fragment,),
        magnitude=mortality,
        area_ha=area,
    )


def test_event_summed_area_counts_a_fragment_once_per_event() -> None:
    """Two events on one fragment contribute its area twice."""
    events = [_fire(1, 10.0, 0.25), _fire(1, 10.0, 0.25)]
    assert event_summed_area(events) == 20.0


def test_annual_unique_area_counts_a_fragment_once() -> None:
    """Two events on one fragment contribute its area once."""
    events = [_fire(1, 10.0, 0.25), _fire(1, 10.0, 0.25), _fire(2, 4.0, 0.5)]
    assert annual_unique_area(events, FRAGMENT_AREAS) == 14.0


def test_partial_burned_area_combines_repeated_events() -> None:
    """Repeated events on one fragment burn the combined share, not the sum of shares."""
    events = [_fire(1, 10.0, 0.5), _fire(1, 10.0, 0.5)]
    assert partial_burned_area(events, FRAGMENT_AREAS) == 7.5


def test_partial_burned_area_ignores_an_event_without_mortality() -> None:
    """An event without a mortality fraction burns nothing."""
    event = _fire(1, 10.0, 0.5)
    without = Event(
        event_id="fire-no-mortality",
        process_id="fire",
        event_type="fire",
        time=0.1,
        year=0,
        phase="propagation",
        source="ws4.ecosystem.fire",
        fragment_ids=(1,),
        area_ha=10.0,
    )
    assert partial_burned_area([event, without], FRAGMENT_AREAS) == 5.0


def test_non_fire_events_are_ignored() -> None:
    """Only fire events contribute to the burned-area measures."""
    harvest = Event(
        event_id="harvest-0-1",
        process_id="management",
        event_type="harvest",
        time=0.4,
        year=0,
        phase="treatment",
        source="ws4.ecosystem.management",
        fragment_ids=(1,),
        area_ha=10.0,
        magnitude=1.0,
    )
    assert event_summed_area([harvest]) == 0.0
    assert annual_unique_area([harvest], FRAGMENT_AREAS) == 0.0


def test_ledger_reports_the_running_measures() -> None:
    """The cumulative area accumulates and the footprint is a union over years."""
    ledger = BurnedAreaLedger(FRAGMENT_AREAS)
    first = ledger.year([_fire(1, 10.0, 0.5, year=0)])
    second = ledger.year([_fire(1, 10.0, 0.5, year=1), _fire(2, 4.0, 0.5, year=1)])

    assert first[CUMULATIVE_ANNUAL_ACCOUNT] == 10.0
    assert first[FOOTPRINT_ACCOUNT] == 10.0
    assert second[ANNUAL_UNIQUE_ACCOUNT] == 14.0
    assert second[CUMULATIVE_ANNUAL_ACCOUNT] == 24.0
    assert second[FOOTPRINT_ACCOUNT] == 14.0


def test_a_fragment_burned_in_two_years_keeps_one_footprint() -> None:
    """The footprint counts a fragment once however many years it burned."""
    ledger = BurnedAreaLedger(FRAGMENT_AREAS)
    ledger.year([_fire(1, 10.0, 0.5, year=0)])
    second = ledger.year([_fire(1, 10.0, 0.5, year=1)])
    assert second[FOOTPRINT_ACCOUNT] == 10.0
    assert second[CUMULATIVE_ANNUAL_ACCOUNT] == 20.0


def test_conservation_relations_hold_for_a_repeated_year() -> None:
    """The five measures stay inside the estate and in the expected order."""
    ledger = BurnedAreaLedger(FRAGMENT_AREAS)
    for year in range(4):
        measures = ledger.year(
            [
                _fire(1, 10.0, 0.4, year=year),
                _fire(1, 10.0, 0.4, year=year),
                _fire(2, 4.0, 0.9, year=year),
                _fire(3, 6.0, 0.2, year=year),
            ]
        )
        assert measures[ANNUAL_UNIQUE_ACCOUNT] <= ESTATE_AREA
        assert measures[FOOTPRINT_ACCOUNT] <= ESTATE_AREA
        assert measures[PARTIAL_ACCOUNT] <= measures[ANNUAL_UNIQUE_ACCOUNT]
        assert measures[EVENT_SUM_ACCOUNT] >= measures[ANNUAL_UNIQUE_ACCOUNT]
        assert measures[CUMULATIVE_ANNUAL_ACCOUNT] >= measures[FOOTPRINT_ACCOUNT]

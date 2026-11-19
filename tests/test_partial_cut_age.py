"""Tests for the partial-cut keep-age sentinel."""

from ws4.sim.engine import _next_offset


def test_negative_offset_preserves_current_age() -> None:
    assert _next_offset(87, -1) == 87


def test_non_negative_offset_resets_age() -> None:
    assert _next_offset(87, 0) == 0

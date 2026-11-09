"""Contract tests for the combined natural-origin SDMD evidence store."""

from __future__ import annotations

from pathlib import Path

from ws4.sdmd.api import SdmdStore

STORE = Path(__file__).resolve().parents[1] / "ws4" / "sdmd" / "data" / "pilot-bc-natural"


def test_combined_natural_store_loads_five_aus_with_per_au_diagrams() -> None:
    """Each natural AU carries its own reviewed diagram and 11 PSP points."""
    store = SdmdStore.from_directory(STORE)
    expected = {
        "AU-CDFmm-TSA38-FDC": "cdf-cwh-fdc-natural",
        "AU-CWHvm1-TSA46-SS": "cdf-cwh-ss-natural",
        "AU-CWHvm1-TSA38-CW": "cwh-cw-natural",
        "AU-CWHvm1-TSA48-HW": "cwh-hw-natural",
        "AU-SBSdw1-TSA24-SW": "sbs-sw-natural",
    }
    assert {item["au_id"] for item in store.aus()} == set(expected)
    for au_id, diagram_id in expected.items():
        detail = store.au(au_id)
        diagram = detail["diagram"]
        assert isinstance(diagram, dict)
        assert diagram["diagram_id"] == diagram_id
        assert detail["data_gaps"] == []
        points = store.sdmd(au_id)["points"]
        assert isinstance(points, list)
        assert len(points) == 11
        assert all(isinstance(point, dict) and point["source"] == "psp" for point in points)

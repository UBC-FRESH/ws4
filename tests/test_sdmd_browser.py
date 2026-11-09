"""Browser smoke test for the AU Explorer tab."""

from __future__ import annotations

import json
import shutil
import socket
import threading
import time
from pathlib import Path
from typing import Protocol

import pytest

pytest.importorskip("uvicorn")
pytest.importorskip("playwright.sync_api")
from playwright.sync_api import sync_playwright
from ws4.web.app import create_app

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "sdmd"
DIAGRAM = (
    Path(__file__).resolve().parents[1]
    / "ws4"
    / "sdmd"
    / "data"
    / "sdmd"
    / "idf-dk3-fdi-illustrative.json"
)
AU = "AU-IDFdk3-FDI"


class _Server(Protocol):
    """The uvicorn server surface the test controls."""

    started: bool
    should_exit: bool


def _store_dir(tmp_path: Path) -> Path:
    """Build a store directory from the fixture and the diagram."""
    root = tmp_path / "sdmd"
    shutil.copytree(FIXTURE, root)
    shutil.copy(DIAGRAM, root / "diagram.json")
    trajectory = root / "trajectories" / AU / "REG-A-CT60.json"
    trajectory.parent.mkdir(parents=True)
    trajectory.write_text(
        json.dumps({"points": [[2400.0, 0.214], [1700.0, 0.543]]}) + "\n",
        encoding="utf-8",
    )
    return root


def _free_port() -> int:
    """Return a free local port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _server(
    tmp_path: Path, with_store: bool = True, store_dir: Path | None = None
) -> tuple[_Server, threading.Thread, str]:
    """Start the app in a background thread and return its URL."""
    dataset = tmp_path / "dataset"
    dataset.mkdir()
    (dataset / "manifest.json").write_text('{"schema_version": "0.1"}', encoding="utf-8")
    runs = tmp_path / "runs"
    run = runs / "run1"
    run.mkdir(parents=True)
    (run / "summary.json").write_text('{"status": "ok", "objective": 0.0}', encoding="utf-8")
    (run / "account_values.csv").write_text(
        "offset,account,value\n0,feature.Volume,1.0\n", encoding="utf-8"
    )
    (run / "schedule.csv").write_text("block_id,treatment,offset\n", encoding="utf-8")
    if store_dir is not None:
        app = create_app(dataset=dataset, runs=runs, sdmd_dir=store_dir)
    elif with_store:
        app = create_app(dataset=dataset, runs=runs, sdmd_dir=_store_dir(tmp_path))
    else:
        app = create_app(dataset=dataset, runs=runs)
    import uvicorn

    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started and time.time() < deadline:
        time.sleep(0.05)
    if not server.started:
        raise RuntimeError("the test server did not start")
    return server, thread, f"http://127.0.0.1:{port}"


def test_au_explorer_tab_renders(tmp_path: Path) -> None:
    """The SDMD workspace renders charts and the constraint editor."""
    server, thread, url = _server(tmp_path)
    try:
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(headless=True)
            except Exception as error:  # pragma: no cover - browser not installed
                pytest.skip(f"chromium is not available: {error}")
            page = browser.new_page()
            page.goto(f"{url}/?run=run1&view=sdmd")
            page.wait_for_selector("#sdmd-canvas:not([hidden])", timeout=15000)
            page.wait_for_function(
                "document.querySelector('#sdmd-title').textContent.includes('AU-')",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-yield-chart path').length > 0",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-diagram circle').length > 0",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-regime-editor .sdmd-regime-row').length === 7",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-diagram path.sdmd-iso-height').length > 0",
                timeout=15000,
            )
            page.select_option("#sdmd-trajectory", "REG-A-CT60")
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-diagram path.sdmd-trajectory').length > 0",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelector('#sdmd-trajectory-status').textContent.trim() === 'inside'",
                timeout=15000,
            )
            page.select_option("#sdmd-yield-metric", "tph")
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-yield-chart path').length > 0",
                timeout=15000,
            )
            page.set_viewport_size({"width": 1024, "height": 768})
            assert page.locator("#sdmd-canvas").is_visible()
            assert page.locator("#sdmd-regime-editor .sdmd-regime-row").count() == 7
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)


def test_sdmd_atlas_tab_renders_without_an_au_store(tmp_path: Path) -> None:
    """Every instance can browse the shared reviewed atlas without SDMD tables."""
    server, thread, url = _server(tmp_path, with_store=False)
    try:
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(headless=True)
            except Exception as error:  # pragma: no cover - browser not installed
                pytest.skip(f"chromium is not available: {error}")
            page = browser.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"{url}/?run=run1&view=sdmd")
            page.wait_for_selector("#sdmd-canvas:not([hidden])", timeout=15000)
            page.wait_for_function(
                "document.querySelector('#sdmd-title').textContent.includes('SDMD atlas')",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-atlas-diagram option').length >= 14",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-diagram path.sdmd-iso-height').length > 0",
                timeout=15000,
            )
            assert page.locator("#sdmd-filters").is_hidden()
            assert page.locator("#sdmd-regime-editor").is_hidden()
            assert page.locator("#sdmd-atlas-panel").is_visible()
            page.select_option("#sdmd-atlas-diagram", "cwh-cw-natural")
            page.wait_for_function(
                "document.querySelector('#sdmd-title').textContent.includes('cwh-cw-natural')",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelector('#sdmd-atlas-detail').textContent.includes('reviewed')",
                timeout=15000,
            )
            assert not errors, errors
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)


def test_combined_natural_store_switches_per_au_diagrams(tmp_path: Path) -> None:
    """The combined evidence store exposes five AUs with different diagrams."""
    store = Path(__file__).resolve().parents[1] / "ws4" / "sdmd" / "data" / "pilot-bc-natural"
    server, thread, url = _server(tmp_path, store_dir=store)
    try:
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch(headless=True)
            except Exception as error:  # pragma: no cover - browser not installed
                pytest.skip(f"chromium is not available: {error}")
            page = browser.new_page()
            page.goto(f"{url}/?run=run1&view=sdmd")
            page.wait_for_selector("#sdmd-canvas:not([hidden])", timeout=15000)
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-au option').length === 5",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelector('#sdmd-title').textContent.includes('AU-CDFmm-TSA38-FDC')",
                timeout=15000,
            )
            page.select_option("#sdmd-au", "AU-CWHvm1-TSA38-CW")
            page.wait_for_function(
                "document.querySelector('#sdmd-title').textContent.includes('AU-CWHvm1-TSA38-CW')",
                timeout=15000,
            )
            page.wait_for_function(
                "document.querySelectorAll('#sdmd-diagram path.sdmd-iso-height').length > 0",
                timeout=15000,
            )
            assert page.locator("#sdmd-regime-editor .sdmd-regime-row").count() == 7
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)

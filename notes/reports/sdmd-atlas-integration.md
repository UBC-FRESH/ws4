# SDMD atlas integration

Date: 2026-11-09
Status: deployed to the public demo
Branch: `feature/sdmd-atlas-integration`
Live: `http://127.0.0.1:8790/` (portal), `app.js?v=119`

## Why this exists

The reviewed SDMD diagrams were present in shared data and in the coverage
registry, but the WS4 UI exposed them only through two synthetic pilot
instances. A normal TSA 24, TSA 27, TSA 29, GNN, or MKRF instance had no SDMD
workspace at all. The visible result looked like two diagrams, not the reviewed
atlas.

This change makes the reviewed atlas a first-class SDMD surface on every WS4
instance. AU analysis remains available only where a validated AU store exists.

## What changed

- Added `GET /api/sdmd/atlas` and `GET /api/sdmd/atlas/{diagram_id}`. The index
  lists diagram metadata, review status, provenance, curve counts, CAI-band
  availability, and the BC coverage summary.
- `create_sdmd_router` now accepts an optional AU store plus an atlas directory.
  The router can run in atlas-only mode without the six AU tables.
- `create_app` mounts the packaged atlas by default. Every WS4 instance can now
  serve the reviewed diagrams, even when no `--sdmd-dir` is configured.
- The SDMD workspace has an atlas panel on every instance. It lists all diagram
  files, shows the review record, source citation, licence, BEC coverage, and
  any AU evidence attached to that diagram, and draws the reference isopleths
  and CAI band.
- Atlas mode hides AU-only controls: region/AU selectors, source filter,
  constraint editor, save/reset, trajectory selector, yield chart, and
  interpretation cards. A full AU store can switch between the atlas and AU
  Explorer with **Back to AU Explorer**.
- The two synthetic cards are relabelled as **SDMD evidence · FDI** and
  **SDMD evidence · PLI**. They are evidence slices, not the SDMD product.
- Portal cards now say **Open instance · SDMD atlas**, matching the actual
  landing view.

## Verification

- Dashboard: `OVERALL: GREEN` (lint, format, types, tests, validator, docs,
  docstrings).
- `pytest -q -o addopts=''`: 2074 passed.
- `ruff check` and `mypy --strict` pass on the changed Python modules.
- New API coverage: atlas index, atlas diagram, coverage count, empty AU store,
  and 404 for an AU on an atlas-only service.
- New browser coverage: an instance with no SDMD tables opens the SDMD
  workspace, lists at least 14 diagrams, draws reviewed isopleths, hides AU
  controls, switches diagrams, and reports no page errors.
- Existing AU Explorer browser test still passes with a full store.
- Live portal verified on TSA 27, TSA 29, GNN, and the two evidence instances:
  SDMD nav visible, 15 atlas entries, first diagram draws, switches to
  `cwh-cw-natural`, no page errors.
- Live FDI evidence instance: opens on the AU, can switch to atlas, and
  **Back to AU Explorer** restores the AU view.

## Limits

- The atlas currently lists 15 diagram files: 14 reviewed and 1 provisional
  illustrative FDI diagram. The provisional item stays visible and labelled so
  it is not mistaken for reviewed evidence.
- The 12 reviewed diagrams without an AU store are reference diagrams. They do
  not have plots, stands, regimes, trajectories, or constraints in the portal.
- Atlas mode is read-only. It does not feed a scenario, target, or optimizer.
- Real TSA instances still need validated AU evidence before they can show
  AU-specific plots and regimes. The gap is now explicit in the atlas rather
  than silently missing.

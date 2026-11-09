# SDMD AU evidence for the Atlas

Date: 2026-11-09
Status: natural evidence implemented; planted evidence acquisition planned
Branch: `feature/sdmd-au-evidence` (local)

## Objective

Give every reviewed Atlas diagram an explicit AU evidence state, not just the
two original IDFdk3 pilot cards. The target is symmetry in the Atlas: natural
diagrams point to real observed AU slices, and planted diagrams name the origin
gap rather than silently showing nothing.

## Data audit

The public FAIB PSP compilation is natural-origin by definition: `PSP` means
long-term permanent growth sample plots in natural stands. Its public
`SAMPLE_ESTABLISHMENT_TYPE` values in the downloaded compilation are `PSP_G` and
`PSP_R` only.

Planted-origin evidence requires early young stand monitoring (`eYSM`) or another
planting record. The public compilation used here does not contain eYSM rows. A
natural PSP slice must not be relabelled as planted evidence.

## Evidence matrix

| Diagram | Origin | AU evidence |
| --- | --- | --- |
| `cdf-cwh-fdc-natural` | natural | `AU-CDFmm-TSA38-FDC` |
| `cdf-cwh-fdc-planted` | planted | explicit origin gap |
| `cdf-cwh-ss-natural` | natural | `AU-CWHvm1-TSA46-SS` |
| `cdf-cwh-ss-planted` | planted | explicit origin gap |
| `cwh-cw-natural` | natural | `AU-CWHvm1-TSA38-CW` |
| `cwh-cw-planted` | planted | explicit origin gap |
| `cwh-hw-natural` | natural | `AU-CWHvm1-TSA48-HW` |
| `cwh-hw-planted` | planted | explicit origin gap |
| `idf-dk3-fdi-natural` | natural | `AU-IDFdk3-TSA23-FDI` |
| `idf-dk3-fdi-planted` | planted | explicit origin gap |
| `idf-dk3-pli-natural` | natural | `AU-IDFdk3-TSA23-PLI` |
| `idf-dk3-pli-planted` | planted | explicit origin gap |
| `sbs-sw-natural` | natural | `AU-SBSdw1-TSA24-SW` |
| `sbs-sw-planted` | planted | explicit origin gap |

Result: 7/7 natural diagrams have a real AU evidence slice. 0/7 planted diagrams
have planted-origin evidence, and each names the reason.

## Implemented

- `scripts/build_sdmd_natural_evidence.py` selects clusters from the public FAIB
  PSP compilation, derives plots, trees, stands, and SDMD points at the 2 cm
  live-species limit, and writes a combined store.
- `ws4/sdmd/data/pilot-bc-natural/` contains five new natural AUs:
  - `AU-CDFmm-TSA38-FDC` → FDC natural
  - `AU-CWHvm1-TSA46-SS` → SS natural
  - `AU-CWHvm1-TSA38-CW` → CW natural
  - `AU-CWHvm1-TSA48-HW` → HW natural
  - `AU-SBSdw1-TSA24-SW` → SW natural
- Each AU has 11 observed PSP cluster visits, a tree list, stand summaries,
  SDMD points, the shared seven-regime design, and its own diagram under
  `diagrams/<au_id>.json`.
- `SdmdStore` now supports per-AU diagrams while retaining the single-diagram
  legacy path.
- `ws4/sdmd/data/sdmd/diagram_au_evidence.csv` maps each diagram to its AU or
  origin gap.
- `/api/sdmd/atlas` returns per-diagram `au_evidence`.
- The Atlas panel shows `AU evidence (natural)` with the AU ID, or
  `AU evidence (planted)` with the explicit `origin_gap` note.
- Coverage rows for CDFmm, CWHvm1, SBSdw1, and IDFdk3 name their natural AUs.

## Planted-origin plan

1. Acquire an eYSM or equivalent planted-origin public sample with species, BEC,
  plot, tree, and age attributes.
2. Build one planted AU per species group where the sample supports at least
   three observed points and a complete tree list.
3. Write the planted AUs as separate stores and attach them only to the
  corresponding `-planted` diagram.
4. Replace the seven `origin_gap` rows with reviewed AU IDs.
5. Keep the natural and planted stores separate; never relabel natural PSP rows
   as planted evidence.

No synthetic planted store is planned. A fabricated planted slice would repeat
the evidence problem this phase is fixing.

## Verification

- Five new natural stores load with 11 points each and no data gaps.
- Combined `pilot-bc-natural` loads five AUs with per-AU diagram IDs.
- Atlas API returns natural evidence and planted origin gaps.
- Browser test switches AUs in the combined store and renders the different
  diagrams.
- Full suite: 2078 passed.
- Dashboard: `OVERALL: GREEN` on all seven gates.
- Live public demo: `http://127.0.0.1:8790/instance/sdmd-natural/?view=sdmd`
  serves five AUs and switches their per-AU diagrams. The Atlas on a normal
  instance shows `AU evidence (natural)` with the AU ID and
  `AU evidence (planted)` with the explicit origin gap. `app.js?v=120`.

# P164.13 PSTA external consistency check

Phase identifier: P164
Task: P164.13
Status: complete
Parent issue: #977
Task issue: #1451
Date: 2026-12-13
Related: `notes/reports/p164-9-aoi-artifact-control.md`; `notes/reports/p164-12-resolution-sensitivity.md`

## Operating rule for this task

Every action traces to a written instruction: the maintainer instruction in the session that asked
for the planning update and its implementation, issue #1451, or this note. The full rule is
`notes/working-rules.md`.

## Question

The fire model had no external fire-behaviour benchmark. The Kamloops Fire Centre work used the
published Provincial Strategic Threat Analysis (PSTA) as a modelled consistency check and found that
its 90th-percentile scenario agreed far better than its mean. What does the same comparison say
about the WS4 per-cell behaviour in this AOI?

## What was built

- `scripts/fetch_psta.py` queries the BC Geographic Warehouse head fire intensity layer tile by
  tile and caches every response: 410 tiles, 787,833 polygons, 4.07 GB, with the provenance and the
  class legend in `manifests/psta-provenance.json`.
- `scripts/build_behaviour_export.py` calls the same two functions the growth engine calls for every
  cell, `effective_wind` and `fbp_crown_fire`, with the same grid-level defaults the replay uses,
  and writes head fire intensity and rate of spread for two scenarios
  (`aoi/v2/behaviour-manifest.json`).
- `scripts/test_psta_consistency.py` rasterises the published classes onto the mosaic grid,
  classifies the model's intensity into the same breaks, and reports the agreement
  (`aoi/v2/control/psta-consistency.json`).

The scenarios are marginal summaries of the archived fire-weather grid over May to September:

- **mean**: mean FFMC, BUI, and wind speed, and the circular mean wind direction;
- **p90**: 90th percentile FFMC, BUI, and wind speed, and the circular mean wind direction of the
  days at or above the 90th percentile of FWI.

A percentile scenario is a marginal construction, not a day that occurred.

## Coverage

The published layer covers 99.98 percent of the AOI. Inside the AOI it names 494,709 non-fuel
cells, 140,659 water cells, and 199,097 no-data cells (private land and private managed forest
land). Of the 2,754,852 cells the model calls burnable, 8,906 are published non-fuel, 0.3 percent.

## Agreement

| Scenario | Cells compared | Exact class agreement | Mean absolute class difference | Within one class | Class correlation |
| --- | ---: | ---: | ---: | ---: | ---: |
| mean | 2,657,382 | 10.7% | 3.48 | 17.9% | undefined |
| p90 | 2,657,382 | 11.2% | 3.13 | 20.3% | 0.245 |

The correlation is undefined for the mean scenario because every burnable cell falls in the lowest
class, so the model has no spread to correlate.

The two distributions are far apart:

| Class | Published range (kW/m) | Published share | Model share, mean | Model share, p90 |
| ---: | --- | ---: | ---: | ---: |
| 1 | below 1,000 | 10.7% | 100.0% | 77.9% |
| 2 | 1,000 to 2,000 | 6.9% | 0.0% | 10.5% |
| 3 | 2,000 to 4,000 | 14.4% | 0.0% | 8.0% |
| 4 | 4,000 to 6,000 | 3.0% | 0.0% | 2.7% |
| 5 | 6,000 to 10,000 | 22.5% | 0.0% | 0.9% |
| 6 | 10,000 to 18,000 | 39.8% | 0.0% | 0.0% |
| 7 | 18,000 to 30,000 | 2.4% | 0.0% | 0.0% |

The model's median head fire intensity is 1.9 kW/m under the mean scenario and 231 kW/m under the
p90 scenario, with a 90th percentile of 2,246 kW/m. The published product puts most of the AOI
between 6,000 and 18,000 kW/m.

## What the check says

- **The p90 scenario agrees better than the mean**, on every metric, which is the same direction
  the Kamloops work found.
- **The ordering is partly consistent.** The class correlation of 0.245 is positive and weak.
- **The level is not consistent.** The model's per-cell intensity is far below the published
  product across the AOI. The published product is a modelled product with its own fuel map and its
  own fire-weather scenario, so this is a consistency check and not validation; but a gap of three
  to four classes is a real disagreement about the fire environment, not a rounding difference.

One candidate explanation is visible in the archive's own inputs: the bias-corrected weather grid
never exceeds FFMC 87.0 or BUI 39.4 over 2001-2024, so no scenario built from it can produce the
sustained high-intensity burning the published classes describe. That is a hypothesis this check
raises and does not test.

## Limits

- PSTA is itself modelled; the comparison cannot validate the fire-behaviour equations.
- The export uses the growth engine's grid-level defaults for latitude, longitude, and Julian day,
  so the foliar moisture is derived for a site south of the AOI.
- Two scenarios were tested, and both are marginal constructions.
- The published layer states no version; the provenance records the service URL and the retrieval
  time instead.

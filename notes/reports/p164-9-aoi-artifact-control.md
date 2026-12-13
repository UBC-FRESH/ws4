# P164.9 five-TSA artifact-controlled calibration

Phase identifier: P164
Task: P164.9
Status: active
Parent issue: #977
Task issue: #1436
Date: 2026-12-13
Supersedes: `notes/reports/p164-9-retention-model.md` (TSA24-only retention model)

## Problem

The earlier P164.9 state answered a narrower question on one unit. Its inputs and model could
decide the calibration before any fire behaviour was evaluated: four units were rasterised from
per-unit vegetation checkpoint files and one from raw public polygons, every fire was grown inside
one 30 km processing tile, weather was one station per unit, and the retention parameterisation
allowed the escaped component to be smaller than the contained component while the escape-hazard
slopes were fixed. The result was a pooled fit whose unit-level failure could not be attributed.

## Change

The pipeline was rebuilt so that no computational artifact can drive the result.

- **One vegetation source.** All 410 grid cells are rasterised from the public
  `VEG_COMP_LYR_R1_POLY` service with one code path and assembled into one 250 m mosaic of
  3,240 by 2,400 cells with 2,754,852 burnable cells, 17.2 million ha. On four cells that lie
  wholly inside one unit, the two vegetation products disagree on burnable area by 13 to 74
  percent.
- **No tile boundary.** Each ignition grows on a mosaic window that doubles whenever the burned
  area touches its border. No fire in the sample was edge-limited and 32 fires needed one
  expansion.
- **Gridded weather.** 410 points of NASA POWER hourly reanalysis for 2001-2024, reduced to the
  labelled hour 13 observation and the daily precipitation total, quantile-mapped by variable and
  month with the map of the nearest of five ERA5-based reference stations. Corrected station FWI
  means are 0.97 to 1.50 against reference means of 1.01 to 1.50, with daily correlation 0.81 to
  0.86.
- **Ordered suppression.** `ws4.fire.regime_retention` now scales an escaped fire by a multiplier
  of at least one relative to the contained median and fits the four escape-hazard slopes, so
  eleven parameters are fitted and the escape probability responds to duration and fire weather.
- **Leave-one-unit-out evaluation and an error decomposition** that separates the growth stage
  from the suppression stage.

## Result

The potential sample is 15,000 fires, 3,000 ignitions per unit. Median potential size ranges from
515.6 ha to 1,403.1 ha, the largest potential fire is 494,688 ha, and 243 fires exceed the area of
one 30 km processing cell. Start days are restricted to days on which fire can spread; the median
start FWI is 10.8 and the minimum is 4.73.

Held-out median ratios, each from a fit on the other four units:

| Held-out unit | Median ratio | 95% interval |
| --- | ---: | --- |
| TSA08 | 0.40 | 0.31-0.50 |
| TSA16 | 0.39 | 0.26-0.56 |
| TSA24 | 1.23 | 1.00-1.48 |
| TSA40 | 2.15 | 1.72-2.67 |
| TSA41 | 1.09 | 0.94-1.30 |

The pooled training distance of the selected parameter set is 0.178 to 0.514 across folds.

The decomposition is unambiguous. Potential fires are 3.6 to 14.7 times larger than observed
medians, with a different factor in every unit, while suppression rescales every unit by between
0.09 and 0.15 because the parameters are global. A global rescaling cannot correct a growth-stage
ratio that differs by a factor of four between units, which is what the held-out ratios show.

## Period-matched control

The potential sample comes from 2001-2024 weather while the historical targets span 1950-2024, so
the comparison could reflect the period mismatch rather than the model. The per-unit targets were
rebuilt from the deduplicated perimeter table for 2001-2024 and every fold was refitted against
them (`scripts/build_period_matched_history.py`, `aoi/v2/history-matched`,
`aoi/v2/control/loo-matched.json`).

The recent record has lower medians and heavier upper tails in every unit: TSA08 median 100.1 ha
against 159.7 ha with p90 8,974.2 ha against 7,696.9 ha.

| Held-out unit | Full-period ratio | Period-matched ratio (refit) |
| --- | ---: | ---: |
| TSA08 | 0.40 (0.31-0.50) | 0.47 (0.29-0.74) |
| TSA16 | 0.39 (0.26-0.56) | 0.27 (0.15-0.62) |
| TSA24 | 1.23 (1.00-1.48) | 0.79 (0.56-1.19) |
| TSA40 | 2.15 (1.72-2.67) | 4.17 (2.33-6.33) |
| TSA41 | 1.09 (0.94-1.30) | 2.19 (1.51-3.10) |

The unit-level failure survives the control and becomes more extreme: four of the five intervals
now exclude one, potential fires are 4.7 to 30.8 times the period-matched observed medians, and
suppression still rescales every unit by 0.06 to 0.14. The weather window is therefore not the
driver of the result.

## Scope change

P164.9 was opened as a multi-year weather calibration on one unit. It now covers the five-TSA
artifact-controlled pipeline and the canonical manuscript. The canonical manuscript targets the
Canadian Journal of Forest Research and is not submitted. The roadmap section records the same
change; whether the task is retitled or split is a maintainer decision.

## Not done

- unit-level growth calibration against observed large-fire perimeters;
- a fire-weather record that spans the 1950-2024 historical period at the scale of the fire;
- suppression that can differ by unit;
- matched observed external benchmark with suppression and start perimeter;
- suppression-capacity covariates;
- clean-host raw-to-result rerun;
- public archive, DOI, and licence sign-off.

## Next bounded move

Calibrate the growth stage against observed large-fire perimeters per unit, and extend the
fire-weather record to the historical period. Do not submit the paper until the growth-stage error
is either reduced or accepted as the paper's boundary. Do not revert to the earlier inputs to make
the result look better.

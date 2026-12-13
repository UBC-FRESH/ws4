# P164.9 five-TSA artifact-controlled calibration

Phase identifier: P164
Task: P164.9
Status: active
Parent issue: #977
Task issue: #1436
Date: 2026-12-13
Supersedes: `notes/reports/p164-9-retention-model.md` (TSA24-only retention model)

## Operating rule for this task

Every action traces to a written instruction: a maintainer instruction in the session, issue #977 or
#1436, the roadmap's P164 section, or this note. A result may suggest a next move; only a written
plan or a maintainer instruction authorises it. Reports answer the question that was asked before
the shortfalls of narrower experiments. The full rule is `notes/working-rules.md`.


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

## Replay of the observed ignitions

The decomposition above is conditional on the potential sample, which selects start days by fire
danger. That selection decides the simulated size distribution before any fire behaviour is
evaluated: in the replay the median modelled size is 25 ha in the lowest start-FWI tercile and
14,522 ha in the highest, while the recorded sizes of the same fires are flat at 55.6, 86.3, and
71.6 ha.

To remove that degree of freedom, every ignition that the record can be matched to an incident
record was replayed at its recorded point and date (`scripts/build_ignition_dates.py`,
`scripts/build_replay_potential.py`, `aoi/v2/ignition-dates.json`, `aoi/v2/replay/replay.json`).
341 of 3,015 record fires match an incident with an ignition date, all in 2004-2023; 251 could be
placed on the mosaic within 5 km of a burnable cell.

- The modelled unsuppressed size of a real ignition carries no information about its recorded
  size: the correlation of log sizes is 0.013 with rain pause and -0.022 with the hard stop.
- Start-day fire weather predicts the model's potential size and not the record (correlation with
  recorded size 0.003 for FWI and -0.072 for wind).
- A global retention rule fitted on the paired sample reproduces the pooled training distribution
  (distance 0.181 to 0.348) and fails on the held-out unit: median ratios 0.04, 0.46, 11.43, 0.72,
  and 2.16, with paired rank correlations between -0.197 and 0.130.

The growth stage therefore does not rank fires the way the record does, and no global function of
potential size and ignition weather recovers the recorded sizes. What varies fire by fire is
containment, which the pipeline does not represent.

## Containment covariates on the paired sample

The incident service records response type, cause, and the administrative out date; it does not
record response time or crew and aircraft availability. Access is proxied by the distance from the
ignition point to the nearest forest tenure road segment
(`scripts/fetch_aoi_roads.py`, `scripts/test_containment_covariates.py`,
`aoi/v2/replay/containment.json`, `aoi/v2/replay/containment-test.json`).

Rank correlation with recorded size across the 251 paired fires:

| Covariate | Rank correlation |
| --- | ---: |
| log modelled potential size | -0.017 |
| start FWI | -0.019 |
| log distance to the nearest road | 0.057 |
| response type | 0.226 |
| log incident duration | 0.668 |

Leave-one-unit-out prediction of log recorded size:

| Held-out unit | Potential + weather | + ex-ante containment | + duration |
| --- | --- | --- | --- |
| TSA08 | RMSE 3.04, rho -0.14 | RMSE 2.66, rho 0.42 | RMSE 2.56, rho 0.54 |
| TSA16 | RMSE 2.25, rho -0.24 | RMSE 2.22, rho 0.26 | RMSE 1.86, rho 0.50 |
| TSA24 | RMSE 2.38, rho 0.00 | RMSE 2.24, rho 0.28 | RMSE 1.59, rho 0.76 |
| TSA40 | RMSE 2.21, rho 0.00 | RMSE 2.22, rho 0.10 | RMSE 1.75, rho 0.58 |
| TSA41 | RMSE 2.37, rho -0.09 | RMSE 2.21, rho 0.26 | RMSE 1.91, rho 0.59 |

In-sample R2 is 0.002 for potential size and ignition weather, 0.150 with the ex-ante containment
covariates, and 0.429 with duration. The ex-ante signal is carried by the response type and the
cause: against a Full response, a Modified response adds 1.45 log units and a person-caused fire
subtracts 1.53 log units. Distance to the nearest road contributes little on its own.

Containment information therefore explains recorded sizes that potential size and ignition weather
do not, but the public record supplies only response type, cause, and an administrative duration.
Response time and crew or aircraft availability are not in the service and remain untested.

## Scope change

P164.9 was opened as a multi-year weather calibration on one unit. It now covers the five-TSA
artifact-controlled pipeline and the canonical manuscript. The canonical manuscript targets the
Canadian Journal of Forest Research and is not submitted. The roadmap section records the same
change; whether the task is retitled or split is a maintainer decision.

## Not done

- response time and crew or aircraft availability, which the incident service does not record;
- a fire-weather record that spans the 1950-2024 historical period at the scale of the fire;
- suppression that can differ by unit;
- matched observed external benchmark with suppression and start perimeter;
- suppression-capacity covariates;
- clean-host raw-to-result rerun;
- public archive, DOI, and licence sign-off.

## Ignition-date potential sample

The note's next move asked for a potential sample whose start days follow the observed ignition
dates. It was built with the same design as the danger-weighted sample: 3,000 ignitions per unit,
rain pause, 30-day cap (`aoi/v2/potential/ignition.json`, `aoi/v2/control/loo-ignition.json`,
`aoi/v2/control/decomposition-ignition.json`).

| Sample | Median potential (ha) | p90 (ha) | At the floor | Start FWI median | FWI below 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| danger-weighted | 812.5 | 18,976.3 | 13.2% | 10.8 | 0.1% |
| ignition-date | 6.2 | 925.0 | 71.1% | 0.6 | 84.4% |

Leave-one-unit-out held-out median ratios and pooled training distances:

| Unit | Danger-weighted | Ignition-date | Paired replay |
| --- | ---: | ---: | ---: |
| TSA08 | 0.40 (d 0.40) | 0.039 (d 3.92) | 0.04 (d 0.20) |
| TSA16 | 0.39 (d 0.50) | 0.044 (d 4.28) | 0.46 (d 0.29) |
| TSA24 | 1.23 (d 0.49) | 0.104 (d 5.69) | 11.43 (d 0.18) |
| TSA40 | 2.15 (d 0.18) | 0.065 (d 6.10) | 0.72 (d 0.25) |
| TSA41 | 1.09 (d 0.51) | 0.069 (d 5.24) | 2.16 (d 0.35) |

With observed ignition dates the potential fires are 10 to 25 times smaller than the observed
medians (potential/observed 0.04 to 0.10) and the fitted retention factor is exactly 1.00 in every
unit, because suppression can only shrink a fire that is already at the raster floor for 71 percent
of the sample. The pooled training distance rises from 0.18-0.51 to 3.92-6.10.

The synthetic-sample route therefore fails under both start-day rules and in opposite directions:
danger weighting over-produces by 4 to 15 times and the retention model shrinks the result;
ignition dates under-produce by 10 to 25 times and the retention model is inert. The paired replay
is the only design whose fit matches the pooled record, and it shows that the modelled size of a
real ignition carries no information about the recorded size.

## The burnable domain does not cover what burned

The start-day result and the replay null have a common structural cause that is not suppression and
not the start-day rule alone (`scripts/diagnose_ignition_fragmentation.py`,
`aoi/v2/control/fragmentation.json`).

- The mosaic's burnable mask is productive forest: 2,754,852 cells, 17.2 million ha, 54 percent of
  the AOI. In a sample of VRI payloads, 48.6 percent of the land is mapped burnable, 11.2 percent is
  vegetated but maps to a non-burnable fuel, 12.4 percent is vegetated with no leading species, and
  27.8 percent is non-vegetated.
- The recorded perimeters of the 25 largest events cover 4.28 million ha, of which only 12.8 percent
  lies on burnable cells and 18.3 percent lies outside the AOI mask. Restricted to the part inside
  the AOI, the median burnable share of a recorded perimeter is 19.6 percent, against 62 percent for
  random squares of the same size; nine of the 25 are below 10 percent.
- Of the 251 replayed ignition points, 92 are on non-burnable land inside the AOI and 2 are outside
  it. Ten percent of the replays start more than 1 km from the recorded point.

Both sides of the start-day experiment follow from this. The danger-weighted sample ignites only on
burnable cells, the most flammable and best-connected land, so it over-produces. The ignition-date
sample starts at real points that are often on excluded land, displaces the start, and then cannot
cross the excluded matrix that the real fire crossed, so it under-produces.

**Correction (2026-12-13).** The location mechanism above is not supported. Rebuilding the replay
with the recorded dates and shuffled ignition locations (`scripts/build_location_shuffled_replay.py`,
`aoi/v2/control/location-shuffled.json`, `aoi/v2/control/location-shuffled-summary.json`) gives a
median modelled size of 1,281.25 ha, against 1,393.75 ha for the replay and 6.2 ha for the
ignition-date sample, with 24.3 percent of the shuffled fires at the raster floor against 20.3
percent of the replays. Location is therefore not what separates the two start-day rules. The
ignition-date sample under-produces because its year draw replaces the recorded fire weather with a
random year's weather on the same day of year (median start FWI 0.6 against 2.5 in the replay), not
because its ignitions sit on excluded land. The correlation between the shuffled modelled size and
the recorded size is 0.099, so shuffling the location does not recover the record either.

The first run of that test timed out after one hour at 101 of 251 fires and wrote no artifact. The
script now draws the shuffled cells in the parent process and grows the fires in a worker pool,
which completed the same sample in 11 minutes.

**Correction (2026-12-13).** An earlier version of this note said the replay null was at least
partly a representation error. That is not supported. With perimeters fetched for 247 of the 251
replayed fires (`scripts/fetch_replay_perimeters.py`, `scripts/test_burnable_representation.py`,
`aoi/v2/control/representation-test.json`), the correlation between log modelled and log recorded
size is 0.101 for fires whose recorded perimeter is mostly burnable (n=170) and -0.086 for the rest
(n=77); split by whether the ignition point is on a burnable cell it is 0.019 (n=157) and 0.077
(n=94). The null survives on every subset, so the burnable-domain gap does not explain it.

What the burnable share does explain is the magnitude of the mismatch. The median modelled over
recorded ratio moves with the burnable share of the recorded perimeter: 0.85 below 0.25, 0.37
between 0.25 and 0.6, and 18.61 at 0.6 and above. Fires that burned excluded land cannot reach
their recorded size in the model; fires that burned burnable land overshoot by a factor that
suppression must remove. The replay sample is mostly well represented (median burnable share 0.81);
the 25 largest events are not (median 0.196).

## Response time and suppression capacity: documented no-go

The next bounded move asked for response time and suppression-capacity records for the paired
fires. No public source carries them.

- The BC Geographic Warehouse fire layers are the historical incident points, the historical
  perimeters, the active weather stations, the wildland-urban interface buffer and risk class, the
  fuel-treatment polygons, and the PSTA hazard layers. None records a response time or a resource
  assignment.
- The incident layer's fields are FIRE_NUMBER, FIRE_YEAR, IGNITION_DATE, FIRE_OUT_DATE, FIRE_TYPE,
  FIRE_CAUSE, RESPONSE_TYPE_DESC, CURRENT_SIZE, ZONE, FIRE_CENTRE, GEOGRAPHIC_DESCRIPTION,
  INCIDENT_NAME, LATITUDE, LONGITUDE, and identifiers. There is no first-response or resource field.

The closest public proxies were fetched and tested anyway
(`scripts/fetch_aoi_suppression_context.py`, `aoi/v2/replay/containment-test.json`): distance from
the ignition to the wildland-urban interface buffer and to the nearest fuel treatment. Distance to
the interface has a rank correlation of 0.231 with recorded size and distance to a treatment 0.101,
but adding both to the ex-ante model changes the in-sample R2 from 0.150 to 0.151 and leaves the
leave-one-unit-out rank correlations unchanged or slightly worse. The proxies are collinear with
response type and road distance.

The move is closed as a no-go for public data. Obtaining response time and suppression capacity
requires a data request to the BC Wildfire Service or an equivalent record; it is not a modelling
task.

## Manuscript revision (done)

The manuscript now reports the replay and the containment test instead of the growth-stage
attribution: a new methods subsection, two new results tables, a rewritten "Where the remaining
error comes from", and matching abstract, conclusion, and cover letter
(`fresh_ws4_fire_regime_manuscript` `3d453f5`). The submission check passes with an abstract of 162
words and 3,791 words from Introduction to Discussion. The 71 table and prose values in the new
material were checked against `aoi/v2/replay/*.json`.

## Next bounded move

The start-day experiment closes the synthetic-sample route, and the representation test closes the
question of whether the burnable mask explains the replay null: it does not. The remaining
model-structure question was the magnitude mismatch on poorly represented fires, where the median
modelled over recorded ratio is 0.85 for perimeters with a burnable share below 0.25.

The maintainer authorised that test, and it ran as P164.10 (issue #1448). The excluded land is now
filled from the national 250 m FBP fuel grid, and the replay on the gap-filled mask shows that the
under-production on those fires is replaced by a much larger over-production: the median ratio moves
from 0.96 to 16.43. The evidence is `notes/reports/p164-10-canfg-gapfill.md`.

Response time and suppression capacity remain unavailable in public data and are a separate data
request. Do not revert to the earlier inputs to make the result look better.

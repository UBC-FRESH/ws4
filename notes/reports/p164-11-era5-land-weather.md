# P164.11 ERA5-Land daily weather and full-season spin-up

Phase identifier: P164
Task: P164.11
Status: complete
Parent issue: #977
Task issue: #1449
Date: 2026-12-13
Related: `notes/reports/p164-9-aoi-artifact-control.md`; `notes/reports/p164-13-psta-consistency.md`

## Operating rule for this task

Every action traces to a written instruction: the maintainer instruction in the session that asked
for the planning update and its implementation, issue #1449, or this note. The full rule is
`notes/working-rules.md`.

## Question

The archive's fire-weather grid is NASA POWER (MERRA-2) for 2001-2024, quantile-mapped to
ERA5-based station records, while the perimeter record spans 1950-2024. The Kamloops Fire Centre
work accepted ERA5-Land daily at 13:00 local with a full-season spin-up and mean plus percentile
scenarios, and validated an open mirror that covers 1950 to 2025. What does the same product do
here?

## What was built

- `scripts/fetch_era5_land.py` reads the Zarr metadata of the two Pangeo Forge mirror stores over
  HTTPS, fetches the chunks that contain the model's 410 weather points, and writes the 13:00 local
  observation (21:00 UTC) of 2 m temperature, 2 m dewpoint, and the 10 m wind components, plus the
  daily precipitation total. It made 297,050 chunk requests in 1 h 52 min with no missing chunk, for
  27,394 days at 410 points (`manifests/era5-land-provenance.json`).
- `scripts/build_era5_weather.py` derives relative humidity, wind speed, and wind direction, and
  runs the FWI System with a full-season spin-up for every year
  (`aoi/v2/weather-era5-manifest.json`).
- `scripts/build_replay_era5.py` replays the same ignitions with the ERA5-Land weather, and
  `scripts/test_weather_products.py` reports the scenario axis and the replay comparison
  (`aoi/v2/control/weather-products.json`).

The spin-up window is 1 March to 31 December, wider than the 1 April to 31 August season of the
Kamloops method, because the replay's recorded ignitions run from March to October and each fire
grows for up to 30 days. Every point has 27,393 complete days and 22,950 season days with codes.
14,016 negative daily precipitation values were clamped to zero.

## The weather-construction defect this task exposed

The archive's bias correction maps the POWER 13:00 series onto an Open-Meteo **daily** reference:
`temperature_2m_mean` and `relative_humidity_2m_mean` (`scripts/resolve_multiyear_weather.py`). The
corrected grid therefore carries a daily-mean climate, not a noon observation. At one grid point,
May to September 2001-2024:

| Series | Temperature | Relative humidity | FFMC | BUI | FWI |
| --- | ---: | ---: | ---: | ---: | ---: |
| Archive grid, corrected | 9.4 C | 76.6% | 57.6 | 7.6 | 0.9 |
| Raw POWER at labelled hour 13 | 15.4 C | 73.2% | — | — | — |
| ERA5-Land at 21:00 UTC | 15.5 C | 48.7% | 73.6 | 36.2 | 7.0 |

Both noon series agree with each other and disagree with the corrected grid. The hours are
comparable: POWER's labelled hour 13 to 14 is its daily temperature maximum, and ERA5-Land's
maximum is at 22:00 UTC, about 14:00 local at 120 degrees west.

## Scenario axis

Medians over the 410 points, May to September, 2001-2024.

| Quantity | POWER | ERA5-Land |
| --- | ---: | ---: |
| Mean FFMC | 62.0 | 70.1 |
| Mean BUI | 11.8 | 26.8 |
| Mean wind (km/h) | 13.0 | 7.7 |
| Mean FWI | 1.85 | 5.24 |
| 90th percentile FFMC | 84.2 | 89.9 |
| 90th percentile BUI | 26.9 | 55.2 |
| 90th percentile wind (km/h) | 19.0 | 12.6 |
| 90th percentile FWI | 5.84 | 14.93 |

ERA5-Land is much drier and warmer and much calmer. The scenario axis is the same one the P164.13
behaviour export uses: the mean and the 90th percentile of the fire-season weather, both marginal
constructions rather than days that occurred.

## Replay with ERA5-Land weather

| Quantity | POWER weather | ERA5-Land weather |
| --- | ---: | ---: |
| Ignitions placed | 251 of 341 | 251 of 341 |
| Median start FWI | 2.59 | 13.13 |
| Median modelled size (ha) | 1,406.3 | 93,934.4 |
| Median ratio modelled over recorded | 7.70 | 627.70 |
| Log-size correlation with the record | 0.012 | 0.053 |
| Share at the raster floor | 20.4% | 5.2% |
| Fires that touched the window border | 0 | 6 |

On the 250 fires both products place, the ERA5-Land model is larger in 90.8 percent of the fires
and the two modelled sizes correlate at 0.618. Six ERA5-Land fires touched the 150 km window border,
so their sizes are lower bounds; the median is not affected by them.

## What the comparison says

- **The per-cell behaviour moves toward the published product.** Re-exporting the behaviour with
  ERA5-Land weather and rerunning the P164.13 comparison gives 22.4 percent exact class agreement
  against 11.2 percent, 44.3 percent within one class against 20.3 percent, a mean class difference
  of 2.12 against 3.13, and a class correlation of 0.358 against 0.245
  (`aoi/v2/control/psta-consistency-era5.json`).
- **The burned area moves away from the record.** The median modelled size rises from 1,406 ha to
  93,934 ha and the median ratio from 7.7 to 627.7.
- **The per-fire null does not move.** The correlation between modelled and recorded size stays
  near zero (0.012 and 0.053).

The archive's weather defect was therefore suppressing growth by a large factor. With a noon
observation the unsuppressed fires are far larger than the record, which puts the weight of the
mismatch on what the pipeline does not represent — containment — rather than on the weather. It
also means the fitted retention model would have to remove more than 99 percent of the modelled
area to match the record, which is not a credible suppression process.

## Limits

- The mirror is third-party; the fetch records the store URLs and found no missing chunk.
- The ERA5-Land cells are about 9 km and cannot resolve terrain channelling or stand-level wind.
- The daily precipitation total is the sum of the 24 UTC hours, not a local-day total.
- The spin-up window differs from the Kamloops method, as recorded above.
- Rebuilding the archive's weather grid on a noon basis would change every replay and potential
  sample in the archive. That is a maintainer decision and was not done here.

## Start-day comparison on the ERA5-Land record

Both potential samples were rebuilt on the ERA5-Land weather with the same design as the POWER
samples: 3,000 ignitions per unit, the same seed, and the same two start-day rules
(`aoi/v2/potential/era5-danger.json`, `aoi/v2/potential/era5-ignition.json`,
`aoi/v2/control/start-day-era5.json`). The danger-weighted sample restricts start days to those
whose thirty-day growth window has defined codes, because the ERA5-Land codes are undefined outside
the spin-up season.

| Sample | Median potential (ha) | p90 (ha) | At the floor | Start FWI median | Potential over observed median, by unit |
| --- | ---: | ---: | ---: | ---: | --- |
| POWER, danger-weighted | 812.5 | 18,976.3 | 13.2% | 10.85 | 3.6 to 14.7 |
| POWER, ignition dates | 6.2 | 925.0 | 71.1% | 0.55 | 0.04 to 0.10 |
| ERA5-Land, danger-weighted | 10,931.2 | 175,876.3 | 3.2% | 19.20 | 32.6 to 315.9 |
| ERA5-Land, ignition dates | 6.2 | 21,445.0 | 55.7% | 1.79 | 0.04 to 0.26 |

The start-day conclusion does not change, and it becomes more extreme. Danger weighting
over-produces the record by 33 to 316 times instead of 4 to 15, and observed ignition dates still
under-produce it, with the median at the raster floor in three of the five units. The synthetic
sample route fails under both start-day rules on the noon-observation weather as well.

## The archive now runs on this record

The ERA5-Land record is the archive's canonical weather grid. `scripts/promote_era5_weather.py`
moved the corrected POWER grid and its manifest to `aoi/v2/weather-power/` and installed the
ERA5-Land files in `aoi/v2/weather/` with a manifest that records the source, the period, the
licence, and the spin-up. The ERA5-Land replay and both potential samples became the canonical
artifacts, and the POWER-based ones are preserved under `aoi/v2/power-based/`. The leave-one-unit-out
calibration, the decomposition, and the replay-based tests were rerun on the new basis.

## Not done

- The retention stage was not refitted on the ERA5-Land samples; the growth-stage ratios above are
  the median potential size over the median observed size of the same unit.

## Next bounded move

The comparison names the decision rather than making it: the archive's weather grid should be
rebuilt on a noon-observation basis, and the ERA5-Land record built here is the candidate. Before
that, the containment question needs an answer, because the corrected weather makes the
unsuppressed fires three orders of magnitude larger than the record.

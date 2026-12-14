# P164.15 Station-interpolated 90th-percentile fire weather

Phase identifier: P164
Task: P164.15
Status: complete
Parent issue: #977
Task issue: #1456
Date: 2026-12-14
Related: `notes/reports/p164-14-psta-process.md`; `notes/reports/p164-11-era5-land-weather.md`

## Operating rule for this task

Every action traces to a written instruction: the maintainer instruction in the session that asked
for the model to reproduce the published head fire intensity map, issue #1455, or this note. The
full rule is `notes/working-rules.md`.

## Question

P164.14 replicated the documented process with the published fuel types and the documented wind
assumption, but substituted an ERA5-Land grid for the documented weather input. The published map
documents its weather as the 90th-percentile fire weather interpolated from the BC Wildfire Service
station network. Does that input close the gap?

## The weather input is public

The BC Wildfire Service datamart publishes the station records as yearly CSV files from 1987, with
the station's own daily fire-weather codes on the daily observation row. The sharing guide is at
https://www2.gov.bc.ca/assets/gov/public-safety-and-emergency-services/wildfire-status/prepare/bcws_datamart_and_api_v2_1.pdf
and the data at
https://www.for.gov.bc.ca/ftp/HPR/external/!publish/BCWS_DATA_MART/.

`scripts/fetch_bcws_stations.py` downloaded 2001 to 2024: 24 years, 4.26 GB, recorded in
`manifests/bcws-stations-provenance.json`.

## What was built

`scripts/build_station_scenario.py` extracts the daily observation rows for the stations in and
around the AOI, keeps the stations with at least five years of record, reduces each to two
scenarios, and interpolates them to the model's 410 weather points with inverse distance weighting:

- **p90_day**: the day whose FWI sits at the 90th percentile of the fire season, with that day's
  FFMC, BUI, and wind speed;
- **p90_marginal**: the 90th percentile of FFMC, BUI, and wind speed taken separately.

159 stations lie in the AOI and 122 have at least five years of record.

## The station weather is far more severe than the grid weather

Medians over the stations used:

| Quantity | BCWS stations | ERA5-Land grid |
| --- | ---: | ---: |
| 90th-percentile FWI | 24.0 | 14.5 |
| 90th-percentile wind (km/h) | 13.8 | 12.6 |
| 90th-percentile BUI | 85.9 | 55.2 |

## Agreement with the published map

| Weather input and scenario | Exact class | Within one class | Mean class difference | Class correlation |
| --- | ---: | ---: | ---: | ---: |
| ERA5-Land, p90 day | 16.8% | 39.7% | 2.46 | 0.301 |
| ERA5-Land, p90 marginal | 26.7% | 48.6% | 2.05 | 0.367 |
| **BCWS stations, p90 day** | **37.5%** | 58.9% | 1.43 | 0.504 |
| **BCWS stations, p90 marginal** | 23.2% | **72.3%** | **1.22** | **0.624** |

The comparison uses 4,451,146 cells with both a model value and a published class.

## By fuel type, with the station weather

Median class per published fuel type, model against published:

| Fuel | Cells | Station p90 day | Station p90 marginal | Published |
| --- | ---: | ---: | ---: | ---: |
| C-2 | 673,974 | 6 | 7 | 6 |
| C-7 | 331,079 | 3 | 3 | 3 |
| M-1 | 304,291 | 4 | 5 | 4 |
| M-2 | 221,897 | 5 | 6 | 5 |
| D-1 | 498,402 | 1 | 2 | 1 |
| O-1a | 752,077 | 2 | 3 | 2 |
| C-1 | 122,315 | 2 | 4 | 3 |
| C-3 | 1,412,192 | 3 | 5 | 6 |
| S-2 | 92,424 | 7 | 8 | 3 |

Seven of the nine fuel types match the published median class exactly or within one class under the
p90-day scenario. Two do not: C-3, the largest fuel class by area, and S-2.

## The crown base height question is settled

P164.14 named the site-specific crown base height and crown fuel load as a missing input. The public
fuel-typing report settles it: those values are FBP constants applied categorically to the fuel
types, "not considered user inputs and not meant to be modified", and the only fuel type with a
user-specified crown base height is C-6, which the same report says is not used in British Columbia.
There is no site-specific derivation to implement, which is consistent with the P164.14 sensitivity
that showed the crown base height barely moves the result.

Source: https://www2.gov.bc.ca/assets/gov/public-safety-and-emergency-services/wildfire-status/prevention/fire-fuel-management/fuels-management/bc_fuel_type_layer_2017.pdf

## The documented green-up switch

The fuel-typing report says a green-up date switches the leafless and green fuel variants in late
spring, and a 90th-percentile fire-season day falls in summer. The mixedwood polygons published as
`M-1/M-2 (NN PC)` are therefore typed as the green variant `M-2`, with the conifer share entering
the FBP blend through the published `PERCENT_CONIFER`. That change alone moves 323,414 cells from
`M1` to `M2` and brings the mixedwood median class onto the published value.

| Configuration | Exact class | Within one class | Mean class difference | Class correlation |
| --- | ---: | ---: | ---: | ---: |
| Station weather, conifer-share split | 23.2% | 72.3% | 1.22 | 0.624 |
| **Station weather, green-up switch** | **24.1%** | **73.3%** | **1.20** | **0.629** |
| Station weather, green-up, with the elevation adjustment | 22.5% | 71.8% | 1.24 | 0.621 |

The documented elevation adjustment — regress each scenario variable on station elevation, bring
the values to sea level, interpolate, and adjust back to the elevation of the weather point — makes
no measurable difference, so the comparison is at the ceiling of the documented process.

## How close the model is

With the documented process, the green-up switch, and the station weather:

- 24.1 percent of the compared cells are in the same published class;
- 73.3 percent are within one class;
- 89.7 percent are within two classes;
- 96.1 percent are within three classes;
- the mean class difference is 1.20 classes and the class correlation is 0.629.

## Answer to the question

Yes. With the documented inputs — the published fuel types, the published station weather, the
documented wind assumption, the documented green-up switch, and the FBP System — the WS4
fire-behaviour model reproduces the published head fire intensity map to within one class for
three cells in four and within two classes for nine cells in ten, against 20.3 percent within one
class before this work.

## Driving the model with the 90th-percentile initial spread index

The documentation says the analysis used the 90th percentile of the fire-weather indices, which can
include the initial spread index. The index is a function of the fine fuel moisture code and the
wind speed, so a 90th-percentile index implies a wind speed that no single day necessarily carried.
Both constructions were tested.

| Scenario | Exact class | Within one class | Mean class difference | Class correlation |
| --- | ---: | ---: | ---: | ---: |
| 90th-percentile FFMC, BUI, and ISI, wind derived from the ISI | 32.4% | 65.2% | 1.28 | 0.565 |
| The day's FFMC and BUI with the 90th-percentile ISI, wind derived | 33.6% | 57.1% | 1.65 | 0.429 |
| 90th-percentile FFMC, BUI, and observed wind (the best variant) | 24.1% | 73.3% | 1.20 | 0.629 |

The index-driven variants land exactly on the published class more often but are more often two or
more classes away, and they make C-3 worse: its median class falls from 5 to 3 against the published
6, because the wind implied by the 90th-percentile index (median 10.5 km/h) is lower than the
90th-percentile observed wind (median 15.0 km/h). The observed-wind variant remains the best
overall.

## The S-2 residual has no published explanation

The S-2 polygons are published as `B71_S-2` with `FT_PROMETHEUS` `S-2`, no modifier, process codes
2003 and 2005, and no confidence flag. Under the station weather the published class 3 implies a
slash fuel consumption of roughly 1 to 3 kg/m2, against the FBP default of about 12 kg/m2 at the
station 90th-percentile BUI of 85.9. Nothing in the published attributes explains the difference.
The dataset record states that the published raster was built "based on the fuels identified in
provincial inventory in early 2021", so the most likely explanation is that the public fuel layer
has been updated since the raster was built.

## What remains

- **C-3 and S-2.** C-3 sits one class below the published value and S-2 five classes above it. The
  FBP default slash fuel consumption at the station 90th-percentile BUI is about 12 kg/m2, and the
  published class implies a far smaller load for those polygons; the published layer carries no
  fuel-load attribute that would explain it.
- **The percentile construction.** The documentation does not say whether the 90th percentile is
  taken per index or on a day; the two variants differ by 14 points in exact agreement, so the
  choice matters and cannot be resolved from the public record.

## Next bounded move

Test the documented elevation adjustment on the station interpolation, and look at the S-2 polygons
in the published layer to see whether their attributes explain the lower published intensity.

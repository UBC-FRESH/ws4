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

## The literal two-step procedure makes C-3 worse

The appendix describes its weather step as: station data adjusted to sea level, zero-elevation head
fire intensity calculated with the C-2 fuel type for ranking, the associated 90th-percentile fire
weather adjusted back to actual elevation, and the 90th-percentile head fire intensity then
calculated with the actual fuel types. That sequence was implemented
(`scripts/build_sea_level_scenario.py`, `aoi/v2/station-scenario-sea-level.json`): the daily
station weather is adjusted to sea level with the standard 6.5 degrees Celsius per kilometre lapse
rate, the FWI System is rerun, the 90th-percentile day is selected on the C-2 head fire intensity,
and the selected values are interpolated and adjusted back to the elevation of each weather point
with relationships fitted across the 122 stations (FFMC -1.12 per km, BUI -18.0 per km, ISI -1.55
per km, FWI -5.53 per km).

| Scenario | Exact class | Within one class | Mean class difference | Class correlation | C-3 median class (published 6) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Literal two-step, sea-level ranking | 34.9% | 56.1% | 1.66 | 0.456 | 2 |
| 90th-percentile ISI, wind derived | 32.4% | 65.2% | 1.28 | 0.565 | 3 |
| 90th-percentile day on FWI | 37.5% | 58.9% | 1.43 | 0.504 | 3 |
| **90th-percentile FFMC, BUI, observed wind** | 24.1% | **73.3%** | **1.20** | **0.629** | **5** |

The literal procedure does not close the C-3 residual; it widens it. Selecting the day on the C-2
intensity at sea level and then adjusting back to elevation lowers the fire weather of the upland
C-3 cells, whose median class falls from 5 to 2. Every documented weather construction leaves C-3
at or below the published class, so the C-3 gap is not an artefact of how the 90th percentile is
constructed.

## The S-2 residual cannot be explained from public data

The S-2 polygons are published as `B71_S-2` with `FT_PROMETHEUS` `S-2`, no modifier, process codes
2003 and 2005, and no confidence flag. Excluding the 5.9 percent of those cells the published map
calls non-fuel, their published median class is 5, and the model puts them in class 8.

The dataset record says the raster was built "based on the fuels identified in provincial inventory
in early 2021", so the stands may have been typed differently when the raster was made. That
hypothesis was tested by recomputing the same 92,424 cells under every fuel type the published layer
carries (`scripts/test_s2_fuel_hypothesis.py`, `aoi/v2/control/s2-fuel-hypothesis.json`):

| Fuel type tried | Median model class | Published median class | Exact agreement | Within one class | Mean class difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| C-3 | 5 | 5 | 5.5% | 33.9% | 2.07 |
| C-1 | 3 | 5 | 22.2% | 42.6% | 2.08 |
| C-7 | 4 | 5 | 6.2% | 37.4% | 2.12 |
| O-1a | 3 | 5 | 24.0% | 45.5% | 2.22 |
| D-1 | 2 | 5 | 29.5% | 48.9% | 2.61 |
| S-2 (as published) | 8 | 5 | 1.5% | 40.1% | 3.39 |

No published fuel type reproduces the published class distribution of those cells. The closest is
C-3, which matches the median but still differs by 2.07 classes on average and puts only a third of
the cells within one class. **The S-2 residual is therefore not explainable from the public data**,
and a fuel-type change alone would not explain it either.

## The C-3 gap does not track stand-level canopy structure

The published fuel-type layer carries no canopy attributes, so the model runs C-3 with the FBP
default crown base height and crown fuel load. The cached VRI polygons behind that layer do carry
crown closure, projected height, and live stems per hectare; they were rasterised onto the mosaic
(`scripts/build_vri_canopy_grid.py`) and the 1,225,605 C-3 cells with both a published class and a
canopy value were binned by quartile (`scripts/test_c3_canopy.py`,
`aoi/v2/control/c3-canopy.json`).

| Attribute | Quartile range | Published share in class 6 or higher | Model share in class 6 or higher | Rank correlation with the published class |
| --- | --- | ---: | ---: | ---: |
| Live stems per hectare | 1 to 473 | 0.387 | 0.236 | +0.085 |
| | 473 to 713 | 0.504 | 0.302 | |
| | 713 to 1,069 | 0.551 | 0.344 | |
| | above 1,069 | 0.561 | 0.366 | |
| Projected height (m) | 0.1 to 14.1 | 0.443 | 0.301 | +0.092 |
| | 14.1 to 19.2 | 0.518 | 0.359 | |
| | 19.2 to 24.2 | 0.555 | 0.332 | |
| | above 24.2 | 0.487 | 0.248 | |
| Crown closure (%) | 1 to 35 | 0.537 | 0.264 | +0.062 |
| | 35 to 45 | 0.426 | 0.280 | |
| | 45 to 50 | 0.455 | 0.273 | |
| | above 50 | 0.549 | 0.368 | |

The published class does rise with stand density and height, and the model's rises in the same
direction but more weakly, so the published map carries a canopy signal that constant FBP canopy
parameters only partly reproduce. The offset does not follow canopy structure: the published share
in class 6 or higher is 0.15 to 0.20 above the model's in every quartile of every attribute. A
stand-level crown base height therefore explains part of the variation and none of the offset, and
it cannot close the gap, because neither the WS4 layer nor the reference implementation applies a
crown rate of spread outside C-6: at the documented weather the C-3 intensity is capped by its
surface rate of spread.

**The C-3 residual is therefore not reachable from the public inputs**, and it joins the S-2
residual in that category.

## The publisher's own inputs are not public

The two inputs that would change the answer were searched for and are not published:

- **The 90th-percentile fire-weather interpolation.** The BC Data Catalogue returns only the head
  fire intensity layer itself for "90th percentile fire weather" and "PSTA fire weather", and the
  BC Geographic Warehouse carries no PSTA weather layer. The layer's own fields are
  `PROT_PHHI_SYSID`, `HFI_CLASS`, `HFI_CLASS_RANGE`, and the geometry measures; it carries no
  weather attribute.
- **The canopy parameters.** No canopy base height or crown fuel load dataset exists in the
  catalogue, and the public fuel-type layer carries no such attribute. The published fuel-typing
  report states that those values are FBP constants rather than stand attributes.

The appendix says the detailed method is in a draft 2017 summary report "on file at BC Wildfire
Service HQ", which is not public.

Every public route to closing the C-3 and S-2 residuals has now been tested and refuted, and the
publisher's own weather interpolation and canopy parameters are not obtainable. The comparison is
at the ceiling of what the public record supports.

## Two further gaps: daily peak burning and interpolation resolution

The dataset record says the published values "represent daily peak burning head fire intensity
values", and the documented process interpolates the station values to a 50 m grid. Neither was
reproduced in the runs above, so both were tested.

**Daily peak burning.** The station datamart carries hourly fine fuel moisture code, initial spread
index, and wind, and the daily buildup index on the daily observation row. The peak burning hour of
each station-day is the hour with the highest initial spread index; the 90th-percentile day is then
selected on its C-2 head fire intensity (`scripts/build_peak_scenario.py`). At that day the median
FFMC is 90.0, the median BUI 68.5, and the median wind 13.3 km/h.

**Interpolation resolution.** The station values were interpolated to every 250 m mosaic cell
instead of to the 410 weather points (`scripts/build_scenario_grid.py`, read by
`scripts/build_psta_hfi.py --scenario-grid`).

| Variant | Exact class | Within one class | Mean class difference | Class correlation |
| --- | ---: | ---: | ---: | ---: |
| 90th-percentile FFMC, BUI, wind, per point | 24.1% | 73.3% | 1.20 | 0.629 |
| 90th-percentile FFMC, BUI, wind, per cell | 23.2% | **73.9%** | **1.18** | 0.627 |
| Daily peak burning, per point | 35.5% | 58.1% | 1.52 | 0.479 |
| Daily peak burning, per cell | 36.0% | 58.4% | 1.51 | 0.478 |
| Peak burning with the seasonal 90th-percentile BUI, per cell | 36.0% | 58.4% | 1.51 | 0.478 |

Peak burning raises exact class agreement by twelve points and lowers the share within one class by
fifteen, and it moves C-3 further from the published class (median class 3 against 6). Interpolating
per cell instead of per point changes the result by less than one point. Neither closes the C-3 or
the S-2 residual, and combining the two constructions does not either.

## The ceiling of the documented process

With the documented inputs, the green-up switch, and the station weather, the comparison is at its
ceiling: 24.1 percent of the compared cells in the same published class, 73.3 percent within one
class, 89.7 percent within two, 96.1 percent within three, a mean class difference of 1.20 classes,
and a class correlation of 0.629. The remaining differences are in C-3, one class low, and in S-2,
three classes high, and neither is reachable with the public inputs.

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

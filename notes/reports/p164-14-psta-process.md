# P164.14 Replicate the documented PSTA head fire intensity process

Phase identifier: P164
Task: P164.14
Status: complete
Parent issue: #977
Task issue: #1454
Date: 2026-12-14
Related: `notes/reports/p164-13-psta-consistency.md`; `notes/reports/p164-11-era5-land-weather.md`

## Operating rule for this task

Every action traces to a written instruction: the maintainer instruction in the session that asked
for the model to reproduce the published head fire intensity map, issue #1454, or this note. The
full rule is `notes/working-rules.md`.

## Question

P164.13 found the model's per-cell head fire intensity three to four classes below the published
BC Wildfire Service map. That comparison used the VRI-derived fuel typing, a marginal percentile
weather scenario, and the scenario's mean wind direction. The published layer documents its own
process. What does the model give when it is run the documented way, and what is left over?

## The documented process

The BC Data Catalogue record for the layer and the 2017 PSTA update report describe it:

- **Fuel.** The provincial fuel type layer. The published polygons carry the FBP fuel type, the
  conifer share, and the dead-fir share.
- **Weather.** The 90th-percentile fire weather of an average fire season, interpolated from
  active and archived weather stations, adjusted to sea level and then to actual elevation.
- **Wind and slope.** The wind is assumed to blow uphill, the documented worst case.
- **Fire behaviour.** The Canadian FBP System, with crown fire, which the report says varies with
  slope, canopy base height, canopy fuel load, and surface fuel loading.
- **Classes.** Ten classes by kW/m, with water, non-fuel, and the private-land masks as their own
  classes.

Sources: https://catalogue.data.gov.bc.ca/dataset/b756c2ac-e753-4771-bbb8-48c7f73d564a and the
2017 PSTA update report at
https://www2.gov.bc.ca/assets/gov/public-safety-and-emergency-services/wildfire-status/prevention/fire-fuel-management/fuels-management/provincial_strategic_threat_analysis_2017_update.pdf.

## What was built

- `scripts/fetch_fuel_types.py` fetches the published fuel-type polygons for all 410 AOI tiles:
  2,876,948 polygons, 7.3 GB cached, with the provenance in
  `manifests/bcws-fuel-types-provenance.json`.
- `scripts/build_bcws_fuel_grid.py` rasterises them onto the mosaic grid: 4,702,805 cells with a
  fuel type, no unmapped published name. `D-2` and `D-1/D-2` map to `D1` because the WS4 FBP table
  has no `D2`, and the published mixedwood labels `M-1/M-2 (NN PC)` map to `M1` below 50 percent
  conifer and `M2` otherwise.
- `scripts/build_psta_hfi.py` computes head fire intensity per cell with the WS4 FBP functions
  under the documented assumptions, with switches for the wind multiplier and the crown base
  height scale.
- `scripts/build_psta_classes.py` caches the published class raster, so each comparison takes
  seconds instead of minutes.

## The model reproduces the reference implementation

Before blaming the model, the WS4 FBP was compared with `cffdrs` 1.9.2 at FFMC 89, BUI 42, wind
11.7 km/h, 95 percent conifer, flat ground. Every quantity agrees:

| Fuel | ISI | Surface fuel consumption | Rate of spread | Head fire intensity | Crown fraction burned |
| --- | ---: | ---: | ---: | ---: | ---: |
| C1 | 6.692 / 6.692 | 1.370 / 1.370 | 0.781 / 0.781 | 321.0 / 321.0 | 0.000 / 0.000 |
| C2 | 6.692 / 6.692 | 1.915 / 1.915 | 6.780 / 6.780 | 5,041.9 / 5,041.9 | 0.704 / 0.704 |
| C3 | 6.692 / 6.692 | 1.048 / 1.048 | 1.673 / 1.673 | 526.0 / 526.0 | 0.000 / 0.000 |
| C4 | 6.692 / 6.692 | 1.048 / 1.048 | 7.503 / 7.503 | 3,807.3 / 3,807.3 | 0.536 / 0.536 |
| C7 | 6.692 / 6.692 | 2.578 / 2.578 | 1.365 / 1.365 | 1,055.5 / 1,055.5 | 0.000 / 0.000 |
| D1 | 6.692 / 6.692 | 0.805 / 0.805 | 1.401 / 1.401 | 338.2 / 338.2 | 0.000 / 0.000 |
| M2 | 6.692 / 6.692 | 1.860 / 1.860 | 7.156 / 7.156 | 4,775.7 / 4,775.7 | 0.480 / 0.480 |
| S2 | 6.692 / 6.692 | 9.725 / 9.725 | 3.474 / 3.474 | 10,136.1 / 10,136.1 | 0.000 / 0.000 |
| O1A | 6.692 / 6.692 | 0.350 / 0.350 | 10.930 / 10.930 | 1,147.6 / 1,147.6 | 0.000 / 0.000 |

Each cell is WS4 over `cffdrs`. The two implementations also agree that a crown rate of spread is
applied only to C-6, and they use the same default crown base height and crown fuel load by fuel
type. The fire-behaviour model is not the source of the gap.

## Agreement with the published map

| Configuration | Exact class agreement | Within one class | Mean class difference | Class correlation |
| --- | ---: | ---: | ---: | ---: |
| P164.13: VRI fuels, POWER weather, mean wind direction | 11.2% | 20.3% | 3.13 | 0.245 |
| Documented process, ERA5-Land weather | 26.7% | 48.6% | 2.05 | 0.367 |
| Documented process, wind x2.0, crown base height x0.25 | 21.5% | 54.7% | 1.68 | 0.442 |
| Documented process, wind x3.0, crown base height x0.1 | 10.7% | 35.2% | 2.07 | 0.500 |

The comparison uses 4,451,146 cells with both a model value and a published class. The percentile
construction matters: taking the 90th percentile of each variable separately agrees better than
taking the single day whose FWI sits at the 90th percentile (26.7 against 16.8 percent exact).
Carrying the drought code over between years changes the agreement by less than one point.

## What is left over, by fuel type

Medians over the cells of each published fuel type, documented process at wind x1.0:

| Fuel | Cells | Model median class | Published median class | Model median intensity (kW/m) |
| --- | ---: | ---: | ---: | ---: |
| C-3 | 1,412,192 | 1 | 6 | 587 |
| O-1a | 752,077 | 2 | 2 | 1,425 |
| C-2 | 673,974 | 5 | 6 | 9,399 |
| D-1 | 498,402 | 1 | 1 | 659 |
| C-7 | 331,079 | 2 | 3 | 1,021 |
| M-1 | 304,291 | 3 | 4 | 3,380 |
| M-2 | 221,897 | 5 | 5 | 6,389 |
| S-2 | 92,424 | 7 | 3 | 21,253 |

The gap is fuel-specific. C-3 is far too low and S-2 is far too high, and the two cannot be fixed
by one scale: at wind x3.0 the C-3 median class reaches the published value of 6, but C-2 moves to
class 8, M-2 to class 8, and S-2 to class 9.

The C-3 shortfall is a weather effect, not a model effect. With the FBP defaults, C-3 needs a
surface rate of spread near 15 m/min to reach the published class, which needs an initial spread
index near 20. The ERA5-Land 90th-percentile day in this AOI has a median wind of 7.7 km/h and an
initial spread index near 6.7, which gives 1.67 m/min and 526 kW/m — the same value `cffdrs`
returns. Lowering the crown base height does not help, because neither implementation applies a
crown rate of spread outside C-6.

## What is missing

- **BCWS's station-interpolated 90th-percentile weather.** The archive substitutes ERA5-Land grid
  weather, whose 13:00 wind is an area average and is lower than a station anemometer on a fire
  day. The wind is the dominant lever in the sensitivity above. **Resolved in P164.15**
  (`notes/reports/p164-15-station-weather.md`): the station records are public, and with them 72.3
  percent of the compared cells fall within one class of the published map.
- **Site-specific crown base height and crown fuel load.** The published fuel layer does not carry
  them, so the FBP defaults are used. **Settled by the public fuel-typing report**, which states
  that those values are FBP constants applied categorically to the fuel types, "not considered user
  inputs and not meant to be modified", and that the only fuel type with a user-specified crown base
  height is C-6, which is not used in British Columbia.

## Answer to the question

The model can be run the documented way, and it then tracks the published map: the class
correlation rises from 0.245 to 0.367, half the cells fall within one class, and the mean class
difference falls from 3.13 to 2.05. It does not yet reproduce the published values. The remaining
difference is in the inputs the archive does not have — the station-interpolated weather above all
— and it is not uniform across fuel types, which means a single fire-weather scenario on the
published fuel layer does not reproduce the published map either.

## Next bounded move

Build the 90th-percentile fire weather from the public BC Wildfire Service station records instead
of the ERA5-Land grid, interpolate it to the mosaic, and rerun this comparison. That is the
documented input and the dominant lever. The fuel-specific residual is a separate question and
should not be fitted away with a wind multiplier.

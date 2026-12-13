# P164.12 Effective-resolution table and resolution sensitivity

Phase identifier: P164
Task: P164.12
Status: complete
Parent issue: #977
Task issue: #1450
Date: 2026-12-13
Related: `notes/reports/p164-9-aoi-artifact-control.md`; `notes/reports/p164-10-canfg-gapfill.md`

## Operating rule for this task

Every action traces to a written instruction: the maintainer instruction in the session that asked
for the planning update and its implementation, issue #1450, or this note. The full rule is
`notes/working-rules.md`.

## Question

The model runs on one 250 m grid with weather from a 30 km product and vegetation polygons at
variable scale, and no resolution sensitivity had been run. The Kamloops Fire Centre work measured
that coarsening its analysis grid from 100 m to 200 m changed crown-fire classification by an order
of magnitude in two zones. What does the grid resolution change here?

## Effective-resolution table

Measured from the archived inputs by `scripts/build_effective_resolution_table.py`
(`aoi/v2/control/effective-resolution.json`).

| Input | Source | Native | Effective in the model |
| --- | --- | --- | --- |
| Analysis grid | — | 250 m | 3,240 by 2,400 cells, 6.25 ha per cell, 30 km storage tiles |
| Vegetation and fuel type | VRI composite rank 1 polygons | vector | median polygon 7.3 ha (equivalent side 270 m); 44.9 percent of polygons are smaller than one cell |
| Fire weather | NASA POWER (MERRA-2), quantile-mapped | 0.5 by 0.625 degrees | 410 points, spacing 30.0 km |
| Elevation | SRTM 1 arc-second, 34 tiles | about 30 m | 250 m cells; slope and aspect from the 250 m gradient |
| National fuel grid (P164.10) | Canadian Forest FBP fuel grid | 250 m | 250 m after nearest-neighbour reprojection |
| Forest tenure roads | BC Geographic Warehouse | vector lines | 103,643 segments; distance from the ignition point |
| Suppression context | BC Geographic Warehouse | vector polygons | 1,775 interface buffers, 282 risk classes, 101 fuel treatments; distance from the ignition point |
| Fire record | BC Wildfire Service | polygons and points | 863 perimeters and 283 incidents; recorded area from the polygon |

The vegetation sample is 244,155 polygons from 41 of the 410 cached tiles, one tile in ten. The
polygon area distribution is wide: the 10th percentile is 1.3 ha (114 m) and the 90th is 33.8 ha
(581 m).

The outputs carry the same resolution: a modelled fire cannot be smaller than one cell, so the
floor is 6.25 ha, the growth window is 150 km either side of the ignition, the duration cap is 30
days, and the burn period is 10 hours a day.

## Sensitivity run

`scripts/build_coarse_mosaic.py` aggregates the 250 m mosaic to 500 m, and
`scripts/build_replay_coarse.py` replays the same ignitions, dates, window, and rain rules on it.
`scripts/test_resolution_sensitivity.py` compares the two
(`aoi/v2/control/resolution-sensitivity.json`).

The aggregation rules decide the result, so they are stated: a coarse cell is burnable, water, wet,
or inside the AOI when at least half of its fine cells are; the fuel type is the modal code among
the burnable fine cells; crown closure and conifer share are the mean over the burnable fine cells;
elevation and slope are the block mean and aspect is the circular mean.

The majority rule raises the burnable area from 17,217,825 ha to 18,332,925 ha, 6.5 percent, because
a block that is half burnable counts as burnable.

| Quantity | 250 m | 500 m |
| --- | ---: | ---: |
| Ignitions placed | 251 of 341 | 248 of 341 |
| Median modelled size, all placed fires (ha) | 1,406.3 | 1,000.0 |
| Median ratio modelled over recorded | 7.70 | 7.20 |
| Log-size correlation with the record | 0.012 | -0.002 |
| Share at the raster floor | 20.4% (6.25 ha) | 30.4% (25 ha) |

On the 247 fires both grids place, the median modelled size falls from 1,418.8 ha to 1,000.0 ha,
the median per-fire ratio of coarse to fine is 1.162, the coarse model is larger in 70.9 percent of
the fires, and the two modelled sizes correlate at 0.859. No fire touched the window border on
either grid, so neither sample is censored.

## What changes and what does not

- **The size level changes.** Coarsening to 500 m lowers the median modelled fire by 29 percent and
  moves 10 percent of the sample onto the raster floor, because the floor itself quadruples.
- **The conclusions do not change.** The pooled over-production stays at about seven times the
  record on both grids, and the per-fire correlation with the record stays at zero on both grids
  (0.012 and -0.002).
- **The paired ordering is stable.** A fire that is large on one grid is large on the other, with a
  correlation of 0.859.

The replay's qualitative result is therefore not an artifact of the 250 m grid. Its magnitude is
resolution-sensitive at the 30 percent level, which is a stated limit on any size comparison, not a
reason to prefer one grid.

## Limits

- One second resolution was tested, 500 m. The Kamloops result that motivated this task compares
  100 m with 200 m; the ratio here is the same factor of two.
- The aggregation is a block rule on the existing mosaic, not a re-rasterisation of the source
  polygons, so the 500 m result inherits the 250 m fuel typing.
- The weather grid is 30 km on both grids, so this run does not test the weather resolution.
- The published potential sample and the manuscript are unchanged.

## Next bounded move

The table shows that the weather input is the coarsest input by two orders of magnitude, and that
44.9 percent of the vegetation polygons are smaller than a cell. Two candidates follow, and neither
is started without a maintainer instruction:

- a finer-grid run at 125 m, which would test the other direction and cost four times the cells;
- a weather-resolution test, which the P164.11 ERA5-Land task addresses at about 9 km.

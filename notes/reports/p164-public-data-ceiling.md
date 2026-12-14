# P164 checkpoint: the best result obtainable with public data and information

Phase identifier: P164
Date: 2026-12-14
Status: checkpoint
Parent issue: #977
Task issues: #1448, #1449, #1450, #1451, #1454, #1456
Archive: `UBC-FRESH/fresh_ws4_fire_regime_repro` at `66a6b18`
Manuscript: `UBC-FRESH/fresh_ws4_fire_regime_manuscript` at `01d1ddf`

## The checkpoint in one paragraph

With everything the public record provides — the published BC Wildfire Service fuel-type layer, the
public station records, the documented process of the published head fire intensity map, and a fire
behaviour layer that reproduces the reference Canadian implementation exactly — the WS4 model
reproduces the published map's pattern and not its values. The best construction puts 76.4 percent
of the 3,994,152 comparable cells within one published class, with a mean class difference of 1.15
classes and a class correlation of 0.626. Two fuel types carry the residual. Neither is reachable
with public data, and — after the literature review — neither is resolvable by this comparison at
all: the C-3 residual is smaller than the fire behaviour system's own published field error and
smaller than the disagreement between the two public fuel layers. This is the ceiling of the
documented process on public inputs, and it is the state this note records.

## The number

| Measure | Best construction (per-cell station weather, slope ignored) |
| --- | ---: |
| Same published class | 25.6% |
| Within one class | 76.4% |
| Within two classes | 89.4% |
| Mean class difference | 1.15 |
| Class correlation | 0.626 |

The publisher's own limitation list states that the 90th-percentile head fire intensity excludes
slope influences and higher-than-average wind speed. Implementing that raises the agreement from
73.3 to 76.4 percent within one class. Every figure here is the archive artifact's own value; an
earlier version of this note quoted 25.8 percent, 76.8 percent, 1.14 classes and 3,970,927 cells
from an ad-hoc recomputation that excluded cells the published map marks as non-fuel. See
`notes/reviews/fire-behaviour-literature-review.md`.

The best exact-class agreement over all constructions tested is 37.5 percent, from the day whose
FWI sits at the 90th percentile, at the cost of within-one-class agreement.

## Everything that was tried

| Construction | Exact | Within one | Mean difference | Correlation |
| --- | ---: | ---: | ---: | ---: |
| 90th-percentile FFMC, BUI, wind — per point | 24.1% | 73.3% | 1.20 | 0.629 |
| 90th-percentile FFMC, BUI, wind — per cell | 23.2% | 73.9% | 1.18 | 0.627 |
| Slope ignored — per point | 26.8% | 75.1% | 1.16 | 0.626 |
| **Slope ignored — per cell** | **25.6%** | **76.4%** | **1.15** | 0.626 |
| Day at the 90th-percentile FWI | 37.5% | 58.9% | 1.43 | 0.504 |
| 90th-percentile ISI with derived wind | 32.4% | 65.2% | 1.28 | 0.565 |
| Literal two-step: sea-level C-2 ranking, adjust back | 34.9% | 56.1% | 1.66 | 0.456 |
| Daily peak burning — per point | 35.5% | 58.1% | 1.52 | 0.479 |
| Daily peak burning — per cell | 36.0% | 58.4% | 1.51 | 0.478 |
| Peak burning with the seasonal 90th-percentile BUI | 36.0% | 58.4% | 1.51 | 0.478 |
| Elevation adjustment on the interpolated codes | 22.5% | 71.8% | 1.24 | 0.621 |
| ERA5-Land grid instead of the stations | 26.7% | 48.6% | 2.05 | 0.367 |
| Original comparison: VRI fuels, corrected POWER weather | 11.2% | 20.3% | 3.13 | 0.245 |

Also tested and reported in the task notes: the documented green-up switch (mixedwood polygons typed
as the green variant), the cross-check of the WS4 fire behaviour layer against `cffdrs` 1.9.2
(exact agreement on nine fuel types), the S-2 cells recomputed under every published fuel type, and
the C-3 cells binned by canopy closure, projected height, and live stems per hectare. The literature
review added one more: a paired fuel-type swap on the 661,770 cells the two public fuel layers
disagree about, reported in `aoi/v2/control/c3-fuel-swap.json`.

## What is not reachable with public data

- **C-3, one class low.** Invariant to every weather construction above and to stand-level canopy
  structure: the published share in class 6 or higher is 0.15 to 0.20 above the model's in every
  canopy quartile. A stand-level crown base height explains part of the variation and none of the
  offset, and it cannot close the gap because neither the WS4 layer nor the reference implementation
  applies a crown rate of spread outside C-6. The literature review added two bounds that put this
  residual inside published uncertainty: FBP's measured field error in C-3 is 1.5 to 4.6 published
  class widths at this study's median intensity (Liu et al. 2026), against a mean absolute
  difference of 1.15 classes here, and retyping the cells the two
  public fuel layers disagree about moves them by 2.09 classes
  (`aoi/v2/control/c3-fuel-swap.json`). Neither bound identifies the cause.
- **S-2, three classes high.** Recomputing those cells under every published fuel type reproduces
  none of them; the closest is C-3, which matches the median but still differs by 2.07 classes. The
  fuel-swap audit cannot reach it either, because the VRI-plus-CanFG mosaic has no S-2 code, and
  the 2026 field evaluation studied C-2 and C-3.
- **The publisher's own inputs.** The 90th-percentile weather interpolation is not published, the
  layer carries no weather attribute, no canopy base height or crown fuel load dataset exists, and
  the detailed method is in a draft 2017 report held at BC Wildfire Service headquarters. The
  fuel-typing report also records that BCWS sections use internal fuel types that are not
  documented, naming a "modified C-3".

## What the archive and the manuscript now are

- **Archive.** The canonical weather grid is ERA5-Land at 13:00 local for 1950--2024 with a
  full-season spin-up; the corrected POWER grid and the POWER-based artifacts are preserved under
  `aoi/v2/weather-power/` and `aoi/v2/power-based/`. The leave-one-unit-out calibration, the
  decomposition, and every replay-based test were rerun on the new basis.
- **Manuscript.** Every reported value comes from the migrated archive, the period-matched control
  is removed because the weather record now spans the fire record, and the head fire intensity
  comparison is reported with its residuals. The submission check passes; the manuscript is not
  submitted.

## What would change the answer

A data request to the BC Wildfire Service for the 90th-percentile weather interpolation and the
canopy parameters used in the published raster. That is the only route that can identify the cause
of the C-3 and S-2 residuals, and it is an external request that needs maintainer approval. Without
it, the honest statement is the one the literature review supports: the residuals are smaller than
the fire behaviour system's own measured field error and smaller than the disagreement between the
two public fuel layers, so the comparison cannot resolve them.

## Roadmap review

Every fire phase was reviewed against this migration. The inputs this phase replaced were the
five-TSA AOI weather grid, the AOI fuel typing, and the AOI burnable mask.

| Phases | Inputs they run on | Adjustment |
| --- | --- | --- |
| 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178 | CFSDS event fixtures: FireSTARR Fuel 2023 fuel, Open-Meteo hourly reanalysis weather, fixture burnable masks | None. They do not use the superseded inputs; their conclusions stand |
| 180 to 190 | TSA24 estate, succession, LANDIS, optimizer | None |
| 164.8, 164.9, and the manuscript | The five-TSA AOI pipeline | Migrated and rerun |

An earlier version of this note carried supersession notes on Phases 170, 172, and 176. Those were
wrong: those phases run on the event fixtures, not on the AOI weather grid, the VRI-derived fuel
typing, or the AOI burnable mask. The notes were removed and replaced with the review above.

## Proposed next steps

1. **Decide the deliverable.** Either accept this checkpoint as the result and submit the manuscript
   as it stands, or hold the submission until the data request returns. Both are maintainer
   decisions; the manuscript is not submitted and no submission action has been taken.
2. **Open the data request** to the BC Wildfire Service for the weather interpolation, the canopy
   parameters, and the fuel layer vintage used in the raster.
3. **Keep the containment question as the next modelling requirement.** The replay still shows that
   the modelled size of a real ignition carries no information about its recorded size, and the
   public incident record carries no response time or suppression capacity.

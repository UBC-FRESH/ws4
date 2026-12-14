# Fire behaviour modelling literature review and contribution re-evaluation

Date: 2026-12-14
Phase: P164
Status: review
Related: `notes/reports/p164-public-data-ceiling.md`; `notes/reports/p164-14-psta-process.md`;
`notes/reports/p164-15-station-weather.md`

## Purpose

The paper claims four contributions. A contribution is relative to the state of the art, so this
review maps the literature the paper sits in, checks whether the gaps it targets are open, and
states how far each contribution actually fills them. It also records what the review changed in the
work itself.

## State of the art

### Calibration of landscape fire simulations

The established practice is coarse-grained: parameters are adjusted until simulated fire-size
distributions, burned area, or the slope of a log-log size plot agree with the historical record
(Finney et al. 2011; reviewed in the 2019 *International Journal of Wildland Fire* review of
burn-probability modelling, which states that "there is no standard recipe for BP model
calibration" and that validation "can be challenging, if not impossible in some cases").

That practice has been criticised and improved. PiRPLO (2025, *Stochastic Environmental Research and
Risk Assessment*) introduces a loss function derived from Poisson-process deviance over the joint
distribution of ignition location and fire size, and it:

- calibrates fire duration "implicitly via a parametric hazard function that represents containment
  effectiveness";
- builds its historical calibration set by simulating fires "near the ignition space-time
  coordinates of each historical fire";
- uses leave-one-year-out and leave-one-out cross-validation, and reports the out-of-sample loss;
- states that coarse-grained metrics "are uninformative about the small-scale patterns", so a
  calibration can look right and behave pathologically.

The FSim Greece application (2025) calibrates per pyrome by comparing simulated and historical fire
size distributions, adjusting a rate-of-spread factor and a **suppression factor that varies by
region**.

### Validation of fire simulation

- Burn-probability benchmarking against subsequent fire activity is now published for FSim in
  California (2025, *Scientific Reports*) and for the conterminous United States (2025, *IJWF*),
  the latter noting that few studies compare burn-probability maps with real fires.
- Historical-fire reconstruction is an established validation method: the Australis work (2015,
  *IJWF*) validates a simulator against independently reconstructed intermediate perimeters with
  Cohen's kappa and runs sensitivity analyses on every input. That is more rigorous than comparing
  final sizes.
- LANDIS-II benchmark calibration and validation procedures (Furniss et al. 2022, *Ecological
  Modelling*) formalise fire-size and severity-patch validation.
- Model tuning can hide compensating errors, and using the validation set to inform tuning weakens
  the validation (SPITFIRE, 2025, *Geoscientific Model Development*).

### Containment and suppression

- FSim models containment with a duration model (Finney et al. 2009) and a generalised containment
  algorithm (2025, *Ecological Modelling*) fitted to ICS-209 daily containment records, with a
  suppression factor that differs by region. The duration model found **fire size not
  statistically significant**; duration, quiescent-weather opportunities and fuel type carried the
  signal.
- Initial-attack success is modelled statistically from response time, terrain difficulty and fire
  behaviour (Ontario 2024; a California initial-attack index, 2025). Response time and its
  interaction with terrain difficulty are influential.
- A 2023 conceptual paper proposes four suppression categories, including fires that are
  self-contained by weather or fuels regardless of resources.

### Fuel typing

Baron et al. (2024, *Fire Ecology*) assessed the provincial and national fuel maps against 76 field
plots in interior British Columbia:

- provincial map agreement **26%**, national map **17%**, decision tree alone 25%, forest inventory
  alone 29%, and provincial (50 m) against national (250 m) scaling agreement **26%**;
- **58% of plots had no suitable FBP fuel type**;
- the forest inventory under-predicts canopy cover by 9.4%, height by 3.6 m and live density by
  765 stems/ha;
- canopy base height and canopy bulk density are not in the inventory and "can be approximated using
  LiDAR, if calibrated to sufficiently dense field plot data".

### Fire weather

- ERA5-based fire danger **underestimates observed FWI by about 25%** for FWI above 5, because
  reanalysis oversmooths extremes (2025, *Scientific Reports*, 70 years of Swedish station data).
- The FWI needs noon observations; daily approximations overestimate trends by 5–10%, and the
  least-biased proxy when noon data are unavailable is the daily mean (2025, *npj Climate and
  Atmospheric Science*).
- Overwintering the Drought Code is recommended (Lawson and Armitage 2008; McElhinny et al. 2020;
  2023 *ESSD*), and running the full series without overwintering biases spring moisture.

### The published head fire intensity map

- The 2017 PSTA update lists as a limitation that the 90th-percentile head fire intensity "represents
  a near worst-case scenario that doesn't include slope influences and higher than average wind
  speed", and that weather stations are irregularly distributed and sit at lower elevations than
  the terrain they represent.
- The fuel vintage is stated as "early 2021" in the catalogue record and "early 2017" in the raster
  service description.
- A 2026 MGEM thesis compares BurnP3+ with PSTA across seven study areas in northeastern British
  Columbia and finds that fuel type, principally C-2, drives the higher threat ratings while slope,
  elevation and aspect have little effect.
- A 2026 *Ecological Informatics* paper evaluates four fire behaviour models against
  field-reconstructed head fire intensity in interior British Columbia lodgepole pine stands.

## Are the targeted gaps open?

| Gap the paper targets | Status in the literature |
| --- | --- |
| Pooled calibration metrics do not establish unit-level skill | **Partly open.** The critique of coarse-grained validation is established (2019 review; PiRPLO 2025). Cross-validation is now standard in the statistical-calibration literature, but it is usually over years rather than over management units. The paper's leave-one-*unit*-out test is a less common design, not a new idea. |
| The potential sample's start-day rule decides the answer | **Open as a diagnosis.** The paper's start-day control is a clean demonstration; the underlying point that sampling decides the simulated distribution is implicit in the calibration literature. |
| Containment information is the missing ingredient | **Open as a finding, not as a design.** Simulating near historical ignitions and fitting a duration hazard are established (PiRPLO; FSim). What the paper adds is the demonstration that the modelled size of a real ignition carries no information about its recorded size, and that the BC public record has no response time. |
| A reproducible, artifact-controlled regional compilation | **Open as engineering.** The artifact quantification is concrete and useful. The fuel-map disagreement it reports is confirmatory of Baron et al. (2024), whose 26% provincial-national scaling agreement matches the 27.6% this work measured. |
| An external check against the published head fire intensity map | **Partly open.** The Kamloops work did this for its own area, and a 2026 thesis compares PSTA with BurnP3+ in the same region as this study. The paper adds a five-TSA comparison with the residuals stated. |

## Re-evaluated contributions

| Contribution | Honest extent |
| --- | --- |
| 1. Reproducible regional compilation with artifact controls | **Solid, partly confirmatory.** The artifact controls and their quantified effects are a real contribution. The fuel-map disagreement confirms published work rather than discovering it. |
| 2. Artifact-controlled leave-one-unit-out calibration experiment | **A well-evidenced negative result, incremental in method.** The unit-level transfer test is less common than year-level cross-validation but is not a new idea. The result — held-out ratios 0.22 to 2.96, all five intervals excluding one — stands. |
| 3. Replay design that identifies containment as the missing ingredient | **The finding is the contribution, not the design.** The design exists in the literature and in operational systems. The finding that modelled potential size carries no information about recorded size is consistent with FSim's duration model, where fire size was not a significant predictor. The absence of response time in the BC public record is a concrete data gap, and the literature shows response time is a key predictor. |
| 4. Consistency check against the published head fire intensity map | **Moderate.** A new region, a documented process, and two stated residuals. It is a consistency check, not validation, and the map is itself modelled. |

## What the review changed in the work

The published layer's limitation list says the 90th-percentile head fire intensity excludes slope
influences and higher-than-average wind speed. Our documented-process run applied the documented
wind-slope alignment instead. Both were run:

| Variant | Exact class | Within one class | Within two | Mean class difference | Correlation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wind aligned upslope, per point | 24.1% | 73.3% | 90.2% | 1.20 | 0.629 |
| Slope ignored, per point | 27.0% | 75.5% | 89.3% | 1.14 | 0.626 |
| **Slope ignored, per cell** | **25.8%** | **76.8%** | 89.8% | **1.14** | 0.626 |

Ignoring slope, as the publisher's own limitation list states, improves the agreement. The best
documented-process result is now 25.8 percent same class and 76.8 percent within one class over
3,970,927 cells, with a mean class difference of 1.14 classes. C-3 remains one class low and S-2
three classes high.

## Proposed edits to the manuscript's claims

These are proposals; the claims are the maintainer's to set.

1. **Narrow contribution 3** to the finding rather than the design, and cite PiRPLO (2025), the
   FSim containment algorithm (2025), and the initial-attack literature.
2. **Cite Baron et al. (2024)** where the paper reports fuel-layer disagreement, and present the
   27.6 percent figure as consistent with their 26 percent rather than as a new finding.
3. **Cite the 2026 MGEM thesis and the 2026 lodgepole-pine model evaluation** in the head fire
   intensity section, since both sit in the same region and question.
4. **Add the slope limitation** to the methods and to the comparison: the published layer excludes
   slope, and the flat variant is the better match.
5. **Note the ERA5 peak-fire-weather bias** (about 25 percent low against stations) as a limitation
   of the archive's weather record, and note that overwintering the Drought Code is recommended and
   is not implemented.

## What this review does not settle

- Whether the C-3 residual is a fuel-typing problem (Baron et al. find C-3 and C-7 mismatches are
  frequent) or a fire-behaviour problem (the 2026 lodgepole-pine evaluation is the paper to read).
- Whether the published map's fuel vintage explains S-2; the catalogue and the raster service
  disagree on the vintage year.

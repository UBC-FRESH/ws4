# Fire behaviour modelling literature review and contribution re-evaluation

Date: 2026-12-14
Phase: P164
Status: review, proposals implemented
Related: `notes/reports/p164-public-data-ceiling.md`; `notes/reports/p164-14-psta-process.md`;
`notes/reports/p164-15-station-weather.md`

## Purpose

The paper claims four contributions. A contribution is relative to the state of the art, so this
review maps the literature the paper sits in, checks whether the gaps it targets are open, and
states how far each contribution actually fills them. It also records what the review changed in the
work itself.

A second pass read, in full, the two 2026 studies that bear most directly on the paper's open
residual — the lodgepole pine field evaluation of four fire behaviour models and the northeastern
British Columbia comparison of BurnP3+ with the Provincial Strategic Threat Analysis — and added a
third that compares the same two threat models on the coast. What they change is in
"What the second pass changed". The maintainer then instructed that the proposed claim edits be
implemented; the record of what was done is in "Implementation record".

## State of the art

### Calibration of landscape fire simulations

The established practice is coarse-grained: parameters are adjusted until simulated fire-size
distributions, burned area, or the slope of a log-log size plot agree with the historical record
(Finney et al. 2011; reviewed in the 2019 *International Journal of Wildland Fire* review of
burn-probability modelling, which reports that no standard calibration recipe exists and that
validation can be difficult or impossible in some cases).

That practice has been criticised and improved. PiRPLO (2025, *Stochastic Environmental Research and
Risk Assessment*) introduces a loss function derived from Poisson-process deviance over the joint
distribution of ignition location and fire size, and it:

- represents containment effectiveness through a parametric hazard function on fire duration;
- builds its historical calibration set by simulating fires close to the location and time of each
  historical ignition;
- uses leave-one-year-out and leave-one-out cross-validation, and reports the out-of-sample loss;
- argues that coarse-grained metrics carry no information about small-scale patterns, so a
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
- Initial-attack success is modelled statistically from the operational record, and its definition
  varies with agency objectives (Ontario 2024). A California initial-attack index followed in 2025.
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
- canopy base height and canopy bulk density are not in the inventory and can be approximated from
  LiDAR if it is calibrated to sufficiently dense field plot data.

### Field evaluation of fire behaviour models

This is the literature the paper's fourth contribution has to be measured against, and it was
represented by an unread citation until the second pass.

**Liu, Greene, Perrakis and Roeser (2026), *Ecological Informatics* 95, 103789,
doi:10.1016/j.ecoinf.2026.103789.** Following a 2017 wildfire in the Quesnel Timber Supply Area,
the authors reconstructed head fire intensity from char heights in 18 large-tree plots and 18
nested subplots, paired burned stands with unburned stands of similar VRI attributes for pre-fire
fuels, and compared four models against that reconstruction under hourly station weather at the
median, 75th-percentile and maximum wind speed of a 12:00–23:00 window. Agreement is summarised by
the mean absolute quantile distance (MAQD) across quantiles, following Barros et al. (2019).

| Model | Result against field-reconstructed head fire intensity, untreated stand |
| --- | --- |
| ConPyro with ladder fuels | Best of the four; MAQD 1,407 kW/m at the 75th wind percentile |
| CFIS | MAQD 4,546–7,470 kW/m; overestimates the upper tail by more than 4,000 kW/m |
| **FBP, C-2** | **Consistently overestimates: +9,626 to +31,796 kW/m at the 0.5–0.9 quantiles (p < 0.001); MAQD 11,903–34,128 kW/m** |
| **FBP, C-3** | **Overestimates at the 75th and maximum wind percentiles (+8,812 to +16,132 kW/m, p < 0.001; MAQD 12,544–18,400 kW/m) and underestimates at the median wind percentile (−5,844 to −8,013 kW/m, p < 0.05)** |
| BehavePlus | Consistently underestimates, clustered near 600 kW/m; MAQD 11,387 kW/m (p < 0.01) |

Three findings matter here beyond the ranking:

1. **FBP is the most wind-sensitive of the four and the most fuel-type-sensitive.** It produced the
   widest range of any model, roughly 8,321 to more than 45,000 kW/m, and the sign of its C-3 error
   flips between the median and the 75th wind percentile.
2. **FBP's fuel types are rigid.** The authors report no variation between plots, because different
   stand inputs within a fuel type produce identical outputs.
3. **The published acceptability benchmark is ±35%** (Cruz and Alexander 2013, applied by the
   authors). Only ConPyro with ladder fuels and CFIS at the higher wind percentiles fall inside it;
   FBP does not.

In treated stands with discontinuous canopy, no model reproduced the reconstruction, and the authors
frame that as applicability rather than accuracy. Their site has minimal topographic variability, so
it cannot inform the slope question, and the surrounding region lost 50–60% of its lodgepole pine to
mountain pine beetle in the early 2000s.

### Fire weather

- ERA5-based fire danger **underestimates observed FWI by about 25%** for FWI above 5, because
  reanalysis oversmooths extremes (2025, *Scientific Reports*, 70 years of Swedish station data).
- The FWI needs noon observations; daily approximations overestimate trends by 5–10%, and the
  least-biased proxy when noon data are unavailable is the daily mean (2025, *npj Climate and
  Atmospheric Science*).
- Overwintering the Drought Code is recommended (Lawson and Armitage 2008; McElhinny et al. 2020;
  2023 *ESSD*), and running the full series without overwintering biases spring moisture.

### The published head fire intensity map

- The 2017 PSTA update lists as a limitation that the 90th-percentile head fire intensity is a
  near worst-case scenario that excludes slope influences and higher-than-average wind speed, and
  that weather stations are irregularly distributed and sit at lower elevations than the terrain
  they represent.
- The fuel vintage is stated as "early 2021" in the catalogue record and "early 2017" in the raster
  service description.

Three 2026 studies compare against the published map or its fuel layer, and all three were read in
full for the second pass.

**Stapleton (2026), Master of Geomatics for Environmental Management, doi:10.5683/SP3/9U7Q0G.**
Compared PSTA with BurnP3+ across seven study areas in northeastern British Columbia — the same
region as this study. Slope, elevation, aspect, heat load index and topographic wetness index had
little impact on threat ratings in either model; fuel type, principally C-2, drove the higher
ratings. PSTA's heavy weight on its head fire intensity layer is what pushes its ratings higher
overall. BurnP3+ was judged better for detailed local analysis; PSTA still identifies areas that
could carry high-intensity fire.

**Gauci (2026), Master of Geomatics for Environmental Management, doi:10.5683/SP3/CNX7AT.** The same
two models across six coastal and mountainous southwestern communities. PSTA produced higher threat
scores everywhere, and most of its variation was explained by one fuel-related input, so it is not
tailored to regional differences. Agreement between the two models was high in mountainous areas
with stable conditions and low on the coast; BurnP3+'s optimal geographically weighted bandwidth was
six times smaller.

**Liu et al. (2026), above.** Evaluates the fire behaviour system the published map is built on,
against field evidence, in a neighbouring unit.

## Are the targeted gaps open?

| Gap the paper targets | Status in the literature |
| --- | --- |
| Pooled calibration metrics do not establish unit-level skill | **Partly open.** The critique of coarse-grained validation is established (2019 review; PiRPLO 2025). Cross-validation is now standard in the statistical-calibration literature, but it is usually over years rather than over management units. The paper's leave-one-*unit*-out test is a less common design, not a new idea. |
| The potential sample's start-day rule decides the answer | **Open as a diagnosis.** The paper's start-day control is a clean demonstration; the underlying point that sampling decides the simulated distribution is implicit in the calibration literature. |
| Containment information is the missing ingredient | **Open as a finding, not as a design.** Simulating near historical ignitions and fitting a duration hazard are established (PiRPLO; FSim). What the paper adds is the demonstration that the modelled size of a real ignition carries no information about its recorded size, and that the BC public record has no response time. |
| A reproducible, artifact-controlled regional compilation | **Open as engineering.** The artifact quantification is concrete and useful. The fuel-map disagreement it reports is confirmatory of Baron et al. (2024), whose 26% provincial-national scaling agreement matches the 27.6% this work measured between VRI and the national grid. |
| An external check against the published head fire intensity map | **Narrower than the paper implied.** Two 2026 theses already compare PSTA with a simulation-based model, one of them in this study's own region, and a 2026 field evaluation measures the fire behaviour system PSTA is built on. What the paper adds is a five-TSA cell-level comparison with its residuals stated and, after this pass, a bound on what such a comparison can resolve. |

## Re-evaluated contributions

| Contribution | Honest extent |
| --- | --- |
| 1. Reproducible regional compilation with artifact controls | **Solid, partly confirmatory.** The artifact controls and their quantified effects are a real contribution. The fuel-map disagreement confirms published work rather than discovering it. |
| 2. Artifact-controlled leave-one-unit-out calibration experiment | **A well-evidenced negative result, incremental in method.** The unit-level transfer test is less common than year-level cross-validation but is not a new idea. The result — held-out ratios 0.22 to 2.96, all five intervals excluding one — stands. |
| 3. Replay design that identifies containment as the missing ingredient | **The finding is the contribution, not the design.** The design exists in the literature and in operational systems. The finding that modelled potential size carries no information about recorded size is consistent with FSim's duration model, where fire size was not a significant predictor. The absence of response time in the BC public record is a concrete data gap. |
| 4. Consistency check against the published head fire intensity map | **Moderate, and now bounded.** A new region, a documented process, two stated residuals, and — after this pass — a stated limit on what the comparison can discriminate. It is a consistency check against a modelled product, not validation, and the published map is built on a fire behaviour system whose own field error is larger than this study's residuals. |

## What the review changed in the work

### The slope limitation

The published layer's limitation list says the 90th-percentile head fire intensity excludes slope
influences and higher-than-average wind speed. Our documented-process run applied the documented
wind-slope alignment instead. Both were run. Every figure below is taken from the archive's own
consistency artifacts, and the within-two and within-three shares are computed from the confusion
matrix each artifact records:

| Variant | Cells | Exact | Within one | Within two | Within three | Mean difference | Correlation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Wind aligned upslope, per point | 4,451,146 | 24.1% | 73.3% | 89.7% | 96.1% | 1.20 | 0.629 |
| Slope ignored, per point | 4,485,658 | 26.8% | 75.1% | 89.0% | 96.0% | 1.16 | 0.626 |
| **Slope ignored, per cell** | **3,994,152** | **25.6%** | **76.4%** | 89.4% | 96.0% | **1.15** | 0.626 |

Ignoring slope, as the publisher's own limitation list states, improves the agreement. The best
documented-process result is 25.6 percent same class and 76.4 percent within one class over
3,994,152 cells, with a mean class difference of 1.15 classes. The per-cell variant compares fewer
cells because its weather interpolation is defined on the study-area mask, while the published fuel
layer extends beyond the study-area boundary. C-3 remains one class low and S-2 three classes high.

An earlier version of this note and of the checkpoint note quoted 25.8 percent, 76.8 percent, 1.14
classes and 3,970,927 cells. Those came from an ad-hoc recomputation that excluded cells the
published map marks as non-fuel. The archive's artifacts are the contract, and the manuscript now
reports the artifact values.

## What the second pass changed

### The residuals are smaller than the fire behaviour system's own published field error

The published map is an FBP product. Liu et al. measured FBP's error against field evidence in
exactly the fuel types that carry this study's residuals. Translating their MAQD values into this
study's published class widths, at this study's own median intensities:

| Fuel type | This study's median modelled intensity | Class width there | Liu et al. FBP error | In class widths |
| --- | ---: | ---: | --- | ---: |
| C-3 | 6,541 kW/m (class 5) | 4,000 kW/m | 12,544–18,400 kW/m at the 75th and maximum wind percentiles | 3.1–4.6 |
| C-3 | 6,541 kW/m (class 5) | 4,000 kW/m | −5,844 to −8,013 kW/m at the median wind percentile | 1.5–2.0 |
| C-2 | 22,590 kW/m (class 7) | 12,000 kW/m | 11,903–34,128 kW/m | 1.0–2.8 |

This study's mean absolute difference against the published map is **1.15 classes**. FBP's published
field error in these fuel types is **1.0 to 4.6 class widths**. The residuals are therefore inside
the fire behaviour system's own measured uncertainty, and a model-to-model comparison cannot
distinguish "this reproduction differs" from "the FBP system is uncertain at this scale".

For scale, the published acceptability benchmark for a fire behaviour model is ±35% (Cruz and
Alexander 2013). At this study's median intensities that is 0.57 of a class for C-3 and 0.66 for
C-2 — smaller than one published class. The benchmark is defined for a model against an
observation, so it does not apply to this comparison, and it was not added to the manuscript.

### A public fuel-layer disagreement alone is large enough to produce the C-3 residual

Liu et al. report that FBP fuel types are rigid: within a fuel type, different stand inputs produce
identical outputs. That means a C-3 residual cannot come from stand structure; it can only come from
weather, the terrain treatment, or the fuel type assigned. The first two were tested and refuted in
the checkpoint note. The third is testable with public data, because two public fuel layers cover
the study area and disagree about which cells are C-3.

`scripts/audit_c3_fuel_swap.py` in the archive measures it. It takes the cells the published BC
Wildfire Service layer calls C-3 and the VRI-plus-CanFG mosaic calls C-2, and computes head fire
intensity for those same cells under both fuel types with every other input held fixed — the same
interpolated 90th-percentile weather, the same conifer and dead-fir shares, the same crown closure,
the same crown base height rule, the same elevation, and slope ignored as the published layer's
limitation list states. Artifact: `aoi/v2/control/c3-fuel-swap.json`.

| Quantity | Value |
| --- | ---: |
| Published-layer C-3 cells | 1,423,329 |
| Of those, C-2 in the VRI-plus-CanFG mosaic | 661,770 (46.5%) |
| Cells sampled, deterministic and evenly spaced | 20,000 |
| Cells where the engine returned both intensities | 18,147 |
| Median intensity as C-3 | 6,587 kW/m |
| Median intensity as C-2 | 19,292 kW/m |
| Ratio | 2.93 |
| Median class as C-3 → as C-2 | 5 → 7 |
| Mean class shift | 2.09 classes |
| Share moving up at least one class | 100% |
| Share moving up at least two classes | 79.7% |

The disagreement between the two public fuel layers is therefore large enough, on its own, to move
these cells by two classes — twice the observed one-class C-3 residual. The residual is inside the
uncertainty that public data already carries.

This does **not** show that the published map used a different fuel vintage. It shows that the
comparison cannot resolve a one-class C-3 difference, because the public fuel layers themselves
disagree by more than that.

### What the second pass does not touch

- **S-2.** The VRI-plus-CanFG mosaic has no S-2 code at all, so the swap audit cannot speak to the
  three-class S-2 residual, and Liu et al. studied C-2 and C-3. S-2 remains unexplained and outside
  every published error bound found here.
- **The wind percentile.** Liu et al. show that the sign of FBP's C-3 error flips between the median
  and the 75th wind percentile. This study's scenario is a 90th-percentile one, and the publisher's
  weather interpolation is not published, so the wind question stays open.
- **The slope question.** The field evaluation site is planar, so it cannot confirm or refute the
  slope limitation. That finding rests on the publisher's own limitation list alone.

## Implementation record

The maintainer instructed that the proposed claim edits be implemented. Each proposal, where it
landed, and any deviation:

| # | Proposal | Where it landed | Note |
| --- | --- | --- | --- |
| 1 | Narrow contribution 3 to the finding; cite PiRPLO, the FSim containment algorithm, and the initial-attack literature | Introduction, final paragraph; Discussion, containment and calibration-experience subsections | The Introduction now calls it a replay result and states that the design is established practice |
| 2 | Cite Baron et al. where fuel-layer disagreement is reported; present 27.6% as consistent with their 26% | Discussion, design-choices subsection | The manuscript did not previously report 27.6%; it is now stated as the VRI-derived against national-grid agreement |
| 3 | Cite Liu et al., Stapleton, Gauci in the head fire intensity section | Results and Discussion | |
| 4 | Add the slope limitation to methods and comparison; report the flat variant | Methods, Results table, Discussion | Both variants are reported; the flat per-cell variant is the headline |
| 5 | Note the ERA5 peak-fire-weather bias and the missing Drought Code overwintering | Discussion, Limitations | |
| 6 | State the bound on the comparison | Results and Discussion | Reported as 1.5 to 4.6 class widths for C-3 and 1.0 to 2.8 for C-2, and a 2.09-class fuel-layer shift |
| 7 | Keep S-2 stated as unexplained, with the reason | Results, Discussion, Conclusion | |

Deviations from the proposals as written:

- The ±35% acceptability benchmark was not added to the manuscript; the bound is stated in class
  widths instead, and the benchmark applies to model-against-observation rather than to this
  comparison.
- The manuscript reports the archive artifact values (25.6 percent, 76.4 percent, 1.15 classes over
  3,994,152 cells), not the ad-hoc values this note previously carried.
- No verbatim third-party text is quoted in the manuscript; the publisher's limitation and the
  papers' findings are paraphrased, per the project's provenance rule.

## What this review does not settle

- Whether the published map's fuel vintage explains the residuals; the catalogue and the raster
  service disagree on the vintage year, and neither vintage is available.
- Whether the C-3 residual would close under the publisher's wind percentile, which is not
  published.
- Whether the S-2 residual is a fuel-typing problem, a fire-behaviour problem, or an artefact of
  the internal fuel types the fuel-typing report says BCWS sections use.
- Whether the field evaluation's conclusion — that current models do not represent discontinuous
  canopy structure — applies to this study's landscape, which is 25 km or more away and was
  heavily affected by mountain pine beetle.

## Sources read in full for the second pass

- Liu, M., Greene, G., Perrakis, D. D. B., and Roeser, D. (2026). Modelling fire behaviour in the
  lodgepole pine forests of interior British Columbia: an evaluation of models against field
  evidence. *Ecological Informatics* 95, 103789. doi:10.1016/j.ecoinf.2026.103789
- Stapleton, M. (2026). Comparison of the BurnP3+ and Provincial Strategic Threat Analysis wildfire
  threat models. Master of Geomatics for Environmental Management, University of British Columbia.
  doi:10.5683/SP3/9U7Q0G
- Gauci, C. (2026). A comparative analysis of wildfire models in coastal British Columbia. Master of
  Geomatics for Environmental Management, University of British Columbia. doi:10.5683/SP3/CNX7AT

The Quesnel Timber Supply Area is unit 26, not one of this study's five units. Its boundary overlaps
the study area by 5,903 ha along the Prince George edge, and the Liu et al. site — described as
100 km west of Quesnel, with no coordinates published — is approximately 25 km outside the study
area boundary. Evidence: the BC administrative boundaries service, layer 79, queried in EPSG:3005.

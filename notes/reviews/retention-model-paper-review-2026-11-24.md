# Hostile peer review: multi-year retention model and the consolidated TSA24 manuscript

Reviewer role: external, adversarial. Read-only review. No code, data, manuscript, or git state was
modified; this report is the only file created.

Evidence snapshot:

- Model: `ws4` worktree at `23e3895a` (`5be33b53` adds `ws4/fire/regime_retention.py`; `5df9a050`
  wires it into `RelativeSuppressionConfig`; `23e3895a` records the case results). Untracked
  `work/fire_regime/*` scripts were inspected but are not part of the committed model.
- Manuscript: `fresh_ws4_fire_regime_manuscript` at `12fce83`, clean, 20-page PDF, `main.log` with no
  undefined references or LaTeX errors.
- Archive: `fresh_ws4_fire_regime_repro` at `7450a28`, clean.
- Working contracts read: `ws4-calibration/AGENTS.md`; `ubc-fresh-dev-workflow/AGENTS.md`;
  `ubc-fresh-dev-workflow/docs/agents/session-protocol.rst`.
- Verified directly: Table 2 against `results/region-retention-summary.json`; Table 3 against
  `results/transfer-retention.json`; Table 4 against
  `results/event-simulations-retention-pre2018.json`; Table 5 against
  `results/risk-ensemble-retention.json`; the five-year case against
  `results/estate-case-retention.json`; the feasibility case against
  `results/optimizer-retention.json` and `results/optimizer-retention-fireblind.json`; the Dogrib
  table against `notes/reports/p157-firestarr-comparison.md`; the support/coverage numbers against
  `manifests/tsa24-full-250m-support.npz` and `manifests/full-layer-manifest.json`.
- Reproduced independently: the event-test random draw, the contained-clip mechanism, the applied
  `contained_sigma` substitution, the `load_calibrated_regions` failure on the retention map, the
  sub-resolution historical fraction, and the sign of the applied-vs-calibrated tail bias. These are
  labelled "reviewer check" in the text.
- Not verified: the contents of the public `femic-tsa24-instance` compiled dataset; the Dogrib raw
  data; the full dashboard (I ran the three targeted test files: 18 pass, the subset coverage gate
  fails, as expected). The full pipeline was not rerun, because the review is read-only and the
  pipeline writes artifacts.

---

## 1. Verdict and scope

**Verdict: not ready.** This is not a "major revision by editing" paper. At least three findings are
model- or experiment-level, not prose-level:

1. The risk, estate, event, and optimizer runs do **not** use the calibrated contained-size
   distribution. They use a default contained sigma of 0.8, and the public API cannot load the
   retention map at all.
2. The "temporal event holdout" is not a valid draw from the model. Every event shares the same
   random number, none of the ten events escapes, and the largest "overpredictions" are the
   contained branch clipped to the full potential fire. The paper's stated mechanism ("driven to the
   escape cap") is impossible under the code.
3. The calibration target includes 28% of historical records below the model's 6.25 ha raster floor.
   The headline "median 29.9 ha versus 23.0 ha" is not a like-for-like comparison. On historical
   fires at or above the model floor, the historical median is 54.4 ha and p90 is 1,345 ha; the
   model is 45% low on the median and 73% low on p90.

The central calibration is a real numerical improvement over the fixed-fraction model (full-history
median 7.4 ha to 29.9 ha), but it is an in-sample seven-parameter curve fit, not a suppression
process, and it is fitted against a partly unrepresentable target. The transfer comparison is
selective: the old global/complete-pooling/ridge baselines and the old bootstrap intervals were
removed, and the new paper claims the potential analogue is "the best transferable method" without an
interval. The paper is still a bundle of old and new results, with a 2023-only global fit and
one-weather-year language left in the methods and discussion.

**Scope of the recommendation.** The paper could become a defensible major revision if the authors
(a) fix the applied-model wiring and rerun every scale case, (b) recalibrate on a representable
historical sample, (c) replace the event test with a valid independent-draw experiment or demote it
to a failure-mode note, and (d) add the missing baselines and reproducibility targets. Those are
experiments and code changes, not copy edits. If the authors will not rerun, the paper should be
repositioned as a software/methods paper with the in-sample calibration as a case study and no
event, risk, or optimization claim.

---

## 2. Model audit

### 2.1 What the code actually implements

The calibration model is `ws4/fire/regime_retention.py`:

- Seven parameters (`RetentionParameters`, lines 55-61): contained median at 1,000 ha potential,
  contained log-sigma, contained exponent, escaped-fraction median, escaped-fraction sigma, escape
  cap, and escape intercept.
- Escape probability (lines 111-118):
  `logit = intercept + 0.5*log1p(active_days) + 0.2*max(0,FWI-10)/10 + 0.1*max(0,BUI-50)/50 +
  0.1*max(0,wind-5)/10`. The four slopes are fixed constants, not fitted. Only the intercept is
  regional.
- Contained branch (lines 166-172):
  `contained = exp(log(contained_median_ha) + contained_exponent*log(max(potential,1)/1000) +
  contained_sigma*gauss)`; `area = min(potential, max(6.25, contained))`.
- Escaped branch (lines 160-165):
  `fraction = exp(log(escaped_fraction_median) + escaped_fraction_sigma*gauss)`;
  `area = min(escape_cap_ha, potential * min(1, max(1e-6, fraction)))`.
- Five draws per potential fire (`metrics_for`, lines 244-268), using seeds `seed + rep`.

The applied model is a different class, `RelativeSuppressionConfig` in `ws4/fire/survival.py`
(lines 183-195, 356-363). The contained branch there uses `config.contained_fraction_sigma` as the
log-sigma, **not** a `contained_sigma` field. The loader `ws4/ecosystem/estate_fire.py`
(lines 231-251) maps `contained_median_ha` and `contained_exponent`, but it still requires
`contained_fraction_median` and `contained_fraction_sigma`; it never reads `contained_sigma`.

The archive's applied scripts (`scripts/risk_ensemble.py` lines 116-124) bypass this with a private
loader that sets `contained_fraction_sigma=parameters.get("contained_fraction_sigma", 0.8)`. The
retention JSON has no such key, so **every applied case uses contained sigma 0.8**, regardless of the
fitted sigma (0.19-1.49). See Section 5.

### 2.2 Does the size-dependent model solve the fixed-fraction collapse?

It improves the full-history central metric, but not the way the paper claims.

- The old multi-year fixed-fraction summary (`results/region-calibration-multiyear-summary.json`)
  has median 7.4 ha, p90 233.9 ha, p95 575.2 ha, over-500 5.6%, over-5,000 0.8%, max 28,520.5 ha.
- The new retention summary (`results/region-retention-summary.json`) has median 29.9 ha, p90
  370.1 ha, p95 833.4 ha, over-500 7.9%, over-5,000 1.0%, max 24,147.1 ha.
- So the median moves from 7.4 to 29.9 against a full-history target of 23.0. That is a real
  numerical change, not a presentation change.

But the full-history target contains 121 of 432 records (28.0%) below 6.25 ha, the model's raster
floor (`MIN_AREA_HA = 6.25`; one 250 m cell). The model cannot produce a fire below 6.25 ha. The
historical distribution at or above the model floor has:

| Statistic | Full history (n=432) | History >= 6.25 ha (n=311) | Retention model (3,450 draws) |
| --- | ---: | ---: | ---: |
| Median | 23.0 ha | **54.4 ha** | 29.9 ha |
| p90 | 490.2 ha | **1,345.2 ha** | 370.1 ha |
| p95 | 1,918.9 ha | **2,778.6 ha** | 833.4 ha |
| Over 500 ha | 10.0% | **13.8%** | 7.9% |
| Over 5,000 ha | 3.0% | **4.2%** | 1.0% |
| Maximum | 25,114.8 ha | 25,114.8 ha | 24,147.1 ha |

The "central fit" is a comparison to a target that includes 28% sub-resolution fires. On the
representable distribution, the model is 45% low on the median, 72% low on p90, 70% low on p95, 43%
low on over-500, and 76% low on over-5,000. The full-history median 23.0 ha is 3.7 cells; the raster
cannot resolve the median historical fire. The paper never states the 6.25 ha floor in the retention
description; the methods mention "minimum support area" only as the old model's failure mode
(`sections/2_methods.tex` lines 95-98). This is a resolution/truncation bias, not a calibration
success.

Per-tile, the problem is worse: on the >=6.25 ha sample, t07, t08, and t11 have only 4 representable
fires, below the paper's "at least five historical fires" rule; t10 has 5, t13 has 7, t18 has 5,
t21 has 6, t23 has 6. A seven-parameter fit on 5-7 fires is not identified. The paper's "23 tiles"
includes three tiles that would be dropped by its own n>=5 rule if the target were truncated to the
model support.

### 2.3 The contained/escape mixture is a curve fit, not a suppression model

Reviewer check (69,000 draws with the stored all-year parameters, seed 42):

- Escape frequency: 3.9% of draws.
- Contained branch: 96.1%; 25% of contained draws are at the 6.25 ha floor; 6.2% of contained draws
  exceed 500 ha; the contained 99.9th percentile is about 8,049 ha.
- Share of fires above a threshold that are "escaped": 29% at >500 ha, 40% at >1,000 ha, 78% at
  >5,000 ha.
- 3.4% of contained draws exceed the potential and are clipped to the **full potential fire**.

This is the central model-validity problem. A "contained" fire of 1,000-8,000 ha is not contained.
The mid-tail (500-5,000 ha) is mostly the contained lognormal, not the escape component; the escape
component dominates only the extreme tail above 5,000 ha. The paper's narrative ("suppression
contains small fires; escape produces large fires") does not match the fitted mixture. The model is
a two-component size distribution with a floor, a free lognormal, and a fixed-fraction escape branch.

The escaped branch is still a fixed fraction of potential. The parameter `escaped_fraction_median`
ranges 0.014-0.98; seven tiles have it below 0.03, and t05 (0.93) and t17 (0.98) are effectively
"retain the potential fire." The fixed-fraction problem is not solved on the escaped branch; it is
only moved to a free contained lognormal.

### 2.4 Identifiability and parameter bounds

The 1,000-candidate random search pushes many parameters to the edges of the box:

- Seven tiles have a contained median below 10 ha, i.e. within about 10% of the 6.25 ha floor:
  t01 6.73, t15 6.84, t03 7.37, t10 7.56, t21 8.05, t20 8.39, t13 8.86.
- Five tiles have contained sigma above 1.4 against a 1.5 ceiling: t01 1.49, t02 1.42, t04 1.49,
  t19 1.49, t22 1.41.
- Two tiles have exponent above 0.9 against a 1.0 ceiling: t04 0.99, t06 0.96.
- Seven tiles have escaped fraction below 0.03 against a 0.01 floor.
- The escape cap ranges 5,070-28,791 ha; the fitted maximum is the cap, not a prediction.

A seven-parameter model fitted to seven summary statistics per tile, with a random 1,000-candidate
search and no convergence check, is not an identified process model. The in-sample score is the
minimum of 1,000 candidates per tile; it is selection-biased and not comparable to a one-shot
transfer method.

### 2.5 The "maximum" is a fitted cap, not a result

The paper's headline "maximum 24,147.1 ha versus 25,114.8 ha" (`sections/0_abstract.tex` line 14;
`sections/3_results.tex` lines 52, 58; `sections/4_discussion.tex` line 26) is the escape cap doing
its job. The per-tile caps are 22,197 ha (t01), 25,629 ha (t04), 25,119 ha (t19), 28,791 ha (t12),
etc. The maximum simulated fire is near the cap because the cap is an upper bound. The model does
not predict a 25,000 ha fire; it truncates at a fitted 22,000-29,000 ha. The maximum comparison is
therefore a parameter-recovery check, not a tail prediction. The paper should say the maximum is
bounded by the fitted escape cap and remove "reproduces the maximum" from the abstract, introduction,
discussion, and conclusion.

### 2.6 Event test: the contained branch is not a containment mechanism

`scripts/run_event_simulations.py` calls `build_relative_fire_source(..., seed=20261122)` inside the
event loop (line 152), with a one-entry ignition dict `{0: [ignition]}`. In
`ws4/ecosystem/growth_fire.py` line 570 the RNG is
`random.Random(seed + year * 1_000_003 + index)`. For every event, year=0 and index=0, so every event
gets `Random(20261122)`, and the first draw is identical: **0.9754062858948134**. The event escape
probabilities, computed from the stored pre-2018 parameters and the event FWI/BUI/wind/duration, are
0.084-0.263. The common draw is above every probability, so **no event escapes**. All ten event
simulations are contained-branch draws.

This explains the largest "overpredictions": the contained lognormal sometimes exceeds the potential,
and `min(potential, ...)` then returns the full potential fire. The event G40324 simulated 11,468.8 ha;
the t19 pre-2018 escape cap is 8,599 ha. The simulated area exceeds the cap, which is impossible for
an escaped fire; it is a contained draw clipped to the potential. The paper's statements that the
largest overpredictions are "driven to the escape cap" (`sections/3_results.tex` lines 109 and 143)
are false.

The event test also uses the applied `_configs` loader, which sets contained sigma to 0.8 rather than
the fitted pre-2018 sigma (t19 1.48, t16 1.44). The event results are therefore not a draw from the
fitted pre-2018 model either.

### 2.7 Tests do not validate the capability

`tests/test_regime_retention.py` mostly asserts bounds, determinism, and counts:

- `test_contained_component_can_produce_intermediate_sizes` asserts `6.25 <= value <= 1_000` for a
  20,000 ha potential record; it does not test the clip-to-potential behavior or the escape cap.
- `test_draw_is_deterministic_and_bounded` only checks bounds.
- `test_metrics_use_five_draws` asserts `count == 15`, not any metric.
- No test loads a retention parameter file through `load_calibrated_regions`.
- No test asserts that `draw_relative_suppression` with retention parameters reproduces
  `draw_retention`.
- `tests/test_fire_survival.py` lines 137-156 test the contained branch with
  `contained_fraction_sigma=0.01`, which confirms the applied model uses the old sigma field.

Under `AGENTS.md` ("No oracle, no capability"; "Every function you write or change gets unit tests
... Tests must be able to fail"), the new retention capability has no validator that fails on the
actual map. The dashboard can be green while the map cannot be loaded and the applied sigma is wrong.

---

## 3. Multi-year leakage/calibration audit

### 3.1 Weather is multi-year; the potential sample is not year-stratified

`scripts/resolve_multiyear_weather.py` fetches 1950-01-01 to 2024-12-31; 24 files have 27,394 daily
records each. That part is real.

`scripts/build_potential.py` `select_start_indices` (lines 204-250) does **not** stratify by year. It
builds a per-year weight `max(1, max(FWI) - 5)^2` (lines 238-241), samples years with replacement
`rng.choices(..., k=count)` (line 243), then samples a start day within each chosen year weighted by
`max(0, FWI-5)^2` (line 250). This is fire-danger-weighted random sampling with replacement, not
stratification. The resulting 720-record sample has 68 distinct years, but the distribution is
skewed:

| Year | Potential records | Historical fire records (raw events) |
| --- | ---: | ---: |
| 1961 | 48 | 9 |
| 1992 | 43 | 22 |
| 1952 | 27 | 8 |
| 1985 | 25 | 17 |
| 2018 | 25 | 23 |
| 2023 | not in top 10 | 31 |
| 1998 | 21 | 1 |

The sample overrepresents 1961 and 1998 and underrepresents 2023. The historical fire population is
not sampled in proportion to fire occurrence; the potential sample is a hot-year sample. The
calibration then maps that hot-year potential distribution to an unweighted historical size
distribution. This is a sampling mismatch, not a "same multi-year weather population"
(`sections/2_methods.tex` lines 104-105). The abstract's "720 potential fires sampled across 68 fire
years" is technically a count but invites the wrong inference.

### 3.2 The "90-day antecedent" is metadata, not code

`scripts/build_potential.py` defines `ANTECEDENT_DAYS = 90` (line 28) and writes it into the manifest
(line 413), but never uses it. `build_case` computes `states = fwi_sequence(list(daily))` over the
full 27,394-day record (line 387) and uses `states[start_index]`; the potential sample's FWI state
has the full multi-year history, not a 90-day spin-up. Only the event weather script
(`scripts/resolve_event_weather.py`) fetches 90 days before the event. The methods statement "a
90-day antecedent weather spin-up for tail-event sampling" (`sections/2_methods.tex` lines 42-43)
and "a 90-day antecedent weather sample" (line 103) is false for the potential calibration.

### 3.3 Historical sample: 432 is fire-tile records, not fires, and the two maps use different areas

`raw/history` has 432 records, minimum 0.0109 ha, maximum 25,114.8 ha. It is built by tile-clipping
the perimeter geometry (`scripts/regime24.py` lines 142-148: `shape(...).intersection(rectangle)`,
`clipped.area / 10000`). A fire spanning multiple tiles appears in each tile with its clipped area.
The pooled 432 is a fire-tile sample, not 432 independent fires. The raw event files have 863
records, 588 unique fire numbers, and 773 pre-2018 records. The paper's "432 historical"
(`sections/3_results.tex` line 44; Table 2) should be "432 tile-fire records; unique fires fewer."

`raw/history-pre2018` is built by a different script (`scripts/build_filtered_history.py`) from
`FIRE_SIZE_HECTARES` (line 26), not tile-clipped geometry. It has 647 records, minimum 0.0, median
44.5 ha, maximum **520,885.2 ha**. The main history maximum is 25,114.8 ha. The two maps are not the
same observable. The 520,885.2 ha record is C10784 (2017) in t22; it is almost certainly a fire
complex or a geometry/attribute error, and it drives the t22 pre-2018 fit to the parameter edges
(contained median 408.5 ha, sigma 1.49, exponent 0.99, cap 14,963 ha, score 6.28). The paper does not
report this.

This is not a cosmetic difference. The event holdout uses the pre-2018 map, which is fitted to full
fire sizes; the main Table 2 map is fitted to tile-clipped sizes. The event test is a test of a
different calibration than the one the paper reports.

### 3.4 The pre-2018 temporal holdout is not independent

- **Spatially in-sample:** the pre-2018 map is fitted on the same 22 tiles as the events (t11 is
  dropped because it has only 2 pre-2018 fires). The event tiles are t03, t14, t16, t17, t18, t19;
  each has its own fitted parameters. This is a temporal holdout of sizes, not a spatial holdout.
- **Weather leakage:** the potential sample for the pre-2018 map is built from the 1950-2024 weather
  (`scripts/calibrate_retention.py` is run with `results/potential-multiyear/all.json`), including
  2018-2024. The event years are not outside the calibration in the weather dimension. The paper's
  claim "the event years are outside the calibration" (`sections/3_results.tex` lines 106-107) is
  only true for the historical size records, not for the potential sample.
- **Different area definition:** see 3.3. The pre-2018 map uses full `FIRE_SIZE_HECTARES`; the main
  map uses tile-clipped areas.
- **Old methods text:** `sections/2_methods.tex` lines 65-68 still says "the regional map was fitted
  on all 23 tile histories, at least eight of the ten event areas occur in those histories, and one
  event (G12186) lies in a training tile." That is the old all-years-map text. The results use the
  pre-2018 map. The methods and results contradict each other.
- **All ten event areas are in the full historical record** (reviewer check: all ten fire numbers
  appear in `raw/events`), not "at least eight." The paper's "at least eight" is imprecise; the
  important point is that all ten are in the main all-years history, which is not the event map.

### 3.5 Are any 2018+ fires in the pre-2018 fit?

No 2018+ **historical sizes** are in `raw/history-pre2018`; the script filters `FIRE_YEAR < 2018`
(`scripts/build_filtered_history.py` lines 29-30). But 2018+ **weather** is in the potential sample,
and the all-years map used for risk/estate does include 2018+ fires. The paper should say exactly
that: "the event sizes are temporally held out; the event weather is not; the main map includes
2018+ fires."

### 3.6 Effective sample size

The 3,450 draws are five correlated draws from 690 potential fires, not 3,450 independent fires.
The paper says this in Table 2's caption, but the table still presents "432 historical" against
"3,450 realizations" as if they were comparable sample sizes. The historical representable sample is
311, the unique-fire sample is smaller still, and the per-tile n is 5-42 (5-36 representable). The
seven-parameter per-tile fits on 5-7 fires are not credible. The paper needs a hierarchical or
regularized model, or a minimum-n rule based on the representable sample, not the full-history count.

---

## 4. Transfer/event audit

### 4.1 The transfer comparison is not fair, and the baselines were removed

`sections/2_methods.tex` lines 124-141 describe four methods: in-sample regional fit, training
median, potential/weather analogue, historical analogue. Table 3 (`sections/3_results.tex` lines
73-89) reports only these four. The old paper (commit `ac17d60` diff) had seven methods: in-sample
1.065, historical analogue 2.888, training median 5.459, global fit 5.257, potential analogue 5.541,
complete pooling 6.045, ridge 7.356. The old text said "The best deployable score is the global fit
(5.257)" and reported paired-bootstrap intervals: global-minus-potential-analogue -0.284
(-2.906, +2.479), global-minus-training-median -0.202 (-1.682, +1.389), global-minus-complete-pooling
-0.788 (-2.042, +0.602), ridge-minus-complete-pooling +1.311 (-0.925, +3.369), in-sample-minus-global
-4.192 (-6.186, -2.356). `results/bootstrap-intervals.json` still contains these numbers.

The current paper removed the global, complete-pooling, and ridge rows and all intervals. It now says
"The potential/weather analogue is the best transferable method (4.456)" (`sections/3_results.tex`
lines 91-92). That is a **presentation repair**: the old global fit was better than the old potential
analogue, and all the old transfer intervals included zero. The current retention transfer has no
global fit, no complete pooling, and no ridge. The potential analogue is the best of the four
remaining methods by a point estimate only; the conclusion says "the transfer-method ranking is not
resolved by 11 tiles" (`sections/5_conclusion.tex` line 12), which contradicts the results' "best
transferable method." The abstract (`sections/0_abstract.tex` lines 18-19) also states the ranking
without the caveat.

The in-sample score 1.337 is a best-of-1,000 per tile on the same data. It is selection-biased and
not a fair "best-case reference" for a one-shot transfer method. A fair test needs a global retention
fit (one seven-parameter set optimized on the pooled training tiles), complete pooling, and a
regularized/hierarchical model. The old ridge result (7.356) was worse, but it was for the old
fixed-fraction model; the new model's low-n tiles (5-7 fires) are exactly where hierarchical pooling
is needed.

### 4.2 Donors and feature distances are not documented

`scripts/validate_transfer_retention.py` computes `donor` and `hist_donor` (lines 140-152) but writes
only the method metrics and summary; `results/transfer-retention.json` has no donor tile, no feature
distance, and no seed. The paper's "The nearest potential donor was usually t03 or t04"
(`sections/3_results.tex` lines 92-94) is unverifiable from the artifact. Add the donor list and the
five-feature distances to the JSON, or remove the sentence.

The "Historical analogue, oracle" label is also misleading. It uses the validation tile's historical
metrics to choose a donor, so it is an oracle for donor selection, but it scores 4.947, worse than
the non-oracle potential analogue 4.456. An oracle that is worse than a deployable method is not an
upper bound. Call it "historical-feature analogue (uses validation history; not deployable)" and do
not present it as a best case.

### 4.3 Event test: invalid as a holdout

The event section is the weakest part of the paper. Specific problems:

1. **Common random draw, no escapes.** As shown in 2.6, every event shares the first uniform
   0.9754, above all escape probabilities (0.084-0.263). No event escapes. The event test never
   exercises the escape component, which is the component the paper credits for the upper tail.
2. **Largest errors are contained clips, not escape-cap events.** G40324's 11,468.8 ha exceeds the
   t19 pre-2018 escape cap of 8,599 ha; it is a contained draw clipped to the full potential. The
   paper's "driven to the escape cap" (`sections/3_results.tex` lines 109, 143) is false.
3. **The applied sigma is not the fitted sigma.** The event script uses `risk_ensemble._configs`,
   which substitutes `contained_fraction_sigma=0.8` for the fitted `contained_sigma` (t19 1.48, t16
   1.44). The event results are not the fitted pre-2018 model.
4. **The pre-2018 map uses a different area definition and a 520,885 ha outlier.** See 3.3. The
   event tiles are not t22, so the outlier is not directly in the event tiles, but the map as a whole
   is not the Table 2 model.
5. **Two 421-day records drive the median bias.** G41511 (2023-07-07 to 2024-08-30) and G41560
   (same dates) are capped at 90 days. The methods call them "inconsistent with the observed
   historical fires" (`sections/2_methods.tex` lines 70-71) but the results include them. Excluding
   them changes the median bias from -8.1% to -34.7%; the median absolute bias stays 89.3%. The
   headline median bias -8.1% is fragile and should be reported with the exclusion/sensitivity.
6. **Snapped ignitions are not documented.** `_nearest_burnable` (`scripts/run_event_simulations.py`
   lines 60-75) searches a growing box up to 50 cells (12.5 km) and returns the first burnable cell
   in row-major order, not the nearest. The paper says two ignitions were moved; it does not report
   the displacement. A 12.5 km snap can change the fire growth.
7. **Fire complexes are not excluded.** `scripts/select_event_validation.py` checks point ignition,
   dates, and area, but not `FIRE_TYPE` or complex status. The 421-day records are likely complexes
   or date errors. The event selection should exclude them.
8. **No start perimeter, point ignition, one draw, hourly event weather vs daily tile weather.**
   The paper acknowledges these as limitations, but the section still reads as a result and the
   abstract reports 89.3%.

**Should this section be in the paper?** As a negative diagnostic, yes, but not as a "temporal
holdout" or validation. The current experiment cannot support the 89.3% as a model-skill number. If
the authors want an event section, they need: independent RNG per fire, multiple draws, exclusion of
the 421-day/complex records, a pre-2018 map fitted on the same area definition and a pre-2018
potential sample, a start-perimeter or perimeter-progression test, and a spatial holdout. Otherwise,
move it to a failure-mode note and remove the 89.3% from the abstract.

---

## 5. Scale/optimizer audit

### 5.1 The applied model is not the calibrated model

This is the most serious code-level finding. `scripts/risk_ensemble.py` lines 116-124:

```python
contained_fraction_sigma=parameters.get("contained_fraction_sigma", 0.8),
...
contained_median_ha=parameters.get("contained_median_ha"),
contained_exponent=parameters.get("contained_exponent", 0.0),
```

The retention JSON has `contained_sigma`, not `contained_fraction_sigma`, so the applied model uses
**0.8 for every tile**. The calibrated sigma is 0.19-1.49. The applied contained distribution is
therefore not the fitted one. Reviewer check with the stored parameters: using sigma 0.8 instead of
the fitted sigma lowers p90 from about 346 to 309 ha, p95 from 744 to 620 ha, and over-500 from 7.1%
to 6.3%. The applied risk/estate/optimizer/event results are systematically lighter-tailed than
Table 2.

The public loader is worse: `ws4/ecosystem/estate_fire.py` `load_calibrated_regions` requires
`contained_fraction_median` and `contained_fraction_sigma` (lines 235-249). Running it on
`region-retention-multiyear-all.json` raises:

```text
EstateFireError invalid calibration parameters: 'contained_fraction_median'
```

`build_estate_fire_source` (lines 301-378) calls this loader, so the paper's "reusable estate-fire
API" (`sections/2_methods.tex` lines 172-174; `sections/6_data-availability.tex` lines 4-6) cannot
load the paper's headline map. The archive scripts use a private `_configs` loader that silently
defaults the sigma. This is a contract failure, not a documentation gap.

**Fix (must):** add a `contained_sigma` field to `RelativeSuppressionConfig` (or reuse
`contained_fraction_sigma` and map `contained_sigma` into it), make `load_calibrated_regions` accept
the retention schema, add a test that loads the retention JSON and compares the applied draw
distribution to `draw_retention`, then rerun risk, estate, optimizer, and event. Until then, no
applied result in the paper is from the calibrated model.

### 5.2 Risk ensemble: not a risk ensemble

`scripts/risk_ensemble.py` `_ignitions` (lines 145-160) creates 3 fixed region-centre ignitions per
year for 5 years, with 2 active days, FWI 30, BUI 80, wind 10 km/h, and one constant weather step
(lines 162-180). The five seeds vary only the suppression draw; they do not vary weather, ignition
location, or ignition count. The result is a suppression-draw sensitivity, not a risk ensemble. The
paper's "five-seed risk ensemble" (`sections/0_abstract.tex` line 21; `sections/3_results.tex` lines
148-179) overstates it.

The statistics are also not tail estimates:

- `burned_area_ha.p90` uses `burned_values[ceil(0.9*5)-1]`, which is `burned_values[4]`, i.e. the
  maximum. Table 5 reports p90 and maximum both as 11,541.9 ha. That is correct for n=5 but
  misleading as a "p90."
- `volume_loss_m3.cvar95` uses `tail = max(1, ceil(0.05*5)) = 1`, so CVaR95 is the worst of five
  (`tail_count: 1`). Table 5's caption says this, but the abstract's "worst-of-five CVaR95" is an
  oxymoron. Report "worst-of-five loss" and the full range (0.266-1.167 million m3), not a
  CVaR95.

The risk result is a computational demonstration, not a calibrated risk estimate. The burned area
3,646-11,542 ha is 0.06-0.20% of the 5.9 million ha estate; the 15 fixed 2-day fires are not the
30-day multi-year potential sample. The abstract should not present the 4,463.6 ha median as a risk
result without the fixed-ignition/constant-weather caveat.

### 5.3 Estate case: consistent, but the baseline seed is not isolated

`results/estate-case-retention.json` matches the paper: 442 fragment-level events, 3,646.0 ha burned,
156,358.8 ha harvested, 822.1 million m3 final volume, 464.1 million t biomass. The case uses the
same 15 fixed ignitions and constant weather. The no-fire baseline in the risk ensemble is computed
with `seed=0` and the fire run with `seed=20261122` (`scripts/risk_ensemble.py` lines 225-247). If
the process engine's random tape affects anything besides the fire source, the volume loss is
confounded. The baseline should use the same seed, or the paper should state that fire is the only
stochastic process. The 0.406 million m3 loss is small (0.05% of baseline); a seed confound would
matter.

### 5.4 Optimizer: the "ten ignitions" is wrong, and the fire-blind identity is by construction

`scripts/full_estate_optimizer.py` lines 230-243 creates `ignitions = {year: [one ignition] for year
in range(3)}` — **three** ignitions over three years, not ten over five. The risk ensemble creates
**fifteen** (3 per year x 5 years), assuming all regions have burnable cells. The paper says "ten
fixed ignitions over five years" in `sections/2_methods.tex` lines 163-164 and
`sections/3_results.tex` line 192. Both are wrong. The optimizer's `source_events=91` are
fragment-level events from three ignitions, not ten fires.

The fire-blind identity is also not an empirical result. `optimize_region` passes
`fire_source=None if FIREBLIND else task.fire_source` (line 198), but the objective is
`Target(account="harvest.area_ha_total", minimum=0.1*selected_area)` (lines 176-181). Fire mortality
does not change harvested area, so the same schedule is expected by construction. The paper's "a
fire-blind repeat is identical" (`sections/0_abstract.tex` line 25; `sections/3_results.tex` lines
191-193; `sections/5_conclusion.tex` line 18) should say "the schedule is invariant to fire because
the objective is harvest area," not present the identity as a test of the fire model.

The optimizer is a 112-tile, 20-blocks-per-tile, two-iteration search over about 2,240 of 458,708
blocks (0.49%). The results text says this (`sections/3_results.tex` lines 188-195); the abstract
does not. The "full-estate cases" heading (`sections/3_results.tex` line 181) is misleading for a
0.49% search. Rename it "Estate-scale cases" and put 0.49% in the abstract.

The volume 859.98 million m3 in the results (`sections/3_results.tex` line 190) is from the **old**
fixed-fraction `optimizer-full-estate-canonical.json` (859,982,916.85 m3). The retention JSON is
859,935,235.27 m3, which rounds to 859.94 million. The paper mixed the old volume with the new burned
area and runtime. This is exactly the "mixed artifacts" the design note's acceptance says to avoid
(`notes/design/p164-9-multiyear-calibration.md`, acceptance: "Transfer and ridge results on one map,
not mixed artifacts").

### 5.5 Feasibility vs optimization

The paper's text mostly separates the two: "feasibility demonstration, not a fire-aware
optimization" (`sections/4_discussion.tex` lines 87-91; `sections/5_conclusion.tex` lines 16-20).
The title's "estate-risk model" and the "full-estate cases" heading blur it, and the abstract's risk
number is presented without the fixed-ignition/constant-weather caveat. The separation is acceptable
in the discussion, not in the title/abstract. The optimizer has no fire-risk objective, no global
coordination, no quality bound, and no near-global baseline; the paper says so in the limitations.
That part is honest.

---

## 6. Reproducibility/licence audit

### 6.1 The documented pipeline does not reproduce every headline number

The `Makefile` has `calibrate-retention`, `transfer-retention`, `risk-retention`, `estate-retention`,
and `optimizer-retention`. It does **not** have:

- `summary-retention`: `results/region-retention-summary.json` (the source of Table 2) has no build
  target. `scripts/make_paper_figures_canonical.py` reads it, but no script produces it. The
  `summary-multiyear` target uses the old `region-calibration-multiyear-all.json`, not the retention
  map.
- `event-sim-retention`: the paper's Table 4 has no target. `event-sim-holdout` uses the old
  `region-calibration-pre2018.json` (fixed-fraction), not `region-retention-pre2018.json`. The
  retention event was run manually (`logs/event-sim-retention.log`), with no reproducible command in
  the Makefile.
- `optimizer-retention-fireblind`: the fire-blind JSON exists, but the only fire-blind target uses
  `WS4_FIREBLIND=1` with `region-calibration-refit-all.json` (old map). There is no target for the
  retention fire-blind repeat.

The `README.md` "Commands" block (lines 59-75) lists `make potential`, `make calibrate`,
`make transfer`, `make risk`, `make optimizer` — the old 2023/fixed-fraction path. The stage table
(lines 32-50) lists the retention targets. A user following the commands block gets the old results,
not the paper's. This is a reproducibility trap.

`raw/history` (the main calibration history) has no builder in the archive. `scripts/regime24.py`
builds tile-clipped history, but it is not in the Makefile; `scripts/build_filtered_history.py`
builds a different product (full `FIRE_SIZE_HECTARES`, pre-2018). The `raw/` directory is
gitignored, so the 432-record history is not in the archive. The paper's "data path works" depends on
an untracked, unscripted input.

### 6.2 Multi-year weather, layers, and retention maps are not all hashed

- The retention maps (`region-retention-multiyear-all.json`, `region-retention-pre2018.json`) and the
  compact results are in `MANIFEST.sha256` (58 results, 26 scripts). Good.
- The 24 multi-year weather files (27,394 days each) are **not** hashed in `MANIFEST.json`,
  `MANIFEST.sha256`, or `raw/manifest.json`. `raw/manifest.json` has 24 `raw/weather/tXX.json`
  single-year files, not `raw/weather-multiyear/`. The design note's acceptance "Twenty-four weather
  files, 27,394 daily records each, with SHA-256 hashes" is not met.
- The 133 full-estate layer tiles and the 24 named calibration tiles are not in `MANIFEST.json`
  (0 layers) or `MANIFEST.sha256` (0 layers). The full-layer manifest
  (`manifests/full-layer-manifest.json`) has `bytes` but **no SHA-256** per tile. The paper's methods
  say "The full-layer manifest records tile bounds and hashes"
  (`sections/2_methods.tex` line 170) — false. The manifest's `support_path` is
  `data/tsa24-full-250m-support.npz`, but the file is at
  `manifests/tsa24-full-250m-support.npz`; the path is stale. `risk_ensemble.py` uses the correct
  `manifests/` path; the manifest is inconsistent.
- The paper's "SHA-256 manifest" (`sections/6_data-availability.tex` line 13) is true for the compact
  results/scripts, not for the inputs that determine them. State exactly what is hashed.

### 6.3 Seeds are not recorded in every stochastic artifact

The methods say "All stochastic runs record their seeds" (`sections/2_methods.tex` line 170). The
following artifacts have no seed field:

- `results/optimizer-retention.json` (code uses `seed=20261122 + tile_id`; not stored).
- `results/optimizer-retention-fireblind.json`.
- `results/transfer-retention.json` (code default 20261122; not stored).
- `results/event-simulations-retention-pre2018.json` (code 20261122; not stored).
- `results/region-retention-summary.json`.
- `results/region-retention-multiyear-all.json` (the calibration uses `--seed 20261121`; not stored).

The risk and estate JSONs do have seeds. Under `AGENTS.md` ("Reproducibility is a feature. Every
stochastic search records its seed"), the optimizer is a stochastic search with no recorded seed.
Add a `seed` field to each JSON and the command that produced it.

### 6.4 Archive visibility and the "open" claim

`gh repo view` confirms:

- `UBC-FRESH/ws4`: public, Apache-2.0.
- `UBC-FRESH/femic-tsa24-instance`: public, MIT.
- `UBC-FRESH/fresh_ws4_fire_regime_repro`: private, "Other".
- `UBC-FRESH/fresh_ws4_fire_regime_manuscript`: private.

The paper's data availability says the archive is private and partial
(`sections/6_data-availability.tex` lines 10-17); that is accurate. The abstract's "working,
inspectable open fire-regime and estate-risk capability" (`sections/0_abstract.tex` lines 27-28) is
not: the code is public, but the evidence archive is private and the public API cannot load the
headline map. Change the abstract to "open-source code with a private, partial evidence archive" or
make the archive public. The title's "open" is defensible only for the code.

### 6.5 Licences

`DATA_LICENSES.md` documents VRI and BC Wildfire as OGL-BC 2.0, SRTM as public domain/CC0,
Open-Meteo as CC BY 4.0, the Dogrib sample as unclear (do not redistribute), and WS4 as Apache-2.0.
The paper's data availability says "Release requires a licence decision for VRI, BC Wildfire, SRTM,
Open-Meteo, the Dogrib sample, and the compiled TSA24 artifact"
(`sections/6_data-availability.tex` lines 19-21). For the first four, the audit has already decided
the licence; what remains is attribution and confirmation, not a decision. The Dogrib and compiled
TSA24 terms are genuinely unresolved. The paper overstates the unresolved set. This is a wording
issue, not a blocker, but it weakens the "licence audit" claim.

### 6.6 Headline traceability

| Manuscript number | Artifact | Status |
| --- | --- | --- |
| Table 2: 29.9 / 370.1 / 833.4 / 7.9 / 4.3 / 1.0 / 24,147.1 | `results/region-retention-summary.json` | matches, but the summary has no build target and the target is sub-resolution-biased |
| Table 3: 1.337 / 4.947 / 5.873 / 4.456 | `results/transfer-retention.json` | matches, but the baselines are missing and the donors are not stored |
| Table 4: 89.3% median absolute | `results/event-simulations-retention-pre2018.json` | matches the JSON, but the JSON is not a valid draw from the model |
| Table 5: 4,463.6 / 11,541.9 / 0.434 / 1.167 | `results/risk-ensemble-retention.json` | matches; p90=max and CVaR=worst-of-five |
| Five-year case: 3,646.0 / 156,358.8 / 822.1 / 464.1 | `results/estate-case-retention.json` | matches |
| Optimizer: 179 / 20,775.6 / 652.7 / 91 / 663.7 | `results/optimizer-retention.json` | matches |
| Optimizer: 859.98 million m3 (`3_results.tex` line 190) | `results/optimizer-retention.json` = 859.94; old `optimizer-full-estate-canonical.json` = 859.98 | **stale/mixed** |
| Dogrib 10,132 / 29,480 / +191.0 / 0.252 / 0.403 / 3.09; 13,808 / +36.3 / 0.140 / 0.246 / 6.91 | `notes/reports/p157-firestarr-comparison.md` | matches |
| 133 tiles / 90,375,672 bytes / 34 SRTM / 881,769,668 bytes | `manifests/full-layer-manifest.json`, `raw/srtm` | matches |
| 1,111,565 cells / 458,708 blocks / 1,310,129 memberships / 180,074 multi-fragment | `manifests/tsa24-full-250m-support.npz` | matches |
| 432 historical / 3,450 realizations | `results/region-retention-summary.json` | matches the JSON; not independent and not like-for-like |

---

## 7. Claim/evidence table with severity

Severity: **Critical** = invalidates a headline claim or applied result; **High** = material
overstatement or reproducibility failure; **Medium** = misdescription or incomplete evidence;
**Low** = wording/minor.

| # | Claim (location) | Evidence checked | Finding | Severity |
| --- | --- | --- | --- | --- |
| 1 | "A 23-tile size-dependent retention model reproduces the central historical distribution: median 29.9 vs 23.0 ... maximum 24,147 vs 25,115" (`0_abstract.tex` 13-15; `3_results.tex` 57-60; `4_discussion.tex` 25-27) | `region-retention-summary.json`; `raw/history` | 28% of historical records are below the 6.25 ha floor. On the representable >=6.25 ha sample (n=311), the historical median is 54.4 ha, p90 1,345 ha, over-500 13.8%, over-5,000 4.2%. The model is 45% low on the median and 72% low on p90. The maximum is the fitted escape cap. | Critical |
| 2 | "The contained-size distribution allows intermediate fire sizes ... the earlier fixed-fraction model collapsed to the minimum support area" (`2_methods.tex` 95-98; `4_discussion.tex` 64-65) | `regime_retention.py` 166-172; stored parameters; reviewer 69,000-draw check | The contained branch is a floor-anchored lognormal: 7 tiles have contained median <10 ha, 5 have sigma >1.4, the contained 99.9th percentile is ~8,000 ha, 6.2% of contained draws exceed 500 ha, and 3.4% are clipped to the full potential. The escaped branch is still a fixed fraction. It is a two-component curve fit, not a suppression model. | Critical |
| 3 | "The largest overpredictions are small events driven to the escape cap" (`3_results.tex` 109, 143) | `run_event_simulations.py` 140-152; `growth_fire.py` 570; `region-retention-pre2018.json` | Every event uses the same RNG seed and the same first uniform 0.9754, above all escape probabilities (0.084-0.263). No event escapes. G40324 simulated 11,468.8 ha, above the t19 escape cap of 8,599 ha; it is a contained draw clipped to the full potential. The stated mechanism is impossible. | Critical |
| 4 | "Training-only parameters transfer poorly ... in-sample 1.34 vs potential analogue 4.46 and training median 5.87" (`0_abstract.tex` 17-19; `3_results.tex` 91-94) | `transfer-retention.json`; old `transfer-validation-canonical.json`; `bootstrap-intervals.json` | The in-sample score is a best-of-1,000 on the same data. The old global fit (5.257) was better than the old potential analogue (5.541); complete pooling (6.045) and ridge (7.356) were also present. All old transfer intervals included zero. The current paper removed the baselines and intervals and calls the potential analogue "the best transferable method." The conclusion says the ranking is unresolved. | Critical |
| 5 | "A temporal event reconstruction on fires from 2018 onward has a median absolute area bias of 89.3%" (`0_abstract.tex` 20-21; `3_results.tex` 106-109; `4_discussion.tex` 76-79) | `event-simulations-retention-pre2018.json`; `run_event_simulations.py`; `raw/history-pre2018`; `region-retention-pre2018.json` | The event test shares one random draw, has no escapes, uses the applied sigma 0.8 rather than the fitted pre-2018 sigma, uses a pre-2018 map fitted to full `FIRE_SIZE_HECTARES` (including a 520,885 ha record), and includes two 421-day records. The median bias -8.1% becomes -34.7% without the 421-day records. It is not a valid temporal holdout. | Critical |
| 6 | "The fire source is the calibrated relative-growth source" (`2_methods.tex` 145-149); "the calibrated regional suppression map was applied" (`2_methods.tex` 67-68) | `risk_ensemble.py` 116-124; `estate_fire.py` 231-251, 301-378; `survival.py` 356-363 | The applied scripts substitute `contained_fraction_sigma=0.8` for the fitted `contained_sigma` (0.19-1.49). `load_calibrated_regions` raises `EstateFireError: 'contained_fraction_median'` on the retention JSON; `build_estate_fire_source` cannot load the map. Risk, estate, optimizer, and event results are not from Table 2's model. | Critical |
| 7 | "The reusable estate-fire API ... loads the layer stack and region map" (`2_methods.tex` 172-174; `6_data-availability.tex` 4-6) | `estate_fire.py` 301-378; reviewer run | The documented API fails on `region-retention-multiyear-all.json`. The archive uses a private `_configs` loader. The public API and the paper's map are not connected. | Critical |
| 8 | "Potential fires ... year-stratified across the 1950-2024 weather record" (`2_methods.tex` 103-104; abstraction "68 fire years") | `build_potential.py` 204-250; `potential-multiyear/all.json` | The sampler is FWI^2-weighted with replacement, not stratified. 1961 has 48 records vs 9 historical; 1998 has 21 vs 1; 2023 has 31 historical but is not in the top potential years. The sample overrepresents hot years. | High |
| 9 | "A 90-day antecedent weather spin-up" (`2_methods.tex` 42-43, 103) | `build_potential.py` 28, 387, 413 | `ANTECEDENT_DAYS` is metadata only; the potential sample uses the full 27,394-day FWI sequence. Only event weather uses a 90-day window. | High |
| 10 | "432 historical" vs "3,450 realizations" (`3_results.tex` 44; Table 2) | `raw/history`; `regime24.py` 142-148; `build_filtered_history.py` 26-31 | 432 is fire-tile records, not independent fires; 121 are below the 6.25 ha floor. The pre-2018 map uses full `FIRE_SIZE_HECTARES` (647 records, max 520,885 ha), not the tile-clipped main history. The two maps are not the same observable. | High |
| 11 | "The pre-2018 map is a temporal holdout ... the event years are outside the calibration" (`3_results.tex` 106-107; `4_discussion.tex` 78-79) | `calibrate_retention.py`; `potential-multiyear/all.json`; `region-retention-pre2018.json` | The potential sample includes 2018-2024 weather; the map is spatially in-sample (same 22 tiles); the pre-2018 history uses a different area definition and a 520,885 ha outlier. The methods still say the regional map was fitted on all 23 tile histories (`2_methods.tex` 65-68). The holdout is temporal in sizes only. | High |
| 12 | "The in-sample event reconstruction" (`1_introduction.tex` 33; `4_discussion.tex` 76; `5_conclusion.tex` 13) vs "temporal event reconstruction" (`0_abstract.tex` 20; `3_results.tex` 104) | Manuscript sections | The paper uses "in-sample" and "temporal holdout" for the same ten events. The methods say the map was fitted on all 23 tile histories; the results say pre-2018 map. The reader cannot tell what was held out. | High |
| 13 | "The full-layer manifest records tile bounds and hashes" (`2_methods.tex` 170) | `manifests/full-layer-manifest.json` | The manifest has 133 tiles with `bytes` but no SHA-256. The `support_path` is `data/tsa24-full-250m-support.npz`, but the file is at `manifests/tsa24-full-250m-support.npz`. The multi-year weather files are not hashed either. | High |
| 14 | "All stochastic runs record their seeds" (`2_methods.tex` 170) | `optimizer-retention.json`; `transfer-retention.json`; `event-simulations-retention-pre2018.json`; `region-retention-summary.json` | No seed field in the optimizer, transfer, event, or summary JSONs. The risk and estate JSONs have seeds. The optimizer is a stochastic search with no recorded seed. | High |
| 15 | "A five-seed risk ensemble gives a median burned area of 4,463.6 ha and a worst-of-five CVaR95 volume loss of 1.17 million m3" (`0_abstract.tex` 21-23; Table 5) | `risk-ensemble-retention.json`; `risk_ensemble.py` 145-180, 250-285 | The five seeds vary only the suppression draw; the 15 ignitions are fixed region-centre cells with 2 active days, FWI 30, BUI 80, wind 10, constant weather. The p90 is the maximum (n=5); CVaR95 is the worst of five (`tail_count=1`). It is a suppression-draw sensitivity, not a risk ensemble. | High |
| 16 | "A 112-tile feasibility search ... ten fixed ignitions over five years" (`2_methods.tex` 163-164; `3_results.tex` 192; `5_conclusion.tex` 18) | `full_estate_optimizer.py` 230-243; `risk_ensemble.py` 145-160 | The optimizer creates 3 ignitions over 3 years, not 10 over 5. The risk ensemble creates 15 (3 per year x 5 years). The paper's count is wrong for both. The optimizer burned 652.7 ha from 3 ignitions, in 91 fragment-level events. | High |
| 17 | "A 112-tile feasibility search schedules 179 harvest entries" (`0_abstract.tex` 23-25) | `optimizer-retention.json` | The search covers 112 of 133 tiles, 20 blocks per tile, about 2,240 of 458,708 blocks (0.49%). The abstract omits the 0.49% scope and the 0.49% harvest area (20,775.6 ha vs the fixed schedule's 156,358.8 ha). A reader may read it as a full-estate alternative. | Medium |
| 18 | "A fire-blind repeat is identical" (`0_abstract.tex` 25; `3_results.tex` 191-193; `5_conclusion.tex` 18) | `full_estate_optimizer.py` 198; objective lines 176-181 | The objective is harvest area; fire mortality does not change harvested area, so the identity is by construction. It is not a test of the fire model. Say "the schedule is invariant to fire because the objective is harvest area." | Medium |
| 19 | "The regional calibration works in the centre and at the maximum; the tail is the model limitation" (`4_discussion.tex` 64-65; `5_conclusion.tex` 10-14) | Table 2; `raw/history` | The "centre" is the full-history median, which includes 28% sub-resolution fires; the representable median is 54.4 ha vs the model's 29.9 ha. The "maximum" is the fitted cap. The "strong in-sample calibration" is not supported on the model's own support. | High |
| 20 | "The global six-parameter fit matched the training median ... truncated the maximum" (`3_results.tex` 28-31) | `p164-8-calibration.json` | This is the old 2023-only fixed-fraction global model, not the seven-parameter retention model. The methods never describe it; the discussion's "single global parameter set" (`4_discussion.tex` 56) is the same old model. The results section still leads with a stale model. | High |
| 21 | "The potential/weather analogue is the best transferable method" (`3_results.tex` 91-92) | `transfer-retention.json`; old `transfer-validation-canonical.json` | Point estimates only; no CI; n=11; the old global fit was better; the historical "oracle" is worse than the potential analogue. The conclusion says the ranking is not resolved. The results sentence is not supported. | High |
| 22 | "The nearest potential donor was usually t03 or t04" (`3_results.tex` 92-94) | `transfer-retention.json`; `validate_transfer_retention.py` 140-152 | The donor list and feature distances are computed but not written to the JSON. The sentence is unverifiable from the artifact. | Medium |
| 23 | "The event test still uses the same tiles and a reduced-form suppression model; it cannot establish operational event-level skill" (`3_results.tex` 145-146; `4_discussion.tex` 78-79) | Manuscript sections | The caveat is correct, but the abstract and results still present 89.3% as a headline. The caveat should be in the abstract if the number stays. | Medium |
| 24 | "An open, inspectable ... capability" (`0_abstract.tex` 27-28; title) | `gh repo view`; archive README | WS4 is public Apache-2.0; the repro archive and manuscript are private. The evidence is not openly inspectable, and the public API cannot load the headline map. | Medium |
| 25 | "The archive is private and partial ... It contains ... a SHA-256 manifest" (`6_data-availability.tex` 10-17) | `MANIFEST.json`; `MANIFEST.sha256` | The archive is private and partial; true. The SHA-256 manifest covers 58 results and 26 scripts, not the multi-year weather, layers, or `raw/history`. The statement is true only for the compact results. | Medium |
| 26 | "Release requires a licence decision for VRI, BC Wildfire, SRTM, Open-Meteo, the Dogrib sample, and the compiled TSA24 artifact" (`6_data-availability.tex` 19-21) | `DATA_LICENSES.md` | VRI/BC Wildfire are OGL-BC, SRTM is public domain/CC0, Open-Meteo is CC BY 4.0. The audit has decided those; the remaining work is attribution/confirmation. The Dogrib and compiled TSA24 terms are unresolved. | Low |
| 27 | "The calibration uses a fixed weather state for the calibration simulations" (`2_methods.tex` 38-40); "one weather year" (`4_discussion.tex` 48) | `build_potential.py`; manuscript | The potential sample uses time-varying daily weather steps; the estate/optimizer use one constant step. The "one weather year" phrase is a 2023-only remnant. | Medium |
| 28 | "Optimizer produced 859.98 million m3" (`3_results.tex` 190) | `optimizer-retention.json` = 859,935,235.27; old `optimizer-full-estate-canonical.json` = 859,982,916.85 | The 859.98 is the old fixed-fraction volume; the retention result is 859.94. The paper mixed old and new artifacts. | Medium |
| 29 | "Every figure and table is referenced and all numbers match the artifacts" (`review/README.md` 10-12) | Manuscript/JSON | The 859.98, "ten ignitions", "year-stratified", "90-day antecedent", and "hashes" fail this gate. | High |
| 30 | "Transfer and ridge results on one map, not mixed artifacts" (`notes/design/p164-9-multiyear-calibration.md`, acceptance) | Manuscript/JSON | The paper uses the retention map for Tables 2-5, but the old 2023 global fit remains in the results and the old volume appears in the optimizer text. The acceptance is not met. | High |

---

## 8. Writing/figure/table audit

### 8.1 Coherence: still a bundle

The paper is titled as one contribution but reads as a sequence of diagnostics. The most visible
seam is the results' first paragraph (`sections/3_results.tex` lines 28-31), which reports a "global
six-parameter fit" with 28.4/23.0 ha, 6,059/25,115 ha, 0.56%/3.0%, 23.4/490.2 ha, 793.3/490.2 ha,
9,474/25,115 ha. Those numbers are from `results/p164-8-calibration.json`, the old 2023-only
fixed-fraction global model. The methods describe only the seven-parameter retention model; the
discussion's "single global parameter set" (line 56) is the old model. The abstract removed the old
global sentence, so the only place it appears is an orphan paragraph with no methods and no table.
Remove it or add a fully labeled "previous model" subsection with the 2023 weather scope.

The event section is incoherent between methods, results, discussion, and conclusion:

- Methods: "The reconstruction is not independent: the regional map was fitted on all 23 tile
  histories ... one event (G12186) lies in a training tile" (`2_methods.tex` 65-68).
- Results: "The point-ignition reconstruction uses the pre-2018 retention map and events from 2018
  onward, so the event years are outside the calibration" (`3_results.tex` 106-107).
- Discussion: "The in-sample event reconstruction ... The pre-2018 map is a temporal holdout"
  (`4_discussion.tex` 76-79).
- Conclusion: "the in-sample point-ignition reconstruction on ten fires" (`5_conclusion.tex` 13).

Pick one label. The accurate label is: "temporal holdout of event sizes; spatially in-sample; the
potential sample includes all years; the event map uses a different area definition; one common
draw; not independent." If the authors cannot say that in one sentence, the section is not ready.

The transfer section has a similar seam: the old paper had global/complete-pooling/ridge rows and
bootstrap intervals; the current paper removed them and replaced "the best deployable score is the
global fit" with "the potential/weather analogue is the best transferable method." The conclusion
still says the ranking is not resolved. The current results and conclusion disagree.

### 8.2 Figures

- **Figure 3 (calibration)**: pooled bars for median/p90/p95 and over-100/500/1,000/5,000. It hides
  the per-tile heterogeneity (t07, t11, t13, t21, t22 have modelled medians well above historical;
  `notes/reports/p164-9-retention-model.md` lines 60-62). It also hides the 6.25 ha floor and the
  sub-resolution target. Add a per-tile residual panel or table, and a "history >=6.25 ha" series.
- **Figure 4 (transfer)**: four bars, no global/complete-pooling/ridge, no error bars, "Historical
  analogue (oracle)" label. The old figure had seven methods; the current figure is a selective
  subset. Add the missing baselines and per-tile dots/CIs. The "oracle" label should be
  "historical-feature analogue (not deployable)."
- **Figure 5 (risk)**: five bars; the dashed "CVaR95=1.17" line is the maximum of five. The figure
  should show the full range and the n=5 caveat in the panel, not only the caption. It also does not
  show that the 15 fires are fixed and the weather is constant.
- **Figures 1, 2, 6**: Figure 2's support/coverage numbers are consistent; Figure 6's Dogrib table is
  consistent. Figure 1 is a workflow schematic; it is fine.

### 8.3 Tables

- **Table 1 (scope)**: the "Regional calibration: Supported" row says "In-sample fit only" but the
  model is also sub-resolution-biased. The "Event reconstruction: Temporal 2018+ holdout" row
  overstates independence. Change to "temporal size holdout; spatially in-sample; shared weather
  sample."
- **Table 2 (calibration)**: "432 historical" should be "432 tile-fire records; 311 at or above the
  6.25 ha model floor." "3,450 realizations" should be "690 potential fires x 5 correlated draws."
  The maximum should be footnoted as the fitted escape cap.
- **Table 3 (transfer)**: add global/complete pooling/ridge and the bootstrap interval; remove
  "oracle" or explain why the oracle is worse than the deployable method; add the donor tiles.
- **Table 4 (event)**: flag the 421-day records (G41511, G41560) and G51212 (146 days); report the
  median bias with and without them; add the common-draw caveat; do not call it a holdout without
  the weather/spatial caveat.
- **Table 5 (risk)**: p90 = max; add "n=5" to the p90 row; add the 15 fixed 2-day ignitions/constant
  weather; change "CVaR95" to "worst-of-five."
- **Table 6 (external)**: fine; the Dogrib numbers match the note. Keep the "one fire, not a TSA24
  benchmark" caption.

### 8.4 Stale results

- The 2023-only global six-parameter fit remains in `3_results.tex` lines 28-31 and the discussion's
  "single global parameter set" (line 56).
- "One weather year" remains in `4_discussion.tex` line 48.
- "Fixed weather state for the calibration simulations" remains in `2_methods.tex` lines 38-40.
- The old ridge/complete-pooling/global results are removed from Table 3 but remain in the archive
  (`transfer-validation-canonical.json`, `hierarchical-validation-canonical.json`,
  `bootstrap-intervals.json`) and in the manuscript README's companion-evidence list
  (`README.md` line 88). Either cite them as previous-model evidence or remove them from the
  companion list.
- The old volume 859.98 million m3 remains in `3_results.tex` line 190.
- The manuscript README's "Companion evidence" also lists the old regional-calibration and transfer
  reports; the paper's current Table 2/3 are the retention results. Update the list or label the old
  reports as superseded.

### 8.5 References and build

All 21 cited keys are in `references.bib`; `pyrologix2019fsim` is uncited. `main.log` has no undefined
references or errors; the PDF is 20 pages; one underfull hbox. The bibliography is fine. The
title-page has an ORCID; the main author block does not, but that is a submission-format detail.

### 8.6 Data availability

The data availability statement is the most honest part of the paper. It correctly says the archive
is private and partial, the support map and 24 named calibration tiles are frozen, the 133 full
tiles are regenerated, and a clean-host rerun/DOI are missing. It should also say:

- the multi-year weather files are not hashed;
- the full-layer manifest has no SHA-256 (contrary to the methods);
- the public API cannot load the retention map;
- the archive's README "Commands" block uses the old targets.

The "Release requires a licence decision" sentence should be narrowed to the Dogrib and compiled
TSA24 terms; the other four are documented.

---

## 9. Minimum revision list

The following is the minimum set that would make the paper defensible. Items 1-4 are experiments/code,
not edits; without them, the paper should not be submitted.

### A. Model and integration (must)

1. **Map `contained_sigma` into the applied model.** Add a `contained_sigma` field to
   `RelativeSuppressionConfig` (or map `contained_sigma` into `contained_fraction_sigma`), update
   `load_calibrated_regions` to accept the retention schema, and add a test that loads
   `region-retention-multiyear-all.json`, builds the fire source, and compares the applied draw
   distribution to `draw_retention`.
2. **Rerun risk, estate, optimizer, and event** with the corrected sigma and the corrected loader.
   Replace the `_configs` private loader with the public API, or document the private loader as the
   contract.
3. **Fix or relabel the contained clip.** A contained draw above the potential should not be called
   "contained"; either cap the contained target at a defensible fraction of potential (and justify
   it) or rename the model a "two-component size distribution." Rerun the calibration and event
   test.
4. **Remove the maximum claim or report it as a cap.** State the per-tile escape caps and that the
   maximum is bounded by them. Remove "reproduces the maximum" from the abstract, intro, discussion,
   and conclusion.

### B. Calibration/data (must)

5. **Recalibrate on a representable historical sample.** Filter the historical histories to
   `>=6.25 ha` (or model the sub-resolution fires separately), report n=311, median 54.4 ha, p90
   1,345 ha, over-500 13.8%, over-5,000 4.2%, and compare the model to that. If the authors keep the
   full-history comparison, show both series and explain the 28% truncation.
6. **Use one area definition for both maps.** Rebuild `raw/history-pre2018` with the tile-clipped
   geometry (same as `raw/history`), or rebuild the main map with full `FIRE_SIZE_HECTARES`. Exclude
   the 520,885 ha C10784 record (complex/error) or document it and its effect. Re-fit the pre-2018
   map.
7. **Replace the year-weighted potential sample with a defensible design.** Either sample years in
   proportion to historical fire occurrence, or stratify by year and weight the historical
   comparison accordingly. Report the year distribution and the historical year distribution.
8. **Implement a real 90-day antecedent** for the potential sample, or remove the claim. Use the
   same weather product for calibration and events (or state the difference).

### C. Transfer/event (must)

9. **Add the missing transfer baselines.** A global retention fit (one seven-parameter set optimized
   on the pooled training tiles), complete pooling, and a ridge/hierarchical model. Report paired
   bootstrap intervals over the 11 validation tiles. Do not call the historical analogue an oracle
   unless it is an upper bound.
10. **Replace the event test or demote it.** If it stays, use independent RNG per fire, multiple
    draws, exclude the 421-day/complex records, use a pre-2018 map fitted on the same area definition
    and a pre-2018 potential sample, document the snapped ignitions, and add a start-perimeter or
    perimeter-progression test. If it cannot be fixed, move it to a failure-mode note and remove the
    89.3% from the abstract.
11. **Report the event sensitivity.** Median bias with and without the 421-day records (-8.1% vs
    -34.7%); median absolute 89.3% (unchanged); the two 421-day records flagged; the common-draw
    bug documented.

### D. Reproducibility (must)

12. **Add `make summary-retention` and `make event-sim-retention`**; fix
    `make event-sim-holdout` to use the retention pre-2018 map; add
    `make optimizer-retention-fireblind`. Update the README "Commands" block to the retention
    targets.
13. **Hash the inputs that determine the results.** Add SHA-256 for the 24 multi-year weather files,
    the 133 layer tiles, the 24 named calibration tiles, and `raw/history`; fix the full-layer
    manifest's `support_path`; state exactly what `MANIFEST.sha256` covers.
14. **Record seeds** in the optimizer, transfer, event, summary, and calibration JSONs (and the
    command that produced them).
15. **Fix the stale optimizer volume** 859.98 -> 859.94 million m3, or cite the old artifact and
    label it.

### E. Claims/writing (must)

16. Remove or label the 2023-only six-parameter global paragraph; make the methods describe every
    model that appears in the results.
17. Make one event label consistent across abstract, methods, results, discussion, and conclusion:
    "temporal size holdout; spatially in-sample; shared multi-year weather; not independent."
18. Replace "year-stratified" with "fire-danger-weighted with replacement"; replace "90-day
    antecedent" with the actual design; replace "ten fixed ignitions" with 3 (optimizer) and 15
    (risk); replace "CVaR95" with "worst-of-five"; replace "open, inspectable" with "open-source
    code; private, partial archive" unless the archive is made public.
19. Put the 0.49% block coverage and the 20,775.6 ha harvest in the abstract next to the 112-tile /
    179-entry result; rename "Full-estate cases" to "Estate-scale cases."
20. Add a per-tile calibration table/figure (score, n, median, p90, bound hits) and error bars/CIs to
    Figures 3-4.

### F. Optional, not minimum

21. A TSA24 external benchmark (FSim/BurnP3+/Cell2Fire/FireSTARR) and a spatial external validation;
    the paper's own checklist says these are pending.
22. Suppression-capacity covariates (response time, access, crews, aircraft, policy) and a
    fire-risk objective for the estate search; the current paper explicitly does not claim these.

---

## 10. Final recommendation

**Not ready.** The paper is not submittable in its current form, and it is not a minor revision. The
central calibration is a real numerical improvement over the fixed-fraction model, but the manuscript
overstates what that improvement means: the target includes 28% sub-resolution fires, the model's
contained component is a floor-anchored lognormal that can produce 8,000 ha "contained" fires, and
the maximum is a fitted cap. The applied risk/estate/optimizer/event results use a default sigma of
0.8, not the calibrated sigma, and the public API cannot load the map. The event test is invalid as a
holdout: one common random draw, no escapes, contained-clip overpredictions, a different area
definition, and two 421-day records. The transfer comparison removed the global/complete-pooling/
ridge baselines and the intervals that showed the ranking was unresolved. The reproducibility
pipeline is missing the Table 2 summary and the retention event target, and it does not hash the
multi-year weather or the layers.

A defensible revision is possible, but it requires the experiments in Section 9 A-C, not just prose.
If the authors will not rerun the model and the event test, the honest version of this paper is a
software/methods paper: "an open-source implementation of a reduced-form fire-size model, with an
in-sample TSA24 calibration and a documented list of failures." That paper should not use the words
"validated," "temporal holdout," "CVaR95," "best transferable method," or "estate-risk" without the
qualifiers above. The current manuscript uses all of them.

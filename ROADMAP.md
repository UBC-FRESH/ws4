
# WS4 Roadmap

This roadmap is the plan of record and the issue tracker map for WS4. Keep it in step with the GitHub
issues, `CHANGE_LOG.md`, and `notes/`. `scripts/check_workflow.py` parses the phase headers, status
lines, and checkboxes below, so keep their format.

Every phase starts as `planned` with `Parent issue: TBD`. Activate a phase only after its parent issue
exists and the maintainer approves it.

## Issue Tracker Map

| Phase | Parent issue | Branch | Status |
| --- | --- | --- | --- |
| P0 Scope and design | #1 | `feature/p0-scope-design` | complete |
| P1 Contracts and prototype | #10 | `feature/p1-contracts-prototype` | complete |
| P2 Build | #15 | `feature/p2-build` | complete |
| P3 Verify | #26 | `feature/p3-verify` | complete |
| P4 Release and deploy | #36 | `feature/p4-release` | complete |
| P5 Operate and maintain | #44 | `feature/p5-operate` | complete |
| P6 Performance and scalability | #60 | `feature/p6-performance` | complete |
| P7 Parity and the analyst workflow | #82 | `feature/p7-parity` | complete |
| P8 Verify the replacement claim | #90 | `feature/p8-verify` | complete |
| P9 Spatial performance and memory | #97 | `feature/p9-memory` | complete |
| P11 The derived targets and the sample's own files | #112 | `feature/p11-derived-targets` | complete |
| P12 Spatial decision match | #120 | `feature/p12-spatial-decisions` | complete |
| P13 The reference's remaining readings | #128 | `feature/p13-reference-readings` | complete |
| P14 Optimizer search for aggregate targets | #133 | `feature/p14-optimizer-seeding` | complete |
| P15 A spread-connectivity account | #138 | `feature/p15-spread-connectivity` | complete |
| P16 The bridge at the same footprint | #141 | `feature/p16-bridge-matched` | complete |
| P17 Roads opened to the period | #145 | `feature/p17-opened-roads` | complete |
| P18 A graphical web front end | #146 | `feature/p18-web-frontend` | complete |
| P19 Model-derived spatial layers and map scale | #161 | `feature/p19-spatial-layers` | complete |
| P20 Production map serving | #183 | `feature/p20-map-lod` | complete |
| P21 Search quality and validation | #190 | `feature/p21-search-quality` | complete |
| P22 Map operations | #198 | `feature/p22-map-ops` | complete |
| P23 Accounts and target activation | #206 | `feature/p23-target-browser` | complete |
| P24 Search portfolio and multi-objective | #207 | `feature/p24-search-portfolio` | complete |
| P25 Constraint repair and flow ceilings | #214 | `feature/p25-constraints` | complete |
| P26 Reproducibility and data quality | #219 | `feature/p26-repro-quality` | complete |
| P27 Goal normalization and priority tiers | #227 | `feature/p27-normalization` | complete |
| P28 Inventory and flow ceilings | #233 | `feature/p28-inventory` | complete |
| P29 MIP lane and exact small-instance validation | #238 | `feature/p29-mip` | complete |
| P30 Live run surfaces | #242 | `feature/p30-live-surfaces` | complete |
| P31 Comparison map over MVT | #257 | `feature/p31-compare-map` | complete |
| P32 Dataset provenance and limitations | #249 | `feature/p32-provenance` | complete |
| P35 Instance provenance adoption | #267 | `feature/p35-provenance` | complete |
| P36 Workflow conformance | #273 | `feature/p36-conformance` | complete |
| P37 FreshForge provenance gate | #278 | `feature/p37-provenance-gate` | complete |
| P33 Search artifact browser | #261 | `feature/p33-search-ui` | complete |
| P34 Search launcher | #265 | `feature/p34-search-launch` | complete |
| P38 Instance FreshForge provider execution | #287 | `feature/p38-provider` | complete |
| P40 Bounded provider workflow execution | #297 | `feature/p40-smoke` | complete |
| P41 Provider smoke in CI | #303 | `feature/p41-ci-smoke` | complete |
| P47 Model boundary record | #311 | `feature/p47-boundary` | complete |
| P48 Ground-plot volume and DBH validation | #324 | `feature/p48-ground-plots` | complete |
| P49 Managed/young validation pre-registration | #335 | `feature/p49-preregistration` | complete |
| P50 Runtime provenance and release verification | #345 | `feature/p50-runtime-provenance` | complete |
| P51 Release-candidate verification | #351 | `feature/p51-release-candidate` | complete |
| P53 Version 0.2.0 release preparation | #371 | `feature/p53-v020` | complete |
| P55 Final 0.2.0 release candidate | #388 | `feature/p55-final-rc` | complete |
| P56 Disturbance event consumer | #393 | `feature/p56-disturbance-consumer` | complete |
| P58 Forest carbon accounting and carbon-aware planning | #357 | `feature/p58-carbon` | complete |
| P59 LiDAR in the web UI | #417 | `feature/p59-lidar-ui` | complete |
| P60 Harden hydrology use with validation evidence | #415 | `feature/p60-closeout` | complete |
| P61 Carbon and libcbm in the web UI | #430 | `feature/p61-carbon-ui` | complete |
| P62 Harden the hydrology consumer and explicit road/culvert exposure | #437 | `feature/p62-hydrology-consumer` | complete |
| P63 UI foundation for desktop and iPad landscape | #442 | `feature/p63-ui-foundation` | complete |
| P64 Patchworks-style target charts | #456 | `feature/p64-target-charts` | complete |
| P65 Editable target charts | #464 | `feature/p65-editable-targets` | complete |
| P66 Assistant panel visibility | #473 | `feature/p66-assistant-visibility` | complete |
| P67 Target chart period hit zones | #479 | `feature/p67-target-hit-zone` | complete |
| P68 Map visual hierarchy | #486 | `feature/p68-map-hierarchy` | complete |
| P69 LiDAR and carbon display polish | #494 | `feature/p69-lidar-carbon-polish` | complete |
| P70 Target table polish | #504 | `feature/p70-target-table` | complete |
| P71 Target triage | #511 | `feature/p71-target-triage` | complete |
| P72 Results run health and cross-links | #518 | `feature/p72-results-health` | complete |
| P73 Live map updates | #525 | `feature/p73-live-map` | complete |
| P74 Live map hardening | #531 | `feature/p74-live-map-hardening` | complete |
| P75 Live run attach and reconnect | #537 | `feature/p75-live-attach` | complete |
| P76 C5 base scenario | #543 | `feature/p76-c5-base-scenario` | complete |
| P77 C5 even-flow ceiling | #550 | `feature/p77-c5-max-flow` | complete |
| P78 Warm c5 max-flow probe | #554 | `feature/p78-c5-warm-max-flow` | complete |
| P79 Flow targets are not level bands | #559 | `feature/p79-flow-bands` | complete |
| P80 C5 seeded even-flow | #565 | `feature/p80-c5-seeded-evenflow` | complete |
| P81 Seed schedules from the UI | #570 | `feature/p81-ui-seed` | complete |
| P82 Seeded max-flow | #575 | `feature/p82-seeded-max-flow` | active |
| P83 Two-stage c5 even-flow | #579 | `feature/p83-two-stage-flow` | active |
| P84 Precompiled scheduling substrate and fast startup | #613 | `feature/p84-incremental-state` | complete |
| P85 GPU acceleration and interactive target cache | #618 | `feature/p85-gpu-acceleration` | complete |
| P86 Weighted goal-programming target semantics | #625 | `feature/p86-target-semantics` | pr-open |
| P87 Stand density management and AU Explorer | #628 | `feature/p87-sdmd-au-explorer` | complete |
| P88 Factorized GPU account search | #637 | `feature/p88-factorized-gpu` | complete |
| P89 Mixed-target factorized search and live switching | #643 | `feature/p89-mixed-target-search` | pr-open |
| P90 Forest condition report cards | #650 | `feature/p90-forest-condition-cards` | pr-open |
| P91 Condition card from a WS4 run | #655 | `feature/p91-condition-run-card` | pr-open |
| P92 Condition-card API | #659 | `feature/p92-condition-card-api` | pr-open |
| P93 Condition-card Reports UI | #662 | `feature/p93-condition-card-ui` | pr-open |
| P94 LTSY scenario comparison | #664 | `feature/p94-ltsy-scenario-comparison` | pr-open |
| P104 (SDMD pilot) digitisation and trajectory evidence | #680 | `feature/p104-sdmd-pilot` | complete |
| P106 AU evidence depth | #723 | `feature/p106-au-evidence` | complete |
| P120 SDMD atlas completion | #731 | `feature/p120-sdmd-atlas` | complete |
| P121 BEC crosswalk and AU integrity | #769 | `feature/p121-bec-integrity` | complete |
| P109 Report provenance sidecars | #734 | `feature/p108-report-provenance` | pr-open |

| P95 (factorized vectors) target-cell cache | #675 | `feature/p95-factorized-cell-vectors` | pr-open |
| P96 Base LTSY watcher profile | #686 | `feature/p96-base-ltsy-profile` | pr-open |
| P97 Mixed-target vector performance | #691 | `feature/p97-mixed-target-vectors` | pr-open |
| P98 LTSY scenario profile library | #699 | `feature/p98-ltsy-profiles` | pr-open |
| P99 Scenario profile UI | #704 | `feature/p99-profile-ui` | pr-open |
| P102 Ask overlay | #709 | `feature/p102-ask-overlay` | pr-open |
| P103 Profile-aware web runs | #713 | `feature/p103-profile-runs` | pr-open |
| P105 Profile-run feedback | #720 | `feature/p105-profile-run-feedback` | pr-open |
| P107 Profile target telemetry | #730 | `feature/p107-profile-target-telemetry` | pr-open |
| P108 Profile-run report package | #742 | `feature/p108-profile-run-reports` | pr-open |
| P110 Optional-factorized GPU profiles | #745 | `feature/p110-tsa27-gpu-profile` | pr-open |
| P111 Preserve zero-generation profile runs | #751 | `fix/p111-zero-generations` | pr-open |
| P112 TSA 29 GPU profile | #755 | `feature/p112-tsa29-gpu-profile` | pr-open |
| P113 Map capability fallback | #758 | `feature/p113-map-fallback` | pr-open |
| P114 Scenario price paths | #749 | `feature/p114-prices-v1` | pr-open |
| P115 TSA 24 source geometry | #765 | `feature/p115-tsa24-source-geometry` | pr-open |
| P116 TSA 24 map performance | #767 | `feature/p116-tsa24-map-performance` | pr-open |
| P122 Run timeline and interaction uplift | #775 | `feature/p122-ui-timeline` | pr-open |
| P123 Assistant context and action chips | #780 | `feature/p123-assistant-context` | complete |
| P124 3D estate replay | #781 | `feature/p124-3d-replay` | complete |
| P125 Stabilize period playback and map paging | #784 | `fix/p125-playback-map-race` | pr-open |
| P126 Stabilize playback controls and cadence | #787 | `fix/p126-playback-controls` | pr-open |
| P127 Fix target chart edits and Solve semantics | #791 | `fix/p127-target-chart-solve` | pr-open |
| P128 Sync target chart edits into the table | #794 | `fix/p128-target-chart-table-sync` | pr-open |
| P129 GPU profile current targets and budget | #798 | `feature/p129-gpu-profile-current-targets` | pr-open |
| P130 Route Solve through the GPU profile path | #802 | `feature/p130-solve-gpu-profile` | pr-open |
| P131 Profile time budget overrides generations | #805 | `fix/p131-profile-time-budget` | pr-open |
| P132 Adversarial audit remediation | #809 | `feature/p132-audit-remediation` | complete |
| P133 BC-wide SDMD coverage registry | #817 | `feature/p133-bc-coverage` | complete |
| P134 SDMD coverage closure | #820 | `feature/p134-coverage-closure` | complete |
| P135 BC SDMD applicability correction | #824 | `feature/p135-bec-applicability` | complete |
| P136 Pareto solution-space explorer | #827 | `feature/p136-pareto-explorer` | complete |
| P137 Provisional SDMD diagram review | #830 | `feature/p137-diagram-review` | complete |
| P138 Pareto member to map/Plan | #834 | `feature/p138-pareto-to-plan` | complete |
| P139 Target-faithful promoted runs | #837 | `feature/p139-target-faithful` | complete |
| P140 Period target dimensions | #840 | `feature/p140-target-dimensions` | complete |
| P141 Portfolio target preparation | #843 | `feature/p141-portfolio-target-prep` | complete |
| P142 Default stock90 scenario | #846 | `feature/p142-default-stock90` | complete |
| P143 Web UI trust and cleanup | #849 | `feature/p143-web-trust` | complete |
| P144 Stochastic landscape engine | #852 | `feature/p144-stochastic-landscape` | complete |
| P145 Multi-account target scaffold | #859 | `feature/p145-multi-account-targets` | complete |
| P146 Live multi-account scan | #862 | `feature/p146-live-multi-account-scan` | complete |
| P147 Diverse multi-account scaffold | #865 | `feature/p147-diverse-scaffold` | complete |
| P148 Portfolio and promoted-run cleanup | #869 | `feature/p148-portfolio-cleanup` | complete |
| P149 State-run exactness | #873 | `feature/p149-state-exactness` | complete |
| P150 GPU extension guard | #886 | `fix/gpu-extension-guard` | complete |
| P151 Web UI power-user console | #789 | `feature/p151-web-console` | complete |
| P152 Sandboxed Python runner | #901 | `feature/p152-python-sandbox` | complete |
| P153 Assistant script review | #906 | `feature/p153-assistant-script-review` | complete |
| P154 TSA 29 GPU stock | #912 | `feature/p154-tsa29-stock` | complete |
| P155 3D fire scene and synthetic tree stands | #877 | `feature/p155-fire-3d` | complete |
| P156 Credible fire behaviour and growth | #890 | `feature/p156-fire-behaviour` | complete |
| P157 Observed fire and perimeter validation | #923 | `feature/p157-observed-fire` | pr-open |
| P158 Plan scenario matrix | #928 | `feature/p158-plan-matrix` | complete |
| P160 Dogrib burning conditions and wind-grid fidelity | #947 | `feature/p160-dogrib-wind-thresholds` | complete |
| P161 Second observed fire and calibration protocol | #954 | `feature/p161-second-fire-calibration` | complete |
| P162 Calibration sensitivity diagnostic | #961 | `feature/p162-calibration-sensitivity` | complete |
| P159 Fire surrogate feasibility | #946 | `feature/p159-fire-surrogate` | complete |
| P163 Fire behaviour completeness | #971 | `feature/p163-fire-behaviour-completeness` | complete |
| P164 Decision-grade wildfire risk validation | #977 | `feature/p164-risk-validation` | active |
| P165 Public fire corpus | #985 | `feature/p165-public-fire-corpus` | complete |
| P166 Hourly reanalysis depth case | #991 | `feature/p166-reanalysis-depth-case` | complete |
| P167 Reanalysis event benchmark | #996 | `feature/p167-reanalysis-benchmark` | complete |
| P168 Start-perimeter event benchmark | #1001 | `feature/p168-start-perimeter` | complete |
| P169 Growth trajectory diagnosis | #1006 | `feature/p169-growth-trajectory` | complete |
| P170 Reanalysis weather consistency | #1011 | `feature/p170-fwi-consistency` | complete |
| P171 Terrain and fuel scale diagnosis | #1016 | `feature/p171-terrain-sensitivity` | complete |
| P172 Fuel-map sensitivity | #1021 | `feature/p172-fuel-sensitivity` | complete |
| P173 Large-fire reanalysis benchmark | #1026 | `feature/p173-large-fire-benchmark` | complete |
| P174 Large-fire resolution sensitivity | #1031 | `feature/p174-resolution-sensitivity` | complete |
| P175 ROS-scale sensitivity | #1036 | `feature/p175-ros-scale` | complete |
| P176 Burnable-basin and stopping diagnosis | #1041 | `feature/p176-burnable-basin` | complete |
| P177 Containment contract and validation protocol | #1046 | `feature/p177-containment-protocol` | complete |
| P178 Free-burn weather ensemble | #1051 | `feature/p178-freeburn-ensemble` | complete |
| P179 Generic process executor | #1056 | `feature/p179-process-executor` | complete |
| P180 Succession, regeneration, and yield bridge | #1062 | `feature/p180-succession-yield` | complete |
| P181 Scenario and risk evaluation in the optimizer | #1068 | `feature/p181-risk-optimizer` | complete |
| P182 Multi-fidelity risk validation | #1074 | `feature/p182-risk-validation` | complete |
| P183 Process-driven scenario ensemble | #1081 | `feature/p183-process-ensemble` | complete |
| P184 Schedule-to-ecosystem management bridge | #1087 | `feature/p184-management-bridge` | complete |
| P185 Predictive Ecology benchmarks and LANDIS kernel | #1094 | `feature/p185-landis-benchmarks` | complete |
| P186 LANDIS succession process | #1100 | `feature/p186-landis-process` | complete |
| P187 scfm fire-regime distribution benchmarks | #1107 | `feature/p187-fire-regime-benchmarks` | complete |
| P188 fire-regime risk summaries | #1114 | `feature/p188-fire-regime-risk` | complete |
| P189 LANDIS reference traits and exact age mortality | #1120 | `feature/p189-landis-reference-traits` | complete |
| P190 process-conditioned schedule evaluation | #1125 | `feature/p190-process-schedule-evaluation` | complete |
| P191 process schedule objective adapter | #1130 | `feature/p191-process-objective` | complete |
| P192 process candidate search | #1135 | `feature/p192-process-candidate-search` | complete |
| P193 bounded process neighbourhood search | #1140 | `feature/p193-process-neighbourhood` | complete |
| P194 deterministic schedule mutation grammar | #1145 | `feature/p194-schedule-grammar` | complete |
| P195 end-to-end process optimization | #1150 | `feature/p195-process-optimization` | complete |
| P196 process optimization estate handoff | #1155 | `feature/p196-estate-handoff` | complete |
| P197 per-block treatment windows | #1160 | `feature/p197-treatment-windows` | complete |
| P198 Weather-conditioned stopping | #1168 | `feature/p198-weather-stopping` | pr-open |
| P199 LANDIS kernel parity against the R reference | #1173 | `feature/p199-landis-r-parity` | complete |
| P200 small spatial Biomass_core landscape reference | #1180 | `feature/p200-spatial-landscape` | complete |
| P202 WS4-vs-Biomass_core spatial trajectory comparison | #1190 | `feature/p202-reference-comparison` | complete |
| P203 Time-dependent containment closure | #1194 | `feature/p203-containment-closure` | pr-open |
| P204 Rain-driven fire stopping | #1205 | `feature/p204-rain-stopping` | pr-open |
| P205 Crew line-construction rate | #1212 | `feature/p205-line-construction` | pr-open |
| P206 Temporary wet-line suppression | #1217 | `feature/p206-wet-line` | pr-open |
| P207 Drop-depth and dispatch contract | #1227 | `feature/p207-drop-contract` | pr-open |
| P208 Single drop-depth pilot | #1237 | `feature/p208-drop-depth` | pr-open |
| P209 100 m drop-depth pilot | #1250 | `feature/p209-fine-drop` | pr-open |
| P210 align the LANDIS process transition | #1199 | `feature/p210-transition-alignment` | complete |
| P211 heterogeneous spatial reference | #1222 | `feature/p211-heterogeneous-reference` | complete |
| P212 process-ensemble fire-regime report | #1232 | `feature/p212-process-fire-regime` | complete |
| P213 process-ensemble fire-regime artifact | #1241 | `feature/p213-ensemble-artifact` | complete |
| P214 process fire-regime risk accounts | #1246 | `feature/p214-fire-risk-accounts` | complete |
| P215 process fire-risk evaluation report | #1253 | `feature/p215-process-risk-report` | complete |
| P216 process fire-risk report artifact | #1259 | `feature/p216-risk-report-artifact` | complete |
| P218 process fire-risk train/validation | #1271 | `feature/p218-process-risk-validation` | complete |
| P219 Re-wetting sortie and fleet lower bound | #1280 | `feature/p219-rewetting-capacity` | pr-open |
| P220 combined optimizer/process risk verification bundle | #1276 | `feature/p220-risk-bundle` | complete |
| P221 bundle existing optimizer risk verification | #1281 | `feature/p221-optimizer-bundle` | complete |
| P222 Gap-only dispatch queue feasibility | #1288 | `feature/p222-dispatch-queue` | complete |
| P223 process/estate account comparison | #1292 | `feature/p223-account-comparison` | complete |
| P224 Water-source throughput lower bound | #1295 | `feature/p224-water-source` | pr-open |
| P225 Water-source service utilization | #1300 | `feature/p225-source-service` | pr-open |
| P226 Source queue and refill feasibility | #1304 | `feature/p226-source-queue` | pr-open |
| P227 Stochastic source-queue envelope | #1308 | `feature/p227-stochastic-source` | pr-open |
| P229 Alberta HWF113 water-source screen | #1316 | `feature/p229-alberta-water` | pr-open |
| P230 shared-schedule process/estate comparison | #1313 | `feature/p230-shared-schedule` | complete |
| P231 age-based volume curves | #1326 | `feature/p231-age-curves` | complete |
| P235 five-year succession offset comparison | #1340 | `feature/p235-succession-offset` | pr-open |
| P232 HWF113 source-distance and drawdown closure | #1321 | `feature/p232-source-geometry` | complete |
| P233 Harden full-suite CI job timeouts | #1332 | `feature/p233-ci-timeouts` | pr-open |
| P234 compiled yield curves in the process bridge | #1335 | `feature/p234-compiled-curves` | pr-open |
| P217 Re-wetting interval at 100 m | #1262 | `feature/p217-rewetting` | pr-open |
| P201 Firebreak gap sensitivity pilot | #1185 | `feature/p201-firebreak-gap` | pr-open |
| P100 Condition-card provenance | #670 | `feature/p100-condition-provenance` | pr-open |
| P101 Scenario storyboard export | #696 | `feature/p101-storyboard` | pr-open |

| P39 Account browser polish | #293 | `feature/p39-account-polish` | complete |
| P42 Target operations | #308 | `feature/p42-target-ops` | complete |
| P43 Search artifact depth | #330 | `feature/p43-search-depth` | complete |
| P44 Comparison and map operations | #341 | `feature/p44-compare-ops` | complete |
| P45 Route evaluation performance | #368 | `feature/p45-route-profile` | complete |
| P52 Consume FEMIC-compiled LidarBC products | #317 | `feature/p52-lidar-products` | complete |
| P57 Consume FEMIC hydrology response bundles | #395 | `feature/p57-hydrology-response` | complete |
| P46 Cached route event ledger | #382 | `feature/p46-route-events` | complete |
| P54 Environmental accounts (habitat and resilience) | #375 | `feature/p54-environmental-accounts` | complete |
| P10 Documentation and the API-first workflow | #104 | `feature/p10-docs-api` | complete |

P51 carbon (`#357`), P52 (`#317`), and P53 (`#371`) are tracked by their phase
owners and are not repeated here. P54 uses the next free number after those.

## Lifecycle Map

| Stage | Phases | Exit criteria |
| --- | --- | --- |
| Scope and design | P0 | Goal, scope, and out-of-scope items recorded; architecture decisions in ADRs |
| Contracts and prototype | P1 | Data contracts defined; smallest end-to-end prototype exercises them |
| Build | P2 | Agreed scope implemented, one task at a time, with tests and docs |
| Verify | P3 | Acceptance checks pass; evidence recorded in the changelog |
| Release and deploy | P4 | Tagged release; published docs verified from a clean checkout |
| Operate and maintain | P5 | Review cadence held; incoming ideas triaged |

## Conventions

- A phase is `P<n>`. A task is `P<n>.<m>`. A subtask is a checklist item inside the task's issue body. Three levels at most.
- Status values are `planned`, `active`, `pr-open`, `complete`, and `deferred`.
- A phase becomes `complete` only after its pull request merges to `main` and its parent issue closes.

## Phase 0: Scope and design

Parent issue: #1
Branch: `feature/p0-scope-design`
Status: complete

Goal: give WS4 a workflow contract, a recorded scope, and a reviewed architecture. The repository
already carries a code skeleton; this phase turns it into a governed project with a plan of record and
decisions that later phases can build on.

- [x] P0.1 Adopt the workflow contract and governance files (#2)
  - [x] `AGENTS.md`, `ROADMAP.md`, `CHANGE_LOG.md`, and `notes/` index
- [x] P0.2 Write the problem statement and scope (#3)
  - [x] `notes/design/ws4-scope.md`
- [x] P0.3 Record the architecture decisions as ADRs (#4)
  - [x] `notes/adr/0001` to `notes/adr/0006`
- [x] P0.4 Write the architecture design (#5)
  - [x] `notes/design/ws4-architecture.md`
- [x] P0.5 Install the workflow tooling (#6)
  - [x] Copy the validator, dashboard, docs skeleton, tests, and CI from the seed
  - [x] Make `python scripts/dashboard.py` green on this repository
- [x] P0.6 Neutralize third-party naming in the skeleton (#7)
  - [x] Rename the XML importer and reword the CLI help, README, and docstrings
- [x] P0.7 Record the optimization and execution architecture (#9)
  - [x] Layered optimization stack, generalized from the lab's metaheuristic toolkit
  - [x] Parallel and GPU execution substrate; Python-first with C++ kernels behind an API
  - [x] Telemetry-driven tuning and the meta-meta-heuristic portfolio

Acceptance criteria:

- The scope states the problem, users, in-scope and out-of-scope items, and success criteria.
- Each architecture decision is an ADR with context, decision, consequences, and alternatives.
- The architecture note covers the data model, compilation, simulation, optimization, spatial and road
  subsystems, accounts, CLI, and performance, and it names its open questions.

Phase 0 verification:

- `python -m pytest` (smoke test)
- `python scripts/dashboard.py` (after P0.5)

## Phase 1: Contracts and prototype

Parent issue: #10
Branch: `feature/p1-contracts-prototype`
Status: complete

Goal: fix the data contracts and build the smallest end-to-end prototype that exercises them on
synthetic data.

- [x] P1.1 Define the compiled-dataset schema and manifest in `docs/` (#11)
  - [x] `docs/reference/compiled-dataset.rst`, `ws4/model/schema.py`, and `ws4 validate`
  - [x] `tests/test_schema.py` with a failing case per invariant
- [x] P1.2 Build a prototype that compiles, simulates, and reports on a tiny synthetic landscape (#12)
  - [x] Synthetic fixture in `examples/synthetic/`
  - [x] Minimal `ws4 build` and `ws4 simulate`; `tests/test_prototype.py`
- [x] P1.3 Adopt the ForestModelXML format and record the construction paths (#13)
  - [x] `notes/design/ws4-matrix-builder-and-interop.md` and ADRs 0011 and 0012
  - [x] Update the scope and the architecture note

## Phase 2: Build

Parent issue: #15
Branch: `feature/p2-build`
Status: complete

Goal: implement the agreed scope, one task at a time, on the phase branch.

- [x] P2.1 Implement the ForestModelXML matrix builder and legacy dataset ingestion (#16)
  - [x] ForestModelXML parser and structural validation (parses the real MKRF recipe: 1057 curves, 11 selects, 2 treatments)
  - [x] Matrix builder for the non-expression subset; legacy matrix ingestion with a recorded mapping
  - [x] The Model II expansion engine: enumerate the reachable strata, expand each into a track, connect treatments to target strata (`ws4/build/expansion.py`)
  - [x] Block splitting into portions, per-track treatment expansion, and retention splits
  - [x] Matches reference compiled matrices exactly on tracks, strata, treatments, blocks, features, products, and `protoaccounts` (nine core variants)
  - [x] Full expression language, expression-sourced curves, shapefile input, and expression-based `<input>` fields
  - [x] Emit `protoaccounts` and preserve a curated `accounts` table
- [x] P2.2 Implement the simulation engine (#17)
  - [x] Operability (track-offered treatments), track switching, feature accounts, deterministic replay
  - [x] Product yields; vectorized curve evaluation; a full run on the C5 sample
  - [x] Patch metrics and product routing to the nearest mill
- [x] P2.3 Implement the optimization engine: objective, operators, and one metaheuristic (#18)
  - [x] Weighted-goal objective and YAML targets
  - [x] Operator registry (toggle, shift, swap, LNS)
  - [x] Simulated annealing, tabu search, and iterated local search; multi-start
- [x] P2.4 Implement the solver core: the shared operator/metaheuristic/tuning/telemetry package (#19)
- [x] P2.5 Implement the parallel and GPU execution substrate (#20)
  - [x] Process-pool parallel multi-start and warm starts
- [x] P2.6 Implement the math-heuristic layer (MIP bounds, warm starts, destroy-repair) (#21)
- [x] P2.7 Implement the spatial and road subsystems (#22)
  - [x] Patch metrics over the block topology
  - [x] Road network routing (length, cost, nearest destination) and simulator product flows
- [x] P2.8 Implement accounts and reporting (#23)
  - [x] Account summary, ratio account, target status, and a report writer; `ws4 report`
- [x] P2.9 Implement the programmatic model API (build or patch the model in memory) (#24)
  - [x] `ws4/model/api.py` with append/replace and a dataset round-trip

Deferred from P2, triaged in `notes/backlog.md` (none is release-blocking):

- post-release (a future build phase): the wider operator set beyond LNS; the shared solver-core
  package; islands and tensorized GPU moves; time-boxed MIP subproblems; the tuners and the portfolio
  layer; core-area rules and edge contrast; destination eligibility and route cost accounts; duplicate
  and meta accounts and chart output; succession and `produce` semantics; the wider expression library;
  and unit conversion.
- blocked: the full MKRF canonical model (needs its generated XML).

## Phase 3: Verify

Parent issue: #26
Branch: `feature/p3-verify`
Status: complete

Goal: show that the build meets its acceptance criteria, with evidence, and surface every gap before
release.

- [x] P3.1 Run the acceptance checks and record the evidence (#27)
  - [x] Matrix builder: rebuild each core variant and compare tracks, strata, treatments, blocks,
        features, products, and `protoaccounts` to the reference
  - [x] Simulator: reproduce the prototype's account values, and run the C5 end-to-end functional test
  - [x] Optimizer: satisfy a target set within a stated tolerance, and replay the schedule
  - [x] Spatial and road: route products and record patch metrics
  - [x] Programmatic API and the file path produce the same model
  - [x] Record the evidence, and any failure with its cause and backlog entry, in `CHANGE_LOG.md`
- [x] P3.2 Verify determinism and reproducibility (#28)
  - [x] The simulator is deterministic: the same schedule produces identical account values across runs
  - [x] Every stochastic search records its seed, and the same seed reproduces the same result
  - [x] A parallel multi-start run matches the serial run for the same seeds
  - [x] A warm start is deterministic: the same seed reproduces the same result
  - [x] A run directory is self-describing: it records the config, the seed, and the dataset manifest
- [x] P3.3 Verify correctness: reference regression and invariants (#29)
  - [x] Commit a fixture-based regression test for the matrix builder against a reference matrix
  - [x] Property tests for the Model II expansion invariants (every stratum has a track; every treatment
        connects to a real target; retention splits conserve area)
  - [x] The schema invariants hold on every compiled dataset
  - [x] The optimizer's MIP bound is a valid lower bound on the penalty
- [x] P3.4 Verify the spatial constraints (#30)
  - [x] Adjacency and topology are visible in the outputs: patch count, mean size, and the largest
        opening per year
  - [x] Adjacency, maximum opening size, and green-up are enforced, and violated only by an explicit
        override (implemented in P3.8)
  - [x] Patch metrics match an independent calculation on a small topology
- [x] P3.5 Verify scale and performance (#31)
  - [x] Record the C5 sample's ingest, simulate, optimize, and route runtimes
  - [x] Build and run a larger synthetic landscape; record the runtime and the peak memory
  - [x] Confirm the simulator's curve evaluation is vectorized per curve, not per fragment
  - [x] Profile the hot paths and record the block-aggregation cost
- [x] P3.6 Verify packaging and docs from a clean checkout (#32)
  - [x] Install the package into a fresh virtual environment from the checkout
  - [x] Run the command line end to end on the synthetic fixture
  - [x] Build the docs with warnings as errors, and confirm the published site is reachable
- [x] P3.7 Triage the deferred items and write the verification report (#33)
  - [x] Confirm every deferred item in `notes/backlog.md` has a reason and a target phase
  - [x] Confirm the roadmap's deferred list and `notes/backlog.md` agree
  - [x] Write the verification report with the evidence and the release recommendation
- [x] P3.8 Implement and enforce the spatial constraints (#34)
  - [x] `ws4/patch/constraints.py`: the largest opening per year, opening violations, green-up
        violations, and a combined penalty
  - [x] The simulator reports per-year violations in `spatial_violations.csv`
  - [x] The optimizer penalizes violations, with an explicit `allow_spatial_override`
  - [x] Tests for the functions, the simulator report, and the optimizer (enforced and override)

## Phase 4: Release and deploy

Parent issue: #36
Branch: `feature/p4-release`
Status: complete

P4 is complete: pull request #43 squash-merged as `d8ecd72`, the branch deleted, the annotated tag
`v0.1.0` created and pushed, the GitHub release `v0.1.0` published with the sdist and the wheel, the
docs site verified, and the published artifact verified from a fresh install (P4.6). Close-out report:
`notes/reports/p4-closeout.md`.

Goal: tag a release, publish the artifacts and the docs, and verify the published release from a clean
checkout.

- [x] P4.1 Prepare the release: version, changelog, license, citation, and packaging metadata (#37)
  - [x] Set the version in `pyproject.toml` and `ws4/__init__.py`
  - [x] Confirm the license, citation, and package metadata
  - [x] Confirm `CHANGE_LOG.md` is current through P3
- [x] P4.2 Write the release notes and the known-gaps list (#38)
  - [x] Write the release notes for the first release
  - [x] State the known gaps (the blocked MKRF model, and the future work in `notes/backlog.md`)
- [x] P4.3 Build and verify the release artifacts (sdist and wheel) from a clean checkout (#39)
  - [x] Build the sdist and the wheel
  - [x] Install the wheel into a fresh virtual environment and run the command line end to end
  - [x] Confirm the artifacts contain the package and not the tests or the notes (added `MANIFEST.in`)
- [x] P4.4 Publish the documentation site and verify it from a clean checkout (#40)
  - [x] Confirm the `Docs` workflow builds and deploys from `main` (run `38785009892`)
  - [x] Verify the published site is reachable and matches the checkout
  - [x] Add the subsystem pages assigned to P4 (simulator, optimizer, spatial, roads)
- [x] P4.5 Tag the release and publish the artifacts (#41, maintainer approval required)
  - [x] Create the annotated tag (`v0.1.0` at `d8ecd72`)
  - [x] Publish the artifacts after approval, and record the locations and commands (the GitHub release
    `v0.1.0`; see `notes/reports/p4-closeout.md`)
- [x] P4.6 Verify the published release (#42)
  - [x] Install the published artifact into a fresh virtual environment
  - [x] Run the acceptance checks against the installed package
  - [x] Confirm reproducibility: the same configuration and seed reproduce a run

## Phase 5: Operate and maintain

Parent issue: #44
Branch: `feature/p5-operate`
Status: complete

P5 is complete: pull request #51 squash-merged as `a8cb148`, the branch deleted, and parent issue #44
closed. Delivered the review cadence, issue triage, dependency and security maintenance (Dependabot
version updates and security updates enabled), the roadmap/backlog/changelog sync checklist, the
release and patch policy, and the maintainer and handover guide. Close-out report:
`notes/reports/p5-closeout.md`.

Goal: keep the project current: triage incoming ideas, review on a cadence, and close out cleanly.

- [x] P5.1 Set a review cadence and record the first review (#45)
- [x] P5.2 Stand up issue triage: labels, templates, and a triage cadence (#46)
- [x] P5.3 Dependency and security maintenance: automated updates and a review cadence (#47)
- [x] P5.4 Keep the roadmap, backlog, and changelog in step on a cadence (#48)
- [x] P5.5 Define the release cadence and the patch policy (#49)
- [x] P5.6 Write the maintainer and handover guide (#50)

## Phase 6: Performance and scalability

Parent issue: #60
Branch: `feature/p6-performance`
Status: complete

Goal: make the simulator, the spatial metrics, and the route model fast enough that the metaheuristic
optimizer can evaluate thousands of candidate schedules on a C5-class dataset within a practical
budget. Plan of record: `notes/design/ws4-performance.md`.

- [x] P6.0 Benchmark harness and baseline (#61)
- [x] P6.1 Route and simulation quick wins (#62)
- [x] P6.2 Vectorized simulator core (#63)
- [x] P6.3 Spatial precompute and incremental metrics (#64)
- [x] P6.4 Incremental objective evaluation (#65)
- [x] P6.5 Solvers at scale (#66)
- [x] P6.6 Native kernels (#67) — adopted (product-gather kernel)
- [x] P6.7 Guardrails (#68)
- [x] P6.8 Shared age-grid curve table (#69)
- [x] P6.9 Fast fragment-to-feature join rebuild (#70)
- [x] P6.10 Incremental route accounts (#71)
- [x] P6.11 Faster simulator construction (#72)
- [x] P6.12 Faster route-record accumulation (#73)
- [x] P6.13 Adjacency-scoped spatial constraints (#74)
- [x] P6.14 Faster matrix builder (#75)
- [x] P6.15 Score product accounts (#76)
- [x] P6.16 Live target-window watcher (#77)
- [x] P6.17 Multi-rotation schedules in the optimizer (#78)
- [x] P6.18 Move-based incremental objective (#79)
- [x] P6.19 Patch size-distribution targets (#80)
- [x] P6.20 Topology cluster operator
- [x] P6.21 Stand-centred opening constraints in the MIP bound
- [x] P6.22 Adaptive temperature schedule
- [x] P6.23 Target-weight calibration
- [x] P6.24 MIP bound on the command line
- [x] P6.25 Patch-account evaluation bottleneck (profiled; early-exit and label fixes landed)
- [x] P6.26 Patch accounts: correct the membership and the default search distance
- [x] P6.27 Make the criterion-series primitive cheap (patch `_affected`)
- [x] P6.28 Compiled-port ceiling measured on realistic components (decision; prototype only)
- [x] P6.29 Array-backed patch state with a compiled bulk relabel
- [x] P6.30 Compiled connectivity walks (recovers the single-block regression)
- [x] P6.31 Stale components reported by the relabel; spanning-forest leaf test measured and rejected
- [x] P6.32 Binding patch benchmark and the gap/merge operator
- [x] P6.33 Split operator; volume-floored benchmark corrects the operator claim
- [x] P6.34 Multiple target windows in `ws4 watch`
- [x] P6.35 Patch statistics only at the accounting periods (5x on the patch benchmark)
- [x] P6.36 A period-spanning patch target is read at one year of the period
- [x] P6.37 State the time-step model (simulation 1 year; account period a whole number of years)
- [x] P6.38 Watch the target windows side by side
- [x] P6.39 Weighted term display, side-by-side windows, and the warm-start/ceiling finding
- [x] P6.40 Number accounting periods from 1 (period 0 is the pre-simulation state)
- [x] P6.41 Flow targets (`flow: even`, `flow: ndy`)
- [x] P6.42 Correct the flow definitions (reference-period percent difference; ndy between periods)
- [x] P6.43 Price flow targets per period; fix the watcher's flow display
- [x] P6.44 Docs audit: correct the stale page claims and complete the `ws4.opt` docstrings
- [x] P6.45 Public-docstring audit and the `docstrings` dashboard gate
- [x] P6.46 Verify the flow definitions against the established specification
- [x] P6.47 Consolidate the repository's commit authorship and refresh the citations
- [x] P6.48 Documentation for human users: getting started, task guides, and an examples gallery

Deferred from P6, triaged in `notes/backlog.md`:

- (none outstanding: P6.6 is decided — adopted as a numba product-gather kernel, ~1.1× end-to-end;
  see `notes/design/ws4-performance.md` (WP6 status).)

Acceptance criteria:

- C5 30-year `simulate` under 1 s; 3-year `simulate` plus routing under 5 s.
- Patch accounts, edge contrast, and core area per year under 0.2 s.
- One optimizer objective evaluation on C5 under 50 ms (incremental).
- Near-linear scaling to 32+ cores; reproducibility preserved.

## Phase 7: Parity and the analyst workflow

Parent issue: #82
Branch: `feature/p7-parity`
Status: complete

Goal: make the replacement claim checkable and the tool comfortable to use all day: close the gaps the
Phase 6 close-out recorded, put the workspace in step with the tooling, and extend the documentation
where a new analyst needs it.

- [x] P7.1 Close the command-line gaps: `--weights` and `--iterations` (#83)
- [x] P7.2 Apply the `threads` setting and re-measure island scaling (#84)
- [x] P7.3 Ship a sample estate under `examples/` (#85)
- [x] P7.6 A patch target in a search misprices the classes (#88)
- [x] P7.4 Add the patch, route, and sweep notebooks, and a concepts section (#86)
- [x] P7.5 Patch performance under a dense harvest (#87)

Deferred from P7, triaged in `notes/backlog.md`:

- (none outstanding.)

Acceptance criteria:

- Both command-line gaps closed, with tests.
- `threads` applied, and the island scaling measured on an idle host.
- The sample estate used by at least one guide and one notebook.
- The docs build and the docstrings gate green, with the dashboard green at every commit.

## Phase 8: Verify the replacement claim

Parent issue: #90
Branch: `feature/p8-verify`
Status: complete

Goal: demonstrate the claim the project exists to support — that WS4 is a working replacement for the
established tool — instead of asserting it, by exercising WS4 against the reference implementation's
own outputs and against the figures the earlier phases recorded.

- [x] P8.1 Build a parity harness against the reference outputs (#91)
- [x] P8.2 Reproduce the C5 results from documented inputs (#92)
- [x] P8.3 Speed up the criterion series and the patch-state construction (#93)
- [x] P8.4 Measure island scaling on a controlled host (#94)
- [x] P8.5 Compare WS4's accounts against a reference report (#95)

Deferred from P8, triaged in `notes/backlog.md`:

- the accounts comparison against a reference report (#95): built, tested and documented, and blocked on
  an export from a licensed Windows run. Carried to Phase 9 and re-linked as a sub-issue of its parent
  at that launch.

Acceptance criteria:

- A parity comparison a reviewer can run and read, with the differences it found either fixed or
  explained.
- The C5 patch and flow results reproducible from inputs documented in the repository.
- The criterion-series work judged against the P7.5 baseline, with the measurement recorded.
- Island scaling measured with the host's load recorded, and the memory-traffic question answered.
- The dashboard green at every commit, with the docs and docstrings gates.

## Phase 9: Spatial performance and memory

Parent issue: #97
Branch: `feature/p9-memory`
Status: complete
Pull request: against `main`, carrying Phase 10 with it — Phase 10 was stacked on this branch and merged
into it (`b512cd9`) when the maintainer approved it, so the two phases reach `main` together.

Goal: act on what Phase 8 measured. P8.4 established that island scaling stops being near-linear because
of the memory hierarchy — not BLAS, not the per-process setup, not SMT, each excluded by measurement —
and found the concrete reason a shared dataset would not help as things stand: every process loads its
own copy before doing anything, and the simulator writes to the fragments frame it inherits.

- [x] P9.1 Share the dataset across worker processes (#98)
- [x] P9.2 Re-measure island scaling with the dataset shared (#99) — measured and rejected; #98 reverted
- [x] P9.3 Make the patch-state construction cheaper (#100) — the group topology is shared across years
- [x] P9.4 Stop rebuilding bounds in every curve gather (#101)
- [x] P9.5 Compare WS4's accounts against a reference report (#95, carried from P8) — **PASS** on both 2026 scenarios, 1,323 account-period values reproduced
- [x] P9.6 Put the package under the type gate (#102) — the gate checked 50 files, it now checks 93
- [x] P9.7 Check growth against the reference's own yields (#103) — 959 yield-curve points reproduced; one conflict in the sample's own files, recorded
- [x] P9.8 The matrix builder mis-attributes a split block's track (#110) — fixed; 30-45% on every managed/unmanaged account

Deferred from P9, triaged in `notes/backlog.md`:

- (none outstanding.)

Holding on an external input:

P9 stays **active** until P9.5 lands, rather than deferring it a second time. It needs an export from a
licensed Windows run of the reference: `schedule.csv` (one row per decision: block, treatment, year) and
`account_values.csv` (one row per account per period), replayed in WS4 by
`python scripts/acceptance.py --accounts-report <export> --accounts-dataset <compiled c5>`. The
comparison, the export specification and what it does *not* cover are in
`notes/design/ws4-parity-harness.md`. The sample to run it on is packaged beside the workspace as
`c5-sample-for-parity.zip` with 139 per-file digests in `c5-sample-for-parity.sha256`; the archive
verifies against them.

Acceptance criteria:

- The dataset is shared across workers, or there is a measured reason it cannot be.
- Island scaling re-measured at a recorded load, compared against P8.4's 17.7x at 55% efficiency.
- The patch-state and curve-gather costs judged against the P8.3 profile, with the measurements recorded.
- The dashboard green at every commit, with the docs and docstrings gates.

## Phase 10: Documentation and the API-first workflow

Parent issue: #104
Branch: `feature/p10-docs-api`
Status: complete
Pull request: #109, squash-merged as `b512cd9` into `feature/p9-memory`, the branch it was stacked on.
It reaches `main` with Phase 9's close-out, since the two are one line of history now.

Goal: serve the second audience in the gallery, and stop the gallery being able to lie. The prose for
the Python API exists; the examples do not — five of seven notebooks drive the command line — and the
notebooks' outputs are committed with ``nbsphinx_execute = "never"``, so nothing checks that what they
show is what the code does.

- [x] P10.1 An API-first walkthrough notebook (#105) — `examples/070_library_path`, executed
- [x] P10.2 Prove the gallery's outputs are current (#106) — `scripts/check_notebooks.py`, its own CI job
- [x] P10.3 Say which way in each example takes (#107)
- [x] P10.4 Price a periodic target over its period in the report (#108) — found by P10.1

Deferred from P10, triaged in `notes/backlog.md`:

- (none outstanding.)

Holding on a design question, recorded rather than fixed:

- **Flow targets in `report_targets.csv`** are still mis-reported: `target_status` prices every target as
  a level target over its period, while the objective prices a `flow` target as a per-period percent
  series. Measured in P10.4: an `ndy` target with `minimum: -1` over a series dropping 100 -> 60 is
  priced at **39.00** by the objective and reported as `met` with **0.00**. Fixing it means deciding
  what the report should show for a flow target, which is a design question; it is in
  `notes/backlog.md` with the numbers. The sample estate's own targets are level targets, so nothing
  shipped is affected.

Acceptance criteria:

- A complete API-first session runs as a notebook in the gallery, executed, linked from the API pages.
- A documented command re-executes the notebooks and reports drifted output, and it can fail.
- Every example states whether it is a command-line session or a library one.
- The dashboard green at every commit, with the docs and docstrings gates.

## Phase 11: The derived targets and the sample's own files

Parent issue: #112
Branch: `feature/p11-derived-targets`
Status: complete
Pull request: #119, squash-merged as `0d34412`.

Goal: close the gap between the accounts comparison passing and the replacement claim being whole.
Phase 9 verified WS4's plain account values against the 2026 reference on both of its scenarios and
named **178 reference targets it could not compare** — ratios, flow constraints, and patch size and
age-class distributions — because they are derived quantities rather than account values. Those are
what a spatial model is for. This phase gives them definitions on WS4's side, matches WS4's period
convention to the reference's, and repairs the three sample-side gaps Phase 9 uncovered.

- [x] P11.1 Match the reference's period convention (#113)
- [x] P11.2 Compare the derived targets: the ratios (#114)
- [x] P11.3 Compare the derived targets: the flow constraints (#115) — values matching the reference to four decimals; the report fixed
- [x] P11.4 Compare the derived targets: the patch size and age-class distributions (#116) — 630 cells over six quantities; the stops measured
- [x] P11.5 Give the routing parity check the model's mill set (#117)
- [x] P11.6 Retarget the growth check for the 2026 sample (#118)

Deferred from P11, triaged in `notes/backlog.md`:

- (none outstanding.)

Direction (maintainer, mid-phase): **verified parity first.** Match the reference's semantics and prove
it against its own reports; only from that base is WS4 free to redefine how something is calculated,
justified and documented, and a parity mode that enforces the reference's readings is the natural home
for those deliberate divergences.

Acceptance criteria:

- A target written the reference's way means the same thing in WS4, verified against the reference's own
  period values.
- Each family of derived targets is either compared and agreeing, or has a measured reason and a
  recorded definition gap.
- The routing parity check compares against the model's actual destinations.
- The growth check reads the 2026 sample's shape and passes on it.
- The dashboard green at every commit, with the docs and docstrings gates.

## Phase 12: Spatial decision match

Parent issue: #120
Branch: `feature/p12-spatial-decisions`
Status: complete

Close-out report: `notes/reports/p12-closeout.md`.

Goal: take the replacement claim from "the account values and the routes match" to "the **spatial
decisions** match". Phase 11 verified the values — 1,383 account-period and flow values reproduced on
both 2026 scenarios, routing parity on all 25,134 pairs, 959 yield-curve points, and a patch family
compared over 630 cells — and named the places where the reference makes a decision WS4 does not, each
measured: a patch criterion cannot be a product, the reference's mill products are allocated by its own
policy rather than WS4's least-cost routing, and the five `attractor` cells report a quantity WS4 does
not have.

- [x] P12.1 A patch criterion can be a product (#121) — refused with its reason measured; the real fix is the treatment's timeline
- [x] P12.2 The reference's destination policy for mill products (#122) — its declared destinations, then least haul cost; the delivery target left to the parity mode
- [x] P12.3 Report the route accounts over the model's periods (#123) — the report folds into the model's periods, per destination too
- [x] P12.4 The attractor sub-account as the reference defines it (#124) — established as a per-patch quantile the export does not determine; refused, not faked
- [x] P12.5 A Patchworks-parity mode, with traffic-weighted maintenance behind it (#125) — parity by default, one named divergence, its effect measured
- [x] P12.6 Compare the patch components against a reference membership export (#126) — the comparison is built and tested, WS4 states its own components, and the class aggregates are recorded as the ceiling: the reference cannot export membership

Deferred from P12, triaged in `notes/backlog.md`:

- The patch criterion on the treatment's own timeline, patch membership (the ceiling: this reference
  cannot state it), the reference's Mill 1 delivery target, what its route report `LENGTH` counts, and
  the route report's distance unit. Each names its blocker.

Acceptance criteria:

- The reference's harvested patch family is compared, or has a measured reason it cannot be.
- The mill products' split is decided the same way in both tools, and the route ratios compared.
- The route report states the model's period width, and its columns are comparable per period.
- The attractor is reported as the reference defines it, or the difference is measured.
- A parity mode exists that enforces the reference's readings, with each deliberate divergence named and
  its effect documented.
- The dashboard green at every commit, with the docs and docstrings gates.

## Phase 13: The reference's remaining readings

Parent issue: #128
Branch: `feature/p13-reference-readings`
Status: complete

Goal: close the parity items P12 deferred — each one either implemented, or refused again with a sharper
measurement. They are the places where the reference's reading is known to differ *and* the comparison is
blocked on something WS4 computes: the patch criterion on the **treatment's own timeline** (the harvested
family is 28 of its 63 patch targets, and its values land ten years late), the reference's **Mill 1
delivery target** (what is left of its mill-product split), and the route report's **distance unit**. Two
further items cannot be closed against this reference and are recorded rather than tasked: patch
**membership** (the ceiling P12.6 established) and what its route report **`LENGTH`** counts, where two
more readings of the export have been ruled out.

- [x] P13.1 A patch criterion that is a product, on the treatment's own timeline (#129)
- [x] P13.2 The reference's delivery target for its mill products (#131) — implemented and measured not
  to close the split: its numbers are a search outcome under soft bounds, and WS4's rule is already
  91.7% of the way there — the mechanism implemented and the harvested family compared, agreeing in aggregate (area 0.92, count 1.48) and accepted; 28 of the reference's 63 patch targets are now comparable

Acceptance criteria:

- The harvested patch family is compared and agreeing, or has a measured reason it cannot be, with a
  feature criterion's patch accounts unchanged throughout.
- WS4's mill products are decided the way the reference decides them, or the difference is named with its
  measurement, and the route ratios are compared or their remaining gap named.
- The route report states its distance in a unit it names.
- The dashboard green at every commit, with the docs and docstrings gates.

## Phase 14: Optimizer search for aggregate targets

Parent issue: #133
Branch: `feature/p14-optimizer-seeding`
Status: complete

A second phase is active while P13's last item (the route report's distance unit) waits on a maintainer
decision: the maintainer directed this work, and it is not P13's subject.

Goal: make the optimizer find **aggregate, narrow-window treatment targets** — a treatment offered on few
blocks in few years, a floor on a product account, and a ceiling on a cost account. On the TSA23
fuel-treatment instance a trivial greedy reaches **penalty 0** where `ws4 optimize` reaches **15,758**
with 335 ha treated against a 16,000 ha floor and a $200M ceiling, because the generic operators move one
random block at a time and ~290 treatment moves are a needle in a haystack. `warm_start=True` seeds every
block's first candidate chain, which ignores the ceiling and over-schedules. One measured defect is in the
way: `--time-limit` is accepted and never read.

- [x] P14.1 A greedy, constraint-aware initial schedule (#134)
- [x] P14.2 Make --time-limit do what it says (#136) — enforced in the four solvers, refused when
  malformed, and reported as `time_limit_reached`

Acceptance criteria:

- On a small synthetic model with an aggregate account floor and a cost-account ceiling, the optimizer
  reaches the floor without breaching the ceiling where the current behaviour does not, and a test
  exercises exactly that, failing at the commit before the change.
- The mechanism names no model, no account label, and no treatment.
- No regression in the parity acceptance checks, and `python scripts/dashboard.py` green.
- The TSA23 instance is not on this machine, so that criterion is left to the maintainer with the recipe.

## Phase 15: A spread-connectivity account

Parent issue: #138
Branch: `feature/p15-spread-connectivity`
Status: complete

Goal: a spatial account that measures **how fragmented the fuel body a fire could run through is**, so a
fuel-treatment schedule can be optimized against fire-spread response inside WS4. The patch-size
accounts cannot carry it: on equal-area patterns a wind-perpendicular barrier burns least (19,640 ha)
yet has the largest large-patch share (40.2%), so a large-patch target penalizes the arrangement that
works.

- [x] P15.1 The spread-connectivity account and its synthetic oracle — the compartment over the fast edges, an oracle where the patch-size account is blind (same largest patch) while a full-span band fragments (210 ha) and a partial one does not (450 ha), and the rework that followed running the real bridge instance
- [x] P15.2 Wire it into the simulator and the optimizer — per-year in a run, whole-schedule in the optimizer, and declarable from the CLI
- [x] P15.3 Document it, and state what the bridge test still has to confirm — `docs/reference/spatial.rst`, `simulator.rst`, `optimizer.rst`, and the design note

Acceptance: a synthetic test where the patch-size account cannot rank two equal-area full-span bands,
while the compartment measure separates a full-span band from a partial one. The bridge clause is
**withdrawn**: the compartment did order the patterns as the fire model did at its original 177,088 ha
treatment, but a matched-footprint rerun at the ~54,000 ha WS4 can treat reverses the mean order and
finds the gaps inside seed noise (P16.1, `notes/reports/p16-bridge-matched.md`). The account remains a
defined fragmentation metric with no demonstrated fire-response relationship at that footprint.

What the bridge cannot yet settle, and the phase reports rather than claims:

- the fire model treats 177,088 ha of whole scheduled blocks, while WS4's FT product reaches ~46,600 ha
  of managed fragments — the two sides are not the same intervention;
- the fire spread between patterns is 3%, on one stochastic seed;
- the directed reading that the first oracle pinned does not survive the real map (its largest
  component was a boundary corridor common to all three patterns);
- an orientation-aware measure needs anisotropic rates and a burn duration, which is a fire model
  rather than an account.

## Phase 16: The bridge at the same footprint

Parent issue: #141
Branch: `feature/p16-bridge-matched`
Status: complete

Goal: close the two gaps P15 left. First, the bridge ranking was measured on a different
intervention: the fire model treats 177,088 ha of whole scheduled blocks, while WS4's FT product
reaches about 46,600 ha of managed fragments. Repeat the fire model on the WS4-treated masks across
five seeds and report whether the ranking survives. Second, the product table can carry the same
`(track, treatment, label)` key more than once; the simulator records every row, so the account is
multiplied — 4.0000 times for `product.Treated.managed.FT` in the TSA23 FT dataset, and two to four
times for the SpeciesProp, Yield and HarvestedVolume families. Make the builder emit one row per key
and curve, and make the loader say so when a dataset does not.

- [x] P16.1 Run the fire model on the WS4-treated masks across five seeds — done locally with the
  instance's own functions: five seeds per pattern, 54,368 / 55,837 / 53,697 ha treated. The published
  ranking **does not survive**; the mean order reverses and the largest gap (0.38%) is inside the seed
  range (15%). Report: `notes/reports/p16-bridge-matched.md`. The independent rerun in
  `UBC-FRESH/femic-tsa23-instance` #11 reproduces all fifteen values to four decimals.
- [x] P16.2 One product row per `(track, treatment, label)` and curve, and a loader that names a
  dataset that repeats one — the builder drops exact duplicates and keeps a repeated key with
  different curves (a sum of components); `Simulator.from_dataset` warns with the count and the
  affected labels; `ws4/model/checks.py` and `tests/test_dataset_checks.py` pin both.
- [x] P16.3 Record the account's final scope — the compartment over the fast edges, direction in the
  cone, and the orientation limit, in `docs/reference/spatial.rst` and the design note.

Acceptance: the matched-footprint ranking across seeds, a dataset with a repeated product row that
cannot be simulated without a named warning, a fresh compile with no repeated row, and the dashboard
green.

## Phase 17: Roads opened to the period

Parent issue: #145
Branch: `feature/p17-opened-roads`
Status: complete

Goal: route each period over the roads that exist in it. The reference routes only through segments
built on or before the current period and builds new ones during the solve to reach the blocks it
selects; WS4 routes over the whole planned network, using 2.6× (MILL 1) and 3.3× (MILL 2) the road the
reference reports while hauling cheaper. Per-segment parity is not required, but the accounting —
`LENGTH`, `BUILTLENGTH`, build expense, maintenance and haul — should match as closely as the model
allows. **A build unit cost of 0 is a hard-coded trigger to build in period 1**, not a marker of an
existing road. The model therefore starts with no opened segment, opens a planned segment when a
selected block first needs it, and books a zero-cost segment's build at the first period it is needed;
the initial open set is a parameter fitted against the reference's period 1 (`LENGTH` 1,149,647,
`BUILTLENGTH` 732,073, `BUILD_EXPENSE` 3,660,367 — so the 24,273 zero-cost segments totaling 4.4M m are
not all built then).

- [x] P17.1 Openness and routing — an opened set initialised from the existing segments; routes over it;
  the least-haul full-network path opens planned segments on demand; caches keyed by the open version.
- [x] P17.2 Accounting — `BUILTLENGTH` charged when opened, `LENGTH` over opened segments used,
  maintenance once per used segment per period; the 2026 sample compared per period.
- [x] P17.3 Tests — a synthetic existing road plus a block beyond it; one build charged once, reused next
  period; an opened road preferred over a cheaper unopened one.
- [x] P17.4 Measure and record — the per-period ratios and the early build spike against the reference.

- [x] P17.5 The maintenance charge — the ledger charged it per year and the report summed the period;
  the reference charges once per period. Charging once over the period's union gives **1,052,489**
  against the reference's 1,126,465 (0.93×), where the per-year sum was 3,622,033 (3.22×). The charge is
  booked in the first year of the period in which the segment is used.
- [x] P17.6 The road/haul trade-off — measured: build cost **per metre is identical** (5.00 both), the
  reference builds 1.9× more; WS4 hauls 22% farther but on roads 0.46× the cost per unit-km. It is a
  **model-objective difference** (WS4 minimises haul over roads that exist; the reference solves the
  road set and assignment jointly), recorded as the second named divergence rather than tuned with an
  uncalibrated road price. Report: `notes/reports/p17-tradeoff.md`. The route report's
  `AVERAGEHAULDIST` is now in kilometres, closing the last P13 item.

Acceptance: the tests fail on whole-network routing and pass on opened routing; the 2026 `LENGTH` ratio
moves toward 1 with an early `BUILTLENGTH` spike; the remaining gap is measured; dashboard green. **The
first measurement is in `notes/reports/p17-opened-roads.md`:** dating halves the period-1 build expense
but moves `LENGTH` only 4.5%, so P17.5 is the remaining lever and the phase stays active.

## Phase 18: A graphical web front end

Parent issue: #146
Branch: `feature/p18-web-frontend`
Status: complete

Goal: a browser front end over the same artefacts the CLI writes — the compiled dataset, the schedule,
the account values, the route, patch and spread reports, the run summary — with a map, a period selector,
a targets panel and reports. Four skins (model builder, scenario analyst, scenario browser, reviewer) are
manifests over one application, not forks. The reference UI's layout is the inspiration: a layer tree with
grouped legends, a period strip, and Legend/Targets/Reports/Comparisons tabs; treatment maps separate the
current period from the cumulative total.

- [x] P18.1 The service surface — optional `ws4[web]` (FastAPI), artefacts as the contract, SSE for live
  incumbent values, targets round-tripping the optimizer's own YAML.
- [x] P18.2 The map shell — **first cut live**: a dependency-free SVG shell over the service, with a run
  selector, year control from the schedule, treated/untreated layers with counts, click selection,
  wheel-zoom/pan, and the Legend/Targets/Reports tabs. **First slice of the layer tree:** current and
  cumulative treatments, patch size classes from `patch_membership.csv`, and a grouped tree that
  names roads and spread compartments as unavailable. **Block polygons:** the map now uses the
  simplified source `blocks.shp` layer, with boundary strokes, solid/hatched fills and per-patch
  colours; the service caches the geometry, and live schedules update only the changed blocks.
  Source attributes (compartment, THEME2, THEME5, MartStrata, LMU) drive an optional base-colour
  mode with a category legend. An optional **source access-road overlay** reads `--roads` and draws
  the access network. P19.1 and P19.2 add the model spread-compartment membership and the run's
  used-road overlay; P19.4 adds MapLibre and the basemap, with the SVG shell kept as the fallback.
- [x] P18.3 Targets — **live**: a table per account and period with editable min/max/weights, a save
  that validates through the optimizer's loader, the realized value from the selected run's own CSV
  with a met/below/above status, and a **Run search** action that starts the optimizer behind
  ``--allow-runs``, streams progress over SSE, and refreshes the run when the summary lands. The
  **On** toggle writes ``active`` to the YAML; an inactive target is reported as ``inactive`` but not
  priced by the objective or the incremental evaluator.
- [x] P18.4 Reports — **live**: the report tree from the run directory, a CSV preview table, direct
  links for HTML/PNG, a named standard-report list (account/target/route/patch/spread/network/
  schedule), and a **Build a report** form over accounts and years with a CSV export.
- [x] P18.5 Skins — **live**: four checked manifests (`model-builder`, `scenario-analyst`,
  `scenario-browser`, `reviewer`), served at `/api/skins`, a selector in the shell, panel/layer hiding,
  and the read-only rule enforced in the loader (a read-only skin cannot carry a mutating action).
- [x] P18.6 Comparison — two runs side by side, map and account deltas, target status. The Compare
  tab reads both runs through the existing map, accounts and targets endpoints; the map colors
  A-only/B-only/both, the target table shows each run's period value and status, and the account
  table is sorted by absolute delta and filterable.

Acceptance: a session loads a dataset and run, shows the source-layered families and moves through the
horizon; a target edit round-trips and a re-solve matches the CLI's penalty; a report renders from the
run's CSV; the reviewer skin cannot edit; the CLI is unchanged without the extra; the dashboard is
green; the design is recorded before the first UI line. Close-out report:
`notes/reports/p18-closeout.md`; the model-derived layers are recorded in `notes/backlog.md`.

## Phase 19: Model-derived spatial layers and map scale

Parent issue: #161
Branch: `feature/p19-spatial-layers`
Status: complete

Goal: finish the model-derived spatial layers the P18 close-out deferred, and keep the map usable at
scale. The source polygons, source compartments and source access roads already ship; this phase adds
what the model produces.

- [x] P19.1 **Spread-compartment membership.** Write `spread_membership.csv` from the
  spread-connectivity account (year, account, compartment, class, block, area, component area); serve
  it as `layer=compartments`; add the model spread layer to the layer tree with class checkboxes and
  an account selector. This is the account independently reproduced in thesis #13.
- [x] P19.2 **The run's used-road geometry/use.** Write the route model's segment geometry and the
  period's opened/used segments; serve a used-roads overlay distinct from the source access layer.
- [x] P19.3 **Stability stopping criterion.** Stop a continuous search after a configurable number of
  iterations without incumbent improvement; expose it in the player and record it in the summary.
- [x] P19.4 **Map scale.** Move the polygon/road shell to MapLibre (or an equivalent) when the
  feature count or a basemap demands it, with the layer tree contracts unchanged.
- [x] P19.5 **Period map control.** Fold years by the targets' ``period_width``, label the map with
  the period and its year range, send the period range to the current/cumulative layers, and page
  with left/right arrow keys. This is the period control the P18 design named.
- [x] P19.6 **Resizable assistant pane.** A drag bar sizes the lower-left assistant, persisted in
  local storage and reset by double-click, so a conversation can use more of the sidebar.

Acceptance: a spread run writes the membership and the layer renders it; a route run writes segment
geometry/use; a stability stop writes the usual summary and names the criterion; the dashboard is
green on every merge; source layers are never mislabelled as model layers.

## Phase 20: Production map serving

Parent issue: #183
Branch: `feature/p20-map-lod`
Status: complete

Goal: keep the map usable on real management units by loading only the current viewport and only the
detail that zoom requires, instead of one full-management-unit GeoJSON payload.

- [x] P20.1 Add viewport bbox and zoom LOD to the map endpoint and UI (#184)
- [x] P20.2 Add the MVT tile endpoint and tile cache (#186)
- [x] P20.3 Add the MapLibre vector source and validate it in a browser (#187)
- [x] P20.4 Add the durable tile cache and 1M-fragment scale gate (#188)
- [x] P20.5 Close out production map serving (#189)
- [x] P20.6 Restore exact block geometry at detail zooms (#197)

Acceptance: a low-zoom request returns compact centroids, a high-zoom bbox request returns only the
visible blocks, the front-end reloads on `moveend` without a loop, and the TSA 46 initial payload is
below 20 MB.


## Phase 21: Search quality and validation

Parent issue: #190
Branch: `feature/p21-search-quality`
Status: complete

Goal: make the optimizer's quality measurable and improve it with small, evidence-backed changes.

- [x] P21.1 Add search reversion to SA, tabu, and ILS (#191)
- [x] P21.2 Add the multi-seed and multi-engine validation harness (#192)
- [x] P21.3 Add the target sensitivity report (#193)
- [x] P21.4 Add a threshold-accepting engine (#194)

Acceptance:

- `--reversion N` resets the current solution to the best every N accepted moves and the summary records it.
- `validate-search` reports best/mean/median/worst, standard deviation, feasibility rate, and the MIP gap when enabled.
- The sensitivity report names binding targets, slack, and the marginal effect of relaxing each target.
- The threshold engine shares the existing operators and evaluator.
- `python scripts/dashboard.py` is green.

## Phase 22: Map operations

Parent issue: #198
Branch: `feature/p22-map-ops`
Status: complete

Goal: make production map serving operationally repeatable: pre-warm the durable tile cache, prove the
service works behind a path prefix, and measure the 1M-fragment cold-build memory.

- [x] P22.1 Add the durable tile-cache pre-warm command (#199)
- [x] P22.2 Add the path-prefix deployment check (#200)
- [x] P22.3 Add the 1M-fragment peak-RSS profile and budget (#201)

Acceptance:

- A pre-warm run writes durable tiles and reports hits, misses, bytes, and time.
- The path-prefix check serves `/prefix/`, static assets, the API, and a tile.
- The 1M-fragment benchmark reports peak RSS and enforces the recorded budget.
- `python scripts/dashboard.py` is green.

## Phase 23: Accounts and target activation

Parent issue: #206
Branch: `feature/p23-target-browser`
Status: complete

Goal: let a user discover every account the run reports and activate any of them as an objective target
without knowing the account vocabulary in advance.

- [x] P23.1 Web UI: navigate every account and activate any as a target (#195)
  - [x] Read the run's account catalogue instead of a hard-coded list
  - [x] Group and search account names on their `.` segments
  - [x] Show the last value, level/flow, and existing-target state
  - [x] Add and remove targets through `/api/targets.json`
- [x] P23.2 Make Solve continuous and remove the media controls (#224)
- [x] P23.3 Fit the MapLibre view to the configured geometry (#226)
- [x] P23.4 Show current objective and accepted moves in the run panel (#232)

Acceptance:

- A user can find an account by substring and add a minimum, maximum, or both.
- Every account in the run's `account_values.csv` is reachable.
- The new target is written to the targets YAML and appears in the Targets table.
- An already-targeted account is visibly marked.
- `python scripts/dashboard.py` is green.

## Phase 24: Search portfolio and multi-objective

Parent issue: #207
Branch: `feature/p24-search-portfolio`
Status: complete

Goal: make the search's quality visible across objectives and tuned configurations: keep an elite
archive, run a portfolio over target-weight vectors to produce a Pareto front, add a repeatable
tuner, and expose true LP dual/reduced-cost sensitivity for the linear subset.

- [x] P24.1 Add the elite archive and Pareto front (#208)
- [x] P24.2 Add the portfolio runner over target-weight vectors (#209)
- [x] P24.3 Add the grid/random tuner (#210)
- [x] P24.4 Add LP dual and reduced-cost sensitivity (#211)

Acceptance:

- An archive keeps nondominated elites under named max/min metrics and exports schedules.
- A portfolio run varies target weights, records every member, and writes a front table.
- A tuner run ranks configurations by a stated budget and seed set.
- The LP relaxation reports finite target duals and option reduced costs on a small instance.
- `python scripts/dashboard.py` is green.

## Phase 25: Constraint repair and flow ceilings

Parent issue: #214
Branch: `feature/p25-constraints`
Status: complete

Goal: make hard feasibility explicit and auditable: let a run reject or repair infeasible
moves instead of only pricing them, report what happened, and add a constructive
binary-search flow ceiling under the active spatial rules.

- [x] P25.1 Add the constraint strategy guard and per-strategy counts (#215)
- [x] P25.2 Add the feasibility summary block and constraint report (#216)
- [x] P25.3 Add the binary-search flow-ceiling command (#217)

Acceptance:

- `reject` and `repair` produce zero spatial violations on a constrained fixture.
- `penalize` behavior is unchanged, and an unknown strategy fails before the search.
- The summary records the strategy, proposed/rejected/repaired counts, and final feasibility.
- `scripts/max_flow.py` writes the ceiling, probe log, and best feasible schedule.
- `python scripts/dashboard.py` is green.

## Phase 26: Reproducibility and data quality

Parent issue: #219
Branch: `feature/p26-repro-quality`
Status: complete

Goal: make every run reproducible and its data limitations visible: write a complete run manifest,
summarize dataset quality and known gaps, and compare scenarios over the same landscape.

- [x] P26.1 Add the run manifest (#220)
- [x] P26.2 Add the data-quality block and report (#221)
- [x] P26.3 Add scenario comparison (#222)

Acceptance:

- Every run writes `run_manifest.json` with code, dataset, config, seeds, environment, and a
  reproduce command.
- Every run writes `data_quality.json` and a summary block that names checks and unknowns.
- `scripts/compare_scenarios.py` compares labelled runs and writes JSON/Markdown/CSV.
- `python scripts/dashboard.py` is green.

## Phase 27: Goal normalization and priority tiers

Parent issue: #227
Branch: `feature/p27-normalization`
Status: complete

Goal: make target weights comparable across goals: opt-in automatic normalization, priority
tiers, and raw/normalized deviation reporting while keeping the current weighted objective as
the default.

- [x] P27.1 Add automatic normalization and the scale report (#228)
- [x] P27.2 Add priority tiers and the priority-aware objective (#229)
- [x] P27.3 Report normalized deviations in the run and scenario tables (#230)

Acceptance:

- A target can set `normalization: auto`; the normalized penalty and scale are reported.
- Targets with different `priority` values use the priority-aware objective; default targets do not.
- Existing targets produce the same objective and report values.
- `python scripts/dashboard.py` is green.

## Phase 28: Inventory and flow ceilings

Parent issue: #233
Branch: `feature/p28-inventory`
Status: complete

Goal: make closing inventory and flow ceilings first-class report surfaces: label level/flow
targets, emit the final inventory, add an NDY/even constraint to the flow-ceiling probe, and
carry both through scenario comparison.

- [x] P28.1 Add target kind and the ending-inventory report (#234)
- [x] P28.2 Add the NDY/even flow-ceiling probe (#235)
- [x] P28.3 Compare ending inventory and flow across scenarios (#236)

Acceptance:

- `report_targets.csv` names level and flow targets; `ending_inventory.csv` and a summary block
  report the final values.
- A max-flow probe can require NDY or even flow and reports the worst change and feasibility.
- Scenario comparison carries ending inventory and flow status.
- `python scripts/dashboard.py` is green.

## Phase 29: MIP lane and exact small-instance validation

Parent issue: #238
Branch: `feature/p29-mip`
Status: complete

Goal: close the optimality loop on small instances: solve the option-selection model exactly,
compare it with the heuristic under the same targets, and carry LP/MIP gaps into validation and
scenario reports.

- [x] P29.1 Add the option-model MIP lane (#239)
- [x] P29.2 Add exact-vs-heuristic validation (#240)
- [x] P29.3 Carry LP/MIP gaps into reports (#241)

Acceptance:

- `ws4 solve-mip` writes a schedule, summary, target report, and explicit model status.
- The exact-vs-heuristic report compares actual target penalties and names the gap.
- `--lp-bound` records the LP bound and gap; scenario runs carry bound/gap fields.
- `python scripts/dashboard.py` is green.

## Phase 30: Live run surfaces

Parent issue: #242
Branch: `feature/p30-live-surfaces`
Status: complete

Goal: make the browser's live run view truthful for every solver path, and close the small
target-editor and report-surface gaps left by the P23 dogfood.

- [x] P30.1 Emit live snapshots from non-delta solvers (#243)
  - [x] Add the snapshot callback to the problem and whole-schedule solvers
  - [x] Wire the engine's account-value snapshot
  - [x] Add a solver test and a c5 live-stream check
- [x] P30.2 Complete the target editor fields (#247)
  - [x] Add `kind` to the target rows and strip it on save
  - [x] Add a compact detail line for normalization, priority, kind, and notes
  - [x] Make the run controls sticky
  - [x] Extend the target-browser check and backend tests
- [x] P30.3 Surface ending inventory and flow status (#248)
  - [x] Add the ending-inventory card and standard report entry
  - [x] Add the Compare ending-inventory table
  - [x] Add Kind to the Compare target table
- [x] P30.4 Handle legacy year/period runs (#255)
  - [x] Add the alias in the shared CSV reader
  - [x] Preserve the legacy year label
  - [x] Add an endpoint test for a legacy run

Acceptance:

- A c5 patch/route run updates its map and target cards before completion.
- The target table exposes normalization and priority; kind and notes follow.
- P28 reports appear in the run and comparison surfaces.
- A legacy run is refused or normalized with a specific message.
- `python scripts/dashboard.py` is green.

## Phase 31: Comparison map over MVT

Parent issue: #257
Branch: `feature/p31-compare-map`
Status: complete

Goal: render the Compare map from one vector tile carrying A, B, and both flags, so
two large runs no longer fetch both full GeoJSON viewports.

- [x] P31.1 Add compare MVT tiles and the vector compare view (#258)
  - [x] Add the compare tile and stats endpoints
  - [x] Use the vector source and a compare paint expression
  - [x] Pass the compare flag into block details
  - [x] Verify on c5 and keep the report tables ahead of the map

Acceptance:

- Compare requests MVT tiles, not the full A/B GeoJSON.
- A-only, B-only, and both use the existing compare colors.
- The summary counts come from compare-stats.
- `python scripts/dashboard.py` is green.

## Phase 32: Dataset provenance and limitations

Parent issue: #249
Branch: `feature/p32-provenance`
Status: complete

Goal: turn the P26 data-quality block from `unknown` into a reviewable provenance record for the
GBR instances: define a dataset provenance sidecar, expose it through `ws4 quality`, apply it to
TSA 46 and TSA 47, and publish the model limitations those records imply.

- [x] P32.1 Add the provenance sidecar and `ws4 quality` (#250)
- [x] P32.2 Apply the GBR provenance records and verify the P26 report (#251)
- [x] P32.3 Publish the model-limitations page and links (#252)

Acceptance:

- A dataset with a valid sidecar reports `ok`; a missing sidecar remains `unknown`.
- `ws4 quality --check` fails on a missing or invalid sidecar.
- TSA 46 and TSA 47 reports name inventory vintage, curve provenance, THLB provenance, and
  explicitly unknown imputation/coverage fields.
- The limitations page is linked from the provenance output and docs.

## Phase 33: Search artifact browser

Parent issue: #261
Branch: `feature/p33-search-ui`
Status: complete

Goal: give the portfolio, tuner, and LP artifacts a read-only browser surface over the
runs root.

- [x] P33.1 Add the Search artifacts tab (#262)
  - [x] Discover portfolio/tuning/LP artifacts under the runs root
  - [x] Render portfolio members/front and tuner ranking
  - [x] Add the search panel to every skin
  - [x] Verify on c5 and document the CLI launch path

Acceptance:

- A portfolio artifact shows members, objective, metrics, and the front.
- A tuning artifact shows the ranked candidates, best/median, and parameters.
- No artifacts shows a clear empty state and the CLI command to create one.
- `python scripts/dashboard.py` is green.

## Phase 34: Search launcher

Parent issue: #265
Branch: `feature/p34-search-launch`
Status: complete

Goal: let the Search tab start a portfolio or tuner job, watch it, and open the result.

- [x] P34.1 Add portfolio and tuner launchers (#266)
  - [x] Add portfolio/tuner launch endpoints under --allow-runs
  - [x] Add the status endpoint and console tail
  - [x] Add the Search tab forms
  - [x] Verify with a short c5 artifact
- [x] P34.2 Add cancellation and a bounded job list (#272)
  - [x] Add the stop endpoint and process termination
  - [x] Prune the job list on launch and completion
  - [x] Add the Search tab stop/list controls
  - [x] Add endpoint tests and verify on c5

Acceptance:

- A launcher writes a directory under the runs root and returns its id.
- Status reports running, done, or failed.
- A finished job opens in the artifact table.
- `python scripts/dashboard.py` is green.

## Phase 35: Instance provenance adoption

Parent issue: #267
Branch: `feature/p35-provenance`
Status: complete

Goal: make the P32 provenance result reproducible in the GBR instance repositories: track the
sidecar, apply it after the matrix build, link the limitations page, and gate the build with
`ws4 quality --check`.

- [x] P35.1 Track the sidecars and apply/check hook (#268)
- [x] P35.2 Link the limitations page in both instance docs (#269)
- [x] P35.3 Gate the full build with `ws4 quality --check` (#270)

Acceptance:

- A fresh build copies `data_quality.yaml` beside the matrix and passes the quality check.
- Both instance docs link the limitations page.
- The build exits non-zero when provenance is missing or invalid.
- `python scripts/dashboard.py` is green.

## Phase 36: Workflow conformance

Parent issue: #273
Branch: `feature/p36-conformance`
Status: complete

Goal: reconcile the P30-P34 planning surfaces after the UI work: exact issue templates,
one parent per phase, one child per task, close-out reports for completed phases, and
consistent roadmap/changelog statuses.

- [x] P36.1 Reconcile the P30-P34 planning surfaces (#274)
  - [x] Audit and reformat the affected parent and task issues
  - [x] Reopen P34 and add P34.2 as a child
  - [x] Write P31 and P33 close-out reports
  - [x] Sync roadmap and changelog
  - [x] Run the dashboard and read back the planning surfaces

Acceptance:

- The affected issues match the phase/task templates.
- P34 is active with P34.2 planned and linked.
- P31 and P33 have reports; P30's report reflects its merge.
- The roadmap/changelog statuses agree with merged state.
- `python scripts/dashboard.py` is green.


## Phase 37: FreshForge provenance gate

Parent issue: #278
Branch: `feature/p37-provenance-gate`
Status: complete

Goal: make the FreshForge lane enforce the P35 provenance gate: add `ws4 quality --sidecar`,
add a `femic.ws4_quality` provider, and wire it into both GBR instance workflows after
validation.

- [x] P37.1 Add `ws4 quality --sidecar` (#279)
- [x] P37.2 Add the `femic.ws4_quality` provider (#280)
- [x] P37.3 Wire both instance workflows and docs (#281)

Acceptance:

- `ws4 quality --sidecar PATH --check` installs the sidecar and gates the report.
- `femic.ws4_quality` builds the install/check command and is covered by a provider test.
- Both instance workflows add the node after validation and name the gate in docs.

## Phase 38: Instance FreshForge provider execution

Parent issue: #287
Branch: `feature/p38-provider`
Status: complete

Goal: make the GBR FreshForge workflows executable: package `tsa46.ws4` and `tsa47.ws4` providers with
the build, validate, schedule, and simulate nodes the workflows reference, then validate the graphs.

- [x] P38.1 Package the TSA 46 provider and tests (#288)
- [x] P38.2 Package the TSA 47 provider and tests (#289)
- [x] P38.3 Validate both workflows end to end (#290)

Acceptance:

- Each instance exposes its `tsaXX.ws4` provider through an entry point.
- The provider builds the expected commands for every workflow node.
- FreshForge validation resolves every node in both workflows.
- `python scripts/dashboard.py` is green in both instances.
## Phase 39: Account browser polish

Parent issue: #293
Branch: `feature/p39-account-polish`
Status: complete

Goal: finish the account browser and target-period labels so a user can read the full
account name, see search counts, navigate by keyboard, and distinguish the optimizer's
target period from the map's year range.

- [x] P39.1 Complete the account browser and period labels (#294)
  - [x] Render full names and the search count
  - [x] Add Enter/arrow navigation
  - [x] Change period labels to year ranges and the target header
  - [x] Add/update tests and browser verification
  - [x] Update the web reference and changelog

Acceptance:

- Full account names are visible.
- Search reports matched/total counts.
- The tree is keyboard-navigable.
- Map labels use year ranges; target rows say "Target period".
- `python scripts/dashboard.py` is green.

## Phase 40: Bounded provider workflow execution

Parent issue: #297
Branch: `feature/p40-smoke`
Status: complete

Goal: execute the provider graph on a bounded existing matrix, not only validate it: add a smoke
workflow from validate through provenance, schedule, and simulate, add a runner that registers the
local providers, and record the commands and artifacts.

- [x] P40.1 Add the smoke workflow and runner (#298)
- [x] P40.2 Execute both smoke runs and record evidence (#299)
- [x] P40.3 Document the smoke command and gate (#300)

Acceptance:

- Both smoke graphs execute every selected node successfully.
- The provenance node passes on the existing sidecar.
- The schedule and one-year simulation artifacts exist.
- The evidence JSON names the commands, statuses, and artifacts.

## Phase 41: Provider smoke in CI

Parent issue: #303
Branch: `feature/p41-ci-smoke`
Status: complete

Goal: run the provider graph automatically: add a tiny fixture build, pin the provider
environment, execute the full build → validate → provenance → schedule → simulate chain in each
instance's CI, and upload the evidence.

- [x] P41.1 Add the fixture and CI smoke workflow (#304)
- [x] P41.2 Pin the provider environment and run the smoke (#305)
- [x] P41.3 Upload evidence and document the gate (#306)

Acceptance:

- The CI smoke includes `build_dataset`, validate, provenance, schedule, and simulate.
- Every node succeeds on the tiny fixture.
- The evidence JSON is uploaded as a CI artifact.
## Phase 42: Target operations

Parent issue: #308
Branch: `feature/p42-target-ops`
Status: complete

Goal: add several accounts in one pass and make target replacement safer to review.

- [x] P42.1 Add multi-account target creation (#309)
  - [x] Add multi-select state and tree styling
  - [x] Show the selected-account summary
  - [x] Build one row per selected account
  - [x] Add browser verification
- [x] P42.2 Add target validation and a pre-save backup (#310)
  - [x] Add the browser validation helper
  - [x] Validate Add target and Save targets
  - [x] Write `targets.yaml.bak`
  - [x] Add endpoint and browser tests

Acceptance:

- Two or more accounts can be added in one save.
- Duplicate and invalid targets are blocked with named messages.
- The previous YAML is preserved as a backup.
- `python scripts/dashboard.py` is green.

## Phase 43: Search artifact depth

Parent issue: #330
Branch: `feature/p43-search-depth`
Status: complete

Goal: turn the Search tab into a review surface for Pareto members, LP sensitivity, and
failed runs, with safe artifact downloads.

- [x] P43.1 Pareto member drilldown and artifact downloads (#331)
  - [x] Artifact-relative paths and safe file endpoint
  - [x] Member detail panel
  - [x] Downloads for schedule/targets/front/report
- [x] P43.2 LP sensitivity view (#332)
  - [x] Discover `lp_sensitivity.json`
  - [x] Dual table
  - [x] Reduced-cost table
- [x] P43.3 Failure and metadata view (#333)
  - [x] Failure counts and error text
  - [x] Console link
  - [x] Budget/seeds/mode metadata

Acceptance:

- Front members are inspectable and downloadable.
- LP duals and reduced costs are readable.
- Failures and console output are visible.
- `python scripts/dashboard.py` is green.

## Phase 44: Comparison and map operations

Parent issue: #341
Branch: `feature/p44-compare-ops`
Status: complete

Goal: make the comparison path production-grade on large AOIs: durable compare tiles,
a browser smoke, and a cold/warm scale gate.

- [x] P44.1 Add durable compare tiles and pre-warm support (#342)
  - [x] Compare cache path and disk read/write
  - [x] Pre-warm compare layers
  - [x] Endpoint and prewarm tests
- [x] P44.2 Add the compare browser smoke and detail parity (#343)
  - [x] Browser smoke script
  - [x] Verify flags/counts/details
- [x] P44.3 Add the compare cold/warm scale gate (#344)
  - [x] Benchmark script
  - [x] Budget options and report

Acceptance:

- Repeated compare tiles hit disk.
- Pre-warm writes compare tiles.
- Browser smoke verifies flags and details.
- Benchmark records cold/warm and enforces budgets.
- `python scripts/dashboard.py` is green.

## Phase 45: Route evaluation performance

Parent issue: #368
Branch: `feature/p45-route-profile`
Status: complete

Goal: measure the current route evaluation and specify an incremental ledger before
changing optimizer accounting.

- [x] P45.1 Profile route evaluation and specify the incremental ledger (#369)
  - [x] Add the profiling script
  - [x] Run it on c5
  - [x] Write the invariants and API
  - [x] Document the profile command

Acceptance:

- A repeatable profile reports seconds per evaluation and top costs.
- The design note states fallback conditions and parity tests.
- `python scripts/dashboard.py` is green.

## Phase 46: Cached route event ledger

Parent issue: #382
Branch: `feature/p46-route-events`
Status: complete

Goal: remove the full simulator from route evaluations when the network is fully open and no
delivery target is set, by caching per-block route events and replaying the ledger.

- [x] P46.1 Cache block route events and replay the ledger (#383)
  - [x] Add the event method and refactor the block route chain
  - [x] Add the optimizer event cache and replay
  - [x] Route per-segment accounts through the replay
- [x] P46.2 Prove parity and gate the fallback cases (#384)
  - [x] Shared-segment build/maintenance parity
  - [x] Order and re-add parity
  - [x] Fallback gate tests
- [x] P46.3 Benchmark c5/GBR and close out (#385)
  - [x] Add the benchmark script
  - [x] Run c5
  - [x] Record the missing GBR route config as a deviation
  - [x] Write the close-out and docs

Acceptance:

- Incremental and full route values agree exactly on fixtures and c5.
- Delivery and opened-road configurations still take the full path.
- A repeatable benchmark reports cold and warm times.
- `python scripts/dashboard.py` is green.

## Phase 47: Model boundary record

Parent issue: #311
Branch: `feature/p47-boundary`
Status: complete

Goal: record the accepted GBR model boundary and publish a concise limitations page linked from
each instance's index, model-build guide, decisions page, and provenance sidecar.

- [x] P47.1 Add the model-boundary ADR (#312)
- [x] P47.2 Add the limitations page and links (#313)
- [x] P47.3 Link the provenance record and verify docs (#314)

Acceptance:

- Each instance has an accepted ADR naming the predecessor THLB, curve provenance, and AAC limits.
- Each docs site has a limitations page in the toctree.
- The model-build and decisions pages link it.
- Both instance dashboards are green.

## Phase 48: Ground-plot volume and DBH validation

Parent issue: #324
Branch: `feature/p48-ground-plots`
Status: complete

Goal: reconcile the independent FAIB/Nemora ground plots against the production TSR-consistent
curves, publish volume, DBH, height, and stems with sample sizes, and record a bounded decision.

- [x] P48.1 Reconcile the plot set and provenance (#325)
- [x] P48.2 Publish the stratified validation tables (#326)
- [x] P48.3 Record the validation decision and close out (#327)

Acceptance:

- Both instances trace the plot source, matching rules, and sample sizes.
- Volume, DBH, height, and stems are reported by species and age class where n permits.
- The decision is explicit: retain production curves or adopt a justified alternative.
- No curve or AAC change occurs without a separate ADR.
- Both instance dashboards and the ws4 docs build are green.

## Phase 49: Managed/young validation pre-registration

Parent issue: #335
Branch: `feature/p49-preregistration`
Status: complete

Goal: determine whether the public FAIB data contain an independent remeasured managed/young
sample large enough to test the Cw/Hw 16-80 gap, and pre-register the test before fitting any
correction.

- [x] P49.1 Inventory the candidate remeasured sample (#336)
- [x] P49.2 Write the pre-registered validation plan (#337)
- [x] P49.3 Decide data-limited or run, and close out (#338)

Acceptance:

- The inventory names candidate counts, fields, and gaps.
- The plan fixes the target population, exclusions, strata, metrics, and decision rule before results.
- The decision is explicit and does not tune to the AAC.
- No curve change occurs unless the pre-registered sample is met.
- Both instance dashboards and the ws4 docs build are green.

## Phase 50: Runtime provenance and release verification

Parent issue: #345
Branch: `feature/p50-runtime-provenance`
Status: complete

Goal: make the runtime matrices match the provenance published in P47-P49: refresh the sidecars
beside the current matrices, run `ws4 quality --check`, and publish the evidence.

- [x] P50.1 Refresh the runtime sidecars (#346)
- [x] P50.2 Run the quality gate and capture the reports (#347)
- [x] P50.3 Publish the runtime-provenance report and verify Pages (#348)

Acceptance:

- Both runtime matrices carry the current tracked sidecar.
- `ws4 quality --check` exits zero for both.
- The report names the matrix path, sidecar hash, quality status, and command.
- The instance docs link the report and both dashboards stay green.

## Phase 51: Release-candidate verification

Parent issue: #351
Branch: `feature/p51-release-candidate`
Status: complete

Goal: verify the current `main` as a release candidate without tagging or publishing: clean-checkout
install, full gates, package build, isolated wheel install, entry points, docs/Pages, and a
release-note/recommendation record.

- [x] P51.1 Run the clean-checkout install and full gates (#352)
- [x] P51.2 Build and install the artifacts and verify entry points (#353)
- [x] P51.3 Audit release metadata, docs/Pages, and write the recommendation (#354)

Acceptance:

- The clean-checkout test and dashboard pass.
- The sdist and wheel build and install in an isolated environment.
- `ws4` and `python -m ws4.cli` work from the installed wheel.
- Docs/Pages return 200 for the key pages.
- The report states whether the candidate is ready for a tag and names any blocker.
- No tag, release, version bump, or production-data change.

## Phase 52: Consume FEMIC-compiled LidarBC products

Parent issue: #317
Branch: `feature/p52-lidar-products`
Status: complete

Goal: pin and validate FEMIC LidarBC bundles, map terrain/canopy products to
fragment/block support, and preserve native-resolution provenance without
reimplementing discovery or materialization.

- [x] P52.1 Define the WS4 consumer contract for FEMIC LidarBC products (#318)
  - [x] Pin bundle id/version and per-product checksums
  - [x] Validate manifest, licence, CRS, resolution, vertical datum, and source tiles
  - [x] Add polygon support summaries without reprojection
  - [x] Validate shared slope/CHM parity with FHOPS
- [x] P52.2 Register and consume FEMIC-compiled LidarBC products (#319)
  - [x] Write the pin to the dataset manifest and sidecar
  - [x] Reference the bundle without copying or re-downloading tiles
  - [x] Add register/inspect/validate CLI and build integration
  - [x] Add missing/corrupt/incompatible failure tests
- [x] P52.3 Validate and map FEMIC native terrain products into WS4 (#320)
  - [x] Map slope/CHM to fragment support
  - [x] Map slope/CHM to dissolved block support
  - [x] Record bundle pin, checksums, CRS, resolution, and aggregation rules
  - [x] Add mapping fixtures and CRS/product failure tests
- [x] P52.4 Integrate FEMIC canopy and precision-forestry metrics into WS4 (#321)
  - [x] Map CHM height/cover/structure to fragment and block support
  - [x] Add optional VRI uncertainty comparison
  - [x] Add optional individual-tree summaries
  - [x] Record lineage, units, support, and caveats
  - [x] Add canopy/VRI/tree fixtures and CLI
- [x] P52.5 Integrate terrain/canopy fields into the WS4 compiled dataset (#322)
  - [x] Add optional prefixed LiDAR fields to fragment/block Parquet tables
  - [x] Record bundle pin, mapping hashes, fields, and support keys in the manifest
  - [x] Preserve validity for datasets without LiDAR fields
  - [x] Verify simulator loading with expanded fields
  - [x] Add `ws4 lidar integrate` and overwrite/failure tests
- [x] P52.6 Validate, benchmark, document, and close out P52 (#323)
  - [x] Run the end-to-end TFL 6 AOI validation
  - [x] Confirm WS4/FHOPS/FEMIC parity within 1e-9
  - [x] Record performance, storage, and OGL-BC evidence
  - [x] Add the close-out report and validation metrics

Acceptance:

- WS4 can validate and pin a FEMIC bundle.
- Polygon support summaries preserve the product CRS and native resolution.
- Shared-AOI slope/CHM values match FHOPS within the documented tolerance.
- No discovery or materialization is reimplemented in WS4.

## Phase 53: Version 0.2.0 release preparation

Parent issue: #371
Branch: `feature/p53-v020`
Status: complete

Goal: apply the approved 0.2.0 version, write the release notes, fix the license metadata warning,
and re-run the release gates without tagging.

- [x] P53.1 Bump the version and citation metadata (#372)
- [x] P53.2 Write the 0.2.0 release notes (#373)
- [x] P53.3 Fix license metadata, re-run the gates, and request tag approval (#374)

Acceptance:

- All version fields read 0.2.0.
- Release notes cover the changes since 0.1.0.
- The package builds without the license-classifier warning.
- Clean-checkout, dashboard, artifacts, isolated installs, entry points, and Pages pass.
- No tag or release is created.

## Phase 54: Environmental accounts (habitat and resilience)

Parent issue: #375
Branch: `feature/p54-environmental-accounts`
Status: complete

Goal: make biodiversity, habitat structure, and landscape resilience first-class
ws4 accounts, with units, provenance, and a report/web surface. The phase does
not change the optimisation objective. Carbon is already owned by P51 (#357)
and is not repeated here.

- [x] P54.1 Add the DHI biodiversity account (#376)
- [x] P54.2 Add the structure habitat index (#377)
- [x] P54.3 Add spatial resilience metrics (#378)

Acceptance:

- Each account declares a name, unit, level/flow semantics, source, and version.
- Each account is reproducible from the scenario and its declared inputs.
- DHI and structure habitat accounts cover the AOI or report their gaps.
- Identical schedules produce identical resilience metrics.
- Every account appears in at least one report or web view.
- No objective or constraint changes are made in this phase.

Tracking: issue #375; the issue bodies carry scope, out-of-scope, acceptance,
verification, artifacts, and risks. P52 (LiDAR consumption) and P53
(release preparation) are tracked in their own phase issues.

Detailed plan: `notes/p54-environmental-accounts.md`.

## Phase 55: Final 0.2.0 release candidate

Parent issue: #388
Branch: `feature/p55-final-rc`
Status: complete

Goal: produce the final 0.2.0 release candidate after the carbon, LiDAR, hydrology, and
disturbance work landed, update the release notes, re-run the release gates on the final head,
and request tag approval.

- [x] P55.1 Update the 0.2.0 notes for P51/P52 and later merged phases (#389)
- [x] P55.2 Re-run the final release gates on the final head (#390)
- [x] P55.3 Request tag approval and close out (#391)

Acceptance:

- The notes match the final merged head and avoid claiming unfinished work.
- Known gaps list only still-open work.
- Clean-checkout, dashboard, artifacts, isolated installs, entry points, and Pages pass.
- No tag or release is created without explicit approval.

## Phase 56: Disturbance event consumer

Parent issue: #393
Branch: `feature/p56-disturbance-consumer`
Status: complete

Goal: consume `femic.disturbance.v1` consumer rows in a read-only report,
without changing the compiled dataset, simulator, or optimizer.

- [x] P56.1 Load and report disturbance events (#394)

Acceptance:

- The loader accepts the consumer-row shape and the full event record.
- The report names the event year, type, severity class, and affected blocks.
- A malformed event fails with a clear message.
- `ws4 disturbance --json` emits a stable summary.
- No compiled-dataset, simulator, or optimizer behavior changes.

## Phase 57: Consume FEMIC hydrology response bundles

Parent issue: #395
Branch: `feature/p57-hydrology-response`
Status: complete

Goal: consume pinned FEMIC hydrology response and flood-risk bundles for
screening-only spatial scheduling, without re-running FEMIC discovery,
frequency fitting, or surrogate training.

Closeout: pull request #411 squash-merged as `75399d3`; the phase report is
`notes/reports/p57-closeout.md`.

- [x] P57.1 Define and validate the FEMIC hydrology bundle consumer contract (#396)
  - [x] Add schema constants, immutable records, and a stable bundle pin.
  - [x] Implement load/validate with checksum, role, path, summary, and ID checks.
  - [x] Add `ws4 hydrology inspect|validate` and JSON error reporting.
  - [x] Add contract/failure tests and a synthetic fixture builder.
  - [x] Add the design note, reference docs, roadmap, and changelog entry.
- [x] P57.2 Register a pinned FEMIC hydrology bundle in a compiled dataset (#399)
  - [x] Add sidecar/registration helpers and bundle-reference resolution.
  - [x] Write and read `metadata.hydrology_products` and the sidecar.
  - [x] Revalidate a registered bundle against its pin.
  - [x] Add `ws4 hydrology register` and dataset `inspect|validate` modes.
  - [x] Add tests, design note, reference docs, roadmap, and changelog.
- [x] P57.3 Map WS4 support to FEMIC units, watersheds, and receptors (#401)
  - [x] Add crosswalk and metadata loaders with checksum and review-state records.
  - [x] Validate dataset/FEMIC IDs and derive fragment/block mappings safely.
  - [x] Write fragment/block CSVs and a deterministic mapping manifest.
  - [x] Add `ws4 hydrology map` and coverage/refusal reporting.
  - [x] Add tests, design note, reference docs, roadmap, and changelog.
- [x] P57.4 Screen a schedule against FEMIC flood-risk response and risk rows (#403)
  - [x] Add mapping/schedule loaders and a typed screening result.
  - [x] Derive watershed harvest fractions and scenario applicability checks.
  - [x] Join response ratios and flood-risk rows; refuse outside tolerance.
  - [x] Add CSV/JSON writers and `ws4 hydrology screen`.
  - [x] Add tests, design note, reference docs, roadmap, and changelog.
- [x] P57.5 Price optional flood-risk accounts in the optimizer (#407)
  - [x] Add the flood-screen config and `FloodRiskModel`.
  - [x] Append `flood.*` rows and price normal targets on them.
  - [x] Refuse out-of-envelope schedules with the configured penalty.
  - [x] Add `--flood-screen-config` to optimize/watch/calibrate.
  - [x] Add tests, design note, reference docs, roadmap, and changelog.
- [x] P57.6 Validate, document, and close out the hydrology consumer phase (#410)
  - [x] Run the full hydrology contract suite and dashboard.
  - [x] Record end-to-end evidence and limitations.
  - [x] Write the close-out report and set P57 status to `pr-open`.
  - [x] Update changelog and post closeout comments.
  - [x] Queue the stacked PRs for maintainer approval.

Acceptance:

- A valid bundle returns a stable pin and per-artifact SHA-256/size records.
- Tampered, missing, path-escaping, wrong-schema, missing-role, and ID-mismatch
  bundles fail with specific errors.
- CLI JSON reports are deterministic and exit non-zero on invalid input.
- Validation is stdlib-only and never contacts FEMIC or the network.
- The screening-only and hydrologist-review conditions remain explicit.

## Phase 58: Forest carbon accounting and carbon-aware planning

Parent issue: #357
Branch: `feature/p58-carbon`
Status: complete

Goal: make carbon a first-class, reproducible outcome of a WS4 run and a target the optimizer can
search against, using libcbm as the engine and FEMIC as the producer of the carbon input package.

Architecture: the compiled dataset remains the runtime contract. `ws4 carbon` reads it plus a FEMIC
carbon package and a schedule, compiles CBM SIT tables, and runs libcbm behind a small driver
protocol. Carbon outputs are `carbon.*` accounts. The optimizer sees carbon through a block-level
ledger that reuses CBM's stand-level additivity, or through a clearly labeled surrogate when the
ledger cannot meet the search budget. The final schedule is always verified with the exact engine.
See `notes/design/ws4-carbon.md`.

- [x] P58.1 Load and validate FEMIC carbon packages (#358)
- [x] P58.2 Compile CBM SIT tables from a WS4 dataset and schedule (#359)
- [x] P58.3 Add the libcbm driver and the `ws4 carbon` command (#360)
- [x] P58.4 Integrate carbon accounts, reports, and provenance (#361)
- [x] P58.5 Validate parity, mass balance, and deterministic replay (#362)
- [x] P58.6 Build the block-level carbon ledger (#363)
- [x] P58.7 Add carbon targets to the optimizer (#364)
- [x] P58.8 Validate carbon-aware planning on TSA24 and MKRF (#365)
- [x] P58.9 Consume GCBM outputs and compare spatial carbon (#366)
- [x] P58.10 Document, release, and close out the carbon phase (#367)

Acceptance:

- `ws4 carbon` runs on a real compiled dataset and schedule and writes pools, fluxes, accounts, and a
  manifest.
- The same inputs replay identically, and the manifest records the package, schedule, libcbm, and
  `cbm_defaults` hashes.
- WS4 and WS3 agree within a documented tolerance on the TSA24 fixture, or the difference is explained.
- A carbon target changes a schedule on a small instance, and the winning schedule is verified with the
  exact engine.
- TSA24 and MKRF carbon-aware runs are recorded with their trade-offs and runtimes.
- GCBM outputs can be ingested and compared without making FLINT a WS4 runtime dependency.

Closeout report: `notes/reports/p58-closeout.md`.

## Phase 59: LiDAR in the web UI

Parent issue: #417
Branch: `feature/p59-lidar-ui`
Status: complete

Goal: expose registered FEMIC LiDAR provenance, canonical block fields, block detail, and a
read-only block choropleth in the web application, and repair the P52 overwrite path.

- [x] P59.1 Add the LiDAR API and canonical field contract (#418)
  - [x] Add the API and field-label helper
  - [x] Join fields into the map response when requested
  - [x] Repair overwrite and add the duplicate-column regression test
- [x] P59.2 Add the LiDAR panel, map coloring, and block details (#419)
  - [x] Add the tab, provenance card, and unavailable state
  - [x] Add the field selector, scale, and legend
  - [x] Add block-detail values and reset behavior
- [x] P59.3 Verify real data, document, and close out (#420)
  - [x] Regenerate the TFL 6 validation dataset without duplicate columns
  - [x] Run the browser/API smoke
  - [x] Verify the c5 fallback and write the close-out

Acceptance:

- A registered dataset shows bundle pin, CRS, licence, products, and fields.
- A dataset without LiDAR shows an explicit unavailable state.
- Selected fields colour blocks and appear in the block detail.
- Overwrite leaves one canonical column per field.
- The TFL 6 validation dataset and c5 fallback are both exercised.
- `python scripts/dashboard.py` is green.

## Phase 60: Harden hydrology use with validation evidence

Parent issue: #415
Branch: `feature/p60-closeout`
Status: complete

Goal: read FEMIC validation-report and model-card evidence, report review and
tail-check state, and prepare an explicit policy for provisional use.

Closeout: pull request #428 squash-merged as `b2012bd`; the phase report is
`notes/reports/p60-closeout.md`. It was renumbered from P59 after the LiDAR UI
PR claimed P59.

- [x] P60.1 Read and report FEMIC validation and model-card evidence (#416)
  - [x] Add evidence dataclasses and readiness assessment.
  - [x] Parse validation-report and model-card artifacts with schema checks.
  - [x] Add `ws4 hydrology readiness` direct/dataset modes.
  - [x] Add tests and fixture variants.
  - [x] Add design note, reference docs, roadmap, and changelog.
- [x] P60.2 Gate hydrology screening and optimization on readiness evidence (#423)
  - [x] Add readiness policy constants and enforcement helper.
  - [x] Extend screen CLI and flood-screen config.
  - [x] Enforce readiness at `FloodRiskModel` construction.
  - [x] Add tests for policy/status, CLI, and optimizer refusal.
  - [x] Add design note, reference docs, roadmap, and changelog.
- [x] P60.3 Validate, document, and close out P60 (#426)
  - [x] Run the hydrology contract suite and dashboard.
  - [x] Record the P59 collision and renumbering.
  - [x] Write the close-out report and set P60 to `pr-open`.
  - [x] Update changelog and post closeout comments.
  - [x] Queue the single phase PR for maintainer approval.

Acceptance:

- Missing evidence is reported as `not_available`, not approved.
- Provisional evidence is reported explicitly.
- Tail-check failures are surfaced as blocking evidence.
- A reviewed, clean card is reported as ready.
- No screen/optimizer behavior changes in P60.1.

## Phase 61: Carbon and libcbm in the web UI

Parent issue: #430
Branch: `feature/p61-carbon-ui`
Status: complete

Goal: expose the P58 carbon artifacts in the web application without re-running libcbm.

- [x] P61.1 Add carbon run discovery and the carbon API (#431)
  - [x] Add carbon-only discovery and period/account fallbacks
  - [x] Add the carbon endpoint and timestep aggregation
  - [x] Add artifact, empty-state, and carbon-only tests
- [x] P61.2 Add the Carbon panel and charts (#432)
  - [x] Add the tab, provenance, and unavailable state
  - [x] Add the account selector, trend, and composition bars
  - [x] Add ledger, comparison, downloads, and reset
- [x] P61.3 Verify real TSA24/MKRF data and close out (#433)
  - [x] Add the carbon browser smoke
  - [x] Verify TSA24/MKRF API/UI evidence
  - [x] Verify the non-carbon fallback and write the close-out

Acceptance:

- Carbon provenance, accounts, pools, ledger, and comparison are readable.
- Carbon accounts match the CSV values.
- Browser smoke passes on real TSA24 data and the non-carbon state is explicit.
- `python scripts/dashboard.py` is green.

## Phase 62: Harden the hydrology consumer and explicit road/culvert exposure

Parent issue: #437
Branch: `feature/p62-hydrology-consumer`
Status: complete

Goal: make the WS4 hydrology consumer fail closed when evidence is incomplete,
and add an explicit road/culvert exposure input by watershed and period. This is
a consumer-hardening phase, not a watershed flood pilot. Chapman is closed as
data-blocked in FEMIC #383; Seymour depends on FEMIC #388 and has no reviewed
bundle yet.

Design note: `notes/design/ws4-hydrology-consumer-hardening.md`.
Closeout: pull request #468 squash-merged as `55f7fdf`; the phase report is
`notes/reports/p62-closeout.md`.

- [x] P62.1 Re-scope P62 and record the consumer boundary (#449)
  - [x] Rewrite the parent issue and add the phase to the roadmap.
  - [x] Write the design note and index it.
  - [x] Add the changelog entry and read back every GitHub edit.
- [x] P62.2 Add a fail-closed hydrology preflight report (#450)
  - [x] Add the preflight report and CLI command.
  - [x] Block invalid bundles, blocked readiness, weak policy, unreviewed crosswalks, and incomplete mapping.
  - [x] Add tests and reference docs.
- [x] P62.3 Add an explicit road/culvert exposure contract (#451)
  - [x] Add the exposure schema, loader, and validation.
  - [x] Bind the table to a schedule hash and require review metadata.
  - [x] Add fixtures, tests, and reference docs.
- [x] P62.4 Use exposure in screening and guard the optimizer (#452)
  - [x] Add exposure features to one-schedule screening.
  - [x] Record exposure identity, schedule hash, and refusals.
  - [x] Refuse fixed exposure in the optimizer and add tests/docs.
- [x] P62.5 Prove the consumer path on a synthetic fixture (#453)
  - [x] Add the end-to-end fixture and success path.
  - [x] Add the fail-closed matrix.
  - [x] Update the docs and design note.
- [x] P62.6 Validate, document, and close out P62 (#454)
  - [x] Run the suites and dashboard.
  - [x] Write the closeout report and update the roadmap/changelog.
  - [x] Queue the single phase PR for approval.

Acceptance:

- `hydrology preflight` cannot report ready when a required condition fails.
- Exposure is explicit, reviewed, schedule-bound, and never inferred.
- Screening records exposure identity and schedule hash.
- The optimizer refuses fixed exposure instead of reusing it across candidates.
- The synthetic path covers success and fail-closed cases.
- The closeout states that no real watershed or flood result exists.
## Phase 63: UI foundation for desktop and iPad landscape

Parent issue: #442
Branch: `feature/p63-ui-foundation`
Status: complete

Goal: rebuild the web shell around Map, Plan, Results, and Data and make it usable on an iPad
Pro in landscape.

- [x] P63.1 Rebuild the shell around four workspaces and iPad landscape (#443)
- [x] P63.2 Add accessible tabs, keyboard navigation, and URL state (#444)
- [x] P63.3 Add the Data workspace and capability-aware loading states (#445)
- [x] P63.4 Verify iPad/desktop, update smokes, document, and close out (#446)

Closeout report: `notes/reports/p63-closeout.md`.

## Phase 64: Patchworks-style target charts

Parent issue: #456
Branch: `feature/p64-target-charts`
Status: complete

Goal: make target evaluation the primary analyst surface with a large, real-time chart per
pinned target account showing every period's minimum, maximum, and achieved level.

- [x] P64.1 Add the all-period target series model (#457)
  - [x] Add the target-series endpoint and period assignment
  - [x] Include inactive and flow targets
  - [x] Add API tests
- [x] P64.2 Build the Patchworks-style target chart canvas (#458)
  - [x] Add the Plan chart canvas and chart shell
  - [x] Render min/max/achieved bands and lines for every period
  - [x] Add hover readout, all-period table, period click, and pinning
- [x] P64.3 Verify live convergence and close out (#459)
  - [x] Add the target-chart browser smoke
  - [x] Run a live convergence check
  - [x] Verify inactive targets, iPad/desktop, docs, and close-out

Acceptance:

- Any target account, active or inactive, can be pinned and charted.
- Every period shows min/max/achieved with exact values on hover and in a table.
- The chart updates from live solver snapshots.
- `python scripts/dashboard.py` is green.

## Phase 65: Editable target charts

Parent issue: #464
Branch: `feature/p65-editable-targets`
Status: complete

Goal: make the target charts the analyst's editing surface for active state and per-period
minimum/maximum bounds.

- [x] P65.1 Add target chart row reconciliation and save (#465)
  - [x] Add period/target row lookup and creation
  - [x] Add update/all-period/clear helpers
  - [x] Add a save path and dirty state
  - [x] Add browser/API regression coverage
- [x] P65.2 Add chart editing controls and interactions (#466)
  - [x] Add chart toolbar controls
  - [x] Add drag-to-set and exact input
  - [x] Add all-period/clear behavior
  - [x] Add dirty/save status and post-save refresh
- [x] P65.3 Verify edit/save/live behavior and close out (#467)
  - [x] Extend the target-chart smoke
  - [x] Run edit/save/reload and live checks
  - [x] Update docs and write the close-out

Acceptance:

- Any target account can be activated/deactivated from its chart.
- Per-period min/max can be typed or dragged.
- All-period edits create missing rows.
- Save validates through the normal targets loader and refreshes chart and table.
- `python scripts/dashboard.py` is green.

## Phase 66: Assistant panel visibility

Parent issue: #473
Branch: `feature/p66-assistant-visibility`
Status: complete

Goal: stop the assistant panel from consuming sidebar space when the service has no agent.

- [x] P66.1 Hide the assistant panel when the service has no agent (#474)

Acceptance:

- A service without `--allow-agent` uses zero vertical space for the assistant.
- A service with an enabled, available assistant keeps the panel.
- Browser check and dashboard are green.

## Phase 67: Target chart period hit zones

Parent issue: #479
Branch: `feature/p67-target-hit-zone`
Status: complete

Goal: make a click inside a target-chart period select that period, without the right-side
workaround.

- [x] P67.1 Fix target chart period hit zones (#480)
  - [x] Use the hit element as selection authority
  - [x] Add the selected-period highlight
  - [x] Add the period-center regression
  - [x] Verify c5 and TSA 46

Acceptance:

- Period center clicks select the matching period.
- P1/P2/last-period checks pass.
- Selected period is highlighted.
- `python scripts/dashboard.py` is green.

## Phase 68: Map visual hierarchy

Parent issue: #486
Branch: `feature/p68-map-hierarchy`
Status: complete

Goal: make the map readable as an analytical surface: neutral untreated blocks, a clear treated
accent, selected-block emphasis, an on-map legend, and a cleaner layer panel.

- [x] P68.1 Neutral map palette and selected-block outline (#487)
  - [x] Update SVG and MapLibre default styles
  - [x] Add selected-block state to both renderers
  - [x] Verify current, patch, compartment, base, compare, and LiDAR backgrounds
- [x] P68.2 On-map legend, treated-only filter, and compact layer panel (#488)
  - [x] Add legend markup and rendering
  - [x] Add the treated-only filter
  - [x] Compact settings and unavailable layers
  - [x] Verify overlay layout at 1024, 1194, and 1500 px
- [x] P68.3 Verify desktop and iPad landscape, document, and close out (#489)
  - [x] Add the map hierarchy browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Update docs and write the close-out

Acceptance:

- Untreated blocks read as context and treated blocks are the accent.
- The on-map legend updates with the layer and counts.
- A selected block has a visible outline in SVG and MapLibre.
- Treated-only is one click and reversible.
- Unavailable layers are compact, not active controls.
- Desktop and iPad landscape remain usable.
- `python scripts/dashboard.py` is green.

## Phase 69: LiDAR and carbon display polish

Parent issue: #494
Branch: `feature/p69-lidar-carbon-polish`
Status: complete

Goal: make the LiDAR and Carbon panels read like data products instead of debug views: show
dataset-wide coverage and scales, use an accessible palette with units, give the carbon trend real
axes and tooltips, and make empty states compact.

- [x] P69.1 Dataset-wide LiDAR coverage and accessible palette (#495)
  - [x] Extend the LiDAR API and tests
  - [x] Add coverage and selected-field UI
  - [x] Add the accessible palette and legend
  - [x] Verify on the real FEMIC LiDAR instance
- [x] P69.2 Carbon labels, axes, tooltips, and empty states (#496)
  - [x] Add account labels and units
  - [x] Build the axes, points, and tooltip
  - [x] Add the compact empty state
  - [x] Verify on the real TSA 46 GCBM carbon run
- [x] P69.3 Verify real data and empty states, document, and close out (#497)
  - [x] Add the browser smoke
  - [x] Verify real LiDAR and carbon data
  - [x] Verify empty states on c5 and TSA 46
  - [x] Update docs and write the close-out

Acceptance:

- LiDAR coverage is dataset-wide, not viewport-derived.
- The selected LiDAR field shows valid blocks, percentage, unit, and dataset-wide range.
- The LiDAR palette is colour-blind-safe and the map legend agrees with the panel.
- Carbon accounts use human labels and units; the chart has labelled axes and a hover/tap readout.
- Empty carbon/LiDAR states take little space and do not leave empty chart frames.
- Real LiDAR and carbon datasets pass browser checks.
- `python scripts/dashboard.py` is green.

## Phase 70: Target table polish

Parent issue: #504
Branch: `feature/p70-target-table`
Status: complete

Goal: make the target table a compact analyst surface: human account labels with inferred units,
clear period labels, an inline met/below/above status column, and sortable columns without changing
the target JSON contract or the target-chart editor.

- [x] P70.1 Compact account labels, inferred units, period labels, and status (#505)
  - [x] Add compact account labels and root badges
  - [x] Add only unambiguous inferred units
  - [x] Add period labels and the ending year
  - [x] Add the status column and live updates
- [x] P70.2 Edit-safe sortable target table (#506)
  - [x] Sort Account, Period, Min, Max, and Status
  - [x] Preserve edits and target indices
  - [x] Add aria-sort and file-order reset
- [x] P70.3 Verify desktop/iPad, live status, document, and close out (#507)
  - [x] Add the target-table browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Verify a live run update
  - [x] Update docs and write the close-out

Acceptance:

- Account labels are compact and the full path remains available.
- Units are shown only when confidently inferred.
- Period labels distinguish per-period targets from whole-horizon targets.
- Status is visible inline and updates during live runs.
- Sorting preserves unsaved edits and reports the sort direction.
- Target charts and saved targets are unchanged.
- Desktop and iPad landscape remain usable.
- `python scripts/dashboard.py` is green.

## Phase 71: Target triage

Parent issue: #511
Branch: `feature/p71-target-triage`
Status: complete

Goal: make a large target set triageable without losing the target-table editor: filter by status
and account, see a failing-first summary, and bulk-pin the failing rows into the chart canvas.

- [x] P71.1 Failing-first summary and target filters (#512)
  - [x] Add the total/failing/met/off summary
  - [x] Add account and status filters
  - [x] Preserve edits and target indices while filtering
  - [x] Add visible/total counts and clear
- [x] P71.2 Bulk pin visible failing targets (#513)
  - [x] Pin visible below/above rows
  - [x] Unpin visible rows
  - [x] Sync pin boxes, watch panel, and charts
- [x] P71.3 Verify c5/TSA 46, document, and close out (#514)
  - [x] Add the target-triage browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Verify 1024 px
  - [x] Update docs and write the close-out

Acceptance:

- Failing targets are the first thing the summary reports.
- Filtering shows only matching rows and reports visible/total counts.
- Filtering does not alter saved data or unsaved input values.
- Bulk pin updates the chart canvas and watch panel.
- The filter controls are usable by keyboard and at 1024 px.
- Target charts and the target YAML contract are unchanged.
- `python scripts/dashboard.py` is green.

## Phase 72: Results run health and cross-links

Parent issue: #518
Branch: `feature/p72-results-health`
Status: complete

Goal: give Results a compact run-health summary and make Compare target rows navigate to the Plan
target filter, so an analyst can move from outcome context to target triage without hunting.

- [x] P72.1 Add the Results run-health card and Plan actions (#519)
  - [x] Show run, kind, period, target counts, charts, and data availability
  - [x] Add Open Plan and Show failing targets
- [x] P72.2 Cross-link Compare target-status accounts to Plan (#520)
  - [x] Make the account a keyboard-focusable link
  - [x] Verify the target-status row has one account cell and eight columns
- [x] P72.3 Verify c5/TSA 46, document, and close out (#521)
  - [x] Add the Results health browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Verify 1024 px
  - [x] Update docs and write the close-out

Acceptance:

- Health counts match the Plan target summary for the selected run.
- Show failing targets opens Plan with the failing filter active.
- Compare target account links open Plan with the account filtered.
- Compare target-status rows have one account cell and aligned columns.
- Results is usable at 1024 px.
- `python scripts/dashboard.py` is green.

## Phase 73: Live map updates

Parent issue: #525
Branch: `feature/p73-live-map`
Status: complete

Goal: make treated blocks and counts update in the Map workspace while a solver is running, on the
default MapLibre path, not only in the SVG fallback or after the run finishes.

- [x] P73.1 Live MapLibre block feature state (#526)
  - [x] Use the bare blocks layer while live
  - [x] Add feature ids to MVT tiles
  - [x] Apply schedule events as feature state
  - [x] Reset state on island changes
- [x] P73.2 Live counts, legend, and block detail (#527)
  - [x] Use live schedule counts and dataset totals
  - [x] Keep block detail and the legend in sync
  - [x] Avoid per-event tile or GeoJSON reloads
- [x] P73.3 Verify live map and target charts, document, close out (#528)
  - [x] Add the live-map browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Verify target charts
  - [x] Update docs and write the close-out

Acceptance:

- MapLibre blocks recolor while the solver runs.
- Treated counts change without a page reload.
- Island/reset schedule events rebuild the live map.
- The static map returns after finish.
- Target charts continue to update live.
- Live mode remains usable on c5 and TSA 46.
- `python scripts/dashboard.py` is green.

## Phase 74: Live map hardening

Parent issue: #531
Branch: `feature/p74-live-map-hardening`
Status: complete

Goal: keep the live MapLibre view correct across pan, zoom, and map-source changes, and let the
analyst switch between the solver's live schedule and the static pre-run treatment map.

- [x] P74.1 Reapply the full live schedule after viewport reloads (#532)
  - [x] Reapply schedule entries after pan/zoom
  - [x] Reapply after source URL changes
  - [x] Preserve feature-state colours
- [x] P74.2 Live/static map toggle (#533)
  - [x] Add the map-legend toggle
  - [x] Switch between live and static treatment MVT
  - [x] Keep counts and legend mode-specific
- [x] P74.3 Verify pan, zoom, and toggle, document, close out (#534)
  - [x] Extend the live-map browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Verify target charts
  - [x] Update docs and write the close-out

Acceptance:

- Panning or zooming does not drop treated-block colours.
- Live/Static toggles between the current schedule and the static treatment map.
- Counts and legend match the active mode.
- The toggle is keyboard-accessible and hidden when no run is active.
- Target charts continue to update live in either map mode.
- c5 and TSA 46 smoke pass.
- `python scripts/dashboard.py` is green.

## Phase 75: Live run attach and reconnect

Parent issue: #537
Branch: `feature/p75-live-attach`
Status: complete

Goal: make an open browser attach to an already-running solver, replay target and schedule state,
and keep target charts and the live map updating after a refresh or from a CLI-started run.

- [x] P75.1 Reusable live-run attach and replay (#538)
  - [x] Extract the SSE stream helper
  - [x] Attach after page load and run change
  - [x] Replay target/schedule state
- [x] P75.2 Find a running run and show live state (#539)
  - [x] Discover recent running search runs
  - [x] Prefer them when no explicit run is requested
  - [x] Show a LIVE badge in Plan
- [x] P75.3 Verify external and refresh attach, document, close out (#540)
  - [x] Add the attach browser smoke
  - [x] Verify c5 and TSA 46
  - [x] Verify target charts and map
  - [x] Update docs and write the close-out

Acceptance:

- A CLI-started live run is found and shown as live after page load.
- Target charts update from its target snapshots.
- The live map attaches and updates.
- Refresh and transient reconnect restore the stream and replay state.
- A finished run returns to static mode.
- `python scripts/dashboard.py` is green.

## Phase 76: C5 base scenario

Parent issue: #543
Branch: `feature/p76-c5-base-scenario`
Status: complete

Goal: clean the c5 sample's accumulated test runs and replace its scenario mess with one documented,
runnable 20-period × 10-year even-flow base scenario that maintains at least 90% of the initial
growing stock in the final period.

- [x] P76.1 Archive old c5 runs and fragments (#544)
  - [x] Move test runs and fragments outside the sample
  - [x] Keep one baseline run
  - [x] Crop the baseline to 200 years
- [x] P76.2 Add the c5 base scenario (#545)
  - [x] Add 20 × 10-year harvest floors
  - [x] Add the even-flow band
  - [x] Add the 90% final growing-stock floor
  - [x] Add README and max-flow command
- [x] P76.3 Verify and close out (#546)
  - [x] Validate the targets loader and scenario test
  - [x] Verify the c5 service and 20-period charts
  - [x] Document the scenario
  - [x] Write the close-out

Acceptance:

- The c5 sample contains one baseline run and one base scenario.
- The scenario validates through the targets loader.
- It has periods 1–20 with width 10 and a final growing-stock floor of 90% initial.
- The README gives an exact run command.
- The live c5 service opens cleanly on the new scenario.
- `python scripts/dashboard.py` is green.

## Phase 77: C5 even-flow ceiling

Parent issue: #550
Branch: `feature/p77-c5-max-flow`
Status: complete

Goal: run the advisory max-flow probe against the cleaned c5 base scenario and record the highest
verified even-flow harvest level with the 90% final growing-stock floor intact.

- [x] P77.1 Run and record the c5 even-flow probe (#551)
  - [x] Fix the base scenario to use the priced species accounts
  - [x] Run max-flow with even flow and the stock floor
  - [x] Record the negative advisory result and reproducer
  - [x] Add the scenario contract test

Acceptance:

- The probe completes and writes its report.
- The stock floor remains in the target set.
- The README records the advisory ceiling and how to reproduce it.
- The result is not presented as a certified maximum.

## Phase 78: Warm c5 max-flow probe

Parent issue: #554
Branch: `feature/p78-c5-warm-max-flow`
Status: complete

Goal: determine whether a longer probe verifies a positive c5 even-flow ceiling with the
90% final growing-stock floor.

- [x] P78.1 Run the longer c5 even-flow probe (#555)
  - [x] Run 20,000 iterations / 4 probes
  - [x] Record the zero advisory ceiling honestly
  - [x] Update the scenario README

Acceptance:

- Probe completes or a timeout is recorded.
- Result and reproducer are recorded.
- Dashboard green.

## Phase 79: Flow targets are not level bands

Parent issue: #559
Branch: `feature/p79-flow-bands`
Status: complete

Goal: stop flow targets from overwriting level min/max in target charts.

- [x] P79.1 Separate flow rows from level bounds (#560)
  - [x] Fix target-series folding
  - [x] Fix the client fallback
  - [x] Label flow in chart meta
  - [x] Verify c5 conifer 700k, deciduous 50k, stock floor
  - [x] Add the regression test

Acceptance:

- Level charts show level bounds, not -1/+1.
- Flow targets remain priced and visible in the table.
- c5 base charts read correctly at 20 periods.
- Dashboard green.

## Phase 80: C5 seeded even-flow

Parent issue: #565
Branch: `feature/p80-c5-seeded-evenflow`
Status: complete

Goal: make the c5 even-flow scenario use a real seed and the proven first-period reference.

- [x] P80.1 Seed c5 even-flow (#566)
  - [x] Add a 200-year seed
  - [x] Use flow_reference_period 1 and ±5%
  - [x] Document MAI rotation age 112
  - [x] Run a 100-iteration seeded optimization
  - [x] Record the remaining stock tension

Acceptance:

- Seed is installed and documented.
- H/I target charts read correctly.
- The soft stock target remains a target, not a hard constraint.
- Dashboard green.

## Phase 81: Seed schedules from the UI

Parent issue: #570
Branch: `feature/p81-ui-seed`
Status: complete

Goal: let the web UI start seeded searches so the c5 even-flow scenario works from Solve.

- [x] P81.1 Add the service seed option (#571)
  - [x] Add --initial-schedule to ws4 serve
  - [x] Pass it to every UI-started optimize command
  - [x] Verify the c5 web-started command includes seed_200y.csv
  - [x] Keep no-seed services unchanged

Acceptance:

- The service accepts --initial-schedule.
- The UI command includes it.
- A Solve from c5 uses the seed.
- Dashboard green.

## Phase 82: Seeded max-flow

Parent issue: #575
Branch: `feature/p82-seeded-max-flow`
Status: active

Goal: run the c5 even-flow ceiling search with the 200-year seed and first-period reference.

- [x] P82.1 Seed the max-flow probe (#576)
  - [x] Add --initial-schedule
  - [x] Add --flow-reference-period
  - [x] Run a seeded c5 probe
  - [x] Record the negative flow result honestly

Acceptance:

- max_flow accepts the seed and reference period.
- Probe report exists.
- Zero ceiling is not presented as a maximum.
- Dashboard green.

## Phase 83: Two-stage c5 even-flow

Parent issue: #579
Branch: `feature/p83-two-stage-flow`
Status: active
Plan: `notes/design/ws4-c5-evenflow-performance.md`

Goal: add the c5 stage-1/stage-2 target path, then make the seeded even-flow search fast
enough for the 100,000-iteration budget and record the actual target result.

- [x] P83.1 Run the two-stage c5 flow schedule (#580)
  - [x] Add stage-1 and stage-2 targets, seed, and watcher
  - [x] Correct the priority-tier mistake and the split-block candidate set
  - [x] Add the feature-checkpoint, flow-delta, incumbent-journal, and startup speedups
  - [x] Record the 100k negative target result
  - [x] Reach ±5% flow and the 23.9M stock goal, or record the target tension as final
- [x] P83.2 Optimize the seeded search state and startup (#586)
- [x] P83.3 Batch or bound the LNS move (#587)
- [x] P83.4 Allow seeded process-pool islands (#588)
- [x] P83.5 Add flow-directed moves or an LP period-volume seed (#589)
- [x] P83.6 Evaluate a GPU batch path (#592)
- [x] P83.7 Full-model sparse GPU search for TSA23 ft_econ (#595)
- [x] P83.8 GPU-native population search (#596)
- [x] P83.9 Master/worker metaheuristic portfolio (#597)
  - [x] P83.6.1 Benchmark a bounded batch effect/delta evaluator
  - [x] P83.6.2 Add the sparse float64 effect engine and batched LNS prototype
  - [x] Decide whether to persist the effect table for a production optional path

Acceptance:

- The 100k benchmark and its exact objective are recorded.
- The performance improvements preserve the target semantics and pass the regression tests.
- The even-flow and stock result is reported honestly, including any remaining gap.
- Dashboard green.

## Phase 84: Precompiled scheduling substrate and fast startup

Parent issue: #613
Branch: `feature/p84-incremental-state`
Status: complete
Plan: `notes/design/ws4-fast-startup.md`
Report: `notes/reports/p84-state-watch.md`

Goal: remove the startup bottleneck that makes WS4 rebuild its scheduling substrate on every
process launch, using c5 as the phase acceptance target.

- [x] Compact candidate index and persisted candidate artifact
- [x] Resident Model II state pages and exact state objective
- [x] Cached incremental rows and seed-state persistence
- [x] Live c5 and TSA24 state-watch runners
- [x] TSA24 GPU-to-state hybrid runner
- [x] P84.5 Incremental resident-state watcher and seed cache (#624)
  - [x] Cached per-block/option rows
  - [x] Fast fragment-aware row construction
  - [x] Seed-state persistence
  - [x] Live watcher and hybrid scripts
  - [x] c5 1k/100k exactness and throughput

Acceptance:

- c5 watcher uses the persisted candidate artifact.
- State objective is exact against `IncrementalObjective`.
- Incremental state and seed cache are exact on c5.
- Dashboard green.

## Phase 85: GPU acceleration and interactive target cache

Parent issue: #618
Branch: `feature/p85-gpu-acceleration`
Status: complete
Plan: `notes/design/gpu-effect-cache-interactivity.md`
Report: `notes/reports/gpu-acceleration-tsa24.md`

Goal: make the TSA24 GPU population search fast to launch, fast to run, and usable in an
interactive target-editing loop without rebuilding the effect table for price-only changes.

- [x] P85.1 Fast GPU launch and compact caches (#619)
  - [x] Add the compact candidate cache and lazy accessor
  - [x] Vectorize the GPU option map
  - [x] Persist base totals and the parsed seed schedule
  - [x] Record launch measurements
- [x] P85.2 Priority-tier pricing and live target reload (#620)
  - [x] Price priority tiers in the batched GPU objective
  - [x] Add live target reload and resident re-pricing
  - [x] Throttle live rendering and target polling
- [x] P85.3 Target-independent effect-cell basis and lazy extension (#621)
  - [x] Add an explicit cell basis and basis metadata
  - [x] Add lazy column extension
  - [x] Reject missing target cells instead of silently dropping them
- [x] P85.4 Cloud bundle and portable runner (#622) — deferred: packaging scripts live in the FEMIC TSA24 instance repository
  - [x] Add environment-overridable runner paths
  - [x] Add a bundle packer and manifest
  - [x] Defer the TSA24-instance packaging scripts to their owning repository

Acceptance:

- Hot TSA24 launch and search throughput are measured and materially below the pre-P85 baseline.
- Priority-tier pricing matches the exact CPU objective.
- Target edits re-price the resident population without a full table rebuild.
- Cell-basis and lazy-extension behavior are covered by tests.
- The cloud bundle is documented; its scripts remain outside this repository's branch.


## Phase 86: Weighted goal-programming target semantics

Parent issue: #625
Branch: `feature/p86-target-semantics`
Status: pr-open
Plan: `notes/design/weighted-goal-programming-aspirations.md`

Goal: document targets as weighted goal-programming aspirations rather than hard feasibility bounds.

- [x] P86.1 Document weighted goal-programming target semantics (#626)
  - [x] State that minimum/maximum are one-sided penalty hinges
  - [x] Document the maximum even-flow harvest pattern
  - [x] Distinguish soft weight dominance from the 1e9 priority tier
  - [x] Add and index the normative design note

Acceptance:

- The concept, even-flow guide, and optimizer reference tell the same story.
- Sphinx builds with warnings as errors.
- Dashboard green.


## Phase 87: Stand density management and AU Explorer

Parent issue: #628
Branch: `feature/p87-sdmd-au-explorer`
Status: complete
Closeout: pull request #658 squash-merged as `d650b11`; the report is
`notes/reports/p87-closeout.md`.
Plan: `notes/plans/ws4-sdmd-au-explorer.md`
Decision: `notes/adr/0013-sdmd-as-constraint-layer.md`

Goal: add a stand-density-management layer that places AU yield evidence, observed
PSP plots, and compiled FVS trajectories on a species/region diagram, compares
silviculture regimes as paths, and turns the reviewed result into solver
constraints. The SDMD is a diagnostic and constraint layer, not a growth model.

- [x] P87.1 SDMD and regime schemas with an ADR (#629)
  - [x] Add `ws4.sdmd.schema` with the six table contracts.
  - [x] Add coercion, frame validation, and dataset validation with stable codes.
  - [x] Add ADR 0013 and the reference page.
  - [x] Add the two-AU, ten-plot fixture and tests.
- [x] P87.2 PSP, VRI, and LiDAR ingestion (#630)
  - [x] Add the PSP plot and tree-list adapter.
  - [x] Add the VRI AU assignment adapter and reported matching.
  - [x] Add the LiDAR structure adapter and refuse canopy-only TPH.
  - [x] Label provenance, review status, and synthetic rows.
- [x] P87.3 SDMD digitization and AU placement (#631) — the vector contract, placement, envelope,
  and report are complete. The public BC source set (14 diagrams, 7 species, natural and planted)
  and a 229-row BEC variant coverage table are catalogued in `ws4/sdmd/data/sdmd/`.
  - [x] Add the vector diagram contract and an illustrative reviewed-gated fixture.
  - [x] Build the AU envelope, placement, and report statuses.
  - [x] Place observed plots and FVS trajectories, and flag extrapolation.
  - [x] Refuse an unreviewed digitisation in a report.
  - [x] Re-implement the BC SDMD equation core in Python with source attribution.
  - [x] Refuse a trajectory step where TPH and mean tree volume both increase.
- [x] P87.4 Regime state machine and constraints (#632)
  - [x] Add the even-aged regime library.
  - [x] Validate state transitions and AU constraints.
  - [x] Flag selection regimes as outside the diagram.
- [x] P87.5 AU Explorer API (#633)
  - [x] Add the read endpoints.
  - [x] Add the validated constraint-write endpoint.
  - [x] Add the option-count preview.
  - [x] Mount the router in `ws4 serve` and document `--sdmd-dir`.
- [x] P87.6 AU Explorer web tab (#634)
  - [x] Add the tab, filters, and URL state.
  - [x] Add the yield and SDMD charts.
  - [x] Add the regime path, constraint editor, and provenance panel.
  - [x] Add the isopleth overlay, interpretation panel, and trajectory explanation.
- [x] P87.7 Solver constraint integration (#635) — the dataset filter and option-space reduction
  are complete; rejecting a trajectory outside the allowed SDMD zones and a cap across blocks in
  one AU need per-track trajectories and AU state, and are deferred with that reason.
  - [x] Filter regimes and enforce entry, interval, and removal rules.
  - [x] Reject trajectories outside the allowed SDMD zones (deferred to P95.3: no per-track trajectory table in P87).
  - [x] Measure and record the option-space reduction.
- [x] P87.8 Provenance, docs, and closeout (#636)
  - [x] Run the eight validation gates.
  - [x] Record the option-count reduction and the rejected values.
  - [x] Update the ADR, design note, docs, notes, and changelog.
  - [x] Write the close-out report and queue the pull request.

Acceptance:

- The six contracts and their validators can fail, and the two-AU fixture passes.
- Ingestion labels synthetic rows and refuses canopy-only LiDAR as total TPH.
- The SDMD is reviewed vector data, and out-of-envelope trajectories are flagged.
- Only AU-allowed regimes reach the solver, with a measured option reduction.
- The AU Explorer renders the API contract with provenance and caveats.
- The gates reject the 863 m3/ha initial volume and flag the 1,173 m3/ha trajectory.
- `python scripts/dashboard.py` is green on every commit.


## Phase 88: Factorized GPU account search

Parent issue: #637
Branch: `feature/p88-factorized-gpu`
Status: complete
Plan: `notes/design/factorized-account-basis.md`
Report: `notes/reports/p88-factorized-gpu.md`
Merge: `f582500` (PR #642)

Goal: replace the rejected all-account effects matrix with an account-independent
structural basis and padded GPU feature/product pricers, then switch target accounts
without rebuilding an all-account table.

- [x] P88.1 Post-P85 effect-table safety and bounded lean build (#638)
  - [x] Preflight the builder and cap worker memory
  - [x] Keep the lean build without the full row-index dictionary
  - [x] Record the OOM postmortem
- [x] P88.2 Persisted factorized basis and padded GPU pricers (#639)
  - [x] Persist the flat segment/event descriptors
  - [x] Add padded feature and product tensors
  - [x] Match the full TSA24 exact evaluator
- [x] P88.3 Wire target account switching into the resident population (#640)
  - [x] Price missing target cells through one-account lookups
  - [x] Leave the sparse table unchanged on an account switch
  - [x] Cover the switch with a population exactness test
- [x] P88.4 Benchmark report, docs, and phase closeout (#641)

Acceptance:

- Full TSA24 feature and product batches of 64 genomes match the exact evaluator.
- Mixed feature/product target cells are priced without an all-account matrix.
- Host and GPU memory are bounded and recorded.
- The phase closes with a report, verification, and a `Part of #637` pull request.

## Phase 89: Mixed-target factorized search and live switching

Parent issue: #643
Branch: `feature/p89-mixed-target-search`
Status: pr-open
Plan: `notes/design/factorized-account-basis.md`
Report: `notes/reports/p89-mixed-target-search.md`

Goal: use the P88 factorized account basis end to end for a mixed feature/product target
population, watcher account switching, and a bounded live display path.

- [x] P89.1 Full TSA24 mixed-target population run (#644)
- [x] P89.2 Watcher target switching through factorized accounts (#645)
- [x] P89.3 Bounded live display account path (#646)
- [x] P89.4 Benchmark report, docs, and phase closeout (#647)
- [x] P89.5 Persist padded factorized cache (#649)
- [x] P89.6 TSA24 final growing-stock floor (#652)
- [x] P89.7 All-period ±5% even flow with stock floor (#654)

Acceptance:

- The full mixed-target population matches the exact evaluator.
- Watcher account switches leave `EffectTable.cells` unchanged.
- Display values stay bounded and separate from the objective table.
- Throughput, latency, host memory, and GPU memory are recorded.
- Dashboard green.

## Phase 90: Forest condition report cards

Parent issue: #650
Branch: `feature/p90-forest-condition-cards`
Status: pr-open

Goal: add a report-only forest-condition card contract and static pilot that
packages existing WS4 indicators with provenance, uncertainty, applicability,
advisory alerts, and review status. The phase does not compute new condition
indicators or change solver behavior.

- [x] P90.1 Implement the forest-condition report card (#651)
  - [x] Add typed report and indicator models
  - [x] Add validation and JSON round-trip
  - [x] Add Markdown rendering
  - [x] Add fixture and tests
  - [x] Add docs, roadmap, and changelog entries
  - [x] Run dashboard and open the PR

Acceptance:

- JSON round-trip preserves all fields.
- Invalid status, missing provenance, and non-finite values fail validation.
- Markdown names every indicator, its source, applicability, and limitations.
- Tests cover valid, invalid, and empty-indicator cases.
- Dashboard green.

Design: `notes/design/ws4-forest-condition-card.md`.

## Phase 91: Condition card from a WS4 run

Parent issue: #655
Branch: `feature/p91-condition-run-card`
Status: pr-open

Goal: derive a review-required forest-condition card from an existing WS4 run's
`account_values.csv`.

- [x] P91.1 Add the account-derived card builder and CLI (#656)
  - [x] Add account-derived report builder
  - [x] Add the CLI command
  - [x] Add fixture/CLI tests and docs
  - [x] Run dashboard and open the PR

Acceptance:

- A valid account table produces JSON and Markdown.
- Missing columns, empty tables, non-finite values, and empty feature accounts fail clearly.
- Every derived indicator is `review_required` and source/version is explicit.
- Tests and dashboard pass.

Design: `notes/design/ws4-forest-condition-card.md`.

## Phase 92: Condition-card API

Parent issue: #659
Branch: `feature/p92-condition-card-api`
Status: pr-open

Goal: expose the P91 account-derived forest-condition card through the WS4 HTTP API.

- [x] P92.1 Add the condition-card API and tests (#660)
  - [x] Add the endpoint
  - [x] Add API tests for success, 404, and 422
  - [x] Update docs and changelog
  - [x] Run dashboard and open the PR

Acceptance:

- A valid run returns a P90 card with `review_required` indicators.
- Missing or invalid account data uses 404/422.
- Tests and dashboard pass.

Design: `notes/design/ws4-forest-condition-card.md`.
## Phase 93: Condition-card Reports UI

Parent issue: #662
Branch: `feature/p93-condition-card-ui`
Status: pr-open

Goal: render the P92 condition-card API in the Reports tab.

- [x] P93.1 Add the condition-card Reports panel (#663)
  - [x] Add the Reports panel markup
  - [x] Add the JS fetch/render function and button wiring
  - [x] Add HTML tests and docs
  - [x] Run dashboard and open the PR

Acceptance:

- The panel and button are present in the served HTML.
- Valid cards render review state and indicators without innerHTML interpolation.
- Errors and empty cards show clear messages.
- Dashboard passes.
## Phase 94: LTSY scenario comparison

Parent issue: #664
Branch: `feature/p94-ltsy-scenario-comparison`
Status: pr-open
Report: `notes/reports/tsa24-ltsy-scenario-comparison.md`
PR: #673

Goal: compare baseline LTSY, all-period ±5% with the stock floor, and all-period ±5%
without the stock floor on one seed and a 5,000-generation budget.

- [x] P94.1 Freeze comparison targets and harness (#667)
  - [x] Add the no-stock control target
  - [x] Add the reusable comparison harness
  - [x] Record exact replay results
- [x] P94.2 Run the three 5,000-generation scenarios (#668)
  - [x] Run baseline
  - [x] Run all-period ±5% with stock
  - [x] Run all-period ±5% without stock
- [x] P94.3 Compare stock, flow, and age-class outcomes (#665)
  - [x] Replay schedules through the simulator
  - [x] Compare managed/unmanaged stock and age classes
  - [x] Record the recommendation
- [x] P94.4 Record the base scenario and close out (#666)

Acceptance:

- The three formulations use the same seed, population, and generation budget.
- The stock/no-stock schedules are compared honestly.
- A base LTSY formulation is recommended with caveats.
- Dashboard green.

## Phase 95: Factorized target-cell vectors

Parent issue: #675
Branch: `feature/p95-factorized-cell-vectors`
Status: pr-open
Report: `notes/reports/p95-factorized-target-cell-vectors.md`
PR: #685

Goal: cache one `[options]` value vector per requested factorized target cell and gather it
through the candidate rows, instead of rebuilding the padded layout every generation.

- [x] P95.1 Add factorized option-value vectors (#676)
  - [x] Add the feature/product option-value builder
  - [x] Use the vector path in the population
  - [x] Keep the display path on the padded evaluator
- [x] P95.2 Benchmark and verify the stock-cell speedup (#677)
  - [x] Compare stock and no-stock schedules
  - [x] Verify exact replay and schedule identity
  - [x] Record memory
- [x] P95.3 Record the result and close out (#678)

Acceptance:

- Vector values match the padded evaluator.
- The stock and no-stock schedules remain identical.
- The stock search is materially faster than 218.9 s.
- Dashboard green.

## Phase 96: Base LTSY watcher profile

Parent issue: #686
Branch: `feature/p96-base-ltsy-profile`
Status: pr-open
Report: `notes/reports/tsa24-ltsy-base-profile.md`
PR: #689

Goal: make the accepted all-period ±5% + managed-stock guard formulation the practical
base LTSY watcher profile.

- [x] P96.1 Default the LTSY watcher to the base profile (#687)
  - [x] Set the default target
  - [x] Use a base-profile schedule path
  - [x] Run a hot-cache smoke generation
- [x] P96.2 Record the base profile and close out (#688)
  - [x] Add the note and archive
  - [x] Update roadmap, changelog, and notes index

Acceptance:

- `run_ltsy_watch.sh` uses the base target by default.
- The smoke run writes the base-profile schedule.
- The note distinguishes base profile from definitive sustainability.
- Dashboard green.

## Phase 97: Mixed-target vector performance

Parent issue: #691
Branch: `feature/p97-mixed-target-vectors`
Status: pr-open
Report: `notes/reports/tsa24-mixed-vector-performance.md`
PR: #695

Goal: verify the P95 vector cache on the 11-cell mixed feature/product target and remove
the mixed-target runner's padded rebuild.

- [x] P97.1 Use the padded cache in the mixed-target runner (#692)
  - [x] Add the cache path
  - [x] Load the padded cache when present
  - [x] Keep the build fallback
- [x] P97.2 Benchmark the 11-cell mixed target (#693)
  - [x] Measure switch and run speed
  - [x] Verify exact objective
  - [x] Check table-cell identity
- [x] P97.3 Record the result and close out (#694)

Acceptance:

- The mixed target switch is materially faster than 4.53 s.
- Two-generation throughput is materially above 12.9 genomes/s.
- Exact objective and table-cell count are unchanged.
- Dashboard green.
## Phase 98: LTSY scenario profile library

Parent issue: #699
Branch: `feature/p98-ltsy-profiles`
Status: pr-open
Report: `notes/reports/tsa24-ltsy-profiles.md`
PR: #703

Goal: add named LTSY profiles and a watcher selector, with a JSON/CLI surface for a UI
layer.

- [x] P98.1 Add the profile library and CLI (#700)
  - [x] Add the profile schema and loader
  - [x] Add list/show/JSON/shell CLI output
  - [x] Test validation and CLI behavior
- [x] P98.2 Wire the watcher profile selector (#701)
  - [x] Add the TSA24 profile YAML
  - [x] Add `PROFILE=` selection
  - [x] Verify baseline and base selectors
- [x] P98.3 Record and close out (#702)

Acceptance:

- Profiles validate and duplicate/missing target cases fail loudly.
- `PROFILE=baseline|base|nostock` selects the correct target and schedule.
- The default remains `base`.
- Dashboard green.


## Phase 99: Scenario profile UI

Parent issue: #704
Branch: `feature/p99-profile-ui`
Status: pr-open
Report: `notes/reports/tsa24-profile-ui.md`
PR: #708

Goal: expose the named LTSY profile library through the web API and Targets tab.

- [x] P99.1 Add the profile API and serve option (#705)
  - [x] Add list/detail/apply endpoints
  - [x] Wire `ws4 serve --scenario-profiles`
  - [x] Validate apply writes
- [x] P99.2 Add the Targets-tab profile selector (#706)
  - [x] Add the selector and apply control
  - [x] Refresh targets after apply
  - [x] Disable under read-only skins
- [x] P99.3 Test, record, and close out (#707)

Acceptance:

- The API lists profiles and returns clean errors.
- Applying a profile validates and writes the target file.
- The UI selector is present and refreshes targets.
- Dashboard green.


## Phase 100: Condition-card provenance and uncertainty

Parent issue: #670
Branch: `feature/p100-condition-provenance`
Status: pr-open

Goal: show uncertainty and provenance in the condition-card Reports panel.

- [x] P100.1 Show uncertainty and provenance in the condition panel (#671)
  - [x] Add uncertainty to the card table
  - [x] Add the provenance block
  - [x] Add tests and docs
  - [x] Run dashboard and open the PR

Acceptance:

- Missing uncertainty renders as `not stated`.
- Provenance keys/values render in the panel.
- Dashboard passes.

## Phase 101: Scenario storyboard export

Parent issue: #696
Branch: `feature/p101-storyboard`
Status: pr-open

Goal: write a one-page scenario narrative from an existing run.

- [x] P101.1 Add the storyboard export and tests (#697)
  - [x] Add `build_storyboard`
  - [x] Add CLI `ws4 storyboard`
  - [x] Add tests/docs
  - [x] Run dashboard and open the PR

Acceptance: valid run writes Markdown; invalid accounts fail; storyboard names scenario, indicators, provenance, and limits; dashboard passes.

## Phase 102: Ask overlay

Parent issue: #709
Branch: `feature/p102-ask-overlay`
Status: pr-open
Report: `notes/reports/tsa24-ask-overlay.md`
PR: #712

Goal: replace the static sidebar chat panel with a compact header Ask pill and floating
assistant overlay available from every workspace.

- [x] P102.1 Move the assistant to an Ask overlay (#710)
  - [x] Add the header pill and fixed overlay
  - [x] Remove the sidebar panel and splitter
  - [x] Add open/close/Escape/focus behavior
- [x] P102.2 Validate, document, and close out (#711)

Acceptance:

- The assistant is available from every workspace.
- It does not change or resize the active workspace.
- Existing chat API/session behavior remains intact.
- Dashboard green.

## Phase 103: Profile-aware web runs

Parent issue: #713
Branch: `feature/p103-profile-runs`
Status: pr-open
Report: `notes/reports/tsa24-profile-runs.md`
PR: #717

Goal: let the web UI launch a named factorized GPU profile through the existing run
status/control/stream contract.

- [x] P103.1 Add profile execution resources and the GPU worker (#714)
  - [x] Resolve table/factorized/cache/seed resources
  - [x] Run GenomePopulation with exact replay
  - [x] Write telemetry, control, schedule, and summary
- [x] P103.2 Launch profile runs from the web UI (#715)
  - [x] Add the API profile branch
  - [x] Add Generations and Run profile controls
  - [x] Reuse the existing status/stream contract
- [x] P103.3 Test, record, and close out (#716)

Acceptance:

- A profile run launches the GPU worker.
- Exact replay is recorded in the summary.
- The web UI can start and follow the run.
- Dashboard green.

## Phase 104: SDMD pilot digitisation and trajectory evidence

Parent issue: #680
Branch: `feature/p104-sdmd-pilot`
Status: complete
Merge commit: `e5c4e9c`
Plan: `notes/reports/p87-closeout.md`, section 6
Decision: `notes/adr/0013-sdmd-as-constraint-layer.md`

Goal: replace the synthetic SDMD fixture with reviewed vector digitisation of the
public Interior Douglas-fir diagrams, generate real FVS-BC and PSP trajectories for
the pilot AUs, enforce the two solver rules deferred from P87, and close with the
pilot AU report and validation evidence.

- [x] P104.1 Digitise fdin/fdip and replace the synthetic pilot fixture (#681)
  - [x] Extract and order the `fdin` isopleths.
  - [x] Extract and order the `fdip` isopleths.
  - [x] Produce the curve-review packet with overlay figures and a checklist.
  - [x] Record the maintainer's review, reviewer, and review date.
  - [x] Add the pilot diagram file, fixture, tests, and method note.
  - [x] Digitise the natural and planted lodgepole pine `pln`/`plp` diagrams.
- [x] P104.2 Generate FVS-BC and PSP trajectories for the pilot AUs (#682)
  - [x] Run the no-cut and CT60 FVS-BC scenarios.
  - [x] Add the PSP observed check.
  - [x] Store paths with source metadata and assess them.
  - [x] Run the trajectory and physical gates.
  - [x] Build the real TSA 23 IDFdk3 PSP extract and store it in
    `ws4/sdmd/data/pilot-tsa23-idfdk3/`.
  - [x] Run one real no-cut and CT60 FVS-BC path from that tree list.
  - [x] Mine the public CCISS tables for species traits, IDFdk3 stocking,
    feasibility, site index, and a BEC crosswalk; record the derived extracts and
    limits.
  - [x] Run the FVS scenarios for a representative AU-level tree list and the
    remaining pilot species.
- [x] P104.3 Enforce the SDMD-zone rule and the per-AU entry cap (#683)
  - [x] Load per-track trajectories into the filter.
  - [x] Reject a regime outside the required zone.
  - [x] Add the cross-block `SdmdScheduleGuard` and its negative tests.
  - [x] Wire the guard into the optimizer move loop and record the rejection count.
- [x] P104.4 Pilot report, validation, and closeout (#684)
  - [x] Run the eight gates on both pilot AUs (both `warn`, method-only).
  - [x] Record the option reduction: 7 → 6 regimes / 11 → 7 entries for both AUs.
  - [x] Write the pilot evidence report in `notes/reports/p95-pilot-evidence.md`.
  - [x] Define `AU-IDFdk3-TSA23-FDI` and replace the synthetic FDI PSP/FVS input.
  - [x] Define `AU-IDFdk3-TSA23-PLI` with the natural lodgepole pine diagram and
    real PSP/FVS evidence.
  - [x] Use a representative AU-level FVS tree list for both species.
  - [x] Write the close-out report and queue the pull request.
  - [x] Wait for maintainer approval.

Acceptance:

- The pilot uses reviewed vector isopleths from a catalogued public source.
- Every stored trajectory is monotone, labelled, and assessed.
- A regime outside the required zone, or an AU over its entry cap, is infeasible.
- The eight gates pass or warn with named, acceptable reasons on the pilot data.
- `python scripts/dashboard.py` is green.
- The phase closes with a report and maintainer approval.


## Phase 105: Profile-run feedback

Parent issue: #720
Branch: `feature/p105-profile-run-feedback`
Status: pr-open
Report: `notes/reports/tsa24-profile-run-feedback.md`
PR: #728

Goal: make profile-aware GPU runs visible in the normal web run view and produce account values.

- [x] P105.1 Emit bounded schedule diffs (#721)
  - [x] Reset with the first schedule event
  - [x] Send only changed blocks afterward
  - [x] Keep the cadence bounded
- [x] P105.2 Replay final account values and close out (#722)

Acceptance:

- Profile runs emit live schedule telemetry.
- Final replay writes account values and reports.
- Exact summary and dashboard are green.

## Detailed Next Steps Notes

1. Phase 0 is complete: pull request #8 squash-merged as `97330a8`, the branch deleted, and parent
   issue #1 closed. The close-out report is `notes/reports/p0-closeout.md`.
2. Phase 1 is complete: pull request #14 squash-merged as `a3d182a`, the branch deleted, and parent
   issue #10 closed. The close-out report is `notes/reports/p1-closeout.md`.
3. Phase 2 is complete: pull request #25 squash-merged as `27b6915`, the branch deleted, and parent
   issue #15 closed. The close-out report is `notes/reports/p2-closeout.md`. Five items are deferred and
   listed in the Phase 2 section and tracked in `notes/backlog.md`.
4. P2 builds the model and the optimization stack. The stack generalizes the lab's FHOPS toolkit into a
   shared solver core; the execution substrate targets the 72-core host and the GPU. See
   `notes/design/ws4-optimization-stack.md` and `notes/design/ws4-matrix-builder-and-interop.md`.
5. Phase 3 is complete: pull request #35 squash-merged as `a8dc018`, the branch deleted, and parent
   issue #26 closed. The close-out report is `notes/reports/p3-closeout.md`, and the verification report
   is `notes/reports/p3-verify.md`.
6. Phase 4 is complete: pull request #43 squash-merged as `d8ecd72`, the branch deleted, and parent
   issue #36 closed. The annotated tag `v0.1.0` was created and pushed, and the GitHub release
   `v0.1.0` published the sdist and the wheel. The docs site and the published artifact were verified
   (P4.4, P4.6). The close-out report is `notes/reports/p4-closeout.md`.
7. Performance is the next major effort, **after** the phase 4 initial release. The release is
   functionally complete but slow on space-and-roads workloads (routing, patch accounts, edge contrast,
   and core area run inside the optimizer objective). The plan — profiling, bottleneck map, targets, and
   the ordered work packages — is `notes/design/ws4-performance.md`. The implementation is deliberately
   deferred: no optimization work lands before the release merges.
8. Phase 5 is complete: pull request #51 squash-merged as `a8cb148`, the branch deleted, and parent
   issue #44 closed. The close-out report is `notes/reports/p5-closeout.md`.
9. Phase 6 (Performance and scalability) is active on `feature/p6-performance`, parent issue #60, with
   eight work packages (#61 to #68) from the plan in `notes/design/ws4-performance.md`: the benchmark
   harness and baseline, route and simulation quick wins, a vectorized simulator core, spatial
   precompute and incremental metrics, incremental objective evaluation, solvers at scale, native
   kernels, and the guardrails.

10. Phase 6 is complete: pull request #81 squash-merged as `f5d6f27`, the branch deleted, and parent
    issue #60 closed. The close-out report is `notes/reports/p6-closeout.md`, and its acceptance
    evidence is the C5 benchmark, the incremental move cost, and the island scaling recorded there.
    Phase 7 (Parity and the analyst workflow) is active on `feature/p7-parity`, parent issue #82, with
    five tasks (#83 to #87): the command-line gaps, the `threads` setting and a scaling re-measurement,
    a sample estate, the missing notebooks and a concepts section, and patch performance under a dense
    harvest.

11. Phase 7 is complete: pull request #89 squash-merged as `1dc2c97`, the branch deleted, and parent
    issue #82 closed. The close-out report is `notes/reports/p7-closeout.md`. Its most valuable result
    was not a feature: shipping the sample estate exposed that `Optimizer.run` replayed its incumbent
    without passing the patch accounts, so a patch target was reported as a zero share carrying its
    whole penalty while the summary's own objective was zero — the search had been right. Phase 8
    (Verify the replacement claim) is active on `feature/p8-verify`, parent issue #90, with four tasks
    (#91 to #94): a parity harness against the reference outputs, the C5 results reproduced from
    documented inputs, the criterion-series and patch-state performance lever P7.5 named, and island
    scaling on a host whose load is recorded.

12. Phase 8 is complete: pull request #96 squash-merged as `e8b5248`, the branch deleted, and parent
    issue #90 closed. The close-out report is `notes/reports/p8-closeout.md`, and its acceptance
    evidence is the routing parity comparison (no differences in 37,701 comparisons against the
    reference's own per-node haul costs), the C5 figures reproduced from documented commands, the
    criterion series made 29% cheaper, and island scaling re-measured at a recorded load with its cause
    measured as the memory hierarchy. **#95 was deferred to Phase 9** rather than holding the phase open
    on an export from a licensed Windows run, and is renumbered P9.5 as a sub-issue of the new parent.
    Phase 9 (Spatial performance and memory) is active on `feature/p9-memory`, parent issue #97, with
    five tasks (#98 to #101 and #95).

13. Phase 9 is active on `feature/p9-memory`, parent issue #97: #98 to #101 are complete, #102 (the
    type gate) landed while #95 waits on the Windows export, and **#103 (growth parity against the
    reference's own yields) is next** — the reference ships its yield table, so growth can be checked
    without a licensed machine, and it narrows what the accounts comparison can mean.

    Requested while waiting, in order, after #103: **an API-first notebook** (all seven examples are
    CLI-first, so the programmatic audience is not yet first-class in the examples gallery), and then
    **capability work from the backlog's `partial` items** (succession and `produce` semantics,
    legacy-ingestion coverage, account reports). Both are outside this phase's subject — spatial
    performance and memory — so they are recorded here as planned and are launched as their own phase
    rather than folded into P9.

14. Phase 9 is **held open only for P9.5**: every other task in it is complete and closed (#98-#103),
    and #95 waits on an export from a licensed Windows run of the reference. Rather than leave the
    waiting time unused, and rather than widen P9's subject, the requested documentation work is its own
    phase: **P10 (Documentation and the API-first workflow)**, parent issue #104, branch
    `feature/p10-docs-api`, tasks #105-#107. The remaining backlog capability work — succession and
    `produce` semantics, legacy-ingestion coverage, account reports — is the phase recorded after it.

15. Phase 10 is complete: pull request #109 squash-merged as `b512cd9`, the branch deleted, and parent
    issue #104 closed. It delivered the library-path notebook the gallery was missing, a check that
    re-runs every example and reports output that has drifted from what is committed (its first three CI
    runs each found a real defect), path labels on every example, and the fix for a report that priced a
    periodic target from a single year — found by writing the notebook. Its pull request was stacked on
    `feature/p9-memory` and merged there, because Phase 9 branched it and Phase 9's own close-out has not
    run yet; the two phases now reach `main` together. Phase 9's remaining work is closed except its
    close-out, and the next phase is the derived targets the accounts comparison leaves out — the
    reference's ratios, flow constraints and patch-size distributions.

16. Phase 9 is complete: pull request #111 squash-merged as `e48c308`, the branch deleted, and parent
    issue #97 closed. It landed with Phase 10, which had been stacked on its branch and merged into it
    (`b512cd9`) — the two phases reached `main` together, as approved. Its close-out report is
    `notes/reports/p9-closeout.md`; its acceptance evidence is the shared-dataset attempt measured and
    reverted, island scaling reproducing P8.4 at a recorded load, the patch-state construction 89%
    cheaper and the curve gather 24% cheaper, the type gate widened to the package, and **the accounts
    comparison passing on both 2026 scenarios — 1,323 account-period values each** — which is also what
    found the matrix-builder defect that had been mis-attributing every managed and unmanaged account
    since the 2019 sample. Phase 11 (The derived targets and the sample's own files) is active on
    `feature/p11-derived-targets`, parent issue #112, with six tasks (#113 to #118).

17. Phase 11 is complete: pull request #119 squash-merged as `0d34412`, the branch deleted, and parent
    issue #112 closed. Its close-out report is `notes/reports/p11-closeout.md`; its acceptance evidence is
    the period convention matched to the reference's (products were 24% low and features ten times high
    before it), the flow constraints negotiated and their reporting bug closed, **routing parity on all
    25,134 node-and-mill pairs** of the 2026 sample, a patch family compared over 630 cells across six
    quantities, 959 yield-curve points reproduced from either vintage's shape, and two WS4 defects fixed
    along the way — the matrix builder's track attribution and road maintenance charged per routed flow
    rather than once per used road. Three capabilities it could not reach are named with measurements and
    are the substance of Phase 12 (**Spatial decision match**), active on
    `feature/p12-spatial-decisions`, parent issue #120, with six tasks (#121 to #126).

18. Phase 12 is complete: pull request #127 squash-merged as `35e96a9`, the branch deleted, and parent
    issue #120 closed. Its close-out report is `notes/reports/p12-closeout.md`; its acceptance evidence is
    the destination decisions compared block-period by block-period for the first time (the reference's
    splits read from its own model, deciduous matching to **4 units in 2.78 million** and conifer to
    **91.7%** of block-periods), the route report folded into the model's periods and written per
    destination, `period_width` wired through at last, and a parity mode that names its one deliberate
    divergence and measures it (**+4.2%**, **+42.4%** and **×5.24** of parity). Four things were refused
    or limited with the measurement that says why — a product patch criterion whose values land ten years
    late, the attractor, the patch components, and the single route-report column `LENGTH` — and two more
    WS4 defects were found on the way: **27 products were being routed to the mills as wood**, and road
    maintenance was charged 7.0× in the route accounts of what the report charged. The deferred items are
    triaged in `notes/backlog.md` and are the subject of Phase 13.
19. Phase 15 is complete: pull request #139 squash-merged as `f22a026`, the branch deleted, and parent
    issue #138 closed. Its close-out report is `notes/reports/p15-closeout.md`. The acceptance evidence
    is the synthetic oracle (a full-span band cuts the 490 ha lattice to 210 ha, a partial band leaves
    450 ha, and the patch account cannot rank the two full bands) and the TSA23 bridge instance, where
    the **compartment** reading reproduced the fire ranking — largest 82,800 / 104,600 / 187,173 ha and
    area-weighted mean 25,675 / 31,604 / 46,419 ha against 19,640 / 19,870 / 20,298 ha burned — after
    the phase's first, **directed** definition was measured to read a boundary corridor (3,390.6 ha
    identical for all three patterns) and to reverse the mean. The account is wired into a run and the
    optimizer and documented in `docs/reference/spatial.rst`. Four limits are recorded rather than
    claimed: the bridge treats 177,088 ha of whole blocks against WS4's ~46,600 ha of managed fragments;
    the fire spread is 3% on one seed; the ordering holds from a 60° to a 90° cone and flips at 45°; and
    the FT product's curve still reads 4.0. Those are the subject of the proposed P16 (the bridge at the
    same footprint, the load-time 4× check, and the account's final shape).
20. Phase 14 is complete: pull requests #135 (`809cc1d`) and #137 (`cc37fde`) merged, and parent issue
    #133 closed. Its close-out report is `notes/reports/p14-closeout.md`. The criteria that the phase
    had deferred are now measured on the TSA23 instance: with `--seed-greedy` the run reaches **penalty
    0.00** at **$199,999,193** against the $200,000,000 ceiling (9,999.96 ha treated), where unseeded it
    stops at **15,758.97**; the corrected five-year targets, both bounds on the cost account, reach
    **0.00** as well. Both seeded runs report `time_limit_reached: false`, so the budget did not cut
    them. The v1 floor is read through a dataset curve that reports 4× the treated hectares; that is a
    compile defect, recorded in the report and left to P16.2's load-time guard.
21. Phase 16 is complete: pull request #142 (`P16.2`) merged as `8f0f6d4`, the documentation pull request
    that carries this note and the reports merged, and parent issue #141 closed. The matched-footprint
    rerun (P16.1) is a **negative** result: at the ~54,000 ha WS4 can treat, the fire model's ranking is
    not stable across five seeds (mean order clumped < random < barrier, the reverse of the published
    order, with a 0.38% gap against a 15% seed range), so the P15 bridge validation is withdrawn and
    the account stands as a fragmentation metric, not a fire-response proxy. P16.2 fixed the real 4×
    cause — 1,515,465 exact duplicate product rows, not a 4.0 curve — in the builder and in the loader
    warning. Reports: `notes/reports/p16-bridge-matched.md` and `notes/reports/p16-closeout.md`.
22. Phase 13 is complete: parent issue #128 closed. P13.1 and P13.2 were merged earlier (#130, #132);
    the two items that remained — what the route report's `LENGTH` counts and its distance unit — were
    resolved by P17: `LENGTH` is the **distinct road used in the period, counted once**, and
    `AVERAGEHAULDIST` is reported in kilometres, the reference's unit. Patch membership and the
    reference's per-segment road construction remain named as unverifiable/not required. Report:
    `notes/reports/p13-closeout.md`.
23. Phase 17 is complete: parent issue #145 closed. Pull requests #147 (opened roads), #148 (period
    `LENGTH`), #149 (period maintenance) and the report pull request merged. The accounting definitions
    now match the reference — `LENGTH` 0.77×, maintenance 0.93×, volume 1.00× — after two period-quantity
    defects were found and fixed (annual distinct lengths summed; maintenance charged per year). The
    remaining difference is a **model-objective** one, named: the reference builds 1.9× more road at the
    same cost per metre and hauls 22% farther at 0.46× the cost per unit-km, because its solve chooses
    the road set and the assignment jointly. Reports: `p17-opened-roads.md`, `p17-tradeoff.md`,
    `p17-closeout.md`. Next: P18.
24. Phase 87 (Stand density management and AU Explorer) was launched on
    `feature/p87-sdmd-au-explorer`, parent issue #628, with tasks #629 to #636. The maintainer
    requested it directly alongside other parallel expansion sessions, so it starts from `main`
    while Phase 86 is `pr-open`. The plan is `notes/plans/ws4-sdmd-au-explorer.md`; the layer is a
    diagnostic and constraint layer (ADR 0013), not a growth model. P87.1 was the first bounded
    move: the schema, the ADR, a two-AU fixture, and tests, with no ingestion, UI, or solver work.
25. Phase 87 is `pr-open`: pull request #658 queues the SDMD and AU Explorer phase, with the
    close-out report in `notes/reports/p87-closeout.md`. The fixture validation warns rather
    than fails (provisional diagram, no supplied initial volume, one extrapolated demo path);
    the 863 m3/ha gate fails against an 800 limit and 1,173 m3/ha is flagged above 1,133.8.
    Trajectory-zone rejection and a cap across blocks in one AU are deferred with the reasons
    in #635. Next: approve the close-out, then launch the next free phase (P95 today; P91-P94 are taken).
26. Phase 87 is complete: pull request #658 squash-merged as `d650b11`, the branch
    deleted, and parent issue #628 closed. Main CI runs `41411188534` and
    `41411188586` on `d650b11` succeeded. Phase 95 (SDMD pilot digitisation and
    trajectory evidence) is active on `feature/p95-sdmd-pilot`, parent issue #680,
    with tasks #681 to #684. P104.1 is the first bounded move: digitise `fdin`/`fdip`
    into reviewed vector isopleths and replace the synthetic pilot fixture.
## Phase 106: AU evidence depth

Parent issue: #723
Branch: `feature/p106-au-evidence`
Status: complete
Merge commit: `7cec6b6`
Plan: `notes/reports/p104-closeout.md`, section 6
Decision: `notes/adr/0013-sdmd-as-constraint-layer.md`

Goal: close the evidence limits carried out of P104: the unresolved `fdin`
high-TPH crown closure, the single-cluster FVS paths, and the missing initial
volume for the two real pilot AUs.

- [x] P106.1 Recover the fdin high-TPH crown closure (#724)
  - [x] Re-read the PDF vector paths and separate the joined branches.
  - [x] Store the recovered continuous curve.
  - [x] Update the overlay, review packet, and diagram test.
- [x] P106.2 Build AU-level FVS ensembles (#725)
  - [x] Build a multi-cluster representative tree list with plot weights.
  - [x] Run the untreated and CT60 scenarios across the documented range.
  - [x] Store and assess the multi-cluster paths.
- [x] P106.3 Add measured initial volume (#726)
  - [x] Derive the value and source for both AUs.
  - [x] Add the gate, API, and report fields.
  - [x] Test supplied, missing, and invalid values.
- [x] P106.4 Pilot validation and closeout (#727)
  - [x] Run both pilot gates and the eight validation gates.
  - [x] Update the evidence and closeout reports.
  - [x] Queue the pull request and wait for approval.

Acceptance:

- `fdin` has a complete closure or a reviewed truncation.
- FVS evidence is an ensemble or a documented multi-cluster set.
- Both AUs supply a measured initial volume with provenance.
- Every remaining warning is named and accepted.
- `python scripts/dashboard.py` is green.

## Phase 107: Profile target telemetry

Parent issue: #730
Branch: `feature/p107-profile-target-telemetry`
Status: pr-open
Report: `notes/reports/tsa24-profile-target-telemetry.md`
PR: #740

Goal: emit active target values and yearly series from the GPU profile worker and pass
them through the web stream.

- [x] P107.1 Emit target telemetry from the profile worker (#732)
  - [x] Build values from the best genome
  - [x] Include the yearly series
  - [x] Use the bounded cadence
- [x] P107.2 Wire profile target events and close out (#733)

Acceptance:

- Profile target events reach the live target table/chart.
- Run profile applies the selected profile targets first.
- Exact summary and dashboard are green.

## Phase 108: Profile-run report package

Parent issue: #742
Branch: `feature/p108-profile-run-reports`
Status: pr-open
Report: `notes/reports/tsa24-profile-run-reports.md`
PR: #744

Goal: make profile runs write the standard report artifacts and ending inventory.

- [x] P108.1 Write profile-run report artifacts (#743)

Acceptance:

- Report accounts, targets, and ending inventory exist.
- Summary includes ending inventory.
- Base profile remains exact; dashboard green.

## Phase 109: Report provenance sidecars

Parent issue: #734
Branch: `feature/p108-report-provenance`
Status: pr-open
Report: `notes/reports/p108-report-provenance.md`

Goal: make a report directory auditable by writing a provenance sidecar that names and
hashes the report tables, records the source metadata that shaped them, identifies the run
and dataset where available, and states uncertainty explicitly.

- [x] P109.1 Report provenance sidecar, API exposure, and Reports-tab badge (#738)
  - [x] Add the sidecar writer to `ws4/report.py`
  - [x] Record report and source metadata hashes, identifiers, and uncertainty status
  - [x] Expose the sidecar through the reports API and Reports tab
  - [x] Add focused tests and the reference documentation
  - [x] Update the roadmap and changelog and run the dashboard

Acceptance:

- `write_report` writes `report_provenance.json` beside the report tables.
- Report and source metadata digests recompute from the files.
- Uncertainty is explicitly `not_stated` unless real uncertainty metadata exists.
- Missing or invalid metadata and files are recorded without raising.
- Existing report CSV contents and model behaviour do not change.
- `/api/runs/{run}/reports` exposes the recorded provenance.
- The Reports tab shows a provenance badge and links.
- `python scripts/dashboard.py` is green.

## Phase 110: Optional-factorized GPU profiles

Parent issue: #745
Branch: `feature/p110-tsa27-gpu-profile`
Status: pr-open
Report: `notes/reports/tsa27-gpu-profile.md`
PR: #748

Goal: let GPU profile runs use an existing effect table and cache without a
factorized archive, then expose a TSA 27 s8 profile.

- [x] P110.1 Allow factorized-optional GPU profile runs (#746)

Acceptance:

- A profile can run with table, cache directory, and seed only.
- Mapping-style candidate caches work without a rebuild.
- TSA 27 s8 produces an exact replay.
- Dashboard green.

## Phase 111: Preserve zero-generation profile runs

Parent issue: #751
Branch: `fix/p111-zero-generations`
Status: pr-open
PR: #752

Goal: keep an explicit zero-generation profile request instead of coercing it to
the default 5000 generations.

- [x] P111.1 Preserve zero generations and add a regression test

Acceptance:

- `generations: 0` reaches the worker as `--generations 0`.
- The run response reports zero.
- A focused regression test covers the zero case.

## Phase 112: TSA 29 GPU profile

Parent issue: #755
Branch: `feature/p112-tsa29-gpu-profile`
Status: pr-open
Report: `notes/reports/tsa29-gpu-profile.md`
PR: #757

Goal: validate the existing TSA 29 table and expose a `base` GPU profile.

- [x] P112.1 Validate and expose TSA 29 GPU profile (#756)

Acceptance:

- Zero-generation replay is exact.
- The portal exposes `base` for TSA 29.
- GPU readiness and portal docs reflect three profile instances.

## Phase 113: Map capability fallback

Parent issue: #758
Branch: `feature/p113-map-fallback`
Status: pr-open
Report: `notes/reports/tsa24-map-fallback.md`
PR: #761

Goal: expose geometry capability and replace doomed map requests with an
explicit unavailable state when a dataset has no geometry layer.

- [x] P113.1 Add geometry capability and map fallback (#759)

Acceptance:

- `/api/summary` reports geometry capability.
- The browser shows a map-unavailable panel without geometry.
- Direct map APIs keep the naming 404.
- Dashboard green.

## Phase 114: Scenario price paths

Parent issue: #749
Branch: `feature/p114-prices-v1`
Status: pr-open
Report: `notes/reports/p114-prices.md`
PR: #760

Goal: add a typed, read-only `prices.v1` scenario price-path table and a CLI/report
surface that compares named paths with the base path, carries provenance, and repeats a
`not a forecast` caveat.

- [x] P114.1 Add the `prices.v1` reader and comparison report (#750)
  - [x] Define the schema and validate the named paths, grid, units, and caveat
  - [x] Build the base-relative comparison and the per-path/product summary
  - [x] Write the CSV, Markdown report, and provenance sidecar with digests
  - [x] Add the CLI command and the synthetic fixture
  - [x] Add unit, contract, and CLI tests
  - [x] Add the reference documentation, roadmap, and changelog
  - [x] Run `python scripts/dashboard.py`

Acceptance:

- The loader rejects a missing base path, an unknown path, a duplicate row, an
  incomplete product/period grid, inconsistent units or currency/region, a non-finite
  or negative value, and a missing or misleading caveat.
- `ws4 price-paths` writes `price_path_comparison.csv`, `price_path_report.md`, and
  `price_path_provenance.json`.
- The comparison reports the base value, absolute delta, and percent delta for every
  path/product/period, and the report and sidecar repeat the `not a forecast` caveat.
- No objective, constraint, growth, schedule, or solver behaviour changes.

- `python scripts/dashboard.py` is green.

## Phase 115: TSA 24 source geometry

Parent issue: #765
Branch: `feature/p115-tsa24-source-geometry`
Status: pr-open
Report: `notes/reports/tsa24-source-geometry.md`
PR: #766

Goal: restore a real TSA 24 map layer from the public source stand geometry.

- [x] P115.1 Source geometry, provenance, and portal wiring

Acceptance:

- All 458,708 source rows match the compiled fragments.
- Geometry bounds and map joins work.
- The regeneration script and source hashes are recorded.

## Phase 116: TSA 24 map performance

Parent issue: #767
Branch: `feature/p116-tsa24-map-performance`
Status: pr-open
Report: `notes/reports/tsa24-map-performance.md`
PR: #774

Goal: keep the TSA 24 map usable at 458k polygons.

- [x] P116.1 Add bounds sidecar and TSA24 overview

Acceptance:

- Bounds reads use the sidecar.
- Low-zoom MVT uses the overview.
- Dashboard green.

## Phase 120: SDMD atlas completion

Parent issue: #731
Branch: `feature/p120-sdmd-atlas`
Status: complete
Merge commit: `a7e83e3`
Plan: `notes/reports/p106-closeout.md`
Decision: `notes/adr/0013-sdmd-as-constraint-layer.md`

Goal: turn the four-diagram pilot into the usable public BC SDMD set. Build a
reusable digitisation and QA path, digitise the remaining natural and planted
PDFs, and record the species/BEC coverage.

- [x] P120.1 Build the digitisation and QA pipeline (#735)
  - [x] Capture PDF path extraction, axis calibration, and label matching.
  - [x] Emit diagram JSON, figrecover overlay, and review manifest.
  - [x] Test calibration and curve ordering.
- [x] P120.2 Digitise the remaining natural diagrams (#736)
  - [x] `fdcn` stored provisional; vector curves plus a raster crown-closure trace.
  - [x] Added `ws4.sdmd.trace` for reusable dotted-curve tracing.
  - [x] `ssn` stored provisional; vector curves plus a raster crown-closure trace.
  - [x] `hwn` stored provisional; vector curves plus a raster crown-closure trace.
  - [x] `swn` stored provisional; vector curves plus a raster crown-closure trace.
  - [x] `cwn` stored provisional; vector curves plus a raster crown-closure trace.
  - [x] Add source entries, overlays, and tests.

- [x] P120.3 Digitise the remaining planted diagrams (#737)
  - [x] `fdcp` stored provisional.
  - [x] `ssp` stored provisional.
  - [x] `hwp` stored provisional.
  - [x] `cwp` stored provisional.
  - [x] `swp` stored provisional.
  - [x] Record the planted top-height assignments.

- [x] P120.4 Species/BEC coverage and closeout (#739)
  - [x] Update the source catalog and coverage table.
  - [x] Write the closeout report and queue the PR.

Acceptance:

- Every remaining public PDF has a vector JSON or a named refusal.
- Every diagram has a source hash and a review status.
- `validate_diagram` passes for every stored diagram.
- Coverage is stated without overclaiming BEC specificity.

## Phase 121: BEC crosswalk and AU integrity

Parent issue: #769
Branch: `feature/p121-bec-integrity`
Status: complete
Merge commit: `c5ef547`
Plan: `notes/reports/p120-atlas-coverage.md`
Decision: `notes/adr/0013-sdmd-as-constraint-layer.md`

Goal: resolve the WS4/CCISS BEC label differences and add an AU integrity check
that refuses impossible BEC/TSA/species combinations before evidence enters an AU.

- [x] P121.1 Classify the BEC crosswalk (#770)
  - [x] Classify exact, split, retirement, and absent labels.
  - [x] Write the review table and notes.
  - [x] Test the counts and examples.
  - [x] Check against the official BECdb v13 current and retired tables.
- [x] P121.2 Add the AU integrity validator (#771)
  - [x] Parse the AU label and store metadata.
  - [x] Check BEC coverage, retirement, and impossible combinations.
  - [x] Test pass, fail, retired, no-coverage, and unknown cases.
- [x] P121.3 Wire and test the validator (#772)
  - [x] Run it on store load or report.
  - [x] Surface findings through the store error and API/CLI.
- [x] P121.4 Coverage and closeout (#773)
  - [x] Update docs, roadmap, and changelog.
  - [x] Write the closeout report and queue the PR.

Acceptance:

- Every WS4 BEC label is current, retired with a version, or absent with evidence.
- Invalid, retired, or uncovered AU combinations fail closed.
- The crosswalk and coverage are versioned.
- `python scripts/dashboard.py` is green.

## Phase 122: Run timeline and interaction uplift

Parent issue: #775
Branch: `feature/p122-ui-timeline`
Status: pr-open
Plan: `notes/design/ws4-ui-port-plan.md`
PR: #783

Goal: port the highest-value, low-friction interaction patterns from the FRESH
lab web projects into the WS4 shell.

- [x] P122.1 Run snapshot cards (#776)
- [x] P122.2 Period playback (#777)
- [x] P122.3 Schedule timeline (#778)
- [x] P122.4 Feedback and shortcuts (#779)

Acceptance:

- Run snapshot cards use the existing run summary.
- Play advances periods and stops safely.
- Timeline is built from schedule.csv and selects periods.
- Toast/help/shortcuts and empty states are wired.
- Dashboard green.

## Phase 123: Assistant context and action chips

Parent issue: #780
Branch: `feature/p123-assistant-context`
Status: complete
Merge commit: `7a66ee3`
Plan: `notes/design/ws4-ui-port-plan.md`
Report: `notes/reports/p123-closeout.md`
PR: #804

Goal: make Ask aware of the current screen and offer safe follow-up actions.

- [x] P123.1 Assistant context and action chips (#800)
  - [x] Send the current run, workspace, period, block, profile, filter, and account.
  - [x] Parse and validate assistant action chips against a safe whitelist.
  - [x] Render chips that navigate or fill a prompt without changing data.
  - [x] Test context, validation, rendering, and the dashboard.

Acceptance:

- The context packet names each supplied screen field.
- Chips are bounded to safe view changes and cannot edit data or start runs.
- Existing tool summaries and `/api/chat` permissions are unchanged.
- `python scripts/dashboard.py` is green.

## Phase 124: 3D estate replay

Parent issue: #781
Branch: `feature/p124-3d-replay`
Status: complete
Merge commit: `9680323`
Plan: `notes/design/ws4-ui-port-plan.md`
Report: `notes/reports/p124-3d-replay.md`
PR: #816

Goal: add an experimental coarse 3D block replay without machine/terrain editing.

- [x] P124.1 3D estate replay (#815)
  - [x] Add the Map-workspace 3D toggle and overlay.
  - [x] Extrude coarse block polygons by treatment/age and period.
  - [x] Sync selection and period with the 2D map.
  - [x] Gate the view on a block budget and name the refusal.
  - [x] Test projection, height, shell wiring, and dashboard.

## Phase 125: Stabilize period playback and map paging

Parent issue: #784
Branch: `fix/p125-playback-map-race`
Status: pr-open
Report: `notes/reports/p125-playback-map-race.md`
PR: #786

Goal: prevent playback from racing map loads and prevent stale period
responses from painting over newer periods.

- [x] P125.1 Serialize playback and guard stale map loads (#785)

Acceptance:

- Older map requests cannot overwrite newer periods.
- Playback waits for a load and a settle interval.
- The full-screen map loading overlay is suppressed during playback.
- Browser smoke and dashboard pass.

## Phase 126: Stabilize playback controls and cadence

Parent issue: #787
Branch: `fix/p126-playback-controls`
Status: pr-open
Report: `notes/reports/p126-playback-controls.md`
PR: #788

Goal: keep the playback control stationary and make playback cadence practical.

- [x] P126.1 Stabilize the control slot and reduce settle delay

Acceptance:

- Play/Pause does not move while playback runs.
- Playback advances at a practical cadence without overlap.
- Browser smoke and dashboard pass.

## Phase 127: Fix target chart edits and Solve semantics

Parent issue: #791
Branch: `fix/p127-target-chart-solve`
Status: pr-open
Report: `notes/reports/p127-target-chart-solve.md`
PR: #793

Goal: make chart edits affect the level row and keep Solve on current targets.

- [x] P127.1 Edit target chart level rows (#792)

Acceptance:

- Chart edits update the non-flow level row.
- Saved values round-trip through `api/targets.json`.
- Solve sends the configured time limit without a profile field.
- Browser smoke and dashboard pass.

## Phase 128: Sync target chart edits into the table

Parent issue: #794
Branch: `fix/p128-target-chart-table-sync`
Status: pr-open
Report: `notes/reports/p128-target-chart-table-sync.md`
PR: #796

Goal: keep chart edits and table inputs consistent before Solve.

- [x] P128.1 Sync target chart edits into table inputs (#795)

Acceptance:

- Chart edits update matching table inputs.
- Solve posts edited values and time budget.
- Browser smoke and dashboard pass.

## Phase 129: GPU profile current targets and budget

Parent issue: #798
Branch: `feature/p129-gpu-profile-current-targets`
Status: pr-open
Report: `notes/reports/p129-gpu-current-targets.md`
PR: #801

Goal: run the GPU profile worker with current target edits and a wall-clock budget.

- [x] P129.1 Add GPU current-target and time-budget options (#799)

Acceptance:

- Profile worker accepts `--targets` and `--max-seconds`.
- Web command passes both.
- Run profile saves current edits and does not apply the profile target.
- Browser smoke and dashboard pass.

## Phase 130: Route Solve through the GPU profile path

Parent issue: #802
Branch: `feature/p130-solve-gpu-profile`
Status: pr-open
Report: `notes/reports/p130-solve-gpu-profile.md`
PR: #803

Goal: make Solve use the selected GPU profile when available.

- [x] P130.1 Route Solve through the current-target GPU profile

Acceptance:

- Solve on TSA27 starts a GPU profile run.
- It uses the edited target cache and time budget.
- Browser smoke and dashboard pass.

## Phase 131: Profile time budget overrides generations

Parent issue: #805
Branch: `fix/p131-profile-time-budget`
Status: pr-open
Report: `notes/reports/p131-profile-time-budget.md`
PR: #807

Goal: make a declared time budget authoritative for profile runs.

- [x] P131.1 Override generations with a profile time budget (#806)

Acceptance:

- Time budget sends the 1,000,000 generation cap.
- Short time runs stop by elapsed time.
- Browser smoke and dashboard pass.

24. Shared-kernel adoption is active (2026-11-04): WS4's generic operator registry, solvers, cooling,
    and control surface now come from `fresh-solutions` 0.9; the domain objective, incremental
    evaluator, constraints, patch/spatial/route models, MIP layer, and `Optimizer` remain in WS4. The
    full suite passes and strict mypy is clean. The design note is
    `notes/design/shared-kernel-adoption.md`; FHOPS is the second adapter.

## Phase 132: Adversarial audit remediation

Parent issue: #809
Branch: `feature/p132-audit-remediation`
Status: complete
Merge commit: `fa6197f`
Plan: `notes/reports/p132-audit-remediation-plan.md`
Report: `notes/reports/p132-audit-remediation.md`
PR: #814

Goal: close the P121/P123 audit findings across AU metadata integrity, BEC
crosswalk counts, assistant input hardening, and evidence traceability.

- [x] P132.1 AU metadata integrity and TSA normalization (#810)
- [x] P132.2 BEC crosswalk count and phase corrections (#811)
- [x] P132.3 Assistant chip hardening (#812)
- [x] P132.4 Evidence, process, and reproducibility (#813)

Acceptance:

- Contradictory AU metadata cannot enter a store.
- Crosswalk counts are unique-relationship counts and phase-aware.
- Assistant malformed input cannot produce a 500 or marker leakage.
- Reports, issues, and data sources agree with the evidence.
- `python scripts/dashboard.py` is green.

## Phase 133: BC-wide SDMD coverage registry

Parent issue: #817
Branch: `feature/p133-bc-coverage`
Status: complete
Merge commit: `ae9aeb0`
Report: `notes/reports/p133-bc-coverage.md`
PR: #819

Goal: make every current BEC label inspectable, with its applicable diagrams,
review state, and explicit AU evidence gap.

- [x] P133.1 BC-wide coverage registry and selector (#818)
  - [x] Build a 219-row BEC coverage table.
  - [x] Add `/api/sdmd/coverage` and `/api/sdmd/coverage/{bec}`.
  - [x] Add the SDMD coverage selector and gap messages.
  - [x] Test counts, endpoints, and shell wiring.

Acceptance:

- Every current BEC label has a row.
- Reviewed, provisional, and no-diagram rows are distinct.
- The selector names the gap instead of substituting an unrelated AU.
- `python scripts/dashboard.py` is green.

## Phase 134: SDMD coverage closure

Parent issue: #820
Branch: `feature/p134-coverage-closure`
Status: complete
Merge commit: `65e295e`
Report: `notes/reports/p134-coverage-closure.md`
PR: #823

Goal: turn the BC coverage registry into a named work queue and audit the
remaining AU evidence.

- [x] P134.1 Gap triage and provisional review queue (#821)
  - [x] Add `gap_reason` and `gap_action` to all coverage rows.
  - [x] Split 161 gaps into 150 variant gaps and 11 no-Atlas-zone labels.
  - [x] Build the 10-diagram / 57-label review queue.
  - [x] Show gap reason/action in the selector.
  - [x] Audit TSA 24/27/29 evidence blockers.

Acceptance:

- Every gap has a reason and next action.
- Every provisional diagram has a review row.
- No diagram is self-approved.
- Dashboard green.

## Phase 135: BC SDMD applicability correction

Parent issue: #824
Branch: `feature/p135-bec-applicability`
Status: complete
Merge commit: `56cdc21`
Report: `notes/reports/p135-bec-applicability.md`
PR: #826

Goal: apply the public Atlas zone-level BEC applicability instead of treating
every BEC label as a missing variant-specific diagram.

- [x] P135.1 Apply Atlas BEC applicability to coverage (#825)
  - [x] Map `bec_main`/`bec_rare` to current BEC labels.
  - [x] Add `reviewed_variant`, `reviewed_zone`, `mixed_zone`, `no_diagram`.
  - [x] Rebuild the 10-diagram review queue.
  - [x] Update API, selector, tests, source manifest, and docs.

Acceptance:

- Zone-level applicability is visible, not hidden.
- Reviewed and provisional components are counted separately.
- The 4 no-diagram labels are named.
- Dashboard green.

## Phase 136: Pareto solution-space explorer

Parent issue: #827
Branch: `feature/p136-pareto-explorer`
Status: complete
Merge commit: `7442591`
Report: `notes/reports/p136-solution-space.md`
Design: `notes/design/ws4-pareto-explorer.md`
PR: #829

Goal: port a multi-dimensional Pareto solution-space explorer into the WS4 web UI.

- [x] P136.1 Exact full-member solution-space read model (#828)
- [x] P136.2 Interactive 3D Pareto explorer
- [x] P136.3 Bounded multi-dimensional weight scans and parallel members
- [x] P136.4 Cross-links, docs, and browser verification

Acceptance:

- A portfolio with N successful members exposes all N points and an exact front.
- Dominated points are retained and labelled; all, front, and near-front views work.
- The 3D workspace loads a saved portfolio artifact.
- Axis, colour, size, opacity, and filter mappings are interactive.
- Selected members can be inspected and their schedules opened.
- Tests and the green dashboard pass.

## Phase 137: Source-complete SDMD diagram review

Parent issue: #830
Branch: `feature/p137-diagram-review`
Status: complete
Merge commit: `37b559d`
Report: `notes/reports/p137-diagram-review.md`
Packet: `notes/review/p137-provisional-review.md`
PR: #833

Goal: review and re-digitize the coastal diagrams from their source vector paths.

- [x] P137.1 Source-complete diagram review packet (#831)
  - [x] SHA-256-check source PDFs and render source pages.
  - [x] Build stored-curve plots and numeric inventories.
  - [x] Overlay stored curves on source pages and inspect them.
  - [x] Match every printed curve label to a source path; keep unlabelled interior members.
  - [x] Replace crown-closure traces with source vector paths.
  - [x] Add the display-only CAI band.
  - [x] Name the four no-diagram decisions.
- [x] P137 close-out: all 14 public Atlas diagrams are reviewed; the provisional
  queue is empty and coverage is 214 reviewed_zone, 1 reviewed_variant, and 4
  no_diagram.

Acceptance:

- All 14 public Atlas diagrams are marked reviewed.
- The provisional review queue is empty.
- Overlay findings and source path maps are recorded with evidence.
- The FreshForge line-import recipes are validated and locked.
- Dashboard green.

## Phase 138: Pareto member to map/Plan

Parent issue: #834
Branch: `feature/p138-pareto-to-plan`
Status: complete
Merge commit: `b82dbcf`
Report: `notes/reports/p138-pareto-to-plan.md`
PR: #836

Goal: open a portfolio member's schedule as a real run and close the explorer-to-Plan loop.

- [x] P138.1 Outcome-front alignment and member promotion (#835)
- [x] P138.2 Open-on-map and compare-pinned browser actions
- [x] P138.3 Docs, browser verification, and close-out

Acceptance:

- Search and the explorer show the same outcome-front count.
- A selected member promotes to a direct run id and opens on the map.
- The promoted run has a source sidecar naming the portfolio, member, factors, and metrics.
- A pins pair can open the existing spatial comparison view.
- Promoted runs remain inside the runs root.
- Tests, browser smoke, and dashboard pass.

## Phase 139: Target-faithful promoted runs

Parent issue: #837
Branch: `feature/p139-target-faithful`
Status: complete
Merge commit: `97b9ea3`
Report: `notes/reports/p139-target-faithful.md`
PR: #839

Goal: make a promoted Pareto run report against its own scaled target file.

- [x] P139.1 Target-faithful promoted runs (#838)

Acceptance:

- A promoted run copies its member target file.
- Its target status and target series use the member file, not the live file.
- The run summary exposes portfolio source metadata.
- Existing promoted runs are upgraded safely.
- Tests, browser smoke, and dashboard pass.

## Phase 140: Period target dimensions

Parent issue: #840
Branch: `feature/p140-target-dimensions`
Status: complete
Merge commit: `b11e105`
Report: `notes/reports/p140-target-dimensions.md`
PR: #842

Goal: make 5-7D target-weight scans usable from the live periodic target rows.

- [x] P140.1 Period target scan builder (#841)

Acceptance:

- The scan builder lists per-period target dimensions.
- A 5-period scaffold writes five `account@period=...` groups.
- The generated scan goes through the existing portfolio path.
- Tests, browser smoke, and dashboard pass.

## Phase 141: Portfolio target preparation

Parent issue: #843
Branch: `feature/p141-portfolio-target-prep`
Status: complete
Merge commit: `9b177c2`
Report: `notes/reports/p141-portfolio-target-prep.md`
PR: #845

Goal: make live portfolio scans runnable when flow targets cannot be satisfied from an
empty starting schedule.

- [x] P141.1 Level-only targets and initial schedules (#844)

Acceptance:

- Level-only creates a flow-free target file in the output directory.
- Initial schedule is forwarded only when configured.
- The live Search launcher can run a meaningful scan without manual CLI setup.
- Tests, browser smoke, and dashboard pass.

## Phase 142: Default stock-guarded even-flow scenario

Parent issue: #846
Branch: `feature/p142-default-stock90`
Status: complete
Merge commit: `f217cfe`
Report: `notes/reports/p142-default-stock90.md`
PR: #848

Goal: give every runnable instance a useful even-flow + 90% growing-stock default.

- [x] P142.1 Default stock90 scenario generation (#847)

Acceptance:

- Every runnable instance gets a generated default target or a named fallback.
- The default includes a 90% final-period stock floor.
- The target table shows the default on first load.
- Solve uses a three-minute default budget.
- Tests and dashboard pass.

## Phase 143: Web UI trust and cleanup

Parent issue: #849
Branch: `feature/p143-web-trust`
Status: complete
Merge commit: `2e51922`
Report: `notes/reports/p143-web-trust.md`
PR: #851

Goal: close the remaining web trust issues around state caches, artifact ordering,
promoted-run targets, and default profiles.

- [x] P143.1 Target-aware cache and artifact ordering (#850)
- [x] P143.2 Promoted Plan member targets and profile alignment
- [x] P143.3 TSA29 fallback validation and close-out

Acceptance:

- A target change cannot reuse a stale seed-state cache.
- Newest usable portfolio artifacts open by default.
- Failed artifacts are identified and do not masquerade as usable fronts.
- Promoted Plan separates member targets from live targets.
- Profile loading preserves the stock guard.
- Tests, browser smoke, and dashboard pass.

## Phase 144: Stochastic landscape engine

Parent issue: #852
Branch: `feature/p144-stochastic-landscape`
Status: complete
Merge commit: `d6522e3`
Report: `notes/reports/p144-closeout.md`
PR: #872

Goal: merge the deterministic estate-optimization core with stochastic, spatially explicit,
discrete-event landscape processes in one engine. Decisions and ecological processes become two
event sources over one spatial state; a deterministic run is a stochastic run conditioned on one
realized random tape.

Design note: `notes/design/ws4-stochastic-landscape.md`

- [x] P144.1 Write the design note and contracts (#853)
- [x] P144.2 Add the event record, random tape, and replay validator (#854)
- [x] P144.3 Add the ecosystem package and cohort state extension (#855)
- [x] P144.4 Add the fire vertical slice (#856)
- [x] P144.5 Add scenario ensembles and risk targets (#857)
- [x] P144.6 Verify and close out (#858)

Acceptance:

- Same inputs and seed produce an identical event log and account values.
- Common random numbers hold across candidate schedules.
- A fire process can be applied to a compiled dataset without changing the management contract.
- A risk-aggregated target (mean or CVaR) can be optimized and replayed.
- Area and carbon conservation checks pass.
- `python scripts/dashboard.py` is green.

## Phase 145: Multi-account portfolio target scaffold

Parent issue: #859
Branch: `feature/p145-multi-account-targets`
Status: complete
Merge commit: `a33443a`
Report: `notes/reports/p145-multi-account-targets.md`
PR: #861

Goal: build a 5-7 account portfolio target set without changing live Solve targets.

- [x] P145.1 Multi-account scaffold targets (#860)

Acceptance:

- A user can add 5-7 accounts and review target rows.
- The portfolio launch validates and uses the scaffold file.
- Live target files remain unchanged.
- Browser and API tests pass.

## Phase 146: Live multi-account portfolio scan

Parent issue: #862
Branch: `feature/p146-live-multi-account-scan`
Status: complete
Merge commit: `65c5daf`
Report: `notes/reports/p146-live-multi-account-scan.md`
PR: #864

Goal: validate the multi-account scaffold through a real TSA27 browser run.

- [x] P146.1 Honor API request options for portfolio launch (#863)

Acceptance:

- The run uses `targets-scaffold.yaml`, not the live target file.
- Members complete without failures.
- The Pareto workspace shows the multi-account front.
- A front member opens on the map.

## Phase 147: Diverse multi-account scaffold

Parent issue: #865
Branch: `feature/p147-diverse-scaffold`
Status: complete
Merge commit: `efcddd4`
Report: `notes/reports/p147-diverse-scaffold.md`
PR: #867

Goal: select diverse account families and produce a meaningful multi-account front.

- [x] P147.1 Diverse account preset and warnings (#866)

Acceptance:

- The diverse preset selects non-nested accounts when available.
- Nested selections show a warning.
- The live TSA27 run produces a multi-point front.
- Browser and API tests pass.

## Phase 148: Portfolio and promoted-run cleanup

Parent issue: #869
Branch: `feature/p148-portfolio-cleanup`
Status: complete
Merge commit: `103614b`
Report: `notes/reports/p148-portfolio-cleanup.md`
PR: #871

Goal: let users remove failed artifacts and derived promoted runs safely.

- [x] P148.1 Guarded portfolio cleanup (#870)

Acceptance:

- Failed artifacts can be deleted from Search.
- A promoted run can be removed from Plan.
- Ordinary runs and non-portfolio artifacts are protected.
- Tests, browser smoke, and dashboard pass.

## Phase 149: State-run exactness

Parent issue: #873
Branch: `feature/p149-state-exactness`
Status: complete
Merge commits: `2997ea2`, `c745d8b`
Report: `notes/reports/p149-state-exactness.md`
PR: #876, #884

Goal: surface and persist exact-objective replay results for web state runs.

- [x] P149.1 Persist state exactness in the web summary (#874)
- [x] P149.2 Keep the state exactness payload compact and cover the badge (#883)

Acceptance:

- Successful state runs record `exact_match: true`.
- Mismatches are visible and cannot silently pass.
- Run health shows the exactness result.
- Existing state runs remain readable.

## Phase 150: GPU effect-table extension guard

Parent issue: #886
Branch: `fix/gpu-extension-guard`
Status: complete
Merge commit: `2c18e19`
Report: `notes/reports/p150-gpu-extension-guard.md`
PR: #888

Goal: refuse lazy effect-table extensions that cannot finish at full-model scale.

- [x] P150.1 Guard oversized effect-table extensions (#887)

Acceptance:

- An extension above the row limit fails before pricing rows.
- The error names the row count and the prebuilt-basis/factorized alternatives.
- A real TSA 29 table check and the focused GPU-effects tests pass.

## Phase 151: Web UI power-user console

Parent issue: #789
Branch: `feature/p151-web-console`
Status: complete
Merge commit: `cc5c4ff`
Report: `notes/reports/p151-web-console.md`
PR: #897

Goal: add a token-authenticated, allowlisted command composer without exposing a shell.

- [x] P151.1 Allowlisted WS4 command console for the web UI (#790)

Acceptance:

- The console is absent unless enabled and authenticated.
- Server-built argv arrays launch only allowlisted WS4 commands.
- Input paths stay inside read-only roots; outputs stay in a scratch job directory.
- Output, cancellation, quotas, artifacts, and audit records work.
- Browser smoke and dashboard pass.

## Phase 152: Sandboxed Python runner

Parent issue: #901
Branch: `feature/p152-python-sandbox`
Status: complete
Merge commit: `345a86d`
Report: `notes/reports/p152-python-sandbox.md`
PR: #903

Goal: run explicitly reviewed WS4 Python scripts with a fail-closed sandbox.

- [x] P152.1 Run reviewed scripts in a Landlock sandbox (#902)

Acceptance:

- Unreviewed scripts are rejected.
- Landlock and unshare are required; there is no unsandboxed fallback.
- Selected inputs are read-only; only job scratch is writable.
- Host files, other runs, network, and credentials are unavailable.
- Browser review, tests, and dashboard pass.

## Phase 153: Assistant script review

Parent issue: #906
Branch: `feature/p153-assistant-script-review`
Status: complete
Merge commit: `772d45b`
Report: `notes/reports/p153-assistant-script-review.md`
PR: #909

Goal: let the assistant stage code without granting it execution authority.

- [x] P153.1 Stage assistant scripts for review (#907)

Acceptance:

- A bounded ``stage_script`` chip reaches the browser.
- Staging fills the console editor and clears review confirmation.
- The chip never calls the job API.
- The chat agent cannot inherit console secrets.
- Tests, browser smoke, and dashboard pass.

## Phase 154: TSA 29 GPU stock

Parent issue: #912
Branch: `feature/p154-tsa29-stock`
Status: complete
Merge commit: `8f5aae0`
Report: `notes/reports/p154-tsa29-stock.md`
PR: #914

Goal: price the TSA 29 managed-stock floor on the GPU without a lazy table extension.

- [x] P154.1 Build and wire TSA 29 factorized stock basis (#913)

Acceptance:

- A reusable factorized build command exists.
- TSA 29 stock target uses the factorized cell, not the state fallback.
- Zero-generation and evolved runs report exact replay.
- The sparse table is unchanged.
- Tests, portal smoke, and dashboard pass.

## Phase 155: 3D fire scene and synthetic tree stands

Parent issue: #877
Branch: `feature/p155-fire-3d`
Status: complete
Merge commit: `a01e847`
PR: #919
Report: `notes/reports/p155-closeout.md`
Design note: `notes/design/ws4-fire-3d-visualization.md`
Idea: #868

Goal: populate a stand map with a deterministic synthetic individual-tree population, compile a
portable scene package from a P144 fire run, and render the fire as a real-time 3D vector
animation with flames, smoke, a timeline, and post-fire tree states.

- [x] P155.1 Scene and tree contracts plus a first burnable viewer (#878)
- [x] P155.2 Nemora synthetic tree producer over VRI polygons (#879)
- [x] P155.3 Fire and smoke visual quality (#880)
- [x] P155.4 WS4 web Fire workspace (#881)
- [x] P155.5 Verify and close out (#882)

Acceptance:

- The same polygons, seed, and generator reproduce the same tree table and scene package.
- Every tree lies inside its fragment polygon; stand basal area, stems per hectare, and volume
  are within the configured tolerance of the stand target.
- Every animated ignition maps to a P144 fire event; the scene records the run's replay digest.
- The standalone viewer draws the landscape, plays the fire front with flames and smoke, and
  shows the burnt scar and post-fire tree state.
- The scene manifest clearly marks the tree layer synthetic and records its provenance.
- `python scripts/dashboard.py` is green.

## Phase 156: Credible fire behaviour and growth

Parent issue: #890
Branch: `feature/p156-fire-behaviour`
Status: complete
Design note: `notes/design/ws4-fire-behaviour.md`
Report: `notes/reports/p156-closeout.md`
PR: #917

Goal: replace the heuristic fire-spread probability with a defensible surface-fire kernel,
then add crown fire and spatially explicit growth. The target is a model a fire modeller can
inspect: published equations, standard fuel models, explicit weather and fuel moisture,
standard test cases, and an event log that records every input.

- [x] P156.1 Fire environment and fuel contracts (#891)
- [x] P156.2 Rothermel surface fire kernel and standard cases (#892)
- [x] P156.3 Crown fire initiation and propagation (#893)
- [x] P156.4 Growth geometry and perimeter validation (#894)
- [x] P156.5 Couple the kernel to the event log and accounts (#895)
- [x] P156.6 Benchmark validation and close-out (#896)
- [x] P156.7 Canadian FWI moisture codes (#898)
- [x] P156.8 Canadian FBP fuel types and surface fire (#900)
- [x] P156.9 VRI-to-FBP fuel-type mapping (#905)

Acceptance:

- The standard fuel models and the published Rothermel/Anderson cases reproduce within a
  stated tolerance.
- Rate of spread responds monotonically to wind, slope, and fuel moisture, and goes to zero at
  the moisture of extinction.
- A fire event records the fuel, weather, slope, and kernel version that produced it.
- The growth engine produces an elliptical perimeter on a homogeneous fuel bed and a
  wind/slope-driven shape.
- The 3D viewer's flame length and smoke are derived from fireline intensity and fuel
  consumption, not arbitrary particle settings.
- `python scripts/dashboard.py` is green.

## Phase 157: Observed fire and perimeter validation

Parent issue: #923
Branch: `feature/p157-observed-fire`
Status: pr-open
Design note: `notes/design/ws4-fire-behaviour.md`
Report: `notes/reports/p157-closeout.md`
Evidence: `notes/reports/p157-observed-validation.md`
Comparison: `notes/reports/p157-firestarr-comparison.md`
Wine: `notes/reports/p157-prometheus-wine.md`
BurnP3 setup: `notes/reports/p157-burnp3-setup.md`
BurnP3 result: `notes/reports/p157-burnp3-dogrib.md`
Reuse review: `notes/design/ws4-open-fire-model-reuse.md`
PR: #943

Goal: validate the P156 kernel and growth engine against a public observed fire perimeter,
with explicit provenance, metrics, tolerances, and limitations.

- [x] P157.1 Observed-fire data contract and source fixture (#925)
- [x] P157.2 Observed-perimeter comparison harness (#926)
- [x] P157.3 Observed-vs-simulated perimeter view (#924)
- [x] P157.5 Correct observed-grid row orientation (#939)
- [x] P157.6 Heterogeneous spatial FBP growth (#940)
- [x] P157.7 Hourly weather and time-matched Dogrib run (#941)
- [x] P157.8 Reproduce Dogrib Scenario 2b inputs (#942)
- [x] P157.9 FireSTARR side-by-side benchmark (#944)
- [x] P157.10 BurnP3 reference comparison (#945)
- [x] P157.4 Verify and close out observed-fire validation (#927)

Acceptance:

- The observed-fire source, licence, CRS, time zone, and assumptions are recorded.
- The loader validates perimeter, ignition, weather, fuel, and terrain inputs.
- The comparison harness reports area, perimeter, centroid, IoU, Sorensen, and orientation.
- The report separates standard, model-to-model, and observed-fire evidence.
- `python scripts/dashboard.py` is green.
- No merge, tag, release, or settings change without approval.

## Phase 158: Plan scenario matrix

Parent issue: #928
Branch: `feature/p158-plan-matrix`
Status: complete
Merge commits: `335a2b8`, `7079d61`, `5ff39f4`, `bbc9de8`
Report: `notes/reports/p158-closeout.md`
Batch report: `notes/reports/p158-batch-composer.md`
Scenario report: `notes/reports/p158-scenarios.md`

Goal: make multi-target scenario authoring and observation legible in Plan.

- [x] P158.1 Add the Plan scenario matrix (#929)
- [x] P158.2 Named scenarios, drafts, save-as, and target diffs (#933)
- [x] P158.3 Batch target composer over accounts and period ranges (#931)
- [x] P158.4 Penalty ledger, binding ranks, and scenario comparison (#935)
- [x] P158.5 Plan usability and tablet regression pass (#937)

Acceptance:

- Every target account and period is visible at once with target bands, realized values,
  gaps, and status.
- Flow and level targets are distinguishable without opening a detail row.
- Operators can inspect a cell without pinning a chart.
- The target table and matrix stay consistent after edits and live updates.
- Browser and dashboard tests pass.

## Phase 159: Fire surrogate feasibility

Parent issue: #946
Branch: `feature/p159-fire-surrogate`
Status: complete
Merge commit: `b28826b`
Design note: `notes/design/ws4-open-fire-model-reuse.md`
Corpus manifest: `notes/reports/p159-corpus-manifest.json`
Model card: `notes/reports/p159-model-card.md`
Evaluation: `notes/reports/p159-evaluation.md`
Report: `notes/reports/p159-closeout.md`
PR: #970

Goal: test whether a compact surrogate trained on the WS4 P156/P157 fire kernel can
reproduce held-out burn footprints fast enough for interactive screening, without
replacing the auditable kernel or claiming observed-fire validation.

- [x] P159.1 Build a deterministic synthetic burn corpus and provenance (#966)
- [x] P159.2 Train a compact surrogate and write the model card (#967)
- [x] P159.3 Evaluate held-out synthetic runs and Dogrib out-of-distribution (#968)
- [x] P159.4 Apply the integration gate and record the decision (#969)

Acceptance:

- Corpus regeneration is deterministic from a seed and records the kernel, fuel, weather,
  and grid versions.
- No observed fire used for training is also used for validation.
- Dogrib is reported as out-of-distribution evidence, not training data.
- The surrogate reports footprint and fire-state error against held-out kernel runs.
- The web and UI paths do not depend on the surrogate unless the error gate passes.
- The model card records data provenance, licence limits, and failure modes.
- P159 may close with a no-go result; a rejected surrogate is a complete outcome.
- `python scripts/dashboard.py` is green.

## Phase 160: Dogrib burning conditions and wind-grid fidelity

Parent issue: #947
Branch: `feature/p160-dogrib-wind-thresholds`
Status: complete
Merge commit: `e4e9b94`
Design note: `notes/design/ws4-fire-behaviour.md`
Evidence: `notes/reports/p157-observed-validation.md`
Matrix: `notes/reports/p160-dogrib-matrix.md`
Report: `notes/reports/p160-closeout.md`
PR: #953

Goal: test whether the remaining Dogrib area/perimeter overprediction is explained by the
documented Prometheus burning-condition thresholds and the WindNinja scenario 2c/2d wind
grids, without calibrating WS4 to the observed perimeter.

- [x] P160.1 Burning-condition threshold contract and gate (#948)
- [x] P160.2 WindNinja 2c/2d wind-grid inputs (#949)
- [x] P160.3 Run the 2b/2c/2d comparison matrix (#950)
- [x] P160.4 Close out with evidence and limits (#951)

Acceptance:

- The threshold source, units, direction, and ambiguity are recorded.
- A threshold failure stops growth for that weather step and is visible in the run record.
- Scenario 2c uses the conservation-of-mass grids and 2d uses the conservation-of-mass-and-
  momentum grids, with provenance.
- The 2b/2c/2d runs use the same grid, fuel, terrain, ignition, start perimeter, and weather
  stream except for the documented wind input.
- The report states whether the change improves the P157 screens or fails.
- No observed-fire calibration is claimed.
- `python scripts/dashboard.py` is green.

## Phase 161: Second observed fire and calibration protocol

Parent issue: #954
Branch: `feature/p161-second-fire-calibration`
Status: complete
Merge commit: `b132944`
Design note: `notes/design/ws4-second-fire-calibration.md`
Protocol: `notes/design/ws4-fire-calibration-protocol.md`
Report: `notes/reports/p161-closeout.md`
PR: #960

Goal: add an independent second observed fire, pre-register a calibration and holdout protocol,
and test whether calibrated WS4 parameters improve the new fire while Dogrib remains an
untouched holdout.

- [x] P161.1 Candidate-fire inventory and data gate (#955)
- [x] P161.2 Second-fire fixture and observed-fire contract (#956)
- [x] P161.3 Calibration and holdout protocol (#957)
- [x] P161.4 Baseline and calibrated runs (#958)
- [x] P161.5 Close with go/no-go evidence (#959)

Acceptance:

- The second fire is independent of Dogrib and has a recorded source/licence/CRS/time zone.
- The data gate passes before fixture work starts.
- Parameter names and bounds are fixed before fitting.
- Dogrib is not used for fitting.
- The report separates baseline, calibrated, and holdout evidence.
- A no-go or no-improvement result is acceptable and closes the phase.
- `python scripts/dashboard.py` is green.

## Phase 162: Calibration sensitivity diagnostic

Parent issue: #961
Branch: `feature/p162-calibration-sensitivity`
Status: complete
Merge commit: `b472ddd`
Design note: `notes/design/ws4-fire-calibration-protocol.md`
Report: `notes/reports/p162-closeout.md`
Sensitivity: `notes/reports/p162-sensitivity.md`
PR: #965

Goal: determine whether the two P161 calibration multipliers change the Hay River result when
the comparison window is short enough, before any new calibration fit is attempted.

- [x] P162.1 Sensitivity harness and daily comparison (#962)
- [x] P162.2 Run and report the diagnostic matrix (#963)
- [x] P162.3 Close with go/no-go (#964)

Acceptance:

- The diagnostic uses fixed windows and parameter points declared before running.
- A run can be compared with the daily Hay River perimeter at the matching time.
- The report shows whether the result changes with the multipliers.
- A saturated/no-sensitivity result closes the phase.
- No calibration fit is run in P162.
- `python scripts/dashboard.py` is green.

## Phase 163: Fire behaviour completeness

Parent issue: #971
Branch: `feature/p163-fire-behaviour-completeness`
Status: complete
Merge commit: `39fca0d`
Design note: `notes/design/ws4-fire-behaviour.md`
Validation ladder: `notes/design/ws4-fire-validation-ladder.md`
Report: `notes/reports/p163-closeout.md`
PR: #976

Goal: add explicit ground/surface/crown classes and transitions, a bounded spotting model, and
intensity-aware tree effects in the 3D scene, without claiming operational validation.

- [x] P163.1 Ground/surface/crown classes and transitions (#972)
- [x] P163.2 Spotting model and integration (#973)
- [x] P163.3 Intensity-aware tree effects and 3D states (#974)
- [x] P163.4 Verify and close out (#975)

Acceptance:

- Behaviour classes are explicit and tested at the transition boundaries.
- The event record carries the class and the kernel inputs.
- Spotting is bounded, seeded, and labelled as a model assumption.
- The 3D scene distinguishes surface scorch, torching, and consumption.
- A no-go for any component is recorded rather than hidden.
- `python scripts/dashboard.py` is green.

## Phase 164: Decision-grade wildfire risk validation

Parent issue: #977
Branch: `feature/p164-risk-validation`
Status: active
Design note: `notes/design/ws4-fire-validation-ladder.md`
Calibration protocol: `notes/design/ws4-fire-calibration-protocol.md`
Report: `notes/reports/p164-9-aoi-artifact-control.md`
Superseded task report: `notes/reports/p164-9-retention-model.md`
Checkpoint: `notes/reports/p164-public-data-ceiling.md`

Goal: replace single-fire perimeter pass/fail with a published-envelope, multi-metric validation
system for event reconstruction, burn probability, treatment response, tree effects, and planning
decisions.

- [x] P164.1 Published benchmark registry and decision gates (#978)
- [x] P164.2 Multi-fire event benchmark (#979)
- [ ] P164.3 Burn-probability calibration and skill scores (#980)
- [ ] P164.4 Treatment-effect validation (#981)
- [ ] P164.5 Uncertainty propagation and decision quality (#982)
- [ ] P164.6 Tree-mortality evidence (#983)
- [ ] P164.7 Close out (#984)
- [x] P164.8 Regime-scale fire calibration protocol and harness (#1421)
- [ ] P164.9 Multi-year weather calibration (#1436)
- [x] P164.10 CanFG gap-fill and fuel-type inventory audit (#1448)
- [x] P164.11 ERA5-Land daily weather and full-season spin-up (#1449)
- [x] P164.12 Effective-resolution table and resolution sensitivity (#1450)
- [x] P164.13 PSTA external consistency check (#1451)
- [x] P164.14 Replicate the documented PSTA head fire intensity process (#1454)
- [x] P164.15 Station-interpolated 90th-percentile fire weather (#1456)
- [ ] P164.16 Data request to the BC Wildfire Service for the published map's inputs (#1469)
- [ ] P164.17 Decide the deliverable: submit the manuscript at the public-data ceiling, or hold
  (#1470)

Checkpoint note (2026-12-14): P164.10 to P164.15 are complete and the phase holds its result.
With the published fuel types, the public station records, the documented process, and a fire
behaviour layer that matches the reference Canadian implementation exactly, the model reproduces
the published head fire intensity map's pattern and not its values: 76.4 percent of the comparable
cells fall within one published class, the mean class difference is 1.15 classes, and the class
correlation is 0.626, with slope ignored as the publisher's limitation list states. The two
residuals, C-3 one class low and S-2 three classes high, are not reachable with public data. The
evidence is `notes/reports/p164-public-data-ceiling.md`. P164.16 and P164.17 are the two decisions
that follow, and both are maintainer decisions.

Roadmap review (2026-12-14): every fire phase was reviewed against this phase's migration. Phases
166 to 178 run on the CFSDS event fixtures (FireSTARR fuel, Open-Meteo hourly reanalysis, fixture
masks) and Phases 180 to 190 on the TSA24 estate, so none of them used the inputs this phase
replaced and none needs adjustment. The superseded inputs were used only by the Phase 164 tasks and
the manuscript, and both are migrated.

Transfer note (2026-12-13): P164.10 to P164.13 carry four findings across from the Kamloops Fire
Centre fuel-mapping work, which is a parallel implementation in
`UBC-FRESH/kamloops-fbp-priority` and in the workspace that produced it, not a WS4 deliverable.
The burnable-domain gap is the same class of problem as the missing-attribute default branches
that drive that project's fuel-type map, and its fix is a hybrid baseline that fills those cells
from the 250 m Canadian Forest FBP fuel grid. Its accepted weather decision (ADR 0006) is
ERA5-Land daily at 13:00 local with a full-season spin-up and mean plus percentile scenarios. Its
measured 100 m to 200 m coarsening result says resolution is a first-order sensitivity. Its PSTA
comparison is the only external fire-behaviour check available to either project. Each task issue
states the scope, the acceptance criteria, and the evidence it starts from.

Task note (2026-12-14): P164.14 follows from P164.13. The published PSTA head fire intensity map
documents its own process, and the WS4 comparison did not use the documented inputs. The task
replicates that process with the WS4 FBP implementation and reports what remains different.

Scope note (2026-12-13): P164.9 has grown past its title. It now covers the five-TSA
artifact-controlled pipeline and the canonical manuscript: one vegetation source on one 250 m
mosaic, fires grown with no tile boundary, gridded bias-corrected weather, an ordered retention
model with fitted hazard slopes, leave-one-unit-out evaluation, and an error decomposition. The
evidence is `notes/reports/p164-9-aoi-artifact-control.md`. Whether P164.9 is retitled or split is
an open maintainer decision; the task issue records the same scope change. Its weather objective is
now met by P164.11, whose ERA5-Land record spans 1950--2024.

Task note (2026-12-13): P164.3 stays paused. Its resume conditions are recorded in
`notes/reports/p165-closeout.md` (a daily WS4 driver over the 20-case corpus, an independent
hourly/FBP depth case, or a probabilistic calibration contract) and in
`notes/reports/p177-containment-protocol.md` (apply the validation protocol to free-burn evidence).

Acceptance:

- Benchmark envelopes, tier gates, and their sources are recorded.
- Event, risk, treatment, tree, and decision evidence stay in separate tiers.
- Calibration and transfer failures are reported at the resolution where they occur.
- `python scripts/dashboard.py` is green.

## Phase 165: Public fire corpus

Parent issue: #985
Branch: `feature/p165-public-fire-corpus`
Status: complete
Merge commit: `96e7090`
Design note: `notes/design/ws4-public-fire-corpus.md`
Registry: `ws4/fire/corpus.py`
Manifest: `notes/reports/p165-corpus-manifest.json`
Inventory report: `notes/reports/p165-corpus-inventory.md`
Daily corpus report: `notes/reports/p165-daily-corpus.md`
Close-out: `notes/reports/p165-closeout.md`
PR: #990

Goal: build a tiered, provenance-complete public fire corpus so event and risk validation is
not decided by two cases.

- [x] P165.1 Corpus contract and candidate inventory (#986)
- [x] P165.2 Hourly/FBP depth cases (#987, no-go: 2023_321 is breadth-only)
- [x] P165.3 Daily CFSDS breadth corpus (#988, observation-only gate passes)
- [x] P165.4 Verify and close out (#989)

Acceptance:

- Every case records tier, source, licence, inputs, and status.
- Missing inputs are explicit; no field is inferred silently.
- Depth, breadth, and model-only evidence remain separate.
- At least one new independent case is added, or a no-go is recorded.
- Calibration remains paused until the corpus gate passes.
- `python scripts/dashboard.py` is green.

## Phase 166: Hourly reanalysis depth case

Parent issue: #991
Branch: `feature/p166-reanalysis-depth-case`
Status: complete
Merge commit: `56278cd`
Case report: `notes/reports/p166-reanalysis-case.md`
Close-out: `notes/reports/p166-closeout.md`
Fixture: `tests/fixtures/fire/cfsds_2003_526`
Metrics: `notes/reports/p166-reanalysis-case.json`
PR: #995

Goal: add one independent CFSDS event with hourly reanalysis weather, FBP fuel/terrain, and an
observed final scar; run WS4 and report the uncalibrated result.

- [x] P166.1 Build the hourly reanalysis case (#992)
- [x] P166.2 Run and report the case (#993)
- [x] P166.3 Close out (#994)

Result: depth-with-limit. Area bias +924%, IoU 0.096, Sorensen 0.175. The case is a recorded
overprediction failure, not calibration evidence.

Acceptance:

- Fixture inputs and provenance are reproducible.
- Weather is hourly and its reanalysis limit is explicit.
- Ignition is reconstructed.
- Metrics are reported without calibration.
- Dashboard green.

## Phase 167: Reanalysis event benchmark

Parent issue: #996
Branch: `feature/p167-reanalysis-benchmark`
Status: complete
Merge commit: `4181a8f`
Distribution: `notes/reports/p167-reanalysis-benchmark.md`
Close-out: `notes/reports/p167-closeout.md`
Manifest: `notes/reports/p167-reanalysis-benchmark.json`
PR: #1000

Goal: run six independent CFSDS events with the same uncalibrated hourly-reanalysis protocol and
test whether the P166 overprediction is an outlier or systematic.

- [x] P167.1 Add the multi-case fixture set (#997)
- [x] P167.2 Run the distribution and report (#998)
- [x] P167.3 Close out (#999)

Result: systematic overprediction. Median IoU 0.096; area bias +6.68x to +11.60x; 6 of 6
overpredicted. Do not tune a global multiplier; diagnose scale/shape next.

Acceptance:

- Six independent cases run.
- Same uncalibrated protocol for every case.
- Median, best, and worst reported.
- Systematic failure recorded.
- Dashboard green.

## Phase 168: Start-perimeter event benchmark

Parent issue: #1001
Branch: `feature/p168-start-perimeter`
Status: complete
Merge commit: `3a507fa`
Report: `notes/reports/p168-start-perimeter.md`
Close-out: `notes/reports/p168-closeout.md`
Manifest: `notes/reports/p168-reanalysis-first-perimeter.json`
PR: #1005

Goal: seed the six P167 cases from their observed first perimeters and separate protocol error
from model bias.

- [x] P168.1 Add first-perimeter seeding (#1002)
- [x] P168.2 Rerun the six-case distribution (#1003)
- [x] P168.3 Close out (#1004)

Result: first-perimeter seeding did not fix the bias. Median IoU 0.095; area bias +8.77x to
+11.60x; all six still overpredicted. Point ignition was a protocol flaw, not the dominant cause.
Next: containment/stopping, growth timing, fuel/weather scale, and kernel scale.

Acceptance:

- First-perimeter seeding tested.
- Six-case rerun with the same weather/fuel/terrain protocol.
- Point-vs-perimeter comparison explicit.
- No calibration applied.
- Dashboard green.

## Phase 169: Growth trajectory diagnosis

Parent issue: #1006
Branch: `feature/p169-growth-trajectory`
Status: complete
Merge commit: `f3626d5`
Report: `notes/reports/p169-growth-trajectory.md`
Close-out: `notes/reports/p169-closeout.md`
Manifest: `notes/reports/p169-growth-trajectory.json`
PR: #1010

Goal: determine whether the overprediction is early growth or late/continued growth, without
calibration.

- [x] P169.1 Add trajectory and kernel controls (#1007)
- [x] P169.2 Run trajectory and radius sensitivity (#1008)
- [x] P169.3 Close out (#1009)

Result: median day-1 ratio 1.07x, but every case is >2x by day 2 and 10-14x at the end. Radius
1 does not help. The dominant issue is late/continued growth, not ignition or neighbor radius.

Acceptance:

- Daily trajectory reported.
- Radius 1 vs 2 reported.
- No calibration.
- Dominant structural cause narrowed.
- Dashboard green.

## Event-fixture phase review (2026-12-14)

Phases 166 to 178 run on the CFSDS event fixtures, whose inputs are the FireSTARR Fuel 2023 fuel
grid, Open-Meteo hourly reanalysis weather, and the fixtures' own burnable masks. The Phase 164
migration replaced the five-TSA AOI weather grid, the AOI fuel typing, and the AOI burnable mask,
none of which those phases use. Their conclusions therefore stand unchanged and need no adjustment.
The phases covered are 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, and 178. Phases
180 to 190 work on the TSA24 estate, succession, and the optimizer, and are likewise unaffected.
Only the Phase 164 tasks and the manuscript used the superseded AOI inputs, and both are migrated.

## Phase 170: Reanalysis weather consistency

Parent issue: #1011
Branch: `feature/p170-fwi-consistency`
Status: complete
Merge commit: `af7b4e8`
Report: `notes/reports/p170-fwi-consistency.md`
Close-out: `notes/reports/p170-closeout.md`
Manifest: `notes/reports/p170-fwi-consistency.json`
PR: #1015

Goal: test whether Open-Meteo reanalysis weather explains the late-growth bias.

- [x] P170.1 Add daily CFSDS FWI fields (#1012)
- [x] P170.2 Run FWI consistency diagnostic (#1013)
- [x] P170.3 Close out (#1014)

Result: FFMC and ISI are close (median absolute deltas 0.77 and 0.88); BUI is higher but not
the dominant ROS driver. Weather is not the primary cause. Next: containment/stopping or event
timing.

Acceptance:

- Daily deltas reported.
- Weather mismatch quantified.
- Conclusion explicit.
- No model tuning.
- Dashboard green.

## Phase 171: Terrain and fuel scale diagnosis

Parent issue: #1016
Branch: `feature/p171-terrain-sensitivity`
Status: complete
Merge commit: `601f1cc`
Report: `notes/reports/p171-terrain-sensitivity.md`
Close-out: `notes/reports/p171-closeout.md`
Manifest: `notes/reports/p171-terrain-sensitivity.json`
PR: #1020

Goal: test whether terrain explains the early 8-150x growth ratios.

- [x] P171.1 Add flat-terrain diagnostic (#1017)
- [x] P171.2 Run terrain sensitivity (#1018)
- [x] P171.3 Close out (#1019)

Result: flat terrain changes nothing. Median DEM and flat ratios are both 10.35x; 0 of 6 cases
improved. Terrain is not the cause. Next: fuel mapping/ROS scale or containment.

Acceptance:

- Flat-vs-DEM table.
- Terrain contribution explicit.
- No calibration.
- Next step identified.
- Dashboard green.

## Phase 172: Fuel-map sensitivity

Parent issue: #1021
Branch: `feature/p172-fuel-sensitivity`
Status: complete
Merge commit: `1ee37e1`
Report: `notes/reports/p172-fuel-sensitivity.md`
Close-out: `notes/reports/p172-closeout.md`
Manifest: `notes/reports/p172-fuel-sensitivity.json`
PR: #1025

Goal: test whether fuel heterogeneity drives the overprediction.

- [x] P172.1 Add homogeneous-fuel diagnostic (#1022)
- [x] P172.2 Run fuel sensitivity (#1023)
- [x] P172.3 Close out (#1024)

Result: median per-cell ratio 10.35x; homogeneous-dominant 10.25x; only 2 of 6 changed
slightly. Fuel is not the cause. Remaining: suppression/containment or ROS scale.

Acceptance:

- Per-cell vs dominant table.
- Fuel contribution explicit.
- No calibration.
- Next step identified.
- Dashboard green.

## Phase 173: Large-fire reanalysis benchmark

Parent issue: #1026
Branch: `feature/p173-large-fire-benchmark`
Status: complete
Merge commit: `3b87faf`
Report: `notes/reports/p173-large-fire-benchmark.md`
Close-out: `notes/reports/p173-closeout.md`
Manifest: `notes/reports/p173-large-fire-benchmark.json`
PR: #1030

Goal: separate small-fire suppression bias from residual ROS-scale bias.

- [x] P173.1 Build large-fire fixtures (#1027)
- [x] P173.2 Run large-fire distribution (#1028)
- [x] P173.3 Close out (#1029)

Result: large fires have median IoU 0.238 and area bias 2.89x, versus 0.096 and 10.35x for
small fires. Suppression dominates small-fire error; residual large-fire overprediction remains.

Acceptance:

- Four large cases run.
- Same protocol, no calibration.
- Large-vs-small comparison explicit.
- Dashboard green.

## Phase 174: Large-fire resolution sensitivity

Parent issue: #1031
Branch: `feature/p174-resolution-sensitivity`
Status: complete
Merge commit: `23bc537`
Report: `notes/reports/p174-resolution-sensitivity.md`
Close-out: `notes/reports/p174-closeout.md`
Manifest: `notes/reports/p174-resolution-sensitivity.json`
PR: #1035

Goal: test whether the residual large-fire bias is a coarse-grid artifact.

- [x] P174.1 Build fine-grid large cases (#1032)
- [x] P174.2 Run resolution comparison (#1033)
- [x] P174.3 Close out (#1034)

Result: 100 m improves `2003_96` from 4.12x to 3.67x and `2003_663` from 1.67x to 1.39x.
A 1.4x-3.7x residual remains; it is not just resolution.

Acceptance:

- Two fine-grid cases run.
- 500 m vs 100 m table.
- Resolution contribution explicit.
- No calibration.
- Dashboard green.

## Phase 175: ROS-scale sensitivity

Parent issue: #1036
Branch: `feature/p175-ros-scale`
Status: complete
Merge commit: `786e03e`
Report: `notes/reports/p175-ros-scale.md`
Close-out: `notes/reports/p175-closeout.md`
Manifest: `notes/reports/p175-ros-scale.json`
PR: #1040

Goal: test whether a uniform head-ROS factor explains the residual large-fire bias.

- [x] P175.1 Add ROS multiplier diagnostic (#1037)
- [x] P175.2 Run ROS-scale sensitivity (#1038)
- [x] P175.3 Close out (#1039)

Result: final area and IoU are unchanged at 1.0, 0.75, 0.5, and 0.25x ROS. The model fills the
burnable basin; the residual is a containment/stopping or burnable-basin problem, not a uniform
ROS scale error.

Acceptance:

- Multiplier table for both cases.
- Uniformity decision explicit.
- No default change.
- Dashboard green.

## Phase 176: Burnable-basin and stopping diagnosis

Parent issue: #1041
Branch: `feature/p176-burnable-basin`
Status: complete
Merge commit: `bae307d`
Report: `notes/reports/p176-burnable-basin.md`
Close-out: `notes/reports/p176-closeout.md`
Manifest: `notes/reports/p176-burnable-basin.json`
PR: #1045

Goal: quantify how much of the overprediction is the model filling the burnable basin.

- [x] P176.1 Add burnable-basin diagnostic (#1042)
- [x] P176.2 Run and report (#1043)
- [x] P176.3 Close out (#1044)

Result: median simulated area / basin 0.995; median observed / basin 0.130; 8 of 12
simulations fill at least 95% of the basin. The model is basin-limited.

Acceptance:

- Basin table.
- Sim/basin and observed/basin explicit.
- Stopping conclusion explicit.
- Dashboard green.

## Phase 177: Containment contract and validation protocol

Parent issue: #1046
Branch: `feature/p177-containment-protocol`
Status: complete
Merge commit: `18f3bce`
Report: `notes/reports/p177-containment-protocol.md`
Close-out: `notes/reports/p177-closeout.md`
PR: #1050

Goal: add an explicit containment-boundary input and stop treating suppressed small fires as
ROS-skill evidence.

- [x] P177.1 Add containment boundary input (#1047)
- [x] P177.2 Define validation protocol (#1048)
- [x] P177.3 Close out (#1049)

Result: containment masks are a scenario input; small fires are suppression-dominated and are not
ROS-skill evidence. Large/free-burn cases remain the ROS validation set.

Acceptance:

- Containment mask works and is tested.
- Default free-burn behavior unchanged.
- Suppressed small fires are not ROS skill.
- Dashboard green.


## Phase 178: Free-burn weather ensemble

Parent issue: #1051
Branch: `feature/p178-freeburn-ensemble`
Status: complete
Report: `notes/reports/p178-freeburn-ensemble.md`
Close-out: `notes/reports/p178-closeout.md`
Manifest: `notes/reports/p178-freeburn-ensemble.json`
PR: #1055

Goal: quantify free-burn large-fire skill under a weather-perturbation envelope.

- [x] P178.1 Add ensemble runner (#1052)
- [x] P178.2 Run free-burn ensemble (#1053)
- [x] P178.3 Close out (#1054)

Result: 20 runs, zero spread in final area and IoU. Weather perturbations change the time to
observed area by 2,040–6,600 minutes within a case, but not final extent, because the model fills
the burnable basin. The ensemble is degenerate until stopping is modeled.

Acceptance:

- Five members per case.
- Per-case and overall spread, including time to observed area.
- No calibration.
- Small fires excluded.
- Dashboard green.

## Phase 179: Generic process executor

Parent issue: #1056
Branch: `feature/p179-process-executor`
Status: complete
Merge commit: `04bcb28`
Design note: `notes/design/ws4-process-executor.md`
Report: `notes/reports/p179-closeout.md`
PR: #1061

Goal: turn the P144 stochastic engine from a fire-specific runner into a generic
multi-process executor. Fire and salvage become sources behind one protocol; a synthetic
second process proves the executor is not fire-shaped.

- [x] P179.1 Define the process and decision-source protocols (#1057)
- [x] P179.2 Implement the generic multi-process executor (#1058)
- [x] P179.3 Migrate fire and salvage to the executor (#1059)
- [x] P179.4 Verify and close out the process executor (#1060)

Acceptance:

- One executor runs multiple state-writing sources in deterministic phase order.
- Every event is applied by its declared owner; an unknown owner fails.
- Fire and salvage still produce the same event log and accounts through the executor.
- A synthetic second process changes state in the same run as fire.
- Replay, common random numbers, and area conservation tests pass.
- `python scripts/dashboard.py` is green.


## Phase 180: Succession, regeneration, and yield bridge

Parent issue: #1062
Branch: `feature/p180-succession-yield`
Status: complete
Merge commit: `880c49d`
Design note: `notes/design/ws4-succession-yield.md`
Report: `notes/reports/p180-closeout.md`
PR: #1067

Goal: add the first living ecological processes to the P179 executor and a provisional bridge
from species biomass to merchantable volume.

- [x] P180.1 Add the succession process (#1063)
- [x] P180.2 Add the regeneration process (#1064)
- [x] P180.3 Add the provisional yield bridge (#1065)
- [x] P180.4 Integrate and close out succession and yield (#1066)

Acceptance:

- Succession ages and grows cohorts deterministically without changing area.
- Regeneration creates or establishes juvenile cohorts reproducibly from the tape.
- The bridge maps species biomass to merchantable volume and records its parameters.
- Fire, salvage, succession, regeneration, and the bridge run through one executor.
- Replay and area conservation pass.
- The report states what is calibrated and what is not.
- `python scripts/dashboard.py` is green.


## Phase 181: Scenario and risk evaluation in the optimizer

Parent issue: #1068
Branch: `feature/p181-risk-optimizer`
Status: complete
Merge commit: `4bac755`
Design note: `notes/design/ws4-risk-optimization.md`
Report: `notes/reports/p181-closeout.md`
PR: #1073

Goal: wire scenario and risk-aggregated targets into the estate optimizer through a fast,
auditable account-overlay path.

- [x] P181.1 Add the account-overlay risk evaluator (#1069)
- [x] P181.2 Use risk evaluation in the optimizer objective (#1070)
- [x] P181.3 Expose scenario risk in the optimizer CLI (#1071)
- [x] P181.4 Verify and close out risk-aware optimization (#1072)

Acceptance:

- A scenario file can drive risk targets in `ws4 optimize`.
- Risk targets require non-single aggregation and a scenario file.
- The optimizer objective uses the risk-aggregated values.
- Per-move incremental evaluation is bypassed when scenarios are active.
- The report names the account-overlay limitation.
- `python scripts/dashboard.py` is green.


## Phase 182: Multi-fidelity risk validation

Parent issue: #1074
Branch: `feature/p182-risk-validation`
Status: complete
Merge commit: `6a8d45a`
Design note: `notes/design/ws4-risk-validation.md`
Report: `notes/reports/p182-closeout.md`
PR: #1079

Goal: compare the search risk objective with the final full-simulation risk objective and add
an out-of-sample train/validation risk report.

- [x] P182.1 Add the train/validation risk report (#1075)
- [x] P182.2 Verify search risk against full simulation (#1076)
- [x] P182.3 Expose multi-fidelity risk validation in the CLI (#1077)
- [x] P182.4 Verify and close out risk validation (#1078)

Acceptance:

- A scenario run records the search-versus-final risk gap.
- A run with at least two scenarios writes train/validation risk artifacts.
- A one-scenario set skips the split with a clear reason.
- Tests cover the gap and split.
- `python scripts/dashboard.py` is green.


## Phase 183: Process-driven scenario ensemble

Parent issue: #1081
Branch: `feature/p183-process-ensemble`
Status: complete
Merge commit: `4419743`
Design note: `notes/design/ws4-process-ensemble.md`
Report: `notes/reports/p183-closeout.md`
PR: #1086

Goal: run fire, succession, salvage, and regeneration as a process-driven scenario ensemble
outside the optimizer's inner loop, with account-like metrics and risk aggregation.

- [x] P183.1 Add process account observation (#1082)
- [x] P183.2 Run the process scenario ensemble (#1083)
- [x] P183.3 Expose the process ensemble (#1084)
- [x] P183.4 Verify and close out the process ensemble (#1085)

Acceptance:

- Each scenario produces a per-year process account table.
- Replaying a scenario seed reproduces the same event log and metrics.
- Common random numbers hold across two configurations.
- Risk aggregation works over the process metrics.
- The report states the missing management bridge.
- `python scripts/dashboard.py` is green.


## Phase 184: Schedule-to-ecosystem management bridge

Parent issue: #1087
Branch: `feature/p184-management-bridge`
Status: complete
Merge commit: `86a38b2`
Design note: `notes/design/ws4-management-bridge.md`
Report: `notes/reports/p184-closeout.md`
PR: #1092

Goal: apply a management schedule to the ecological cohort state so process runs are
schedule-conditioned.

- [x] P184.1 Add schedule and fragment mapping inputs (#1088)
- [x] P184.2 Apply schedule harvests to the cohort state (#1089)
- [x] P184.3 Integrate management into the process ensemble (#1090)
- [x] P184.4 Verify and close out the management bridge (#1091)

Acceptance:

- A schedule source emits harvest events in the treatment phase.
- Applying a harvest conserves fragment area.
- A harvested landscape differs from an unharvested landscape in fuel/biomass and process metrics.
- The process ensemble accepts the management source.
- The report states what treatment semantics are simplified.
- `python scripts/dashboard.py` is green.


## Phase 185: Predictive Ecology benchmarks and LANDIS kernel

Parent issue: #1094
Branch: `feature/p185-landis-benchmarks`
Status: complete
Merge commit: `b4986fe`
Design note: `notes/design/ws4-predictive-ecology-benchmarks.md`
Report: `notes/reports/p185-closeout.md`
PR: #1099
Registry: `notes/reports/p185-benchmark-registry.json`

Goal: build a provenance-complete Predictive Ecology benchmark registry and an original
LANDIS-II-compatible succession kernel with exact reference tests.

- [x] P185.1 Add the Predictive Ecology benchmark registry (#1095)
- [x] P185.2 Implement the LANDIS succession kernel (#1096)
- [x] P185.3 Add exact LANDIS reference tests (#1097)
- [x] P185.4 Verify and close out the Predictive Ecology benchmarks (#1098)

Acceptance:

- A registry records source URLs, commits, licence status, and benchmark types.
- The LANDIS kernel reproduces the published reference values.
- Tests fail if a formula or boundary changes.
- The report separates exact, model-to-model, distributional, and observed-data benchmarks.
- `python scripts/dashboard.py` is green.


## Phase 186: LANDIS succession process

Parent issue: #1100
Branch: `feature/p186-landis-process`
Status: complete
Merge commit: `296e26a`
Design note: `notes/design/ws4-landis-succession-process.md`
Report: `notes/reports/p186-closeout.md`
PR: #1105

Goal: wire the P185 LANDIS kernel into a cohort-state succession process and run it through
the process ensemble.

- [x] P186.1 Add LANDIS species traits and process configuration (#1101)
- [x] P186.2 Implement the LANDIS cohort transition (#1102)
- [x] P186.3 Integrate the process with the ensemble (#1103)
- [x] P186.4 Verify and close out the LANDIS process (#1104)

Acceptance:

- Area fractions are preserved.
- Biomass stays non-negative and respects the LANDIS caps.
- A short trajectory changes age and biomass deterministically.
- The process can replace the P180 succession source.
- `python scripts/dashboard.py` is green.


## Phase 187: scfm fire-regime distribution benchmarks

Parent issue: #1107
Branch: `feature/p187-fire-regime-benchmarks`
Status: complete
Merge commit: `883c56e`
Design note: `notes/design/ws4-fire-regime-benchmarks.md`
Report: `notes/reports/p187-closeout.md`
PR: #1112

Goal: implement the scfm fire-regime parameter and diagnostic formulas as exact Python
benchmarks, separate from event-perimeter validation.

- [x] P187.1 Implement fire-regime parameter formulas (#1108)
- [x] P187.2 Implement fire-regime diagnostics (#1109)
- [x] P187.3 Add exact scfm reference tests (#1110)
- [x] P187.4 Verify and close out fire-regime benchmarks (#1111)

Acceptance:

- Formulas reproduce the published scfm test values.
- Tests fail if a formula changes.
- The benchmark layer is separate from event-perimeter validation.
- The registry records what is implemented and what remains.
- `python scripts/dashboard.py` is green.


## Phase 188: fire-regime risk summaries

Parent issue: #1114
Branch: `feature/p188-fire-regime-risk`
Status: complete
Merge commit: `80ffe40`
Design note: `notes/design/ws4-fire-regime-risk.md`
Report: `notes/reports/p188-closeout.md`
PR: #1119

Goal: turn the P187 distributional fire-regime benchmark into a reusable risk summary over
process-driven event logs.

- [x] P188.1 Implement the annual fire-regime summary (#1115)
- [x] P188.2 Connect the summary to process event logs (#1116)
- [x] P188.3 Add exact event-log risk tests (#1117)
- [x] P188.4 Verify and close out fire-regime risk summaries (#1118)

Acceptance:

- Event-log summaries are deterministic and tested.
- Annual aggregation and quantiles are exact for a synthetic event log.
- Missing/zero burnable area and invalid events fail loudly.
- The summary is separate from event-perimeter validation.
- `python scripts/dashboard.py` is green.


## Phase 189: LANDIS reference traits and exact age mortality

Parent issue: #1120
Branch: `feature/p189-landis-reference-traits`
Status: complete
Merge commit: `850ca42`
Design note: `notes/design/ws4-landis-reference-traits.md`
Report: `notes/reports/p189-closeout.md`
PR: #1124

Goal: close the remaining LANDIS kernel reference gap and replace the provisional species traits
with the published Biomass_core appendix values where they exist.

- [x] P189.1 Add the published LANDIS reference trait table (#1121)
- [x] P189.2 Add exact age-mortality reference tests (#1122)
- [x] P189.3 Document trait provenance and verify (#1123)

Acceptance:

- Exact age-mortality values match the published reference table.
- Reference traits are available through the public API and validated.
- Unknown species and invalid trait requests fail loudly.
- Dashboard green.


## Phase 190: process-conditioned schedule evaluation

Parent issue: #1125
Branch: `feature/p190-process-schedule-evaluation`
Status: complete
Merge commit: `f9f1dbe`
Design note: `notes/design/ws4-process-schedule-evaluation.md`
Report: `notes/reports/p190-closeout.md`
PR: #1129

Goal: evaluate a block-level harvest schedule through the process engine and return a
process-conditioned state, event log, and account summary.

- [x] P190.1 Implement the process schedule evaluator (#1126)
- [x] P190.2 Add the stable evaluation artifact (#1127)
- [x] P190.3 Test and close out process schedule evaluation (#1128)

Acceptance:

- The evaluation is deterministic for a given schedule and seed.
- Harvest reduces biomass and conserves area.
- Invalid schedules, horizons, seeds, and mappings fail loudly.
- The account table and JSON summary are stable and tested.
- `python scripts/dashboard.py` is green.


## Phase 191: process schedule objective adapter

Parent issue: #1130
Branch: `feature/p191-process-objective`
Status: complete
Merge commit: `c7e4649`
Design note: `notes/design/ws4-process-objective.md`
Report: `notes/reports/p191-closeout.md`
PR: #1134

Goal: add a validated objective adapter over the P190 final evaluation accounts.

- [x] P191.1 Add the final-account objective adapter (#1131)
- [x] P191.2 Expose objective results in the artifact (#1132)
- [x] P191.3 Test and close out the process objective adapter (#1133)

Acceptance:

- A satisfied target has zero penalty and a violated target has the expected exact penalty.
- Unsupported target forms fail loudly.
- The objective and terms are stable in the JSON summary.
- Dashboard green.


## Phase 192: process candidate search

Parent issue: #1135
Branch: `feature/p192-process-candidate-search`
Status: complete
Merge commit: `ad5e96d`
Design note: `notes/design/ws4-process-candidate-search.md`
Report: `notes/reports/p192-closeout.md`
PR: #1139

Goal: evaluate a supplied set of candidate schedules through the process evaluator and rank them
by the weighted objective.

- [x] P192.1 Implement process candidate search (#1136)
- [x] P192.2 Add the ranking artifact (#1137)
- [x] P192.3 Test and close out process candidate search (#1138)

Acceptance:

- Three candidates rank in the expected order with exact objectives.
- The best candidate is stable and reproducible.
- Empty, duplicate, and target-free searches fail loudly.
- The ranking artifact is stable and tested.
- Dashboard green.


## Phase 193: bounded process neighbourhood search

Parent issue: #1140
Branch: `feature/p193-process-neighbourhood`
Status: complete
Merge commit: `e4c2e5a`
Design note: `notes/design/ws4-process-neighbourhood.md`
Report: `notes/reports/p193-closeout.md`
PR: #1144

Goal: add a bounded, deterministic hill-climb over process candidate schedules with a
caller-supplied neighbour function.

- [x] P193.1 Implement bounded neighbourhood hill-climb (#1141)
- [x] P193.2 Add neighbourhood history and artifact (#1142)
- [x] P193.3 Test and close out neighbourhood search (#1143)

Acceptance:

- A two-step improving neighbourhood reaches the exact best objective.
- A non-improving neighbour stops the search.
- Bounds and invalid inputs fail loudly.
- History and summary artifacts are stable and tested.
- Dashboard green.


## Phase 194: deterministic schedule mutation grammar

Parent issue: #1145
Branch: `feature/p194-schedule-grammar`
Status: complete
Merge commit: `3cf69e5`
Design note: `notes/design/ws4-schedule-grammar.md`
Report: `notes/reports/p194-closeout.md`
PR: #1149

Goal: add a deterministic add/remove schedule mutation grammar for the P193 neighbourhood search.

- [x] P194.1 Implement the schedule mutation grammar (#1146)
- [x] P194.2 Validate and integrate with neighbourhood search (#1147)
- [x] P194.3 Test and close out schedule grammar (#1148)

Acceptance:

- Empty and single-event schedules produce exact neighbour sets.
- Candidate ids are stable for the same schedule.
- Out-of-universe schedules and invalid grammars fail loudly.
- The grammar drives a P193 search.
- Dashboard green.


## Phase 195: end-to-end process optimization

Parent issue: #1150
Branch: `feature/p195-process-optimization`
Status: complete
Merge commit: `f74b9b4`
Design note: `notes/design/ws4-process-optimization.md`
Report: `notes/reports/p195-closeout.md`
PR: #1154

Goal: add optional offset moves and an end-to-end process optimization wrapper.

- [x] P195.1 Add optional offset moves to the grammar (#1151)
- [x] P195.2 Add the process optimization wrapper (#1152)
- [x] P195.3 Test and close out process optimization (#1153)

Acceptance:

- Offset moves produce exact neighbours and remain deterministic.
- The default grammar's P194 neighbour counts are unchanged.
- The optimizer wrapper reaches the expected best schedule and writes its artifacts.
- Invalid inputs fail loudly.
- Dashboard green.


## Phase 196: process optimization estate handoff

Parent issue: #1155
Branch: `feature/p196-estate-handoff`
Status: complete
Merge commit: `f8e2bd7`
Design note: `notes/design/ws4-estate-handoff.md`
Report: `notes/reports/p196-closeout.md`
PR: #1159

Goal: export the P195 best schedule and block mapping in the canonical estate input format and
round-trip them through the existing loaders.

- [x] P196.1 Carry the block mapping and write estate inputs (#1156)
- [x] P196.2 Round-trip the handoff through the loaders (#1157)
- [x] P196.3 Verify and close out the estate handoff (#1158)

Acceptance:

- The exported schedule and mapping round-trip exactly through the existing loaders.
- CSV headers and row order are stable and tested.
- Invalid mappings fail loudly.
- The handoff artifact includes the process optimization evidence.
- Dashboard green.


## Phase 197: per-block treatment windows

Parent issue: #1160
Branch: `feature/p197-treatment-windows`
Status: complete
Merge commit: `1918bdf`
Design note: `notes/design/ws4-treatment-windows.md`
Report: `notes/reports/p197-closeout.md`
PR: #1172

Goal: add per-block treatment windows to the schedule grammar and optimizer.

- [x] P197.1 Add per-block windows to the grammar (#1161)
- [x] P197.2 Integrate windows with optimization (#1162)
- [x] P197.3 Test and close out treatment windows (#1163)

Acceptance:

- Windowed add and move neighbours are exact and deterministic.
- Out-of-window schedules fail loudly.
- Default P194/P195 neighbour counts are unchanged.
- A windowed optimization selects the allowed offset.
- Dashboard green.

## Phase 198: Weather-conditioned stopping

Parent issue: #1168
Branch: `feature/p198-weather-stopping`
Status: pr-open
Report: `notes/reports/p198-weather-stopping.md`
Manifest: `notes/reports/p198-gated-ensemble.json`
Artifact: `notes/reports/p198-gated-ensemble.csv`
PR: #1177

Goal: test whether a documented weather-step stopping gate breaks the P178 basin-filling
degeneracy without calibrating to observed perimeters.

- [x] P198.1 Add the optional burning-condition gate (#1169)
- [x] P198.2 Run the gated weather ensemble (#1170)
- [x] P198.3 Close out stopping sensitivity (#1171)

Result: the uniform gate produces non-zero final area and IoU spread in all four cases, strongly in
three. Go for stopping as a sensitivity lever; no-go for this gate as an operational threshold.

Acceptance:

- Threshold source, units and direction recorded.
- Same fixtures, members and growth settings as P178.
- Final area, IoU, time to observed area and per-case spread reported.
- No calibration and no operational claim.


## Phase 199: LANDIS kernel parity against the open-source R reference

Parent issue: #1173
Branch: `feature/p199-landis-r-parity`
Status: complete
Merge commit: `5523cb9`
Design note: `notes/design/ws4-landis-r-parity.md`
Report: `notes/reports/p199-closeout.md`
PR: #1179

Goal: run the published Biomass_core R kernel against the WS4 Python kernel on identical cases.

- [x] P199.1 Load the pinned R stack (#1174)
- [x] P199.2 Run randomized kernel parity (#1175)
- [x] P199.3 Publish the parity evidence and close out (#1176)

Acceptance:

- The R stack loads and the published functions execute.
- Every compared function is within the recorded tolerance.
- The package versions, commands, and input counts are recorded.
- No "SpaDES unavailable" claim remains.
- Dashboard green.


## Phase 200: small spatial Biomass_core landscape reference

Parent issue: #1180
Branch: `feature/p200-spatial-landscape`
Status: complete
Merge commit: `6e7682b`
Design note: `notes/design/ws4-spatial-landscape.md`
Report: `notes/reports/p200-closeout.md`
Spatial report: `notes/reports/p200-spatial-reference.md`
PR: #1184

Goal: run a pinned, small spatial Biomass_core landscape and capture a trajectory reference.

- [x] P200.1 Build the minimal spatial reference case (#1181)
- [x] P200.2 Run and capture the trajectory (#1182)
- [x] P200.3 Document and close out the spatial reference (#1183)

Acceptance:

- The reference run executes or fails with a precise, reproducible error.
- The trajectory, versions, and parameters are recorded.
- The result is explicitly separated from WS4 parity.

## Phase 201: firebreak gap sensitivity pilot

Parent issue: #1185
Branch: `feature/p201-firebreak-gap`
Status: pr-open
Report: `notes/reports/p201-firebreak-gap.md`
Manifest: `notes/reports/p201-firebreak-gap.json`
Artifact: `notes/reports/p201-firebreak-gap.csv`
PR: #1189

Goal: test whether a synthetic firebreak gap produces weather-sensitive final extent on `2003_96`.

- [x] P201.1 Build the barrier-gap diagnostic (#1186)
- [x] P201.2 Run the gap pilot (#1187)
- [x] P201.3 Close out the gap pilot (#1188)

Result: final area and IoU are identical across weather members at every gap width. The gap changes
containment; weather changes timing only. No-go for extending the gap sweep.

Acceptance:

- Barrier geometry and oracle-assisted placement explicit.
- Same five weather members as P178.
- Final area, IoU, time to observed area and east-of-barrier cells reported.
- No calibration and no operational claim.
- Dashboard green.


## Phase 202: WS4-vs-Biomass_core spatial trajectory comparison

Parent issue: #1190
Branch: `feature/p202-reference-comparison`
Status: complete
Merge commit: `282b6ea`
Design note: `notes/design/ws4-reference-comparison.md`
Report: `notes/reports/p202-closeout.md`
Comparison: `notes/reports/p202-reference-comparison.md`
PR: #1198

Goal: run the WS4 LANDIS process on the P200 initial cohorts and quantify the trajectory difference.

- [x] P202.1 Reproduce the P200 initial cohorts in WS4 (#1191)
- [x] P202.2 Quantify and document the mismatch (#1192)
- [x] P202.3 Pin the comparison and close out (#1193)

Acceptance:

- The WS4 trajectory and relative error are exact and reproducible.
- The mismatch is documented, not hidden.
- A test pins the current behavior.
- The root-cause hypotheses cite the published R transition.
- Dashboard green.

## Phase 203: time-dependent containment closure

Parent issue: #1194
Branch: `feature/p203-containment-closure`
Status: pr-open
Report: `notes/reports/p203-containment-closure.md`
Manifest: `notes/reports/p203-containment-closure.json`
Artifact: `notes/reports/p203-containment-closure.csv`
PR: #1203

Goal: add an explicit per-cell closure time to the FBP growth path and test whether closure timing
produces weather-sensitive containment.

- [x] P203.1 Add containment closure times (#1195)
- [x] P203.2 Run the closure-time pilot (#1196)
- [x] P203.3 Close out closure sensitivity (#1197)

Result: closure timing relative to arrival produces weather-sensitive final extent. Go for
time-dependent containment as a mechanism; no-go for this synthetic schedule as operational.

Acceptance:

- A target with arrival at or after its closure time does not ignite.
- Intermediate cells cannot be jumped over when closed.
- Free-burn defaults unchanged.
- No calibration and no operational claim.


## Phase 204: rain-driven fire stopping

Parent issue: #1205
Branch: `feature/p204-rain-stopping`
Status: pr-open
Report: `notes/reports/p204-rain-stopping.md`
Manifest: `notes/reports/p204-rain-stopping-2023-366.json`
PR: #1210

Goal: add an explicit, documented rain-driven fire-stopping mechanism to the FBP path.

- [x] P204.1 Add rain-stopping contract (#1206)
- [x] P204.2 Run the rain-stopping pilot (#1207)
- [x] P204.3 Close out rain stopping (#1208)

Result: the 12.7 mm / five-day criterion stops `2023_366` while it is still growing and produces
weather-sensitive final area. It has no effect when the rain event arrives after basin fill.
Go for rain stopping as a mechanism; no-go for operational rain-extinction claims.

Acceptance:

- Precipitation is carried in weather steps.
- The rolling window and hard stop are tested.
- Default free-burn behaviour is unchanged.
- One positive and one null case reported.
- No calibration and no operational claim.
- Dashboard green.

## Phase 205: crew line-construction rate

Parent issue: #1212
Branch: `feature/p205-line-construction`
Status: pr-open
Report: `notes/reports/p205-line-construction.md`
Manifest: `notes/reports/p205-line-construction.json`
PR: #1216

Goal: test a crew line-construction race using the P203 closure-time mechanism.

- [x] P205.1 Build the line-construction schedule (#1213)
- [x] P205.2 Run the construction-rate pilot (#1214)
- [x] P205.3 Close out construction rate (#1215)

Result: at 80 m/h the fire crosses in every weather member; at 200 m/h and above the line contains
every member. Construction rate is a meaningful mechanism, but this pilot is not weather-sensitive
within a rate.

Acceptance:

- Closure time derives from distance and construction rate.
- Final area, crossing and completion reported.
- No calibration and no operational claim.
- Dashboard green.

## Phase 206: temporary wet-line suppression

Parent issue: #1217
Branch: `feature/p206-wet-line`
Status: pr-open
Report: `notes/reports/p206-wet-line.md`
Manifest: `notes/reports/p206-wet-line.json`
PR: #1221

Goal: add a temporary wet-cell suppression mechanism to the FBP path.

- [x] P206.1 Add temporary wet-cell contract (#1218)
- [x] P206.2 Run the wet-line pilot (#1219)
- [x] P206.3 Close out wet-line suppression (#1220)

Result: wet duration relative to arrival changes containment. At 16,000 min one weather member is
contained; the rest cross after drying. Go for temporary wet cells; no-go for operational water or
retardant claims.

Acceptance:

- Wet cells suppress ignition only through their wet interval.
- Intermediate cells cannot be jumped over while wet.
- Free-burn defaults unchanged.
- No calibration and no operational claim.
- Dashboard green.

## Phase 207: drop-depth and dispatch contract

Parent issue: #1227
Branch: `feature/p207-drop-contract`
Status: pr-open
Design note: `notes/design/ws4-drop-suppression.md`
PR: #1231

Goal: define the contract for a proper water/retardant drop-depth and dispatch layer before code.

- [x] P207.1 Define drop-depth and wetness contract (#1228)
- [x] P207.2 Define dispatch contract (#1229)
- [x] P207.3 Review and close out design (#1230)

Result: design contract complete; no drop or dispatch code added. The next phase may implement one
pilot against the contract.

Acceptance:

- Units, footprint, depth, decay, overlap and provenance are explicit.
- Resource, payload, cycle, source and queue contracts are explicit.
- Free-burn defaults untouched.
- No operational claim.
- Dashboard green.

## Phase 208: single drop-depth pilot

Parent issue: #1237
Branch: `feature/p208-drop-depth`
Status: pr-open
Report: `notes/reports/p208-drop-depth.md`
Manifest: `notes/reports/p208-drop-depth.json`
PR: #1244

Goal: run the first drop-depth pilot at the benchmark resolution.

- [x] P208.1 Add decaying depth field (#1238)
- [x] P208.2 Run the drop-depth pilot (#1239)
- [x] P208.3 Close out drop-depth pilot (#1240)

Result: two 6,000 L drops per gap cell produce 0.044 mm cell-mean depth at 500 m, far below the
0.75 mm threshold. No-go at this resolution; use subcell aggregation, 100 m, more litres, or
overlapping drops.

Acceptance:

- Depth/coverage are computed from footprint and volume.
- Decay and threshold checks are tested.
- Free-burn defaults unchanged.
- No calibration and no operational claim.
- Dashboard green.

## Phase 209: 100 m drop-depth pilot

Parent issue: #1250
Branch: `feature/p209-fine-drop`
Status: pr-open
Report: `notes/reports/p209-fine-drop.md`
Manifest: `notes/reports/p209-fine-drop.json`
PR: #1258

Goal: test the P208 depth field at 100 m, where a drop footprint is comparable to a cell.

- [x] P209.1 Run the 100 m depth pilot (#1251)

Result: depth reaches 1.18 mm, but two drops and a 60-minute decay do not contain the fire. Final
area 146,191 ha vs 146,532 ha free burn. No-go for this line design; persistence is still missing.

Acceptance:

- Cell depth and final area reported.
- 500 m and 100 m results compared.
- No calibration and no operational claim.
- Dashboard green.

## Phase 210: align the LANDIS process transition

Parent issue: #1199
Branch: `feature/p210-transition-alignment`
Status: complete
Merge commit: `dded837`
Design note: `notes/design/ws4-transition-alignment.md`
Report: `notes/reports/p210-closeout.md`
Comparison: `notes/reports/p210-transition-alignment.md`
PR: #1211

Goal: align `LandisSuccessionProcess` with the published Biomass_core annual transition.

- [x] P210.1 Align ages, mortality, and biomass update (#1200)
- [x] P210.2 Re-run the spatial comparison (#1201)
- [x] P210.3 Verify and close out transition alignment (#1202)

Acceptance:

- The aligned process matches the reference within 1% at year 10.
- Kernel parity tests still pass.
- The old 6.64% mismatch test is replaced with the aligned evidence.
- Dashboard green.


## Phase 211: heterogeneous spatial reference

Parent issue: #1222
Branch: `feature/p211-heterogeneous-reference`
Status: complete
Merge commit: `adf0ab5`
Design note: `notes/design/ws4-heterogeneous-reference.md`
Report: `notes/reports/p211-closeout.md`
Comparison: `notes/reports/p211-heterogeneous-reference.md`
PR: #1226

Goal: run a four-pixel-group, two-species Biomass_core reference and compare it with WS4.

- [x] P211.1 Build and run the heterogeneous reference (#1223)
- [x] P211.2 Compare WS4 with the heterogeneous reference (#1224)
- [x] P211.3 Pin and close out the heterogeneous comparison (#1225)

Acceptance:

- The heterogeneous reference is deterministic.
- WS4 is within 1% of the reference at year 10.
- The trajectory test pins the result.
- Dashboard green.


## Phase 212: process-ensemble fire-regime report

Parent issue: #1232
Branch: `feature/p212-process-fire-regime`
Status: complete
Merge commit: `c6f1922`
Design note: `notes/design/ws4-process-fire-regime.md`
Report: `notes/reports/p212-closeout.md`
Comparison: `notes/reports/p212-process-fire-regime.md`
PR: #1236

Goal: expose P188 fire-regime summaries over process ensemble event logs.

- [x] P212.1 Add the ensemble fire-regime method (#1233)
- [x] P212.2 Test the process-ensemble summary (#1234)
- [x] P212.3 Document and close out the ensemble report (#1235)

Acceptance:

- The ensemble summary matches the annual burned-area totals.
- Per-scenario keys are stable.
- Zero-fire scenarios are valid.
- Dashboard green.


## Phase 213: process-ensemble fire-regime artifact

Parent issue: #1241
Branch: `feature/p213-ensemble-artifact`
Status: complete
Merge commit: `58fa941`
Design note: `notes/design/ws4-ensemble-fire-artifact.md`
Report: `notes/reports/p213-closeout.md`
Artifact report: `notes/reports/p213-ensemble-artifact.md`
PR: #1245

Goal: write the P212 per-scenario fire-regime summaries to a stable JSON artifact.

- [x] P213.1 Add the fire-regime artifact writer (#1242)
- [x] P213.2 Test the artifact and close out (#1243)

Acceptance:

- The artifact is written next to the process artifacts.
- Each scenario summary matches the in-memory summary.
- Zero-fire output is valid JSON.
- Dashboard green.


## Phase 214: process fire-regime risk accounts

Parent issue: #1246
Branch: `feature/p214-fire-risk-accounts`
Status: complete
Merge commit: `1f5c4d1`
Design note: `notes/design/ws4-fire-risk-accounts.md`
Report: `notes/reports/p214-closeout.md`
Accounts report: `notes/reports/p214-fire-risk-accounts.md`
PR: #1252

Goal: convert per-scenario fire-regime summaries into optimizer account rows.

- [x] P214.1 Implement fire-regime account values (#1247)
- [x] P214.2 Connect the accounts to risk aggregation (#1248)
- [x] P214.3 Document and close out fire-risk accounts (#1249)

Acceptance:

- Account rows are stable and complete for a scenario.
- Zero-fire FRI is omitted, not zero-filled.
- The rows feed `risk_account_values` with a mean risk target.
- Dashboard green.


## Phase 215: process fire-risk evaluation report

Parent issue: #1253
Branch: `feature/p215-process-risk-report`
Status: complete
Merge commit: `9999530`
Design note: `notes/design/ws4-process-risk-report.md`
Report: `notes/reports/p215-closeout.md`
Evaluation report: `notes/reports/p215-process-risk-report.md`
PR: #1257

Goal: evaluate optimizer risk targets over process-conditioned fire-regime summaries.

- [x] P215.1 Implement the process fire-risk report (#1254)
- [x] P215.2 Test the process risk report (#1255)
- [x] P215.3 Document and close out the process risk report (#1256)

Acceptance:

- The report uses the existing risk aggregation and objective code.
- Exact penalty and zero-penalty cases are tested.
- Invalid inputs fail loudly.
- Dashboard green.


## Phase 216: process fire-risk report artifact

Parent issue: #1259
Branch: `feature/p216-risk-report-artifact`
Status: complete
Merge commit: `217ad60`
Design note: `notes/design/ws4-process-risk-artifact.md`
Report: `notes/reports/p216-closeout.md`
Artifact report: `notes/reports/p216-risk-report-artifact.md`
PR: #1266

Goal: write the P215 process fire-risk report to a stable artifact directory.

- [x] P216.1 Add the process fire-risk artifact writer (#1260)
- [x] P216.2 Test and close out the artifact (#1261)

Acceptance:

- The artifact is stable and JSON-ready.
- Targets and objective are recorded.
- Empty reports are rejected.
- Dashboard green.

## Phase 217: re-wetting interval at 100 m

Parent issue: #1262
Branch: `feature/p217-rewetting`
Status: pr-open
Report: `notes/reports/p217-rewetting.md`
Manifest: `notes/reports/p217-rewetting-15.json`
PR: #1267

Goal: test whether perfect re-wetting preserves the 100 m drop-depth line through arrival.

- [x] P217.1 Add periodic re-wetting (#1263)
- [x] P217.2 Run the re-wetting pilot (#1264)
- [x] P217.3 Close out re-wetting (#1265)

Result: 15-minute re-wetting contains at 92,722 ha; 30-minute re-wetting crosses; 60-minute run
exceeded the execution budget. Go for 15-minute persistence as a diagnostic; no-go for operational
claims.

Acceptance:

- Depth age resets at the re-wetting interval.
- Free-burn default unchanged.
- Final area, crossing and runtime reported.
- No calibration and no operational claim.
- Dashboard green.


## Phase 218: process fire-risk train/validation

Parent issue: #1271
Branch: `feature/p218-process-risk-validation`
Status: complete
Merge commit: `aca39df`
Design note: `notes/design/ws4-process-risk-validation.md`
Report: `notes/reports/p218-closeout.md`
Validation report: `notes/reports/p218-process-risk-validation.md`
PR: #1274

Goal: split process scenarios into train/validation and report the risk generalization gap.

- [x] P218.1 Implement process risk validation (#1272)
- [x] P218.2 Test and close out process risk validation (#1273)

Acceptance:

- Splits are deterministic and non-empty.
- The gap is validation objective minus training objective.
- Invalid fractions and too-few scenarios fail loudly.
- Dashboard green.


## Phase 219: re-wetting sortie and fleet lower bound

Parent issue: #1280
Branch: `feature/p219-rewetting-capacity`
Status: pr-open
Report: `notes/reports/p219-rewetting-capacity.md`
Manifest: `notes/reports/p219-rewetting-capacity.json`
PR: #1287

Goal: translate the P217 15-minute re-wetting interval into sorties, water and aircraft.

- [x] P219.1 Add the capacity calculator (#1284)
- [x] P219.2 Close out capacity lower bound (#1285)

Result: gap-only needs 10 sorties/application, 40 sorties/h and 3 aircraft; full line needs 150,
600/h and 43 aircraft. Lower bounds under perfect dispatch.

Acceptance:

- Sorties, water and aircraft are explicit.
- Gap-only and full-line cases are separated.
- No calibration and no operational claim.
- Dashboard green.

## Phase 220: combined optimizer/process risk verification bundle

Parent issue: #1276
Branch: `feature/p220-risk-bundle`
Status: complete
Merge commit: `0903e7f`
Design note: `notes/design/ws4-risk-bundle.md`
Report: `notes/reports/p220-closeout.md`
Bundle report: `notes/reports/p220-risk-bundle.md`
PR: #1279

Goal: write the optimizer risk summary and P218 process risk validation into one JSON bundle.

- [x] P220.1 Implement the risk verification bundle (#1277)
- [x] P220.2 Test and close out the bundle (#1278)

Acceptance:

- The bundle contains both summaries.
- The process gap is preserved exactly.
- Empty optimizer summaries fail loudly.
- Dashboard green.


## Phase 221: bundle existing optimizer risk verification

Parent issue: #1281
Branch: `feature/p221-optimizer-bundle`
Status: complete
Merge commit: `4ecf504`
Design note: `notes/design/ws4-optimizer-risk-bundle.md`
Report: `notes/reports/p221-closeout.md`
Bundle report: `notes/reports/p221-optimizer-bundle.md`
PR: #1286

Goal: bundle an optimizer's existing `risk_verification.json` with P218 process risk.

- [x] P221.1 Load the optimizer risk verification and bundle (#1282)
- [x] P221.2 Test and close out the optimizer bundle (#1283)

Acceptance:

- The bundle uses the optimizer's written verification values.
- Missing or invalid risk verification files fail loudly.
- The process gap is preserved.
- Dashboard green.

## Phase 222: gap-only dispatch queue feasibility

Parent issue: #1288
Branch: `feature/p222-dispatch-queue`
Status: complete
Report: `notes/reports/p222-dispatch-queue.md`
Manifest: `notes/reports/p222-dispatch-queue.json`
PR: #1291

Goal: test whether the P219 lower bound survives a simple round-robin dispatch queue.

- [x] P222.1 Add the dispatch queue simulation (#1289)
- [x] P222.2 Run and close out queue feasibility (#1290)

Result: three aircraft sustain the 15-minute gap application with 2.25 min margin; two aircraft
accumulate lateness and fail. Go for the three-aircraft queue result; no-go for operational claims.

Acceptance:

- Application lateness and maximum cell gap reported.
- Three, four and five aircraft compared.
- No calibration and no operational claim.


## Phase 223: process/estate account comparison

Parent issue: #1292
Branch: `feature/p223-account-comparison`
Status: complete
Merge commit: `15d9ec9`
Design note: `notes/design/ws4-account-comparison.md`
Report: `notes/reports/p223-closeout.md`
Comparison report: `notes/reports/p223-account-comparison.md`
PR: #1298

Goal: compare mapped process and estate account values at the final period.

- [x] P223.1 Implement account comparison (#1293)
- [x] P223.2 Test and close out account comparison (#1294)

Acceptance:

- The mapping is explicit and validated.
- Exact differences are tested.
- Missing/ambiguous inputs fail loudly.
- Dashboard green.

## Phase 224: water-source throughput lower bound

Parent issue: #1295
Branch: `feature/p224-water-source`
Status: pr-open
Report: `notes/reports/p224-water-source.md`
Manifest: `notes/reports/p224-water-source.json`
PR: #1299

Goal: test whether the three-aircraft schedule survives a water-source throughput limit.

- [x] P224.1 Add the source throughput calculator (#1296)
- [x] P224.2 Close out water-source capacity (#1297)

Result: 40 sorties/h needs 240,000 L/h. One source needs 4,000 L/min; two need 2,000 L/min each.
Both are exactly saturated.

Acceptance:

- Required and supplied water rates explicit.
- Source-limited sorties and utilization reported.
- No calibration and no operational claim.
- Dashboard green.

## Phase 225: water-source service utilization

Parent issue: #1300
Branch: `feature/p225-source-service`
Status: pr-open
Report: `notes/reports/p225-source-service.md`
Manifest: `notes/reports/p225-source-service.json`
PR: #1303

Goal: test whether the P224 throughput threshold survives source service time.

- [x] P225.1 Add source service utilization (#1301)
- [x] P225.2 Close out source service (#1302)

Result: a 4,000 L/min source is 1.059x oversubscribed; minimum is 4,235 L/min. Two sources need
2,118 L/min each.

Acceptance:

- Service time and utilization explicit.
- Minimum refill rates reported.
- No calibration and no operational claim.
- Dashboard green.

## Phase 226: source queue and refill feasibility

Parent issue: #1304
Branch: `feature/p226-source-queue`
Status: pr-open
Report: `notes/reports/p226-source-queue.md`
Manifest: `notes/reports/p226-source-queue.json`
PR: #1307

Goal: add source service time and queueing to the three-aircraft gap schedule.

- [x] P226.1 Add source queue simulation (#1305)
- [x] P226.2 Close out source queue (#1306)

Result: 4,235 L/min peaks at 2.83 min source wait but stays feasible; 3,000 L/min fails.

Acceptance:

- Queue wait, lateness and cell gap reported.
- Threshold and failure cases compared.
- No calibration and no operational claim.
- Dashboard green if repository gates permit it.

## Phase 227: stochastic source-queue envelope

Parent issue: #1308
Branch: `feature/p227-stochastic-source`
Status: pr-open
Report: `notes/reports/p227-stochastic-source.md`
Manifest: `notes/reports/p227-stochastic-source.json`
PR: #1311

Goal: stress the P226 source queue with seeded service/cycle jitter.

- [x] P227.1 Add stochastic source jitter (#1309)
- [x] P227.2 Run the stochastic source envelope (#1310)

Result: 4,235 L/min is feasible in 100/100 samples; 3,500 L/min fails in 100/100. The jitter
envelope does not overturn the deterministic threshold.

Acceptance:

- Feasible fraction and p95 metrics reported.
- Threshold and failure cases compared.
- No calibration and no operational claim.
- Dashboard green if repository gates permit it.

## Phase 229: Alberta HWF113 water-source screen

Parent issue: #1316
Branch: `feature/p229-alberta-water`
Status: pr-open
Report: `notes/reports/p229-alberta-water-source.md`
Manifest: `notes/reports/p229-alberta-water-source.json`
PR: #1319

Goal: use Alberta open waterbody data for the actual P217 case, which is HWF113 in Alberta.

- [x] P229.1 Add Alberta waterbody source screen (#1317)
- [x] P229.2 Run HWF113 water-source screen (#1318)

Result: `2003_96` is Alberta HWF113. The nearest current waterbody is a 3.29 ha perennial lake
0.38 km from the gap centre; an 18.45 ha perennial lake is 1.19 km away. Source proximity is not
the limiting assumption. Refill rate, depth, drawdown, access and approval remain unknown.

Acceptance:

- Jurisdiction and case identity are explicit.
- Nearest source candidates are reproducible from the documented Alberta open query.
- No calibration and no operational claim.


## Phase 230: shared-schedule process/estate comparison

Parent issue: #1313
Branch: `feature/p230-shared-schedule`
Status: complete
Design note: `notes/design/ws4-shared-schedule.md`
Report: `notes/reports/p230-closeout.md`
Comparison report: `notes/reports/p230-shared-schedule.md`
PR: #1324

Goal: run one clearcut schedule through both engines and compare mapped final volume.

- [x] P230.1 Run both engines on one schedule (#1314)
- [x] P230.2 Compare and close out the shared schedule (#1315)

Acceptance:

- Both engines run the same schedule.
- Final mapped volume matches exactly.
- The comparison artifact reports zero difference.
- Dashboard green.


## Phase 231: age-based volume curves

Parent issue: #1326
Branch: `feature/p231-age-curves`
Status: complete
Design note: `notes/design/ws4-age-volume-curves.md`
Report: `notes/reports/p231-closeout.md`
Curve report: `notes/reports/p231-age-curves.md`
PR: #1331

Goal: use age-based yield curves in the shared-schedule comparison instead of a linear biomass bridge.

- [x] P231.1 Add age-based volume curves (#1327)
- [x] P231.2 Use curves in the shared schedule (#1328)
- [x] P231.3 Test and close out age curves (#1329)

Acceptance:

- Curves override biomass rates.
- Interpolation and clamping are exact.
- Shared-schedule comparison remains zero difference.

## Phase 232: HWF113 source-distance and drawdown closure

Parent issue: #1321
Branch: `feature/p232-source-geometry`
Status: complete
Report: `notes/reports/p232-source-geometry.md`
Manifest: `notes/reports/p232-source-geometry.json`
PR: #1330

Goal: test the P229 source candidates against the existing P217/P226 gap schedule.

- [x] P232.1 Add source geometry calculator (#1322)
- [x] P232.2 Close out HWF113 source geometry (#1323)

Result: the 18.45 ha lake at 1.19 km requires only a 50.3 km/h average to preserve the
4.25-minute cycle; the 480,000 L gap demand is 2.60 mm of equivalent depth. Source
proximity and area are not the obvious geometric blockers. Refill rate, depth, drawdown,
access and approval remain unknown.

Acceptance:

- Drawdown and required-speed calculations are explicit and reproducible.
- Candidate sources are compared on the same schedule.
- No new thresholds, calibration or operational claim.
- Dashboard green.

## Phase 233: harden full-suite CI job timeouts

Parent issue: #1332
Branch: `feature/p233-ci-timeouts`
Status: pr-open
PR: #1334

Goal: stop the quality job from being canceled before the full test suite finishes.

- [x] P233.1 Raise quality-job timeout and quiet pytest (#1333)

Result: quality, pre-commit and dashboard jobs now have an explicit 30-minute timeout. The duplicate
quality test step and the pre-commit pytest hook are skipped in CI; the green dashboard runs
the full suite and coverage gate. The test set and coverage gate are unchanged.

Acceptance:

- Quality job completes the full suite.
- Dashboard remains green.
- No test or coverage behavior changes.


## Phase 234: compiled yield curves in the process bridge

Parent issue: #1335
Branch: `feature/p234-compiled-curves`
Status: pr-open
Design note: `notes/design/ws4-compiled-curves.md`
Report: `notes/reports/p234-closeout.md`
Curve report: `notes/reports/p234-compiled-curves.md`
PR: #1339

Goal: load compiled dataset curves into the process bridge and compare the shared schedule.

- [x] P234.1 Add the compiled curve loader (#1336)
- [x] P234.2 Compare the compiled-curve shared schedule (#1337)
- [x] P234.3 Test and close out compiled curves (#1338)

Acceptance:

- The loader reproduces compiled curve points.
- The shared schedule reports a real, documented difference.
- Invalid curves fail loudly.
- Dashboard green.


## Phase 235: five-year succession offset comparison

Parent issue: #1340
Branch: `feature/p235-succession-offset`
Status: pr-open
Design note: `notes/design/ws4-succession-offset.md`
Report: `notes/reports/p235-closeout.md`
Offset report: `notes/reports/p235-succession-offset.md`
PR: #1350

Goal: compare four- and five-transition process horizons with the five-year estate offset.

- [x] P235.1 Compare four and five process transitions (#1341)
- [x] P235.2 Pin the offset and close out (#1342)

Acceptance:

- The four-transition horizon matches the estate final offset.
- The five-transition horizon reports the one-step offset.
- Both differences are tested.
- Dashboard green.

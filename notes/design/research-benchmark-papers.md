# Research agenda: compiled landscape optimization, GPU hybrids, and benchmark reproduction

Status: idea / research plan
Date: 2026-11-01
Related: `ws4-optimization-stack.md`, `weighted-goal-programming-aspirations.md`,
`adr/0004-goal-programming-metaheuristic.md`, `adr/0009-parallel-gpu-execution.md`

## Thesis

The likely contribution is not “a faster optimizer” in isolation. It is a **system architecture
pattern** for large, spatially explicit combinatorial planning:

1. compile the model into a stable, sparse representation;
2. keep an exact resident accounting state and compact candidate/effect indexes;
3. separate exact CPU moves from batched GPU population evaluation;
4. use weighted goal programming so the objective remains inspectable;
5. verify every elite schedule against the exact evaluator.

GPU throughput is the visible effect. The architecture is the transferable cause. Benchmark wins are
evidence for the pattern, not the pattern itself.

The working claim to test:

> For spatially explicit landscape-level harvest scheduling, a compiled model + exact resident state +
> sparse GPU effect table + hybrid metaheuristic search can dominate published heuristic benchmarks in
> wall-clock time and/or solution quality under equal objective definitions, while preserving exact
> replay.

## Paper 1: architecture and forestry benchmarks

Working title:

**Compiled spatial optimization: GPU-accelerated hybrid metaheuristics for landscape harvest
scheduling**

### Contributions

- A reproducible architecture for large spatially explicit planning models.
- Exact incremental state plus a batched GPU evaluation path.
- Hybrid search: population/global GPU search and exact local LNS refinement.
- A benchmark program that reproduces or approximates published forestry results and reports
  time-to-quality, not only final objective.
- Explicit treatment of weighted goal programming: aspiration levels, shape targets, units, and
  priority tiers.

### Benchmark targets

Start with Lockwood and Moore (1993), *Harvest scheduling with spatial constraints: a simulated
annealing approach*, as a historical anchor. Verify the exact citation and dataset before citing it in
a paper. The paper is useful because it defines a spatially constrained harvest-scheduling problem and
an SA solution method; we should reproduce the **problem**, not assume the original data are available.

Candidate benchmark families, all to be verified for data availability and reproducibility:

- spatially constrained harvest scheduling with SA, tabu search, genetic algorithms, and hybrid
  heuristics;
- landscape-level harvest scheduling with opening-size, green-up, adjacency, and road constraints;
- conservation-oriented spatial prioritization and reserve design (Marxan, Zonation, and
  landscape-level conservation planning work associated with Tara Martin's lab);
- multi-objective forest planning cases with published schedules, objectives, or instance data;
- public hard combinatorial libraries where the forestry model has a clean analogue:
  OR-Library, MIPLIB, QAPLIB, TSPLIB, CVRPLIB, SATLIB, graph-colouring and scheduling libraries.

Do not mix “paper reports 1993 CPU seconds” with a modern GPU run without normalization. Report:

- problem size (blocks/fragments, periods, options, constraints);
- objective definition and feasibility rules;
- hardware, compiler, BLAS, GPU model, memory;
- time-to-first-feasible and time-to-best, not just final time;
- quality relative to the published result, with a defined improvement metric;
- exact replay of every reported schedule;
- seed distribution and variance.

### Fairness rules

- Reproduce the published objective and constraints before claiming a win.
- Separate model-building time from search time; report both.
- Separate preprocessing, cache-load, and first-iteration time from steady-state throughput.
- Use the same account definitions, period widths, and feasibility tolerances.
- If the original instance is unavailable, say so and use a documented reconstruction.
- Never compare a heuristic result to a MIP optimum without naming the gap and time limit.

## Paper 2: a general solver

Working title:

**Fresh Solutions: a compiled-state hybrid metaheuristic engine for hard combinatorial optimization**

Package name ideas: `fresh-solutions`, `freshsolve`, `compiled-search`.

### Abstraction boundary

A problem adapter supplies:

- decision variables and their discrete domains;
- a compact candidate/option representation;
- an objective with exact and batched evaluation paths;
- feasibility/repair rules;
- move/neighbourhood operators;
- optional spatial or graph structure.

The engine supplies:

- resident state and delta accounting;
- population/global search;
- exact local search;
- GPU/CPU scheduling;
- checkpointing, seeds, telemetry, and replay.

Benchmark the generic engine on problems that are not forestry:

- quadratic assignment;
- graph colouring;
- job-shop scheduling;
- vehicle routing;
- set covering / facility location;
- SAT/MaxSAT;
- public MIPLIB instances where a heuristic comparison is meaningful.

The forestry work should establish the architecture; the generic package tests whether the
architecture transfers.

## Publication strategy

1. **Architecture paper first**, with forestry benchmark reproduction as evidence. The benchmark
   results are fun and may be dramatic, but the defensible contribution is the pattern.
2. **General solver paper second**, after the adapter API and benchmark suite are stable.
3. Keep the benchmark harness, instances, schedules, seeds, and logs in a public artifact. A benchmark
   claim without a replayable artifact is not a contribution.

## Risks and honest limitations

- Historical papers often omit data, hardware details, or exact objective constants.
- “Wall-clock destruction” can be an artifact of hardware generations. Always show time-to-quality and
  hardware-normalized comparisons.
- A GPU effect table is only useful while its geometry and candidate rows are stable. Production cache
  invalidation is a real engineering problem, not a footnote.
- The architecture is strongest on models that compile to sparse local effects. Problems with dense
  global coupling may not benefit.
- Weighted goal programming makes trade-offs explicit but is not a feasibility proof; report the
  residual penalties for every target.
- Spatial constraints can dominate the search; a fast objective on an infeasible schedule is not a
  result.

## Immediate research tasks

1. Verify the Lockwood and Moore citation and locate a reproducible instance or a documented
   reconstruction.
2. Build a bibliography of spatially explicit harvest-scheduling heuristic benchmarks with data
   availability notes.
3. Build a conservation-planning benchmark list from Tara Martin's lab and adjacent Marxan/Zonation
   work.
4. Define one common benchmark record schema for problem, objective, hardware, seed, time-to-quality,
   and exact replay.
5. Implement a small generic adapter prototype outside forestry before claiming the second paper.
6. Record the current TSA24 even-flow tuning as a case study, not as a benchmark win, until the
   target set is frozen and independently replayed.


## Initial literature search pass (2026-11-01)

Google Scholar was not queried directly. These hits come from the open web and publisher/metadata
pages. Treat the links as leads; verify bibliographic details and data availability before citing.

### Historical and spatial harvest-scheduling heuristics

| Lead | Why it matters | Reproducibility check |
|---|---|---|
| Lockwood, C. & Moore, T. (1993). Harvest scheduling with spatial constraints: a simulated annealing approach. *Canadian Journal of Forest Research* 23: 468–478. DOI: <https://doi.org/10.1139/x93-065> | Historical SA anchor for spatially constrained harvest scheduling. | Original instance/software availability must be checked; likely needs reconstruction. |
| Boston, K. & Bettinger, P. (2002). Combining tabu search and genetic algorithm heuristic techniques to solve spatial harvest scheduling problems. *Forest Science* 48: 35–46. | Hybrid tabu/GA benchmark family. | Check whether case data and parameters are published. |
| Bettinger, P., Graetz, D., Sessions, J., et al. (2002). Eight heuristic planning techniques applied to three increasingly difficult wildlife planning problems. *Silva Fennica* 36. <https://www.silvafennica.fi/article/545> | Multiple heuristics on a common problem ladder; directly relevant to “destroy the baseline” comparisons. | Check for published schedules, constraints, and objective values. |
| Bachmatiuk, J., Garcia-Gonzalo, J. & Borges, J.G. (2015). Analysis of the performance of different implementations of a heuristic method to optimize forest harvest scheduling. *Silva Fennica* 49. <https://silvafennica.fi/article/1326> | SA implementation comparison; useful for time-to-quality and tuning comparisons. | Need exact case data and stopping criteria. |
| McDill, M.E., et al. (2002). Harvest scheduling with area-based adjacency constraints. | Area/adjacency formulation and benchmark family. | Check data availability before treating as a benchmark. |
| Goycoolea, M., Murray, A.T., et al. (2005). Harvest scheduling subject to maximum area restrictions: exploring exact approaches. | Exact benchmark/upper-bound lane; useful as a quality reference, not a wall-clock peer. | Check instance availability and solver time limits. |
| Dong, L., Bettinger, P., et al. (2015). Spatial forest harvest scheduling for areas involving carbon and timber. *Forests* 6(4): 1362. <https://doi.org/10.3390/f6041362> | Spatial harvest scheduling with carbon; relevant to multi-account extensions. | Case-study data may be proprietary. |

### Reproducible stack lead

- **FHOPS: a reproducible optimisation and benchmarking stack for forest harvest operations**
  (Gregory Eric Paradis; publication status to verify). This is the most directly relevant
  reproducibility lead: public benchmark ladder, exact and heuristic lanes, and evidence generation.
  Find the paper, repository, license, and instance versions before designing the benchmark harness.

### Conservation / landscape prioritization

- Martin Conservation Decisions Lab: <https://www.taramartin.org/research/>
  and publications: <https://www.taramartin.org/publications/>.
- Carwardine, J., et al. (2015). Spatial priorities for restoring biodiverse carbon forests.
  *BioScience*. <https://www.taramartin.org/wp-content/uploads/2015/04/carwardine-et-al-bioscience-2015-online-early.pdf>
- Gopalakrishna, T., et al. (2024). Optimizing forest restoration: a holistic spatial approach...
  IIASA repository: <https://pure.iiasa.ac.at/id/eprint/20283/>.
- Adjacent tools/benchmarks: Marxan and Zonation. These are spatial prioritization systems, not
  harvest schedulers; use them as transfer tests, not as like-for-like forestry benchmarks.

### General combinatorial benchmark libraries

- OR-Library: <https://people.brunel.ac.uk/~mastjjb/jeb/info.html>
- MIPLIB 2017: <https://miplib.zib.de/>
- QAPLIB: <https://coral.ise.lehigh.edu/data-sets/qaplib/>
- TSPLIB: <http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/>
- CVRPLIB: <http://vrp.galgos.inf.puc-rio.br/index.php/en/>
- SATLIB: <https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html>

### Search gaps to close

1. Obtain the actual PDFs and confirm objective functions, constraints, instance sizes, and stopping
   criteria for each forestry lead.
2. Determine which papers publish data, code, or schedules; mark the rest as reconstructions.
3. Find recent (2020–2026) spatially explicit harvest-scheduling benchmarks, not only historical
   heuristics.
4. Build the Tara Martin/Conservation Decisions Lab list from the lab's publication page rather than
   relying on search snippets.
5. Separate conservation prioritization (set selection) from harvest scheduling (temporal sequencing)
   in the comparison design.

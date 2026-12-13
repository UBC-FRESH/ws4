# Make the resident-state solver the `ws4 optimize` default

Date: 2026-12-12
Branch: `feature/state-sa-optimize-default`
Pull request: #1444 (base `main`)
Commits: `b1118321`, `6023e977`, `797034d8`

## Question

Should `ws4 optimize` default to the fastest stable solver path in the package, and is that path
ready to ship?

## What changed

`ws4 optimize` now runs the resident-state simulated annealing engine by default
(`--engine state-sa`). The engine precomputes each track's trajectory once, keeps the current
schedule's accounts resident in per-period pages, and prices moves against a compact candidate
index; the final schedule is re-priced with the exact incremental objective and the run records
`exact_match`. The legacy operator-registry metaheuristics stay on
`--engine sa|tabu|ils|threshold`.

Supporting changes:

- the state path takes `--candidate-index` (read when it exists, written when it does not),
  `--seed-state`, `--write-seed-state`, `--period-width` (defaults to the targets' own period width),
  `--state-max-seconds` and `--seed`, and honours `--time-limit` as a wall-clock cap;
- it refuses `--mip-bound`/`--lp-bound` and every spatial, routing, carbon, scenario and
  parallel-search option it cannot honour, instead of silently dropping the constraint;
- `run_state_sa` / `run_state_watch` take `max_seconds` and `seed`, and the watch reports the
  iterations it actually ran;
- candidate chains are no longer generated for ages whose product curves carry no finite values;
- the candidate index carries a dataset fingerprint, so a stale cache is rebuilt;
- the example notebooks pin `--engine sa` so their committed outputs stay valid;
- three strict-typing findings that fail CI on `main` independently of this branch are fixed.

## Evidence

TSA 23 (213,750 blocks, 200-year horizon, 2,000 iterations, same seed schedule), search time only:

| Engine | Search time | Per iteration |
|---|---:|---:|
| `state-sa` (default) | 4.3 s | 2.1 ms |
| `sa` | about 82 s | about 41 ms |

CI on the branch: Clean-checkout contract, Green dashboard summary, Notebook outputs, Pre-commit
parity and Quality gates all pass. Locally the suite is 2605 passed (`main` runs 2590) and
`sphinx -W` builds clean.

## Compatibility

The state-engine API change is additive (`CandidateIndex` gains an optional `fingerprint`;
`run_state_sa` / `run_state_watch` gain optional `max_seconds` and `seed`), so callers that build
the state and index directly keep working unchanged.

## Decision requested

Merge #1444 into `main`. Per `AGENTS.md` a merge happens only as part of an approved close-out, so
this report is the queue entry; nothing is merged until the maintainer approves.

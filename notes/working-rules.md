# Working rules for agents

Date: 2026-12-13
Authority: maintainer instruction in session

## The rule

Every action traces to a written instruction. Before starting work, name the source that authorises
it: a maintainer instruction in the session, a phase or task issue, a roadmap task, or a note in
`notes/`. A result may suggest a next move; only a written plan or a maintainer instruction
authorises it. If no source exists, stop and ask.

## What that forbids

- Choosing a next move from the shape of the last result alone.
- Starting an experiment without a written reason tied to the plan.
- Choosing framing, scope, journal, or publication decisions.
- Reporting a narrower experiment's shortfall as if it were the answer to a wider question.
- Burying a positive result under the shortfalls of the narrower experiments around it.

## What it requires

- The first line of any report answers the question that was actually asked, with the number that
  answers it.
- Every claim names the artifact it comes from.
- Every deviation from the written plan is reported as a deviation, with the reason.
- When the plan and the evidence disagree, report the disagreement; do not silently re-plan.

## Why

On 2026-12-13 the agent reported four transfer experiments as failures over many turns while the
pooled fit reproduced the observed regional size distribution to within a few percent, which was
the maintainer's actual question. The work was not wrong; the framing was, and it hid the result
that mattered. This note exists so that the same framing error is caught before it reaches the
maintainer again.

## Where this rule is written down

- `AGENTS.md`, project-specific rules.
- `notes/working-rules.md`, this note.
- `notes/README.md`, index.
- `notes/reports/p164-9-aoi-artifact-control.md`, the in-flight note for the current task.
- `CHANGE_LOG.md`, dated entry.
- `AGENTS.md` in the manuscript repository.
- `AGENTS.md` in the reproduction archive repository.

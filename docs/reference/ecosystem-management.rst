Schedule management bridge
==========================

Purpose
-------

``ws4.ecosystem.management`` maps a block-level schedule to the ecological cohort state. It
emits controlled harvest events in the treatment phase and applies a simplified removal
transition, so later succession, fire, and regeneration see the harvested state.

Inputs
------

- ``load_schedule`` reads ``block_id,treatment,offset``.
- ``load_block_fragments`` reads ``block_id,fragment_id``.
- ``ScheduleSource`` validates the schedule, mapping, harvest fraction, and scenario id.

Harvest transition
------------------

For each scheduled fragment, the source removes ``area_fraction × harvest_fraction`` from every
live cohort. The survivor remains in the original cohort. A bare cohort with the same species and
zero biomass/fuel/snag receives the removed fraction. Total fragment area is conserved.

Without compiled treatment definitions this is a clearcut-like bridge: every cohort of the
scheduled fragments is harvested and the new cohort is age zero.

Compiled treatments
-------------------

``ScheduleSource(treatments=...)`` carries the dataset's ``treatments`` and ``products`` tables
into the process path. With them:

- a cohort is **managed** when its track offers at least one compiled treatment; a cohort on a
  track with no treatments is the block's unmanaged part and stays unchanged;
- a harvest applies to a block only when every positive-area managed cohort of its fragments is
  operable for the treatment, which is the whole-block intersection the simulator and optimizer
  use; unmanaged cohorts are outside the test and do not veto;
- a managed cohort whose track does not offer the treatment vetoes the block, as does one whose
  own age is outside every compiled window of its track or whose eligible rows disagree;
- a refused block keeps its state, makes no product and records no treated area; the event
  reports the refused managed area and the reason;
- when every managed cohort qualifies, each takes the compiled target track and age of its own
  window, absolute or relative;
- the event carries one attribute per product label, holding what the treatment produces on the
  realized pre-treatment state: the cohort's area times the product curve at the cohort's age.

A fragment's current state is represented by its cohorts: its managed part is operable only when
every managed cohort with positive area is operable, and a cohort with zero area is not a
constituent. The rule is conservative after disturbance, where a fire can reset part of a
fragment's area to a young age.

The nonstandard ``strict`` policy treats the operable managed cohorts of a block and skips the
rest, and ``legacy`` applies the last compiled row of a key at any age. Neither is used for
scientific results.

Integration
-----------

``ProcessEnsembleConfig.management`` accepts a ``DecisionSource``. The ensemble runs it in the
treatment phase before salvage.

Limits
------

- No retention trees; the compiled ``retain`` column is not read.
- Harvested volume is reported per compiled product label, as the simulator reports it.
  The process path does not sum the labels into one account.
- Treatment age windows are honoured under the whole-block intersection; the nonstandard
  ``strict`` and ``legacy`` policies exist only for historical audit.
- Block-level schedule with an explicit fragment mapping.
- No optimizer coupling yet.
- The volume bridge remains provisional.

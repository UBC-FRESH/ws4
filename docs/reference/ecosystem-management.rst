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

- a harvest applies only to the cohorts whose track offers the treatment, as the simulator does
  with a fragment whose track does not offer it;
- the new cohort takes the compiled target track and the compiled age, absolute or relative;
- the event carries one attribute per product label, holding what the treatment produces on the
  realized pre-treatment state: the cohort's area times the product curve at the cohort's age.

The lookup follows the simulator: a treatment is keyed by ``(track_id, treatment)`` and the last
row for a key wins, so a treatment with several age windows resolves the way ``ws4 simulate``
resolves it. The optimizer honours the age windows separately.

Integration
-----------

``ProcessEnsembleConfig.management`` accepts a ``DecisionSource``. The ensemble runs it in the
treatment phase before salvage.

Limits
------

- No retention trees; the compiled ``retain`` column is not read.
- Harvested volume is reported per compiled product label, as the simulator reports it.
  The process path does not sum the labels into one account.
- The age windows of a treatment are not honoured; the last row for a key wins, as in
  ``ws4 simulate``.
- Block-level schedule with an explicit fragment mapping.
- No optimizer coupling yet.
- The volume bridge remains provisional.

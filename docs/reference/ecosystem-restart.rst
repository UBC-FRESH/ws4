Restart from a realized ecological state
========================================

Purpose
-------

``ws4.ecosystem.restart`` writes a compiled management dataset that carries a realized cohort
state, so a conventional estate optimization can start from the landscape a process run produced
instead of from the inventory the run started with.

The compiled dataset describes a fragment with one age and one track. A realized state carries
several cohorts per fragment, each with its own age, track, and area. The export splits a fragment
whose cohorts differ into one exported fragment per ``(track, age)`` group, so no area, age, or
track is lost. A fragment whose cohorts agree keeps its identifier.

Usage
-----

.. code-block:: python

   from pathlib import Path
   from ws4.ecosystem.restart import export_management_dataset

   report = export_management_dataset(evaluation.state, Path("estate"), Path("estate-restart"))

The written directory passes ``ws4 validate`` and loads with ``ProcessDataset.from_directory``. It
also carries ``state_export.json``, which records the fragment map and what the management schema
could not carry.

What survives and what does not
-------------------------------

=========================  ==========================================================
Field                      Fate
=========================  ==========================================================
``area_ha``                preserved exactly
``age``                    preserved exactly
``track_id``               preserved exactly
``block_id``, ``group``    preserved
``biomass_t_ha``           re-derived from the compiled curves at the exported age
``fuel_t_ha``              re-derived
``snag_t_ha``              not carried; the management schema has no snag column
species composition        re-derived from the track's species-proportion features
=========================  ==========================================================

An interrupted run and an uninterrupted run therefore agree on structure and disagree on
ecology. On the synthetic fixture, six years uninterrupted against three years, an export, a
re-import, and three more years:

- the ``(track, age)`` areas are identical: ``{(1, 66): 2.0, (2, 4): 3.0}`` in both runs;
- the live biomass is not: 150.82 t uninterrupted against 161.26 t restarted, because the restart
  re-derives biomass from the compiled curves at the exported age.

The decision calendar restarts with the state. A schedule is keyed by offset, so the remaining
entries have to be rebased onto the new clock before the next run.

Limits
------

- The restart is a structural handoff. It does not carry the ecological state variables, so it
  cannot reproduce an uninterrupted run's biomass, fuel, or snag trajectory.
- A fragment is split by ``(track, age)`` only. Cohorts that differ in species but share a track
  and age stay in one exported fragment, and their species composition is re-derived.
- Retention and the age windows of a treatment are not part of the state and are not exported.

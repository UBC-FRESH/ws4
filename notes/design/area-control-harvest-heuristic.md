# Area-control harvest heuristic

Status: normative initial-solution rule for full-model WS4 scenarios
Date: 2026-10-31

This is the required construction of a rational initial harvesting solution. It is not a
volume target and it is not “take the first candidate for every block.” The two are
different controls:

- **Area control** decides **which area to harvest in each period**, oldest-first inside a
  fixed period quota.
- **Volume targets** decide the objective penalty. A volume minimum must not be turned into
  an area-allocation rule. If the requested volume exceeds what the area quota can produce,
  report that tension instead of scheduling a first-period spike.

## Definitions

For each model and managed land base:

- `A` — managed harvestable area (the managed THLB), in hectares.
- `R` — rotation age, in years, defined as the age that maximizes mean annual increment
  (MAI) of the **area-weighted managed yield curve**. `R` is derived from this model's own
  curves; do not borrow it from c5, TSA23, TSA27, or a published AAC.
- `P` — accounting period width in years (normally 10).
- `Q` — area quota per period:

  ```text
  Q = A * P / R
  ```

  This is the regulated-forest area-control quota. It is an **area**, not a volume.

The corresponding long-run volume is only a diagnostic:

```text
V_expected = Q * MAI(R)          # volume per period, in the model's yield units
```

It is not automatically the target minimum, because the estate is not necessarily
regulated, the initial age-class distribution is irregular, and the target may include
species or stock constraints.

## Initial-solution construction

Build the initial schedule period by period:

1. Compute `A`, the area-weighted managed yield curve, `R`, and `Q` for this model.
2. Start with all blocks unscheduled.
3. For each period `p = 1 .. n_periods`, set the period window
   `[ (p-1)*P, p*P - 1 ]` in schedule offsets.
4. Select eligible blocks **oldest-first** (highest age; tie by block id) whose first
   treatment event can fall inside the period window.
5. Add each selected block to the schedule at a candidate event inside that window until
   the cumulative selected area reaches `Q`.
6. If fewer than `Q` hectares are eligible, do not move future quota into the current
   period and do not harvest under-age blocks. Carry the shortfall forward and record it.
7. If period 1 has no eligible area, select the oldest eligible block(s) so the even-flow
   reference period is primed; record the exception.
8. Prefer a multi-entry candidate chain when it keeps the block's first event inside the
   period and adds later eligible rotations. Do not choose a chain whose first event is
   outside the assigned period merely to increase volume.
9. Stop when all periods are constructed or no eligible area remains.

The seed is therefore **spread**, not a first-period liquidation. Every period should
carry a plausible area block before the optimizer starts.

## What is explicitly forbidden

- Assigning every block its earliest candidate (the `seed_oldest_first` liquidation
  pattern). That produces a period-1 spike and leaves later periods empty.
- Setting the area quota from a volume target, for example `Q = volume_target / MAI`,
  without checking the age-class and area feasibility.
- Harvesting a block before the rotation-age/eligibility rule.
- Using a single global “oldest first” list without a per-period area quota.
- Treating a published AAC as an area-control quota. AAC is an annual volume policy; the
  area-control seed uses the model's `A`, `R`, and `Q`.

## Worked example: c5

The existing c5 scenario is the reference implementation:

- managed THLB: **71,138 ha**
- area-weighted managed MAI maximum at rotation age **112 years**
- area quota: about **635 ha/year**, or **6,352 ha per 10-year period**
- seed: oldest-first within the per-period area quota, with the even-flow reference
  period set to period 1

The c5 target levels (2.0M conifer + 0.2M deciduous per period) are deliberately above
the maximum achievable harvest. They are a **pull**, not a claim that the area-control
quota can produce them. The c5 record explicitly notes that the volume target, stock
target, and ±5% flow target are in tension.

## Required diagnostics

Every generated area-control seed must report:

- `A`, `R`, `Q`, `P`, and `MAI(R)`;
- selected area and shortfall per period;
- harvested volume per period;
- oldest/youngest selected age per period;
- number of blocks with no candidate in the assigned period;
- whether period 1 was primed by an exception;
- the even-flow reference period.

If the diagnostic volume is far below the requested target minimum, the correct result is
“the target is above the area-control capacity,” not a different seed.

## TSA24 / TSA29

TSA24 and TSA29 must each compute `A`, `R`, and `Q` from their own compiled model. They
must not reuse c5/TSA23/TSA27 values. The existing `seed_oldest_first_tsa24.csv` and
`seed_oldest_first_tsa29.csv` are **diagnostic liquidation seeds**, not rational
area-control seeds; do not present them as the intended initial solution.

A volume minimum slightly above a published AAC is still a separate policy choice. It must
be checked against the area-control diagnostic before claiming feasibility.

## TSA24 worked example (2026-10-31)

Computed from the compiled TSA24 model:

- managed area `A`: **3,060,473 ha**
- area-weighted managed MAI maximum: **2.183 m3/ha/year**
- rotation age `R`: **100 years**
- area quota `Q = A*10/R`: **306,047 ha per 10-year period**
- expected area-control volume: **~66.8M m3/period**

A generated `seed_area_control_tsa24.csv` uses 306,049-306,093 ha in each of periods
1-10, selected oldest-first. Its exact objective is **542,718,427**, with period 1
harvest **71.7M m3** rather than the 334M liquidation spike. This is the current TSA24
initial solution; do not use the oldest-first liquidation seed.


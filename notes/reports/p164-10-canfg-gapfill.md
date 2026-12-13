# P164.10 CanFG gap-fill and fuel-type inventory audit

Phase identifier: P164
Task: P164.10
Status: complete
Parent issue: #977
Task issue: #1448
Date: 2026-12-13
Related: `notes/reports/p164-9-aoi-artifact-control.md`; WS4 issue #1453

## Operating rule for this task

Every action traces to a written instruction: the maintainer instruction in the session that asked
for the planning update and its implementation, issue #1448, or this note. A result may suggest a
next move; only a written plan or a maintainer instruction authorises it. The full rule is
`notes/working-rules.md`.

## Question

The mosaic's burnable mask is built from VRI attributes and excludes vegetated land whose
attributes are missing or map to a fuel type the mapping cannot burn. The recorded perimeters of
the largest events lie mostly on that excluded land, and the modelled size of a fire that burned it
is far below its recorded size. Does filling the excluded land from the national 250 m Canadian
Forest FBP fuel grid (CanFG) change what the model reproduces of the recorded fires?

## Source of the method

The Kamloops Fire Centre fuel-mapping work (`UBC-FRESH/kamloops-fbp-priority` and the workspace
that produced it) is a parallel implementation, not a WS4 deliverable. It found that
missing-attribute default branches drive its fuel-type map, and filled them from the same national
grid. This task carries that fix across; it does not copy that project's code.

## What was built

In the reproduction archive:

- `scripts/fetch_canfg.py` reads the published ZIP central directory over HTTP range requests and
  fetches only the raster members, because the server closes a connection after about 1.1 GB of the
  2.68 GB archive. It writes `manifests/canfg-provenance.json` with the URL, the archive size, the
  licence, the required citation, and the size and SHA-256 of every member.
- `scripts/build_canfg_gapfill.py` reprojects CanFG to the mosaic grid, fills the excluded cells
  where CanFG names a burnable fuel type, writes `aoi/v2/mosaic-canfg/` and
  `aoi/v2/mosaic-canfg-manifest.json`, and writes `aoi/v2/control/canfg-audit.json`.
- `scripts/build_replay_canfg.py` replays the same ignitions, dates, window, and rain rules on the
  gap-filled mosaic.
- `scripts/test_canfg_gapfill.py` compares the two replays.

The fetched raster matches an independent copy of the same product byte for byte
(SHA-256 `75e5b6bd852c2f241906edb35cae345399f18b2241cb1d30fdb972e80ee03cbc`).

## The fill

| Quantity | Cells | Hectares |
| --- | ---: | ---: |
| AOI | 5,104,461 | 31,902,881 |
| Burnable under the VRI mask | 2,754,852 | 17,217,825 |
| Burnable after the fill | 4,528,640 | 28,304,000 |
| Filled by CanFG | 1,773,788 | 11,086,175 |

The fill is 34.7 percent of the AOI. CanFG has no gap in the AOI, and it calls only 628,120 cells
(12.3 percent) non-fuel, water, or urban, so the two sources disagree about how much of this
landscape can burn: 54.0 percent of the AOI under the VRI mask against 88.7 percent under CanFG.

Filled cells by CanFG class:

| CanFG code | CanFG label | WS4 fuel type | Filled cells | Filled ha |
| ---: | --- | --- | ---: | ---: |
| 2 | C-2 | C2 | 476,492 | 2,978,075 |
| 13 | D-1/D-2 | D1 | 213,171 | 1,332,319 |
| 3 | C-3 | C3 | 197,801 | 1,236,256 |
| 11 | D-1 | D1 | 175,164 | 1,094,775 |
| 31 | O-1 | O1B | 139,735 | 873,344 |
| 665 | M-1/M-2 C65% | M2 | 134,864 | 842,900 |
| 7 | C-7 | C7 | 133,838 | 836,488 |
| 650 | M-1/M-2 C50% | M2 | 114,803 | 717,519 |
| 1 | C-1 | C1 | 94,114 | 588,213 |
| 635 | M-1/M-2 C35% | M1 | 67,731 | 423,319 |
| 425 | M-1 C25% | M1 | 23,507 | 146,919 |
| 4 | C-4 | C4 | 1,517 | 9,481 |
| 12 | D-2 | D1 | 645 | 4,031 |
| 5 | C-5 | C5 | 406 | 2,538 |

## Inventory agreement

On the 2,674,806 cells where the VRI mask and CanFG both name a burnable fuel, the two agree on the
WS4 fuel type for 738,216 cells, 27.6 percent. The largest disagreements are VRI C1 against CanFG
C2 (221,245 cells), VRI C1 against CanFG D1 (161,535), VRI C2 against CanFG C3 (157,456), and VRI
C2 against CanFG D1 (109,095). The audit records the fifteen largest pairs.

## Recorded perimeters before and after

| Perimeter set | Median burnable share before | After | Share below 0.25 before | After |
| --- | ---: | ---: | ---: | ---: |
| The 25 largest deduplicated perimeters in the AOI record | 0.834 | 0.985 | 0.20 | 0.00 |
| The 246 replayed fires with a perimeter | 0.815 | 1.000 | 0.24 | 0.04 |

The earlier P164.9 note reported a median burnable share of 19.6 percent for "the 25 largest
events" covering 4.28 million ha. That figure cannot be reproduced from a tracked artifact, and
this task re-derives the share on the largest deduplicated perimeters in `raw/events`, which total
1.32 million ha. The two sets are not the same, so the numbers are not comparable; the
before-and-after comparison here is internally consistent.

## Assumption recorded, and a defect found

The WS4 FBP O-1 rate of spread is multiplied by a crown-closure factor that is zero at zero crown
closure, and the national grid carries no crown closure. The gap-filled grass cells therefore use
the WS4 FBP default of 80 percent crown closure, with zero conifer, and the audit marks the
assumption. It affects 139,735 cells, 873,344 ha.

The same factor makes the growth engine raise `ZeroDivisionError` for an O-1 cell with zero crown
closure on sloped ground. That is a defect in `ws4/fire/growth.py`, not in this task, and it is
recorded with a reproduction in WS4 issue #1453. The archive works around it with the assumption
above; the engine is unchanged.

## Replay on the gap-filled mask

The same 341 matched ignitions, dates, window, and rain rules were replayed on the gap-filled
mosaic (`aoi/v2/replay/replay-canfg.json`, `aoi/v2/control/canfg-replay-comparison.json`). No fire
touched the window border in either replay, so neither sample is censored.

The fill places 86 more fires: 251 of 341 under the VRI mask, 337 of 341 after it. The comparison
below matches the two replays on fire number and year, which collapses seven duplicate keys, so its
counts are 250 and 330 rather than 251 and 337.

| Subset | Mask | n | Recorded median (ha) | Modelled median (ha) | Median ratio | Log-size correlation | At the floor |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All placed fires | VRI | 250 | 69.0 | 1,406.3 | 7.70 | 0.012 | 20.4% |
| All placed fires | CanFG | 330 | 88.6 | 6,940.6 | 19.20 | 0.227 | 13.6% |
| Placed only after the fill | CanFG | 80 | 302.7 | 11,062.5 | 11.05 | 0.360 | 7.5% |
| Perimeter burnable share below 0.25 | VRI | 59 | 61.9 | 125.0 | 0.96 | -0.113 | 23.7% |
| Perimeter burnable share below 0.25 | CanFG | 136 | 101.3 | 8,243.8 | 16.43 | 0.297 | 8.8% |
| Perimeter burnable share 0.25 to 0.6 | VRI | 31 | 386.7 | 143.8 | 0.37 | 0.043 | 35.5% |
| Perimeter burnable share 0.25 to 0.6 | CanFG | 33 | 435.8 | 3,556.3 | 6.47 | 0.152 | 24.2% |
| Perimeter burnable share 0.6 and above | VRI | 156 | 58.4 | 2,634.4 | 18.61 | 0.125 | 16.0% |
| Perimeter burnable share 0.6 and above | CanFG | 156 | 58.4 | 4,759.4 | 31.15 | 0.198 | 14.7% |

On the 250 fires both masks place, the median modelled size rises from 1,406.3 ha to 4,040.6 ha,
the two modelled sizes correlate at 0.805, and the gap-filled model is larger in 73.6 percent of the
fires.

## What the fill changes

It answers the question this task was opened with, and the answer is not the one the note's next
move expected.

- **The under-production on poorly represented fires is gone, and it is replaced by a much larger
  over-production.** For recorded perimeters with a burnable share below 0.25 the median modelled
  over recorded ratio moves from 0.96 to 16.43.
- **The fill adds ranking information the VRI mask did not have.** The correlation between modelled
  and recorded log size rises from 0.012 to 0.227 over all placed fires, and to 0.297 on the
  poorly represented subset. That is a real improvement in ordering and still far from a usable
  per-fire prediction.
- **The overall magnitude error gets worse.** The median ratio over all placed fires rises from 7.70
  to 19.20, and the largest modelled fire reaches 444,375 ha.

The burnable domain was therefore a real constraint on the modelled size of fires that burned
excluded land, and it was not the reason the replay carried no information about the record. With
the domain closed, the remaining error is dominated by what the pipeline does not represent:
containment, and the fuel structure of the land the national grid fills in.

## Limits

- The fill adds land that VRI classifies as non-vegetated. CanFG has no rock, alpine, or bare
  class, so it names a fuel type for 87.7 percent of the AOI against 54.0 percent under the VRI
  mask.
- Crown closure and conifer percentage for filled forest cells are the medians of the VRI cells
  with the same fuel type, and the grass cells use the assumed crown closure above.
- The crosswalk maps D-2 and D-1/D-2 to D1, because the WS4 FBP table has no D2.
- The published potential sample, the manuscript, and the retention model are unchanged.
- No sensitivity run was made with the grass cells excluded; the assumption is recorded, not
  tested.

## Next bounded move

The gap-fill closes the magnitude question for fires that burned excluded land and shows that the
remaining error is a containment and fuel-structure problem, not a domain problem. Two candidates
follow, and neither is started without a maintainer instruction:

- a sensitivity run that excludes the grass cells, to size the effect of the crown-closure
  assumption on the 139,735 cells it touches;
- the fuel-structure question the fill exposes, since 27.6 percent agreement between the two fuel
  typologies is a statement about the inputs, not about the fire model.

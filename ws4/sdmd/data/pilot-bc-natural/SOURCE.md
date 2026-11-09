# BC natural-origin SDMD evidence slice

Five natural-origin analysis units extracted from the public FAIB PSP compilation:

- `AU-CDFmm-TSA38-FDC` → `cdf-cwh-fdc-natural`
- `AU-CWHvm1-TSA46-SS` → `cdf-cwh-ss-natural`
- `AU-CWHvm1-TSA38-CW` → `cwh-cw-natural`
- `AU-CWHvm1-TSA48-HW` → `cwh-hw-natural`
- `AU-SBSdw1-TSA24-SW` → `sbs-sw-natural`

Source: Forest Analysis and Inventory Branch, *Forest Inventory Ground Plot Data*,
Open Government Licence - British Columbia. The PSP programme is natural-origin by
definition. This store is not planted-origin evidence.

Each AU carries its own diagram under `diagrams/<au_id>.json`; the top-level
`diagram.json` is only a fallback. The observed plot points are real PSP cluster
visits. Regimes are the shared provisional pilot design and are not calibrated to
each AU. No FVS trajectory is stored.

Builder: `scripts/build_sdmd_natural_evidence.py`.

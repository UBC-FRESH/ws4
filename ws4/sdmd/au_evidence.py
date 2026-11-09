"""Build natural-origin SDMD AU evidence slices from the public FAIB PSP compilation.

This is a reproducible selector, not a new inventory. It reads the public FAIB
compiled ground-plot tables, selects reviewed PSP clusters for a small named AU,
and writes the six SDMD tables plus a per-AU diagram mapping.

Run from the repository root:

    python scripts/build_sdmd_natural_evidence.py \
        --psp-dir /path/to/psp-public \
        --out-dir ws4/sdmd/data/pilot-bc-natural

The source PSP programme is explicitly natural-origin. Planted diagrams are not
populated by this script; they need eYSM or another planted-origin source.
"""

from __future__ import annotations

import argparse
import math
import shutil
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .diagram import load_diagram, place_point

ROOT = Path(__file__).resolve().parents[2]
DIAGRAM_ROOT = ROOT / "ws4" / "sdmd" / "data" / "sdmd"
PILOT_ROOT = ROOT / "ws4" / "sdmd" / "data" / "pilot-tsa23-idfdk3"
TARGET_PLOTS = 11
SOURCE_SPECIES = {"FDC": "FD"}


@dataclass(frozen=True)
class Spec:
    """One natural-origin AU selection.

    Attributes
    ----------
    au_id : str
        Analysis-unit label.
    region : str
        Coast or Interior.
    bec_zone : str
        BEC zone.
    bec_subzone : str
        BEC subzone.
    bec_variant : str
        BEC variant, or an empty string when the BEC has no variant.
    tsa : str
        Timber supply area number.
    species_group : str
        WS4 species group.
    diagram_id : str
        Atlas diagram attached to the AU.
    sites : tuple of str
        Source PSP site identifiers.
    sdi_max : float
        Reference maximum SDI used for relative density.
    """

    au_id: str
    region: str
    bec_zone: str
    bec_subzone: str
    bec_variant: str
    tsa: str
    species_group: str
    diagram_id: str
    sites: tuple[str, ...]
    sdi_max: float


SPECS: tuple[Spec, ...] = (
    Spec(
        "AU-CDFmm-TSA38-FDC",
        "Coast",
        "CDF",
        "mm",
        "",
        "38",
        "FDC",
        "cdf-cwh-fdc-natural",
        ("4002349", "4003071", "4003345", "4003344", "4002978", "4003086", "4003087"),
        1482.0,
    ),
    Spec(
        "AU-CWHvm1-TSA46-SS",
        "Coast",
        "CWH",
        "vm",
        "1",
        "46",
        "SS",
        "cdf-cwh-ss-natural",
        ("4028490", "4041417", "4041535", "4041599", "4041601"),
        1729.0,
    ),
    Spec(
        "AU-CWHvm1-TSA38-CW",
        "Coast",
        "CWH",
        "vm",
        "1",
        "38",
        "CW",
        "cwh-cw-natural",
        ("4002443", "4002444", "4002445", "4002446", "4002448", "4002506"),
        1482.0,
    ),
    Spec(
        "AU-CWHvm1-TSA48-HW",
        "Coast",
        "CWH",
        "vm",
        "1",
        "48",
        "HW",
        "cwh-hw-natural",
        ("4000730", "4001714", "4001716", "4001715", "4001713", "4000556"),
        1482.0,
    ),
    Spec(
        "AU-SBSdw1-TSA24-SW",
        "Interior",
        "SBS",
        "dw",
        "1",
        "24",
        "SW",
        "sbs-sw-natural",
        ("4038534", "4038535", "4038536", "4031206", "4031207", "4031208", "4031209"),
        1729.0,
    ),
)


def _read_psp(psp_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load the public PSP tables needed for selection and extraction."""
    header = pd.read_csv(
        psp_dir / "faib_header.csv",
        usecols=[
            "SITE_IDENTIFIER",
            "TSA",
            "BEC_ZONE",
            "BEC_SBZ",
            "BEC_VAR",
            "Longitude",
            "Latitude",
        ],
        dtype={"SITE_IDENTIFIER": str},
    )
    species = pd.read_csv(
        psp_dir / "faib_compiled_spcsmries.csv",
        usecols=[
            "SITE_IDENTIFIER",
            "CLSTR_ID",
            "VISIT_NUMBER",
            "UTIL",
            "SPECIES",
            "BA_HA_LIV",
            "STEMS_HA_LIV",
            "VHA_WSV_LIV",
        ],
        dtype={"SITE_IDENTIFIER": str},
    )
    species = species[species["UTIL"].eq(2)].copy()
    siteage = pd.read_csv(
        psp_dir / "faib_compiled_spcsmries_siteage.csv",
        usecols=[
            "SITE_IDENTIFIER",
            "CLSTR_ID",
            "VISIT_NUMBER",
            "SPECIES",
            "AGE_TOT1",
            "HTOP1",
            "SI1",
        ],
        dtype={"SITE_IDENTIFIER": str},
    )
    visit = pd.read_csv(
        psp_dir / "faib_sample_byvisit.csv",
        usecols=["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "MEAS_YR"],
        dtype={"SITE_IDENTIFIER": str},
    )
    return header, species, siteage, visit


def _cluster_table(
    header: pd.DataFrame,
    species: pd.DataFrame,
    siteage: pd.DataFrame,
    visit: pd.DataFrame,
) -> pd.DataFrame:
    """Build one row per cluster visit with dominant species and stand totals."""
    groups = species.groupby(
        ["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "SPECIES"], as_index=False
    ).agg(
        tph=("STEMS_HA_LIV", "sum"),
        ba_m2_ha=("BA_HA_LIV", "sum"),
        volume_m3_ha=("VHA_WSV_LIV", "sum"),
    )
    totals = groups.groupby(["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER"], as_index=False).agg(
        tph=("tph", "sum"),
        ba_m2_ha=("ba_m2_ha", "sum"),
        volume_m3_ha=("volume_m3_ha", "sum"),
    )
    dominant_idx = groups.groupby(["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER"])[
        "ba_m2_ha"
    ].idxmax()
    dominant = groups.loc[
        dominant_idx, ["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "SPECIES"]
    ].rename(columns={"SPECIES": "dominant_species"})
    clusters = totals.merge(
        dominant, on=["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER"], how="left"
    )
    clusters = clusters.merge(header, on="SITE_IDENTIFIER", how="left")
    clusters = clusters.merge(visit, on=["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER"], how="left")
    clusters = clusters.merge(
        siteage,
        left_on=["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "dominant_species"],
        right_on=["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "SPECIES"],
        how="left",
    )
    clusters["MEAS_YR"] = pd.to_numeric(clusters["MEAS_YR"], errors="coerce")
    clusters = clusters.sort_values(["CLSTR_ID", "MEAS_YR", "VISIT_NUMBER"]).drop_duplicates(
        "CLSTR_ID", keep="last"
    )
    clusters = clusters[
        clusters["AGE_TOT1"].notna() & clusters["HTOP1"].notna() & clusters["SI1"].notna()
    ].copy()
    return clusters


def _select_clusters(clusters: pd.DataFrame, spec: Spec) -> pd.DataFrame:
    """Select a bounded, age-spread set of clusters from the specified sites."""
    candidates = clusters[
        clusters["SITE_IDENTIFIER"].isin(spec.sites)
        & clusters["BEC_ZONE"].eq(spec.bec_zone)
        & clusters["BEC_SBZ"].eq(spec.bec_subzone)
        & clusters["dominant_species"].eq(
            SOURCE_SPECIES.get(spec.species_group, spec.species_group)
        )
    ].copy()
    if spec.bec_variant:
        candidates = candidates[candidates["BEC_VAR"].eq(float(spec.bec_variant))]
    candidates = candidates.sort_values(["AGE_TOT1", "CLSTR_ID"]).reset_index(drop=True)
    if len(candidates) < TARGET_PLOTS:
        raise RuntimeError(
            f"{spec.au_id}: only {len(candidates)} eligible clusters; need {TARGET_PLOTS}"
        )
    if len(candidates) == TARGET_PLOTS:
        return candidates
    # Keep the youngest and oldest ends, then take evenly spaced interior ages.
    positions = [round(i * (len(candidates) - 1) / (TARGET_PLOTS - 1)) for i in range(TARGET_PLOTS)]
    return candidates.iloc[sorted(set(positions))].head(TARGET_PLOTS).copy()


def _float(value: object) -> float:
    """Coerce a pandas scalar to a float."""
    return float(str(value))


def _int(value: object) -> int:
    """Coerce a pandas scalar to an integer."""
    return int(float(str(value)))


def _plot_header(psp_dir: Path, cluster_ids: set[str]) -> pd.DataFrame:
    """Return averaged plot-header attributes for each selected cluster."""
    plot = pd.read_csv(
        psp_dir / "faib_plot_header.csv",
        usecols=[
            "SITE_IDENTIFIER",
            "CLSTR_ID",
            "PLOT_AREA_MAIN",
            "PLOT_SLOPE",
            "PLOT_ASPECT",
            "PLOT_ELEVATION",
        ],
        dtype={"SITE_IDENTIFIER": str},
    )
    plot = plot[plot["CLSTR_ID"].isin(cluster_ids)]
    return plot.groupby("CLSTR_ID", as_index=False).agg(
        plot_area_ha=("PLOT_AREA_MAIN", "sum"),
        slope=("PLOT_SLOPE", "mean"),
        aspect=("PLOT_ASPECT", "mean"),
        elevation=("PLOT_ELEVATION", "mean"),
    )


def _write_store(
    psp_dir: Path,
    tree_detail: Path,
    out_dir: Path,
    clusters: pd.DataFrame,
    spec: Spec,
) -> None:
    """Write one AU's six tables and its diagram mapping."""
    au_dir = out_dir / spec.au_id
    au_dir.mkdir(parents=True, exist_ok=True)
    selected = _select_clusters(clusters, spec)
    cluster_ids = set(selected["CLSTR_ID"].astype(str))
    headers = _plot_header(psp_dir, cluster_ids)

    frame = selected.merge(headers, on="CLSTR_ID", how="left")
    frame[["slope", "aspect"]] = frame[["slope", "aspect"]].fillna(0.0)
    frame["au_id"] = spec.au_id
    frame["plot_id"] = frame["CLSTR_ID"].astype(str)
    frame["visit_year"] = frame["MEAS_YR"].fillna(0).astype(int)
    frame["stand_age"] = frame["AGE_TOT1"].astype(int)
    frame["tsa"] = spec.tsa
    frame["bec_zone"] = spec.bec_zone
    frame["bec_subzone"] = spec.bec_subzone
    frame["bec_variant"] = spec.bec_variant
    frame["sources"] = "psp"
    frame["review_status"] = "reviewed"
    frame["qmd_cm"] = (40000.0 * frame["ba_m2_ha"] / (math.pi * frame["tph"].clip(lower=1))).pow(
        0.5
    )
    frame["mean_tree_volume_m3"] = frame["volume_m3_ha"] / frame["tph"].clip(lower=1)

    plots = frame[
        [
            "plot_id",
            "bec_zone",
            "bec_subzone",
            "bec_variant",
            "tsa",
            "au_id",
            "visit_year",
            "stand_age",
            "SI1",
            "slope",
            "aspect",
            "elevation",
            "plot_area_ha",
            "sources",
            "review_status",
        ]
    ].rename(columns={"SI1": "site_index"})
    plots.insert(1, "region", spec.region)

    stands = frame[
        [
            "plot_id",
            "visit_year",
            "stand_age",
            "tph",
            "ba_m2_ha",
            "qmd_cm",
            "HTOP1",
            "HTOP1",
            "volume_m3_ha",
            "review_status",
        ]
    ].copy()
    stands.columns = [
        "plot_id",
        "visit_year",
        "age",
        "tph",
        "ba_m2_ha",
        "qmd_cm",
        "top_height_m",
        "mean_height_m",
        "volume_m3_ha",
        "review_status",
    ]
    stands["crown_cover_pct"] = ""
    stands["source"] = "psp"

    diagram = load_diagram(DIAGRAM_ROOT / f"{spec.diagram_id}.json")
    points = []
    for row in frame.itertuples(index=False):
        placement = place_point(diagram, _float(row.tph), _float(row.mean_tree_volume_m3))
        sdi = _float(row.tph) * (_float(row.qmd_cm) / 25.4) ** 1.605
        points.append(
            {
                "sdmd_id": f"PSP-{row.plot_id}",
                "au_id": spec.au_id,
                "region": spec.region,
                "species_group": spec.species_group,
                "site_index": _float(row.SI1),
                "age": _int(row.AGE_TOT1),
                "top_height_m": _float(row.HTOP1),
                "qmd_cm": _float(row.qmd_cm),
                "tph": _float(row.tph),
                "ba_m2_ha": _float(row.ba_m2_ha),
                "mean_tree_volume_m3": _float(row.mean_tree_volume_m3),
                "rd": sdi / spec.sdi_max,
                "sdi": sdi,
                "sdi_max": spec.sdi_max,
                "zone": placement.zone,
                "source": "psp",
                "review_status": "reviewed",
            }
        )

    # Regimes and constraints are the shared pilot design, with AU-specific IDs.
    prefixes = {
        "untreated": "UNTREATED",
        "clearcut": "CLEARCUT",
        "ct60": "CT60",
        "fuel50": "FUEL50",
        "shelterwood40": "SHELTERWOOD40",
        "vr20": "VR20",
        "selection80": "SELECTION80",
    }
    regime_rows = []
    constraint_rows = []
    template = pd.read_csv(PILOT_ROOT / "regimes.csv", dtype=str).fillna("")
    template_constraints = pd.read_csv(PILOT_ROOT / "au_constraints.csv", dtype=str).fillna("")
    for row in template.itertuples(index=False):
        suffix = prefixes.get(str(row.name), str(row.name).upper())
        regime_id = f"REG-{spec.species_group}-{suffix}"
        regime_rows.append(
            {
                "regime_id": regime_id,
                "au_id": spec.au_id,
                "name": row.name,
                "entry_age": row.entry_age,
                "entry_type": row.entry_type,
                "residual_ba_m2_ha": row.residual_ba_m2_ha,
                "removal_fraction": row.removal_fraction,
                "cycle_length": row.cycle_length,
                "repeat_count": row.repeat_count,
                "post_treatment_track": row.post_treatment_track,
                "eligibility_expr": row.eligibility_expr,
                "operability_expr": row.operability_expr,
                "constraint_ids": row.constraint_ids,
                "review_status": "provisional",
            }
        )
    for row in template_constraints.itertuples(index=False):
        # The template regime IDs encode the treatment in the final token.
        source_regime = str(row.regime_id)
        treatment = next(
            (key for key in prefixes if key.lower() in source_regime.lower()), "untreated"
        )
        regime_id = f"REG-{spec.species_group}-{prefixes[treatment]}"
        constraint_rows.append(
            {
                "au_id": spec.au_id,
                "regime_id": regime_id,
                "allowed": row.allowed,
                "min_entry_age": row.min_entry_age,
                "max_entry_age": row.max_entry_age,
                "max_entries": row.max_entries,
                "min_interval_years": row.min_interval_years,
                "max_removal_fraction": row.max_removal_fraction,
                "required_sdmd_zone": row.required_sdmd_zone,
                "source": f"regime library; {spec.au_id} public PSP evidence slice",
                "review_status": "provisional",
            }
        )

    # Tree list for the selected plots.
    trees = pd.read_csv(
        tree_detail,
        usecols=[
            "SITE_IDENTIFIER",
            "CLSTR_ID",
            "VISIT_NUMBER",
            "PLOT",
            "TREE_NO",
            "SPECIES",
            "DBH",
            "HEIGHT",
            "LV_D",
            "HT_BRCH",
            "PHF_TREE",
        ],
        dtype={"SITE_IDENTIFIER": str},
        chunksize=500_000,
    )
    tree_parts = []
    for chunk in trees:
        chunk = chunk[
            chunk["CLSTR_ID"].astype(str).isin(cluster_ids)
            & chunk["LV_D"].eq("L")
            & chunk["DBH"].gt(0)
            & chunk["PHF_TREE"].notna()
        ].copy()
        if chunk.empty:
            continue
        height = chunk["HEIGHT"].where(chunk["HEIGHT"].gt(0), 0.0)
        branch = chunk["HT_BRCH"].where(chunk["HT_BRCH"].gt(0), height * 0.6)
        crown = ((height - branch) / height.where(height > 0, 1.0)).clip(0.0, 0.89)
        chunk["plot_id"] = chunk["CLSTR_ID"].astype(str)
        chunk["tree_id"] = (
            chunk["PLOT"].fillna(1).astype(int).astype(str)
            + "-"
            + chunk["TREE_NO"].fillna(0).astype(int).astype(str)
        )
        chunk["species"] = chunk["SPECIES"].astype(str)
        chunk["dbh_cm"] = chunk["DBH"].astype(float)
        chunk["height_m"] = height.astype(float)
        chunk["crown_ratio"] = crown.astype(float)
        chunk["tph"] = chunk["PHF_TREE"].astype(float)
        chunk["live"] = True
        chunk["damage"] = ""
        chunk["source"] = "psp"
        tree_parts.append(
            chunk[
                [
                    "plot_id",
                    "tree_id",
                    "species",
                    "dbh_cm",
                    "height_m",
                    "crown_ratio",
                    "tph",
                    "live",
                    "damage",
                    "source",
                ]
            ]
        )
    tree_frame = (
        pd.concat(tree_parts, ignore_index=True)
        if tree_parts
        else pd.DataFrame(
            columns=[
                "plot_id",
                "tree_id",
                "species",
                "dbh_cm",
                "height_m",
                "crown_ratio",
                "tph",
                "live",
                "damage",
                "source",
            ]
        )
    )

    plots.to_csv(au_dir / "plots.csv", index=False)
    stands.to_csv(au_dir / "stands.csv", index=False)
    pd.DataFrame(points).to_csv(au_dir / "sdmd_points.csv", index=False)
    pd.DataFrame(regime_rows).to_csv(au_dir / "regimes.csv", index=False)
    pd.DataFrame(constraint_rows).to_csv(au_dir / "au_constraints.csv", index=False)
    tree_frame.to_csv(au_dir / "trees.csv", index=False)
    shutil.copy(DIAGRAM_ROOT / f"{spec.diagram_id}.json", au_dir / "diagram.json")

    (au_dir / "SOURCE.md").write_text(
        f"""# {spec.au_id}

Natural-origin public PSP evidence slice for `{spec.diagram_id}`.

- Region: {spec.region}
- BEC: {spec.bec_zone}{spec.bec_subzone}{spec.bec_variant}
- TSA: {spec.tsa}
- Species group: {spec.species_group}
- Selected sites: {", ".join(spec.sites)}
- Selected clusters: {len(frame)}
- Source: FAIB Forest Inventory Ground Plot Data, Open Government Licence - British Columbia.
- The PSP programme is natural-origin by definition. This is not a planted-origin slice.
- Plots, stands, and SDMD points are derived at the 2 cm live-species utilization limit.
- Regimes are the shared provisional pilot design; they are not calibrated to this AU.
- No FVS trajectory is stored for this AU. The observed points are the evidence.
""",
        encoding="utf-8",
    )


def main() -> None:
    """Build the five natural-origin AU evidence slices."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--psp-dir", type=Path, required=True)
    parser.add_argument("--tree-detail", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    header, species, siteage, visit = _read_psp(args.psp_dir)
    clusters = _cluster_table(header, species, siteage, visit)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    tree_detail = args.tree_detail or args.psp_dir / "faib_tree_detail.csv"
    for spec in SPECS:
        _write_store(args.psp_dir, tree_detail, args.out_dir, clusters, spec)
        print(f"wrote {spec.au_id}")


if __name__ == "__main__":
    main()

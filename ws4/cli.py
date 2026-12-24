"""Command-line interface for WS4: build, simulate, optimize, and validate."""

from __future__ import annotations

import json
import math
import shlex
import shutil
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd
import typer
from rich import print
from rich.table import Table

if TYPE_CHECKING:
    from .opt.model2_index import CandidateIndex

from .build.compiler import build_canonical_dataset
from .build.legacy import ingest_legacy_matrix
from .carbon import (
    CarbonEngineError,
    GcbmResultsError,
    block_areas_from_dataset,
    build_sit_tables,
    build_sit_tables_from_tables,
    compare_gcbm_to_carbon,
    fertilization_accounts,
    generate_carbon_curves,
    load_carbon_package,
    load_fertilization_config,
    load_hwp_config,
    merge_carbon_accounts,
    read_dataset_tables,
    read_gcbm_results,
    read_schedule,
    run_libcbm,
    with_fertilization_curves,
    with_fertilization_disturbances,
    with_fertilization_recovery,
    write_carbon_run,
    write_gcbm_results,
    write_sit_tables,
)
from .dhi import (
    DhiError,
    read_dhi_account,
    sample_dhi_raster,
    write_dhi_ingest,
)
from .disturbance import (
    DisturbanceError,
    events_for_block,
    load_disturbance_events,
    summarize_disturbance_events,
)
from .ecosystem import (
    EcosystemPackageError,
    EventError,
    EventLog,
    FireConfig,
    FireError,
    FwiScenarioError,
    ManagementError,
    ProcessDataset,
    ProcessDatasetError,
    RegenerationConfig,
    behaviour_from_scenario,
    load_ecosystem_package,
    load_fwi_scenarios,
    load_schedule,
    validate_ecosystem_package,
)
from .fire.regime import fire_regime_diagnostics, fire_regime_parameters
from .fire.risk import summarize_event_log
from .forest_condition import build_report_from_accounts
from .forest_condition import write_report as write_condition_report
from .io.hydrology import (
    HYDROLOGY_READINESS_POLICIES,
    FemicHydrologyError,
    assess_femic_hydrology_readiness,
    bundle_pin,
    enforce_hydrology_readiness,
    load_femic_hydrology_bundle,
    load_hydrology_crosswalk,
    load_hydrology_mapping,
    load_registered_femic_hydrology_bundle,
    map_femic_hydrology_to_dataset,
    register_femic_hydrology_bundle,
    screen_schedule_flood_risk,
    validate_femic_hydrology_bundle,
    validate_registered_femic_hydrology,
    write_hydrology_mapping,
    write_hydrology_screen,
)
from .io.hydrology_exposure import (
    HydrologyExposureError,
    load_hydrology_exposure,
)
from .io.hydrology_preflight import (
    DEFAULT_HYDROLOGY_PREFLIGHT_POLICY,
    build_hydrology_preflight,
)
from .io.lidar import (
    FemicLidarError,
    integrate_lidar_mapping_into_dataset,
    load_registered_femic_lidar_bundle,
    map_femic_canopy_to_fragments,
    map_femic_lidar_to_fragments,
    read_registered_femic_lidar,
    register_femic_lidar_bundle,
    validate_registered_femic_lidar,
    write_canopy_mapping,
    write_lidar_mapping,
)
from .model.schema import validate_dataset
from .opt.calibrate import calibrate as run_calibration
from .opt.calibrate import write_targets
from .opt.engine import OptimizeConfig, Optimizer, load_schedule_csv
from .opt.exact import solve_option_model, write_exact_result
from .opt.objective import load_targets
from .opt.process_search import ProcessSearchCandidate
from .opt.repro import dataset_quality
from .opt.schedule_grammar import schedule_id
from .opt.watch import run_watch
from .patch.accounts import load_patch_accounts
from .patch.edge import load_edge_elements
from .prices import PriceTableError, load_price_table, write_price_report
from .recovery import (
    RecoveryError,
    sample_recovery_raster,
    sample_recovery_rasterized,
    summarize_recovery_status,
    write_recovery_status,
)
from .report import write_report
from .resilience import ResilienceError, compare_resilience_runs
from .roads.accounts import load_route_config
from .sim.engine import Simulator
from .species import (
    SpeciesError,
    build_species_fractions,
    compare_leading_species,
    read_class_map,
    read_species_composition,
    sample_species_raster,
    summarize_comparison,
    summarize_species_fractions,
    write_species_composition,
    write_species_fractions,
)
from .storyboard import build_storyboard
from .structure_habitat import (
    StructureHabitatError,
    compare_to_dhi,
    compute_structure_habitat,
    diagnose_femic_canopy_structure,
    diagnose_metrics,
    make_source,
    read_structure_habitat,
    write_structure_habitat,
)

app = typer.Typer(help="WS4 — Wood Supply Simulation System (Spatially explicit)")


@app.command()
def build(
    xml: Path = typer.Option(..., "--xml", exists=True, help="Forest-model XML recipe"),
    fragments: Path = typer.Option(
        ..., "--fragments", exists=True, help="Fragment inventory (CSV or Parquet)"
    ),
    out: Path = typer.Option(..., "--out", help="Output directory for canonical dataset"),
    lidar_bundle: Path | None = typer.Option(
        None,
        "--lidar-bundle",
        exists=True,
        file_okay=False,
        help="Optional FEMIC LidarBC bundle to register in the dataset",
    ),
    lidar_bundle_id: str | None = typer.Option(
        None, "--lidar-bundle-id", help="Expected FEMIC bundle id"
    ),
    lidar_bundle_version: str | None = typer.Option(
        None, "--lidar-bundle-version", help="Expected FEMIC bundle version"
    ),
) -> None:
    """Compile a canonical dataset from an XML recipe and a *fragments* shapefile.

    Notes
    -----
      • Launch control files are not required here (they are used to *launch*,
        not *build*).
      • Block geometry is not required to build (it is a runtime view).
    """
    out = build_canonical_dataset(xml_path=xml, fragments_path=fragments, out_dir=out)
    if lidar_bundle is not None:
        try:
            registration = register_femic_lidar_bundle(
                out,
                lidar_bundle,
                expected_bundle_id=lidar_bundle_id,
                expected_bundle_version=lidar_bundle_version,
            )
        except FemicLidarError as error:
            raise typer.BadParameter(str(error)) from error
        print(f"[bold green]Registered LidarBC bundle[/] → {registration['bundle_id']}")
    print(f"[bold green]Built dataset[/] → {out}")


@app.command()
def simulate(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    schedule: Path = typer.Option(..., exists=True, help="CSV: block_id,treatment,offset"),
    years: int = typer.Option(200, help="Simulation horizon in years"),
    out: Path = typer.Option(..., help="Output directory"),
    topology: Path = typer.Option(None, exists=True, help="Block topology for spatial metrics"),
    patch_accounts: Path = typer.Option(
        None, "--patch-accounts", exists=True, help="Patch size-distribution accounts (YAML)"
    ),
    patch_membership: bool = typer.Option(
        False, "--patch-membership", help="Write patch_membership.csv"
    ),
    route_config: Path = typer.Option(
        None, "--route-config", exists=True, help="Optional route model and route accounts (YAML)"
    ),
    flood_screen_config: Path | None = typer.Option(
        None,
        "--flood-screen-config",
        exists=True,
        dir_okay=False,
        help="Optional flood-screen config (hydrology response accounts)",
    ),
    edge_elements: Path = typer.Option(
        None, "--edge-elements", exists=True, help="Optional edge contrast elements (CSV)"
    ),
    core_buffer_m: float = typer.Option(
        None, "--core-buffer-m", help="Core-area buffer, in metres"
    ),
    min_core_area_ha: float = typer.Option(
        None, "--min-core-area-ha", help="Minimum core area, in hectares"
    ),
    dhi_values: Path | None = typer.Option(
        None,
        "--dhi-values",
        exists=True,
        help="Optional DHI block values CSV from 'ws4 dhi ingest'.",
    ),
    dhi_metadata: Path | None = typer.Option(
        None,
        "--dhi-metadata",
        exists=True,
        help="DHI source metadata JSON paired with --dhi-values.",
    ),
    structure_values: Path | None = typer.Option(
        None,
        "--structure-values",
        exists=True,
        help="Structure habitat stand table from 'ws4 shi ingest'.",
    ),
    structure_metadata: Path | None = typer.Option(
        None,
        "--structure-metadata",
        exists=True,
        help="Structure habitat metadata JSON paired with --structure-values.",
    ),
    resilience: bool = typer.Option(
        False,
        "--resilience",
        help="Compute connectivity, age-class, and fragmentation accounts (requires --topology).",
    ),
    treatment_eligibility: str = typer.Option(
        "block",
        "--treatment-eligibility",
        help=(
            "block (default): whole-block intersection over the managed part, every managed "
            "constituent fragment must be operable; unmanaged fragments stay unchanged; strict: "
            "treat eligible managed fragments and skip the rest (nonstandard); legacy: apply "
            "the last compiled row at any age (nonstandard)."
        ),
    ),
    treatment_report: Path = typer.Option(
        None,
        "--treatment-report",
        help="Write the per-block treatment eligibility report to this CSV.",
    ),
    final_state: Path = typer.Option(
        None,
        "--final-state",
        help="Write each fragment's final track and age to this CSV.",
    ),
) -> None:
    """Simulate a schedule over a compiled dataset and write a run directory."""
    if (dhi_values is None) != (dhi_metadata is None):
        raise typer.BadParameter("--dhi-values and --dhi-metadata must be supplied together")
    if (structure_values is None) != (structure_metadata is None):
        raise typer.BadParameter(
            "--structure-values and --structure-metadata must be supplied together"
        )
    if resilience and topology is None:
        raise typer.BadParameter("--resilience requires --topology")
    try:
        dhi_account = (
            read_dhi_account(dhi_values, dhi_metadata)
            if dhi_values is not None and dhi_metadata is not None
            else None
        )
        structure_account = (
            read_structure_habitat(structure_values, structure_metadata)
            if structure_values is not None and structure_metadata is not None
            else None
        )
    except (DhiError, StructureHabitatError) as error:
        raise typer.BadParameter(str(error)) from error
    sim = Simulator.from_dataset(dataset, treatment_eligibility=treatment_eligibility)
    elements = load_edge_elements(edge_elements) if edge_elements is not None else ()
    config = load_route_config(route_config) if route_config is not None else None
    sim.run(
        schedule_csv=schedule,
        years=years,
        out_dir=out,
        topology_csv=topology,
        patch_accounts=load_patch_accounts(patch_accounts) if patch_accounts is not None else (),
        patch_membership=patch_membership,
        route_model=config.model if config is not None else None,
        route_accounts=config.route_accounts if config is not None else (),
        duplicate_accounts=config.duplicate_accounts if config is not None else (),
        product_allocations=config.product_allocations if config is not None else (),
        period_width=config.period_width if config is not None else 1,
        maintenance=config.maintenance if config is not None else None,
        edge_elements=elements,
        core_buffer_m=core_buffer_m,
        min_core_area_ha=min_core_area_ha,
        dhi_account=dhi_account,
        structure_habitat_account=structure_account,
        resilience=resilience,
        treatment_report=treatment_report,
        final_state=final_state,
    )
    print(f"[bold green]Simulation complete[/] → {out}")


@app.command()
def carbon(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    package: Path = typer.Option(..., exists=True, help="FEMIC carbon package directory"),
    schedule: Path = typer.Option(..., exists=True, help="CSV: block_id,treatment,offset"),
    out: Path = typer.Option(..., help="Output directory for the carbon run"),
    years: int | None = typer.Option(
        None, help="Annual timesteps; defaults to the latest schedule offset plus one"
    ),
    audit_sit: bool = typer.Option(
        False, "--audit-sit", help="Write the generated SIT tables under carbon_sit/"
    ),
    allow_defaults_mismatch: bool = typer.Option(
        False,
        "--allow-defaults-mismatch",
        help="Allow a package/cbm_defaults mismatch for an explicit comparison",
    ),
    density: bool = typer.Option(
        False, "--density", help="Write tC/ha instead of tC in the pool and flux tables"
    ),
    fertilization_config: Path | None = typer.Option(
        None,
        "--fertilization-config",
        exists=True,
        help="Fertilization YAML; enables f1/f2/f3 curves, growth, and emissions accounts",
    ),
    hwp_config: Path | None = typer.Option(
        None,
        "--hwp-config",
        exists=True,
        help="HWP lifecycle YAML; adds product, EOL, displacement, and system accounts",
    ),
    merge_into: Path | None = typer.Option(
        None,
        "--merge-into",
        exists=True,
        help="Optional simulation run directory to receive the carbon accounts",
    ),
) -> None:
    """Run libcbm for a compiled dataset, a carbon package, and a schedule."""
    schedule_frame = read_schedule(schedule)
    latest_offset = int(schedule_frame["offset"].max()) if not schedule_frame.empty else -1
    n_steps = int(years) if years is not None else latest_offset + 1
    if n_steps <= latest_offset:
        print("[red]--years must run past the latest scheduled offset[/red]")
        raise typer.Exit(code=1)
    fertilization = None
    try:
        hwp = load_hwp_config(hwp_config) if hwp_config is not None else None
        loaded = load_carbon_package(package)
        run_fertilization = None
        simulation_schedule = schedule_frame
        if fertilization_config is not None:
            fertilization = load_fertilization_config(fertilization_config)
            if fertilization.uses_curves:
                fragments, tracks, treatments = read_dataset_tables(dataset)
                loaded, tracks, treatments = with_fertilization_curves(
                    loaded,
                    tracks,
                    treatments,
                    fertilization,
                )
                simulation_schedule = with_fertilization_recovery(
                    schedule_frame,
                    fragments,
                    tracks,
                    fertilization,
                )
                tables = build_sit_tables_from_tables(
                    loaded,
                    fragments,
                    tracks,
                    treatments,
                    simulation_schedule,
                )
            else:
                loaded = with_fertilization_disturbances(loaded, fertilization)
                run_fertilization = fertilization
                tables = build_sit_tables(loaded, dataset, schedule_frame)
        else:
            tables = build_sit_tables(loaded, dataset, schedule_frame)
        if years is None and not simulation_schedule.empty:
            n_steps = max(n_steps, int(simulation_schedule["offset"].max()) + 1)
        if audit_sit:
            write_sit_tables(tables, out / "carbon_sit")
        run = run_libcbm(
            loaded,
            tables,
            n_steps=n_steps,
            density=density,
            allow_defaults_mismatch=allow_defaults_mismatch,
            fertilization=run_fertilization,
        )
        extra_accounts = None
        extra_manifest = None
        if fertilization is not None:
            extra_accounts = fertilization_accounts(
                schedule_frame,
                block_areas_from_dataset(dataset),
                fertilization,
            )
            extra_manifest = fertilization.manifest()
            if not extra_accounts.empty:
                extra_manifest["total_area_ha"] = float(
                    extra_accounts.loc[
                        extra_accounts["account"] == "fertilization.area_ha", "value"
                    ].sum()
                )
                extra_manifest["total_co2e_t"] = float(
                    extra_accounts.loc[
                        extra_accounts["account"] == "fertilization.co2e_t", "value"
                    ].sum()
                )
        result = write_carbon_run(
            run,
            out,
            package=loaded,
            dataset_dir=dataset,
            schedule=schedule_frame,
            n_steps=n_steps,
            density=density,
            hwp=hwp,
            extra_accounts=extra_accounts,
            extra_manifest=extra_manifest,
        )
    except CarbonEngineError as exc:
        print(f"[red]Carbon run failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc
    except ValueError as exc:
        print(f"[red]Carbon run failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc
    if merge_into is not None:
        try:
            merge_carbon_accounts(
                merge_into,
                result.accounts_path,
                carbon_manifest=result.manifest_path,
            )
        except CarbonEngineError as exc:
            print(f"[red]Carbon account merge failed:[/red] {exc}")
            raise typer.Exit(code=1) from exc
        print(f"[green]Carbon accounts merged[/green] → {merge_into}")

    print(f"[bold green]Carbon run complete[/] → {out}")
    print(
        f"timesteps={result.n_steps} ecosystem_start_tc={result.ecosystem_start_tc:.1f} "
        f"ecosystem_end_tc={result.ecosystem_end_tc:.1f}"
    )
    print(f"pools: {result.pools_path}")
    print(f"flux: {result.flux_path}")
    print(f"accounts: {result.accounts_path}")
    print(f"manifest: {result.manifest_path}")


@app.command("carbon-removal")
def carbon_removal(
    dataset: Path = typer.Option(..., exists=True, file_okay=False, help="Compiled dataset"),
    package: Path = typer.Option(..., exists=True, help="FEMIC carbon package"),
    schedule: Path = typer.Option(..., exists=True, help="CSV: initial block/treatment/offset"),
    targets: Path = typer.Option(..., exists=True, help="Target YAML"),
    out: Path = typer.Option(..., help="Output directory"),
    years: int = typer.Option(50, help="Annual simulation horizon"),
    hwp_config: Path | None = typer.Option(
        None, "--hwp-config", exists=True, help="HWP lifecycle YAML"
    ),
    state_cache: Path | None = typer.Option(
        None,
        "--state-cache",
        exists=True,
        file_okay=False,
        help="fresh-cbm state-cache directory for lookup instead of CarbonLedger.prepare",
    ),
    workers: int = typer.Option(32, "--workers", help="Carbon fork workers for the effect table"),
    population: int = typer.Option(2048, "--population", help="Genomes per generation"),
    generations: int = typer.Option(3000, "--generations", help="GA generations"),
    seed: int = typer.Option(1, "--seed", help="GA seed"),
    solver: str = typer.Option("auto", "--solver", help="Removal solver: auto, ga, or milp"),
    milp_time_limit: float | None = typer.Option(
        None, "--milp-time-limit", help="Optional HiGHS time limit in seconds"
    ),
    cache_dir: Path | None = typer.Option(
        None, "--cache-dir", help="Effect-table cache; defaults to ~/.cache/ws4/removal"
    ),
    no_cache: bool = typer.Option(
        False, "--no-cache", help="Rebuild without reading/writing cache"
    ),
    verify: bool = typer.Option(
        True, "--verify/--no-verify", help="Run exact replay after the search"
    ),
) -> None:
    """Optimize a binary keep/remove pattern with exact carbon effects."""
    import hashlib

    from .carbon.package import load_carbon_package, package_fingerprint
    from .opt.engine import OptimizeConfig, Optimizer, load_schedule_csv
    from .opt.objective import load_targets, penalty, period_value
    from .opt.removal import (
        RemovalEffects,
        build_removal_effects,
        build_removal_effects_from_state_cache,
        solve_removal,
        solve_removal_milp,
        write_removal_schedule,
    )

    def file_hash(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def cache_key() -> str:
        digest = hashlib.sha256()
        parts = [
            "carbon-removal-v1",
            str(years),
            package_fingerprint(load_carbon_package(package)),
            file_hash(schedule),
            file_hash(targets),
        ]
        for path in sorted(dataset.glob("*.parquet")):
            parts.append(f"{path.name}:{file_hash(path)}")
        manifest = dataset / "manifest.json"
        if manifest.is_file():
            parts.append(f"manifest.json:{file_hash(manifest)}")
        if hwp_config is not None:
            parts.append(f"hwp:{file_hash(hwp_config)}")
        if state_cache is not None:
            manifest = state_cache / "manifest.json"
            if not manifest.is_file():
                raise ValueError(f"state cache has no manifest: {state_cache}")
            parts.append(f"state-cache:{file_hash(manifest)}")
        for part in parts:
            digest.update(part.encode("utf-8"))
            digest.update(b"\0")
        return digest.hexdigest()

    if solver not in {"auto", "ga", "milp"}:
        print("[red]--solver must be auto, ga, or milp[/red]")
        raise typer.Exit(code=1)

    out.mkdir(parents=True, exist_ok=True)
    cfg = OptimizeConfig(
        years=years,
        targets_path=str(targets),
        carbon_package_path=str(package),
        carbon_hwp_path=str(hwp_config) if hwp_config is not None else "",
        carbon_workers=workers,
        threads=workers,
    )
    optimizer = Optimizer(dataset, cfg)
    initial = load_schedule_csv(schedule)
    loaded_targets = load_targets(targets)
    cache_path: Path | None = None
    cache_state = "disabled"
    if not no_cache:
        root = cache_dir if cache_dir is not None else Path.home() / ".cache" / "ws4" / "removal"
        cache_path = root / cache_key()
        cache_state = "miss"
    effects: RemovalEffects | None = None
    if cache_path is not None and (cache_path / "meta.json").is_file():
        try:
            effects = RemovalEffects.load(cache_path, initial, loaded_targets)
            cache_state = "hit"
        except (OSError, ValueError, KeyError):
            effects = None
    if effects is None:
        if state_cache is not None:
            effects = build_removal_effects_from_state_cache(
                optimizer, initial, loaded_targets, state_cache
            )
        else:
            effects = build_removal_effects(optimizer, initial, loaded_targets)
        if cache_path is not None:
            effects.save(cache_path)
    if solver == "milp":
        result = solve_removal_milp(effects, time_limit=milp_time_limit)
        solver_used = "milp"
    elif solver == "auto":
        try:
            result = solve_removal_milp(effects, time_limit=milp_time_limit)
            solver_used = "milp"
        except (RuntimeError, ValueError):
            result = solve_removal(
                effects,
                population=population,
                generations=generations,
                seed=seed,
            )
            solver_used = "ga"
    else:
        result = solve_removal(
            effects,
            population=population,
            generations=generations,
            seed=seed,
        )
        solver_used = "ga"
    schedule_path = out / "schedule.csv"
    write_removal_schedule(result, schedule_path)
    removed = len(effects.blocks) - len(result.schedule)
    summary: dict[str, object] = {
        "blocks": len(effects.blocks),
        "removed": removed,
        "build_seconds": 0.0 if cache_state == "hit" else effects.build_seconds,
        "effect_table_seconds": effects.build_seconds,
        "search_seconds": result.search_seconds,
        "population": population,
        "generations": generations,
        "seed": seed,
        "solver": solver_used,
        "cache": cache_state,
        "state_cache": str(state_cache) if state_cache is not None else None,
    }
    exact_values: dict[tuple[int, str], float] | None = None
    if verify:
        frame = optimizer._full_values(result.schedule, None, (), ())
        exact_values = {
            (int(str(row.offset)), str(row.account)): float(str(row.value))
            for row in frame.itertuples(index=False)
        }
        rows: list[dict[str, object]] = []
        for target in loaded_targets:
            if not target.active:
                continue
            value = period_value(exact_values, target)
            rows.append(
                {
                    "account": target.account,
                    "period": target.period,
                    "year": target.year,
                    "value": value,
                    "minimum": target.minimum,
                    "maximum": target.maximum,
                    "penalty": penalty(value, target),
                }
            )
        pd.DataFrame(rows).to_csv(out / "report_targets.csv", index=False)
        pd.DataFrame(
            [
                {"offset": offset, "account": account, "value": value}
                for (offset, account), value in exact_values.items()
            ]
        ).to_csv(out / "account_values.csv", index=False)
        summary["exact"] = True
    summary["schedule"] = str(schedule_path)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[bold green]Removal search complete[/] → {out}")
    print(
        f"blocks={len(effects.blocks)} removed={removed} solver={solver_used} "
        f"cache={cache_state} "
        f"build={0.0 if cache_state == 'hit' else effects.build_seconds:.1f}s "
        f"search={result.search_seconds:.1f}s"
    )
    if exact_values is not None:
        print(f"targets: {out / 'report_targets.csv'}")


@app.command("carbon-curves")
def carbon_curves(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    package: Path = typer.Option(..., exists=True, help="FEMIC carbon package directory"),
    out: Path = typer.Option(..., help="Output directory for the curve table and manifest"),
    rotation_age: int = typer.Option(120, help="Rotation age for the simulated clearcut"),
    years: int = typer.Option(300, help="Post-event annual curve points"),
    mode: str = typer.Option("cycle", help="Curve mode: single or cycle"),
    tracks: str = typer.Option(
        "", "--tracks", help="Comma-separated package track names; defaults to all"
    ),
    allow_defaults_mismatch: bool = typer.Option(
        False,
        "--allow-defaults-mismatch",
        help="Allow a package/cbm_defaults mismatch for an explicit comparison",
    ),
) -> None:
    """Compile carbon stock and emission yield curves from single-stand libcbm runs."""
    requested = [name.strip() for name in tracks.split(",") if name.strip()] or None
    try:
        loaded = load_carbon_package(package)
        result = generate_carbon_curves(
            loaded,
            dataset,
            out,
            rotation_age=rotation_age,
            years=years,
            mode=mode,
            tracks=requested,
            allow_defaults_mismatch=allow_defaults_mismatch,
        )
    except (CarbonEngineError, ValueError) as exc:
        print(f"[red]Carbon curve compile failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc
    print(
        f"[bold green]Carbon curves complete[/] → {result.curves_path} "
        f"({result.track_count} tracks, mode={result.mode}, rotation={result.rotation_age})"
    )


@app.command()
def gcbm(
    results: Path = typer.Option(..., "--results", exists=True, help="GCBM gcbm_output.db"),
    out: Path = typer.Option(..., help="Output directory for the GCBM summary"),
    compare_carbon: Path | None = typer.Option(
        None,
        "--compare-carbon",
        exists=True,
        help="Optional WS4 carbon run directory to compare against",
    ),
) -> None:
    """Read a raw GCBM results database and optionally compare it with WS4."""
    try:
        loaded = read_gcbm_results(results)
        summary = write_gcbm_results(loaded, out)
    except GcbmResultsError as exc:
        print(f"[red]GCBM results failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc
    print(f"[bold green]GCBM results summarized[/] → {out}")
    print(
        f"locations={loaded.locations['location_id'].nunique()} "
        f"steps={loaded.dates['step'].nunique()} "
        f"ecosystem_start_tc={summary.ecosystem_start_tc:.1f} "
        f"ecosystem_end_tc={summary.ecosystem_end_tc:.1f}"
    )
    print(f"pools: {summary.pools_path}")
    print(f"fluxes: {summary.fluxes_path}")
    print(f"accounts: {summary.accounts_path}")
    if compare_carbon is not None:
        carbon_accounts = compare_carbon / "carbon_accounts.csv"
        if not carbon_accounts.is_file():
            print(f"[red]Missing WS4 carbon accounts:[/red] {carbon_accounts}")
            raise typer.Exit(code=1)
        comparison = compare_gcbm_to_carbon(pd.read_csv(summary.accounts_path), carbon_accounts)
        comparison_path = out / "gcbm_compare.csv"
        comparison.to_csv(comparison_path, index=False)
        max_abs = float(comparison["difference_tc"].abs().max()) if not comparison.empty else 0.0
        print(f"comparison: {comparison_path} max_abs_tc={max_abs:.3f}")


def _parse_time_limit(value: str) -> float | None:
    """Return an ``HH:MM:SS`` limit in seconds, or ``None`` when it cannot be read.

    Parameters
    ----------
    value : str
        The ``--time-limit`` value.

    Returns
    -------
    float or None
        The limit in seconds, or ``None``.
    """
    parts = str(value).strip().split(":")
    if len(parts) != 3:
        return None
    try:
        hours, minutes, seconds = (float(part) for part in parts)
    except ValueError:
        return None
    return hours * 3600.0 + minutes * 60.0 + seconds


# Options whose requested value contradicts the single-threaded state search, with the
# largest value the state engine can still honour.
_STATE_PARALLEL_OPTIONS = {"threads": 1, "starts": 1, "islands": 0, "episodes": 1}

_STATE_UNSUPPORTED_OPTIONS = (
    "block_coordinates",
    "carbon_fertilization",
    "carbon_package",
    "cluster_weight",
    "coalesce_weight",
    "constraint_strategy",
    "control_file",
    "cooling_mode",
    "cooling_window",
    "edge_elements",
    "episodes",
    "flood_screen_config",
    "flow_repair_chains",
    "flow_repair_trials",
    "islands",
    "merge_weight",
    "patience",
    "reversion",
    "risk_validation_fraction",
    "scenario_file",
    "sdmd_dir",
    "seed_account",
    "seed_greedy",
    "split_weight",
    "spread_accounts",
    "starts",
    "threads",
    "threshold",
    "warm_cache",
)


def _state_unsupported_options(values: dict[str, object]) -> list[str]:
    """Return the options the resident-state engine cannot honour.

    The resident pages price feature and product accounts only, so a run that asks for
    spatial, patch, route, carbon or scenario terms - or for a relaxation bound or a
    parallel search - has to run on the operator-registry engine. This reports which
    options were set so the caller can fall back to that engine instead of dropping the
    constraint or refusing the run.

    Parameters
    ----------
    values : dict
        The option values of the running ``optimize`` call.

    Returns
    -------
    list of str
        The names of the options the state engine cannot honour, sorted.
    """
    import inspect

    defaults = {
        name: parameter.default.default
        for name, parameter in inspect.signature(optimize).parameters.items()
        if isinstance(parameter.default, typer.models.OptionInfo)
    }

    def contradicts(name: str, value: object) -> bool:
        """Return whether the requested value is one the state engine cannot deliver."""
        if value == defaults.get(name):
            return False
        if name in _STATE_PARALLEL_OPTIONS:
            # A single-threaded request is exactly what the state engine does; only a
            # request for parallelism contradicts it.
            return isinstance(value, int) and value > _STATE_PARALLEL_OPTIONS[name]
        return True

    return sorted(
        name
        for name in _STATE_UNSUPPORTED_OPTIONS
        if name in values and contradicts(name, values[name])
    )


def _index_fingerprint(dataset: Path, years: int) -> str:
    """Return a fingerprint of everything the candidate chains depend on.

    Parameters
    ----------
    dataset : Path
        The compiled dataset directory.
    years : int
        The simulation horizon the chains were generated for.

    Returns
    -------
    str
        A digest of the dataset tables and the horizon.
    """
    import hashlib

    digest = hashlib.sha256()
    for name in ("manifest.json", "fragments.parquet", "treatments.parquet", "tracks.parquet"):
        path = dataset / name
        if path.is_file():
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    digest.update(f"|years={years}|index=v2".encode())
    return digest.hexdigest()


def _filter_seed(
    index: CandidateIndex, initial: dict[int, tuple[tuple[str, int], ...]]
) -> tuple[dict[int, tuple[tuple[str, int], ...]], dict[str, int]]:
    """Keep the seed chains the search can actually work with.

    A seed can predate a dataset rebuild, so blocks it schedules may no longer exist.
    A seed chain is otherwise kept exactly as published: rewriting it onto the nearest
    candidate option would move harvest between periods and destroy the even-flow shape
    the published schedule already satisfies. Blocks the candidate index cannot move are
    dropped, because the search samples moves from the schedule and a block with no
    option has nothing to move to.

    Parameters
    ----------
    index : CandidateIndex
        The compact candidate index.
    initial : dict of int to tuple
        The seed schedule, one chain of ``(treatment, year)`` events per block.

    Returns
    -------
    tuple of (dict, dict)
        The kept schedule and a small statistics mapping.
    """
    chain_offsets = index.chain_offsets
    kept: dict[int, tuple[tuple[str, int], ...]] = {}
    dropped = 0
    for raw_block, events in initial.items():
        block = int(raw_block)
        position = index._position(block)
        if position is None:
            dropped += 1
            continue
        low, high = int(chain_offsets[position]), int(chain_offsets[position + 1])
        if high <= low:
            dropped += 1
            continue
        chain = tuple((str(treatment), int(year)) for treatment, year in events)
        if not chain:
            dropped += 1
            continue
        kept[block] = chain
    return kept, {"seed_blocks": len(kept), "seed_dropped": dropped}


class _StateFallbackError(Exception):
    """Raised when a state run cannot price what the configuration asks for."""

    def __init__(self, options: list[str]) -> None:
        """Record the options that need the operator-registry engine.

        Parameters
        ----------
        options : list of str
            The option names.
        """
        super().__init__(", ".join(options))
        self.options = options


def _state_optimize(
    dataset: Path,
    targets: Path,
    out: Path,
    *,
    years: int,
    period_width: int | None,
    iterations: int,
    initial_schedule: Path | None,
    candidate_index: Path | None,
    seed_state: Path | None,
    write_seed_state: Path | None,
    max_seconds: float | None,
    lns_weight: float,
    lns_destroy: float,
    lns_max_destroy: int,
    seed: int,
    topology: Path | None = None,
    patch_accounts: Path | None = None,
    route_config: Path | None = None,
    max_opening_ha: float | None = None,
    min_green_up_years: int | None = None,
    min_core_area_ha: float | None = None,
    core_buffer_m: float | None = None,
    spatial_weight: float = 1.0,
    spatial_override: bool = False,
) -> dict[str, object]:
    """Run the resident-state SA (the default engine) and materialise a run directory.

    Parameters
    ----------
    dataset : Path
        The compiled dataset.
    targets : Path
        The targets YAML.
    out : Path
        The run directory.
    years : int
        The simulation horizon.
    period_width : int or None
        Years per accounting period; ``None`` takes the targets' own period width.
    iterations : int
        Search iterations.
    initial_schedule : Path or None
        Seed schedule CSV.
    candidate_index : Path or None
        Candidate index to read when it exists and write when it does not.
    seed_state : Path or None
        Cached resident seed-state archive.
    write_seed_state : Path or None
        Where to write the seeded resident pages.
    max_seconds : float or None
        Wall-clock cap.
    lns_weight : float
        Probability of a bounded LNS move.
    lns_destroy : float
        Fraction of assigned blocks an LNS move destroys.
    lns_max_destroy : int
        Maximum blocks one LNS move destroys.
    seed : int
        Random seed.

    Returns
    -------
    dict
        The run payload, including the exact re-evaluation.
    """
    from .opt.engine import OptimizeConfig, Optimizer
    from .opt.incremental import IncrementalObjective
    from .opt.model2_index import CandidateIndex
    from .opt.model2_trajectory import BlockAccountState, TrackTrajectory, run_state_watch
    from .opt.objective import load_targets
    from .report import write_report
    from .sim.engine import Simulator

    target_list = load_targets(targets)
    if period_width is None:
        widths = sorted({int(target.period_width) for target in target_list if target.active})
        if len(widths) > 1:
            raise typer.BadParameter(
                "the state-sa engine prices one period width at a time; the targets use "
                f"{widths}. Split the run or pass --period-width explicitly."
            )
        period_width = widths[0] if widths else 1
    optimizer = Optimizer.from_dataset(
        dataset,
        OptimizeConfig(
            years=years,
            targets_path=str(targets),
            iterations=1,
            threads=1,
            seed=seed,
            topology_path=str(topology) if topology is not None else "",
            patch_accounts_path=str(patch_accounts) if patch_accounts is not None else "",
            route_config_path=str(route_config) if route_config is not None else "",
            max_opening_ha=max_opening_ha,
            min_green_up_years=min_green_up_years,
            min_core_area_ha=min_core_area_ha,
            core_buffer_m=core_buffer_m,
            spatial_weight=spatial_weight,
            allow_spatial_override=spatial_override,
        ),
    )
    from .opt.state_terms import build_state_terms

    terms, blockers = build_state_terms(optimizer, target_list, years=years)
    if blockers:
        raise _StateFallbackError([f"--{name.replace('_', '-')}" for name in blockers])
    # The resident pages price the accounts they can hold; a target whose account a move
    # term owns must not also get a resident column, or its penalty is counted twice.
    owned: set[str] = set()
    if terms is not None:
        for term in terms.terms:
            owned.update(str(target.account) for target in getattr(term, "owned", ()))
    account_list = tuple(sorted({str(target.account) for target in target_list} - owned))
    trajectory = TrackTrajectory.build(optimizer.simulator(), years, account_list)
    blocks = sorted(int(block) for block in optimizer.simulator().fragments["block_id"].unique())
    state = BlockAccountState(
        trajectory,
        blocks,
        account_list,
        years=years,
        period_width=period_width,
        skip_empty=seed_state is not None,
    )
    out.mkdir(parents=True, exist_ok=True)
    fingerprint = _index_fingerprint(dataset, years)
    index = None
    index_source = "rebuilt"
    if candidate_index is not None and candidate_index.is_file():
        loaded = CandidateIndex.load(candidate_index)
        if loaded.fingerprint == fingerprint:
            index = loaded
            index_source = "cache"
    index_path = candidate_index if candidate_index is not None else out / "candidates.npz"
    if index is None:
        index = CandidateIndex.build(optimizer.candidates())
        index.fingerprint = fingerprint
        index.save(index_path)
    initial = load_schedule_csv(initial_schedule) if initial_schedule is not None else None
    seed_stats: dict[str, int] = {}
    if initial:
        initial, seed_stats = _filter_seed(index, initial)
    if terms is not None:
        terms.reset(initial or {})
    if seed_state is not None:
        state.load_seed(seed_state)
    elif write_seed_state is not None and initial is not None:
        state.set_schedule(initial)
        state.save_seed(write_seed_state)
        state._seed_loaded = True

    schedule_out = out / "schedule.csv"
    summary = run_state_watch(
        state,
        index,
        target_list,
        account_list,
        optimizer,
        iterations=iterations,
        period_width=period_width,
        plain=True,
        schedule_out=schedule_out,
        initial=initial,
        max_seconds=max_seconds,
        lns_weight=lns_weight,
        lns_destroy=lns_destroy,
        lns_max_destroy=lns_max_destroy,
        seed=seed,
        move_term=terms,
    )
    if terms is not None:
        # With move terms the resident pages are only part of the objective, so the
        # reference is the operator-registry evaluator over the same schedule.
        exact_objective = float(optimizer._evaluate(summary["schedule"], target_list))
    else:
        exact = IncrementalObjective(optimizer, target_list)
        exact.reset(summary["schedule"])
        exact_objective = float(exact.objective)
    exact_match = math.isclose(exact_objective, summary["objective"], rel_tol=1e-9, abs_tol=1e-6)
    payload: dict[str, object] = {
        key: summary[key]
        for key in ("objective", "penalty", "evaluations", "iterations", "blocks", "elapsed")
    }
    payload.update(
        {
            "engine": "state-sa",
            "years": years,
            "period_width": period_width,
            "verified_objective": exact_objective,
            "exact_match": exact_match,
            "schedule_out": str(schedule_out),
            "seed": seed,
            "max_seconds": max_seconds,
            "index_source": index_source,
            "index_path": str(index_path),
            "index_fingerprint": fingerprint,
            "move_terms": [type(term).__name__ for term in terms.terms] if terms else [],
            **seed_stats,
        }
    )
    (out / "state-watch.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    Simulator.from_dataset(dataset).run(schedule_csv=schedule_out, years=years, out_dir=out)
    values = pd.read_csv(out / "account_values.csv")
    write_report(values, target_list, out)
    (out / "summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


@app.command()
def optimize(
    dataset: Path = typer.Option(..., exists=True),
    targets: Path = typer.Option(..., exists=True),
    scenario_file: Path | None = typer.Option(
        None,
        "--scenario-file",
        exists=True,
        help="Scenario ensemble for risk targets (account-multiplier overlay)",
    ),
    risk_validation_fraction: float | None = typer.Option(
        None,
        "--risk-validation-fraction",
        help="Train/validation split fraction for the incumbent risk report",
    ),
    initial_schedule: Path | None = typer.Option(
        None,
        "--initial-schedule",
        exists=True,
        help="Schedule CSV (block_id,treatment,offset) to start the search from",
    ),
    weights: Path | None = typer.Option(
        None,
        exists=True,
        help="Accepted for compatibility; the weights that apply are each target's own",
    ),
    threads: int = typer.Option(8, min=1, help="Worker processes, and BLAS threads each"),
    starts: int = typer.Option(1, min=1, help="parallel multi-starts (needs --threads > 1)"),
    time_limit: str = typer.Option("01:00:00", help="HH:MM:SS"),
    control_file: Path | None = typer.Option(
        None, "--control-file", help="JSON file that can pause or stop the search"
    ),
    iterations: int = typer.Option(500, min=1, help="Search iterations"),
    patience: int = typer.Option(
        0,
        min=0,
        help="Stop after this many iterations without an improvement; 0 disables it",
    ),
    reversion: int = typer.Option(
        0,
        "--reversion",
        min=0,
        help="Reset the current solution to the incumbent every N accepted moves; 0 disables it",
    ),
    engine: str = typer.Option(
        "state-sa",
        "--engine",
        "--metaheuristic",
        help="state-sa (default, resident-state SA), sa, tabu, ils, or threshold",
    ),
    threshold: float = typer.Option(
        1.0, "--threshold", help="Initial threshold for the threshold-accepting engine"
    ),
    years: int = typer.Option(50, help="Simulation horizon in years"),
    seed: int = typer.Option(42),
    islands: int = typer.Option(0, help="parallel islands with elite migration (0 = off)"),
    episodes: int = typer.Option(1, help="island episodes (elite migrations)"),
    out: Path = typer.Option(...),
    topology: Path = typer.Option(None, exists=True, help="Block topology for spatial constraints"),
    sdmd_dir: Path = typer.Option(
        None,
        "--sdmd-dir",
        exists=True,
        file_okay=False,
        help="SDMD store: enforce the per-AU entry cap and interval",
    ),
    route_config: Path = typer.Option(
        None, "--route-config", exists=True, help="Optional route model and route accounts (YAML)"
    ),
    flood_screen_config: Path | None = typer.Option(
        None,
        "--flood-screen-config",
        exists=True,
        dir_okay=False,
        help="Optional flood-screen config (hydrology response accounts)",
    ),
    edge_elements: Path = typer.Option(
        None, "--edge-elements", exists=True, help="Optional edge contrast elements (CSV)"
    ),
    core_buffer_m: float = typer.Option(
        None, "--core-buffer-m", help="Core-area buffer, in metres"
    ),
    min_core_area_ha: float = typer.Option(
        None, "--min-core-area-ha", help="Minimum core area, in hectares"
    ),
    max_opening_ha: float = typer.Option(None, help="Maximum opening size, in hectares"),
    min_green_up_years: int = typer.Option(None, help="Green-up interval, in years"),
    spatial_weight: float = typer.Option(
        1.0,
        "--spatial-weight",
        help="Weight on the opening/green-up/core-area penalty",
    ),
    spatial_override: bool = typer.Option(
        False, "--spatial-override", help="Allow schedules that violate the spatial constraints"
    ),
    constraint_strategy: str = typer.Option(
        "penalize",
        "--constraint-strategy",
        help="Spatial policy: penalize (default), reject, or repair",
    ),
    lns_weight: float | None = typer.Option(
        None,
        "--lns-weight",
        help="Weight of the LNS operator (0 disables it); carbon runs default to 0",
    ),
    lns_destroy: float = typer.Option(
        0.1, "--lns-destroy", help="Fraction of the schedule an LNS move destroys"
    ),
    lns_max_destroy: int = typer.Option(
        64, "--lns-max-destroy", help="Maximum blocks one LNS move destroys"
    ),
    warm_cache: bool = typer.Option(
        False, "--warm-cache", help="Precompute every candidate chain's contribution first"
    ),
    seed_greedy: bool = typer.Option(
        False,
        "--seed-greedy",
        help="Seed the search with a schedule built from the declared targets and ceilings",
    ),
    seed_account: str = typer.Option(
        "",
        "--seed-account",
        help="With --seed-greedy, reduce this target account to its maximum instead of floors",
    ),
    seed_candidates: int = typer.Option(
        1,
        "--seed-candidates",
        help="Maximum candidate chains per block scored by --seed-greedy",
    ),
    cluster_weight: float = typer.Option(
        0.0, "--cluster-weight", help="Weight of the topology cluster operator (0 disables it)"
    ),
    cluster_size: int = typer.Option(8, "--cluster-size", help="Blocks per cluster move"),
    coalesce_weight: float = typer.Option(
        0.0,
        "--coalesce-weight",
        help="Weight of the coalesce operator, which aligns a connected cluster to one year",
    ),
    coalesce_size: int = typer.Option(8, "--coalesce-size", help="Blocks per coalesce move"),
    coalesce_min_area_ha: float = typer.Option(
        5.0,
        "--coalesce-min-area-ha",
        help="Smallest opening area a coalesce move will build",
    ),
    coalesce_max_area_ha: float = typer.Option(
        40.0,
        "--coalesce-max-area-ha",
        help="Largest opening area a coalesce move will build",
    ),
    merge_weight: float = typer.Option(
        0.0, "--merge-weight", help="Weight of the patch merge operator (0 disables it)"
    ),
    split_weight: float = typer.Option(
        0.0, "--split-weight", help="Weight of the patch split operator (0 disables it)"
    ),
    flow_repair_trials: int = typer.Option(
        0,
        "--flow-repair-trials",
        min=0,
        help=(
            "Exact flow-directed repair moves to try after the search (0 disables it); "
            "only improvements that lower the flow penalty without raising another one"
        ),
    ),
    flow_repair_chains: int = typer.Option(
        4,
        "--flow-repair-chains",
        min=1,
        help="Directed candidate chains to price per block in the flow repair pass",
    ),
    patch_accounts: Path = typer.Option(
        None, "--patch-accounts", exists=True, help="Patch size-distribution accounts (YAML)"
    ),
    spread_accounts: Path = typer.Option(
        None,
        "--spread-accounts",
        exists=True,
        help="Spread-connectivity accounts (YAML); needs --topology and --block-coordinates",
    ),
    block_coordinates: Path = typer.Option(
        None, "--block-coordinates", exists=True, help="Block centroids (CSV: block, x, y)"
    ),
    carbon_package: Path | None = typer.Option(
        None,
        "--carbon-package",
        exists=True,
        help="FEMIC carbon package; enables carbon accounts and carbon.* targets",
    ),
    carbon_fertilization: Path | None = typer.Option(
        None,
        "--carbon-fertilization",
        exists=True,
        help="Fertilization YAML; adds f1/f2/f3 growth response and emissions to the ledger",
    ),
    carbon_hwp: Path | None = typer.Option(
        None,
        "--carbon-hwp",
        exists=True,
        help="HWP lifecycle YAML; adds product, EOL, displacement, and system accounts",
    ),
    carbon_workers: int = typer.Option(
        1,
        "--carbon-workers",
        help="Fork workers for the carbon ledger base; use 1 with islands/process starts",
    ),
    cooling_mode: str = typer.Option(
        "geometric", "--cooling-mode", help="Temperature schedule: geometric or adaptive"
    ),
    cooling_window: int = typer.Option(
        64, "--cooling-window", help="Iterations per temperature with the adaptive schedule"
    ),
    mip_bound: bool = typer.Option(
        False, "--mip-bound", help="Record a mixed-integer penalty lower bound in the summary"
    ),
    lp_bound: bool = typer.Option(
        False, "--lp-bound", help="Record an LP relaxation bound and gap in the summary"
    ),
    candidate_index: Path | None = typer.Option(
        None,
        "--candidate-index",
        help=(
            "Compact candidate index .npz (state-sa); read when it exists, written when it does not"
        ),
    ),
    seed_state: Path | None = typer.Option(
        None, "--seed-state", exists=True, help="Cached resident seed-state .npz (state-sa)"
    ),
    write_seed_state: Path | None = typer.Option(
        None, "--write-seed-state", help="Write the seeded resident pages here (state-sa)"
    ),
    period_width: int | None = typer.Option(
        None,
        "--period-width",
        help="Years per accounting period (state-sa); defaults to the targets' own period width",
    ),
    state_max_seconds: float | None = typer.Option(
        None, "--state-max-seconds", help="Wall-clock cap for the state-sa search"
    ),
) -> None:
    """Search for a schedule that satisfies the targets and write a summary."""
    if risk_validation_fraction is not None and scenario_file is None:
        raise typer.BadParameter("--risk-validation-fraction needs --scenario-file")
    if scenario_file is not None:
        loaded_targets = load_targets(targets)
        if any(target.active and target.aggregation == "single" for target in loaded_targets):
            raise typer.BadParameter(
                "risk scenarios require non-single aggregation on every active target"
            )
    if engine in {"state-sa", "state"}:
        unsupported = _state_unsupported_options(dict(locals()))
        if mip_bound or lp_bound or unsupported:
            # The resident pages price feature and product accounts only. A spatial,
            # patch, route, carbon, scenario or relaxation-bound run belongs on the
            # operator-registry engine, which prices those terms - so run it there
            # instead of dropping the constraint or refusing the run.
            reasons = ["--mip-bound/--lp-bound"] if (mip_bound or lp_bound) else []
            reasons += [f"--{name.replace('_', '-')}" for name in unsupported]
            print(f"[yellow]state-sa cannot price {', '.join(reasons)} - running --engine sa[/]")
            engine = "sa"
        else:
            try:
                payload = _state_optimize(
                    dataset,
                    targets,
                    out,
                    years=years,
                    period_width=period_width,
                    iterations=iterations,
                    initial_schedule=initial_schedule,
                    candidate_index=candidate_index,
                    seed_state=seed_state,
                    write_seed_state=write_seed_state,
                    max_seconds=(
                        state_max_seconds
                        if state_max_seconds is not None
                        else _parse_time_limit(time_limit)
                    ),
                    lns_weight=(
                        lns_weight
                        if lns_weight is not None
                        else (0.0 if carbon_package is not None else 0.2)
                    ),
                    lns_destroy=lns_destroy,
                    lns_max_destroy=lns_max_destroy,
                    seed=seed,
                    topology=topology,
                    patch_accounts=patch_accounts,
                    route_config=route_config,
                    max_opening_ha=max_opening_ha,
                    min_green_up_years=min_green_up_years,
                    min_core_area_ha=min_core_area_ha,
                    core_buffer_m=core_buffer_m,
                    spatial_weight=spatial_weight,
                    spatial_override=spatial_override,
                )
            except _StateFallbackError as fallback:
                # The configuration asks for something the move terms cannot price - a
                # delivery target, an opened-road set, a per-segment route account - so the
                # run belongs on the engine that can.
                print(
                    "[yellow]state-sa cannot price "
                    f"{', '.join(fallback.options)} with this configuration - "
                    "running --engine sa[/]"
                )
                engine = "sa"
            else:
                table = Table(title="Optimization Summary (state-sa)")
                table.add_column("key")
                table.add_column("value")
                for key, value in payload.items():
                    table.add_row(key, str(value))
                print(table)
                return
    effective_lns = (
        lns_weight if lns_weight is not None else (0.0 if carbon_package is not None else 0.2)
    )
    cfg = OptimizeConfig(
        threads=threads,
        workers=threads,
        starts=starts,
        time_limit=time_limit,
        control_path=str(control_file) if control_file is not None else "",
        iterations=iterations,
        patience=patience,
        reversion=reversion,
        metaheuristic=engine,
        threshold=threshold,
        years=years,
        seed=seed,
        islands=islands,
        episodes=episodes,
        targets_path=str(targets),
        scenario_path=str(scenario_file) if scenario_file is not None else "",
        risk_validation_fraction=risk_validation_fraction,
        initial_schedule_path=(str(initial_schedule) if initial_schedule is not None else ""),
        weights_path=str(weights) if weights is not None else "",
        topology_path=str(topology) if topology is not None else "",
        sdmd_dir=str(sdmd_dir) if sdmd_dir is not None else "",
        route_config_path=str(route_config) if route_config is not None else "",
        flood_screen_config_path=(
            str(flood_screen_config) if flood_screen_config is not None else ""
        ),
        edge_elements_path=str(edge_elements) if edge_elements is not None else "",
        max_opening_ha=max_opening_ha,
        min_green_up_years=min_green_up_years,
        core_buffer_m=core_buffer_m,
        min_core_area_ha=min_core_area_ha,
        spatial_weight=spatial_weight,
        allow_spatial_override=spatial_override,
        constraint_strategy=constraint_strategy,
        lns_weight=effective_lns,
        lns_destroy=lns_destroy,
        lns_max_destroy=lns_max_destroy,
        warm_cache=warm_cache,
        greedy_seed=seed_greedy,
        seed_account=seed_account,
        seed_candidates=seed_candidates,
        cluster_weight=cluster_weight,
        cluster_size=cluster_size,
        coalesce_weight=coalesce_weight,
        coalesce_size=coalesce_size,
        coalesce_min_area_ha=coalesce_min_area_ha,
        coalesce_max_area_ha=coalesce_max_area_ha,
        merge_weight=merge_weight,
        split_weight=split_weight,
        flow_repair_trials=flow_repair_trials,
        flow_repair_chains=flow_repair_chains,
        patch_accounts_path=str(patch_accounts) if patch_accounts is not None else "",
        carbon_package_path=str(carbon_package) if carbon_package is not None else "",
        carbon_fertilization_path=(
            str(carbon_fertilization) if carbon_fertilization is not None else ""
        ),
        carbon_hwp_path=str(carbon_hwp) if carbon_hwp is not None else "",
        carbon_workers=carbon_workers,
        spread_accounts_path=str(spread_accounts) if spread_accounts is not None else "",
        block_coordinates_path=str(block_coordinates) if block_coordinates is not None else "",
        cooling_mode=cooling_mode,
        cooling_window=cooling_window,
        mip_bound=mip_bound,
        lp_bound=lp_bound,
    )
    opt = Optimizer.from_dataset(dataset, cfg)
    result = opt.run(out)
    table = Table(title="Optimization Summary")
    table.add_column("key")
    table.add_column("value")
    for k, v in result.items():
        table.add_row(k, str(v))
    print(table)


@app.command()
def quality(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(None, exists=True, help="Optional targets YAML for coverage"),
    sidecar: Path = typer.Option(
        None, exists=True, help="Copy this provenance sidecar into the dataset first"
    ),
    out: Path = typer.Option(None, help="Write quality.json and quality.md here"),
    check: bool = typer.Option(
        False, "--check", help="Fail when provenance is missing or the report is not ok"
    ),
) -> None:
    """Inspect a compiled dataset's provenance and data-quality checks."""
    if sidecar is not None:
        destination = dataset / "data_quality.yaml"
        if sidecar.resolve() != destination.resolve():
            shutil.copyfile(sidecar, destination)
    report = dataset_quality(dataset, targets)
    summary = report["summary"]
    assert isinstance(summary, dict)
    table = Table(title="Dataset quality")
    table.add_column("key")
    table.add_column("value")
    for key in ("status", "provenance_supplied", "metadata_supplied", "table_count"):
        table.add_row(key, str(summary.get(key)))
    for item_check in report["checks"]:
        assert isinstance(item_check, dict)
        table.add_row(f"{item_check['name']} ({item_check['status']})", str(item_check["detail"]))
    print(table)
    if out is not None:
        out.mkdir(parents=True, exist_ok=True)
        (out / "quality.json").write_text(
            json.dumps(report, indent=2, sort_keys=True), encoding="utf-8"
        )
        lines = [
            "# Dataset quality",
            "",
            f"- Status: {summary.get('status')}",
            f"- Provenance supplied: {summary.get('provenance_supplied')}",
            f"- Metadata supplied: {summary.get('metadata_supplied')}",
            "",
            "## Checks",
        ]
        for item_check in report["checks"]:
            assert isinstance(item_check, dict)
            lines.append(
                f"- {item_check['name']}: **{item_check['status']}** — {item_check['detail']}"
            )
        lines.extend(["", "## Limitations"])
        for item in report["limitations"]:
            lines.append(f"- {item}")
        (out / "quality.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if check and (not summary.get("provenance_supplied") or summary.get("status") != "ok"):
        raise typer.Exit(code=1)


@app.command()
def solve_mip(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(..., exists=True, help="Targets YAML"),
    out: Path = typer.Option(..., help="Output directory"),
    years: int = typer.Option(50, help="Simulation horizon in years"),
    topology: Path = typer.Option(None, exists=True, help="Block topology for opening rows"),
    max_opening_ha: float = typer.Option(
        None, "--max-opening-ha", help="Maximum opening area for the option model"
    ),
    limit_blocks: int = typer.Option(
        None, "--limit-blocks", help="Keep only the first N blocks as a diagnostic subproblem"
    ),
) -> None:
    """Solve the option-selection model exactly for a small instance or subset.

    The model prices additive targets and optional stand-centred opening rows. It does not
    model green-up, core area, patch distribution, routes, or spread connectivity; the
    written report names that boundary and replays the schedule.
    """
    goal_list = load_targets(targets)
    result = solve_option_model(
        dataset,
        goal_list,
        years,
        topology_path=topology,
        max_opening_ha=max_opening_ha,
        limit_blocks=limit_blocks,
    )
    report = write_exact_result(
        out,
        dataset,
        goal_list,
        years,
        result,
        topology_path=topology,
        max_opening_ha=max_opening_ha,
        limit_blocks=limit_blocks,
    )
    table = Table(title="Option-model solve")
    table.add_column("key")
    table.add_column("value")
    for key, value in report.items():
        table.add_row(key, str(value))
    print(table)


@app.command()
def watch(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(..., exists=True, help="Targets YAML (levels are per year)"),
    initial_schedule: Path | None = typer.Option(
        None,
        "--initial-schedule",
        exists=True,
        help="Schedule CSV (block_id,treatment,offset) to start the search from",
    ),
    account: list[str] | None = typer.Option(
        None,
        "--account",
        help="Account to watch; repeat it to watch several, one window each",
    ),
    period_width: int = typer.Option(10, "--period-width", help="Years per period"),
    years: int = typer.Option(50, help="Simulation horizon in years"),
    iterations: int = typer.Option(2000, help="Search iterations"),
    metaheuristic: str = typer.Option(
        "sa", "--metaheuristic", "--engine", help="sa, tabu, ils, or threshold"
    ),
    temperature: float = typer.Option(1000.0, help="Initial SA temperature"),
    cooling: float = typer.Option(0.99, help="SA cooling factor"),
    cooling_mode: str = typer.Option(
        "geometric", "--cooling-mode", help="Temperature schedule: geometric or adaptive"
    ),
    cooling_window: int = typer.Option(
        64, "--cooling-window", help="Iterations per temperature with the adaptive schedule"
    ),
    seed: int = typer.Option(1),
    warm_start: bool = typer.Option(
        False, "--warm-start", help="Seed each block's first candidate"
    ),
    refresh: float = typer.Option(2.0, "--refresh", help="Seconds between repaints (heartbeat)"),
    plain: bool = typer.Option(False, "--plain", help="Print one final frame (no live view)"),
    lns_weight: float = typer.Option(
        0.2, "--lns-weight", help="Weight of the LNS operator (0 disables it)"
    ),
    lns_destroy: float = typer.Option(
        0.1, "--lns-destroy", help="Fraction of the schedule an LNS move destroys"
    ),
    lns_max_destroy: int = typer.Option(
        64, "--lns-max-destroy", help="Maximum blocks one LNS move destroys"
    ),
    warm_cache: bool = typer.Option(
        False, "--warm-cache", help="Precompute every candidate chain's contribution first"
    ),
    seed_greedy: bool = typer.Option(
        False,
        "--seed-greedy",
        help="Seed the search with a schedule built from the declared targets and ceilings",
    ),
    seed_account: str = typer.Option(
        "",
        "--seed-account",
        help="With --seed-greedy, reduce this target account to its maximum instead of floors",
    ),
    islands: int = typer.Option(0, "--islands", help="Parallel islands (0 = single search)"),
    cluster_weight: float = typer.Option(
        0.0, "--cluster-weight", help="Weight of the topology cluster operator (0 disables it)"
    ),
    cluster_size: int = typer.Option(8, "--cluster-size", help="Blocks per cluster move"),
    patch_accounts: Path = typer.Option(
        None, "--patch-accounts", exists=True, help="Patch size-distribution accounts (YAML)"
    ),
    spread_accounts: Path = typer.Option(
        None,
        "--spread-accounts",
        exists=True,
        help="Spread-connectivity accounts (YAML); needs --topology and --block-coordinates",
    ),
    block_coordinates: Path = typer.Option(
        None, "--block-coordinates", exists=True, help="Block centroids (CSV: block, x, y)"
    ),
    route_config: Path = typer.Option(
        None, "--route-config", exists=True, help="Optional route model and route accounts (YAML)"
    ),
    flood_screen_config: Path | None = typer.Option(
        None,
        "--flood-screen-config",
        exists=True,
        dir_okay=False,
        help="Optional flood-screen config (hydrology response accounts)",
    ),
    topology: Path = typer.Option(None, exists=True, help="Block topology for spatial constraints"),
    sdmd_dir: Path = typer.Option(
        None,
        "--sdmd-dir",
        exists=True,
        file_okay=False,
        help="SDMD store: enforce the per-AU entry cap and interval",
    ),
    max_opening_ha: float = typer.Option(None, help="Maximum opening size, in hectares"),
    min_green_up_years: int = typer.Option(None, help="Green-up interval, in years"),
    core_buffer_m: float = typer.Option(
        None, "--core-buffer-m", help="Core-area buffer, in metres"
    ),
    min_core_area_ha: float = typer.Option(
        None, "--min-core-area-ha", help="Minimum core area, in hectares"
    ),
) -> None:
    """Watch realized versus target account values while the search runs."""
    target_list = load_targets(targets)
    accounts = tuple(account) if account else tuple(sorted({t.account for t in target_list}))
    if not accounts:
        print("[red]No account to watch: pass --account or put a target in the file.[/]")
        raise typer.Exit(code=1)
    cfg = OptimizeConfig(
        seed=seed,
        years=years,
        iterations=iterations,
        metaheuristic=metaheuristic,
        temperature=temperature,
        cooling=cooling,
        warm_start=warm_start,
        targets_path=str(targets),
        lns_weight=lns_weight,
        lns_destroy=lns_destroy,
        lns_max_destroy=lns_max_destroy,
        warm_cache=warm_cache,
        greedy_seed=seed_greedy,
        seed_account=seed_account,
        islands=islands,
        workers=islands,
        cluster_weight=cluster_weight,
        cluster_size=cluster_size,
        patch_accounts_path=str(patch_accounts) if patch_accounts is not None else "",
        spread_accounts_path=str(spread_accounts) if spread_accounts is not None else "",
        block_coordinates_path=str(block_coordinates) if block_coordinates is not None else "",
        topology_path=str(topology) if topology is not None else "",
        sdmd_dir=str(sdmd_dir) if sdmd_dir is not None else "",
        route_config_path=str(route_config) if route_config is not None else "",
        flood_screen_config_path=(
            str(flood_screen_config) if flood_screen_config is not None else ""
        ),
        max_opening_ha=max_opening_ha,
        min_green_up_years=min_green_up_years,
        core_buffer_m=core_buffer_m,
        min_core_area_ha=min_core_area_ha,
        cooling_mode=cooling_mode,
        cooling_window=cooling_window,
    )
    optimizer = Optimizer.from_dataset(dataset, cfg)
    initial = load_schedule_csv(initial_schedule) if initial_schedule is not None else None
    summary = run_watch(
        optimizer,
        target_list,
        accounts,
        period_width=period_width,
        label=" + ".join(accounts),
        refresh=refresh,
        plain=plain,
        initial=initial,
    )
    table = Table(title="Watch summary")
    table.add_column("key")
    table.add_column("value")
    for key, value in summary.items():
        table.add_row(str(key), f"{value:.4g}" if isinstance(value, float) else str(value))
    print(table)


@app.command()
def calibrate(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(..., exists=True, help="Targets YAML to calibrate"),
    out: Path = typer.Option(..., "--out", help="Calibrated targets YAML"),
    iterations: int = typer.Option(2000, help="Pilot search iterations"),
    samples: int = typer.Option(32, help="Times the per-term penalties are sampled"),
    seed: int = typer.Option(42),
    years: int = typer.Option(50, help="Simulation horizon in years"),
    topology: Path = typer.Option(None, exists=True, help="Block topology, for patch accounts"),
    patch_accounts: Path = typer.Option(
        None, "--patch-accounts", exists=True, help="Patch size-distribution accounts (YAML)"
    ),
    spread_accounts: Path = typer.Option(
        None,
        "--spread-accounts",
        exists=True,
        help="Spread-connectivity accounts (YAML); needs --topology and --block-coordinates",
    ),
    block_coordinates: Path = typer.Option(
        None, "--block-coordinates", exists=True, help="Block centroids (CSV: block, x, y)"
    ),
    flood_screen_config: Path | None = typer.Option(
        None,
        "--flood-screen-config",
        exists=True,
        dir_okay=False,
        help="Optional flood-screen config (hydrology response accounts)",
    ),
    warm_start: bool = typer.Option(
        False, "--warm-start", help="Start the pilot from each block's first candidate"
    ),
) -> None:
    """Balance target weights from a pilot search and write a targets file."""
    target_list = load_targets(targets)
    cfg = OptimizeConfig(
        years=years,
        iterations=iterations,
        seed=seed,
        targets_path=str(targets),
        topology_path=str(topology) if topology is not None else "",
        patch_accounts_path=str(patch_accounts) if patch_accounts is not None else "",
        spread_accounts_path=str(spread_accounts) if spread_accounts is not None else "",
        block_coordinates_path=str(block_coordinates) if block_coordinates is not None else "",
        flood_screen_config_path=(
            str(flood_screen_config) if flood_screen_config is not None else ""
        ),
    )
    optimizer = Optimizer.from_dataset(dataset, cfg)
    calibrated = run_calibration(
        optimizer,
        target_list,
        iterations=iterations,
        seed=seed,
        samples=samples,
        warm_start=warm_start,
    )
    write_targets(out, calibrated)
    table = Table(title="Calibrated weights")
    table.add_column("account")
    table.add_column("year")
    table.add_column("min weight")
    table.add_column("max weight")
    for before, after in zip(target_list, calibrated, strict=True):
        table.add_row(
            before.account, str(before.year), f"{after.min_weight:.4g}", f"{after.max_weight:.4g}"
        )
    print(table)
    print(f"[bold green]Calibrated targets[/] → {out}")


@app.command()
def ingest(
    matrix: Path = typer.Option(..., "--matrix", exists=True, help="Legacy matrix directory"),
    fragments: Path = typer.Option(
        ..., "--fragments", exists=True, help="Fragment inventory (CSV or Parquet)"
    ),
    out: Path = typer.Option(..., "--out", help="Output directory for the canonical dataset"),
) -> None:
    """Ingest a legacy matrix dataset into the WS4 schema."""
    out = ingest_legacy_matrix(matrix, fragments, out)
    print(f"[bold green]Ingested dataset[/] → {out}")


@app.command()
def report(
    run: Path = typer.Option(..., "--run", exists=True, help="A run directory"),
    targets: Path = typer.Option(None, "--targets", help="Optional targets YAML"),
    out: Path = typer.Option(None, "--out", help="Output directory (defaults to the run)"),
) -> None:
    """Write an account summary and a target status for a run."""
    values = pd.read_csv(run / "account_values.csv")
    target_list = load_targets(targets) if targets is not None else []
    write_report(values, target_list, out if out is not None else run, run_id=run.name)
    print(f"[bold green]Report written[/] → {out if out is not None else run}")


@app.command("condition-card")
def condition_card(
    run: Path = typer.Option(..., "--run", exists=True, file_okay=False, help="A run directory"),
    out: Path | None = typer.Option(
        None, "--out", help="Output directory (defaults to <run>/condition)"
    ),
    markdown: bool = typer.Option(False, "--markdown", help="Also write Markdown"),
    generated_utc: str | None = typer.Option(
        None, "--generated-utc", help="Fixed ISO-8601 timestamp for reproducible cards"
    ),
) -> None:
    """Build a review-required forest-condition card from a run's account values."""
    values = pd.read_csv(run / "account_values.csv")
    try:
        report = build_report_from_accounts(
            values,
            report_id=f"{run.name}-condition",
            scenario_id=run.name,
            generated_utc=generated_utc or datetime.now(UTC).isoformat(),
            period="run",
            source_version=run.name,
            provenance={"run": run.name},
        )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error
    out_dir = out if out is not None else run / "condition"
    out_dir.mkdir(parents=True, exist_ok=True)
    write_condition_report(report, out_dir / "forest_condition_card.json")
    if markdown:
        (out_dir / "forest_condition_card.md").write_text(report.to_markdown(), encoding="utf-8")
    print(f"[bold green]Forest condition card[/] → {out_dir}")


@app.command()
def storyboard(
    run: Path = typer.Option(..., "--run", exists=True, file_okay=False, help="A run directory"),
    out: Path | None = typer.Option(None, "--out", help="Markdown output path"),
    generated_utc: str | None = typer.Option(
        None, "--generated-utc", help="Fixed ISO-8601 timestamp for reproducible output"
    ),
) -> None:
    """Write a one-page scenario storyboard from a run's account values."""
    values = pd.read_csv(run / "account_values.csv")
    try:
        text = build_storyboard(
            values,
            scenario_id=run.name,
            generated_utc=generated_utc or datetime.now(UTC).isoformat(),
            source_version=run.name,
            provenance={"run": run.name},
        )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error
    destination = out if out is not None else run / "storyboard.md"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")
    print(f"[bold green]Storyboard[/] → {destination}")


@app.command()
def disturbance(
    events: Path = typer.Option(
        ..., "--events", exists=True, help="A femic.disturbance.v1 JSON table"
    ),
    block_id: int | None = typer.Option(
        None, "--block-id", help="Report only events that name this block"
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit the summary as JSON"),
) -> None:
    """Summarize a FEMIC disturbance table without changing the model."""
    try:
        rows = load_disturbance_events(events)
        if block_id is not None:
            rows = events_for_block(rows, block_id)
    except DisturbanceError as error:
        raise typer.BadParameter(str(error)) from error
    if not rows:
        print(f"[yellow]No disturbance events[/] for block {block_id}")
        return
    summary = summarize_disturbance_events(rows)
    if json_output:
        typer.echo(json.dumps(summary, indent=2, sort_keys=True))
        return
    table = Table(title="Disturbance events")
    table.add_column("event")
    table.add_column("year")
    table.add_column("type")
    table.add_column("severity")
    table.add_column("blocks")
    table.add_column("area_ha", justify="right")
    for event in rows:
        blocks = ", ".join(str(block) for block in event.block_ids) or "-"
        area = f"{event.area_ha:.1f}" if event.area_ha is not None else "-"
        table.add_row(
            event.event_id,
            str(event.year),
            event.event_type,
            event.severity_class,
            blocks,
            area,
        )
    print(table)
    affected_blocks = summary["affected_blocks"]
    block_count = len(affected_blocks) if isinstance(affected_blocks, list) else 0
    print(
        f"[bold]events[/]: {summary['event_count']}  "
        f"[bold]years[/]: {summary['year_min']}-{summary['year_max']}  "
        f"[bold]blocks[/]: {block_count}"
    )


@app.command("price-paths")
def price_paths(
    table: Path = typer.Option(..., "--table", exists=True, help="A prices.v1 JSON table"),
    out: Path = typer.Option(
        ..., "--out", help="Output directory for the comparison, report, and provenance"
    ),
) -> None:
    """Compare named scenario price paths with the base path; not a forecast."""
    try:
        prices = load_price_table(table)
        written = write_price_report(prices, out)
    except PriceTableError as error:
        raise typer.BadParameter(str(error)) from error
    view = Table(title="Price-path comparison")
    view.add_column("path")
    view.add_column("products", justify="right")
    view.add_column("periods", justify="right")
    view.add_column("rows", justify="right")
    view.add_column("source")
    view.add_column("source version")
    for path_id in prices.path_ids:
        path_rows = [row for row in prices.rows if row.path_id == path_id]
        view.add_row(
            path_id,
            str(len({row.product for row in path_rows})),
            str(len({row.period for row in path_rows})),
            str(len(path_rows)),
            ", ".join(sorted({row.source for row in path_rows})),
            ", ".join(sorted({row.source_version for row in path_rows})),
        )
    print(view)
    print(f"[bold]not a forecast[/]: {prices.not_a_forecast}")
    print(f"[bold green]Price-path report[/] → {written['report'].parent}")


@app.command()
def validate(dataset: Path = typer.Option(..., exists=True)) -> None:
    """Validate a compiled dataset against its manifest and schema invariants."""
    problems = validate_dataset(dataset)
    if not problems:
        print(f"[bold green]Dataset is valid[/] → {dataset}")
        return
    table = Table(title="Validation problems")
    table.add_column("code")
    table.add_column("where")
    table.add_column("message")
    for problem in problems:
        table.add_row(problem.code, problem.where, problem.message)
    print(table)
    raise typer.Exit(code=1)


@app.command()
def serve(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    runs: Path = typer.Option(..., exists=True, help="Directory holding run directories"),
    targets: Path | None = typer.Option(None, "--targets", help="Targets YAML to read and replace"),
    scenario_profiles: Path | None = typer.Option(
        None,
        "--scenario-profiles",
        exists=True,
        help="Scenario-profile YAML library for the web selector",
    ),
    sdmd_dir: Path | None = typer.Option(
        None,
        "--sdmd-dir",
        exists=True,
        file_okay=False,
        help="Directory of SDMD tables, diagram, and trajectories",
    ),
    geometry: Path | None = typer.Option(
        None, "--geometry", help="GeoJSON of block points or polygons"
    ),
    geometry_overview: Path | None = typer.Option(
        None,
        "--geometry-overview",
        help="Coarser GeoJSON for low-zoom tiles; detail zooms use --geometry",
    ),
    land_base: Path | None = typer.Option(
        None,
        "--land-base",
        help="Optional GeoJSON polygon drawn under the blocks as non-forest land",
    ),
    topology: Path | None = typer.Option(
        None, "--topology", exists=True, help="Block topology for patch membership on new runs"
    ),
    patch_accounts: Path | None = typer.Option(
        None, "--patch-accounts", exists=True, help="Patch accounts for new runs"
    ),
    spread_accounts: Path | None = typer.Option(
        None,
        "--spread-accounts",
        exists=True,
        help="Spread accounts for new runs; needs --topology and --block-coordinates",
    ),
    block_coordinates: Path | None = typer.Option(
        None, "--block-coordinates", exists=True, help="Block centroids for spread accounts"
    ),
    route_config: Path | None = typer.Option(
        None, "--route-config", exists=True, help="Route model and accounts for new runs"
    ),
    roads: Path | None = typer.Option(
        None, "--roads", exists=True, help="GeoJSON access-road lines for the map overlay"
    ),
    tile_cache: Path | None = typer.Option(
        None,
        "--tile-cache",
        help="Directory for durable MVT tiles (default: memory only)",
    ),
    allow_console: bool = typer.Option(
        False,
        "--allow-console",
        help="Enable the token-authenticated allowlisted WS4 command console",
    ),
    console_token: str | None = typer.Option(
        None,
        "--console-token",
        envvar="WS4_CONSOLE_TOKEN",
        help="Bearer token for the console (or WS4_CONSOLE_TOKEN)",
    ),
    console_root: list[Path] | None = typer.Option(
        None,
        "--console-root",
        help="Extra read-only root for console input paths; repeat as needed",
    ),
    console_timeout: float = typer.Option(
        180.0,
        "--console-timeout",
        help="Wall-clock limit for one console job, in seconds",
    ),
    console_output_bytes: int = typer.Option(
        1_000_000,
        "--console-output-bytes",
        help="Captured output cap for one console job, in bytes",
    ),
    console_rate_limit: int = typer.Option(
        6,
        "--console-rate-limit",
        help="Console job starts allowed per minute",
    ),
    allow_console_python: bool = typer.Option(
        False,
        "--allow-console-python",
        help="Enable the sandboxed Python script tier (requires Landlock and unshare)",
    ),
    crs: str = typer.Option(
        "EPSG:4326",
        "--crs",
        help="Source CRS of --geometry, --land-base and --roads (MapLibre uses WGS84)",
    ),
    host: str = typer.Option("127.0.0.1", help="Bind address"),
    port: int = typer.Option(8000, help="Bind port"),
    root_path: str = typer.Option(
        "", "--root-path", help="URL prefix when served behind a proxy, e.g. /user/me/proxy/8000"
    ),
    allow_remote: bool = typer.Option(
        False, "--allow-remote", help="Allow a non-loopback bind (no authentication is provided)"
    ),
    allow_runs: bool = typer.Option(
        False, "--allow-runs", help="Allow the UI to start a search with the configured targets"
    ),
    initial_schedule: Path | None = typer.Option(
        None, "--initial-schedule", exists=True, help="Primed schedule for web-started searches"
    ),
    allow_agent: bool = typer.Option(
        False,
        "--allow-agent",
        help="Allow the embedded OpenCode chat agent (it can run commands and edit files)",
    ),
    agent_model: str = typer.Option(
        "opencode-go/deepseek-v4.1-flash",
        "--agent-model",
        help="Provider/model the chat agent runs (the OpenCode CLI's own login is used)",
    ),
    agent_cwd: Path | None = typer.Option(
        None, "--agent-cwd", help="Working directory for the chat agent (default: the service's)"
    ),
) -> None:
    """Serve the read-only web API over a dataset and its runs (needs the ``web`` extra)."""
    if host not in {"127.0.0.1", "localhost", "::1"} and not allow_remote:
        raise typer.BadParameter("refusing a non-loopback bind without --allow-remote")
    if patch_accounts is not None and topology is None:
        raise typer.BadParameter("--patch-accounts needs --topology")
    if spread_accounts is not None and (topology is None or block_coordinates is None):
        raise typer.BadParameter("--spread-accounts needs --topology and --block-coordinates")
    if allow_console and not (console_token or "").strip():
        raise typer.BadParameter("--allow-console needs --console-token or WS4_CONSOLE_TOKEN")
    if allow_console_python and not allow_console:
        raise typer.BadParameter("--allow-console-python needs --allow-console")
    try:
        from .web.app import create_app
    except ImportError as error:
        raise typer.BadParameter(
            "the web extra is not installed: pip install 'ws4[web]'"
        ) from error
    import uvicorn

    uvicorn.run(
        create_app(
            dataset=dataset,
            runs=runs,
            targets=targets,
            scenario_profiles=scenario_profiles,
            sdmd_dir=sdmd_dir,
            geometry=geometry,
            geometry_overview=geometry_overview,
            land_base=land_base,
            allow_runs=allow_runs,
            initial_schedule=initial_schedule,
            allow_agent=allow_agent,
            agent_model=agent_model,
            agent_cwd=agent_cwd,
            topology=topology,
            patch_accounts=patch_accounts,
            spread_accounts=spread_accounts,
            block_coordinates=block_coordinates,
            route_config=route_config,
            roads=roads,
            tile_cache_dir=tile_cache,
            crs=crs,
            allow_console=allow_console,
            console_token=console_token,
            console_roots=console_root,
            console_timeout=console_timeout,
            console_output_bytes=console_output_bytes,
            console_rate_limit=console_rate_limit,
            allow_console_python=allow_console_python,
        ),
        host=host,
        port=port,
        root_path=root_path,
    )


lidar_app = typer.Typer(help="Register and inspect FEMIC LidarBC products.")


@lidar_app.command("register")
def lidar_register(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
    bundle: Path = typer.Option(..., "--bundle", exists=True, file_okay=False),
    bundle_id: str | None = typer.Option(None, "--bundle-id"),
    bundle_version: str | None = typer.Option(None, "--bundle-version"),
) -> None:
    """Register a validated FEMIC bundle in a compiled dataset."""
    try:
        registration = register_femic_lidar_bundle(
            dataset,
            bundle,
            expected_bundle_id=bundle_id,
            expected_bundle_version=bundle_version,
        )
    except FemicLidarError as error:
        print(f"[bold red]LidarBC registration failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(
        f"[bold green]Registered[/] {registration['bundle_id']} @ {registration['bundle_version']}"
    )


@lidar_app.command("inspect")
def lidar_inspect(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
) -> None:
    """Print the FEMIC bundle pin registered in a dataset."""
    try:
        registration = read_registered_femic_lidar(dataset)
    except FemicLidarError as error:
        print(f"[bold red]LidarBC inspect failed:[/] {error}")
        raise typer.Exit(code=1) from error
    if registration is None:
        print("No FEMIC LidarBC product is registered.")
        return
    print(json.dumps(registration, indent=2, sort_keys=True))


@lidar_app.command("validate")
def lidar_validate(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
) -> None:
    """Revalidate the FEMIC bundle currently pinned by a dataset."""
    try:
        report = validate_registered_femic_lidar(dataset)
    except FemicLidarError as error:
        print(f"[bold red]LidarBC validation failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    if not report.is_valid:
        raise typer.Exit(code=1)


@lidar_app.command("map")
def lidar_map(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
    fragments: Path = typer.Option(..., "--fragments", exists=True),
    out: Path = typer.Option(..., "--out", help="Mapping output directory"),
    product: list[str] | None = typer.Option(
        None, "--product", help="Product to map; repeat for multiple products"
    ),
    statistic: list[str] | None = typer.Option(
        None, "--statistic", help="Statistic to compute; repeat for multiple statistics"
    ),
    fragment_id_field: str = typer.Option("fragment_id", "--fragment-id-field"),
    block_id_field: str = typer.Option("block_id", "--block-id-field"),
    area_field: str = typer.Option("area_ha", "--area-field"),
) -> None:
    """Map registered terrain/canopy products to fragment and block support."""
    try:
        bundle = load_registered_femic_lidar_bundle(dataset)
        result = map_femic_lidar_to_fragments(
            bundle,
            fragments,
            products=tuple(product or ("slope", "chm")),
            statistics=tuple(statistic or ("mean", "p95")),
            id_field=fragment_id_field,
            block_field=block_id_field,
            area_field=area_field,
        )
        paths = write_lidar_mapping(result, out)
    except FemicLidarError as error:
        print(f"[bold red]LidarBC map failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(f"fragments: {len(result.fragments)}")
    print(f"blocks: {len(result.blocks)}")
    print(f"fragments_csv: {paths['fragments']}")
    print(f"blocks_csv: {paths['blocks']}")
    print(f"manifest: {paths['manifest']}")


@lidar_app.command("canopy")
def lidar_canopy(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
    fragments: Path = typer.Option(..., "--fragments", exists=True),
    out: Path = typer.Option(..., "--out", help="Canopy mapping output directory"),
    vri: Path | None = typer.Option(None, "--vri", help="Optional VRI layer"),
    vri_height_field: str = typer.Option("proj_height_1", "--vri-height-field"),
    vri_cover_field: str = typer.Option("crown_closure", "--vri-cover-field"),
    tree_product: str | None = typer.Option(
        None, "--tree-product", help="Optional individual-tree bundle product name"
    ),
    tree_height_field: str = typer.Option("height_m", "--tree-height-field"),
    tree_species_field: str = typer.Option("species", "--tree-species-field"),
    fragment_id_field: str = typer.Option("fragment_id", "--fragment-id-field"),
    block_id_field: str = typer.Option("block_id", "--block-id-field"),
    area_field: str = typer.Option("area_ha", "--area-field"),
) -> None:
    """Map CHM/canopy metrics, VRI uncertainty, and optional trees to WS4 support."""
    try:
        bundle = load_registered_femic_lidar_bundle(dataset)
        result = map_femic_canopy_to_fragments(
            bundle,
            fragments,
            vri_path=vri,
            vri_height_field=vri_height_field,
            vri_cover_field=vri_cover_field,
            tree_product=tree_product,
            tree_height_field=tree_height_field,
            tree_species_field=tree_species_field,
            id_field=fragment_id_field,
            block_field=block_id_field,
            area_field=area_field,
        )
        paths = write_canopy_mapping(result, out)
    except FemicLidarError as error:
        print(f"[bold red]LidarBC canopy mapping failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(f"fragments: {len(result.fragments)}")
    print(f"blocks: {len(result.blocks)}")
    if result.vri_summary is not None:
        print(f"vri_matched_supports: {result.vri_summary['matched_supports']}")
    if result.tree_summary is not None:
        print(f"trees: {result.tree_summary['tree_count']}")
    print(f"fragments_csv: {paths['fragments']}")
    print(f"blocks_csv: {paths['blocks']}")
    print(f"manifest: {paths['manifest']}")


@lidar_app.command("integrate")
def lidar_integrate(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
    fragments_mapping: Path = typer.Option(
        ..., "--fragments-mapping", exists=True, help="lidar_fragments.csv"
    ),
    blocks_mapping: Path | None = typer.Option(
        None, "--blocks-mapping", exists=True, help="lidar_blocks.csv or canopy_blocks.csv"
    ),
    overwrite: bool = typer.Option(False, "--overwrite", help="Replace existing LiDAR fields"),
) -> None:
    """Write LiDAR mapping fields into the compiled dataset."""
    try:
        result = integrate_lidar_mapping_into_dataset(
            dataset,
            fragments_mapping,
            block_mapping_path=blocks_mapping,
            overwrite=overwrite,
        )
    except FemicLidarError as error:
        print(f"[bold red]LidarBC integration failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(f"bundle_id: {result.bundle_id}")
    print(f"fragment_fields: {', '.join(result.fragment_fields)}")
    print(f"block_fields: {', '.join(result.block_fields)}")
    print(f"fragment_rows: {result.fragment_rows}")
    print(f"block_rows: {result.block_rows}")


hydrology_app = typer.Typer(
    help="Register, inspect, and validate FEMIC hydrology response bundles."
)


@hydrology_app.command("readiness")
def hydrology_readiness(
    bundle: Path | None = typer.Argument(None, exists=True, help="Bundle directory or manifest"),
    dataset: Path | None = typer.Option(
        None,
        "--dataset",
        exists=True,
        file_okay=False,
        help="Read evidence from the hydrology bundle registered in a dataset",
    ),
    json_output: bool = typer.Option(
        False, "--json", help="Emit deterministic JSON evidence report"
    ),
) -> None:
    """Report FEMIC validation-report and model-card evidence."""
    if (bundle is None) == (dataset is None):
        print("[bold red]Provide exactly one of BUNDLE or --dataset.[/]")
        raise typer.Exit(code=1)
    try:
        if dataset is not None:
            loaded = load_registered_femic_hydrology_bundle(dataset)
        else:
            assert bundle is not None
            loaded = load_femic_hydrology_bundle(bundle)
        readiness = assess_femic_hydrology_readiness(loaded)
    except FemicHydrologyError as error:
        print(f"[bold red]Hydrology readiness failed:[/] {error}")
        raise typer.Exit(code=1) from error
    if json_output:
        typer.echo(json.dumps(readiness.to_dict(), indent=2, sort_keys=True))
        return
    print(f"status: {readiness.status}")
    print(f"review_status: {readiness.review_status or '(missing)'}")
    print(f"validation_report_id: {readiness.validation_report_id or '(missing)'}")
    print(f"model_card_id: {readiness.model_card_id or '(missing)'}")
    print(f"hydrologist_review_recorded: {readiness.hydrologist_review_recorded}")
    print(f"tail_check_failures: {len(readiness.tail_check_failures)}")
    print(f"benchmark_not_evaluated: {readiness.benchmark_not_evaluated}")
    print(f"evidence_sha256: {readiness.evidence_sha256}")
    for warning in readiness.warnings:
        print(f"warning: {warning}")


@hydrology_app.command("preflight")
def hydrology_preflight(
    bundle: Path | None = typer.Argument(None, exists=True, help="Bundle directory or manifest"),
    dataset: Path | None = typer.Option(
        None,
        "--dataset",
        exists=True,
        file_okay=False,
        help="Compiled dataset with a registered hydrology bundle",
    ),
    crosswalk: Path | None = typer.Option(
        None,
        "--crosswalk",
        exists=True,
        dir_okay=False,
        help="Explicit crosswalk CSV",
    ),
    metadata: Path | None = typer.Option(
        None,
        "--metadata",
        exists=True,
        dir_okay=False,
        help="Optional crosswalk review metadata JSON",
    ),
    policy: str = typer.Option(
        DEFAULT_HYDROLOGY_PREFLIGHT_POLICY,
        "--policy",
        help="Readiness policy: allow_provisional, require_reviewed, or require_ready",
    ),
    allow_partial: bool = typer.Option(
        False,
        "--allow-partial",
        help="Build a partial mapping and record the gaps; gaps still block readiness",
    ),
    json_output: bool = typer.Option(
        False, "--json", help="Emit deterministic JSON evidence report"
    ),
) -> None:
    """Report whether a bundle and crosswalk are safe to screen."""
    if (bundle is None) == (dataset is None):
        print("[bold red]Provide exactly one of BUNDLE or --dataset.[/]")
        raise typer.Exit(code=1)
    if crosswalk is not None and dataset is None:
        print("[bold red]Crosswalk preflight requires --dataset.[/]")
        raise typer.Exit(code=1)
    try:
        if dataset is not None:
            loaded = load_registered_femic_hydrology_bundle(dataset)
        else:
            assert bundle is not None
            loaded = load_femic_hydrology_bundle(bundle)
        result = build_hydrology_preflight(
            loaded,
            dataset_dir=dataset,
            crosswalk_path=crosswalk,
            crosswalk_metadata_path=metadata,
            policy=policy,
            allow_partial=allow_partial,
        )
    except FemicHydrologyError as error:
        print(f"[bold red]Hydrology preflight failed:[/] {error}")
        raise typer.Exit(code=1) from error
    if json_output:
        typer.echo(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    else:
        print(f"screening_ready: {result.screening_ready}")
        print(f"policy: {result.policy}")
        readiness_status = result.readiness.get("status")
        print(f"readiness_status: {readiness_status}")
        if result.mapping is None:
            print("mapping_review_status: (missing)")
            print("mapping_unmapped_fragments: 0")
            print("mapping_unmapped_blocks: 0")
        else:
            print(f"mapping_review_status: {result.mapping.get('review_status')}")
            coverage = result.mapping.get("coverage")
            if isinstance(coverage, dict):
                fragments = coverage.get("unmapped_fragments")
                blocks = coverage.get("unmapped_blocks")
                print(
                    "mapping_unmapped_fragments: "
                    f"{len(fragments) if isinstance(fragments, list) else 0}"
                )
                print(f"mapping_unmapped_blocks: {len(blocks) if isinstance(blocks, list) else 0}")
        for reason in result.blocking_reasons:
            print(f"blocking: {reason}")
        for warning in result.warnings:
            print(f"warning: {warning}")
    if not result.screening_ready:
        raise typer.Exit(code=1)


@hydrology_app.command("map")
def hydrology_map(
    dataset: Path = typer.Option(
        ..., "--dataset", exists=True, file_okay=False, help="Compiled WS4 dataset"
    ),
    crosswalk: Path = typer.Option(
        ..., "--crosswalk", exists=True, dir_okay=False, help="Explicit crosswalk CSV"
    ),
    metadata: Path | None = typer.Option(
        None,
        "--metadata",
        exists=True,
        dir_okay=False,
        help="Optional crosswalk review metadata JSON",
    ),
    out: Path = typer.Option(..., "--out", help="Mapping output directory"),
    allow_partial: bool = typer.Option(
        False, "--allow-partial", help="Record unmapped supports instead of failing"
    ),
) -> None:
    """Map explicit crosswalk rows to FEMIC units, watersheds, and receptors."""
    try:
        bundle = load_registered_femic_hydrology_bundle(dataset)
        loaded = load_hydrology_crosswalk(crosswalk, metadata_path=metadata)
        mapping = map_femic_hydrology_to_dataset(
            dataset,
            bundle,
            loaded,
            allow_partial=allow_partial,
        )
        paths = write_hydrology_mapping(mapping, out)
    except FemicHydrologyError as error:
        print(f"[bold red]Hydrology mapping failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(f"mapping_id: {mapping.mapping_id}")
    print(f"review_status: {mapping.review_status}")
    print(f"fragments: {len(mapping.fragments)}")
    print(f"blocks: {len(mapping.blocks)}")
    coverage = mapping.coverage
    unmapped_fragments = coverage.get("unmapped_fragments", [])
    unmapped_blocks = coverage.get("unmapped_blocks", [])
    print(
        "unmapped_fragments: "
        f"{len(unmapped_fragments) if isinstance(unmapped_fragments, list) else 0}"
    )
    print(f"unmapped_blocks: {len(unmapped_blocks) if isinstance(unmapped_blocks, list) else 0}")
    for warning in mapping.warnings:
        print(f"warning: {warning}")
    print(f"fragments_csv: {paths['fragments']}")
    print(f"blocks_csv: {paths['blocks']}")
    print(f"manifest: {paths['manifest']}")


@hydrology_app.command("screen")
def hydrology_screen(
    dataset: Path = typer.Option(
        ..., "--dataset", exists=True, file_okay=False, help="Compiled WS4 dataset"
    ),
    mapping: Path = typer.Option(
        ..., "--mapping", exists=True, help="Mapping directory or manifest"
    ),
    schedule: Path = typer.Option(
        ..., "--schedule", exists=True, dir_okay=False, help="WS4 schedule CSV"
    ),
    out: Path = typer.Option(..., "--out", help="Screening output directory"),
    covariates: Path | None = typer.Option(
        None,
        "--covariates",
        exists=True,
        dir_okay=False,
        help="Optional JSON object of global response covariates",
    ),
    exposure: Path | None = typer.Option(
        None,
        "--exposure",
        exists=True,
        dir_okay=False,
        help="Optional schedule-bound road/culvert exposure JSON",
    ),
    scenario_tolerance: float = typer.Option(
        0.05,
        "--scenario-tolerance",
        min=0.000001,
        help="Maximum feature difference when selecting a response scenario",
    ),
    allow_refused: bool = typer.Option(
        False, "--allow-refused", help="Write inside-domain rows plus refusals"
    ),
    readiness_policy: str = typer.Option(
        "allow_provisional",
        "--readiness-policy",
        help="Readiness policy: " + ", ".join(HYDROLOGY_READINESS_POLICIES),
    ),
    allow_tail_failures: bool = typer.Option(
        False,
        "--allow-tail-failures",
        help="Explicitly permit tail-check-blocked evidence under allow_provisional",
    ),
) -> None:
    """Screen a schedule against FEMIC response and flood-risk rows."""
    try:
        bundle = load_registered_femic_hydrology_bundle(dataset)
        readiness = assess_femic_hydrology_readiness(bundle)
        enforce_hydrology_readiness(
            readiness,
            policy=readiness_policy,
            allow_tail_failures=allow_tail_failures,
        )
        loaded_mapping = load_hydrology_mapping(mapping)
        loaded_exposure = load_hydrology_exposure(exposure) if exposure is not None else None
        supplied: dict[str, float] = {}
        if covariates is not None:
            payload = json.loads(covariates.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise FemicHydrologyError("Covariates must be a JSON object.")
            supplied = {str(key): float(value) for key, value in payload.items()}
        mapping_manifest = mapping / "hydrology_mapping.json" if mapping.is_dir() else mapping
        result = screen_schedule_flood_risk(
            dataset,
            bundle,
            loaded_mapping,
            schedule,
            mapping_manifest_path=mapping_manifest,
            exposure=loaded_exposure,
            covariates=supplied,
            scenario_tolerance=scenario_tolerance,
            allow_refused=allow_refused,
        )
        paths = write_hydrology_screen(result, out)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"[bold red]Hydrology screening failed:[/] {error}")
        raise typer.Exit(code=1) from error
    except (FemicHydrologyError, HydrologyExposureError) as error:
        print(f"[bold red]Hydrology screening failed:[/] {error}")
        raise typer.Exit(code=1) from error
    print(f"screen_id: {result.screen_id}")
    print(f"rows: {len(result.rows)}")
    print(f"refusals: {len(result.refusals)}")
    if result.exposure_id is not None:
        print(f"exposure_id: {result.exposure_id}")
        print(f"exposure_sha256: {result.exposure_sha256}")
    for warning in result.warnings:
        print(f"warning: {warning}")
    print(f"screen_csv: {paths['rows']}")
    print(f"manifest: {paths['manifest']}")


@hydrology_app.command("register")
def hydrology_register(
    dataset: Path = typer.Option(
        ..., "--dataset", exists=True, file_okay=False, help="Compiled WS4 dataset"
    ),
    bundle: Path = typer.Option(
        ..., "--bundle", exists=True, file_okay=False, help="FEMIC hydrology bundle"
    ),
    bundle_id: str | None = typer.Option(None, "--bundle-id"),
    bundle_version: str | None = typer.Option(None, "--bundle-version"),
    json_output: bool = typer.Option(
        False, "--json", help="Emit deterministic JSON registration record"
    ),
) -> None:
    """Register a validated FEMIC hydrology bundle in a compiled dataset."""
    try:
        registration = register_femic_hydrology_bundle(
            dataset,
            bundle,
            expected_bundle_id=bundle_id,
            expected_bundle_version=bundle_version,
        )
    except FemicHydrologyError as error:
        print(f"[bold red]Hydrology registration failed:[/] {error}")
        raise typer.Exit(code=1) from error
    if json_output:
        typer.echo(json.dumps(registration, indent=2, sort_keys=True))
        return
    print(f"bundle_id: {registration['bundle_id']}")
    print(f"bundle_version: {registration['bundle_version']}")
    print(f"bundle_dir: {registration['bundle_dir']}")
    print(f"manifest_sha256: {registration['manifest_sha256']}")


@hydrology_app.command("inspect")
def hydrology_inspect(
    bundle: Path | None = typer.Argument(None, exists=True, help="Bundle directory or manifest"),
    dataset: Path | None = typer.Option(
        None,
        "--dataset",
        exists=True,
        file_okay=False,
        help="Inspect the hydrology bundle registered in a compiled dataset",
    ),
    json_output: bool = typer.Option(
        False, "--json", help="Emit deterministic JSON instead of a summary"
    ),
) -> None:
    """Print the stable pin for a validated FEMIC hydrology bundle."""
    if (bundle is None) == (dataset is None):
        print("[bold red]Provide exactly one of BUNDLE or --dataset.[/]")
        raise typer.Exit(code=1)
    try:
        if dataset is not None:
            loaded = load_registered_femic_hydrology_bundle(dataset)
        else:
            assert bundle is not None
            report = validate_femic_hydrology_bundle(bundle)
            if not report.is_valid:
                typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
                raise typer.Exit(code=1)
            loaded = load_femic_hydrology_bundle(bundle)
        pin = bundle_pin(loaded)
    except FemicHydrologyError as error:
        print(f"[bold red]Hydrology inspect failed:[/] {error}")
        raise typer.Exit(code=1) from error
    if json_output:
        typer.echo(json.dumps(pin, indent=2, sort_keys=True))
        return
    print(f"bundle_id: {pin['bundle_id']}")
    print(f"bundle_version: {pin['bundle_version']}")
    print(f"response_surface_id: {pin['response_surface_id']}")
    print(f"domain_id: {pin['domain_id']}")
    print(f"ledger_id: {pin['ledger_id']}")
    print(f"manifest_sha256: {pin['manifest_sha256']}")
    artifacts = pin["artifacts"]
    if isinstance(artifacts, dict):
        for role in sorted(artifacts):
            print(f"artifact: {role}")


@hydrology_app.command("validate")
def hydrology_validate(
    bundle: Path | None = typer.Argument(None, exists=True, help="Bundle directory or manifest"),
    dataset: Path | None = typer.Option(
        None,
        "--dataset",
        exists=True,
        file_okay=False,
        help="Validate the hydrology bundle registered in a compiled dataset",
    ),
    bundle_id: str | None = typer.Option(None, "--bundle-id"),
    bundle_version: str | None = typer.Option(None, "--bundle-version"),
    json_output: bool = typer.Option(
        True, "--json/--no-json", help="Emit deterministic JSON validation report"
    ),
) -> None:
    """Validate a FEMIC hydrology bundle and its artifact checksums."""
    if (bundle is None) == (dataset is None):
        print("[bold red]Provide exactly one of BUNDLE or --dataset.[/]")
        raise typer.Exit(code=1)
    try:
        if dataset is not None:
            if bundle_id is not None or bundle_version is not None:
                raise FemicHydrologyError(
                    "--bundle-id/--bundle-version are only valid with a direct BUNDLE."
                )
            report = validate_registered_femic_hydrology(dataset)
        else:
            assert bundle is not None
            report = validate_femic_hydrology_bundle(
                bundle,
                expected_bundle_id=bundle_id,
                expected_bundle_version=bundle_version,
            )
    except FemicHydrologyError as error:
        print(f"[bold red]Hydrology validation failed:[/] {error}")
        raise typer.Exit(code=1) from error
    if json_output:
        typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
    else:
        print(f"valid: {report.is_valid}")
        print(f"artifacts: {report.artifact_count}")
        print(f"total_bytes: {report.total_bytes}")
        for message in report.errors:
            print(f"error: {message}")
        for warning in report.warnings:
            print(f"warning: {warning}")
    if not report.is_valid:
        raise typer.Exit(code=1)


app.add_typer(lidar_app, name="lidar")
ecosystem_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Validate and inspect stochastic landscape event logs.",
)


@ecosystem_app.command("validate-log")
def ecosystem_validate_log(
    events: Path = typer.Option(..., "--events", exists=True, help="Event-log JSON."),
    json_output: bool = typer.Option(False, "--json", help="Emit a stable JSON summary."),
) -> None:
    """Validate an event log's schema, order, uniqueness, and replay digest."""
    try:
        log = EventLog.read(events)
    except EventError as error:
        raise typer.BadParameter(str(error)) from error
    summary = log.summary()
    if json_output:
        typer.echo(json.dumps(summary, indent=2, sort_keys=True))
        return
    table = Table(title="Event log")
    for key in (
        "scenario_id",
        "scenario_seed",
        "event_count",
        "year_min",
        "year_max",
        "area_ha",
        "replay_token",
    ):
        table.add_row(key, str(summary[key]))
    table.add_row("processes", ", ".join(sorted({event.process_id for event in log.events})))
    table.add_row("event_types", ", ".join(sorted({event.event_type for event in log.events})))
    print(table)


@ecosystem_app.command("validate-package")
def ecosystem_validate_package(
    package: Path = typer.Option(
        ..., "--package", exists=True, help="Ecosystem package directory."
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit a stable JSON report."),
) -> None:
    """Validate an ecosystem package's schema, state, cohorts, bridges, and hashes."""
    findings = validate_ecosystem_package(package)
    if json_output:
        typer.echo(
            json.dumps(
                {
                    "package": str(package),
                    "valid": not findings,
                    "findings": [
                        {"code": finding.code, "where": finding.where, "message": finding.message}
                        for finding in findings
                    ],
                },
                indent=2,
                sort_keys=True,
            )
        )
        if findings:
            raise typer.Exit(code=1)
        return
    if findings:
        table = Table(title="Ecosystem package findings")
        table.add_row("code", "where", "message")
        for finding in findings:
            table.add_row(finding.code, finding.where, finding.message)
        print(table)
        raise typer.Exit(code=1)
    try:
        loaded = load_ecosystem_package(package)
    except EcosystemPackageError as error:
        raise typer.BadParameter(str(error)) from error
    table = Table(title="Ecosystem package")
    table.add_row("package_id", loaded.manifest.package_id)
    table.add_row("schema_version", loaded.manifest.schema_version)
    table.add_row("state_variables", str(len(loaded.schema.variables)))
    table.add_row("cohorts", str(len(loaded.table("cohorts"))))
    table.add_row("bridges", ", ".join(bridge.bridge_id for bridge in loaded.schema.bridges))
    table.add_row("fingerprint", loaded.fingerprint)
    print(table)


def _load_fire_sizes(path: Path) -> tuple[list[float], int | None]:
    """Load historical fire sizes and an optional year span from a CSV."""
    frame = pd.read_csv(path)
    if "size_ha" in frame.columns:
        values: list[object] = frame["size_ha"].tolist()
    elif len(frame.columns) == 1:
        values = frame.iloc[:, 0].tolist()
    else:
        raise ValueError("historical fire sizes need a size_ha column or one numeric column")
    sizes: list[float] = []
    for value in values:
        try:
            number = float(str(value))
        except ValueError as error:
            raise ValueError("historical fire sizes must be numeric") from error
        if not math.isfinite(number) or number < 0.0:
            raise ValueError("historical fire sizes must be finite and non-negative")
        sizes.append(number)
    if not sizes:
        raise ValueError("historical fire sizes must not be empty")
    years: int | None = None
    if "year" in frame.columns:
        numeric = pd.to_numeric(frame["year"], errors="coerce")
        if numeric.notna().all():
            years = int(numeric.max() - numeric.min()) + 1
    return sizes, years


@ecosystem_app.command("run-dataset")
def ecosystem_run_dataset(
    dataset: Path = typer.Option(
        ..., "--dataset", exists=True, file_okay=False, help="Compiled dataset directory."
    ),
    schedule: Path = typer.Option(..., "--schedule", exists=True, help="Schedule CSV."),
    output: Path = typer.Option(..., "--output", "-o", help="Process evaluation directory."),
    years: int = typer.Option(5, "--years", help="Process transitions."),
    species: str = typer.Option("PL", "--species", help="Fallback species label."),
    species_composition: bool = typer.Option(
        True,
        "--species-composition/--no-species-composition",
        help="Use compiled species-proportion curves.",
    ),
    initial_biomass: float = typer.Option(
        100.0, "--initial-biomass", help="Fixed initial live biomass, t/ha."
    ),
    initial_fuel: float = typer.Option(0.0, "--initial-fuel", help="Initial fuel, t/ha."),
    volume_label: str | None = typer.Option(
        None, "--volume-label", help="Feature label to use for every track."
    ),
    biomass_source: str = typer.Option(
        "auto",
        "--biomass-source",
        help="auto, feature, volume, or fixed.",
    ),
    biomass_label: str | None = typer.Option(
        None, "--biomass-label", help="Compiled biomass feature label."
    ),
    wood_density: float = typer.Option(
        0.5, "--wood-density", help="Wood density for volume conversion, t/m3."
    ),
    biomass_expansion: float = typer.Option(
        1.5, "--biomass-expansion", help="Biomass expansion factor."
    ),
    topology: Path | None = typer.Option(
        None, "--topology", exists=True, help="Block topology CSV for fire spread."
    ),
    ignition_rate: float = typer.Option(
        0.01, "--ignition-rate", help="Poisson ignitions per fragment-year."
    ),
    batch_fire: bool = typer.Option(
        True,
        "--batch-fire/--no-batch-fire",
        help="Aggregate fire mortality per year and apply it once.",
    ),
    fwi_scenarios: Path | None = typer.Option(
        None,
        "--fwi-scenarios",
        exists=True,
        help="Documented FWI scenario CSV with scenario, ffmc, bui, isi, ws, fwi columns.",
    ),
    fwi_scenario: str = typer.Option(
        "median", "--fwi-scenario", help="Scenario name to read from --fwi-scenarios."
    ),
    fbp_fuel_type: str = typer.Option(
        "C2", "--fbp-fuel-type", help="FBP fuel type for the fire-behaviour path."
    ),
    wind_direction_deg: float = typer.Option(
        270.0, "--wind-direction-deg", help="Direction the wind comes from, degrees."
    ),
    slope_percent: float = typer.Option(
        0.0, "--slope-percent", help="Ground slope in percent for the behaviour path."
    ),
    aspect_deg: float = typer.Option(
        0.0, "--aspect-deg", help="Slope aspect in degrees for the behaviour path."
    ),
    fire_cell_ha: float = typer.Option(
        1.0, "--fire-cell-ha", help="Cell area for fire-size escape diagnostics, ha."
    ),
    historical_fire_sizes: Path | None = typer.Option(
        None,
        "--historical-fire-sizes",
        exists=True,
        help="CSV of historical fire sizes, with size_ha or one numeric column.",
    ),
    historical_years: int | None = typer.Option(
        None, "--historical-years", help="Historical epoch length; inferred from a year column."
    ),
    historical_area_ha: float | None = typer.Option(
        None,
        "--historical-area-ha",
        help="Area represented by the historical sample; defaults to the run area.",
    ),
    target_ignition_rate: float | None = typer.Option(
        None, "--target-ignition-rate", help="Override the historical ignition rate."
    ),
    target_escape_probability: float | None = typer.Option(
        None, "--target-escape-probability", help="Override the historical escape probability."
    ),
    empirical_burn_rate: float | None = typer.Option(
        None, "--empirical-burn-rate", help="Override the historical annual burn rate."
    ),
    batch_regeneration: bool = typer.Option(
        True,
        "--batch-regeneration/--no-batch-regeneration",
        help="Aggregate regeneration events per year.",
    ),
    establishment_probability: float = typer.Option(
        0.25, "--establishment-probability", help="Annual regeneration probability."
    ),
    batch_succession: bool = typer.Option(
        True,
        "--batch-succession/--no-batch-succession",
        help="Run one vectorized succession pass per year.",
    ),
    max_blocks: int | None = typer.Option(
        None, "--max-blocks", help="Keep only this many blocks for a bounded run."
    ),
    seed: int = typer.Option(1, "--seed", help="Random-tape seed."),
    treatment_eligibility: str = typer.Option(
        "block",
        "--treatment-eligibility",
        help=(
            "block (default): whole-block intersection over the managed part, every managed "
            "constituent cohort must be operable; unmanaged cohorts stay unchanged; strict: "
            "treat eligible managed cohorts and skip the rest (nonstandard); legacy: apply "
            "the last compiled row at any age (nonstandard)."
        ),
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit a stable JSON summary."),
) -> None:
    """Run a schedule through the process engine directly from a compiled dataset."""
    behaviour = None
    if fwi_scenarios is not None:
        try:
            scenarios = load_fwi_scenarios(fwi_scenarios)
        except FwiScenarioError as error:
            raise typer.BadParameter(str(error)) from error
        if fwi_scenario not in scenarios:
            raise typer.BadParameter(
                f"unknown FWI scenario {fwi_scenario!r}; the table has "
                f"{', '.join(sorted(scenarios))}"
            )
        try:
            behaviour = behaviour_from_scenario(
                scenarios[fwi_scenario],
                fuel_type=fbp_fuel_type,
                wind_direction_deg=wind_direction_deg,
                slope_percent=slope_percent,
                aspect_deg=aspect_deg,
            )
        except FireError as error:
            raise typer.BadParameter(str(error)) from error
    try:
        prepared = ProcessDataset.from_directory(
            dataset,
            species=species,
            species_composition=species_composition,
            initial_biomass_t_ha=initial_biomass,
            initial_fuel_t_ha=initial_fuel,
            volume_label=volume_label,
            biomass_source=biomass_source,
            biomass_label=biomass_label,
            wood_density_t_m3=wood_density,
            biomass_expansion=biomass_expansion,
            topology=topology,
            max_blocks=max_blocks,
        )
        schedule_map = load_schedule(schedule)
        evaluation = prepared.evaluate(
            schedule_map,
            horizon_years=years,
            fire=FireConfig(
                ignition_rate_per_fragment_year=ignition_rate,
                batch_fire=batch_fire,
                behaviour=behaviour,
            ),
            regeneration=RegenerationConfig(
                establishment_probability=establishment_probability,
                batch=batch_regeneration,
            ),
            batch_succession=batch_succession,
            eligibility=treatment_eligibility,
            seed=seed,
        )
    except (ManagementError, ProcessDatasetError, ValueError) as error:
        raise typer.BadParameter(str(error)) from error
    evaluation.write(output)
    evaluation.log.write(output / "process_events.json")
    burnable_area = sum(prepared.state.fragment_areas.values())
    try:
        regime = summarize_event_log(
            evaluation.log,
            years=years,
            burnable_area_ha=burnable_area,
            cell_size_ha=fire_cell_ha,
        )
        (output / "fire_regime.json").write_text(
            json.dumps(regime.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        historical_span: int | None = None
        if historical_fire_sizes is not None:
            historical, inferred = _load_fire_sizes(historical_fire_sizes)
            historical_span = historical_years if historical_years is not None else inferred
            if historical_span is None or historical_span <= 0:
                raise ValueError("historical fire sizes need a year column or --historical-years")
            target_area = burnable_area if historical_area_ha is None else historical_area_ha
            if target_area <= 0.0:
                raise ValueError("historical area must be positive")
            parameters = fire_regime_parameters(
                historical,
                years=float(historical_span),
                burnable_area_ha=target_area,
                cell_size_ha=fire_cell_ha,
            )
            rate = (
                parameters.ignition_rate if target_ignition_rate is None else target_ignition_rate
            )
            escape = (
                parameters.p_escape
                if target_escape_probability is None
                else target_escape_probability
            )
            if rate <= 0.0 or escape <= 0.0:
                raise ValueError("historical fire sizes need a positive ignition and escape rate")
            simulated = [size for record in regime.annual for size in record.sizes_ha]
            burn_rate = (
                parameters.empirical_burn_rate
                if empirical_burn_rate is None
                else empirical_burn_rate
            )
            diagnostics = fire_regime_diagnostics(
                burnable_area_ha=burnable_area,
                years=float(years),
                ignition_rate=rate,
                p_escape=escape,
                historical_sizes_ha=historical,
                simulated_sizes_ha=simulated,
                cell_size_ha=fire_cell_ha,
                empirical_burn_rate=burn_rate,
            )
            (output / "fire_regime_diagnostics.json").write_text(
                json.dumps(diagnostics.to_dict(), indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error
    metadata = {
        "dataset": str(dataset),
        "fragments": int(prepared.state.cohorts["fragment_id"].nunique()),
        "cohorts": len(prepared.state.cohorts),
        "blocks": len(prepared.block_fragments),
        "edges": len(prepared.edges),
        "volume_labels": list(prepared.volume_labels),
        "species": prepared.species,
        "species_composition": species_composition,
        "biomass_source": biomass_source,
        "wood_density_t_m3": wood_density,
        "biomass_expansion": biomass_expansion,
        "batch_succession": batch_succession,
        "batch_fire": batch_fire,
        "fire_cell_ha": fire_cell_ha,
        "fire_behaviour": (
            None
            if behaviour is None
            else {
                "fuel_type": behaviour.fuel_type,
                "ffmc": behaviour.ffmc,
                "bui": behaviour.bui,
                "wind_kmh": behaviour.wind_kmh,
                "wind_direction_deg": behaviour.wind_direction_deg,
                "slope_percent": behaviour.slope_percent,
                "aspect_deg": behaviour.aspect_deg,
                "time_step_min": behaviour.time_step_min,
                "fwi_scenario": fwi_scenario,
            }
        ),
        "historical_fire_sizes": (
            None if historical_fire_sizes is None else str(historical_fire_sizes)
        ),
        "historical_years": historical_span,
        "historical_area_ha": historical_area_ha,
        "batch_regeneration": batch_regeneration,
        "horizon_years": years,
        "seed": seed,
    }
    (output / "process_dataset.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary = evaluation.summary()
    if json_output:
        typer.echo(json.dumps(summary, indent=2, sort_keys=True))
        return
    table = Table(title="Process dataset run")
    table.add_row("dataset", str(dataset))
    table.add_row("fragments", str(metadata["fragments"]))
    table.add_row("cohorts", str(metadata["cohorts"]))
    table.add_row("blocks", str(metadata["blocks"]))
    table.add_row("fire edges", str(len(prepared.edges)))
    table.add_row("volume labels", ", ".join(prepared.volume_labels))
    table.add_row("events", str(len(evaluation.log.events)))
    table.add_row(
        "final offset",
        str(int(evaluation.accounts["offset"].max()) if len(evaluation.accounts) else 0),
    )
    for row in evaluation.accounts.itertuples(index=False):
        table.add_row(str(row.account), f"{float(str(row.value)):.6g}")
    print(table)
    print(f"wrote {output}")


@ecosystem_app.command("optimize")
def ecosystem_optimize(
    dataset: Path = typer.Option(
        ..., "--dataset", exists=True, file_okay=False, help="Compiled dataset directory."
    ),
    targets: Path = typer.Option(..., "--targets", exists=True, help="Targets YAML."),
    output: Path = typer.Option(..., "--output", "-o", help="Optimization output directory."),
    years: int = typer.Option(5, "--years", help="Process transitions."),
    max_iterations: int = typer.Option(1, "--max-iterations", help="Hill-climb rounds."),
    initial_schedule: Path | None = typer.Option(
        None, "--initial-schedule", exists=True, help="Optional starting schedule CSV."
    ),
    species: str = typer.Option("PL", "--species", help="Fallback species label."),
    species_composition: bool = typer.Option(
        True,
        "--species-composition/--no-species-composition",
        help="Use compiled species-proportion curves.",
    ),
    biomass_source: str = typer.Option(
        "auto", "--biomass-source", help="auto, feature, volume, or fixed."
    ),
    initial_biomass: float = typer.Option(
        100.0, "--initial-biomass", help="Fixed initial live biomass, t/ha."
    ),
    wood_density: float = typer.Option(
        0.5, "--wood-density", help="Wood density for volume conversion, t/m3."
    ),
    biomass_expansion: float = typer.Option(
        1.5, "--biomass-expansion", help="Biomass expansion factor."
    ),
    topology: Path | None = typer.Option(
        None, "--topology", exists=True, help="Block topology CSV for fire spread."
    ),
    ignition_rate: float = typer.Option(
        0.01, "--ignition-rate", help="Poisson ignitions per fragment-year."
    ),
    batch_fire: bool = typer.Option(
        True,
        "--batch-fire/--no-batch-fire",
        help="Aggregate fire mortality per year and apply it once.",
    ),
    batch_regeneration: bool = typer.Option(
        True,
        "--batch-regeneration/--no-batch-regeneration",
        help="Aggregate regeneration events per year.",
    ),
    establishment_probability: float = typer.Option(
        0.25, "--establishment-probability", help="Annual regeneration probability."
    ),
    allowed_offset_moves: bool = typer.Option(
        False, "--allow-offset-moves", help="Also move existing treatment offsets."
    ),
    max_blocks: int | None = typer.Option(
        None, "--max-blocks", help="Keep only this many blocks for a bounded run."
    ),
    seed: int = typer.Option(1, "--seed", help="Random-tape seed."),
    json_output: bool = typer.Option(False, "--json", help="Emit a stable JSON summary."),
) -> None:
    """Optimize a process schedule against target yield and risk accounts."""
    try:
        prepared = ProcessDataset.from_directory(
            dataset,
            species=species,
            species_composition=species_composition,
            biomass_source=biomass_source,
            initial_biomass_t_ha=initial_biomass,
            wood_density_t_m3=wood_density,
            biomass_expansion=biomass_expansion,
            topology=topology,
            max_blocks=max_blocks,
        )
        target_list = load_targets(targets)
        grammar = prepared.grammar(
            years,
            allow_offset_moves=allowed_offset_moves,
        )
        treatments = list(grammar.treatments)
        schedule = {} if initial_schedule is None else load_schedule(initial_schedule)
        initial = ProcessSearchCandidate(schedule_id(schedule), schedule)
        result = prepared.optimize(
            grammar,
            initial,
            horizon_years=years,
            targets=target_list,
            max_iterations=max_iterations,
            fire=FireConfig(
                ignition_rate_per_fragment_year=ignition_rate,
                batch_fire=batch_fire,
            ),
            regeneration=RegenerationConfig(
                establishment_probability=establishment_probability,
                batch=batch_regeneration,
            ),
            seed=seed,
        )
    except (ManagementError, ProcessDatasetError, ValueError) as error:
        raise typer.BadParameter(str(error)) from error
    result.write_estate_inputs(output)
    result.best.evaluation.log.write(output / "process_events.json")
    metadata = {
        "dataset": str(dataset),
        "fragments": len(prepared.state.cohorts["fragment_id"].unique()),
        "cohorts": len(prepared.state.cohorts),
        "blocks": len(prepared.block_fragments),
        "treatments": treatments,
        "horizon_years": years,
        "max_iterations": max_iterations,
        "batch_fire": batch_fire,
        "batch_regeneration": batch_regeneration,
        "seed": seed,
    }
    (output / "process_optimization_metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary = result.summary()
    if json_output:
        typer.echo(json.dumps(summary, indent=2, sort_keys=True))
        return
    table = Table(title="Process optimization")
    table.add_row("best candidate", str(summary["best_candidate"]))
    table.add_row("best objective", f"{float(str(summary['best_objective'])):.6g}")
    table.add_row("blocks", str(metadata["blocks"]))
    table.add_row("cohorts", str(metadata["cohorts"]))
    table.add_row("events", str(len(result.best.evaluation.log.events)))
    for row in result.best.evaluation.accounts.itertuples(index=False):
        table.add_row(str(row.account), f"{float(str(row.value)):.6g}")
    print(table)
    print(f"wrote {output}")


recovery_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Ingest a published post-fire recovery layer.",
)


@recovery_app.command("ingest")
def recovery_ingest(
    raster: Path = typer.Option(..., "--raster", exists=True, help="Recovery-rate GeoTIFF."),
    blocks: Path = typer.Option(..., "--blocks", exists=True, help="Block polygons."),
    output: Path = typer.Option(..., "--output", "-o", help="Block status CSV."),
    metadata: Path = typer.Option(..., "--metadata", help="Source metadata JSON."),
    summary: Path | None = typer.Option(None, "--summary", help="Optional summary CSV."),
    source_version: str = typer.Option(
        ..., "--source-version", help="Required source version or vintage."
    ),
    source_id: str = typer.Option("ntems-post-disturbance-recovery-rate", "--source-id"),
    method: str = typer.Option(
        "polygon", "--method", help="polygon or raster (raster is faster for full estates)."
    ),
    disturbance_years: str = typer.Option(
        "1986-2012", "--disturbance-years", help="Disturbance window."
    ),
    observation_years: str = typer.Option(
        "1985-2017", "--observation-years", help="Observation window."
    ),
    block_id_field: str | None = typer.Option(
        None, "--block-id-field", help="Block id column (default: auto-detect)."
    ),
    notes: str | None = typer.Option(None, "--notes"),
) -> None:
    """Summarize recovery classes at block polygons."""
    if method not in {"polygon", "raster"}:
        raise typer.BadParameter("--method must be 'polygon' or 'raster'")
    sampler = sample_recovery_raster if method == "polygon" else sample_recovery_rasterized
    try:
        status, source = sampler(
            raster,
            blocks,
            source_version=source_version,
            source_id=source_id,
            disturbance_years=disturbance_years,
            observation_years=observation_years,
            block_id_field=block_id_field,
            notes=notes,
        )
        write_recovery_status(status, source, output, metadata)
        if summary is not None:
            summarize_recovery_status(status).to_csv(summary, index=False)
    except RecoveryError as error:
        raise typer.BadParameter(str(error)) from error
    print(f"[bold green]Recovery status[/] {len(status)} blocks → {output}")


species_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Ingest and compare a species-composition layer.",
)


@species_app.command("fractions")
def species_fractions(
    table: Path = typer.Option(..., "--table", exists=True, help="CSV with species columns."),
    class_map: Path = typer.Option(..., "--class-map", exists=True, help="Class map CSV/JSON."),
    code_map: Path = typer.Option(..., "--code-map", exists=True, help="CSV vri_code,nfi_code."),
    output: Path = typer.Option(..., "--output", "-o", help="Long fraction CSV."),
    metadata: Path = typer.Option(..., "--metadata", help="Fraction metadata JSON."),
    summary: Path | None = typer.Option(None, "--summary", help="Optional block summary CSV."),
    source_version: str = typer.Option(
        ..., "--source-version", help="Required source version or vintage."
    ),
    source_id: str = typer.Option("bc-vri-species-fractions", "--source-id"),
    block_id_column: str = typer.Option("feature_id", "--block-id-column"),
    allow_missing: bool = typer.Option(
        False, "--allow-missing", help="Omit blocks with no species rows and list them."
    ),
) -> None:
    """Build a long fraction table from explicit species percentage columns."""
    frame = pd.read_csv(table)
    codes = pd.read_csv(code_map)
    if "vri_code" not in codes or "nfi_code" not in codes:
        raise typer.BadParameter("code map needs vri_code and nfi_code columns")
    mapping = {str(row.vri_code): int(str(row.nfi_code)) for row in codes.itertuples(index=False)}
    try:
        fractions, source = build_species_fractions(
            frame,
            class_map=read_class_map(class_map),
            code_map=mapping,
            source_id=source_id,
            source_version=source_version,
            block_id_column=block_id_column,
            allow_missing=allow_missing,
        )
        write_species_fractions(fractions, source, output, metadata)
        if summary is not None:
            summarize_species_fractions(fractions).to_csv(summary, index=False)
    except SpeciesError as error:
        raise typer.BadParameter(str(error)) from error
    print(f"[bold green]Species fractions[/] {len(fractions)} rows → {output}")


@species_app.command("ingest")
def species_ingest(
    raster: Path = typer.Option(..., "--raster", exists=True, help="Species GeoTIFF."),
    blocks: Path = typer.Option(..., "--blocks", exists=True, help="Block polygons."),
    class_map: Path = typer.Option(
        ..., "--class-map", exists=True, help="CSV/JSON class-code map."
    ),
    output: Path = typer.Option(..., "--output", "-o", help="Composition CSV."),
    metadata: Path = typer.Option(..., "--metadata", help="Source metadata JSON."),
    source_version: str = typer.Option(
        ..., "--source-version", help="Required source version or vintage."
    ),
    source_id: str = typer.Option("ntems-ca-tree-species-classification", "--source-id"),
    year: int = typer.Option(2022, "--year"),
    licence: str = typer.Option("Open Government Licence - Canada", "--licence"),
    block_id_field: str | None = typer.Option(
        None, "--block-id-field", help="Block id column (default: auto-detect)."
    ),
    notes: str | None = typer.Option(None, "--notes"),
) -> None:
    """Sample a dominant-species raster at block polygons."""
    try:
        composition, source = sample_species_raster(
            raster,
            blocks,
            read_class_map(class_map),
            source_version=source_version,
            source_id=source_id,
            year=year,
            licence=licence,
            block_id_field=block_id_field,
            notes=notes,
        )
        write_species_composition(composition, source, output, metadata)
    except SpeciesError as error:
        raise typer.BadParameter(str(error)) from error
    print(f"[bold green]Species composition[/] {len(composition)} rows → {output}")


@species_app.command("compare")
def species_compare(
    composition: Path = typer.Option(..., "--composition", exists=True),
    metadata: Path = typer.Option(..., "--metadata", exists=True),
    reference: Path = typer.Option(..., "--reference", exists=True),
    output: Path = typer.Option(..., "--output", "-o", help="Comparison CSV."),
    block_id_column: str = typer.Option("block_id", "--block-id-column"),
    reference_code_column: str = typer.Option("leading_species_code", "--reference-code-column"),
    summary: Path | None = typer.Option(None, "--summary", help="Optional JSON summary."),
) -> None:
    """Compare public leading species with a reference table."""
    try:
        table, _source = read_species_composition(composition, metadata)
        result = compare_leading_species(
            table,
            pd.read_csv(reference),
            block_id_column=block_id_column,
            reference_code_column=reference_code_column,
        )
    except SpeciesError as error:
        raise typer.BadParameter(str(error)) from error
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    report = summarize_comparison(result)
    if summary is not None:
        summary.parent.mkdir(parents=True, exist_ok=True)
        summary.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[bold green]Species comparison[/] {report} → {output}")


resilience_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Compare the descriptive resilience metrics of two runs.",
)


@resilience_app.command("compare")
def resilience_compare(
    run_a: Path = typer.Option(..., "--run-a", exists=True, file_okay=False),
    run_b: Path = typer.Option(..., "--run-b", exists=True, file_okay=False),
    output: Path = typer.Option(..., "--output", "-o", help="Comparison CSV."),
) -> None:
    """Compare the per-year resilience metrics of two simulated runs."""
    try:
        result = compare_resilience_runs(run_a, run_b)
    except ResilienceError as error:
        raise typer.BadParameter(str(error)) from error
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    print(f"[bold green]Resilience comparison[/] {len(result)} accounts → {output}")


shi_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Compute and compare the published structure habitat index.",
)


@shi_app.command("ingest")
def shi_ingest(
    metrics: Path = typer.Option(
        ...,
        "--metrics",
        exists=True,
        help="CSV with block_id and the three required ALS metrics.",
    ),
    output: Path = typer.Option(..., "--output", "-o", help="Stand table CSV."),
    metadata: Path = typer.Option(..., "--metadata", help="Source metadata JSON."),
    source_version: str = typer.Option(
        ..., "--source-version", help="Required source version or vintage."
    ),
    source_id: str = typer.Option(
        "coops-2016-structure-habitat", "--source-id", help="Product or workflow id."
    ),
    notes: str | None = typer.Option(None, "--notes", help="Optional provenance note."),
) -> None:
    """Compute the published index and write a stand table + provenance."""
    frame = pd.read_csv(metrics)
    try:
        stand = compute_structure_habitat(frame)
        source = make_source(source_id=source_id, source_version=source_version, notes=notes)
        write_structure_habitat(stand, source, output, metadata)
    except StructureHabitatError as error:
        raise typer.BadParameter(str(error)) from error
    print(f"[bold green]Structure habitat[/] {len(stand)} blocks → {output}")


@shi_app.command("diagnose")
def shi_diagnose(
    metrics: Path | None = typer.Option(
        None,
        "--metrics",
        exists=True,
        help="Metrics CSV (including a ws4 lidar canopy mapping) to inspect.",
    ),
    canopy_structure: Path | None = typer.Option(
        None,
        "--canopy-structure",
        exists=True,
        help="FEMIC canopy_structure.json to inspect.",
    ),
    output: Path | None = typer.Option(None, "--output", help="Optional JSON report."),
) -> None:
    """Report whether a table has the exact metrics the index requires."""
    if (metrics is None) == (canopy_structure is None):
        raise typer.BadParameter("supply exactly one of --metrics or --canopy-structure")
    if metrics is not None:
        columns = list(pd.read_csv(metrics, nrows=0).columns)
        report = diagnose_metrics(columns)
    else:
        payload = json.loads(canopy_structure.read_text(encoding="utf-8"))  # type: ignore[union-attr]
        report = diagnose_femic_canopy_structure(payload)
    text = json.dumps(report, indent=2, sort_keys=True)
    if output is None:
        typer.echo(text)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
        typer.echo(f"Wrote {output}")


@shi_app.command("compare")
def shi_compare(
    structure: Path = typer.Option(
        ..., "--structure", exists=True, help="Structure habitat stand table."
    ),
    dhi_values: Path = typer.Option(..., "--dhi-values", exists=True, help="DHI block values CSV."),
    output: Path = typer.Option(..., "--output", "-o", help="Comparison CSV."),
    dhi_bands: str = typer.Option("cum,min,var", "--dhi-bands", help="Comma-separated DHI bands."),
) -> None:
    """Compare structure components with DHI bands on common blocks."""
    try:
        result = compare_to_dhi(
            pd.read_csv(structure),
            pd.read_csv(dhi_values),
            dhi_bands=tuple(name.strip() for name in dhi_bands.split(",") if name.strip()),
        )
    except StructureHabitatError as error:
        raise typer.BadParameter(str(error)) from error
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    print(f"[bold green]DHI comparison[/] {len(result)} rows → {output}")


sdmd_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Filter a compiled dataset with stand density management constraints.",
)


@sdmd_app.command("validate")
def sdmd_validate(
    sdmd_dir: Path = typer.Option(..., "--sdmd-dir", exists=True, file_okay=False),
    au: str | None = typer.Option(None, "--au", help="One AU; default all"),
    initial_volume: float | None = typer.Option(
        None, "--initial-volume", help="AU initial volume, m3/ha"
    ),
    initial_volume_limit: float | None = typer.Option(
        None, "--initial-volume-limit", help="Highest supported initial volume, m3/ha"
    ),
) -> None:
    """Run the eight SDMD validation gates."""
    from .sdmd.api import SdmdApiError, SdmdStore
    from .sdmd.validation import validate_au

    try:
        store = SdmdStore.from_directory(sdmd_dir)
        au_ids = [au] if au is not None else [str(item["au_id"]) for item in store.aus()]
        failed = False
        for au_id in au_ids:
            report = validate_au(
                store,
                au_id,
                initial_volume_m3_ha=initial_volume,
                initial_volume_limit_m3_ha=initial_volume_limit,
            )
            table_view = Table(title=f"SDMD validation: {au_id} ({report.status})")
            table_view.add_column("gate")
            table_view.add_column("status")
            table_view.add_column("detail")
            for gate in report.gates:
                table_view.add_row(gate.gate, gate.status, gate.detail)
            print(table_view)
            failed = failed or report.status == "fail"
    except SdmdApiError as error:
        print(f"[red]{error}[/]")
        raise typer.Exit(code=1) from error
    if failed:
        raise typer.Exit(code=1)


@sdmd_app.command("filter-dataset")
def sdmd_filter_dataset(
    dataset: Path = typer.Option(..., "--dataset", exists=True, file_okay=False),
    out: Path = typer.Option(..., "--out", file_okay=False, help="Filtered dataset directory"),
    regimes: Path = typer.Option(..., "--regimes", exists=True, dir_okay=False),
    constraints: Path = typer.Option(..., "--constraints", exists=True, dir_okay=False),
    map_path: Path | None = typer.Option(
        None, "--map", exists=True, dir_okay=False, help="Optional track and treatment map"
    ),
    strict: bool = typer.Option(
        False, "--strict", help="Drop tracks and treatments that cannot be mapped"
    ),
) -> None:
    """Remove treatment rows that an AU constraint forbids."""
    from .sdmd.constraints import load_constraints
    from .sdmd.regimes import load_regime_library
    from .sdmd.solver import SdmdSolverError, filter_dataset, load_solver_map

    try:
        library = load_regime_library(pd.read_csv(regimes))
        limits = load_constraints(pd.read_csv(constraints))
        mapping = load_solver_map(map_path) if map_path is not None else None
        report = filter_dataset(dataset, out, library, limits, mapping=mapping, strict=strict)
    except (SdmdSolverError, ValueError) as error:
        print(f"[red]{error}[/]")
        raise typer.Exit(code=1) from error
    table_view = Table(title="SDMD option-space filter")
    for key in (
        "tracks_before",
        "tracks_after",
        "treatments_before",
        "treatments_after",
        "unmapped_tracks",
        "unmapped_treatments",
    ):
        table_view.add_row(key, str(report.to_dict()[key]))
    print(table_view)
    for item in report.dropped:
        reasons = item["reasons"]
        text = (
            "; ".join(str(reason) for reason in reasons)
            if isinstance(reasons, list)
            else str(reasons)
        )
        print(f"[yellow]drop track {item['track_id']}[/]: {text}")
    print(f"[bold green]Wrote[/] {out}")


dhi_app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Ingest Dynamic Habitat Index layers and attach them to blocks.",
)


@dhi_app.command("ingest")
def dhi_ingest(
    raster: Path = typer.Option(..., "--raster", exists=True, help="DHI GeoTIFF subset."),
    blocks: Path = typer.Option(
        ..., "--blocks", exists=True, help="Block polygons (GeoJSON/GPKG/shapefile)."
    ),
    output: Path = typer.Option(..., "--output", "-o", help="DHI block-values CSV."),
    metadata: Path = typer.Option(..., "--metadata", help="DHI source metadata JSON."),
    source_version: str = typer.Option(
        ..., "--source-version", help="Required DHI product/source version."
    ),
    source_id: str = typer.Option(
        "silvis-dhi-modis6.1-terra-ndvi-composite",
        "--source-id",
        help="DHI product identifier.",
    ),
    year_range: str = typer.Option(
        "2003-2022", "--year-range", help="Composite or annual year range."
    ),
    licence: str = typer.Option(
        "Public; no restrictions (SILVIS Lab)", "--licence", help="Source licence."
    ),
    band_names: str = typer.Option(
        "cum,min,var", "--band-names", help="Comma-separated DHI band names."
    ),
    scale: float = typer.Option(255.0, "--scale", help="Raster scale divisor (0-255 -> 0-1)."),
    resolution_m: float = typer.Option(
        500.0, "--resolution-m", help="Nominal source resolution in metres."
    ),
    block_id_field: str | None = typer.Option(
        None, "--block-id-field", help="Block id column (default: auto-detect)."
    ),
    retrieved_utc: str | None = typer.Option(
        None, "--retrieved-utc", help="Optional retrieval timestamp for provenance."
    ),
    notes: str | None = typer.Option(None, "--notes", help="Optional provenance note."),
) -> None:
    """Sample one DHI raster at block polygons and write values + metadata."""
    names = tuple(name.strip() for name in band_names.split(",") if name.strip())
    try:
        values, source = sample_dhi_raster(
            raster,
            blocks,
            source_version=source_version,
            source_id=source_id,
            year_range=year_range,
            licence=licence,
            band_names=names,
            scale=scale,
            resolution_m=resolution_m,
            block_id_field=block_id_field,
            retrieved_utc=retrieved_utc,
            notes=notes,
        )
        write_dhi_ingest(values, source, output, metadata)
    except DhiError as error:
        raise typer.BadParameter(str(error)) from error
    print(f"[bold green]DHI values[/] {len(values)} blocks, bands {', '.join(names)} → {output}")


@app.command("gpu-run")
def gpu_run(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(..., exists=True, help="Targets YAML"),
    seed_schedule: Path = typer.Option(..., exists=True, help="Initial schedule CSV"),
    table: Path = typer.Option(..., exists=True, help="Persisted effect table"),
    cache_dir: Path = typer.Option(
        Path("runtime/gpu-cache"), help="Simulator and candidate cache directory"
    ),
    out_dir: Path = typer.Option(Path("runtime/gpu-run"), help="Schedule output directory"),
    seeds: str = typer.Option("7", "--seeds", help="Comma-separated search seeds"),
    years: int = typer.Option(200, help="Simulation horizon in years"),
    population: int = typer.Option(64, help="Population size"),
    generations: int = typer.Option(1000, help="Generations per seed"),
    device: str = typer.Option("cuda", help="Torch device"),
    rebuild_caches: bool = typer.Option(
        False, "--rebuild-caches", help="Rebuild simulator and candidate caches"
    ),
    json_out: Path | None = typer.Option(None, help="Write the run record JSON here"),
) -> None:
    """Run the exact GPU population search, reusing persistent model caches."""
    try:
        seed_values = [int(value) for value in seeds.replace(",", " ").split()]
    except ValueError as error:
        raise typer.BadParameter("--seeds must be comma-separated integers") from error
    if not seed_values:
        raise typer.BadParameter("--seeds must contain at least one integer")

    from .opt.archive import write_schedule
    from .opt.candidate_cache import (
        load_or_build_candidates,
        load_or_build_simulator,
    )
    from .opt.engine import load_schedule_csv
    from .opt.gpu_effects import EffectTable
    from .opt.gpu_session import GpuSearchSession
    from .opt.incremental import IncrementalObjective
    from .opt.objective import load_targets

    started = time.perf_counter()
    optimizer = Optimizer.from_dataset(
        dataset,
        OptimizeConfig(years=years, targets_path=str(targets), iterations=1, threads=1),
    )
    target_list = load_targets(targets)
    initial = load_schedule_csv(seed_schedule)
    cache_dir.mkdir(parents=True, exist_ok=True)
    try:
        load_or_build_simulator(optimizer, cache_dir / "simulator.pkl", rebuild=rebuild_caches)
        candidates = load_or_build_candidates(
            optimizer, cache_dir / "candidates.pkl", rebuild=rebuild_caches
        )
        effect_table = EffectTable.load(table, device=device)
        session = GpuSearchSession(
            optimizer,
            IncrementalObjective(optimizer, target_list),
            effect_table,
            candidates=candidates,
            seed_schedule=initial,
            population=population,
            initial_seed=seed_values[0],
            random_fraction=0.05,
            initial_mutation_rate=0.02,
            mutation_rate=0.002,
            islands=1,
        )
    except RuntimeError as error:
        print(f"[red]{error}[/]")
        raise typer.Exit(code=1) from error
    session_started = time.perf_counter()
    out_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, object]] = []
    last_done = session_started
    for seed in seed_values:
        result = session.run(seed, generations, check=1)
        search_done = time.perf_counter()
        schedule_path = out_dir / f"seed-{seed}.csv"
        write_schedule(schedule_path, result.schedule)
        verifier = IncrementalObjective(optimizer, target_list)
        verifier.reset(result.schedule)
        verify_done = time.perf_counter()
        records.append(
            {
                "seed": seed,
                "schedule": str(schedule_path),
                "initial_objective": result.initial_objective,
                "device_objective": result.objective,
                "verified_objective": verifier.objective,
                "exact_match": math.isclose(
                    verifier.objective, result.objective, rel_tol=1e-9, abs_tol=1e-6
                ),
                "best_generation": result.best_generation,
                "evaluations": result.evaluations,
                "search_s": search_done - last_done,
                "verify_s": verify_done - search_done,
            }
        )
        last_done = verify_done
    payload = {
        "dataset": str(dataset),
        "targets": str(targets),
        "table": str(table),
        "cache_dir": str(cache_dir),
        "out_dir": str(out_dir),
        "years": years,
        "population": population,
        "generations": generations,
        "session_build_s": session_started - started,
        "total_s": time.perf_counter() - started,
        "runs": records,
    }
    summary = Table(title="GPU run")
    for key in ("session_build_s", "total_s"):
        summary.add_row(key, f"{payload[key]:.3f}")
    for record in records:
        summary.add_row(
            f"seed {record['seed']}",
            f"objective={record['verified_objective']} exact={record['exact_match']} "
            f"search={record['search_s']:.3f}s",
        )
    print(summary)
    if json_out is not None:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


@app.command("state-watch")
def state_watch(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(..., exists=True, help="Targets YAML"),
    candidate_index: Path | None = typer.Option(
        None, "--candidate-index", exists=True, help="Compact candidate index .npz"
    ),
    candidate_cache: Path | None = typer.Option(
        None, "--candidate-cache", exists=True, help="Treated candidate pickle cache"
    ),
    initial_schedule: Path | None = typer.Option(
        None, "--initial-schedule", exists=True, help="Initial schedule CSV"
    ),
    seed_state: Path | None = typer.Option(
        None, "--seed-state", exists=True, help="Cached resident seed-state .npz"
    ),
    write_seed_state: Path | None = typer.Option(
        None, "--write-seed-state", help="Write the seeded resident pages here"
    ),
    years: int = typer.Option(200, help="Simulation horizon"),
    period_width: int = typer.Option(10, help="Years per displayed period"),
    iterations: int = typer.Option(100000, help="SA iterations"),
    accounts: str = typer.Option("", "--accounts", help="Comma-separated watched accounts"),
    refresh: float = typer.Option(2.0, help="Seconds between live repaints"),
    plain: bool = typer.Option(False, "--plain", help="Print one final frame"),
    schedule_out: Path | None = typer.Option(None, help="Write final schedule CSV"),
    summary_out: Path | None = typer.Option(None, "--summary-out", help="Write exactness JSON"),
    lns_weight: float = typer.Option(0.2, help="Probability of a bounded LNS move"),
    lns_destroy: float = typer.Option(0.1, help="Fraction of assigned blocks destroyed"),
    lns_max_destroy: int = typer.Option(64, help="Maximum blocks destroyed"),
) -> None:
    """Watch the resident Model II state with a compact candidate index."""
    from .opt.engine import OptimizeConfig, Optimizer
    from .opt.incremental import IncrementalObjective
    from .opt.model2_index import CandidateIndex
    from .opt.model2_trajectory import BlockAccountState, TrackTrajectory, run_state_watch
    from .opt.objective import load_targets

    target_list = load_targets(targets)
    account_list = tuple(value.strip() for value in accounts.split(",") if value.strip())
    if not account_list:
        account_list = tuple(sorted({target.account for target in target_list}))
    optimizer = Optimizer.from_dataset(
        dataset,
        OptimizeConfig(years=years, targets_path=str(targets), iterations=1, threads=1),
    )
    trajectory = TrackTrajectory.build(optimizer.simulator(), years, account_list)
    state = BlockAccountState(
        trajectory,
        sorted(int(block) for block in optimizer.simulator().fragments["block_id"].unique()),
        account_list,
        years=years,
        period_width=period_width,
        skip_empty=seed_state is not None,
    )
    if candidate_index is None and candidate_cache is None:
        raise typer.BadParameter("provide --candidate-index or --candidate-cache")
    if candidate_index is not None:
        index: Any = CandidateIndex.load(candidate_index)
    else:
        import pickle

        with Path(candidate_cache).open("rb") as stream:  # type: ignore[arg-type]
            payload = pickle.load(stream)
        index = payload.get("candidates", payload) if isinstance(payload, dict) else payload
    initial = load_schedule_csv(initial_schedule) if initial_schedule is not None else None
    if seed_state is not None:
        state.load_seed(seed_state)
    elif write_seed_state is not None and initial is not None:
        state.set_schedule(initial)
        state.save_seed(write_seed_state)
        state._seed_loaded = True
    summary = run_state_watch(
        state,
        index,
        target_list,
        account_list,
        optimizer,
        iterations=iterations,
        period_width=period_width,
        refresh=refresh,
        plain=plain,
        schedule_out=schedule_out,
        initial=initial,
        lns_weight=lns_weight,
        lns_destroy=lns_destroy,
        lns_max_destroy=lns_max_destroy,
    )
    exact = IncrementalObjective(optimizer, target_list)
    exact.reset(summary["schedule"])
    exact_match = math.isclose(exact.objective, summary["objective"], rel_tol=1e-9, abs_tol=1e-6)
    if summary_out is not None:
        summary_out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            **{
                key: summary[key]
                for key in (
                    "objective",
                    "penalty",
                    "evaluations",
                    "iterations",
                    "blocks",
                    "elapsed",
                )
            },
            "verified_objective": exact.objective,
            "exact_match": exact_match,
            "schedule_out": str(schedule_out) if schedule_out is not None else None,
        }
        summary_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if not exact_match:
        raise typer.Exit(code=1)
    table = Table(title="State watch")
    for key in ("objective", "penalty", "evaluations", "iterations", "blocks", "elapsed"):
        table.add_row(key, str(summary[key]))
    table.add_row("verified_objective", str(exact.objective))
    print(table)


@app.command("scenario-profiles")
def scenario_profiles(
    profiles: Path = typer.Option(..., exists=True, help="Scenario-profile YAML library"),
    name: str | None = typer.Option(None, help="Profile to show; omit to list all"),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON"),
    shell: bool = typer.Option(False, "--shell", help="Emit shell exports for one profile"),
) -> None:
    """List or show named scenario profiles.

    Parameters
    ----------
    profiles : pathlib.Path
        Profile-library YAML.
    name : str or None
        Profile to show; None lists all profiles.
    json_output : bool
        Emit machine-readable JSON.
    shell : bool
        Emit shell exports for one profile.
    """
    from .opt.scenario_profiles import ProfileError, get_profile, load_profiles

    try:
        loaded = load_profiles(profiles)
        selected = get_profile(loaded, name) if name is not None else None
    except ProfileError as error:
        print(f"[red]{error}[/]")
        raise typer.Exit(code=1) from error
    if shell:
        if selected is None:
            print("[red]--shell requires --name[/]")
            raise typer.Exit(code=2)
        sys.stdout.write(f"export TARGETS={shlex.quote(str(selected.targets))}\n")
        sys.stdout.write("export ACCOUNTS=" + shlex.quote(",".join(selected.accounts)) + "\n")
        if selected.schedule_out is not None:
            sys.stdout.write(
                "export SCHEDULE_OUT=" + shlex.quote(str(selected.schedule_out)) + "\n"
            )
        return
    if selected is not None:
        if json_output:
            sys.stdout.write(json.dumps(selected.as_dict(), indent=2) + "\n")
            return
        table = Table(title=f"Scenario profile: {selected.name}")
        for key, value in selected.as_dict().items():
            table.add_row(key, str(value))
        print(table)
        return
    rows = [profile.as_dict() for profile in loaded.values()]
    if json_output:
        sys.stdout.write(json.dumps(rows, indent=2) + "\n")
        return
    table = Table(title="Scenario profiles")
    table.add_column("name")
    table.add_column("targets")
    table.add_column("accounts")
    table.add_column("description")
    for row in rows:
        table.add_row(
            str(row["name"]),
            str(row["targets"]),
            ",".join(row["accounts"]),
            str(row["description"]),
        )
    print(table)


@app.command("gpu-watch")
def gpu_watch(
    dataset: Path = typer.Option(..., exists=True, help="Compiled dataset directory"),
    targets: Path = typer.Option(..., exists=True, help="Targets YAML"),
    seed_schedule: Path = typer.Option(..., exists=True, help="Initial schedule CSV"),
    table: Path = typer.Option(..., exists=True, help="Persisted effect table"),
    factorized: Path | None = typer.Option(
        None,
        "--factorized",
        exists=True,
        help="Optional persisted factorized descriptor archive for display cells",
    ),
    factorized_cache: Path | None = typer.Option(
        None,
        "--factorized-cache",
        help="Optional persisted padded-tensor cache; created on first use",
    ),
    cache_dir: Path = typer.Option(
        Path("runtime/gpu-cache"), help="Simulator/candidate cache directory"
    ),
    accounts: str = typer.Option(
        "", "--accounts", help="Comma-separated watched accounts; defaults to target accounts"
    ),
    years: int = typer.Option(200, help="Simulation horizon in years"),
    period_width: int = typer.Option(10, help="Years per displayed period"),
    population: int = typer.Option(64, help="Population size"),
    generations: int = typer.Option(1000, help="Generations to run"),
    seed: int = typer.Option(7, help="Population seed"),
    device: str = typer.Option("cuda", help="Torch device"),
    refresh: float = typer.Option(2.0, help="Seconds between live repaints"),
    plain: bool = typer.Option(False, "--plain", help="Print one final frame"),
    rebuild_caches: bool = typer.Option(
        False, "--rebuild-caches", help="Rebuild simulator/candidate caches"
    ),
    schedule_out: Path | None = typer.Option(None, help="Write the final schedule CSV here"),
) -> None:
    """Watch the GPU population's exact target windows generation by generation."""
    import pickle

    import torch

    from .opt.candidate_cache import (
        CompactCandidates,
        load_or_build_candidates,
        load_or_build_simulator,
    )
    from .opt.engine import load_schedule_csv
    from .opt.factorized_effects import FactorizedAccountSet, FactorizedEffectArrays
    from .opt.gpu_effects import EffectTable
    from .opt.gpu_ga import GenomePopulation
    from .opt.gpu_watch import run_gpu_watch
    from .opt.incremental import IncrementalObjective
    from .opt.objective import load_targets

    target_list = load_targets(targets)
    account_list = tuple(value.strip() for value in accounts.split(",") if value.strip())
    if not account_list:
        account_list = tuple(sorted({target.account for target in target_list}))
    schedule_cache = Path(str(seed_schedule) + ".pkl")
    schedule_stat = seed_schedule.stat()
    if schedule_cache.is_file():
        try:
            with schedule_cache.open("rb") as stream:
                cached_schedule = pickle.load(stream)
            if (
                cached_schedule.get("source") == str(seed_schedule)
                and cached_schedule.get("mtime_ns") == schedule_stat.st_mtime_ns
                and cached_schedule.get("size") == schedule_stat.st_size
            ):
                initial = cached_schedule["schedule"]
            else:
                initial = None
        except (OSError, pickle.UnpicklingError, EOFError):
            initial = None
    else:
        initial = None
    base_cache = table.with_name(table.name + ".base.pt")
    base_totals = None
    if base_cache.is_file():
        try:
            base_totals = torch.load(base_cache, map_location=device, weights_only=True)
        except (OSError, RuntimeError):
            base_totals = None
    try:
        optimizer = Optimizer.from_dataset(
            dataset,
            OptimizeConfig(years=years, targets_path=str(targets), iterations=1, threads=1),
        )
        load_or_build_simulator(optimizer, cache_dir / "simulator.pkl", rebuild=rebuild_caches)
        candidates: Any
        compact_path = cache_dir / "candidates-compact.npz"
        if compact_path.is_file() and not rebuild_caches:
            candidates = CompactCandidates.load(compact_path)
        else:
            candidates = load_or_build_candidates(
                optimizer, cache_dir / "candidates.pkl", rebuild=rebuild_caches
            )
        effect_table = EffectTable.load(table, device=device)
        factorized_accounts = None
        if factorized_cache is not None and factorized is None:
            raise ValueError("--factorized-cache requires --factorized")
        if factorized is not None:
            import numpy as np

            if factorized_cache is not None and factorized_cache.is_file():
                factorized_accounts = FactorizedAccountSet.load_cache(
                    factorized_cache,
                    optimizer.simulator(),
                    device=device,
                )
            else:
                arrays = FactorizedEffectArrays.load(factorized)
                factorized_accounts = FactorizedAccountSet.from_arrays(
                    arrays,
                    optimizer.simulator(),
                    years=years,
                    device=device,
                )
                if factorized_cache is not None:
                    factorized_accounts.save_cache(factorized_cache)
            if not np.array_equal(
                np.asarray(effect_table.blocks, dtype=np.int64),
                np.asarray(factorized_accounts.blocks, dtype=np.int64),
            ):
                raise ValueError("factorized archive blocks do not match the effect table")
        if initial is None:
            initial = load_schedule_csv(seed_schedule)
            with schedule_cache.open("wb") as stream:
                pickle.dump(
                    {
                        "source": str(seed_schedule),
                        "mtime_ns": schedule_stat.st_mtime_ns,
                        "size": schedule_stat.st_size,
                        "schedule": initial,
                    },
                    stream,
                    protocol=pickle.HIGHEST_PROTOCOL,
                )
        population_instance = GenomePopulation(
            optimizer,
            IncrementalObjective(optimizer, []),
            effect_table,
            population=population,
            seed=seed,
            seed_schedule=initial,
            candidates=candidates,
            base_totals=base_totals,
            factorized=factorized_accounts,
            random_fraction=0.05,
            initial_mutation_rate=0.02,
            mutation_rate=0.002,
            islands=1,
        )
        population_instance.update_targets(target_list)
        if base_totals is None:
            torch.save(population_instance.base_totals.detach().cpu(), base_cache)
        summary = run_gpu_watch(
            population_instance,
            target_list,
            account_list,
            generations=generations,
            period_width=period_width,
            refresh=refresh,
            plain=plain,
            schedule_out=schedule_out,
            targets_path=targets,
        )
    except RuntimeError as error:
        print(f"[red]{error}[/]")
        raise typer.Exit(code=1) from error
    table_view = Table(title="GPU watch")
    for key in ("objective", "penalty", "evaluations", "generations", "blocks", "elapsed"):
        table_view.add_row(key, str(summary[key]))
    print(table_view)


app.add_typer(ecosystem_app, name="ecosystem")
app.add_typer(recovery_app, name="recovery")
app.add_typer(species_app, name="species")
app.add_typer(resilience_app, name="resilience")
app.add_typer(shi_app, name="shi")
app.add_typer(dhi_app, name="dhi")
app.add_typer(sdmd_app, name="sdmd")
app.add_typer(hydrology_app, name="hydrology")

if __name__ == "__main__":
    app()

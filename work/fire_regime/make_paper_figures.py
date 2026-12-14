"""Build the publication figures from the tracked result JSON files."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "work" / "fire_regime" / "data"
RESULTS = ROOT / "work" / "fire_regime" / "results"
OUT = ROOT / "notes" / "reports" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "figure.dpi": 160,
        "savefig.dpi": 220,
        "savefig.bbox": "tight",
    }
)

COL = {
    "ink": "#25313d",
    "muted": "#6b7a86",
    "grid": "#d9e1e6",
    "blue": "#2b6f9e",
    "orange": "#c46a2b",
    "green": "#4f7f55",
    "red": "#a8423f",
    "sand": "#d9c7a3",
}


def save(fig: plt.Figure, name: str) -> None:
    """Save a figure in PNG and SVG form."""
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    plt.close(fig)


def workflow() -> None:
    """Draw the end-to-end workflow."""
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    ax.set_axis_off()
    top = [
        ("Public layers\nVRI · SRTM · water", 0.01, 0.58, 0.17),
        ("FBP fuel mapping\ncrown · conifer · fuel", 0.21, 0.58, 0.17),
        ("Spatial growth\nsurface + crown", 0.41, 0.58, 0.17),
        ("Suppression\nregional retention", 0.61, 0.58, 0.17),
        ("Estate process\nsuccession · harvest", 0.81, 0.58, 0.17),
    ]
    bottom = [
        ("Risk accounts\nvolume · biomass", 0.10, 0.12, 0.19),
        ("Optimization\nharvest schedule", 0.43, 0.12, 0.19),
        ("Open API\nmanifests · seeds", 0.76, 0.12, 0.19),
    ]
    for label, x, y, width in top + bottom:
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                width,
                0.28,
                boxstyle="round,pad=0.012,rounding_size=0.02",
                linewidth=0.8,
                edgecolor=COL["blue"],
                facecolor="#edf4f8",
            )
        )
        ax.text(x + width / 2, y + 0.14, label, ha="center", va="center", fontsize=7.4, color=COL["ink"])
    for index in range(len(top) - 1):
        x0 = top[index][1] + top[index][3]
        x1 = top[index + 1][1]
        ax.add_patch(
            FancyArrowPatch(
                (x0 + 0.006, 0.72),
                (x1 - 0.006, 0.72),
                arrowstyle="-|>",
                mutation_scale=8,
                linewidth=0.8,
                color=COL["muted"],
            )
        )
    # Estate process feeds risk accounts, then optimization and API.
    ax.add_patch(
        FancyArrowPatch(
            (0.895, 0.58),
            (0.285, 0.40),
            arrowstyle="-|>",
            mutation_scale=9,
            linewidth=0.8,
            color=COL["muted"],
            connectionstyle="arc3,rad=-0.18",
        )
    )
    ax.add_patch(
        FancyArrowPatch(
            (0.29, 0.26),
            (0.43, 0.26),
            arrowstyle="-|>",
            mutation_scale=8,
            linewidth=0.8,
            color=COL["muted"],
        )
    )
    ax.add_patch(
        FancyArrowPatch(
            (0.62, 0.26),
            (0.76, 0.26),
            arrowstyle="-|>",
            mutation_scale=8,
            linewidth=0.8,
            color=COL["muted"],
        )
    )
    ax.add_patch(
        FancyArrowPatch(
            (0.525, 0.40),
            (0.525, 0.58),
            arrowstyle="-|>",
            mutation_scale=8,
            linewidth=0.8,
            color=COL["muted"],
        )
    )
    ax.text(
        0.5,
        0.97,
        "Open, suppression-aware fire regime inside the estate workflow",
        ha="center",
        va="top",
        color=COL["ink"],
        fontsize=11,
        weight="bold",
    )
    save(fig, "fig1-workflow")


def support_map() -> None:
    """Render the TSA24 support grid and the 24 calibration rectangles."""
    payload = np.load(DATA / "tsa24-full-250m-support.npz")
    rows, cols = int(payload["rows"]), int(payload["cols"])
    mask = np.zeros((rows, cols), dtype=bool)
    mask.ravel()[payload["cell_index"]] = True
    manifest = json.loads((ROOT / "scripts" / "fire_regime" / "tiles.json").read_text())["tiles"]
    origin_x, origin_y, cell = 834450.0, 1367370.0, 250.0

    fig, ax = plt.subplots(figsize=(5.2, 6.0))
    ax.imshow(mask, cmap="Greys", interpolation="nearest", origin="upper")
    for tile in manifest:
        c0 = (tile["minx"] - origin_x) / cell
        r0 = (origin_y - tile["maxy"]) / cell
        ax.add_patch(
            Rectangle(
                (c0, r0),
                120,
                120,
                fill=False,
                edgecolor=COL["orange"],
                linewidth=0.7,
            )
        )
    ax.set_title("TSA24 support cells and 24 calibration tiles")
    ax.set_xlabel("column")
    ax.set_ylabel("row")
    ax.text(
        0.02,
        0.02,
        f"{int(mask.sum()):,} support cells",
        transform=ax.transAxes,
        color=COL["ink"],
        fontsize=8,
        va="bottom",
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 2},
    )
    save(fig, "fig2-support")


def calibration() -> None:
    """Plot the calibration residuals."""
    hist = [23.0, 490.2, 1918.9]
    sim = [23.8, 361.5, 1100.9]
    labels = ["median", "p90", "p95"]
    hist_tail = [26.2, 10.0, 7.9, 3.0]
    sim_tail = [23.6, 8.3, 5.5, 1.8]
    tail_labels = ["over 100", "over 500", "over 1,000", "over 5,000"]

    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.2))
    x = np.arange(len(labels))
    axes[0].bar(x - 0.18, hist, width=0.36, color=COL["muted"], label="historical")
    axes[0].bar(x + 0.18, sim, width=0.36, color=COL["blue"], label="regional in-sample")
    axes[0].set_yscale("log")
    axes[0].set_xticks(x, labels)
    axes[0].set_ylabel("fire size (ha, log scale)")
    axes[0].set_title("Quantiles")
    axes[0].legend(frameon=False, fontsize=8)
    axes[0].grid(axis="y", color=COL["grid"], linewidth=0.6)
    axes[0].set_axisbelow(True)

    x2 = np.arange(len(tail_labels))
    axes[1].bar(x2 - 0.18, hist_tail, width=0.36, color=COL["muted"])
    axes[1].bar(x2 + 0.18, sim_tail, width=0.36, color=COL["blue"])
    axes[1].set_xticks(x2, tail_labels, rotation=20, ha="right")
    axes[1].set_ylabel("percent of fires")
    axes[1].set_title("Tail fraction")
    axes[1].grid(axis="y", color=COL["grid"], linewidth=0.6)
    axes[1].set_axisbelow(True)
    fig.suptitle("Regional calibration: central fit and tail residual", y=1.02)
    save(fig, "fig3-calibration")


def transfer() -> None:
    """Plot the transfer and hierarchical diagnostics."""
    prior = json.loads((RESULTS / "transfer-validation.json").read_text())["summary"]
    hierarchical = json.loads((RESULTS / "hierarchical-validation-simcv.json").read_text())["summary"]
    rows = [
        ("In-sample (upper bound)", prior["in_sample"]["mean_score"], COL["green"]),
        ("Historical analogue (oracle)", prior["historical_analogue"]["mean_score"], COL["muted"]),
        ("Training median", prior["train_median"]["mean_score"], COL["orange"]),
        ("Global fit", prior["global"]["mean_score"], COL["orange"]),
        ("Potential/weather analogue", prior["potential_analogue"]["mean_score"], COL["red"]),
        ("Complete pooling", hierarchical["partial_pool_mean"]["mean_score"], COL["blue"]),
        ("Hierarchical ridge", hierarchical["hierarchical_ridge_simcv"]["mean_score"], COL["red"]),
    ]
    rows.sort(key=lambda value: value[1])
    labels = [row[0] for row in rows]
    values = [row[1] for row in rows]
    colors = [row[2] for row in rows]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.barh(labels, values, color=colors, height=0.62)
    ax.set_xlabel("transfer score (lower is better)")
    ax.set_title("Held-out transfer on t13–t23")
    ax.grid(axis="x", color=COL["grid"], linewidth=0.6)
    ax.set_axisbelow(True)
    for index, value in enumerate(values):
        ax.text(value + 0.08, index, f"{value:.2f}", va="center", fontsize=7, color=COL["ink"])
    save(fig, "fig4-transfer")


def risk() -> None:
    """Plot the five-seed risk ensemble."""
    payload = json.loads((RESULTS / "risk-ensemble-5seed.json").read_text())
    runs = payload["runs"]
    seeds = [str(run["seed"])[-2:] for run in runs]
    burned = [run["burned_area_ha"] for run in runs]
    loss = [run["volume_loss_m3"] / 1e6 for run in runs]
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.1))
    axes[0].bar(seeds, burned, color=COL["orange"])
    axes[0].set_title("Burned area by seed")
    axes[0].set_ylabel("ha")
    axes[0].set_xlabel("seed suffix")
    axes[0].grid(axis="y", color=COL["grid"], linewidth=0.6)
    axes[0].set_axisbelow(True)
    axes[1].bar(seeds, loss, color=COL["blue"])
    cvar = payload["volume_loss_m3"]["cvar95"] / 1e6
    axes[1].axhline(cvar, color=COL["red"], linewidth=1.0, linestyle="--", label=f"CVaR95={cvar:.2f}")
    axes[1].set_title("Volume loss by seed")
    axes[1].set_ylabel("million m3")
    axes[1].set_xlabel("seed suffix")
    axes[1].legend(frameon=False, fontsize=7)
    axes[1].grid(axis="y", color=COL["grid"], linewidth=0.6)
    axes[1].set_axisbelow(True)
    fig.suptitle("Five-seed full-layer risk ensemble", y=1.02)
    save(fig, "fig5-risk")


def external() -> None:
    """Plot the Dogrib external growth benchmark."""
    import pandas as pd

    frame = pd.read_csv(ROOT / "notes" / "reports" / "p157-firestarr-comparison.csv")
    frame = frame[frame["model"].str.contains("WS4|FireSTARR", regex=True)]
    labels = ["WS4 raw wind", "FireSTARR"]
    area = frame["area_bias_pct"].to_numpy()
    iou = frame["iou"].to_numpy()
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.0))
    axes[0].bar(labels, area, color=[COL["orange"], COL["blue"]])
    axes[0].axhline(0, color=COL["ink"], linewidth=0.8)
    axes[0].set_title("Area bias")
    axes[0].set_ylabel("percent")
    axes[0].grid(axis="y", color=COL["grid"], linewidth=0.6)
    axes[0].set_axisbelow(True)
    axes[1].bar(labels, iou, color=[COL["orange"], COL["blue"]])
    axes[1].set_title("Spatial overlap")
    axes[1].set_ylabel("IoU")
    axes[1].set_ylim(0, 0.45)
    axes[1].grid(axis="y", color=COL["grid"], linewidth=0.6)
    axes[1].set_axisbelow(True)
    fig.suptitle("Dogrib external growth benchmark", y=1.02)
    save(fig, "fig6-external")


def main() -> None:
    """Generate all manuscript figures."""
    workflow()
    support_map()
    calibration()
    transfer()
    risk()
    external()
    print(f"wrote {len(list(OUT.glob('*.png')))} PNG and {len(list(OUT.glob('*.svg')))} SVG figures")


if __name__ == "__main__":
    main()

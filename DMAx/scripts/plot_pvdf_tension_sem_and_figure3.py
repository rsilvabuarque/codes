#!/usr/bin/env python3
"""Refresh PVDF tension tan(delta) plots and make Figure-3-style spectra."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator


ROOT = Path(__file__).resolve().parents[2]
KELVIN_TO_CELSIUS_OFFSET = 273.15
TENSION_SWEEPS = [
    ROOT / "DMAx2_full_runs/PVDF_10x100_20260516/06_tension_glass_transition_25GHz",
    ROOT / "DMAx2_full_runs/PVDF_100x10_20260516/06_tension_glass_transition_25GHz",
    ROOT
    / "DMAx2_full_runs/PVDF_larger_2chain_20260520_OPLSAA_tension/06_tension_glass_transition_25GHz",
]

STRUCTURE_LABELS = {
    "PVDF_10x100_20260516": "PVDF 10x100",
    "PVDF_100x10_20260516": "PVDF 100x10",
    "PVDF_larger_2chain_20260520_OPLSAA_tension": "PVDF 2chain-1600mer (19216 atoms)",
}

METRICS = {
    "storage_modulus_MPa": {
        "label": "Storage modulus",
        "ylabel": "Modulus (MPa)",
        "color": "#4c78a8",
        "marker": "o",
    },
    "loss_modulus_MPa": {
        "label": "Loss modulus",
        "ylabel": "Modulus (MPa)",
        "color": "#f58518",
        "marker": "s",
    },
    "tan_delta": {
        "label": "Loss tangent",
        "ylabel": "tan(delta)",
        "color": "#54a24b",
        "marker": "^",
    },
}


def dense_curve(x: np.ndarray, y: np.ndarray, n_points: int = 500) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(x)
    x_sorted = x[order]
    y_sorted = y[order]
    unique_x, unique_idx = np.unique(x_sorted, return_index=True)
    unique_y = y_sorted[unique_idx]
    if len(unique_x) < 3:
        return unique_x, unique_y
    x_dense = np.linspace(float(unique_x.min()), float(unique_x.max()), n_points)
    return x_dense, PchipInterpolator(unique_x, unique_y, extrapolate=False)(x_dense)


def style_axes(ax) -> None:
    ax.grid(True, color="#dddddd", linewidth=0.7, alpha=0.85)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def load_plot_data(sweep_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    long_df = pd.read_csv(sweep_dir / "pvdf_dma_gt_smoothed_sweeps_with_error_sem.csv")
    summary_df = pd.read_csv(sweep_dir / "pvdf_dma_gt_smoothed_sweep_error_summary.csv")
    return long_df, summary_df


def structure_label(sweep_dir: Path) -> str:
    run_name = sweep_dir.parents[0].name
    if run_name in STRUCTURE_LABELS:
        return STRUCTURE_LABELS[run_name]
    return run_name.replace("_20260516", "").replace("_", " ")


def sem_note(n_replicates: int) -> str:
    return f"Band: Standard Error of the Mean (SEM)\nSEM = s / sqrt(n), n = {n_replicates} replicates"


def convert_temperature(temperature_k: np.ndarray | float, x_units: str) -> np.ndarray | float:
    if x_units == "celsius":
        return temperature_k - KELVIN_TO_CELSIUS_OFFSET
    return temperature_k


def temperature_xlabel(x_units: str) -> str:
    if x_units == "celsius":
        return "Temperature (deg C)"
    return "Temperature (K)"


def temperature_suffix(x_units: str) -> str:
    if x_units == "celsius":
        return "_celsius"
    return ""


def temperature_label(value: float, x_units: str) -> str:
    if x_units == "celsius":
        return f"{value:.2f} deg C"
    return f"{value:.2f} K"


def plot_tan_delta(sweep_dir: Path, long_df: pd.DataFrame, summary_df: pd.DataFrame, x_units: str = "kelvin") -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    d = long_df[long_df["metric"] == "tan_delta"].sort_values("temperature_K")
    summary = summary_df[summary_df["metric"] == "tan_delta"].iloc[0]
    x = convert_temperature(d["temperature_K"].to_numpy(float), x_units)
    raw = d["raw_value"].to_numpy(float)
    smooth = d["smoothed_value"].to_numpy(float)
    sem = float(summary["error_sem"])
    n_replicates = int(summary["error_replicates"])
    experimental_tg = float(convert_temperature(float(summary["experimental_tg_k"]), x_units))
    color = METRICS["tan_delta"]["color"]
    x_dense, y_dense = dense_curve(x, smooth)

    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.fill_between(
        x_dense,
        y_dense - sem,
        y_dense + sem,
        color=color,
        alpha=0.18,
        linewidth=0,
        label="+/- Standard Error of the Mean (SEM)",
    )
    ax.plot(x_dense, y_dense, color=color, linewidth=2.2, label="Smoothed curve")
    ax.scatter(x, raw, s=24, color="#4b5563", alpha=0.62, linewidth=0, label="Observed points")
    ax.axvline(
        experimental_tg,
        color="#dc2626",
        linestyle="-.",
        linewidth=1.15,
        label=f"Experimental Tg {temperature_label(experimental_tg, x_units)}",
    )
    ax.text(
        0.01,
        0.02,
        sem_note(n_replicates),
        transform=ax.transAxes,
        fontsize=8.5,
        color="#374151",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#d1d5db", "alpha": 0.88},
    )
    ax.set_title(f"{structure_label(sweep_dir)} OPLS tension DMA-GT: Loss Tangent vs Temperature")
    ax.set_xlabel(temperature_xlabel(x_units))
    ax.set_ylabel("tan(delta)")
    style_axes(ax)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    path = sweep_dir / f"plots/smoothed_tan_delta_vs_temperature_error_sem{temperature_suffix(x_units)}.png"
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def plot_figure3_style(sweep_dir: Path, long_df: pd.DataFrame, summary_df: pd.DataFrame, x_units: str = "kelvin") -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax2 = ax.twinx()

    for metric in ["storage_modulus_MPa", "loss_modulus_MPa"]:
        spec = METRICS[metric]
        d = long_df[long_df["metric"] == metric].sort_values("temperature_K")
        summary = summary_df[summary_df["metric"] == metric].iloc[0]
        x = convert_temperature(d["temperature_K"].to_numpy(float), x_units)
        smooth = d["smoothed_value"].to_numpy(float)
        raw = d["raw_value"].to_numpy(float)
        sem = float(summary["error_sem"])
        x_dense, y_dense = dense_curve(x, smooth)
        ax.fill_between(x_dense, y_dense - sem, y_dense + sem, color=spec["color"], alpha=0.12, linewidth=0)
        ax.plot(x_dense, y_dense, color=spec["color"], linewidth=2.0, label=spec["label"])
        ax.scatter(x, raw, s=16, color=spec["color"], alpha=0.35, linewidth=0)

    spec = METRICS["tan_delta"]
    d = long_df[long_df["metric"] == "tan_delta"].sort_values("temperature_K")
    summary = summary_df[summary_df["metric"] == "tan_delta"].iloc[0]
    x = convert_temperature(d["temperature_K"].to_numpy(float), x_units)
    smooth = d["smoothed_value"].to_numpy(float)
    raw = d["raw_value"].to_numpy(float)
    sem = float(summary["error_sem"])
    n_replicates = int(summary["error_replicates"])
    experimental_tg = float(convert_temperature(float(summary["experimental_tg_k"]), x_units))
    x_dense, y_dense = dense_curve(x, smooth)
    ax2.fill_between(x_dense, y_dense - sem, y_dense + sem, color=spec["color"], alpha=0.13, linewidth=0)
    ax2.plot(x_dense, y_dense, color=spec["color"], linewidth=2.0, linestyle="--", label=spec["label"])
    ax2.scatter(x, raw, s=16, color=spec["color"], alpha=0.35, linewidth=0)

    ax.axvline(
        experimental_tg,
        color="#dc2626",
        linestyle="-.",
        linewidth=1.15,
        label=f"Experimental Tg {temperature_label(experimental_tg, x_units)}",
    )
    ax.text(
        0.01,
        0.02,
        sem_note(n_replicates),
        transform=ax.transAxes,
        fontsize=8.5,
        color="#374151",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#d1d5db", "alpha": 0.88},
    )
    ax.set_title(f"{structure_label(sweep_dir)} high-frequency viscoelastic spectra at 25 GHz")
    ax.set_xlabel(temperature_xlabel(x_units))
    ax.set_ylabel("Storage and loss modulus (MPa)")
    ax2.set_ylabel("Loss tangent, tan(delta)")
    style_axes(ax)
    ax2.grid(False)
    ax2.spines["top"].set_visible(False)
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, frameon=False, fontsize=9, loc="best")
    fig.tight_layout()
    path = sweep_dir / f"plots/figure3_style_storage_loss_tan_delta_vs_temperature_error_sem{temperature_suffix(x_units)}.png"
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def update_markdown(sweep_dir: Path, combined_plots: list[Path], tan_delta_plots: list[Path]) -> None:
    md_path = sweep_dir / "pvdf_smoothed_mechanical_temperature_plots.md"
    if not md_path.exists():
        return
    text = md_path.read_text(encoding="utf-8")
    note = (
        "\nSEM definition used in updated tension plots: "
        "Standard Error of the Mean (SEM), with `SEM = s / sqrt(n)` where `s` is the sample standard deviation "
        "of the replicate values and `n` is the replicate count.\n"
    )
    plot_lines = [f"- `plots/{path.name}`" for path in [*tan_delta_plots, *combined_plots]]
    if "SEM definition used in updated tension plots" not in text:
        text += note
    missing_lines = [line for line in plot_lines if line not in text]
    if missing_lines:
        text += "\nUpdated tension plot variants:\n\n" + "\n".join(missing_lines) + "\n"
    md_path.write_text(text, encoding="utf-8")


def main() -> None:
    for sweep_dir in TENSION_SWEEPS:
        long_df, summary_df = load_plot_data(sweep_dir)
        tan_paths = [
            plot_tan_delta(sweep_dir, long_df, summary_df, "kelvin"),
            plot_tan_delta(sweep_dir, long_df, summary_df, "celsius"),
        ]
        combined_paths = [
            plot_figure3_style(sweep_dir, long_df, summary_df, "kelvin"),
            plot_figure3_style(sweep_dir, long_df, summary_df, "celsius"),
        ]
        update_markdown(sweep_dir, combined_paths, tan_paths)
        for path in [*tan_paths, *combined_paths]:
            print(path)


if __name__ == "__main__":
    main()

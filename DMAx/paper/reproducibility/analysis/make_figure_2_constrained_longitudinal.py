#!/usr/bin/env python
"""Build Figure 2 from the fixed-lateral constrained longitudinal response."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.colors as mpl_colors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/global/cfs/cdirs/m5056/rsb/2026/DMAx")
OUT = ROOT / "for_chat_gpt/revision_vF2/implementation"
FIGURES = OUT / "figures"
TABLES = OUT / "source_tables"
MASTER_ROOT = ROOT / "DMAx2_full_runs/PVDF_small_structure_large_structure_master_curve_high_temperature"
MASTER_SOURCE = ROOT / "for_chat_gpt/revision_vF/final_revision_figure_s5_pvdf_master_curve_plotted_data.csv"


@dataclass(frozen=True)
class MasterCase:
    key: str
    label: str
    source_dir: Path


CASES = [
    MasterCase(
        key="PVDF_10x100",
        label="100 chains, 10 monomers/chain",
        source_dir=MASTER_ROOT / "09_tension_high_temperature_master_curve_10GHz_500GHz_small_structure",
    ),
    MasterCase(
        key="PVDF_larger_1600x2",
        label="2 chains, 1600 monomers/chain",
        source_dir=MASTER_ROOT / "10_tension_high_temperature_master_curve_10GHz_500GHz_large_structure",
    ),
]

STRAIN_AMPLITUDE = 0.060


def set_common_rc() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 12,
            "xtick.labelsize": 10.5,
            "ytick.labelsize": 10.5,
            "legend.fontsize": 9.0,
            "mathtext.fontset": "dejavusans",
        }
    )


def style_axis(ax: plt.Axes) -> None:
    ax.grid(True, color="#dddddd", linewidth=0.75, alpha=0.75)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_linewidth(1.0)
        spine.set_color("#333333")


def load_master_curve(case: MasterCase) -> pd.DataFrame:
    data = pd.read_csv(MASTER_SOURCE)
    data = data[
        data["mode"].eq("tension_nvt_z_fixed_lateral")
        & data["signal"].eq("szz_vir_MPa")
        & data["structure"].eq(case.key)
    ].copy()
    data = data.replace([np.inf, -np.inf], np.nan)
    data["case"] = case.key
    data["system"] = case.label
    data["temperature_K"] = data["temperature_K"].astype(float)
    data["temperature_C"] = data["temperature_K"] - 273.15
    data["frequency_ghz"] = data["frequency_ghz"].astype(float)
    data["source_directory"] = str(case.source_dir.relative_to(ROOT))
    return data


def temperature_frequency_edges(values: np.ndarray, *, log_scale: bool) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    if log_scale:
        transformed = np.log10(values)
        mids = 0.5 * (transformed[1:] + transformed[:-1])
        edges = np.concatenate(
            [
                [transformed[0] - (mids[0] - transformed[0])],
                mids,
                [transformed[-1] + (transformed[-1] - mids[-1])],
            ]
        )
        return np.power(10.0, edges)
    mids = 0.5 * (values[1:] + values[:-1])
    return np.concatenate([[values[0] - (mids[0] - values[0])], mids, [values[-1] + (values[-1] - mids[-1])]])


def midpoint_temperature(data: pd.DataFrame) -> float:
    temps = np.array(sorted(data["temperature_K"].dropna().unique()), dtype=float)
    target = 0.5 * (float(temps.min()) + float(temps.max()))
    distance = np.abs(temps - target)
    candidates = temps[np.isclose(distance, distance.min())]
    return float(candidates[-1])


def select_temperature_sweep_rows(data: pd.DataFrame) -> pd.DataFrame:
    fixed_frequency = float(data["frequency_ghz"].min())
    selected = data[np.isclose(data["frequency_ghz"], fixed_frequency)].copy()
    selected["sweep"] = "temperature_at_lowest_frequency"
    selected["fixed_frequency_ghz"] = fixed_frequency
    selected["fixed_temperature_K"] = np.nan
    return selected.sort_values("temperature_K")


def select_frequency_sweep_rows(data: pd.DataFrame) -> pd.DataFrame:
    fixed_temperature = midpoint_temperature(data)
    selected = data[np.isclose(data["temperature_K"], fixed_temperature)].copy()
    selected["sweep"] = "frequency_at_midpoint_temperature"
    selected["fixed_frequency_ghz"] = np.nan
    selected["fixed_temperature_K"] = fixed_temperature
    return selected.sort_values("frequency_ghz")


def loop_xy(storage_mpa: float, loss_mpa: float) -> tuple[np.ndarray, np.ndarray]:
    theta = np.linspace(0.0, 2.0 * np.pi, 720)
    strain = STRAIN_AMPLITUDE * np.sin(theta)
    stress = STRAIN_AMPLITUDE * (storage_mpa * np.sin(theta) + loss_mpa * np.cos(theta))
    return 100.0 * strain, stress


def plot_loop_panel(
    ax: plt.Axes,
    rows: pd.DataFrame,
    case: MasterCase,
    letter: str,
    color_column: str,
    color_norm: mpl_colors.Normalize,
    color_cmap: mpl_colors.Colormap,
    subtitle: str,
) -> None:
    for row in rows.itertuples(index=False):
        x, y = loop_xy(float(row.storage_modulus_MPa), float(row.loss_modulus_MPa))
        value = float(getattr(row, color_column))
        ax.plot(
            x,
            y,
            color=color_cmap(color_norm(value)),
            lw=1.7,
            alpha=0.82,
            solid_capstyle="round",
        )

    ax.axhline(0.0, color="#555555", lw=0.7, alpha=0.45)
    ax.axvline(0.0, color="#555555", lw=0.7, alpha=0.45)
    ax.set_xlim(-6.4, 6.4)
    ax.set_xlabel("Applied strain (%)")
    ax.set_title(f"{letter}) {case.label}", loc="left", pad=5)
    ax.text(
        0.985,
        0.055,
        subtitle,
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9.2,
        color="#111827",
        bbox={"facecolor": "white", "edgecolor": "#c7c7c7", "alpha": 0.88, "boxstyle": "round,pad=0.25"},
    )
    style_axis(ax)


def plot_modulus_heatmap(
    ax: plt.Axes,
    data: pd.DataFrame,
    case: MasterCase,
    letter: str,
    modulus_norm: mpl_colors.Normalize,
) -> None:
    temps = np.array(sorted(data["temperature_K"].dropna().unique()), dtype=float)
    freqs = np.array(sorted(data["frequency_ghz"].dropna().unique()), dtype=float)
    grid = (
        data.pivot_table(index="frequency_ghz", columns="temperature_K", values="storage_modulus_MPa", aggfunc="mean")
        .reindex(index=freqs, columns=temps)
        .to_numpy(dtype=float)
    )
    temp_edges = temperature_frequency_edges(temps - 273.15, log_scale=False)
    freq_edges = temperature_frequency_edges(freqs, log_scale=True)
    mesh = ax.pcolormesh(
        temp_edges,
        freq_edges,
        grid,
        cmap="cividis",
        norm=modulus_norm,
        shading="auto",
    )

    ax.set_yscale("log")
    ax.set_yticks(freqs)
    ax.set_yticklabels([f"{f:g}" for f in freqs])
    ax.set_xlabel("Temperature (°C)")
    ax.set_title(f"{letter}) {case.label}", loc="left", pad=5)
    style_axis(ax)
    ax.grid(False)
    return mesh


def make_figure() -> Path:
    set_common_rc()
    frames = [load_master_curve(case) for case in CASES]
    data = pd.concat(frames, ignore_index=True)
    data.to_csv(TABLES / "figure_2_constrained_longitudinal_modulus_grid.csv", index=False)
    temperature_sweeps = [select_temperature_sweep_rows(frame) for frame in frames]
    frequency_sweeps = [select_frequency_sweep_rows(frame) for frame in frames]
    loop_rows = pd.concat(temperature_sweeps + frequency_sweeps, ignore_index=True)
    loop_rows.to_csv(TABLES / "figure_2_constrained_longitudinal_loop_points.csv", index=False)

    temp_norm = mpl_colors.Normalize(vmin=float(data["temperature_C"].min()), vmax=float(data["temperature_C"].max()))
    temp_cmap = plt.get_cmap("coolwarm")
    freq_norm = mpl_colors.LogNorm(
        vmin=float(data["frequency_ghz"].min()),
        vmax=float(data["frequency_ghz"].max()),
    )
    freq_cmap = plt.get_cmap("viridis")
    modulus_norm = mpl_colors.Normalize(
        vmin=float(data["storage_modulus_MPa"].min()),
        vmax=float(data["storage_modulus_MPa"].max()),
    )

    fig, axes = plt.subplots(3, 2, figsize=(13.4, 12.2), constrained_layout=False)
    fig.subplots_adjust(left=0.075, right=0.89, bottom=0.070, top=0.915, wspace=0.18, hspace=0.36)

    all_selected = loop_rows
    y_limit = 1.12 * max(
        np.nanmax(np.abs(loop_xy(float(row.storage_modulus_MPa), float(row.loss_modulus_MPa))[1]))
        for row in all_selected.itertuples(index=False)
    )

    lowest_frequency = float(data["frequency_ghz"].min())
    for ax, case, rows, letter in zip(axes[0], CASES, temperature_sweeps, ["a", "b"]):
        plot_loop_panel(
            ax,
            rows,
            case,
            letter,
            "temperature_C",
            temp_norm,
            temp_cmap,
            f"f = {lowest_frequency:g} GHz; color = T",
        )
        ax.set_ylim(-y_limit, y_limit)
    axes[0, 0].set_ylabel("Calculated stress response (MPa)")

    temp_sm = plt.cm.ScalarMappable(norm=temp_norm, cmap=temp_cmap)
    temp_cbar = fig.colorbar(temp_sm, ax=axes[0, :], location="right", fraction=0.046, pad=0.020)
    temp_cbar.set_label("Temperature (°C)")

    mid_temperature = midpoint_temperature(data)
    mid_temperature_c = mid_temperature - 273.15
    for ax, case, rows, letter in zip(axes[1], CASES, frequency_sweeps, ["c", "d"]):
        plot_loop_panel(
            ax,
            rows,
            case,
            letter,
            "frequency_ghz",
            freq_norm,
            freq_cmap,
            rf"T = {mid_temperature_c:g}$^\circ$C; color = f",
        )
        ax.set_ylim(-y_limit, y_limit)
    axes[1, 0].set_ylabel("Calculated stress response (MPa)")

    freq_sm = plt.cm.ScalarMappable(norm=freq_norm, cmap=freq_cmap)
    freq_cbar = fig.colorbar(freq_sm, ax=axes[1, :], location="right", fraction=0.046, pad=0.020)
    freq_cbar.set_label("Frequency (GHz)")
    freq_cbar.set_ticks(sorted(data["frequency_ghz"].unique()))
    freq_cbar.set_ticklabels([f"{f:g}" for f in sorted(data["frequency_ghz"].unique())])

    meshes = []
    for ax, case, frame, letter in zip(axes[2], CASES, frames, ["e", "f"]):
        meshes.append(plot_modulus_heatmap(ax, frame, case, letter, modulus_norm))
    axes[2, 0].set_ylabel("Frequency (GHz)")

    modulus_cbar = fig.colorbar(meshes[-1], ax=axes[2, :], location="right", fraction=0.046, pad=0.020)
    modulus_cbar.set_label("M' (MPa)")

    fig.suptitle(
        "PVDF Constrained Longitudinal Response with Temperature and Frequency",
        fontsize=18,
        fontweight="bold",
        y=0.975,
    )
    output = FIGURES / "figure_2_constrained_longitudinal_response.png"
    fig.savefig(output, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(make_figure())

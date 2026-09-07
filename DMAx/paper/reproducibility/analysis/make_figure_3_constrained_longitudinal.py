#!/usr/bin/env python
"""Rebuild final revision Figure 3 from the saved plotted-data CSV."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/global/cfs/cdirs/m5056/rsb/2026/DMAx")
OUT = ROOT / "for_chat_gpt" / "revision_vF2" / "implementation"
SOURCE = ROOT / "for_chat_gpt" / "revision_vF" / "final_revision_figure_3_szz_vir_long.csv"

SYSTEMS = [
    "100 chains, 10 monomers/chain",
    "2 chains, 1600 monomers/chain",
]

COLORS = {
    "storage_modulus_MPa": "#4c78a8",
    "loss_modulus_MPa": "#f58518",
    "tan_delta": "#54a24b",
}

LABELS = {
    "storage_modulus_MPa": "Constrained longitudinal storage modulus, M'",
    "loss_modulus_MPa": "Constrained longitudinal loss modulus, M''",
    "tan_delta": "Loss tangent",
}


def style_axis(ax: plt.Axes) -> None:
    ax.grid(True, color="#dddddd", linewidth=0.8, alpha=0.75)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_linewidth(1.0)
        spine.set_color("#333333")


def metric_data(data: pd.DataFrame, system: str, metric: str) -> pd.DataFrame:
    return data[data["system"].eq(system) & data["metric"].eq(metric)].sort_values("temperature_C")


def plot_system(ax: plt.Axes, data: pd.DataFrame, system: str, panel: str) -> None:
    twin = ax.twinx()
    handles: list[plt.Artist] = []
    labels: list[str] = []

    for metric in ("storage_modulus_MPa", "loss_modulus_MPa"):
        d = metric_data(data, system, metric)
        color = COLORS[metric]
        ax.scatter(
            d["temperature_C"],
            d["raw_value"],
            color=color,
            alpha=0.28,
            s=16,
            edgecolors="none",
        )
        ax.fill_between(
            d["temperature_C"].to_numpy(float),
            d["error_lower_sem"].to_numpy(float),
            d["error_upper_sem"].to_numpy(float),
            color=color,
            alpha=0.14,
            linewidth=0,
        )
        (line,) = ax.plot(
            d["temperature_C"],
            d["smoothed_value"],
            color=color,
            lw=2.0,
            label=LABELS[metric],
        )
        handles.append(line)
        labels.append(LABELS[metric])

    d_tan = metric_data(data, system, "tan_delta")
    color = COLORS["tan_delta"]
    twin.scatter(
        d_tan["temperature_C"],
        d_tan["raw_value"],
        color=color,
        alpha=0.28,
        s=16,
        edgecolors="none",
    )
    twin.fill_between(
        d_tan["temperature_C"].to_numpy(float),
        d_tan["error_lower_sem"].to_numpy(float),
        d_tan["error_upper_sem"].to_numpy(float),
        color=color,
        alpha=0.14,
        linewidth=0,
    )
    (tan_line,) = twin.plot(
        d_tan["temperature_C"],
        d_tan["smoothed_value"],
        color=color,
        lw=2.0,
        ls="--",
        label=LABELS["tan_delta"],
    )
    handles.append(tan_line)
    labels.append(LABELS["tan_delta"])

    ax.text(
        0.012,
        0.015,
        "Band: Standard Error of the Mean (SEM)\nSEM = s / √n, n = 5 replicates",
        transform=ax.transAxes,
        fontsize=8.8,
        color="#475569",
        ha="left",
        va="bottom",
        bbox={"facecolor": "white", "edgecolor": "#cbd5e1", "alpha": 0.85, "boxstyle": "round,pad=0.2"},
    )
    ax.legend(handles, labels, frameon=False, fontsize=9.0, loc="upper right")

    ax.set_title(f"{panel}) {system}", fontsize=13.2, fontweight="bold")
    ax.set_xlabel("Temperature (°C)", fontsize=11)
    ax.set_xlim(-145, 75)
    ax.set_ylim(300, 4100)
    twin.set_ylim(0.0, 1.05)
    twin.set_ylabel("Loss tangent, tan δ", fontsize=11)
    style_axis(ax)
    twin.grid(False)
    ax.tick_params(labelsize=10)
    twin.tick_params(labelsize=10)


def make_figure() -> Path:
    data = pd.read_csv(SOURCE).replace([np.inf, -np.inf], np.nan)

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titleweight": "bold",
        }
    )
    fig, axes = plt.subplots(1, 2, figsize=(16.4, 5.05), sharey=True)
    for ax, system, panel in zip(axes, SYSTEMS, ("a", "b")):
        plot_system(ax, data, system, panel)
    axes[0].set_ylabel("Constrained longitudinal modulus (MPa)", fontsize=11)

    fig.suptitle(
        "PVDF Constrained Longitudinal Response at 25 GHz",
        fontsize=17.0,
        fontweight="bold",
        y=0.985,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])

    output = OUT / "figures" / "figure_3_constrained_longitudinal_temperature_sweep.png"
    fig.savefig(output, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(make_figure())

#!/usr/bin/env python3
"""Rebuild SI Figure S2 with explicit per-temperature peak censor markers."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
RAW = ROOT / "for_chat_gpt/revision_vF/final_revision_figure_s5_pvdf_master_curve_plotted_data.csv"
PEAKS = IMPL / "source_tables/table_s1_pvdf_peak_status.csv"
OUT = IMPL / "figures/figure_s2_raw_response_with_censoring.png"
PUBLIC_STRUCTURE_ID = {
    "PVDF_10x100": "PVDF_100chains_10monomers",
    "PVDF_larger_1600x2": "PVDF_2chains_1600monomers",
}


def main() -> None:
    data = pd.read_csv(RAW)
    peaks = pd.read_csv(PEAKS)
    public_data = data.copy()
    public_data["structure"] = public_data["structure"].map(PUBLIC_STRUCTURE_ID).fillna(public_data["structure"])
    public_data.to_csv(IMPL / "source_tables/figure_s2_raw_response_source.csv", index=False)
    systems = ["PVDF_10x100", "PVDF_larger_1600x2"]
    labels = {"PVDF_10x100": "100 chains × 10 monomers", "PVDF_larger_1600x2": "2 chains × 1,600 monomers"}
    metrics = [
        ("storage_modulus_MPa", "M′ (MPa)"),
        ("loss_modulus_MPa", "M″ (MPa)"),
        ("tan_delta", "tan δ"),
    ]
    cmap = plt.get_cmap("coolwarm")
    norm = plt.Normalize(data["temperature_C"].min(), data["temperature_C"].max())
    fig, axes = plt.subplots(2, 3, figsize=(14.2, 8.0), sharex=True)
    for row, system in enumerate(systems):
        group = data[data["structure"].eq(system)]
        for col, (metric, ylabel) in enumerate(metrics):
            ax = axes[row, col]
            for temperature, curve in group.groupby("temperature_K"):
                curve = curve.sort_values("frequency_ghz")
                ax.plot(curve["frequency_ghz"], curve[metric], color=cmap(norm(curve["temperature_C"].iloc[0])), lw=1.0, alpha=0.82)
            ax.set_xscale("log")
            ax.set_ylabel(ylabel)
            ax.grid(alpha=0.2, which="both")
            ax.axvline(500.0, color="#b91c1c", ls="--", lw=0.9, alpha=0.7)
            if row == 1:
                ax.set_xlabel("Frequency (GHz)")
            if row == 0:
                ax.set_title(["Storage response", "Loss response and sampled maxima", "Loss tangent"][col], fontweight="bold")
            if col == 0:
                ax.text(0.02, 0.95, labels[system], transform=ax.transAxes, va="top", fontsize=9, fontweight="bold")
        peak_group = peaks[peaks["structure"].eq(PUBLIC_STRUCTURE_ID[system])]
        ax = axes[row, 1]
        for status, marker, edge in [("upper_edge", "^", "#b91c1c"), ("lower_edge", "v", "#b91c1c"), ("interior", "o", "#111827")]:
            selected = peak_group[peak_group["peak_status"].eq(status)]
            if len(selected):
                ax.scatter(selected["peak_frequency_ghz"], selected["peak_value"], marker=marker, s=38,
                           facecolors="none", edgecolors=edge, linewidths=1.2, zorder=5,
                           label={"upper_edge": "upper-edge censored", "lower_edge": "lower-edge censored", "interior": "interior"}[status])
        ax.legend(frameon=False, fontsize=7, loc="upper left")
    scalar = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    cbar = fig.colorbar(scalar, ax=axes, pad=0.015, fraction=0.022)
    cbar.set_label("Temperature (°C)")
    fig.suptitle("Raw 10–500 GHz constrained-longitudinal PVDF response with sampled-maximum censoring", fontweight="bold")
    fig.subplots_adjust(left=0.07, right=0.91, bottom=0.08, top=0.90, wspace=0.28, hspace=0.22)
    fig.savefig(OUT, dpi=350, bbox_inches="tight")
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()

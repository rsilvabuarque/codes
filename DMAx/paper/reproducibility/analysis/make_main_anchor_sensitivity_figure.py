#!/usr/bin/env python3
"""Create the manuscript Figure 4: WLF-anchor sensitivity only.

This deliberately excludes the exploratory equilibrium/VFT campaign, which is
documented as a feasibility result in the response letter rather than used for
a manuscript glass-transition claim.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "source_tables" / "anchor_sensitivity.csv"
OUTPUT = ROOT / "figures" / "figure_4_anchor_sensitivity.png"


def main() -> None:
    data = pd.read_csv(TABLE)
    data = data[
        (data["model"] == "Tg + 50 K reference")
        & (data["relaxation_frequency_convention"] == "f=1/tau")
    ].copy()
    if set(data["system"]) != {"100 chains × 10 monomers", "2 chains × 1600 monomers"}:
        raise SystemExit("Expected corrected Tg+50 K f=1/tau anchor rows for both PVDF systems.")

    plt.rcParams.update({"font.size": 10, "axes.labelsize": 11, "axes.titlesize": 13})
    fig, ax = plt.subplots(figsize=(7.1, 4.7), constrained_layout=True)
    styles = {
        "100 chains × 10 monomers": ("#2563eb", "100 chains × 10 monomers"),
        "2 chains × 1600 monomers": ("#c62828", "2 chains × 1600 monomers"),
    }
    for system, group in data.groupby("system", sort=False):
        group = group.sort_values("input_anchor_C")
        color, label = styles[system]
        slope = float(group["input_vs_output_slope"].iloc[0])
        ax.plot(group["input_anchor_C"], group["output_temperature_C"], "o-", color=color,
                lw=2.2, ms=7, label=f"{label} (slope = {slope:.3f})")

    lo, hi = -57, -13
    ax.plot([lo, hi], [lo, hi], color="#4b5563", lw=1.2, ls="--", label="one-to-one tracking")
    ax.set(xlim=(lo, hi), ylim=(lo, -15), xlabel="input WLF anchor (°C)",
           ylabel="WLF-extrapolated 100 s temperature (°C)",
           title="WLF output follows the supplied experimental anchor")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, loc="upper left")
    ax.text(-55.8, -50.8,
            "Corrected original WLF convention:\n$C_1=8.86$, $C_2=101.6$ K; $T_{ref}=T_g+50$ K\n"
            r"A $\pm20$ °C input shift changes output by $\approx\pm18$–19 °C.",
            fontsize=9, bbox={"boxstyle": "round,pad=0.35", "facecolor": "#fff4d6", "edgecolor": "#d9a441"})
    fig.savefig(OUTPUT, dpi=300, bbox_inches="tight")
    print(OUTPUT)


if __name__ == "__main__":
    main()

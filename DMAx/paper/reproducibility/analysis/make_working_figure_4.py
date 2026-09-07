#!/usr/bin/env python3
"""Create a traceable working Figure 4 while relaxation jobs are pending."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"


def main() -> None:
    data = pd.read_csv(IMPL / "source_tables/anchor_sensitivity.csv")
    data = data[
        data["model"].eq("Tg + 50 K reference")
        & data["relaxation_frequency_convention"].eq("f=1/tau")
    ]
    colors = {"PVDF_100chains_10monomers": "#2563eb", "PVDF_2chains_1600monomers": "#dc2626"}
    labels = {"PVDF_100chains_10monomers": "100 chains × 10 monomers", "PVDF_2chains_1600monomers": "2 chains × 1600 monomers"}
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.9))
    axes[0].axis("off")
    protocol = (
        "Independent equilibrium route\n\n"
        "3 independent 450 K NPT parents / system\n"
        "↓ controlled cooling + target NPT\n"
        "280–420 K in 20 K increments\n"
        "↓ adaptive NVT: 2 → 5 → 10 → 20 ns\n"
        "Fs(q,t), q = 1.18 Å⁻¹; CF₂ orientational C₁(t)\n"
        "↓ VFT and Arrhenius fits with LOTO tests\n"
        "Tg only if all predeclared acceptance criteria pass\n\n"
        "WORKING FIGURE: SIMULATION RESULTS PENDING"
    )
    axes[0].text(0.5, 0.5, protocol, ha="center", va="center", fontsize=11.2, linespacing=1.35,
                 bbox={"boxstyle": "round,pad=0.7", "facecolor": "#f8fafc", "edgecolor": "#64748b"})
    axes[0].set_title("a) Experiment-independent relaxation workflow", loc="left", fontweight="bold")
    for structure, group in data.groupby("structure"):
        axes[1].plot(group["input_anchor_C"], group["output_temperature_C"], marker="o", lw=2.2,
                     color=colors[structure], label=labels[structure])
    axes[1].set_xlabel("Input WLF anchor (°C)")
    axes[1].set_ylabel("Extrapolated 100 s temperature (°C)")
    axes[1].set_title("b) Submitted WLF route is anchor-sensitive", loc="left", fontweight="bold")
    axes[1].grid(alpha=0.25)
    axes[1].legend(frameon=False)
    fig.suptitle("Independent relaxation analysis and WLF anchor sensitivity", fontsize=16, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    path = IMPL / "figures/figure_4_working_relaxation_and_anchor_sensitivity.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    print(path)


if __name__ == "__main__":
    main()

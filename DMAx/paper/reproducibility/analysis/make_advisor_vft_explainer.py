#!/usr/bin/env python3
"""Create a traceable visual explainer for the advisor-facing VFT discussion."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "advisor_vft_explainer.png"


def crossing_time_ns(frame: pd.DataFrame) -> float:
    """Linearly interpolate the first Fs=exp(-1) crossing."""
    target = np.exp(-1.0)
    y = frame["Fs"].to_numpy()
    x = frame["time_ps"].to_numpy() / 1000.0
    i = np.flatnonzero(y <= target)[0]
    return float(np.interp(target, [y[i - 1], y[i]], [x[i - 1], x[i]]))


def vft_log10_tau(temperature, A, B, T0):
    return A + B / (temperature - T0)


def main() -> None:
    plt.rcParams.update({
        "font.size": 8.5,
        "axes.labelsize": 9,
        "axes.titlesize": 10,
        "legend.fontsize": 7.5,
        "figure.dpi": 180,
    })
    fig, ax = plt.subplots(2, 2, figsize=(7.35, 5.8))
    fig.subplots_adjust(left=0.085, right=0.99, bottom=0.085, top=0.90,
                        hspace=0.36, wspace=0.39)

    # (a) Structure factor and selected molecular length scale.
    for system, color, label in [("small", "#2563eb", "100$\\times$10"),
                                 ("large", "#c62828", "2$\\times$1600")]:
        data = pd.read_csv(ROOT / "source_tables" / f"backbone_structure_factor_{system}.csv")
        ax[0, 0].plot(data.q_inverse_A, data.S_backbone_q_smoothed, color=color,
                      lw=1.8, label=label)
    ax[0, 0].axvline(1.18, color="#222222", lw=1.0, ls="--")
    ax[0, 0].annotate("selected first-neighbor peak\n$q=1.18\\,\\mathrm{\\AA^{-1}}$",
                      xy=(1.18, 3.1), xytext=(1.73, 3.35), fontsize=7.4,
                      arrowprops={"arrowstyle": "->", "lw": 0.8})
    ax[0, 0].set(xlim=(0.5, 2.6), ylim=(0, 4.1), xlabel="$q$ (Å$^{-1}$)",
                 ylabel="backbone $S(q)$", title="(a) Select a structural length scale")
    ax[0, 0].legend(frameon=False, loc="upper left")

    # (b) Direct trajectory observable and 1/e crossing.
    paths = [
        ("small", "#2563eb", "100$\\times$10, 280 K", 10.002),
        ("large", "#c62828", "2$\\times$1600, 280 K", 9.979),
    ]
    for system, color, label, trun in paths:
        path = (ROOT / "simulations" / "equilibrium_relaxation" / system / "rep_001" /
                "branches" / "T_280K" / "analysis" / "prod_to10ns" /
                "correlation_functions.csv")
        data = pd.read_csv(path)
        tau = crossing_time_ns(data)
        ax[0, 1].plot(data.time_ps / 1000.0, data.Fs, color=color, lw=1.6, label=label)
        ax[0, 1].axvline(tau, color=color, lw=0.8, ls=":")
        ax[0, 1].annotate(f"$\\tau={tau:.2f}$ ns", xy=(tau, np.exp(-1)),
                          xytext=(tau * 1.35, 0.73 if system == "small" else 0.52),
                          color=color, fontsize=7.2,
                          arrowprops={"arrowstyle": "-", "color": color, "lw": 0.7})
    ax[0, 1].axhline(np.exp(-1), color="#222222", lw=1.0, ls="--")
    ax[0, 1].text(0.055, np.exp(-1) + 0.03, "$e^{-1}$ relaxation criterion", fontsize=7.2)
    ax[0, 1].set(xscale="log", xlim=(0.01, 12), ylim=(0, 1.03), xlabel="lag time (ns)",
                 ylabel="$F_s(q,t)$", title="(b) Measure molecular relaxation directly")
    ax[0, 1].legend(frameon=False, loc="lower left")

    # (c) Temperature changes the physical relaxation time, which changes required sampling.
    summary = pd.read_csv(ROOT / "source_tables" / "equilibrium_relaxation_temperature_summary.csv")
    for system, color, label in [("small", "#2563eb", "100$\\times$10"),
                                 ("large", "#c62828", "2$\\times$1600")]:
        data = summary[(summary.system == system) & data_bool(summary.temperature_resolved)]
        tau_ns = data.geometric_mean_tau_ps / 1000.0
        ax[1, 0].plot(data.temperature_K, 5 * tau_ns, "o-", color=color, lw=1.4,
                      ms=3.5, label=label)
    ax[1, 0].axhline(10, color="#666666", ls="--", lw=0.9, label="10 ns sampled")
    ax[1, 0].axhline(20, color="#a15c00", ls="--", lw=0.9, label="hypothetical 20 ns")
    ax[1, 0].annotate("resolution gate: $T_{run}\\geq5\\tau_\\alpha$\nlow $T$ needs much longer trajectories",
                      xy=(304, 5.0), xytext=(285, 35), fontsize=7.2,
                      arrowprops={"arrowstyle": "->", "lw": 0.7})
    ax[1, 0].set(yscale="log", ylim=(0.008, 80), xlim=(275, 425), xlabel="temperature (K)",
                 ylabel="minimum required $T_{run}=5\\tau_\\alpha$ (ns)",
                 title="(c) Why lower temperatures cost more simulation time")
    ax[1, 0].legend(frameon=False, loc="lower right", ncol=1)

    # (d) A diagnostic VFT extrapolation illustrates its vast unobserved gap.
    decision = pd.read_csv(ROOT / "source_tables" / "m1b_10ns_vft_decision.csv").set_index("system")
    predictions = pd.read_csv(ROOT / "source_tables" / "m1b_10ns_vft_predictions.csv")
    temps = np.linspace(130, 430, 500)
    for system, color, label in [("small", "#2563eb", "100$\\times$10"),
                                 ("large", "#c62828", "2$\\times$1600")]:
        row = decision.loc[system]
        curve = vft_log10_tau(temps, row.vft_A_log10_s, row.vft_B_K, row.vft_T0_K)
        ax[1, 1].plot(temps, curve, color=color, lw=1.1, ls="--", alpha=0.75)
        data = predictions[predictions.system == system]
        ax[1, 1].errorbar(data.temperature_K, data.mean_log10_tau_s, fmt="o", color=color,
                           ms=3.7, label=f"{label} accepted data")
    ax[1, 1].axhline(2, color="#222222", lw=1.0, ls="--")
    ax[1, 1].text(132, 2.24, "conventional $T_g$ target: $\\tau_\\alpha=100$ s", fontsize=7.2)
    ax[1, 1].axvspan(130, 270, color="#f5d78e", alpha=0.28)
    ax[1, 1].text(174, -2.3, "10+ decade\nunobserved\nextrapolation", ha="center", fontsize=7.2)
    ax[1, 1].set(xlim=(130, 430), ylim=(-12.1, 2.8), xlabel="temperature (K)",
                 ylabel="$\\log_{10}(\\tau_\\alpha / \\mathrm{s})$",
                 title="(d) A fitted curve is not a validated $T_g$ prediction")
    ax[1, 1].legend(frameon=False, loc="lower right")

    fig.suptitle("From equilibrium PVDF trajectories to a prospective VFT glass-transition estimate", y=0.985,
                 color="#12355b", fontsize=11, fontweight="bold")
    fig.savefig(OUT, bbox_inches="tight")
    print(OUT)


def data_bool(series: pd.Series) -> pd.Series:
    """Handle CSV booleans robustly."""
    return series.astype(str).str.lower().eq("true")


if __name__ == "__main__":
    main()

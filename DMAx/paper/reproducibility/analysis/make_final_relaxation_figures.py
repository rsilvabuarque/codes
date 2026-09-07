#!/usr/bin/env python3
"""Build final main Figure 4 and SI Figure S6 from accepted relaxation outputs."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
CAMPAIGN = IMPL / "simulations/equilibrium_relaxation"
TABLES = IMPL / "source_tables"
FIGURES = IMPL / "figures"
ORDER = ("prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns")
SYSTEM_LABEL = {"small": "100 chains × 10 monomers", "large": "2 chains × 1,600 monomers"}
COLORS = {"small": "#2563eb", "large": "#dc2626"}


def latest_correlation(system: str, replicate: int, temperature: int) -> pd.DataFrame:
    base = CAMPAIGN / system / f"rep_{replicate:03d}/branches/T_{temperature}K/analysis"
    available = [stage for stage in ORDER if (base / stage / "correlation_functions.csv").exists()]
    if not available:
        raise FileNotFoundError(f"No analyzed correlation for {system} rep {replicate} at {temperature} K")
    return pd.read_csv(base / available[-1] / "correlation_functions.csv")


def mean_correlations(system: str, temperature: int) -> pd.DataFrame:
    curves = [latest_correlation(system, replicate, temperature) for replicate in (1, 2, 3)]
    positive_min = max(float(curve.loc[curve["time_ps"] > 0, "time_ps"].min()) for curve in curves)
    maximum = min(float(curve["time_ps"].max()) for curve in curves)
    grid = np.geomspace(positive_min, maximum, 160)
    rows = []
    for time in grid:
        fs = [np.interp(time, curve["time_ps"], curve["Fs"]) for curve in curves]
        c1 = [np.interp(time, curve["time_ps"], curve["C1_CF2"]) for curve in curves]
        rows.append({
            "system": system, "temperature_K": temperature, "time_ps": time,
            "Fs_mean": np.mean(fs), "Fs_sem": np.std(fs, ddof=1) / np.sqrt(3),
            "C1_CF2_mean": np.mean(c1), "C1_CF2_sem": np.std(c1, ddof=1) / np.sqrt(3),
        })
    return pd.DataFrame(rows)


def collect_correlations() -> pd.DataFrame:
    frames = [mean_correlations(system, temperature) for system in SYSTEM_LABEL for temperature in range(280, 421, 20)]
    result = pd.concat(frames, ignore_index=True)
    result.to_csv(TABLES / "equilibrium_relaxation_mean_correlation_functions.csv", index=False)
    return result


def plot_correlations(ax, correlations: pd.DataFrame, system: str, observable: str, title: str, legend: bool = True) -> None:
    cmap = plt.get_cmap("coolwarm")
    norm = plt.Normalize(280, 420)
    for temperature, group in correlations[correlations["system"].eq(system)].groupby("temperature_K"):
        ax.plot(group["time_ps"] / 1000.0, group[observable], color=cmap(norm(temperature)), lw=1.5, label=f"{temperature:.0f} K")
    ax.axhline(np.exp(-1), color="0.35", ls="--", lw=0.9)
    ax.set_xscale("log")
    ax.set(xlabel="Time (ns)", ylabel="$F_s(q,t)$" if observable == "Fs_mean" else "CF$_2$ orientational $C_1(t)$", title=title)
    ax.grid(alpha=0.2, which="both")
    if legend:
        ax.legend(frameon=False, fontsize=7, ncol=2)


def plot_tau_models(ax, temperatures: pd.DataFrame, fits: pd.DataFrame) -> None:
    for system in SYSTEM_LABEL:
        group = temperatures[temperatures["system"].eq(system)].sort_values("temperature_K")
        resolved = group[group["temperature_resolved"].astype(bool)]
        y = resolved["geometric_mean_tau_ps"].to_numpy(float) * 1e-12
        sem = resolved["sem_log10_tau_s"].to_numpy(float)
        lower = y - y / (10.0 ** sem)
        upper = y * (10.0 ** sem) - y
        ax.errorbar(resolved["temperature_K"], y, yerr=np.vstack([lower, upper]), fmt="o", ms=5, capsize=2,
                    color=COLORS[system], label=f"{SYSTEM_LABEL[system]} resolved")
        censored = group[~group["temperature_resolved"].astype(bool)]
        no_crossing = censored[censored["n_replicates_resolved"].eq(0)]
        if len(no_crossing):
            lower_bound_s = no_crossing["maximum_checkpoint_ns"].to_numpy(float) / 5.0 * 1e-9
            ax.scatter(no_crossing["temperature_K"], lower_bound_s, marker="^", facecolors="none", edgecolors=COLORS[system],
                       label=f"{SYSTEM_LABEL[system]} unresolved/censored")
        one_crossing = censored[censored["n_replicates_resolved"].eq(1)]
        if len(one_crossing):
            ax.scatter(one_crossing["temperature_K"], one_crossing["geometric_mean_tau_ps"] * 1e-12,
                       marker="s", facecolors="none", edgecolors=COLORS[system],
                       label=f"{SYSTEM_LABEL[system]} one resolved replicate")
        fit = fits[fits["system"].eq(system)]
        if len(fit) and pd.notna(fit.iloc[0].get("vft_A_log10_s")):
            row = fit.iloc[0]
            grid = np.linspace(float(resolved["temperature_K"].min()), float(resolved["temperature_K"].max()), 240)
            vft = 10 ** (row["vft_A_log10_s"] + row["vft_B_K"] / (grid - row["vft_T0_K"]))
            arr = 10 ** (row["arrhenius_A_log10_s"] + row["arrhenius_B_K"] / grid)
            status = "accepted" if bool(row["vft_accepted"]) else "diagnostic only"
            ax.plot(grid, vft, color=COLORS[system], lw=2, label=f"{system} VFT ({status})")
            ax.plot(grid, arr, color=COLORS[system], lw=1, ls=":", label=f"{system} Arrhenius")
            if bool(row["vft_accepted"]):
                ax.text(0.02, 0.04 if system == "small" else 0.13,
                        f"{system}: Tg(τ=100 s)={row['vft_Tg_tau_100s_K']:.1f} K",
                        transform=ax.transAxes, color=COLORS[system], fontsize=8)
    ax.set_yscale("log")
    ax.set(xlabel="Temperature (K)", ylabel="Backbone $\tau_\alpha$ (s)", title="c) Resolved relaxation times and model diagnostics")
    ax.grid(alpha=0.2, which="both")
    ax.legend(frameon=False, fontsize=6.5, ncol=2)


def plot_anchor(ax) -> None:
    anchor = pd.read_csv(TABLES / "anchor_sensitivity.csv")
    anchor = anchor[anchor["model"].eq("Tg + 50 K reference") & anchor["relaxation_frequency_convention"].eq("f=1/tau")]
    mapping = {"PVDF_100chains_10monomers": "small", "PVDF_2chains_1600monomers": "large"}
    for structure, group in anchor.groupby("structure"):
        system = mapping[structure]
        ax.plot(group["input_anchor_C"], group["output_temperature_C"], marker="o", color=COLORS[system],
                label=f"{SYSTEM_LABEL[system]} (slope {group['input_vs_output_slope'].iloc[0]:.3f})")
    limits = [anchor["input_anchor_C"].min() - 3, anchor["input_anchor_C"].max() + 3]
    ax.plot(limits, limits, color="0.5", ls=":", label="unit slope")
    ax.set(xlabel="Input anchor (°C)", ylabel="WLF output (°C)", title="d) Experiment-anchor sensitivity")
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, fontsize=7)


def build_main(correlations: pd.DataFrame, temperatures: pd.DataFrame, fits: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 9.0))
    plot_correlations(axes[0, 0], correlations, "small", "Fs_mean", "a) Backbone relaxation: 100×10")
    plot_correlations(axes[0, 1], correlations, "large", "Fs_mean", "b) Backbone relaxation: 2×1,600")
    plot_tau_models(axes[1, 0], temperatures, fits)
    plot_anchor(axes[1, 1])
    fig.tight_layout()
    path = FIGURES / "figure_4_independent_relaxation_and_anchor_sensitivity.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    return path


def build_si(correlations: pd.DataFrame, temperatures: pd.DataFrame, fits: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(3, 2, figsize=(12.2, 13.2))
    plot_correlations(axes[0, 0], correlations, "small", "Fs_mean", "a) 100×10 backbone $F_s$", legend=False)
    plot_correlations(axes[0, 1], correlations, "large", "Fs_mean", "b) 2×1,600 backbone $F_s$", legend=True)
    plot_correlations(axes[1, 0], correlations, "small", "C1_CF2_mean", "c) 100×10 CF$_2$ $C_1$", legend=False)
    plot_correlations(axes[1, 1], correlations, "large", "C1_CF2_mean", "d) 2×1,600 CF$_2$ $C_1$", legend=False)
    plot_tau_models(axes[2, 0], temperatures, fits)
    ax = axes[2, 1]
    any_loo = False
    for system in SYSTEM_LABEL:
        path = TABLES / f"vft_leave_one_temperature_out_{system}.csv"
        if not path.exists():
            continue
        loo = pd.read_csv(path)
        loo = loo[loo["fit_succeeded"].astype(bool)]
        if loo.empty:
            continue
        any_loo = True
        ax.plot(loo["omitted_temperature_K"], loo["Tg_tau_100s_K"], marker="o", color=COLORS[system], label=SYSTEM_LABEL[system])
    if any_loo:
        ax.set(xlabel="Omitted temperature (K)", ylabel="Leave-one-out Tg (K)", title="f) VFT leave-one-temperature-out stability")
        ax.grid(alpha=0.2)
        ax.legend(frameon=False, fontsize=7)
    else:
        ax.axis("off")
        ax.text(0.5, 0.5, "No system had enough resolved temperatures\nfor leave-one-temperature-out VFT fits.", ha="center", va="center")
    fig.tight_layout()
    path = FIGURES / "figure_s6_equilibrium_relaxation_vft_diagnostics.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    return path


def main() -> None:
    temperatures_path = TABLES / "equilibrium_relaxation_temperature_summary.csv"
    fits_path = TABLES / "table_s3_vft_arrhenius_acceptance.csv"
    if not temperatures_path.exists() or not fits_path.exists():
        raise SystemExit("Run analyze_equilibrium_relaxation.py --fit-final first.")
    correlations = collect_correlations()
    temperatures = pd.read_csv(temperatures_path)
    fits = pd.read_csv(fits_path)
    print(build_main(correlations, temperatures, fits))
    print(build_si(correlations, temperatures, fits))


if __name__ == "__main__":
    main()

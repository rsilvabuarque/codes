#!/usr/bin/env python3
"""Analyze the protocol-matched 2x1600 PVDF density sweep after completion."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from build_static_revision_analysis import (
    DENSITY_SWEEP, PVDF_MASTER, TABLES, FIGURES, IMPL,
    PUBLIC_STRUCTURE_ID,
    moving_block_mean, piecewise_details, solve_wlf_temperature, wlf_log10_shift,
)


ROOT = Path(__file__).resolve().parents[4]
SWEEP = IMPL / "simulations/PVDF_2x1600_density_inflection"


def load_sweep() -> tuple[pd.DataFrame, list[tuple[float, np.ndarray]], pd.DataFrame]:
    grid = pd.read_csv(SWEEP / "temperature_grid.csv")
    rows, traces, stability = [], [], []
    for temperature in grid["temperature_K"].to_numpy(float):
        token = f"{temperature:.3f}".replace(".", "p")
        path = SWEEP / f"temperatures/T_{token}K/density_trace.dat"
        if not path.exists():
            raise FileNotFoundError(path)
        trace = pd.read_csv(path, sep=r"\s+", comment="#", header=None)
        trace.columns = ["step", "temperature_K", "pressure_atm", "density_g_cm3", "volume_A3", "lx_A", "ly_A", "lz_A"]
        values = trace["density_g_cm3"].to_numpy(float)
        tail = values[len(values) // 2 :]
        left, right = np.array_split(tail, 2)
        rows.append({"temperature_K": temperature, "density_g_cm3": float(np.mean(tail)), "density_sem": float(np.std(tail, ddof=1) / math.sqrt(len(tail)))})
        traces.append((temperature, tail))
        stability.append({
            "temperature_K": temperature, "tail_samples": len(tail),
            "tail_half_abs_rel_drift_pct": 100.0 * abs(float(np.mean(right) - np.mean(left))) / abs(float(np.mean(tail))),
        })
    data = pd.DataFrame(rows)
    stability_table = pd.DataFrame(stability)
    data.to_csv(TABLES / "large_density_temperature_means.csv", index=False)
    stability_table.to_csv(TABLES / "large_density_tail_stability.csv", index=False)
    return data, traces, stability_table


def bootstrap_breakpoint(data: pd.DataFrame, traces: list[tuple[float, np.ndarray]], stability: pd.DataFrame, n: int = 2000) -> tuple[dict, pd.DataFrame]:
    fit = piecewise_details(data)
    rng = np.random.default_rng(20260824)
    rows = []
    for replicate in range(1, n + 1):
        sampled = pd.DataFrame({
            "temperature_K": [temperature for temperature, _ in traces],
            "density_g_cm3": [moving_block_mean(values, rng, block=10) for _, values in traces],
        })
        rows.append({"bootstrap_replicate": replicate, **piecewise_details(sampled)})
    bootstrap = pd.DataFrame(rows)
    finite = bootstrap[np.isfinite(bootstrap["tg_K"])]
    low, high = np.percentile(finite["tg_K"], [2.5, 97.5])
    summary = {
        "architecture": "PVDF_2chains_1600monomers", **fit,
        "bootstrap_method": "within-temperature circular moving-block bootstrap of last 50% of trace",
        "bootstrap_block_samples": 10, "bootstrap_replicates": n,
        "bootstrap_ci95_low_K": float(low), "bootstrap_ci95_high_K": float(high),
        "bootstrap_ci95_width_K": float(high - low),
        "fraction_bootstrap_tg_in_sampled_window": float(finite["breakpoint_interior"].mean()),
        "median_tail_half_abs_relative_drift_pct": float(stability["tail_half_abs_rel_drift_pct"].median()),
        "max_tail_half_abs_relative_drift_pct": float(stability["tail_half_abs_rel_drift_pct"].max()),
        "accept_ci_width_lt_25K": bool(high - low < 25.0),
        "accept_both_branches_supported": bool(fit["low_branch_points"] >= 3 and fit["high_branch_points"] >= 3),
        "accept_breakpoint_interior": bool(fit["breakpoint_interior"]),
    }
    summary["accepted_density_anchor"] = bool(
        summary["accept_ci_width_lt_25K"] and summary["accept_both_branches_supported"]
        and summary["accept_breakpoint_interior"]
    )
    bootstrap.to_csv(TABLES / "large_density_breakpoint_bootstrap_replicates.csv", index=False)
    return summary, bootstrap


def build_density_anchored_wlf(summary_table: pd.DataFrame) -> pd.DataFrame:
    pvdf = pd.read_csv(PVDF_MASTER)
    anchor_by_structure = {
        "PVDF_10x100": summary_table.loc[summary_table["architecture"].eq("PVDF_100chains_10monomers")].iloc[0],
        "PVDF_larger_1600x2": summary_table.loc[summary_table["architecture"].eq("PVDF_2chains_1600monomers")].iloc[0],
    }
    peak_audit = pd.read_csv(TABLES / "table_s1_pvdf_peak_status.csv")
    rows = []
    models = [("density Tg reference", 17.44, 51.6, 0.0), ("density Tg + 50 K reference", 8.86, 101.6, 50.0)]
    conventions = [("f=1/tau", 0.01), ("f=1/(2pi*tau)", 1.0 / (2.0 * math.pi * 100.0))]
    for structure, group in pvdf.groupby("structure"):
        public_structure = PUBLIC_STRUCTURE_ID.get(str(structure), str(structure))
        peak = group.loc[group["loss_modulus_MPa"].idxmax()]
        anchor_row = anchor_by_structure[structure]
        anchor_k = float(anchor_row["tg_K"])
        anchor_accepted = bool(anchor_row["accepted_density_anchor"])
        status_row = peak_audit[
            peak_audit["structure"].eq(public_structure)
            & np.isclose(peak_audit["temperature_K"], float(peak["temperature_K"]))
        ]
        source_status = str(status_row.iloc[0]["peak_status"]) if len(status_row) == 1 else "failed_qc"
        peak_exclusion = (
            f"source DMA maximum is {source_status}"
            if source_status != "interior" else "only one interior maximum exists across the submitted peak series"
        )
        for model, c1, c2, offset in models:
            reference_k = anchor_k + offset
            for convention, target_hz in conventions:
                if anchor_accepted:
                    reduced_hz = float(peak["frequency_ghz"]) * 1e9 * 10 ** wlf_log10_shift(float(peak["temperature_K"]), reference_k, c1, c2)
                    needed = math.log10(reduced_hz / target_hz)
                    output_k = solve_wlf_temperature(needed, reference_k, c1, c2)
                    exclusion_reason = peak_exclusion
                else:
                    reduced_hz = float("nan")
                    output_k = float("nan")
                    exclusion_reason = (
                        "density breakpoint failed preregistered acceptance criteria; " + peak_exclusion
                    )
                rows.append({
                    "structure": public_structure, "density_anchor_K": anchor_k, "density_anchor_C": anchor_k - 273.15,
                    "density_anchor_accepted": anchor_accepted,
                    "model": model, "C1": c1, "C2_K": c2, "reference_temperature_K": reference_k,
                    "source_peak_temperature_K": float(peak["temperature_K"]),
                    "source_peak_frequency_GHz": float(peak["frequency_ghz"]),
                    "source_peak_status": source_status,
                    "source_peak_edge_censored": source_status in {"lower_edge", "upper_edge"},
                    "included_as_definitive_prediction": False,
                    "exclusion_reason": exclusion_reason,
                    "relaxation_frequency_convention": convention, "target_frequency_Hz": target_hz,
                    "reduced_frequency_Hz": reduced_hz,
                    "output_temperature_K": output_k, "output_temperature_C": output_k - 273.15,
                })
    result = pd.DataFrame(rows)
    result.to_csv(TABLES / "density_anchored_wlf_sensitivity.csv", index=False)
    return result


def make_figure(data: pd.DataFrame, fit: dict, bootstrap: pd.DataFrame) -> Path:
    temperature = data["temperature_K"].to_numpy(float)
    volume = 1.0 / data["density_g_cm3"].to_numpy(float)
    split = int(fit["split_index"])
    low = np.polyfit(temperature[:split], volume[:split], 1)
    high = np.polyfit(temperature[split:], volume[split:], 1)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    axes[0].errorbar(temperature, volume, yerr=data["density_sem"] / data["density_g_cm3"] ** 2, fmt="o", ms=3, capsize=2)
    axes[0].plot(temperature[:split], np.polyval(low, temperature[:split]), lw=2)
    axes[0].plot(temperature[split:], np.polyval(high, temperature[split:]), lw=2)
    if fit["accepted_density_anchor"]:
        axes[0].axvline(fit["tg_K"], color="crimson", ls="--", label=f"accepted Tg={fit['tg_K']:.2f} K")
    else:
        axes[0].text(
            0.03, 0.05,
            f"Rejected: intersection {fit['tg_K']:.2f} K is outside the sampled window\n"
            f"and the 95% CI width is {fit['bootstrap_ci95_width_K']:.2f} K.",
            transform=axes[0].transAxes, color="crimson", fontsize=8,
        )
    axes[0].set(xlabel="Temperature (K)", ylabel="Specific volume (cm³ g⁻¹)", title="a) 2×1600 density breakpoint")
    if fit["accepted_density_anchor"]:
        axes[0].legend(frameon=False)
    axes[1].hist(bootstrap["tg_K"], bins=40, color="#2563eb", alpha=0.8)
    axes[1].axvline(fit["bootstrap_ci95_low_K"], color="0.2", ls=":")
    axes[1].axvline(fit["bootstrap_ci95_high_K"], color="0.2", ls=":")
    axes[1].set(xlabel="Bootstrap breakpoint (K)", ylabel="Count", title="b) Moving-block bootstrap")
    for ax in axes: ax.grid(alpha=0.2)
    fig.tight_layout()
    path = FIGURES / "large_density_breakpoint_and_bootstrap.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    return path


def make_combined_figure(large_data: pd.DataFrame, summaries: pd.DataFrame, large_bootstrap: pd.DataFrame) -> Path:
    small_data = pd.read_csv(DENSITY_SWEEP)
    small_data = small_data[small_data["architecture"].eq("PVDF_10x100")].sort_values("temperature_K")
    small_data = small_data.rename(columns={"density_std_g_cm3": "density_sem"})
    # The source reports standard deviation; its use here is only for point-wise
    # visual error bars, not the moving-block breakpoint interval.
    small_bootstrap = pd.read_csv(TABLES / "small_density_breakpoint_bootstrap_replicates.csv")
    datasets = [
        ("PVDF_100chains_10monomers", "100 chains × 10 monomers", small_data, small_bootstrap),
        ("PVDF_2chains_1600monomers", "2 chains × 1,600 monomers", large_data, large_bootstrap),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(12.0, 8.5))
    for column, (token, label, dataset, boot) in enumerate(datasets):
        summary = summaries[summaries["architecture"].eq(token)].iloc[0]
        temperature = dataset["temperature_K"].to_numpy(float)
        density = dataset["density_g_cm3"].to_numpy(float)
        volume = 1.0 / density
        split = int(summary["split_index"])
        low = np.polyfit(temperature[:split], volume[:split], 1)
        high = np.polyfit(temperature[split:], volume[split:], 1)
        axes[0, column].plot(temperature, volume, "o", ms=3.5, color="#2563eb")
        axes[0, column].plot(temperature[:split], np.polyval(low, temperature[:split]), color="#111827", lw=1.8)
        axes[0, column].plot(temperature[split:], np.polyval(high, temperature[split:]), color="#111827", lw=1.8)
        accepted = bool(summary["accepted_density_anchor"])
        if accepted:
            axes[0, column].axvline(summary["tg_K"], color="#dc2626", ls="--", label=f"accepted Tg={summary['tg_K']:.2f} K")
        else:
            axes[0, column].text(
                0.03, 0.05,
                f"Rejected anchor\nintersection={summary['tg_K']:.2f} K (outside window)\n"
                f"95% CI width={summary['bootstrap_ci95_width_K']:.2f} K",
                transform=axes[0, column].transAxes, color="#dc2626", fontsize=8,
            )
        axes[0, column].set(title=f"{chr(97 + column)}) {label}", xlabel="Temperature (K)", ylabel="Specific volume (cm³ g⁻¹)")
        if accepted:
            axes[0, column].legend(frameon=False)
        axes[1, column].hist(boot["tg_K"].dropna(), bins=40, color="#2563eb", alpha=0.82)
        axes[1, column].axvline(summary["bootstrap_ci95_low_K"], color="#111827", ls=":")
        axes[1, column].axvline(summary["bootstrap_ci95_high_K"], color="#111827", ls=":")
        axes[1, column].set(title=f"{chr(99 + column)}) Moving-block bootstrap", xlabel="Breakpoint Tg (K)", ylabel="Count")
        for ax in axes[:, column]:
            ax.grid(alpha=0.2)
    fig.suptitle("Independent density-breakpoint analysis for both primary PVDF systems", fontweight="bold")
    fig.tight_layout()
    path = FIGURES / "figure_s3_density_breakpoints_both_systems.png"
    fig.savefig(path, dpi=350, bbox_inches="tight")
    plt.close(fig)
    return path


def main() -> None:
    audit = pd.read_csv(TABLES / "simulation_audit_large_density.csv")
    if len(audit) != 40 or not audit["accepted"].astype(bool).all():
        raise SystemExit(f"Density audit has {int(audit['accepted'].astype(bool).sum())}/40 accepted tasks; refusing final fit.")
    data, traces, stability = load_sweep()
    summary, bootstrap = bootstrap_breakpoint(data, traces, stability)
    existing = pd.read_csv(TABLES / "table_s3_density_breakpoint_summary.csv")
    existing = existing[~existing["architecture"].eq("PVDF_2chains_1600monomers")]
    combined = pd.concat([existing, pd.DataFrame([summary])], ignore_index=True, sort=False)
    combined.to_csv(TABLES / "table_s3_density_breakpoint_summary.csv", index=False)
    build_density_anchored_wlf(combined)
    make_figure(data, summary, bootstrap)
    make_combined_figure(data, combined, bootstrap)
    print(pd.DataFrame([summary]).to_string(index=False))


if __name__ == "__main__":
    main()

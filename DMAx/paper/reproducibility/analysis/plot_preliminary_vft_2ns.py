#!/usr/bin/env python3
"""Create clearly labelled exploratory VFT fits from the corrected 2 ns data.

This script is deliberately separate from the acceptance-gated final analysis.
It uses every *finite* backbone Fs(q,t)=1/e crossing at each temperature,
including crossings that are not yet resolved by the t_run/5 criterion.  It
therefore produces discussion/teaching values only, never manuscript values.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "source_tables"
FIGURES = ROOT / "figures"
RNG_SEED = 20260827
N_BOOTSTRAP = 2_000
EXPERIMENTAL_REFERENCE_TG_K = 238.15


def vft_log10_tau_s(temperature_k: np.ndarray, a: float, b_k: float, t0_k: float) -> np.ndarray:
    """log10[tau(s)] = A + B/(T-T0)."""
    return a + b_k / (temperature_k - t0_k)


def fit_vft(temperature_k: np.ndarray, tau_ps: np.ndarray) -> dict[str, float]:
    temperature_k = np.asarray(temperature_k, dtype=float)
    y = np.log10(np.asarray(tau_ps, dtype=float) * 1e-12)
    params, covariance = curve_fit(
        vft_log10_tau_s,
        temperature_k,
        y,
        p0=(-12.0, 1000.0, max(1.0, float(temperature_k.min() - 80.0))),
        bounds=([-30.0, 1.0, 0.0], [5.0, 1e5, float(temperature_k.min() - 1.0)]),
        maxfev=100_000,
    )
    a, b_k, t0_k = map(float, params)
    tg_tau_100s_k = t0_k + b_k / (2.0 - a)
    predicted = vft_log10_tau_s(temperature_k, a, b_k, t0_k)
    return {
        "A_log10_s": a,
        "B_K": b_k,
        "T0_K": t0_k,
        "Tg_tau_100s_K": float(tg_tau_100s_k),
        "rmse_log10_tau_s": float(np.sqrt(np.mean((y - predicted) ** 2))),
        "A_se": float(np.sqrt(covariance[0, 0])),
        "B_se": float(np.sqrt(covariance[1, 1])),
        "T0_se": float(np.sqrt(covariance[2, 2])),
    }


def geometric_mean(values: pd.Series) -> float:
    return float(10.0 ** np.mean(np.log10(values.to_numpy(float))))


def bootstrap(
    system_data: pd.DataFrame, temperatures: np.ndarray, rng: np.random.Generator,
    bootstrap_replicates: int,
) -> pd.DataFrame:
    """Resample the three parent trajectories independently at each T."""
    rows: list[dict[str, float | str | bool]] = []
    by_temperature = {
        float(temperature): group["tau_Fs_1e_ps"].to_numpy(float)
        for temperature, group in system_data.groupby("temperature_K")
    }
    for replicate in range(1, bootstrap_replicates + 1):
        tau = np.array([
            geometric_mean(pd.Series(rng.choice(by_temperature[float(temperature)], size=len(by_temperature[float(temperature)]), replace=True)))
            for temperature in temperatures
        ])
        try:
            result = fit_vft(temperatures, tau)
            rows.append({"system": str(system_data["system"].iloc[0]), "bootstrap_replicate": replicate,
                         "fit_succeeded": True, **result})
        except (RuntimeError, ValueError, FloatingPointError):
            rows.append({"system": str(system_data["system"].iloc[0]), "bootstrap_replicate": replicate,
                         "fit_succeeded": False})
    return pd.DataFrame(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input", type=Path, default=TABLES / "equilibrium_relaxation_prod_2ns_summary.csv",
        help="Branch-level relaxation-summary CSV to fit.",
    )
    parser.add_argument(
        "--output-stem", default="preliminary_vft_2ns",
        help="Filename stem for figures, source tables, and the JSON provenance record.",
    )
    parser.add_argument(
        "--duration-label", default="2 ns",
        help="Label used in the figure title and exploratory-fit provenance.",
    )
    parser.add_argument(
        "--bootstrap-replicates", type=int, default=N_BOOTSTRAP,
        help="Number of replicate-resampling fits used only for the exploratory uncertainty interval.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.bootstrap_replicates < 1:
        raise SystemExit("--bootstrap-replicates must be positive.")
    input_path = args.input.resolve()
    if not input_path.exists():
        raise SystemExit(f"Missing branch summary: {input_path}")
    output_stem = args.output_stem
    out_table = TABLES / f"{output_stem}_all_finite.csv"
    out_bootstrap = TABLES / f"{output_stem}_bootstrap.csv"
    out_json = ROOT / "logs" / f"{output_stem}.json"
    out_figure_png = FIGURES / f"{output_stem}.png"
    out_figure_pdf = FIGURES / f"{output_stem}.pdf"
    FIGURES.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(input_path)
    finite = raw[
        np.isfinite(raw["tau_Fs_1e_ps"].astype(float))
        & (raw["tau_Fs_1e_ps"].astype(float) > 0.0)
    ].copy()
    finite["included_in_exploratory_fit"] = True

    rng = np.random.default_rng(RNG_SEED)
    summary_rows: list[dict[str, float | str | bool]] = []
    bootstrap_rows: list[pd.DataFrame] = []
    point_tables: dict[str, pd.DataFrame] = {}
    fit_results: dict[str, dict[str, float]] = {}

    for system in ("small", "large"):
        system_data = finite[finite["system"].eq(system)].copy()
        points = (
            system_data.groupby("temperature_K", as_index=False)
            .agg(
                n_finite_crossings=("tau_Fs_1e_ps", "count"),
                geometric_mean_tau_ps=("tau_Fs_1e_ps", geometric_mean),
                log10_tau_sd=("tau_Fs_1e_ps", lambda x: float(np.std(np.log10(x.to_numpy(float)), ddof=1))),
                all_completed_replicates_resolved=("resolved_within_one_fifth", "all"),
            )
            .sort_values("temperature_K")
        )
        temperatures = points["temperature_K"].to_numpy(float)
        tau_ps = points["geometric_mean_tau_ps"].to_numpy(float)
        result = fit_vft(temperatures, tau_ps)
        result.update({
            "system": system,
            "n_temperature_points": int(len(points)),
            "n_finite_crossings": int(len(system_data)),
            "n_temperature_points_all_completed_replicates_resolved": int(points["all_completed_replicates_resolved"].sum()),
            "fit_population": f"all finite {args.duration_label} Fs(q,t)=1/e crossings; unresolved points retained",
            "manuscript_eligible": False,
        })
        boot = bootstrap(system_data, temperatures, rng, args.bootstrap_replicates)
        successful = boot[boot["fit_succeeded"].astype(bool)]
        result["bootstrap_success_fraction"] = float(len(successful) / len(boot))
        for key in ("Tg_tau_100s_K", "A_log10_s", "B_K", "T0_K"):
            result[f"{key}_ci95_low"] = float(successful[key].quantile(0.025))
            result[f"{key}_ci95_high"] = float(successful[key].quantile(0.975))
        summary_rows.append(result)
        bootstrap_rows.append(boot)
        points["system"] = system
        points["vft_predicted_log10_tau_s"] = vft_log10_tau_s(temperatures, result["A_log10_s"], result["B_K"], result["T0_K"])
        point_tables[system] = points
        fit_results[system] = result

    summary = pd.DataFrame(summary_rows)
    summary.to_csv(out_table, index=False)
    pd.concat(bootstrap_rows, ignore_index=True).to_csv(out_bootstrap, index=False)
    with out_json.open("w") as handle:
        json.dump({"input": str(input_path), "rng_seed": RNG_SEED, "bootstrap_replicates": args.bootstrap_replicates,
                   "warning": "Exploratory only; fails acceptance-gated M1(b) criteria.",
                   "fits": summary.to_dict(orient="records")}, handle, indent=2)

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6), sharey=True, constrained_layout=True)
    labels = {"small": "100 chains × 10 monomers", "large": "2 chains × 1600 monomers"}
    colors = {"small": "#1f77b4", "large": "#d62728"}
    for ax, system in zip(axes, ("small", "large")):
        points, result = point_tables[system], fit_results[system]
        resolved = points["all_completed_replicates_resolved"].to_numpy(bool)
        y = np.log10(points["geometric_mean_tau_ps"].to_numpy(float) * 1e-12)
        yerr = points["log10_tau_sd"].fillna(0.0).to_numpy(float)
        ax.errorbar(points["temperature_K"], y, yerr=yerr, fmt="none", color=colors[system], alpha=0.65, capsize=3)
        ax.scatter(points.loc[resolved, "temperature_K"], y[resolved], s=48, color=colors[system], label="all completed replicas resolved")
        ax.scatter(points.loc[~resolved, "temperature_K"], y[~resolved], s=56, facecolors="none", edgecolors=colors[system], linewidths=1.8, label="includes unresolved crossing")
        curve_t = np.linspace(110.0, 430.0, 600)
        ax.plot(curve_t, vft_log10_tau_s(curve_t, result["A_log10_s"], result["B_K"], result["T0_K"]), color="black", lw=1.6, label="exploratory VFT fit")
        ax.axhline(2.0, color="0.35", ls="--", lw=1.0)
        ax.axvline(
            EXPERIMENTAL_REFERENCE_TG_K, color="#7c3aed", ls="-.", lw=1.0,
            label="experimental PVDF Tg ≈ 238.2 K (context only)",
        )
        ax.axvline(result["Tg_tau_100s_K"], color="0.35", ls="--", lw=1.0)
        ax.annotate(
                    f"exploratory Tg = {result['Tg_tau_100s_K']:.1f} K\n"
                    f"({result['Tg_tau_100s_K'] - 273.15:.1f} °C; "
                    f"Δexp = {result['Tg_tau_100s_K'] - EXPERIMENTAL_REFERENCE_TG_K:+.1f} K)",
                    xy=(result["Tg_tau_100s_K"], 2.0), xytext=(0.04, 0.94), textcoords="axes fraction",
                    va="top", fontsize=9, arrowprops={"arrowstyle": "-", "color": "0.35"})
        ax.set_title(labels[system])
        ax.set_xlim(110, 430)
        ax.set_ylim(-12.2, 3.1)
        ax.set_xlabel("Temperature (K)")
        ax.grid(alpha=0.22)
        ax.legend(frameon=False, fontsize=8, loc="lower right")
    axes[0].set_ylabel(r"$\log_{10}[\tau_\alpha\; (\mathrm{s})]$")
    fig.suptitle(f"Preliminary {args.duration_label} backbone-relaxation VFT fits — exploratory, not manuscript eligible", fontsize=12)
    fig.savefig(out_figure_png, dpi=240)
    fig.savefig(out_figure_pdf)
    plt.close(fig)


if __name__ == "__main__":
    main()

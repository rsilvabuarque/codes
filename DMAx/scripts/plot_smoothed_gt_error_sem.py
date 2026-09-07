#!/usr/bin/env python3
"""Create smoothed DMA glass-transition plots with replicate SEM bands."""

from __future__ import annotations

import argparse
import math
import os
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy.interpolate import PchipInterpolator
from scipy.signal import savgol_filter


METRICS = {
    "storage_modulus_MPa": {
        "title": "Storage Modulus",
        "ylabel": "Storage modulus (MPa)",
        "filename": "smoothed_storage_modulus_vs_temperature_error_sem.png",
        "color": "#0f766e",
    },
    "loss_modulus_MPa": {
        "title": "Loss Modulus",
        "ylabel": "Loss modulus (MPa)",
        "filename": "smoothed_loss_modulus_vs_temperature_error_sem.png",
        "color": "#7c2d12",
    },
    "tan_delta": {
        "title": "Loss Tangent",
        "ylabel": "tan(delta)",
        "filename": "smoothed_tan_delta_vs_temperature_error_sem.png",
        "color": "#4338ca",
    },
}

DEFAULT_RUN_DIRS = [
    Path("DMAx2_full_runs/PDMS_11mer_100chain_20260508"),
    Path("DMAx2_full_runs/PDMS_11mer_100chain_20260511_tension_method"),
]


def read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle) or {}
    return loaded if isinstance(loaded, dict) else {}


def find_config(sweep_dir: Path) -> Path | None:
    candidates = sorted(sweep_dir.glob("*config.yaml"))
    if not candidates:
        return None
    preferred_names = [
        "glass_transition_config.yaml",
        "glass_transition_refined_config.yaml",
        "density_equilibrated_glass_transition_config.yaml",
    ]
    by_name = {path.name: path for path in candidates}
    for name in preferred_names:
        if name in by_name:
            return by_name[name]
    return candidates[0]


def discover_sweeps(run_dir: Path) -> list[Path]:
    return sorted(
        path.parent
        for path in run_dir.rglob("glass_transition_dma_sweep.csv")
        if "plots" not in path.parts
    )


def mode_family_from_mode(mode: str) -> str:
    lowered = mode.lower()
    if "tension" in lowered:
        return "tension"
    if "shear" in lowered or "sxy" in lowered:
        return "shear"
    return "unknown"


def forcefield_label(config: dict[str, Any]) -> str:
    value = str(config.get("forcefield", {}).get("forcefield", "")).lower()
    if "opls" in value:
        return "OPLS"
    if "dreiding" in value:
        return "DREIDING"
    return value.upper() if value else "unknown"


def experiment_label(sweep_dir: Path, config: dict[str, Any], mode: str) -> str:
    forcefield = forcefield_label(config)
    family = mode_family_from_mode(mode)
    name = sweep_dir.name
    suffix = ""
    if "refined" in name:
        suffix = " refined"
    elif "density_equilibrated" in name:
        suffix = " density-equilibrated"
    return f"{forcefield} {family}{suffix}".strip()


def polymer_name(config: dict[str, Any], sweep_dir: Path) -> str:
    value = str(config.get("polymer", {}).get("name", "")).strip()
    if value:
        return value
    for parent in [sweep_dir, *sweep_dir.parents]:
        if parent.name:
            return parent.name
    return "polymer"


def polymer_display_name(config: dict[str, Any], sweep_dir: Path) -> str:
    name = polymer_name(config, sweep_dir)
    return name.replace("_", " ")


def artifact_prefix(config: dict[str, Any], sweep_dir: Path) -> str:
    name = polymer_name(config, sweep_dir).lower()
    if name.startswith("pdms"):
        return "pdms"
    if name.startswith("pvdf"):
        return "pvdf"
    cleaned = re.sub(r"[^a-z0-9]+", "_", name).strip("_")
    return cleaned or "polymer"


def first_float(values: Any, fallback: float = math.nan) -> float:
    if isinstance(values, list) and values:
        return float(values[0])
    if values is None:
        return fallback
    try:
        return float(values)
    except (TypeError, ValueError):
        return fallback


def first_sweep_strain(sweep: pd.DataFrame) -> float:
    if "strain" not in sweep or sweep["strain"].empty:
        return math.nan
    return first_float(sweep["strain"].iloc[0])


def sweep_metadata(config: dict[str, Any], sweep: pd.DataFrame) -> dict[str, Any]:
    production = config.get("production", {})
    gt = config.get("glass_transition", {})
    modes = production.get("modes") or []
    mode = str(modes[0]) if modes else ""
    signal = str(gt.get("tan_delta_signal") or production.get("recommended_signal") or "")
    parser = str(gt.get("tan_delta_parser") or "lockin")
    strain = first_float(production.get("strains"), first_sweep_strain(sweep))
    frequency = first_float(gt.get("tan_delta_frequency_ghz"), first_float(production.get("frequency_ghz")))
    return {
        "mode": mode,
        "signal": signal,
        "parser": parser,
        "strain": strain,
        "frequency_ghz": frequency,
        "mode_family": mode_family_from_mode(mode),
        "forcefield": forcefield_label(config),
    }


def close_filter(df: pd.DataFrame, column: str, value: float) -> pd.DataFrame:
    if column not in df or not np.isfinite(value):
        return df
    numeric = pd.to_numeric(df[column], errors="coerce")
    filtered = df[np.isclose(numeric, value, rtol=0, atol=1e-8)]
    return filtered if not filtered.empty else df


def frequency_token(frequency_ghz: float) -> str:
    if not np.isfinite(frequency_ghz):
        return "025p000"
    return f"{frequency_ghz:07.3f}".replace(".", "p")


def select_error_row(statistics: pd.DataFrame, meta: dict[str, Any]) -> pd.Series:
    subset = statistics.copy()
    for column in ["mode", "signal", "parser"]:
        value = meta.get(column)
        if column in subset and value:
            filtered = subset[subset[column].astype(str) == str(value)]
            if not filtered.empty:
                subset = filtered
    subset = close_filter(subset, "strain", float(meta.get("strain", math.nan)))
    subset = close_filter(subset, "frequency_ghz", float(meta.get("frequency_ghz", math.nan)))
    subset = close_filter(subset, "temperature_K", 300.0)
    if subset.empty:
        raise ValueError(
            "No matching error-statistics row found for "
            f"mode={meta.get('mode')}, signal={meta.get('signal')}, parser={meta.get('parser')}"
        )
    return subset.iloc[0]


def parse_report_value(report: str, label: str) -> float:
    match = re.search(rf"{re.escape(label)}:\s*`?([0-9.+\-eE]+)", report)
    return float(match.group(1)) if match else math.nan


def parse_report_bool(report: str, label: str) -> bool | None:
    match = re.search(rf"{re.escape(label)}:\s*`?(True|False)", report)
    if not match:
        return None
    return match.group(1) == "True"


def read_tg_metadata(sweep_dir: Path, sweep: pd.DataFrame) -> dict[str, Any]:
    fit_path = sweep_dir / "glass_transition_tandelta_fit.csv"
    if fit_path.exists():
        fit = pd.read_csv(fit_path)
        if not fit.empty:
            row = fit.iloc[0]
            return {
                "gt_k": float(row.get("tg_k", math.nan)),
                "peak_tg_k": float(row.get("peak_tg_k", math.nan)),
                "peak_at_edge": bool(row.get("peak_at_edge")) if "peak_at_edge" in row else None,
            }

    report_path = sweep_dir / "glass_transition_report.md"
    report = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    gt_k = parse_report_value(report, "Estimated Tg")
    peak_tg_k = parse_report_value(report, "tan(delta) peak temperature")
    peak_at_edge = parse_report_bool(report, "Peak at sweep edge")
    if not np.isfinite(peak_tg_k) and "tan_delta" in sweep:
        peak_tg_k = float(sweep.loc[sweep["tan_delta"].idxmax(), "temperature_K"])
    if peak_at_edge is None and np.isfinite(peak_tg_k):
        temps = sweep["temperature_K"].to_numpy(dtype=float)
        peak_at_edge = bool(np.isclose(peak_tg_k, np.nanmin(temps)) or np.isclose(peak_tg_k, np.nanmax(temps)))
    return {"gt_k": gt_k, "peak_tg_k": peak_tg_k, "peak_at_edge": peak_at_edge}


def read_expected_tg_metadata(sweep_dir: Path, config: dict[str, Any]) -> dict[str, Any]:
    gt_config = config.get("glass_transition", {}) if isinstance(config.get("glass_transition", {}), dict) else {}
    expected_tg_k = first_float(gt_config.get("expected_tg_k"), math.nan)
    prior_path = sweep_dir / "tg_prior.json"
    prior_source = ""
    if prior_path.exists():
        try:
            import json

            prior = json.loads(prior_path.read_text(encoding="utf-8"))
            if not np.isfinite(expected_tg_k):
                expected_tg_k = first_float(prior.get("tg_k"), math.nan)
            prior_source = str(prior.get("source") or prior.get("key") or "").strip()
        except (OSError, ValueError, TypeError):
            pass
    return {
        "expected_tg_k": expected_tg_k,
        "expected_tg_source": prior_source,
    }


def savgol_window(n_points: int, requested: int) -> int:
    if n_points < 3:
        return 1
    window = min(requested, n_points)
    if window % 2 == 0:
        window -= 1
    return max(window, 3)


def smooth_values(values: np.ndarray, requested_window: int) -> tuple[np.ndarray, int]:
    window = savgol_window(len(values), requested_window)
    if window < 3:
        return values.copy(), 1
    polyorder = min(2, window - 1)
    return savgol_filter(values, window_length=window, polyorder=polyorder, mode="interp"), window


def dense_curve(x: np.ndarray, y: np.ndarray, n_points: int = 500) -> tuple[np.ndarray, np.ndarray]:
    if len(x) < 2:
        return x, y
    order = np.argsort(x)
    x_sorted = x[order]
    y_sorted = y[order]
    unique_x, unique_idx = np.unique(x_sorted, return_index=True)
    unique_y = y_sorted[unique_idx]
    if len(unique_x) < 3:
        return unique_x, unique_y
    x_dense = np.linspace(float(unique_x.min()), float(unique_x.max()), n_points)
    interpolator = PchipInterpolator(unique_x, unique_y, extrapolate=False)
    return x_dense, interpolator(x_dense)


def aicc(rss: float, n_points: int, n_params: int) -> float:
    if n_points <= 0 or not np.isfinite(rss):
        return math.nan
    rss = max(float(rss), np.finfo(float).tiny)
    aic = n_points * math.log(rss / n_points) + 2 * n_params
    denom = n_points - n_params - 1
    if denom <= 0:
        return math.nan
    return aic + (2 * n_params * (n_params + 1)) / denom


def fit_single_line(x: np.ndarray, y: np.ndarray) -> dict[str, Any]:
    x_center = float(np.mean(x))
    design = np.column_stack([np.ones_like(x), x - x_center])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    pred = design @ coef
    rss = float(np.sum((y - pred) ** 2))
    return {
        "intercept_at_x_center": float(coef[0]),
        "x_center": x_center,
        "single_slope_per_K": float(coef[1]),
        "predicted": pred,
        "rss_single": rss,
        "aicc_single": aicc(rss, len(x), 2),
    }


def fit_continuous_piecewise(x: np.ndarray, y: np.ndarray, min_side: int = 5) -> dict[str, Any]:
    order = np.argsort(x)
    x = x[order]
    y = y[order]
    n_points = len(x)
    min_side = min(max(3, min_side), max(3, (n_points - 1) // 2))
    single = fit_single_line(x, y)

    best: dict[str, Any] | None = None
    for split in range(min_side, n_points - min_side + 1):
        breakpoint = float((x[split - 1] + x[split]) / 2.0)
        z = x - breakpoint
        hinge = np.maximum(0.0, z)
        design = np.column_stack([np.ones_like(x), z, hinge])
        coef, *_ = np.linalg.lstsq(design, y, rcond=None)
        pred = design @ coef
        rss = float(np.sum((y - pred) ** 2))
        candidate = {
            "piecewise_breakpoint_K": breakpoint,
            "left_intercept_at_break": float(coef[0]),
            "left_slope_per_K": float(coef[1]),
            "right_slope_per_K": float(coef[1] + coef[2]),
            "slope_change_per_K": float(coef[2]),
            "rss_piecewise": rss,
            "aicc_piecewise": aicc(rss, n_points, 4),
            "predicted": pred,
        }
        if best is None or rss < float(best["rss_piecewise"]):
            best = candidate

    if best is None:
        best = {
            "piecewise_breakpoint_K": math.nan,
            "left_intercept_at_break": math.nan,
            "left_slope_per_K": math.nan,
            "right_slope_per_K": math.nan,
            "slope_change_per_K": math.nan,
            "rss_piecewise": math.nan,
            "aicc_piecewise": math.nan,
            "predicted": np.full_like(y, np.nan),
        }
    delta_aicc = float(single["aicc_single"] - best["aicc_piecewise"])
    return {
        **single,
        **best,
        "n_fit_points": n_points,
        "fit_window_min_K": float(np.min(x)),
        "fit_window_max_K": float(np.max(x)),
        "delta_aicc_single_minus_piecewise": delta_aicc,
        "piecewise_preferred_by_aicc": bool(delta_aicc > 0),
        "strong_piecewise_support": bool(delta_aicc > 10),
    }


def piecewise_prediction(x: np.ndarray, fit: dict[str, Any]) -> np.ndarray:
    breakpoint = float(fit["piecewise_breakpoint_K"])
    left_intercept = float(fit["left_intercept_at_break"])
    left_slope = float(fit["left_slope_per_K"])
    right_slope = float(fit["right_slope_per_K"])
    y = np.empty_like(x, dtype=float)
    left = x <= breakpoint
    y[left] = left_intercept + left_slope * (x[left] - breakpoint)
    y[~left] = left_intercept + right_slope * (x[~left] - breakpoint)
    return y


def safe_markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return ""
    shown = df.copy()
    for column in shown.columns:
        if pd.api.types.is_float_dtype(shown[column]):
            shown[column] = shown[column].map(lambda value: "" if pd.isna(value) else f"{value:.4f}")
    widths = {
        column: max(len(str(column)), *(len(str(value)) for value in shown[column].astype(str)))
        for column in shown.columns
    }
    header = "| " + " | ".join(str(column).ljust(widths[column]) for column in shown.columns) + " |"
    rule = "| " + " | ".join("-" * widths[column] for column in shown.columns) + " |"
    rows = [
        "| " + " | ".join(str(row[column]).ljust(widths[column]) for column in shown.columns) + " |"
        for _, row in shown.iterrows()
    ]
    return "\n".join([header, rule, *rows])


def make_metric_plot(
    metric_df: pd.DataFrame,
    metric: str,
    label: str,
    plot_dir: Path,
    tg_meta: dict[str, Any],
    expected_tg_meta: dict[str, Any],
    experiment_title: str,
) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    spec = METRICS[metric]
    x = metric_df["temperature_K"].to_numpy(dtype=float)
    raw = metric_df["raw_value"].to_numpy(dtype=float)
    smoothed = metric_df["smoothed_value"].to_numpy(dtype=float)
    sem = float(metric_df["error_sem"].iloc[0])
    color = spec["color"]
    x_dense, y_dense = dense_curve(x, smoothed)

    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.fill_between(x_dense, y_dense - sem, y_dense + sem, color=color, alpha=0.18, linewidth=0, label="+/- SEM")
    ax.plot(x_dense, y_dense, color=color, linewidth=2.2, label="Smoothed curve")
    ax.scatter(x, raw, s=24, color="#4b5563", alpha=0.62, linewidth=0, label="Observed points")

    gt_k = tg_meta.get("gt_k")
    if gt_k is not None and np.isfinite(gt_k):
        ax.axvline(float(gt_k), color="#111827", linestyle="--", linewidth=1.1, label=f"DMAx2 Tg {float(gt_k):.2f} K")
    expected_tg_k = expected_tg_meta.get("expected_tg_k")
    if expected_tg_k is not None and np.isfinite(expected_tg_k):
        ax.axvline(
            float(expected_tg_k),
            color="#dc2626",
            linestyle="-.",
            linewidth=1.15,
            label=f"Experimental Tg {float(expected_tg_k):.2f} K",
        )
    peak_tg_k = tg_meta.get("peak_tg_k")
    if metric == "tan_delta" and peak_tg_k is not None and np.isfinite(peak_tg_k):
        ax.axvline(float(peak_tg_k), color="#6b7280", linestyle=":", linewidth=1.1, label=f"Peak {float(peak_tg_k):.2f} K")

    ax.set_title(f"{experiment_title}: {spec['title']} vs Temperature")
    ax.set_xlabel("Temperature (K)")
    ax.set_ylabel(spec["ylabel"])
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False, fontsize=9)
    ax.text(
        0.01,
        0.02,
        f"{label}; SEM from 300 K replicate error analysis",
        transform=ax.transAxes,
        fontsize=8.5,
        color="#374151",
    )
    fig.tight_layout()
    plot_dir.mkdir(parents=True, exist_ok=True)
    path = plot_dir / spec["filename"]
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def make_piecewise_metric_plot(
    metric_df: pd.DataFrame,
    metric: str,
    label: str,
    plot_dir: Path,
    tg_meta: dict[str, Any],
    experiment_title: str,
    fit: dict[str, Any],
) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    spec = METRICS[metric]
    x = metric_df["temperature_K"].to_numpy(dtype=float)
    raw = metric_df["raw_value"].to_numpy(dtype=float)
    smoothed = metric_df["smoothed_value"].to_numpy(dtype=float)
    sem = float(metric_df["error_sem"].iloc[0])
    color = spec["color"]
    x_dense, y_dense = dense_curve(x, smoothed)
    y_fit_dense = piecewise_prediction(x_dense, fit)
    breakpoint = float(fit["piecewise_breakpoint_K"])

    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.fill_between(x_dense, y_dense - sem, y_dense + sem, color=color, alpha=0.16, linewidth=0, label="+/- SEM")
    ax.plot(x_dense, y_dense, color=color, linewidth=2.0, label="Smoothed curve")
    ax.plot(x_dense, y_fit_dense, color="#111827", linewidth=1.8, linestyle="--", label="Two-regime linear fit")
    ax.scatter(x, raw, s=22, color="#4b5563", alpha=0.55, linewidth=0, label="Observed points")

    ax.axvline(breakpoint, color="#dc2626", linewidth=1.4, label=f"Slope change {breakpoint:.2f} K")
    gt_k = tg_meta.get("gt_k")
    if gt_k is not None and np.isfinite(gt_k):
        ax.axvline(float(gt_k), color="#6b7280", linestyle=":", linewidth=1.0, label=f"DMA Tg {float(gt_k):.2f} K")

    ax.text(
        0.02,
        0.04,
        "\n".join(
            [
                f"Slope change: {breakpoint:.2f} K",
                f"left slope: {float(fit['left_slope_per_K']):.4g} / K",
                f"right slope: {float(fit['right_slope_per_K']):.4g} / K",
                f"Delta AICc: {float(fit['delta_aicc_single_minus_piecewise']):.2f}",
            ]
        ),
        transform=ax.transAxes,
        fontsize=8.5,
        color="#111827",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#d1d5db", "alpha": 0.88},
    )
    ax.set_title(f"{experiment_title}: {spec['title']} Two-Regime Fit")
    ax.set_xlabel("Temperature (K)")
    ax.set_ylabel(spec["ylabel"])
    ax.grid(True, alpha=0.25)
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    plot_dir.mkdir(parents=True, exist_ok=True)
    path = plot_dir / spec["filename"].replace(".png", "_piecewise_linear_fit.png")
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def find_error_statistics(sweep_dir: Path, run_root: Path, mode_family: str, frequency_ghz: float) -> Path:
    freq_token = frequency_token(frequency_ghz)
    candidates = [
        run_root / f"05b_{mode_family}_error_analysis_25GHz" / "dma_error_statistics.csv",
        run_root
        / f"05b_{mode_family}_error_analysis_10_25GHz"
        / f"frequencies/f_{freq_token}GHz/dma_error_statistics.csv",
        run_root / f"05b_{mode_family}_error_analysis_10_25GHz" / "dma_error_statistics.csv",
        run_root / "05b_error_analysis_25GHz" / "dma_error_statistics.csv",
    ]
    for parent in [sweep_dir.parent, *sweep_dir.parents]:
        candidates.extend(
            [
                parent / f"05b_{mode_family}_error_analysis_25GHz" / "dma_error_statistics.csv",
                parent
                / f"05b_{mode_family}_error_analysis_10_25GHz"
                / f"frequencies/f_{freq_token}GHz/dma_error_statistics.csv",
                parent / f"05b_{mode_family}_error_analysis_10_25GHz" / "dma_error_statistics.csv",
                parent / "05b_error_analysis_25GHz" / "dma_error_statistics.csv",
            ]
        )
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(f"Could not find DMA error statistics for {sweep_dir} ({mode_family})")


def process_sweep(sweep_dir: Path, run_root: Path, window: int) -> dict[str, Path]:
    sweep_path = sweep_dir / "glass_transition_dma_sweep.csv"
    if not sweep_path.exists():
        raise FileNotFoundError(sweep_path)

    config_path = find_config(sweep_dir)
    config = read_yaml(config_path) if config_path else {}
    sweep = pd.read_csv(sweep_path).sort_values("temperature_K").reset_index(drop=True)
    meta = sweep_metadata(config, sweep)
    error_path = find_error_statistics(
        sweep_dir,
        run_root,
        str(meta["mode_family"]),
        float(meta.get("frequency_ghz", math.nan)),
    )
    statistics = pd.read_csv(error_path)
    error_row = select_error_row(statistics, meta)
    tg_meta = read_tg_metadata(sweep_dir, sweep)
    expected_tg_meta = read_expected_tg_metadata(sweep_dir, config)
    label = experiment_label(sweep_dir, config, str(meta["mode"]))
    polymer_label = polymer_display_name(config, sweep_dir)
    prefix = artifact_prefix(config, sweep_dir)
    experiment_title = f"{polymer_label} {label} DMA-GT"

    rows: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []
    for metric in METRICS:
        values = sweep[metric].to_numpy(dtype=float)
        smoothed, used_window = smooth_values(values, window)
        sem = float(error_row.get(f"{metric}_sem", math.nan))
        std = float(error_row.get(f"{metric}_std", math.nan))
        n_replicates = int(error_row.get("n_replicates", 0))
        for temperature, raw_value, smoothed_value in zip(sweep["temperature_K"], values, smoothed, strict=True):
            rows.append(
                {
                    "label": label,
                    "forcefield": meta["forcefield"],
                    "mode_family": meta["mode_family"],
                    "mode": meta["mode"],
                    "signal": meta["signal"],
                    "parser": meta["parser"],
                    "strain": meta["strain"],
                    "frequency_ghz": meta["frequency_ghz"],
                    "metric": metric,
                    "temperature_K": float(temperature),
                    "raw_value": float(raw_value),
                    "smoothed_value": float(smoothed_value),
                    "error_sem": sem,
                    "error_lower_sem": float(smoothed_value - sem) if np.isfinite(sem) else math.nan,
                    "error_upper_sem": float(smoothed_value + sem) if np.isfinite(sem) else math.nan,
                    "gt_k": tg_meta["gt_k"],
                    "peak_tg_k": tg_meta["peak_tg_k"],
                    "peak_at_edge": tg_meta["peak_at_edge"],
                    "savgol_window_points": used_window,
                    "error_replicates": n_replicates,
                }
            )
        summary_rows.append(
            {
                "label": label,
                "forcefield": meta["forcefield"],
                "mode_family": meta["mode_family"],
                "mode": meta["mode"],
                "signal": meta["signal"],
                "parser": meta["parser"],
                "strain": meta["strain"],
                "frequency_ghz": meta["frequency_ghz"],
                "metric": metric,
                "observed_points": int(len(sweep)),
                "temperature_min_K": float(sweep["temperature_K"].min()),
                "temperature_max_K": float(sweep["temperature_K"].max()),
                "savgol_window_points": used_window,
                "error_sem": sem,
                "error_std": std,
                "error_replicates": n_replicates,
                "gt_k": tg_meta["gt_k"],
                "experimental_tg_k": expected_tg_meta["expected_tg_k"],
                "peak_tg_k": tg_meta["peak_tg_k"],
                "peak_at_edge": tg_meta["peak_at_edge"],
            }
        )

    long_df = pd.DataFrame(rows)
    summary_df = pd.DataFrame(summary_rows)
    long_path = sweep_dir / f"{prefix}_dma_gt_smoothed_sweeps_with_error_sem.csv"
    summary_path = sweep_dir / f"{prefix}_dma_gt_smoothed_sweep_error_summary.csv"
    long_df.to_csv(long_path, index=False)
    summary_df.to_csv(summary_path, index=False)

    plot_dir = sweep_dir / "plots"
    plot_paths = {}
    piecewise_rows: list[dict[str, Any]] = []
    piecewise_plot_paths = {}
    for metric in METRICS:
        metric_df = long_df[long_df["metric"] == metric].copy()
        plot_paths[metric] = make_metric_plot(
            metric_df,
            metric,
            label,
            plot_dir,
            tg_meta,
            expected_tg_meta,
            experiment_title,
        )
        x = metric_df["temperature_K"].to_numpy(dtype=float)
        y = metric_df["smoothed_value"].to_numpy(dtype=float)
        fit = fit_continuous_piecewise(x, y)
        piecewise_rows.append(
            {
                "label": label,
                "forcefield": meta["forcefield"],
                "mode_family": meta["mode_family"],
                "mode": meta["mode"],
                "signal": meta["signal"],
                "parser": meta["parser"],
                "strain": meta["strain"],
                "frequency_ghz": meta["frequency_ghz"],
                "metric": metric,
                "gt_k": tg_meta["gt_k"],
                "peak_tg_k": tg_meta["peak_tg_k"],
                "peak_at_edge": tg_meta["peak_at_edge"],
                "fit_window_min_K": fit["fit_window_min_K"],
                "fit_window_max_K": fit["fit_window_max_K"],
                "n_fit_points": fit["n_fit_points"],
                "slope_change_temperature_K": fit["piecewise_breakpoint_K"],
                "break_minus_tg_K": float(fit["piecewise_breakpoint_K"] - tg_meta["gt_k"])
                if np.isfinite(tg_meta["gt_k"])
                else math.nan,
                "left_slope_per_K": fit["left_slope_per_K"],
                "right_slope_per_K": fit["right_slope_per_K"],
                "slope_change_per_K": fit["slope_change_per_K"],
                "single_slope_per_K": fit["single_slope_per_K"],
                "rss_single": fit["rss_single"],
                "rss_piecewise": fit["rss_piecewise"],
                "aicc_single": fit["aicc_single"],
                "aicc_piecewise": fit["aicc_piecewise"],
                "delta_aicc_single_minus_piecewise": fit["delta_aicc_single_minus_piecewise"],
                "piecewise_preferred_by_aicc": fit["piecewise_preferred_by_aicc"],
                "strong_piecewise_support": fit["strong_piecewise_support"],
            }
        )
        piecewise_plot_paths[metric] = make_piecewise_metric_plot(
            metric_df,
            metric,
            label,
            plot_dir,
            tg_meta,
            experiment_title,
            fit,
        )

    piecewise_df = pd.DataFrame(piecewise_rows)
    piecewise_path = sweep_dir / f"{prefix}_mechanical_piecewise_linear_fit_summary.csv"
    piecewise_df.to_csv(piecewise_path, index=False)

    method_note = (
        "Each glass-transition sweep was smoothed with a Savitzky-Golay filter "
        f"(polynomial order 2, requested window {window} points; shortened only if the sweep had fewer points). "
        "Shaded bands are constant +/- SEM values from the matching 300 K random-seed error-analysis statistics."
    )
    config_note = f"`{config_path.name}`" if config_path else "no config file found"
    md_path = sweep_dir / f"{prefix}_smoothed_mechanical_temperature_plots.md"
    md_path.write_text(
        "\n".join(
            [
                f"# {polymer_label} Smoothed Mechanical Temperature Plots With Error Bands",
                "",
                method_note,
                (
                    f"Experimental/prior Tg marker: `{expected_tg_meta['expected_tg_k']:.4f} K`"
                    if np.isfinite(expected_tg_meta["expected_tg_k"])
                    else "Experimental/prior Tg marker: `not available`"
                ),
                "",
                f"Source sweep: `{sweep_path.name}`",
                f"Source config: {config_note}",
                f"Error statistics: `{os.path.relpath(error_path, sweep_dir)}`",
                "",
                "## Error-Band Summary",
                "",
                safe_markdown_table(
                    summary_df[
                        [
                            "label",
                            "metric",
                            "observed_points",
                            "temperature_min_K",
                            "temperature_max_K",
                            "savgol_window_points",
                            "error_sem",
                            "error_std",
                            "error_replicates",
                            "gt_k",
                            "experimental_tg_k",
                            "peak_tg_k",
                            "peak_at_edge",
                        ]
                    ]
                ),
                "",
                "## Plots",
                "",
                *[f"- `plots/{Path(path).name}`" for path in plot_paths.values()],
                "",
                "## Data Products",
                "",
                f"- `{long_path.name}`",
                f"- `{summary_path.name}`",
                "",
                "## Two-Regime Linear Fits",
                "",
                "Each smoothed mechanical curve was fit across its observed temperature range with a continuous two-segment linear model. The reported slope-change temperature is the best-fit breakpoint between the two regimes; positive `delta_aicc_single_minus_piecewise` favors the two-regime model over a single straight line.",
                "",
                safe_markdown_table(
                    piecewise_df[
                        [
                            "label",
                            "metric",
                            "fit_window_min_K",
                            "fit_window_max_K",
                            "slope_change_temperature_K",
                            "break_minus_tg_K",
                            "left_slope_per_K",
                            "right_slope_per_K",
                            "slope_change_per_K",
                            "delta_aicc_single_minus_piecewise",
                            "piecewise_preferred_by_aicc",
                            "strong_piecewise_support",
                        ]
                    ]
                ),
                "",
                "Piecewise-fit plots:",
                "",
                *[f"- `plots/{Path(path).name}`" for path in piecewise_plot_paths.values()],
                "",
                "Piecewise-fit table:",
                "",
                f"- `{piecewise_path.name}`",
                "",
            ]
        ),
        encoding="utf-8",
    )

    return {
        "long_csv": long_path,
        "summary_csv": summary_path,
        "piecewise_csv": piecewise_path,
        "markdown": md_path,
        **plot_paths,
        **{f"{metric}_piecewise": path for metric, path in piecewise_plot_paths.items()},
    }


def infer_run_root(sweep_dir: Path) -> Path:
    for parent in [sweep_dir, *sweep_dir.parents]:
        if (
            (parent / "05b_error_analysis_25GHz" / "dma_error_statistics.csv").exists()
            or (parent / "05b_shear_error_analysis_25GHz" / "dma_error_statistics.csv").exists()
            or (parent / "05b_tension_error_analysis_25GHz" / "dma_error_statistics.csv").exists()
            or any(
                (parent / "05b_shear_error_analysis_10_25GHz/frequencies").glob(
                    "f_*GHz/dma_error_statistics.csv"
                )
            )
            or any(
                (parent / "05b_tension_error_analysis_10_25GHz/frequencies").glob(
                    "f_*GHz/dma_error_statistics.csv"
                )
            )
        ):
            return parent
    raise FileNotFoundError(f"Could not find 05b error-analysis statistics for {sweep_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", action="append", type=Path, help="Run directory to scan for Tg sweeps.")
    parser.add_argument("--sweep-dir", action="append", type=Path, help="Specific Tg sweep directory to process.")
    parser.add_argument("--savgol-window", type=int, default=9, help="Requested Savitzky-Golay window length.")
    args = parser.parse_args()

    sweep_dirs: list[Path] = []
    if args.sweep_dir:
        sweep_dirs.extend(path.resolve() for path in args.sweep_dir)
    else:
        run_dirs = args.run_dir if args.run_dir else DEFAULT_RUN_DIRS
        for run_dir in run_dirs:
            sweep_dirs.extend(discover_sweeps(run_dir))

    if not sweep_dirs:
        raise SystemExit("No glass_transition_dma_sweep.csv files found.")

    for sweep_dir in sweep_dirs:
        run_root = infer_run_root(sweep_dir)
        outputs = process_sweep(sweep_dir, run_root, args.savgol_window)
        print(f"Processed {sweep_dir}")
        for key, path in outputs.items():
            print(f"  {key}: {path}")


if __name__ == "__main__":
    main()

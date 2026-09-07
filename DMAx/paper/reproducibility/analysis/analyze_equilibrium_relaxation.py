#!/usr/bin/env python3
"""Analyze equilibrium PVDF trajectories and gate adaptive extensions."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import MDAnalysis as mda
from MDAnalysis.lib.distances import minimize_vectors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.signal import find_peaks, savgol_filter


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
CAMPAIGN = IMPL / "simulations/equilibrium_relaxation"
TABLES = IMPL / "source_tables"
FIGURES = IMPL / "figures"
CHECKPOINTS = {
    "prod_2ns": ["prod_2ns"],
    "prod_to5ns": ["prod_2ns", "prod_to5ns"],
    "prod_to10ns": ["prod_2ns", "prod_to5ns", "prod_to10ns"],
    "prod_to20ns": ["prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns"],
}
DURATION_NS = {"prod_2ns": 2.0, "prod_to5ns": 5.0, "prod_to10ns": 10.0, "prod_to20ns": 20.0}
NEXT_STAGE = {"prod_2ns": "prod_to5ns", "prod_to5ns": "prod_to10ns", "prod_to10ns": "prod_to20ns"}
TOPOLOGY = {
    "small": CAMPAIGN / "source_data/PVDF_100chains_10monomers.data",
    "large": CAMPAIGN / "source_data/PVDF_2chains_1600monomers.data",
}
STRUCTURE_FACTOR_DIRECTIONS = 128
# Production uses ``dump TRAJ all dcd 2000`` with a 0.5 fs timestep, hence
# exactly 1.0 ps between frames.  LAMMPS writes the DCD DELTA in its native
# convention, which MDAnalysis otherwise interprets as AKMA time and reports
# as 48.88821 ps.  Use the protocol-defined physical cadence for all time
# correlations; retain the reader value in each branch summary for audit.
TRAJECTORY_STRIDE_PS = 1.0


def load_data_universe(path: Path) -> mda.Universe:
    return mda.Universe(str(path), format="DATA", atom_style="id resid type charge x y z")


def select_structure_peak_index(q_values: np.ndarray, smooth: np.ndarray) -> int:
    """Select the dominant first-neighbor peak from a smoothed S(q)."""
    candidates, _ = find_peaks(smooth, prominence=max(0.03, 0.03 * float(np.ptp(smooth))))
    candidates = candidates[(q_values[candidates] >= 0.8) & (q_values[candidates] <= 2.0)]
    if len(candidates):
        # Select the principal first-neighbor peak, not a weak finite-size
        # pre-peak that can appear in the smaller simulation cell.
        return int(candidates[np.argmax(smooth[candidates])])
    mask = (q_values >= 0.8) & (q_values <= 2.5)
    return int(np.flatnonzero(mask)[np.argmax(smooth[mask])])


def estimate_structure_peak(
    path: Path, seed: int = 20260824,
    direction_count: int = STRUCTURE_FACTOR_DIRECTIONS,
) -> tuple[float, pd.DataFrame]:
    universe = load_data_universe(path)
    atom_types = np.asarray(universe.atoms.types).astype(int)
    positions = universe.atoms.positions[np.isin(atom_types, [1, 2, 4, 5])].astype(float)
    positions -= positions.mean(axis=0)
    q_values = np.linspace(0.5, 3.5, 151)
    rng = np.random.default_rng(seed)
    directions = rng.normal(size=(direction_count, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    sq = []
    for q in q_values:
        phases = positions @ (q * directions).T
        amplitudes = np.exp(1j * phases).sum(axis=0)
        sq.append(float(np.mean(np.abs(amplitudes) ** 2) / len(positions)))
    smooth = savgol_filter(np.asarray(sq), 11, 3)
    selected = select_structure_peak_index(q_values, smooth)
    table = pd.DataFrame(
        {
            "q_inverse_A": q_values,
            "S_backbone_q": sq,
            "S_backbone_q_smoothed": smooth,
            "selected_first_peak": np.arange(len(q_values)) == selected,
        }
    )
    return float(q_values[selected]), table


def estimate_all_q() -> pd.DataFrame:
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    rows = []
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for system, topology in TOPOLOGY.items():
        parent_structures = [
            CAMPAIGN / system / f"rep_{replicate:03d}/parent/parent.final.data"
            for replicate in (1, 2, 3)
        ]
        if all(path.exists() and path.stat().st_size > 0 for path in parent_structures):
            structures = parent_structures
            basis = "mean of three independent 450 K NPT parent final structures"
        else:
            structures = [topology]
            basis = "submitted equilibrated source structure (parent results unavailable)"
        replicate_tables = [estimate_structure_peak(path)[1] for path in structures]
        q_values = replicate_tables[0]["q_inverse_A"].to_numpy(float)
        raw = np.vstack([table["S_backbone_q"].to_numpy(float) for table in replicate_tables])
        mean = raw.mean(axis=0)
        standard_deviation = raw.std(axis=0, ddof=1) if len(raw) > 1 else np.zeros_like(mean)
        smooth = savgol_filter(mean, 11, 3)
        selected = select_structure_peak_index(q_values, smooth)
        q = float(q_values[selected])
        table = pd.DataFrame({
            "system": system,
            "q_inverse_A": q_values,
            "S_backbone_q_mean": mean,
            "S_backbone_q_standard_deviation": standard_deviation,
            "S_backbone_q_smoothed": smooth,
            "selected_first_peak": np.arange(len(q_values)) == selected,
            "structure_count": len(structures),
            "direction_count_per_structure": STRUCTURE_FACTOR_DIRECTIONS,
            "structure_basis": basis,
        })
        table.to_csv(TABLES / f"backbone_structure_factor_{system}.csv", index=False)
        rows.append({
            "system": system,
            "q_peak_inverse_A": q,
            "structure_basis": basis,
            "structure_count": len(structures),
            "direction_count_per_structure": STRUCTURE_FACTOR_DIRECTIONS,
            "structure_files": ";".join(str(path.relative_to(ROOT)) for path in structures),
            "analysis_topology": str(topology.relative_to(ROOT)),
        })
        ax.plot(table["q_inverse_A"], table["S_backbone_q_smoothed"], label=f"{system}: q={q:.2f} A^-1")
        ax.axvline(q, ls="--", lw=0.9)
    ax.set_xlabel("q (Å$^{-1}$)")
    ax.set_ylabel("Backbone-carbon S(q)")
    ax.set_title("Backbone structure-factor peak used for self-intermediate scattering")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURES / "backbone_structure_factor_q_selection.png", dpi=350, bbox_inches="tight")
    plt.close(fig)
    result = pd.DataFrame(rows)
    result.to_csv(TABLES / "backbone_q_selection.csv", index=False)
    return result


def cf2_topology(universe: mda.Universe) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    atom_types = np.asarray(universe.atoms.types).astype(int)
    bonds = np.asarray(universe.bonds.indices, dtype=int)
    adjacency: dict[int, list[int]] = {}
    for left, right in bonds:
        adjacency.setdefault(int(left), []).append(int(right))
        adjacency.setdefault(int(right), []).append(int(left))
    carbons, f1, f2 = [], [], []
    for carbon in np.flatnonzero(atom_types == 5):
        fluorines = [idx for idx in adjacency.get(int(carbon), []) if atom_types[idx] == 6]
        if len(fluorines) == 2:
            carbons.append(int(carbon))
            f1.append(fluorines[0])
            f2.append(fluorines[1])
    if not carbons:
        raise ValueError("No internal CF2 carbons with two bonded fluorines were found.")
    return np.asarray(carbons), np.asarray(f1), np.asarray(f2)


def trajectory_files(branch: Path, checkpoint: str) -> list[Path]:
    files = [branch / stage / "trajectory.dcd" for stage in CHECKPOINTS[checkpoint]]
    missing = [path for path in files if not path.exists() or path.stat().st_size == 0]
    if missing:
        raise FileNotFoundError(f"Missing trajectory segments: {missing}")
    return files


def cf2_orientation_vectors(
    xyz: np.ndarray, carbon: np.ndarray, fluorine_1: np.ndarray, fluorine_2: np.ndarray,
    box: np.ndarray | None,
) -> np.ndarray:
    """Return normalized C-to-F-pair vectors with bond-wise minimum imaging."""
    vector_1 = xyz[fluorine_1] - xyz[carbon]
    vector_2 = xyz[fluorine_2] - xyz[carbon]
    if box is not None and len(box) >= 6 and np.all(np.isfinite(box[:3])) and np.all(box[:3] > 0):
        vector_1 = minimize_vectors(vector_1, box)
        vector_2 = minimize_vectors(vector_2, box)
    vectors = 0.5 * (vector_1 + vector_2)
    norms = np.linalg.norm(vectors, axis=1)
    if np.any(norms <= np.finfo(float).eps):
        raise ValueError("A CF2 orientation vector has zero length.")
    return vectors / norms[:, None]


def load_observables(topology: Path, trajectories: list[Path]) -> tuple[np.ndarray, np.ndarray, float, float]:
    top = load_data_universe(topology)
    atom_types = np.asarray(top.atoms.types).astype(int)
    backbone = np.flatnonzero(np.isin(atom_types, [1, 2, 4, 5]))
    cf2, f1, f2 = cf2_topology(top)
    universe = mda.Universe(
        str(topology), *[str(path) for path in trajectories],
        topology_format="DATA", atom_style="id resid type charge x y z",
    )
    positions = np.empty((len(universe.trajectory), len(backbone), 3), dtype=np.float32)
    dipoles = np.empty((len(universe.trajectory), len(cf2), 3), dtype=np.float32)
    reader_dt_ps = float(universe.trajectory.dt)
    for frame_index, _ in enumerate(universe.trajectory):
        xyz = universe.atoms.positions
        positions[frame_index] = xyz[backbone]
        dipoles[frame_index] = cf2_orientation_vectors(xyz, cf2, f1, f2, universe.dimensions)
    return positions, dipoles, TRAJECTORY_STRIDE_PS, reader_dt_ps


def correlation_table(positions: np.ndarray, dipoles: np.ndarray, dt_ps: float, q: float) -> pd.DataFrame:
    n_frames = len(positions)
    lags = np.unique(np.r_[0, np.geomspace(1, n_frames - 1, 140).astype(int)])
    rng = np.random.default_rng(20260824)
    rows = []
    for lag in lags:
        if lag == 0:
            fs, c1, c2, origins = 1.0, 1.0, 1.0, n_frames
        else:
            possible = n_frames - lag
            if possible <= 64:
                origin_index = np.arange(possible)
            else:
                origin_index = np.sort(rng.choice(possible, size=64, replace=False))
            displacement = positions[origin_index + lag] - positions[origin_index]
            radius = np.linalg.norm(displacement, axis=-1)
            fs = float(np.mean(np.sinc(q * radius / np.pi)))
            dot = np.sum(dipoles[origin_index + lag] * dipoles[origin_index], axis=-1)
            c1 = float(np.mean(dot))
            c2 = float(np.mean(0.5 * (3.0 * dot**2 - 1.0)))
            origins = len(origin_index)
        rows.append({"lag_frames": int(lag), "time_ps": lag * dt_ps, "Fs": fs, "C1_CF2": c1, "C2_CF2": c2, "n_time_origins": origins})
    return pd.DataFrame(rows)


def crossing_time(time: np.ndarray, values: np.ndarray, target: float = math.exp(-1.0)) -> float:
    finite = np.isfinite(time) & np.isfinite(values)
    time, values = time[finite], values[finite]
    below = np.flatnonzero(values <= target)
    if not len(below) or below[0] == 0:
        return float("nan")
    idx = int(below[0])
    t0, t1 = time[idx - 1], time[idx]
    y0, y1 = values[idx - 1], values[idx]
    return float(t0 + (target - y0) * (t1 - t0) / (y1 - y0))


def stretched_exponential(time: np.ndarray, tau: float, beta: float) -> np.ndarray:
    return np.exp(-np.power(time / tau, beta))


def fit_stretched(time: np.ndarray, values: np.ndarray) -> tuple[float, float, float]:
    mask = np.isfinite(time) & np.isfinite(values) & (time > 0) & (values > 0.02) & (values < 0.98)
    if mask.sum() < 6:
        return float("nan"), float("nan"), float("nan")
    try:
        params, _ = curve_fit(
            stretched_exponential, time[mask], values[mask],
            p0=(max(np.median(time[mask]), 1e-3), 0.7),
            bounds=([1e-6, 0.1], [time.max() * 100.0, 1.5]), maxfev=20000,
        )
    except (RuntimeError, ValueError):
        return float("nan"), float("nan"), float("nan")
    residual = values[mask] - stretched_exponential(time[mask], *params)
    rmse = float(np.sqrt(np.mean(residual**2)))
    return float(params[0]), float(params[1]), rmse


def summarize_correlation(
    system: str,
    replicate: int,
    temperature: int,
    checkpoint: str,
    q: float,
    correlation: pd.DataFrame,
    n_frames: int,
    reader_dt_ps: float,
) -> dict:
    """Write one branch summary from a correlation table with physical time."""
    branch = CAMPAIGN / system / f"rep_{replicate:03d}/branches/T_{temperature}K"
    out_dir = branch / "analysis" / checkpoint
    out_dir.mkdir(parents=True, exist_ok=True)
    time = correlation["time_ps"].to_numpy(float)
    fs = correlation["Fs"].to_numpy(float)
    c1 = correlation["C1_CF2"].to_numpy(float)
    tau_fs = crossing_time(time, fs)
    tau_c1 = crossing_time(time, c1)
    tau_fit, beta, fit_rmse = fit_stretched(time, fs)
    duration_ps = float(time.max())
    result = {
        "system": system, "replicate": replicate, "temperature_K": temperature,
        "checkpoint": checkpoint, "trajectory_duration_ns": duration_ps / 1000.0,
        "trajectory_dt_ps": TRAJECTORY_STRIDE_PS,
        "dcd_reader_reported_dt_ps": reader_dt_ps,
        "n_frames": n_frames, "q_inverse_A": q,
        "tau_Fs_1e_ps": tau_fs, "tau_CF2_C1_1e_ps": tau_c1,
        "tau_Fs_stretched_ps": tau_fit, "stretch_beta": beta, "fit_rmse": fit_rmse,
        "resolved_within_one_fifth": bool(np.isfinite(tau_fs) and tau_fs <= duration_ps / 5.0),
    }
    previous = None
    checkpoint_names = list(CHECKPOINTS)
    idx = checkpoint_names.index(checkpoint)
    if idx > 0:
        previous_path = branch / "analysis" / checkpoint_names[idx - 1] / "relaxation_summary.json"
        if previous_path.exists():
            previous = json.loads(previous_path.read_text())
    if previous and np.isfinite(previous.get("tau_Fs_1e_ps", np.nan)) and np.isfinite(tau_fs):
        change = abs(tau_fs - previous["tau_Fs_1e_ps"]) / tau_fs
    else:
        change = float("nan")
    result["relative_tau_change_from_previous_checkpoint"] = change
    result["stable_within_10pct"] = bool(np.isfinite(change) and change <= 0.10)
    result["stop_production"] = bool(result["resolved_within_one_fifth"] and result["stable_within_10pct"])
    if checkpoint == "prod_to20ns":
        result["stop_production"] = True
        if result["resolved_within_one_fifth"] and result["stable_within_10pct"]:
            result["censoring"] = "resolved"
        elif result["resolved_within_one_fifth"]:
            result["censoring"] = "unstable_at_20ns"
        else:
            result["censoring"] = "right_censored_at_20ns"
    else:
        result["censoring"] = "resolved" if result["stop_production"] else "continue"
    (out_dir / "relaxation_summary.json").write_text(json.dumps(result, indent=2, allow_nan=True) + "\n")
    return result


def analyze_branch(system: str, replicate: int, temperature: int, checkpoint: str, q: float) -> dict:
    branch = CAMPAIGN / system / f"rep_{replicate:03d}/branches/T_{temperature}K"
    trajectories = trajectory_files(branch, checkpoint)
    positions, dipoles, dt_ps, reader_dt_ps = load_observables(TOPOLOGY[system], trajectories)
    correlation = correlation_table(positions, dipoles, dt_ps, q)
    out_dir = branch / "analysis" / checkpoint
    out_dir.mkdir(parents=True, exist_ok=True)
    correlation.to_csv(out_dir / "correlation_functions.csv", index=False)
    return summarize_correlation(
        system, replicate, temperature, checkpoint, q, correlation,
        len(positions), reader_dt_ps,
    )


def retime_existing_branch(system: str, replicate: int, temperature: int, checkpoint: str, q: float) -> dict:
    """Recompute times from saved correlation amplitudes without rereading DCDs.

    Correlation amplitudes depend only on coordinates and lag-frame indices. A
    corrected linear mapping from lag frames to physical time therefore gives
    an exact re-time when DCD metadata were misread.
    """
    branch = CAMPAIGN / system / f"rep_{replicate:03d}/branches/T_{temperature}K"
    out_dir = branch / "analysis" / checkpoint
    path = out_dir / "correlation_functions.csv"
    if not path.exists():
        raise FileNotFoundError(path)
    correlation = pd.read_csv(path)
    required = {"lag_frames", "Fs", "C1_CF2", "C2_CF2", "n_time_origins"}
    if not required.issubset(correlation.columns):
        missing = sorted(required - set(correlation.columns))
        raise ValueError(f"{path} lacks required correlation columns: {missing}")
    correlation["time_ps"] = correlation["lag_frames"].to_numpy(float) * TRAJECTORY_STRIDE_PS
    correlation.to_csv(path, index=False)
    previous = out_dir / "relaxation_summary.json"
    reader_dt_ps = float("nan")
    if previous.exists():
        prior = json.loads(previous.read_text())
        reader_dt_ps = float(prior.get("dcd_reader_reported_dt_ps", prior.get("trajectory_dt_ps", float("nan"))))
    n_frames = int(correlation["lag_frames"].max()) + 1
    return summarize_correlation(
        system, replicate, temperature, checkpoint, q, correlation,
        n_frames, reader_dt_ps,
    )


def retime_existing_checkpoint(checkpoint: str) -> pd.DataFrame:
    q_table = pd.read_csv(TABLES / "backbone_q_selection.csv").set_index("system")
    rows = []
    for system in TOPOLOGY:
        for replicate in (1, 2, 3):
            for temperature in range(280, 421, 20):
                rows.append(retime_existing_branch(
                    system, replicate, temperature, checkpoint,
                    float(q_table.loc[system, "q_peak_inverse_A"]),
                ))
    if len(rows) != 48:
        raise ValueError(f"Expected 48 retimed branches; found {len(rows)}.")
    return collect_checkpoint(checkpoint)


def collect_checkpoint(checkpoint: str) -> pd.DataFrame:
    rows = []
    for path in CAMPAIGN.glob(f"*/rep_*/branches/T_*K/analysis/{checkpoint}/relaxation_summary.json"):
        rows.append(json.loads(path.read_text()))
    result = pd.DataFrame(rows)
    if not result.empty:
        result = result.sort_values(["system", "temperature_K", "replicate"])
        result.to_csv(TABLES / f"equilibrium_relaxation_{checkpoint}_summary.csv", index=False)
    return result


def write_next_stage_tasks(checkpoint: str) -> Path | None:
    if checkpoint not in NEXT_STAGE:
        return None
    summary = collect_checkpoint(checkpoint)
    if summary.empty:
        raise ValueError(f"No analyzed {checkpoint} branches were found.")
    analysis_tasks = CAMPAIGN / f"analysis_{checkpoint}_tasks.tsv"
    if not analysis_tasks.exists():
        raise FileNotFoundError(f"Missing checkpoint-analysis manifest: {analysis_tasks}")
    expected = len(pd.read_csv(analysis_tasks, sep="\t"))
    keys = ["system", "replicate", "temperature_K", "checkpoint"]
    duplicate_count = int(summary.duplicated(keys).sum())
    if len(summary) != expected or duplicate_count:
        raise ValueError(
            f"Checkpoint {checkpoint} analysis is incomplete or duplicated: "
            f"found {len(summary)}/{expected} result rows and {duplicate_count} duplicate keys."
        )
    pending = summary[~summary["stop_production"]].copy()
    pending["system_order"] = pending["system"].map({"small": 0, "large": 1})
    pending = pending.sort_values(["replicate", "temperature_K", "system_order"])
    next_stage = NEXT_STAGE[checkpoint]
    rows = []
    for item in pending.itertuples(index=False):
        run_dir = CAMPAIGN / item.system / f"rep_{int(item.replicate):03d}/branches/T_{int(item.temperature_K)}K/{next_stage}"
        rows.append((str(run_dir.resolve()), f"in.{next_stage}", f"{next_stage}.log"))
    path = CAMPAIGN / f"{next_stage}_adaptive_tasks.tsv"
    pd.DataFrame(rows, columns=["run_dir", "input_file", "log_file"]).to_csv(path, sep="\t", index=False)
    return path


def vft_log10_tau(temperature: np.ndarray, a: float, b: float, t0: float) -> np.ndarray:
    return a + b / (temperature - t0)


def fit_vft(temperature: np.ndarray, tau_ps: np.ndarray) -> dict:
    temperature = np.asarray(temperature, float)
    tau_ps = np.asarray(tau_ps, float)
    mask = np.isfinite(temperature) & np.isfinite(tau_ps) & (tau_ps > 0)
    temperature, y = temperature[mask], np.log10(tau_ps[mask] * 1e-12)
    if len(temperature) < 4:
        raise ValueError("A three-parameter VFT fit requires at least four temperatures.")
    params, _ = curve_fit(
        vft_log10_tau, temperature, y,
        p0=(-12.0, 1000.0, max(1.0, float(temperature.min() - 80.0))),
        bounds=([-30.0, 1.0, 0.0], [5.0, 1e5, float(temperature.min() - 1.0)]), maxfev=100000,
    )
    a, b, t0 = map(float, params)
    pred = vft_log10_tau(temperature, *params)
    rmse = float(np.sqrt(np.mean((y - pred) ** 2)))
    tg_tau100 = t0 + b / (2.0 - a)
    # Sensitivity convention for a nominal 0.01 Hz experiment when
    # f=1/(2*pi*tau), i.e. tau=1/(2*pi*0.01 Hz).
    tg_2pi = t0 + b / (math.log10(100.0 / (2.0 * math.pi)) - a)
    return {"A_log10_s": a, "B_K": b, "T0_K": t0, "rmse_log10_tau": rmse,
            "Tg_tau_100s_K": tg_tau100, "Tg_f_1_over_2pi_tau_at_0p01Hz_K": tg_2pi}


def fit_arrhenius(temperature: np.ndarray, tau_ps: np.ndarray) -> dict:
    y = np.log10(np.asarray(tau_ps, float) * 1e-12)
    x = 1.0 / np.asarray(temperature, float)
    slope, intercept = np.polyfit(x, y, 1)
    pred = intercept + slope * x
    return {"A_log10_s": float(intercept), "B_K": float(slope),
            "rmse_log10_tau": float(np.sqrt(np.mean((y - pred) ** 2)))}


def information_criterion(residual: np.ndarray, parameters: int) -> dict[str, float]:
    residual = np.asarray(residual, float)
    n = len(residual)
    rss = max(float(np.sum(residual**2)), np.finfo(float).tiny)
    aic = n * math.log(rss / n) + 2.0 * parameters
    if n <= parameters + 1:
        aicc = float("inf")
    else:
        aicc = aic + 2.0 * parameters * (parameters + 1.0) / (n - parameters - 1.0)
    return {"rss_log10_tau": rss, "aic": aic, "aicc": aicc}


def collect_latest_branch_results() -> pd.DataFrame:
    """Return the latest analyzed checkpoint for every system/replicate/T."""
    rows = []
    order = list(CHECKPOINTS)
    for system in TOPOLOGY:
        for replicate in (1, 2, 3):
            for temperature in range(280, 421, 20):
                branch = CAMPAIGN / system / f"rep_{replicate:03d}/branches/T_{temperature}K/analysis"
                available = []
                for checkpoint in order:
                    path = branch / checkpoint / "relaxation_summary.json"
                    if path.exists():
                        available.append((order.index(checkpoint), path))
                if available:
                    _, path = max(available)
                    rows.append(json.loads(path.read_text()))
    result = pd.DataFrame(rows)
    if not result.empty:
        result = result.sort_values(["system", "temperature_K", "replicate"])
        result.to_csv(TABLES / "equilibrium_relaxation_latest_branch_summary.csv", index=False)
    return result


def aggregate_resolved_temperatures(latest: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (system, temperature), group in latest.groupby(["system", "temperature_K"]):
        resolved = group[
            group["resolved_within_one_fifth"].astype(bool)
            & group["stable_within_10pct"].astype(bool)
            & np.isfinite(group["tau_Fs_1e_ps"].astype(float))
        ]
        log_tau_s = np.log10(resolved["tau_Fs_1e_ps"].to_numpy(float) * 1e-12)
        rows.append(
            {
                "system": system,
                "temperature_K": float(temperature),
                "n_replicates_total": len(group),
                "n_replicates_resolved": len(resolved),
                "temperature_resolved": bool(len(resolved) >= 2),
                "mean_log10_tau_s": float(np.mean(log_tau_s)) if len(log_tau_s) else float("nan"),
                "sem_log10_tau_s": float(np.std(log_tau_s, ddof=1) / math.sqrt(len(log_tau_s))) if len(log_tau_s) >= 2 else float("nan"),
                "geometric_mean_tau_ps": float(10.0 ** np.mean(log_tau_s) * 1e12) if len(log_tau_s) else float("nan"),
                "minimum_checkpoint_ns": float(group["trajectory_duration_ns"].min()),
                "maximum_checkpoint_ns": float(group["trajectory_duration_ns"].max()),
                "right_censored_replicates": int((group["censoring"] == "right_censored_at_20ns").sum()),
                "unstable_at_20ns_replicates": int((group["censoring"] == "unstable_at_20ns").sum()),
            }
        )
    result = pd.DataFrame(rows).sort_values(["system", "temperature_K"])
    result.to_csv(TABLES / "equilibrium_relaxation_temperature_summary.csv", index=False)
    return result


def summarize_stretched_sensitivity(latest: pd.DataFrame) -> pd.DataFrame:
    """Summarize stretched-fit sensitivity only where the primary time resolved."""
    rows = []
    for system in TOPOLOGY:
        group = latest[latest["system"].eq(system)].copy()
        valid = group[
            group["resolved_within_one_fifth"].astype(bool)
            & group["stable_within_10pct"].astype(bool)
            & np.isfinite(group["tau_Fs_1e_ps"].astype(float))
            & np.isfinite(group["tau_Fs_stretched_ps"].astype(float))
            & np.isfinite(group["stretch_beta"].astype(float))
            & (group["tau_Fs_1e_ps"].astype(float) > 0)
            & (group["tau_Fs_stretched_ps"].astype(float) > 0)
        ].copy()
        ratio = valid["tau_Fs_stretched_ps"].to_numpy(float) / valid["tau_Fs_1e_ps"].to_numpy(float)
        beta = valid["stretch_beta"].to_numpy(float)
        rows.append({
            "system": system,
            "resolved_stable_branches": int(len(valid)),
            "tau_stretched_over_tau_1e_median": float(np.median(ratio)) if len(ratio) else float("nan"),
            "tau_stretched_over_tau_1e_q025": float(np.quantile(ratio, 0.025)) if len(ratio) else float("nan"),
            "tau_stretched_over_tau_1e_q975": float(np.quantile(ratio, 0.975)) if len(ratio) else float("nan"),
            "stretch_beta_median": float(np.median(beta)) if len(beta) else float("nan"),
            "stretch_beta_q025": float(np.quantile(beta, 0.025)) if len(beta) else float("nan"),
            "stretch_beta_q975": float(np.quantile(beta, 0.975)) if len(beta) else float("nan"),
            "selection_rule": "finite stretched fit among branches resolved within T/5 and stable within 10%",
        })
    result = pd.DataFrame(rows)
    result.to_csv(TABLES / "table_s3_stretched_exponential_sensitivity.csv", index=False)
    return result


def no_significant_monotonic_reversal(group: pd.DataFrame) -> bool:
    """Require no adjacent reversal larger than combined 95% uncertainty."""
    group = group.sort_values("temperature_K")
    means = group["mean_log10_tau_s"].to_numpy(float)
    sem = group["sem_log10_tau_s"].fillna(0.0).to_numpy(float)
    # tau should decrease as temperature increases.
    reversal = np.diff(means)
    tolerance = 1.96 * np.sqrt(sem[:-1] ** 2 + sem[1:] ** 2)
    return bool(np.all(reversal <= tolerance))


def vft_leave_one_temperature_out(temperature: np.ndarray, tau_ps: np.ndarray) -> pd.DataFrame:
    rows = []
    for index, omitted in enumerate(temperature):
        keep = np.arange(len(temperature)) != index
        try:
            fit = fit_vft(temperature[keep], tau_ps[keep])
            rows.append({"omitted_temperature_K": omitted, "fit_succeeded": True, **fit})
        except (RuntimeError, ValueError) as error:
            rows.append({"omitted_temperature_K": omitted, "fit_succeeded": False, "error": str(error)})
    return pd.DataFrame(rows)


def fit_system_models(system: str, temperatures: pd.DataFrame, bootstrap_replicates: int = 2000) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    resolved = temperatures[
        temperatures["system"].eq(system) & temperatures["temperature_resolved"].astype(bool)
    ].sort_values("temperature_K")
    t = resolved["temperature_K"].to_numpy(float)
    tau_ps = resolved["geometric_mean_tau_ps"].to_numpy(float)
    span_decades = float(np.ptp(resolved["mean_log10_tau_s"])) if len(resolved) else 0.0
    base = {
        "system": system,
        "resolved_temperatures": int(len(resolved)),
        "relaxation_span_decades": span_decades,
        "criterion_at_least_five_temperatures": bool(len(resolved) >= 5),
        "criterion_at_least_two_decades": bool(span_decades >= 2.0),
        "criterion_monotonic_within_uncertainty": bool(no_significant_monotonic_reversal(resolved)) if len(resolved) >= 2 else False,
        "loo_stability_threshold_K": 25.0,
    }
    if len(resolved) < 5:
        base.update({
            "vft_A_log10_s": float("nan"), "vft_B_K": float("nan"), "vft_T0_K": float("nan"),
            "vft_rmse_log10_tau": float("nan"), "vft_Tg_tau_100s_K": float("nan"),
            "vft_Tg_f_1_over_2pi_tau_at_0p01Hz_K": float("nan"),
            "vft_Tg_tau_100s_ci95_low_K": float("nan"), "vft_Tg_tau_100s_ci95_high_K": float("nan"),
            "arrhenius_A_log10_s": float("nan"), "arrhenius_B_K": float("nan"),
            "arrhenius_rmse_log10_tau": float("nan"), "criterion_physical_T0": False,
            "criterion_loo_stable": False, "loo_Tg_range_K": float("nan"),
            "bootstrap_success_fraction": 0.0, "vft_accepted": False,
            "inconclusive_reason": "fewer_than_five_resolved_temperatures",
        })
        return base, pd.DataFrame(), pd.DataFrame()

    try:
        vft = fit_vft(t, tau_ps)
        arr = fit_arrhenius(t, tau_ps)
    except (RuntimeError, ValueError, FloatingPointError) as error:
        base.update({
            "vft_A_log10_s": float("nan"), "vft_B_K": float("nan"), "vft_T0_K": float("nan"),
            "vft_rmse_log10_tau": float("nan"), "vft_Tg_tau_100s_K": float("nan"),
            "vft_Tg_f_1_over_2pi_tau_at_0p01Hz_K": float("nan"),
            "vft_Tg_tau_100s_ci95_low_K": float("nan"), "vft_Tg_tau_100s_ci95_high_K": float("nan"),
            "arrhenius_A_log10_s": float("nan"), "arrhenius_B_K": float("nan"),
            "arrhenius_rmse_log10_tau": float("nan"), "criterion_physical_T0": False,
            "criterion_loo_stable": False, "loo_Tg_range_K": float("nan"),
            "bootstrap_success_fraction": 0.0, "vft_accepted": False,
            "inconclusive_reason": f"model_fit_failed:{type(error).__name__}",
        })
        return base, pd.DataFrame(), pd.DataFrame()
    observed = np.log10(tau_ps * 1e-12)
    vft_pred = vft_log10_tau(t, vft["A_log10_s"], vft["B_K"], vft["T0_K"])
    arr_pred = arr["A_log10_s"] + arr["B_K"] / t
    vft.update(information_criterion(observed - vft_pred, 3))
    arr.update(information_criterion(observed - arr_pred, 2))

    loo = vft_leave_one_temperature_out(t, tau_ps)
    loo_path = TABLES / f"vft_leave_one_temperature_out_{system}.csv"
    loo.to_csv(loo_path, index=False)
    successful_loo = loo[loo["fit_succeeded"].astype(bool)]
    loo_all = bool(len(successful_loo) == len(loo))
    loo_range = (
        float(successful_loo["Tg_tau_100s_K"].max() - successful_loo["Tg_tau_100s_K"].min())
        if len(successful_loo) else float("inf")
    )
    physical_t0 = bool(0.0 < vft["T0_K"] < float(t.min()) and vft["Tg_tau_100s_K"] > vft["T0_K"])
    loo_stable = bool(loo_all and loo_range <= base["loo_stability_threshold_K"])

    rng = np.random.default_rng(20260824 + (0 if system == "small" else 1))
    boot_rows = []
    means = resolved["mean_log10_tau_s"].to_numpy(float)
    sem = resolved["sem_log10_tau_s"].to_numpy(float)
    for replicate in range(1, bootstrap_replicates + 1):
        sample_log = rng.normal(means, np.maximum(sem, 1e-6))
        try:
            fit = fit_vft(t, 10.0 ** sample_log * 1e12)
            boot_rows.append({"bootstrap_replicate": replicate, "fit_succeeded": True, **fit})
        except (RuntimeError, ValueError):
            boot_rows.append({"bootstrap_replicate": replicate, "fit_succeeded": False})
    bootstrap = pd.DataFrame(boot_rows)
    bootstrap.to_csv(TABLES / f"vft_parametric_bootstrap_{system}.csv", index=False)
    successful_boot = bootstrap[bootstrap["fit_succeeded"].astype(bool)]
    ci_low, ci_high = (float("nan"), float("nan"))
    if len(successful_boot):
        ci_low, ci_high = np.percentile(successful_boot["Tg_tau_100s_K"], [2.5, 97.5])

    accepted = bool(
        base["criterion_at_least_five_temperatures"]
        and base["criterion_at_least_two_decades"]
        and base["criterion_monotonic_within_uncertainty"]
        and physical_t0
        and loo_stable
    )
    base.update(
        {
            **{f"vft_{key}": value for key, value in vft.items()},
            **{f"arrhenius_{key}": value for key, value in arr.items()},
            "criterion_physical_T0": physical_t0,
            "criterion_loo_stable": loo_stable,
            "loo_Tg_range_K": loo_range,
            "bootstrap_success_fraction": float(len(successful_boot) / bootstrap_replicates),
            "vft_Tg_tau_100s_ci95_low_K": ci_low,
            "vft_Tg_tau_100s_ci95_high_K": ci_high,
            "vft_accepted": accepted,
            "inconclusive_reason": "" if accepted else "one_or_more_preregistered_acceptance_criteria_failed",
        }
    )
    prediction = pd.DataFrame(
        {
            "system": system,
            "temperature_K": t,
            "mean_log10_tau_s": observed,
            "vft_predicted_log10_tau_s": vft_pred,
            "arrhenius_predicted_log10_tau_s": arr_pred,
        }
    )
    return base, prediction, loo


def finalize_model_fits(allow_cost_cap_censoring: bool = False) -> pd.DataFrame:
    latest = collect_latest_branch_results()
    if latest.empty:
        raise ValueError("No analyzed equilibrium-relaxation branches were found.")
    if len(latest) != 48:
        raise ValueError(f"Expected one analyzed result for all 48 branches; found {len(latest)}.")
    continuing = latest[latest["censoring"].eq("continue")]
    if len(continuing) and not allow_cost_cap_censoring:
        raise ValueError(
            f"{len(continuing)} branches still request an extension. Run the next adaptive stage "
            "or pass --allow-cost-cap-censoring only after the 700-node-hour guard prevents it."
        )
    if len(continuing):
        latest.loc[latest["censoring"].eq("continue"), "censoring"] = "right_censored_by_700_node_hour_cap"
        latest.to_csv(TABLES / "equilibrium_relaxation_latest_branch_summary.csv", index=False)
    summarize_stretched_sensitivity(latest)
    temperatures = aggregate_resolved_temperatures(latest)
    summaries, predictions = [], []
    for system in TOPOLOGY:
        summary, prediction, _ = fit_system_models(system, temperatures)
        summaries.append(summary)
        if not prediction.empty:
            predictions.append(prediction)
    result = pd.DataFrame(summaries)
    result.to_csv(TABLES / "table_s3_vft_arrhenius_acceptance.csv", index=False)
    if predictions:
        pd.concat(predictions, ignore_index=True).to_csv(TABLES / "vft_arrhenius_predictions.csv", index=False)
    return result


def synthetic_vft_self_test() -> None:
    temperature = np.arange(300.0, 441.0, 20.0)
    expected = {"A_log10_s": -12.0, "B_K": 1000.0, "T0_K": 200.0}
    tau_s = 10.0 ** vft_log10_tau(temperature, expected["A_log10_s"], expected["B_K"], expected["T0_K"])
    result = fit_vft(temperature, tau_s * 1e12)
    assert abs(result["A_log10_s"] - expected["A_log10_s"]) < 1e-5
    assert abs(result["B_K"] - expected["B_K"]) < 1e-3
    assert abs(result["T0_K"] - expected["T0_K"]) < 1e-4
    # One fluorine crosses an orthogonal boundary; the orientation must use
    # the bonded minimum-image vector, not the unwrapped coordinate average.
    xyz = np.array([[9.8, 5.0, 5.0], [0.2, 5.3, 5.0], [9.4, 5.3, 5.0]])
    orientation = cf2_orientation_vectors(
        xyz, np.array([0]), np.array([1]), np.array([2]),
        np.array([10.0, 10.0, 10.0, 90.0, 90.0, 90.0]),
    )
    assert np.allclose(orientation[0], [0.0, 1.0, 0.0], atol=1e-7)
    (IMPL / "logs/vft_synthetic_recovery.json").write_text(json.dumps(result, indent=2) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--estimate-q", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--retime-existing", action="store_true",
        help="Rebuild summaries from saved lag-frame correlation tables using the protocol cadence.",
    )
    parser.add_argument("--system", choices=["small", "large"])
    parser.add_argument("--replicate", type=int, choices=[1, 2, 3])
    parser.add_argument("--temperature", type=int, choices=range(280, 421, 20))
    parser.add_argument("--checkpoint", choices=list(CHECKPOINTS))
    parser.add_argument("--write-next-stage", action="store_true")
    parser.add_argument("--fit-final", action="store_true")
    parser.add_argument("--allow-cost-cap-censoring", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.self_test:
        synthetic_vft_self_test()
    if args.retime_existing:
        if args.checkpoint is None:
            raise SystemExit("--retime-existing requires --checkpoint")
        print(retime_existing_checkpoint(args.checkpoint).to_string(index=False))
    if args.estimate_q:
        print(estimate_all_q().to_string(index=False))
    if args.system:
        if args.replicate is None or args.temperature is None or args.checkpoint is None:
            raise SystemExit("--system requires --replicate, --temperature, and --checkpoint")
        q_table = pd.read_csv(TABLES / "backbone_q_selection.csv").set_index("system")
        result = analyze_branch(args.system, args.replicate, args.temperature, args.checkpoint,
                                float(q_table.loc[args.system, "q_peak_inverse_A"]))
        print(json.dumps(result, indent=2, allow_nan=True))
    if args.write_next_stage:
        if args.checkpoint is None:
            raise SystemExit("--write-next-stage requires --checkpoint")
        print(write_next_stage_tasks(args.checkpoint))
    if args.fit_final:
        print(finalize_model_fits(args.allow_cost_cap_censoring).to_string(index=False))


if __name__ == "__main__":
    main()

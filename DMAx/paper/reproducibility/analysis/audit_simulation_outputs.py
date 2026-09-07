#!/usr/bin/env python3
"""Traceable completion and stationarity audit for DMAx R2 simulations."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
RELAX = IMPL / "simulations/equilibrium_relaxation"
DENSITY = IMPL / "simulations/PVDF_2x1600_density_inflection"
TABLES = IMPL / "source_tables"


def read_numeric_trace(path: Path, names: list[str]) -> pd.DataFrame:
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame(columns=names)
    data = pd.read_csv(path, sep=r"\s+", comment="#", header=None)
    if data.shape[1] != len(names):
        raise ValueError(f"{path} has {data.shape[1]} columns; expected {len(names)}")
    data.columns = names
    return data.replace([np.inf, -np.inf], np.nan).dropna()


def tail_relative_drift(values: pd.Series) -> float:
    values = values.dropna().to_numpy(float)
    if len(values) < 4:
        return float("nan")
    tail = values[len(values) // 2 :]
    left, right = np.array_split(tail, 2)
    scale = max(abs(float(np.mean(tail))), np.finfo(float).eps)
    return float(abs(np.mean(right) - np.mean(left)) / scale)


def log_completed(log_path: Path) -> bool:
    if not log_path.exists() or log_path.stat().st_size == 0:
        return False
    with log_path.open(errors="replace") as handle:
        tail = handle.readlines()[-80:]
    text = "".join(tail)
    return "Total wall time:" in text and "ERROR:" not in text


def stationarity_fields(trace: pd.DataFrame, target_temperature: float) -> dict:
    if trace.empty:
        return {
            "finite_trace": False, "trace_samples": 0, "mean_temperature_K": float("nan"),
            "temperature_abs_error_K": float("nan"), "temperature_within_tolerance": False,
            "density_tail_relative_drift": float("nan"), "density_tail_drift_lt_2pct": False,
            "energy_tail_relative_drift": float("nan"), "energy_tail_drift_lt_2pct": False,
        }
    mean_temperature = float(trace["temperature_K"].iloc[len(trace) // 2 :].mean())
    temperature_error = abs(mean_temperature - target_temperature)
    density_drift = tail_relative_drift(trace["density_g_cm3"])
    energy_drift = tail_relative_drift(trace["total_energy_kcal_mol"])
    return {
        "finite_trace": bool(np.isfinite(trace.to_numpy(float)).all()),
        "trace_samples": len(trace),
        "mean_temperature_K": mean_temperature,
        "temperature_abs_error_K": temperature_error,
        "temperature_within_tolerance": bool(temperature_error <= max(5.0, 0.02 * target_temperature)),
        "density_tail_relative_drift": density_drift,
        "density_tail_drift_lt_2pct": bool(np.isfinite(density_drift) and density_drift < 0.02),
        "energy_tail_relative_drift": energy_drift,
        "energy_tail_drift_lt_2pct": bool(np.isfinite(energy_drift) and energy_drift < 0.02),
    }


def audit_relaxation_stage(stage: str) -> pd.DataFrame:
    adaptive = RELAX / f"{stage}_adaptive_tasks.tsv"
    table = adaptive if adaptive.exists() else RELAX / f"{stage}_tasks.tsv"
    rows = []
    with table.open(newline="") as handle:
        for task_index, item in enumerate(csv.DictReader(handle, delimiter="\t")):
            run_dir = Path(item["run_dir"])
            parts = run_dir.relative_to(RELAX).parts
            system = parts[0]
            replicate = int(parts[1].split("_")[1])
            if stage == "parent":
                temperature = 450.0
                restart = run_dir / "parent.restart"
            else:
                temperature = float(parts[3].removeprefix("T_").removesuffix("K"))
                restart = run_dir / ("branch.restart" if stage == "prep" else "production.restart")
            trace = read_numeric_trace(
                run_dir / "thermodynamics.dat",
                ["step", "temperature_K", "pressure_atm", "density_g_cm3", "potential_energy_kcal_mol", "total_energy_kcal_mol"],
            )
            result = {
                "task_index": task_index, "system": system, "replicate": replicate,
                "temperature_K": temperature, "stage": stage, "run_dir": str(run_dir),
                "log_completed": log_completed(run_dir / item["log_file"]),
                "restart_present": restart.exists() and restart.stat().st_size > 0,
            }
            expected_trace_samples = {
                "parent": 200, "prep": 200, "prod_2ns": 200,
                "prod_to5ns": 300, "prod_to10ns": 500, "prod_to20ns": 1000,
            }[stage]
            if stage.startswith("prod"):
                trajectory = run_dir / "trajectory.dcd"
                result["trajectory_present"] = trajectory.exists() and trajectory.stat().st_size > 0
            result.update(stationarity_fields(trace, temperature))
            result["minimum_expected_trace_samples"] = expected_trace_samples
            result["trace_samples_sufficient"] = bool(result["trace_samples"] >= expected_trace_samples)
            result["accepted"] = bool(
                result["log_completed"] and result["restart_present"]
                and result.get("trajectory_present", True) and result["finite_trace"]
                and result["temperature_within_tolerance"]
                and result["density_tail_drift_lt_2pct"] and result["energy_tail_drift_lt_2pct"]
                and result["trace_samples_sufficient"]
            )
            rows.append(result)
    output = pd.DataFrame(rows)
    output.to_csv(TABLES / f"simulation_audit_equilibrium_{stage}.csv", index=False)
    return output


def audit_density() -> pd.DataFrame:
    grid = pd.read_csv(DENSITY / "temperature_grid.csv")
    rows = []
    for task_index, item in grid.iterrows():
        temperature = float(item["temperature_K"])
        token = f"{temperature:.3f}".replace(".", "p")
        run_dir = DENSITY / f"temperatures/T_{token}K"
        trace = read_numeric_trace(
            run_dir / "density_trace.dat",
            ["step", "temperature_K", "pressure_atm", "density_g_cm3", "volume_A3", "lx_A", "ly_A", "lz_A"],
        )
        # Density traces omit energy, so reuse density for the generic drift
        # helper and remove the energy fields from the final record.
        if not trace.empty:
            trace["total_energy_kcal_mol"] = trace["density_g_cm3"]
        result = {
            "task_index": int(task_index), "temperature_K": temperature,
            "run_dir": str(run_dir),
            "log_completed": log_completed(run_dir / f"PVDF_2x1600.density_T_{token}K.driver.log"),
            "final_data_present": any((run_dir / "data").glob("*.final.data")),
        }
        result.update(stationarity_fields(trace, temperature))
        result.pop("energy_tail_relative_drift", None)
        result.pop("energy_tail_drift_lt_2pct", None)
        result["accepted"] = bool(
            result["log_completed"] and result["final_data_present"] and result["finite_trace"]
            and result["temperature_within_tolerance"] and result["density_tail_drift_lt_2pct"]
            and result["trace_samples"] >= 200
        )
        rows.append(result)
    output = pd.DataFrame(rows)
    output.to_csv(TABLES / "simulation_audit_large_density.csv", index=False)
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--density", action="store_true")
    parser.add_argument("--relaxation-stage", choices=("parent", "prep", "prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns"))
    args = parser.parse_args()
    if not args.density and not args.relaxation_stage:
        parser.error("choose --density and/or --relaxation-stage")
    if args.density:
        table = audit_density()
        print(f"density accepted {int(table['accepted'].sum())}/{len(table)}")
    if args.relaxation_stage:
        table = audit_relaxation_stage(args.relaxation_stage)
        print(f"{args.relaxation_stage} accepted {int(table['accepted'].sum())}/{len(table)}")


if __name__ == "__main__":
    main()

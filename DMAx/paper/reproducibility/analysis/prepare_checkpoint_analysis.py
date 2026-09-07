#!/usr/bin/env python3
"""Prepare a traceable 48-branch analysis task table for one checkpoint."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
CAMPAIGN = ROOT / "for_chat_gpt/revision_vF2/implementation/simulations/equilibrium_relaxation"
CHECKPOINTS = ("prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint", choices=CHECKPOINTS)
    parser.add_argument(
        "--task-indices",
        help="Optional comma-separated production-task indices for a traceable partial checkpoint analysis.",
    )
    parser.add_argument(
        "--output-name",
        help="Optional TSV filename relative to the campaign directory.",
    )
    args = parser.parse_args()
    adaptive = CAMPAIGN / f"{args.checkpoint}_adaptive_tasks.tsv"
    if adaptive.exists():
        submitted = pd.read_csv(adaptive, sep="\t")
        rows = []
        for run_dir in submitted["run_dir"].map(Path):
            parts = run_dir.relative_to(CAMPAIGN).parts
            rows.append({
                "system": parts[0], "replicate": int(parts[1].split("_")[1]),
                "temperature": int(parts[3].removeprefix("T_").removesuffix("K")),
                "checkpoint": args.checkpoint,
            })
        tasks = pd.DataFrame(rows)
    else:
        manifest = pd.read_csv(CAMPAIGN / "simulation_manifest.csv")
        tasks = manifest[manifest["stage"].eq(args.checkpoint)][
            ["system", "replicate", "temperature_K", "stage"]
        ].copy()
        tasks.columns = ["system", "replicate", "temperature", "checkpoint"]
    tasks["system_order"] = tasks["system"].map({"small": 0, "large": 1})
    tasks = tasks.sort_values(["replicate", "temperature", "system_order"]).drop(columns="system_order")
    if args.task_indices:
        try:
            indices = sorted({int(value) for value in args.task_indices.split(",") if value.strip()})
        except ValueError as error:
            raise SystemExit("--task-indices must be comma-separated integers.") from error
        if not indices or indices[0] < 0 or indices[-1] >= len(tasks):
            raise SystemExit(f"--task-indices must lie between 0 and {len(tasks) - 1}.")
        tasks = tasks.iloc[indices].reset_index(drop=True)
    path = CAMPAIGN / (args.output_name or f"analysis_{args.checkpoint}_tasks.tsv")
    if path.parent != CAMPAIGN:
        raise SystemExit("--output-name must be a filename in the campaign directory.")
    tasks.to_csv(path, sep="\t", index=False)
    print(path)
    allocations = math.ceil(len(tasks) / 4)
    print(
        f"tasks={len(tasks)}; allocations={allocations} at four branch analyses/node; "
        f"requested ceiling at 1 h/allocation={float(allocations):.1f} node-hours"
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Audit and safely release DMAx R2 Slurm stages under the 700 node-hour cap."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
CAMPAIGN = IMPL / "simulations/equilibrium_relaxation"
LEDGER = IMPL / "manifests/submitted_jobs.json"
CAP_NODE_HOURS = 700.0
CPU_ACCOUNT = "m5397"
LOGS = IMPL / "logs"
STAGES = ("parent", "prep", "prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns")
ANALYSIS_CHECKPOINTS = ("prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns")
ANALYSIS_TASKS_PER_NODE = 4
PRIOR_STAGE = {
    "prep": "parent", "prod_2ns": "prep", "prod_to5ns": "prod_2ns",
    "prod_to10ns": "prod_to5ns", "prod_to20ns": "prod_to10ns",
}


def run(command: list[str], check: bool = True) -> str:
    result = subprocess.run(command, check=check, text=True, capture_output=True)
    return result.stdout.strip()


def parse_duration_hours(value: str) -> float:
    days = 0
    if "-" in value:
        day_text, value = value.split("-", 1)
        days = int(day_text)
    parts = [int(part) for part in value.split(":")]
    if len(parts) == 3:
        hours, minutes, seconds = parts
    elif len(parts) == 2:
        hours, minutes, seconds = 0, *parts
    else:
        raise ValueError(f"Unsupported Slurm duration: {value}")
    return 24.0 * days + hours + minutes / 60.0 + seconds / 3600.0


def job_id_from_output(text: str) -> str:
    match = re.search(r"Submitted batch job (\d+)", text)
    if not match:
        raise ValueError(f"Could not parse job ID from: {text}")
    return match.group(1)


def load_ledger() -> dict:
    if not LEDGER.exists():
        return {"account_cpu": CPU_ACCOUNT, "account_gpu_if_needed": "m5397_g", "submissions": []}
    data = json.loads(LEDGER.read_text())
    for item in data.get("submissions", []):
        if "job_id" not in item and "sbatch_output" in item:
            item["job_id"] = job_id_from_output(item["sbatch_output"])
        if item.get("campaign") == "large_density":
            item.setdefault("stage", "density")
            item.setdefault("account", CPU_ACCOUNT)
            item.setdefault("task_count", 40)
            item.setdefault("requested_ceiling_node_hours", 80.0)
        elif item.get("campaign") == "equilibrium_parent":
            item.setdefault("stage", "parent")
            item.setdefault("account", CPU_ACCOUNT)
            item.setdefault("task_count", 6)
            # This first submission preceded the tightened 2.5 h input limit.
            item.setdefault("requested_ceiling_node_hours", 24.0)
    return data


def save_ledger(data: dict) -> None:
    LEDGER.write_text(json.dumps(data, indent=2) + "\n")


def task_count(path: Path) -> int:
    with path.open(newline="") as handle:
        return max(0, sum(1 for _ in csv.reader(handle, delimiter="\t")) - 1)


def stage_task_table(stage: str) -> Path:
    adaptive = CAMPAIGN / f"{stage}_adaptive_tasks.tsv"
    return adaptive if adaptive.exists() else CAMPAIGN / f"{stage}_tasks.tsv"


def stage_walltime_hours(stage: str) -> float:
    script = CAMPAIGN / f"{stage}_array.slurm"
    for line in script.read_text().splitlines():
        if line.startswith("#SBATCH -t "):
            return parse_duration_hours(line.split(maxsplit=2)[2])
    raise ValueError(f"No walltime found in {script}")


def sacct_rows(job_ids: list[str]) -> list[dict]:
    if not job_ids:
        return []
    output = run([
        "sacct", "-n", "-P", "-j", ",".join(job_ids),
        "-o", "JobIDRaw,State,ElapsedRaw,AllocNodes",
    ], check=False)
    rows = []
    for line in output.splitlines():
        fields = line.split("|")
        if len(fields) < 4:
            continue
        job_id, state, elapsed, nodes = fields[:4]
        if "." in job_id or not nodes.isdigit() or int(nodes) <= 0:
            continue
        # Array roots have no underscore; count their elements, not the root.
        if any(job_id == root and any(row["job_id"].startswith(root + "_") for row in rows) for root in job_ids):
            continue
        rows.append({
            "job_id": job_id, "state": state.split()[0],
            "elapsed_seconds": int(elapsed or 0), "nodes": int(nodes),
        })
    # Drop a scalar/array-root record when task records for the same root exist.
    task_roots = {row["job_id"].split("_")[0] for row in rows if "_" in row["job_id"]}
    return [row for row in rows if not (row["job_id"] in task_roots)]


def usage_status(data: dict) -> dict:
    ids = [str(item["job_id"]) for item in data.get("submissions", []) if item.get("job_id")]
    rows = sacct_rows(ids)
    active = []
    if ids:
        queued = run(["squeue", "-h", "-j", ",".join(ids), "-o", "%i|%T|%M|%l|%D"], check=False)
        for line in queued.splitlines():
            fields = line.split("|")
            if len(fields) == 5:
                active.append({
                    "job_id": fields[0], "state": fields[1], "elapsed": fields[2],
                    "time_limit": fields[3], "nodes": int(fields[4]),
                })
    active_roots = {re.match(r"(\d+)", item["job_id"]).group(1) for item in active}
    active_states = {"PENDING", "RUNNING", "CONFIGURING", "COMPLETING", "SUSPENDED", "REQUEUED"}
    completed_actual = sum(
        row["elapsed_seconds"] * row["nodes"] / 3600.0
        for row in rows if row["state"] not in active_states
    )
    running_actual = sum(
        row["elapsed_seconds"] * row["nodes"] / 3600.0
        for row in rows if row["state"] in active_states
    )
    active_requested = sum(
        float(item.get("requested_ceiling_node_hours", 0.0))
        for item in data.get("submissions", []) if str(item.get("job_id")) in active_roots
    )
    return {
        "actual_node_hours_completed": completed_actual,
        "actual_node_hours_running_so_far": running_actual,
        "active_requested_ceiling_node_hours": active_requested,
        "active_records": active, "accounted_records": rows,
    }


def assert_prerequisite_complete(stage: str) -> None:
    prior = PRIOR_STAGE.get(stage)
    if not prior:
        return
    prior_table = stage_task_table(prior)
    missing = []
    with prior_table.open(newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            run_dir = Path(row["run_dir"])
            expected = "parent.restart" if prior == "parent" else (
                "branch.restart" if prior == "prep" else "production.restart"
            )
            if not (run_dir / expected).exists():
                missing.append(str(run_dir / expected))
    if missing:
        raise SystemExit(f"Prerequisite {prior} is incomplete: {len(missing)} restart files are missing.")
    audit = IMPL / "source_tables" / f"simulation_audit_equilibrium_{prior}.csv"
    if not audit.exists():
        raise SystemExit(f"Prerequisite {prior} has not passed the required stationarity audit: {audit} is missing.")
    with audit.open(newline="") as handle:
        audit_rows = list(csv.DictReader(handle))
    rejected = [row for row in audit_rows if row.get("accepted", "").lower() != "true"]
    if len(audit_rows) != task_count(prior_table) or rejected:
        raise SystemExit(
            f"Prerequisite {prior} stationarity audit is not fully accepted: "
            f"{len(audit_rows) - len(rejected)}/{task_count(prior_table)} accepted."
        )


def submit_checkpoint_analysis(
    checkpoint: str,
    account: str,
    execute: bool,
    resubmit_reason: str | None = None,
    task_indices: list[int] | None = None,
    partial_reason: str | None = None,
) -> dict:
    if account != CPU_ACCOUNT:
        raise SystemExit(f"CPU campaign is authorized only for {CPU_ACCOUNT}; got {account}.")
    if checkpoint not in ANALYSIS_CHECKPOINTS:
        raise SystemExit(f"Unknown checkpoint {checkpoint}.")
    production_table = stage_task_table(checkpoint)
    expected = task_count(production_table)
    is_partial = task_indices is not None
    if is_partial:
        task_indices = sorted(set(task_indices))
        if not partial_reason:
            raise SystemExit("--partial-analysis-reason is required with --analysis-task-indices.")
        if not task_indices or task_indices[0] < 0 or task_indices[-1] >= expected:
            raise SystemExit(f"Partial analysis indices must lie between 0 and {expected - 1}.")
        with production_table.open(newline="") as handle:
            production_rows = list(csv.DictReader(handle, delimiter="\t"))
        missing = []
        for index in task_indices:
            run_dir = Path(production_rows[index]["run_dir"])
            if not (run_dir / "trajectory.dcd").exists() or not (run_dir / "production.restart").exists():
                missing.append(str(run_dir))
        if missing:
            raise SystemExit(f"Partial checkpoint analysis has {len(missing)} incomplete selected branches: {missing[:3]}")
    else:
        audit = IMPL / "source_tables" / f"simulation_audit_equilibrium_{checkpoint}.csv"
        if not audit.exists():
            raise SystemExit(f"Run the {checkpoint} output/stationarity audit before analysis: {audit} is missing.")
        with audit.open(newline="") as handle:
            audit_rows = list(csv.DictReader(handle))
        rejected = [row for row in audit_rows if row.get("accepted", "").lower() != "true"]
        if len(audit_rows) != expected or rejected:
            raise SystemExit(
                f"Checkpoint {checkpoint} audit is not fully accepted: "
                f"{len(audit_rows) - len(rejected)}/{expected} accepted."
            )

    prepare = IMPL / "analysis" / "prepare_checkpoint_analysis.py"
    if is_partial:
        suffix = f"partial_{task_indices[0]}_{task_indices[-1]}"
        table = CAMPAIGN / f"analysis_{checkpoint}_{suffix}_tasks.tsv"
        run([
            "python", str(prepare), checkpoint,
            "--task-indices", ",".join(str(index) for index in task_indices),
            "--output-name", table.name,
        ])
    else:
        run(["python", str(prepare), checkpoint])
        table = CAMPAIGN / f"analysis_{checkpoint}_tasks.tsv"
    count = task_count(table)
    data = load_ledger()
    status = usage_status(data)
    base_ledger_stage = f"analysis_{checkpoint}" + ("_partial" if is_partial else "")
    previous = [
        item for item in data.get("submissions", [])
        if item.get("stage") == base_ledger_stage
        or str(item.get("stage", "")).startswith(base_ledger_stage + "_reanalysis_")
    ]
    if previous and not resubmit_reason:
        raise SystemExit(
            f"Stage {base_ledger_stage} is already recorded in the submission ledger; "
            "provide --resubmit-analysis-reason for a traceable reanalysis."
        )
    ledger_stage = (
        f"{base_ledger_stage}_reanalysis_{len(previous)}"
        if previous else base_ledger_stage
    )
    allocation_count = math.ceil(count / ANALYSIS_TASKS_PER_NODE)
    ceiling = 1.0 * allocation_count
    projected = (
        status["actual_node_hours_completed"]
        + status["active_requested_ceiling_node_hours"] + ceiling
    )
    decision = {
        "stage": f"analysis_{checkpoint}", "task_table": str(table), "task_count": count,
        "ledger_stage": ledger_stage,
        "allocation_count": allocation_count, "analysis_tasks_per_node": ANALYSIS_TASKS_PER_NODE,
        "requested_ceiling_node_hours": ceiling,
        "actual_node_hours_completed": status["actual_node_hours_completed"],
        "active_requested_ceiling_node_hours": status["active_requested_ceiling_node_hours"],
        "projected_node_hours": projected, "cap_node_hours": CAP_NODE_HOURS,
        "allowed": projected <= CAP_NODE_HOURS,
        "resubmit_reason": resubmit_reason,
        "partial": is_partial,
        "task_indices": task_indices if is_partial else list(range(expected)),
        "partial_reason": partial_reason if is_partial else None,
    }
    if projected > CAP_NODE_HOURS:
        LOGS.mkdir(parents=True, exist_ok=True)
        (LOGS / f"campaign_cap_decision_analysis_{checkpoint}.json").write_text(
            json.dumps(decision, indent=2) + "\n"
        )
        raise SystemExit(json.dumps(decision, indent=2))
    if not execute:
        decision["action"] = "dry_run"
        return decision
    script = CAMPAIGN / "analyze_checkpoint_array.slurm"
    analyzer = IMPL / "analysis" / "analyze_equilibrium_relaxation.py"
    command = [
        "sbatch", "-A", account, f"--array=0-{allocation_count - 1}%12",
        f"--export=ALL,TASK_TABLE={table.resolve()},ANALYSIS_SCRIPT={analyzer.resolve()}",
        str(script),
    ]
    output = run(command)
    decision.update({"action": "submitted", "sbatch_output": output, "job_id": job_id_from_output(output)})
    data["submissions"].append({
        "campaign": "equilibrium_relaxation_analysis", "stage": ledger_stage,
        "account": account, "job_id": decision["job_id"], "sbatch_output": output,
        "task_count": count, "allocation_count": allocation_count,
        "analysis_tasks_per_node": ANALYSIS_TASKS_PER_NODE,
        "requested_ceiling_node_hours": ceiling,
        "resubmit_reason": resubmit_reason,
        "partial": is_partial,
        "task_indices": task_indices if is_partial else list(range(expected)),
        "partial_reason": partial_reason if is_partial else None,
        "submitted_utc": datetime.now(timezone.utc).isoformat(),
    })
    save_ledger(data)
    return decision


def submit_stage(
    stage: str,
    account: str,
    execute: bool,
    dependency_job_id: str | None = None,
    retry_failed: bool = False,
    retry_reason: str | None = None,
    retry_task_indices: list[int] | None = None,
) -> dict:
    if account != CPU_ACCOUNT:
        raise SystemExit(f"CPU campaign is authorized only for {CPU_ACCOUNT}; got {account}.")
    if stage not in STAGES:
        raise SystemExit(f"Unknown stage {stage}; choose from {', '.join(STAGES)}")
    if dependency_job_id is None:
        assert_prerequisite_complete(stage)
    table = stage_task_table(stage)
    full_count = task_count(table)
    if full_count == 0:
        return {"stage": stage, "task_count": 0, "action": "nothing_to_submit"}
    if retry_task_indices is not None and not retry_failed:
        raise SystemExit("--retry-task-indices may be used only with --retry-failed-stage.")
    selected_indices = (
        sorted(set(retry_task_indices))
        if retry_task_indices is not None else list(range(full_count))
    )
    if not selected_indices or selected_indices[0] < 0 or selected_indices[-1] >= full_count:
        raise SystemExit(
            f"Retry task indices must lie between 0 and {full_count - 1}; "
            f"got {selected_indices}."
        )
    count = len(selected_indices) if retry_failed else full_count
    data = load_ledger()
    status = usage_status(data)
    submissions = data.get("submissions", [])
    prior_attempts = [
        item for item in submissions
        if item.get("stage") == stage
        or str(item.get("stage", "")).startswith(stage + "_retry_")
    ]
    if prior_attempts and not retry_failed:
        raise SystemExit(
            f"Stage {stage} is already recorded in the submission ledger; "
            "refusing a duplicate submission without --retry-failed-stage."
        )
    if retry_failed:
        if not prior_attempts:
            raise SystemExit(f"Cannot retry {stage}: no prior attempt is recorded.")
        if not retry_reason:
            raise SystemExit("--retry-reason is required with --retry-failed-stage.")
        prior_ids = [str(item["job_id"]) for item in prior_attempts]
        if run(["squeue", "-h", "-j", ",".join(prior_ids)], check=False).strip():
            raise SystemExit(f"Cannot retry {stage}: a prior attempt is still active.")
        rows = sacct_rows(prior_ids)
        unsuccessful = [row for row in rows if row["state"] != "COMPLETED"]
        if not unsuccessful:
            raise SystemExit(f"Cannot retry {stage}: no unsuccessful prior allocation was found.")
        retry_number = 1 + sum(
            str(item.get("stage", "")).startswith(stage + "_retry_")
            for item in submissions
        )
        ledger_stage = f"{stage}_retry_{retry_number}"
    else:
        prior_ids = []
        ledger_stage = stage
    ceiling = count * stage_walltime_hours(stage)
    projected = status["actual_node_hours_completed"] + status["active_requested_ceiling_node_hours"] + ceiling
    decision = {
        "stage": ledger_stage, "base_stage": stage,
        "task_table": str(table), "task_count": count,
        "task_indices": selected_indices if retry_failed else list(range(full_count)),
        "requested_ceiling_node_hours": ceiling,
        "actual_node_hours_completed": status["actual_node_hours_completed"],
        "active_requested_ceiling_node_hours": status["active_requested_ceiling_node_hours"],
        "projected_node_hours": projected, "cap_node_hours": CAP_NODE_HOURS,
        "allowed": projected <= CAP_NODE_HOURS, "dependency_job_id": dependency_job_id,
        "retry_of_job_ids": prior_ids, "retry_reason": retry_reason,
    }
    if projected > CAP_NODE_HOURS:
        LOGS.mkdir(parents=True, exist_ok=True)
        (LOGS / f"campaign_cap_decision_{ledger_stage}.json").write_text(json.dumps(decision, indent=2) + "\n")
        raise SystemExit(json.dumps(decision, indent=2))
    if not execute:
        decision["action"] = "dry_run"
        return decision
    command = [
        "sbatch", "-A", account,
        "--array=" + (
            ",".join(str(value) for value in selected_indices) + "%12"
            if retry_failed else f"0-{full_count - 1}%12"
        ),
        f"--export=ALL,TASK_TABLE={table.resolve()}", str(CAMPAIGN / f"{stage}_array.slurm"),
    ]
    if dependency_job_id:
        command.insert(3, f"--dependency=afterok:{dependency_job_id}")
    output = run(command)
    decision.update({"action": "submitted", "sbatch_output": output, "job_id": job_id_from_output(output)})
    data["submissions"].append({
        "campaign": "equilibrium_relaxation", "stage": ledger_stage,
        "base_stage": stage, "account": account,
        "job_id": decision["job_id"], "sbatch_output": output, "task_count": count,
        "requested_ceiling_node_hours": ceiling,
        "task_indices": selected_indices if retry_failed else list(range(full_count)),
        "dependency_job_id": dependency_job_id,
        "retry_of_job_ids": prior_ids, "retry_reason": retry_reason,
        "submitted_utc": datetime.now(timezone.utc).isoformat(),
    })
    save_ledger(data)
    return decision


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--stage", choices=STAGES)
    parser.add_argument("--analysis-checkpoint", choices=ANALYSIS_CHECKPOINTS)
    parser.add_argument("--account", default=CPU_ACCOUNT)
    parser.add_argument("--submit", action="store_true", help="Actually call sbatch; default is a dry run.")
    parser.add_argument("--dependency-job-id", help="Release only after this Slurm job succeeds (afterok).")
    parser.add_argument(
        "--retry-failed-stage", action="store_true",
        help="Allow a traceable retry only after a recorded allocation has failed.",
    )
    parser.add_argument("--retry-reason", help="Required provenance note for --retry-failed-stage.")
    parser.add_argument(
        "--resubmit-analysis-reason",
        help="Provenance note required to rerun a completed checkpoint analysis.",
    )
    parser.add_argument(
        "--analysis-task-indices",
        help="Comma-separated completed production indices for a partial checkpoint analysis.",
    )
    parser.add_argument(
        "--partial-analysis-reason",
        help="Required provenance note when analyzing an explicitly selected partial checkpoint.",
    )
    parser.add_argument(
        "--retry-task-indices",
        help="Comma-separated original array indices to rerun; requires --retry-failed-stage.",
    )
    args = parser.parse_args()
    data = load_ledger()
    save_ledger(data)
    if args.status:
        print(json.dumps({**usage_status(data), "cap_node_hours": CAP_NODE_HOURS}, indent=2))
    if args.stage:
        retry_indices = (
            [int(value) for value in args.retry_task_indices.split(",") if value.strip()]
            if args.retry_task_indices else None
        )
        print(json.dumps(submit_stage(
            args.stage, args.account, args.submit, args.dependency_job_id,
            args.retry_failed_stage, args.retry_reason, retry_indices,
        ), indent=2))
    if args.analysis_checkpoint:
        analysis_indices = (
            [int(value) for value in args.analysis_task_indices.split(",") if value.strip()]
            if args.analysis_task_indices else None
        )
        print(json.dumps(submit_checkpoint_analysis(
            args.analysis_checkpoint, args.account, args.submit,
            args.resubmit_analysis_reason, analysis_indices, args.partial_analysis_reason,
        ), indent=2))
    if not args.status and not args.stage and not args.analysis_checkpoint:
        parser.error("choose --status, --stage, and/or --analysis-checkpoint")


if __name__ == "__main__":
    main()

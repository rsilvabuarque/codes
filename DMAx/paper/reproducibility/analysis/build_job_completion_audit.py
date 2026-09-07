#!/usr/bin/env python3
"""Materialize the Slurm execution history recorded by the DMAx R2 job ledger."""

from __future__ import annotations

import csv
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
LEDGER = IMPL / "manifests/submitted_jobs.json"
DETAIL = IMPL / "manifests/slurm_job_completion_audit.csv"
SUMMARY = IMPL / "manifests/slurm_job_completion_summary.csv"


FIELDS = (
    "JobID", "State", "ExitCode", "DerivedExitCode", "ElapsedRaw",
    "Start", "End", "NodeList", "Account",
)


def sacct(job_id: str) -> list[dict[str, str]]:
    result = subprocess.run(
        ["sacct", "-X", "-n", "-P", "-j", job_id, "-o", ",".join(FIELDS)],
        check=True, text=True, capture_output=True,
    )
    rows = []
    for line in result.stdout.splitlines():
        values = line.split("|")
        if len(values) < len(FIELDS):
            continue
        row = dict(zip(FIELDS, values[: len(FIELDS)]))
        if not row["JobID"] or "." in row["JobID"]:
            continue
        rows.append(row)
    child_prefix = job_id + "_"
    if any(row["JobID"].startswith(child_prefix) for row in rows):
        rows = [row for row in rows if row["JobID"] != job_id]
    return rows


def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    ledger = json.loads(LEDGER.read_text())
    detail = []
    for submission_index, submission in enumerate(ledger.get("submissions", []), start=1):
        root = str(submission["job_id"])
        for row in sacct(root):
            match = re.fullmatch(rf"{re.escape(root)}_(\d+)", row["JobID"])
            task_index = int(match.group(1)) if match else ""
            state = row["State"].split()[0]
            detail.append({
                "submission_index": submission_index,
                "campaign": submission.get("campaign", ""),
                "ledger_stage": submission.get("stage", ""),
                "account_authorized": submission.get("account", ""),
                "submission_job_id": root,
                "slurm_job_id": row["JobID"],
                "array_task_id": task_index,
                "state": state,
                "exit_code": row["ExitCode"],
                "derived_exit_code": row["DerivedExitCode"],
                "elapsed_seconds": int(row["ElapsedRaw"] or 0),
                "start": row["Start"],
                "end": row["End"],
                "node_list": row["NodeList"],
                "slurm_account": row["Account"],
                "completed_successfully": state == "COMPLETED" and row["ExitCode"] == "0:0",
                "submission_reason": submission.get("reason", ""),
                "superseded": bool(submission.get("superseded", False)),
                "superseded_reason": submission.get("superseded_reason", ""),
            })

    detail.sort(key=lambda row: (row["submission_index"], str(row["slurm_job_id"])))
    fields = list(detail[0]) if detail else [
        "submission_index", "campaign", "ledger_stage", "account_authorized",
        "submission_job_id", "slurm_job_id", "array_task_id", "state",
    ]
    write_csv(DETAIL, detail, fields)

    summary = []
    for submission_index in sorted({int(row["submission_index"]) for row in detail}):
        group = [row for row in detail if int(row["submission_index"]) == submission_index]
        summary.append({
            "submission_index": submission_index,
            "campaign": group[0]["campaign"],
            "ledger_stage": group[0]["ledger_stage"],
            "submission_job_id": group[0]["submission_job_id"],
            "task_allocations": len(group),
            "completed": sum(row["state"] == "COMPLETED" for row in group),
            "failed": sum(row["state"] == "FAILED" for row in group),
            "cancelled": sum(row["state"] == "CANCELLED" for row in group),
            "other": sum(row["state"] not in {"COMPLETED", "FAILED", "CANCELLED"} for row in group),
            "actual_node_hours": sum(int(row["elapsed_seconds"]) for row in group) / 3600.0,
        })
    write_csv(SUMMARY, summary, list(summary[0]) if summary else ["submission_index"])
    print(f"wrote {len(detail)} allocation rows across {len(summary)} submissions")


if __name__ == "__main__":
    main()

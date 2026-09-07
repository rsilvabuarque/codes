#!/usr/bin/env python3
"""Guard and advance the DMAx equilibrium-relaxation checkpoint campaign.

This monitor is intentionally conservative: it reuses the submission ledger,
waits for every array task to complete successfully, runs the thermodynamic
audit, and delegates all cost/account checks to campaign_control.py.  It never
retries or skips a failed simulation automatically.
"""

from __future__ import annotations

import csv
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
CAMPAIGN = IMPL / "simulations/equilibrium_relaxation"
LEDGER = IMPL / "manifests/submitted_jobs.json"
LOG = IMPL / "logs/adaptive_campaign_monitor.log"
PYTHON = Path("/global/cfs/cdirs/m4537/rsb/envs/fairchem/bin/python")
ACCOUNT = "m5397"
CHECKPOINTS = ("prod_2ns", "prod_to5ns", "prod_to10ns", "prod_to20ns")
NEXT_STAGE = {
    "prod_2ns": "prod_to5ns",
    "prod_to5ns": "prod_to10ns",
    "prod_to10ns": "prod_to20ns",
}


def emit(message: str) -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    line = f"{timestamp} {message}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as handle:
        handle.write(line + "\n")


def run(command: list[str]) -> str:
    emit("RUN " + " ".join(command))
    result = subprocess.run(command, cwd=IMPL, text=True, capture_output=True)
    if result.stdout.strip():
        emit("STDOUT " + result.stdout.strip().replace("\n", " | "))
    if result.stderr.strip():
        emit("STDERR " + result.stderr.strip().replace("\n", " | "))
    if result.returncode:
        raise RuntimeError(f"command exited {result.returncode}: {' '.join(command)}")
    return result.stdout.strip()


def load_ledger() -> dict:
    return json.loads(LEDGER.read_text())


def recorded_job(stage: str) -> str | None:
    # A failed stage is never silently retried.  When campaign_control records
    # an explicitly authorized retry, however, the newest retry supersedes the
    # failed allocation for monitoring while both remain in the provenance log.
    matches = [
        str(item["job_id"])
        for item in load_ledger().get("submissions", [])
        if item.get("stage") == stage
        or str(item.get("stage", "")).startswith(stage + "_retry_")
    ]
    return matches[-1] if matches else None


def wait_for_recorded_job(stage: str, poll_seconds: int = 30) -> str:
    last_notice = 0.0
    while True:
        job_id = recorded_job(stage)
        if job_id:
            emit(f"ledger stage {stage} uses Slurm job {job_id}")
            return job_id
        if time.monotonic() - last_notice >= 600:
            emit(f"waiting for guarded submission of stage {stage}")
            last_notice = time.monotonic()
        time.sleep(poll_seconds)


def terminal_task_rows(job_id: str) -> list[dict[str, str]]:
    output = subprocess.run(
        ["sacct", "-X", "-n", "-P", "-j", job_id, "-o", "JobID,State,ExitCode"],
        cwd=IMPL, text=True, capture_output=True, check=True,
    ).stdout
    rows = []
    for line in output.splitlines():
        fields = line.split("|")
        if len(fields) < 3 or not fields[0] or "." in fields[0]:
            continue
        rows.append({"job_id": fields[0], "state": fields[1].split()[0], "exit_code": fields[2]})
    children = [row for row in rows if row["job_id"].startswith(job_id + "_")]
    return children or [row for row in rows if row["job_id"] == job_id]


def wait_for_success(job_id: str, poll_seconds: int = 30) -> None:
    last_notice = 0.0
    while True:
        queued = subprocess.run(
            ["squeue", "-h", "-j", job_id, "-o", "%i|%T|%M|%l"],
            cwd=IMPL, text=True, capture_output=True, check=False,
        ).stdout.strip()
        if not queued:
            break
        if time.monotonic() - last_notice >= 600:
            summary = "; ".join(queued.splitlines()[:4])
            emit(f"Slurm job {job_id} remains active: {summary}")
            last_notice = time.monotonic()
        time.sleep(poll_seconds)
    # Slurm accounting can trail squeue by a few seconds.
    for _ in range(10):
        rows = terminal_task_rows(job_id)
        if rows and all(row["state"] not in {"RUNNING", "PENDING", "COMPLETING", "UNKNOWN"} for row in rows):
            break
        time.sleep(6)
    else:
        raise RuntimeError(f"Slurm accounting did not become terminal for job {job_id}")
    failed = [row for row in rows if row["state"] != "COMPLETED" or row["exit_code"] != "0:0"]
    if failed:
        raise RuntimeError(f"Slurm job {job_id} has unsuccessful task allocations: {failed}")
    emit(f"Slurm job {job_id} completed successfully ({len(rows)} task allocations)")


def adaptive_task_count(stage: str) -> int:
    path = CAMPAIGN / f"{stage}_adaptive_tasks.tsv"
    if not path.exists():
        raise FileNotFoundError(path)
    with path.open(newline="") as handle:
        return max(0, sum(1 for _ in csv.reader(handle, delimiter="\t")) - 1)


def submit_if_needed(stage: str, analysis: bool = False) -> str:
    ledger_stage = f"analysis_{stage}" if analysis else stage
    existing = recorded_job(ledger_stage)
    if existing:
        emit(f"reusing recorded {ledger_stage} job {existing}")
        return existing
    option = "--analysis-checkpoint" if analysis else "--stage"
    run([
        str(PYTHON), str(IMPL / "analysis/campaign_control.py"),
        option, stage, "--account", ACCOUNT, "--submit",
    ])
    job_id = recorded_job(ledger_stage)
    if not job_id:
        raise RuntimeError(f"controller did not record a job for stage {ledger_stage}")
    return job_id


def main() -> None:
    emit("adaptive campaign monitor started; CPU account m5397")
    production_job = wait_for_recorded_job("prod_2ns")
    for checkpoint in CHECKPOINTS:
        if checkpoint != "prod_2ns":
            production_job = submit_if_needed(checkpoint)
        wait_for_success(production_job)
        run([
            str(PYTHON), str(IMPL / "analysis/audit_simulation_outputs.py"),
            "--relaxation-stage", checkpoint,
        ])
        analysis_job = submit_if_needed(checkpoint, analysis=True)
        wait_for_success(analysis_job)
        run([
            str(PYTHON), str(IMPL / "analysis/analyze_equilibrium_relaxation.py"),
            "--checkpoint", checkpoint, "--write-next-stage",
        ])
        if checkpoint == "prod_to20ns":
            emit("20 ns checkpoint complete; adaptive campaign finished")
            return
        next_stage = NEXT_STAGE[checkpoint]
        count = adaptive_task_count(next_stage)
        emit(f"adaptive decision after {checkpoint}: {count} branches request {next_stage}")
        if count == 0:
            emit("all branches satisfy the stopping criteria; adaptive campaign finished")
            return
    raise RuntimeError("unreachable adaptive checkpoint state")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        emit(f"FATAL {type(error).__name__}: {error}")
        raise

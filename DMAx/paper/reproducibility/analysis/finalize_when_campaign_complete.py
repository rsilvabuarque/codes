#!/usr/bin/env python3
"""Guarded finalization of the DMAx R2 package after adaptive simulation.

This process waits for ``run_adaptive_campaign.py`` to report a scientifically
terminal state.  It finalizes normally after the stopping criteria are met, or
with explicit cost-cap censoring only when the controller wrote a decision
showing that the next requested stage would exceed 700 node-hours.  Any other
campaign failure stops finalization and leaves a traceable failure record.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
LOGS = IMPL / "logs"
CAMPAIGN_LOG = LOGS / "adaptive_campaign_monitor.log"
FINALIZER_LOG = LOGS / "finalization_monitor.log"
COMPLETE = LOGS / "finalization_complete.json"
FAILED = LOGS / "finalization_failed.json"
CAP_NODE_HOURS = 700.0


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def emit(message: str) -> None:
    line = f"{timestamp()} {message}"
    print(line, flush=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    with FINALIZER_LOG.open("a") as handle:
        handle.write(line + "\n")


def run(command: list[str], env: dict[str, str] | None = None) -> None:
    emit("RUN " + " ".join(command))
    with FINALIZER_LOG.open("a") as handle:
        result = subprocess.run(
            command, cwd=IMPL, text=True, stdout=handle, stderr=subprocess.STDOUT,
            env=env,
        )
    if result.returncode:
        raise RuntimeError(f"command exited {result.returncode}: {' '.join(command)}")


def read_campaign_state() -> tuple[str, bool]:
    if not CAMPAIGN_LOG.exists():
        return "waiting for adaptive campaign log", False
    lines = CAMPAIGN_LOG.read_text(errors="replace").splitlines()
    starts = [
        index for index, line in enumerate(lines)
        if "adaptive campaign monitor started" in line
    ]
    if starts:
        lines = lines[starts[-1]:]
    for line in reversed(lines):
        if "adaptive campaign finished" in line:
            return line, False
        if " FATAL " in line:
            decisions = sorted(LOGS.glob("campaign_cap_decision_prod*.json"), key=lambda path: path.stat().st_mtime)
            if decisions:
                decision = json.loads(decisions[-1].read_text())
                cap_stop = bool(
                    decision.get("allowed") is False
                    and float(decision.get("cap_node_hours", -1.0)) == CAP_NODE_HOURS
                    and float(decision.get("projected_node_hours", 0.0)) > CAP_NODE_HOURS
                )
                if cap_stop:
                    return f"{line}; verified cap decision {decisions[-1].name}", True
            raise RuntimeError(f"adaptive campaign failed without a verified cost-cap stop: {line}")
    return "adaptive campaign still active", False


def wait_for_campaign() -> bool:
    last_notice = 0.0
    while True:
        state, capped = read_campaign_state()
        if "adaptive campaign finished" in state or capped:
            emit(f"scientifically terminal campaign state: {state}")
            return capped
        if time.monotonic() - last_notice >= 600.0:
            emit(state)
            last_notice = time.monotonic()
        time.sleep(60)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def finalize(capped: bool) -> dict[str, object]:
    python = sys.executable
    fit = [python, "analysis/analyze_equilibrium_relaxation.py", "--fit-final"]
    if capped:
        fit.append("--allow-cost-cap-censoring")
    commands = [
        fit,
        [python, "analysis/make_final_relaxation_figures.py"],
        [python, "analysis/analyze_large_density_sweep.py"],
        [python, "analysis/build_static_revision_analysis.py"],
        [python, "analysis/update_final_provenance.py"],
        [python, "analysis/build_revision_documents.py", "--final"],
        [python, "analysis/assemble_submission_assets.py", "--final"],
        [python, "analysis/render_revision_documents.py", "--final"],
        [python, "analysis/build_job_completion_audit.py"],
        [python, "analysis/build_revision_manifest.py"],
        [python, "analysis/audit_revision_package.py", "--final"],
    ]
    for command in commands:
        run(command)
    render_env = os.environ.copy()
    render_env["PYTHONPATH"] = str(IMPL / "tools/pymupdf")
    run([python, "analysis/render_pdf_audit.py"], env=render_env)
    run([
        python, "-m", "pytest", "-q",
        "analysis/test_revision_analysis.py",
        str(ROOT / "DMAx2/tests/test_master_curve_peak_censoring.py"),
        str(ROOT / "DMAx2/tests/test_tension_strain_writer.py"),
    ])
    run([python, "analysis/build_submission_archive.py"])
    archive = IMPL / "submission/DMAx_R2_resubmission_package.zip"
    run(["unzip", "-t", str(archive)])
    return {
        "completed_utc": timestamp(),
        "cost_cap_censoring_used": capped,
        "archive": str(archive),
        "archive_bytes": archive.stat().st_size,
        "archive_sha256": sha256(archive),
        "final_documents": sorted(
            str(path) for path in (IMPL / "submission/revised").glob("DMAx_*R2*.docx")
            if "WORKING" not in path.name
        ),
        "audit": str(LOGS / "revision_package_audit.json"),
        "status": "PASS",
    }


def main() -> None:
    if COMPLETE.exists():
        emit(f"finalization already complete: {COMPLETE}")
        return
    emit("guarded finalization monitor started")
    try:
        capped = wait_for_campaign()
        result = finalize(capped)
        COMPLETE.write_text(json.dumps(result, indent=2) + "\n")
        FAILED.unlink(missing_ok=True)
        emit(f"finalization complete: {result['archive']}")
    except Exception as error:
        failure = {
            "failed_utc": timestamp(), "error_type": type(error).__name__,
            "error": str(error), "status": "FAIL",
        }
        FAILED.write_text(json.dumps(failure, indent=2) + "\n")
        emit(f"FATAL {type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    main()

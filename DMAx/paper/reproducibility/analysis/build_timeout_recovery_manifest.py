#!/usr/bin/env python3
"""Document analysis-only recovery of near-complete timed-out 10 ns DCDs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from MDAnalysis.coordinates.DCD import DCDReader


IMPL = Path(__file__).resolve().parents[1]
CAMPAIGN = IMPL / "simulations/equilibrium_relaxation"
TABLES = IMPL / "source_tables"
TRAJECTORY_STRIDE_PS = 1.0
BRANCHES = (
    (1, 1, 280),
    (6, 2, 280),
    (13, 3, 280),
    (14, 3, 300),
)


def dcd_frames(path: Path) -> tuple[int, bool]:
    reader = DCDReader(str(path))
    frames = len(reader)
    reader[-1]
    last_frame_readable = reader.ts.frame == frames - 1
    reader.close()
    return frames, last_frame_readable


def main() -> None:
    rows = []
    for task_index, replicate, temperature in BRANCHES:
        branch = CAMPAIGN / f"large/rep_{replicate:03d}/branches/T_{temperature}K"
        archived = branch / "prod_to10ns/attempt_57698324_timeout"
        segment_paths = [
            branch / "prod_2ns/trajectory.dcd",
            branch / "prod_to5ns/trajectory.dcd",
            archived / "trajectory.dcd",
        ]
        segment_frames = []
        all_readable = True
        for path in segment_paths:
            frames, readable = dcd_frames(path)
            segment_frames.append(frames)
            all_readable &= readable
        total_frames = sum(segment_frames)
        cumulative_duration_ns = (total_frames - 1) * TRAJECTORY_STRIDE_PS / 1000.0
        rows.append(
            {
                "original_task_index": task_index,
                "system": "large",
                "replicate": replicate,
                "temperature_K": temperature,
                "original_job_id": "57698324",
                "original_job_state": "TIMEOUT",
                "prod_2ns_frames": segment_frames[0],
                "prod_to5ns_frames": segment_frames[1],
                "timeout_recovered_segment_frames": segment_frames[2],
                "timeout_recovered_segment_duration_ns": (segment_frames[2] - 1) / 1000.0,
                "stitched_frame_count": total_frames,
                "stitched_duration_ns": cumulative_duration_ns,
                "all_last_frames_readable": all_readable,
                "normal_completion_log_present": False,
                "production_restart_available": False,
                "standard_production_audit_accepted": False,
                "analysis_inclusion_status": "timeout_recovered_analysis_only",
                "continuation_status": "cannot_continue_dynamics_from_timeout_endpoint_without_a_restart",
                "archived_trajectory": str((archived / "trajectory.dcd").relative_to(IMPL)),
                "active_analysis_trajectory": str((branch / "prod_to10ns/trajectory.dcd").relative_to(IMPL)),
            }
        )
    result = pd.DataFrame(rows)
    if not result["all_last_frames_readable"].all():
        raise SystemExit("At least one timeout-recovered DCD failed its final-frame readability check.")
    TABLES.mkdir(parents=True, exist_ok=True)
    path = TABLES / "prod_to10ns_timeout_recovery_manifest.csv"
    result.to_csv(path, index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()

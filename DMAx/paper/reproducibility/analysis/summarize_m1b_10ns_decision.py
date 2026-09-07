#!/usr/bin/env python3
"""Build the auditable M1(b) decision tables after the 10 ns campaign.

Near-complete trajectories recovered from timed-out allocations are retained as
analysis-only observations.  They are never represented as normally completed
production runs or as restartable checkpoints.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from analyze_equilibrium_relaxation import (
    CAMPAIGN,
    TABLES,
    aggregate_resolved_temperatures,
    collect_latest_branch_results,
    fit_system_models,
)


IMPL = Path(__file__).resolve().parents[1]
RECOVERY_TABLE = TABLES / "prod_to10ns_timeout_recovery_manifest.csv"


def main() -> None:
    latest = collect_latest_branch_results()
    if len(latest) != 48:
        raise SystemExit(f"Expected 48 latest branch results; found {len(latest)}.")

    recovered_keys: set[tuple[str, int, int]] = set()
    if RECOVERY_TABLE.exists():
        recovered = pd.read_csv(RECOVERY_TABLE)
        recovered_keys = {
            (str(row.system), int(row.replicate), int(row.temperature_K))
            for row in recovered.itertuples(index=False)
        }

    rows = []
    for row in latest.itertuples(index=False):
        system = str(row.system)
        replicate = int(row.replicate)
        temperature = int(row.temperature_K)
        checkpoint = str(row.checkpoint)
        key = (system, replicate, temperature)
        recovered = key in recovered_keys and checkpoint == "prod_to10ns"
        run_dir = (
            CAMPAIGN / system / f"rep_{replicate:03d}" / "branches"
            / f"T_{temperature}K" / checkpoint
        )
        tau_ps = float(row.tau_Fs_1e_ps)
        minimum_duration_ns = 5.0 * tau_ps / 1000.0 if math.isfinite(tau_ps) else math.nan
        actual_duration_ns = float(row.trajectory_duration_ns)
        rows.append(
            {
                **row._asdict(),
                "analysis_provenance": (
                    "timeout_recovered_analysis_only" if recovered else "standard_accepted_checkpoint"
                ),
                "standard_production_audit_accepted": not recovered,
                "production_restart_available": bool(
                    not recovered
                    and (run_dir / "production.restart").exists()
                    and (run_dir / "production.restart").stat().st_size > 0
                ),
                "minimum_duration_for_tau_le_T_over_5_ns": minimum_duration_ns,
                "additional_duration_for_tau_le_T_over_5_ns": (
                    max(0.0, minimum_duration_ns - actual_duration_ns)
                    if math.isfinite(minimum_duration_ns) else math.nan
                ),
                "usable_for_temperature_average_now": bool(
                    row.resolved_within_one_fifth
                    and row.stable_within_10pct
                    and math.isfinite(tau_ps)
                ),
            }
        )
    branches = pd.DataFrame(rows).sort_values(["system", "temperature_K", "replicate"])
    branches.to_csv(TABLES / "m1b_10ns_branch_decision.csv", index=False)

    temperatures = aggregate_resolved_temperatures(latest)
    summaries = []
    predictions = []
    for system in ("small", "large"):
        summary, prediction, _ = fit_system_models(system, temperatures)
        summary["decision_stage"] = "latest available through nominal 10 ns"
        summary["manuscript_status"] = (
            "eligible_as_independent_exploratory_result"
            if summary["vft_accepted"]
            else "inconclusive_under_preregistered_acceptance_criteria"
        )
        summaries.append(summary)
        if not prediction.empty:
            predictions.append(prediction)
    pd.DataFrame(summaries).to_csv(TABLES / "m1b_10ns_vft_decision.csv", index=False)
    if predictions:
        pd.concat(predictions, ignore_index=True).to_csv(
            TABLES / "m1b_10ns_vft_predictions.csv", index=False
        )

    key_temperatures = branches[
        branches["system"].eq("large") & branches["temperature_K"].isin([280, 300, 320])
    ]
    decision = {
        "standard_accepted_latest_checkpoint_branches": int(
            (branches["analysis_provenance"] == "standard_accepted_checkpoint").sum()
        ),
        "standard_completed_prod_to10ns_branches": int(
            (
                (branches["analysis_provenance"] == "standard_accepted_checkpoint")
                & branches["checkpoint"].eq("prod_to10ns")
            ).sum()
        ),
        "standard_branches_stopped_at_an_earlier_checkpoint": int(
            (
                (branches["analysis_provenance"] == "standard_accepted_checkpoint")
                & ~branches["checkpoint"].eq("prod_to10ns")
            ).sum()
        ),
        "timeout_recovered_analysis_only_branches": int(
            (branches["analysis_provenance"] == "timeout_recovered_analysis_only").sum()
        ),
        "large_280K_observed_tau_ns_range": [
            float(key_temperatures.loc[key_temperatures.temperature_K.eq(280), "tau_Fs_1e_ps"].min() / 1000.0),
            float(key_temperatures.loc[key_temperatures.temperature_K.eq(280), "tau_Fs_1e_ps"].max() / 1000.0),
        ],
        "large_280K_minimum_T_over_5_duration_ns_range": [
            float(key_temperatures.loc[key_temperatures.temperature_K.eq(280), "minimum_duration_for_tau_le_T_over_5_ns"].min()),
            float(key_temperatures.loc[key_temperatures.temperature_K.eq(280), "minimum_duration_for_tau_le_T_over_5_ns"].max()),
        ],
        "automatic_20ns_submission_recommended": False,
        "reason": (
            "The recovered 280 K relaxation times require about 32-44 ns merely to meet tau <= T/5; "
            "a blanket 20 ns extension cannot resolve those branches and is inconsistent with the "
            "high-throughput objective."
        ),
    }
    (TABLES / "m1b_10ns_campaign_decision.json").write_text(
        json.dumps(decision, indent=2) + "\n"
    )
    print(pd.DataFrame(summaries).to_string(index=False))
    print(json.dumps(decision, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Replace pending compute claims in the reported-number provenance ledger."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
TABLES = IMPL / "source_tables"
PROVENANCE = IMPL / "manifests/reported_number_provenance.csv"


def bool_value(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "1", "yes"}


def density_value() -> str:
    table = pd.read_csv(TABLES / "table_s3_density_breakpoint_summary.csv")
    row = table[table["architecture"].eq("PVDF_2chains_1600monomers")]
    if len(row) != 1:
        raise SystemExit("Expected exactly one completed 2x1600 density-breakpoint row.")
    row = row.iloc[0]
    status = "accepted" if bool_value(row["accepted_density_anchor"]) else "not accepted"
    return (
        f"{row['tg_K']:.3f} K ({row['tg_C']:.3f} C); 95% CI "
        f"{row['bootstrap_ci95_low_K']:.3f}-{row['bootstrap_ci95_high_K']:.3f} K; {status}"
    )


def relaxation_value() -> str:
    table = pd.read_csv(TABLES / "m1b_10ns_vft_decision.csv")
    if set(table["system"]) != {"small", "large"}:
        raise SystemExit("Expected M1(b) feasibility rows for small and large systems.")
    parts = []
    for system in ("small", "large"):
        row = table[table["system"].eq(system)].iloc[0]
        if bool_value(row["vft_accepted"]):
            raise SystemExit("A claimed VFT result requires a separate manuscript decision.")
        parts.append(
            f"{system}: not used for Tg claim ({int(row['resolved_temperatures'])} resolved temperatures; "
            f"{row['relaxation_span_decades']:.3f} decades; LOTO range {row['loo_Tg_range_K']:.3f} K)"
        )
    return "; ".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--density-only", action="store_true",
        help="Verify the completed large-density claim while relaxation compute remains pending.",
    )
    args = parser.parse_args()
    with PROVENANCE.open(newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = reader.fieldnames
    if not fields:
        raise SystemExit("The provenance ledger has no header.")
    replacements = {"large_density_result": density_value()}
    if not args.density_only:
        replacements["independent_relaxation"] = relaxation_value()
    found = set()
    for row in rows:
        claim = row["claim_id"]
        if claim in replacements:
            row["reported_value"] = replacements[claim]
            row["status"] = "verified_compute" if claim != "independent_relaxation" else "documented_non_claim"
            if claim == "independent_relaxation":
                row["reported_quantity"] = "M1(b) VFT feasibility assessment (not a Tg result)"
                row["primary_source"] = "source_tables/m1b_10ns_vft_decision.csv"
                row["derivation_or_location"] = "response-only feasibility record; no VFT-derived Tg reported"
            found.add(claim)
    missing = set(replacements) - found
    if missing:
        raise SystemExit(f"Missing provenance claim rows: {sorted(missing)}")
    with PROVENANCE.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"updated {', '.join(sorted(found))}")


if __name__ == "__main__":
    main()

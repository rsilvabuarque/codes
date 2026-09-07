#!/usr/bin/env python3
"""Record the generated large-system density inputs, seeds, and checksums."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
SWEEP = IMPL / "simulations/PVDF_2x1600_density_inflection"


def value(text: str, name: str) -> float:
    match = re.search(rf"^variable\s+{re.escape(name)}\s+equal\s+([0-9.]+)$", text, re.MULTILINE)
    if not match:
        raise ValueError(f"missing variable {name}")
    return float(match.group(1))


def main() -> None:
    source_data = SWEEP / "equilibrated/data.PVDF_larger_1600x2.oplsaa"
    source_checksum = hashlib.sha256(source_data.read_bytes()).hexdigest()
    rows = []
    for path in sorted(SWEEP.glob("temperatures/T_*K/in.*")):
        text = path.read_text()
        rows.append({
            "temperature_K": value(text, "target_temp"),
            "seed": int(value(text, "seed")),
            "timestep_fs": 0.5,
            "npt_equilibration_steps": int(value(text, "eq_steps")),
            "density_sampling_steps": int(value(text, "sample_steps")),
            "trace_every_steps": int(value(text, "trace_every")),
            "pdamp_fs": value(text, "pdamp"),
            "input_file": str(path.relative_to(ROOT)),
            "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "source_data": str(source_data.relative_to(ROOT)),
            "source_data_sha256": source_checksum,
        })
    output = pd.DataFrame(rows).sort_values("temperature_K")
    path = IMPL / "manifests/large_density_simulation_manifest.csv"
    output.to_csv(path, index=False)
    print(path, len(output))


if __name__ == "__main__":
    main()

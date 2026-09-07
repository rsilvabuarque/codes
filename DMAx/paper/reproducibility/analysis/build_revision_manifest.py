#!/usr/bin/env python3
"""Write reproducibility metadata and SHA-256 manifests for the R2 package."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import MDAnalysis
import matplotlib
import numpy
import pandas
import scipy


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
MANIFESTS = IMPL / "manifests"


def command_version(command: list[str]) -> str:
    try:
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        return (result.stdout or result.stderr).strip().splitlines()[0]
    except Exception as error:
        return f"unavailable: {error}"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    versions = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "numpy": numpy.__version__, "pandas": pandas.__version__,
        "scipy": scipy.__version__, "matplotlib": matplotlib.__version__,
        "MDAnalysis": MDAnalysis.__version__,
        "LAMMPS_local": command_version(["lmp", "-h"]),
        "simulation_container_preparation": "docker:nersc/lammps_lite:25.04",
        "simulation_container_production": "docker:nersc/lammps_all:25.04",
        "document_render_container": "docker:gotenberg/gotenberg:8 (LibreOffice 26.2.5.2)",
        "CPU_account": "m5397", "GPU_account_if_needed": "m5397_g",
    }
    (MANIFESTS / "software_versions.json").write_text(json.dumps(versions, indent=2) + "\n")

    roots = [
        IMPL / "analysis", IMPL / "figures", IMPL / "simulation_inputs",
        IMPL / "source_tables", IMPL / "submission/revised", IMPL / "literature",
        IMPL / "manifests",
        IMPL / "simulations/equilibrium_relaxation",
        IMPL / "simulations/PVDF_2x1600_density_inflection",
    ]
    rows = []
    excluded_suffixes = {".dcd", ".restart"}
    for base in roots:
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix in excluded_suffixes:
                continue
            if path == MANIFESTS / "revision_package_checksums.csv":
                continue
            if (
                "render_audit" in path.parts or "lammps_syntax_check_tmp" in path.parts
                or "archive_not_for_submission" in path.parts or "__pycache__" in path.parts
                or "WORKING" in path.name
            ):
                continue
            rows.append({
                "path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })
    readme = IMPL / "README.md"
    rows.append({"path": str(readme.relative_to(ROOT)), "bytes": readme.stat().st_size, "sha256": sha256(readme)})
    # Avoid pandas here so the manifest can checksum pandas-generated tables
    # without its own serialization details changing the output.
    lines = ["path,bytes,sha256"]
    for row in rows:
        escaped = row["path"].replace('"', '""')
        lines.append(f'"{escaped}",{row["bytes"]},{row["sha256"]}')
    (MANIFESTS / "revision_package_checksums.csv").write_text("\n".join(lines) + "\n")
    print(f"wrote {len(rows)} checksums")


if __name__ == "__main__":
    main()

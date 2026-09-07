#!/usr/bin/env python3
"""Build the final, trajectory-free DMAx R2 resubmission archive."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
REVISED = IMPL / "submission/revised"
OUTPUT = IMPL / "submission/DMAx_R2_resubmission_package.zip"


FINAL_DOCS = [
    "DMAx_npj_comp_mat_R2_clean.docx", "DMAx_npj_comp_mat_R2_marked.docx",
    "DMAx_Supplementary_Information_R2.docx", "DMAx_R2_response.docx",
    "DMAx_R2_cover_letter.docx",
]


def selected_files() -> list[Path]:
    paths = [REVISED / name for name in FINAL_DOCS]
    paths += [REVISED / "rendered_pdfs" / f"{Path(name).stem}.pdf" for name in FINAL_DOCS]
    for directory in (
        REVISED / "DMAx_individual_figures", REVISED / "DMAx_SI_individual_figures",
        IMPL / "source_tables", IMPL / "manifests", IMPL / "literature",
        IMPL / "simulation_inputs",
    ):
        paths.extend(path for path in directory.rglob("*") if path.is_file())
    paths.extend(path for path in (IMPL / "analysis").glob("*.py") if path.is_file())
    paths.append(IMPL / "README.md")
    paths.extend([
        ROOT / "DMAx2/src/dmax2/analysis/master_curve.py",
        ROOT / "DMAx2/tests/test_master_curve_peak_censoring.py",
    ])
    allowed_simulation_suffixes = {".in", ".slurm", ".sh", ".tsv", ".csv", ".json"}
    for campaign in (
        IMPL / "simulations/equilibrium_relaxation",
        IMPL / "simulations/PVDF_2x1600_density_inflection",
    ):
        paths.extend(
            path for path in campaign.rglob("*")
            if path.is_file() and (path.suffix in allowed_simulation_suffixes or path.name.startswith("in."))
        )
    paths.extend((IMPL / "simulations/equilibrium_relaxation/source_data").glob("*.data"))
    paths.extend((IMPL / "simulations/PVDF_2x1600_density_inflection/equilibrated").glob("*"))
    for name in (
        "revision_package_audit.json", "vft_synthetic_recovery.json",
        "adaptive_campaign_monitor.log",
        "finalization_monitor.log",
    ):
        path = IMPL / "logs" / name
        if path.exists():
            paths.append(path)
    paths.extend((IMPL / "logs").glob("campaign_cap_decision_*.json"))
    return sorted(set(paths))


def main() -> None:
    missing = [path for path in [REVISED / name for name in FINAL_DOCS] if not path.exists()]
    if missing:
        raise SystemExit(f"Final documents are missing: {missing}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in selected_files():
            if not path.exists():
                raise SystemExit(f"Required archive input is missing: {path}")
            archive.write(path, path.relative_to(ROOT))
    checksum = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
    OUTPUT.with_suffix(OUTPUT.suffix + ".sha256").write_text(f"{checksum}  {OUTPUT.name}\n")
    print(OUTPUT)
    print(f"files={len(selected_files())}; bytes={OUTPUT.stat().st_size}")


if __name__ == "__main__":
    main()

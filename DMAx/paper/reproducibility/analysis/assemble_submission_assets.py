#!/usr/bin/env python3
"""Assemble submission-ready main and supplementary figure files."""

from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
FIGURES = IMPL / "figures"
REVISED = IMPL / "submission/revised"
BASE_SI = IMPL / "submission/baseline/DMAx_Supplementary_Information.docx"


def copy_required(source: Path, destination: Path) -> None:
    if not source.exists():
        raise SystemExit(f"Missing required figure source: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    main_dir = REVISED / "DMAx_individual_figures"
    si_dir = REVISED / "DMAx_SI_individual_figures"
    main_dir.mkdir(parents=True, exist_ok=True)
    si_dir.mkdir(parents=True, exist_ok=True)

    copy_required(FIGURES / "figure_2_constrained_longitudinal_response.png", main_dir / "Figure_2.png")
    copy_required(FIGURES / "figure_3_constrained_longitudinal_temperature_sweep.png", main_dir / "Figure_3.png")
    figure4 = (
        FIGURES / "figure_4_anchor_sensitivity.png"
        if args.final else FIGURES / "figure_4_working_relaxation_and_anchor_sensitivity.png"
    )
    copy_required(figure4, main_dir / "Figure_4.png")

    legacy = main_dir / "Figure_4_SUBMITTED_DO_NOT_USE.png"
    if legacy.exists():
        archive = REVISED / "archive_not_for_submission"
        archive.mkdir(parents=True, exist_ok=True)
        shutil.move(str(legacy), str(archive / legacy.name))

    # S1 and S4 are unchanged submitted panels; recover their original image
    # bytes from the copied baseline SI DOCX instead of recompressing them.
    with zipfile.ZipFile(BASE_SI) as archive:
        (si_dir / "Figure_S1.png").write_bytes(archive.read("word/media/image1.png"))
        (si_dir / "Figure_S4.png").write_bytes(archive.read("word/media/image4.png"))
        if not args.final:
            (si_dir / "Figure_S3.png").write_bytes(archive.read("word/media/image3.png"))

    sources = {
        2: FIGURES / "figure_s2_raw_response_with_censoring.png",
        5: FIGURES / "figure_s5_anchor_and_peak_censor_diagnostics.png",
        6: FIGURES / "backbone_structure_factor_q_selection.png",
        7: FIGURES / "figure_s7_native_frequency_comparison.png",
        8: FIGURES / "figure_s8_pdms_validation.png",
    }
    if args.final:
        sources[3] = FIGURES / "figure_s3_density_breakpoints_both_systems.png"
    for number, source in sources.items():
        copy_required(source, si_dir / f"Figure_S{number}.png")
    print(main_dir)
    print(si_dir)


if __name__ == "__main__":
    main()

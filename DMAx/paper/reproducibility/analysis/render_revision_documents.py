#!/usr/bin/env python3
"""Render the five working or final revision DOCX files with pinned LibreOffice."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
REVISED = ROOT / "for_chat_gpt/revision_vF2/implementation/submission/revised"
IMAGE = "docker:gotenberg/gotenberg:8"


def names(final: bool) -> list[str]:
    working = "" if final else "_WORKING"
    return [
        f"DMAx_npj_comp_mat_R2{working}_clean.docx",
        f"DMAx_npj_comp_mat_R2{working}_marked.docx",
        f"DMAx_Supplementary_Information_R2{working}.docx",
        f"DMAx_R2_response{working}.docx",
        f"DMAx_R2_cover_letter{working}.docx",
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    args = parser.parse_args()
    output = REVISED / "rendered_pdfs"
    output.mkdir(parents=True, exist_ok=True)
    for index, filename in enumerate(names(args.final)):
        source = REVISED / filename
        if not source.exists():
            raise SystemExit(f"Missing document: {source}")
        profile = f"file:///tmp/dmax_lo_{os.getpid()}_{index}"
        subprocess.run(
            [
                "shifter", f"--image={IMAGE}", "--", "/usr/bin/libreoffice",
                f"-env:UserInstallation={profile}", "--headless", "--convert-to", "pdf",
                "--outdir", str(output), str(source),
            ],
            check=True,
        )
        print(output / f"{source.stem}.pdf")


if __name__ == "__main__":
    main()

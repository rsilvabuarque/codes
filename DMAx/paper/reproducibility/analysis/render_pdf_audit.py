#!/usr/bin/env python3
"""Render each revision PDF page plus compact contact sheets for visual audit."""

from __future__ import annotations

import argparse
from pathlib import Path

import fitz
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
PDF_DIR = IMPL / "submission/revised/rendered_pdfs"
OUTPUT_DIR = IMPL / "logs/render_audit"


def render_pdf(path: Path, dpi: int = 110, columns: int = 4) -> None:
    document = fitz.open(path)
    page_dir = OUTPUT_DIR / path.stem
    page_dir.mkdir(parents=True, exist_ok=True)
    thumbnails: list[Image.Image] = []
    text_parts: list[str] = []
    for index, page in enumerate(document):
        pixmap = page.get_pixmap(dpi=dpi, alpha=False)
        page_path = page_dir / f"page_{index + 1:03d}.png"
        pixmap.save(page_path)
        image = Image.open(page_path).convert("RGB")
        target_width = 420
        image.thumbnail((target_width, 620), Image.Resampling.LANCZOS)
        tile = Image.new("RGB", (440, 660), "white")
        tile.paste(image, ((440 - image.width) // 2, 28))
        ImageDraw.Draw(tile).text((12, 7), f"Page {index + 1}", fill="black")
        thumbnails.append(tile)
        text_parts.append(f"\n===== PAGE {index + 1} =====\n{page.get_text()}".rstrip())
    rows = (len(thumbnails) + columns - 1) // columns
    contact = Image.new("RGB", (columns * 440, rows * 660), "#d8d8d8")
    for index, tile in enumerate(thumbnails):
        contact.paste(tile, ((index % columns) * 440, (index // columns) * 660))
    contact.save(OUTPUT_DIR / f"{path.stem}_contact.png", optimize=True)
    (OUTPUT_DIR / f"{path.stem}.txt").write_text("\n".join(text_parts) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdfs", nargs="*", type=Path)
    args = parser.parse_args()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    paths = args.pdfs or sorted(PDF_DIR.glob("*.pdf"))
    for path in paths:
        render_pdf(path.resolve())
        print(path)


if __name__ == "__main__":
    main()

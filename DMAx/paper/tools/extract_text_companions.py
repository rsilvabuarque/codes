#!/usr/bin/env python3
"""Create Markdown companions for the paper DOCX/PDF record.

The companion files make the manuscript and reviewer record readable by text
tools and language models without replacing the source submission artefacts.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]


def write_docx_text(path: Path) -> None:
    doc = Document(path)
    parts = [f"# Extracted text: {path.name}\n"]
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:
            parts.append(text)
    for index, table in enumerate(doc.tables, start=1):
        parts.append(f"\n## Table {index}\n")
        for row in table.rows:
            parts.append(" | ".join(cell.text.replace("\n", " ").strip() for cell in row.cells))
    path.with_suffix(path.suffix + ".md").write_text("\n\n".join(parts) + "\n")


def write_pdf_text(path: Path) -> None:
    reader = PdfReader(path)
    parts = [f"# Extracted text: {path.name}\n"]
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        parts.append(f"## Page {index}\n\n{text.strip()}")
    path.with_suffix(path.suffix + ".md").write_text("\n\n".join(parts) + "\n")


def main() -> None:
    for path in sorted(ROOT.rglob("*.docx")):
        write_docx_text(path)
    for path in sorted(ROOT.rglob("*.pdf")):
        write_pdf_text(path)


if __name__ == "__main__":
    main()

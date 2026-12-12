#!/usr/bin/env python3
"""
extract_pdf_text.py — one-off environment utility (NOT a repo dependency).

akasynth's JS tooling is zero-dependency by house rule; this Python helper exists
only because no pdftotext is installed on this machine. It uses PyMuPDF (installed
via pip, outside the repo) to dump per-page UTF-8 text from sources/pdfs/*.pdf
into sources/fulltext/*.txt so the JS pipeline and subagents never touch binary PDFs.

Usage: python tools/extract_pdf_text.py
"""
import pathlib
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "sources" / "pdfs"
OUT = ROOT / "sources" / "fulltext"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(SRC.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {SRC}", file=sys.stderr)
        return 1
    for pdf in pdfs:
        doc = pymupdf.open(pdf)
        parts = []
        for i, page in enumerate(doc):
            parts.append(f"\n\n===== PAGE {i + 1} =====\n\n")
            parts.append(page.get_text("text"))
        text = "".join(parts)
        dst = OUT / (pdf.stem + ".txt")
        dst.write_text(text, encoding="utf-8")
        print(f"{pdf.name}: pages={doc.page_count} chars={len(text)} -> {dst.name}")
        doc.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

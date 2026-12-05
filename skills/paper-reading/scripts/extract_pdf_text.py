#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pypdf>=4.0"]
# ///
"""Extract text from PDF files with [page N] markers.

Example:
    uv run extract_pdf_text.py papers/paper1.pdf papers/paper2.pdf
Writes papers/paper1.txt and papers/paper2.txt next to each PDF.
"""
from __future__ import annotations

import argparse
import os
import sys


def extract(pdf_path: str, out_path: str | None = None) -> tuple[str, int, int]:
    from pypdf import PdfReader

    reader = PdfReader(pdf_path)
    parts, empty = [], 0
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text:
            empty += 1
        parts.append(f"[page {i}]\n{text}\n")
    out_path = out_path or os.path.splitext(pdf_path)[0] + ".txt"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))
    return out_path, len(reader.pages), empty


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdfs", nargs="+", help="PDF files")
    args = ap.parse_args()
    status = 0
    for pdf in args.pdfs:
        try:
            out, n, empty = extract(pdf)
        except Exception as exc:  # report and continue with the next file
            print(f"FAILED {pdf}: {exc}", file=sys.stderr)
            status = 1
            continue
        note = f" ({empty} pages without text: scanned images? OCR needed)" if empty else ""
        print(f"{pdf}: {n} pages -> {out}{note}")
    return status


if __name__ == "__main__":
    sys.exit(main())

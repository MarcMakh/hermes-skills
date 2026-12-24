#!/usr/bin/env python3
"""Convert a PDF / Office document to Markdown using Microsoft markitdown.

Reusable Hermes skill wrapper. Pure standard library -- the only external
dependency is the ``markitdown`` CLI itself, which lives in its own venv and is
invoked as a subprocess.

Resolution order for the markitdown executable:
  1. $MARKITDOWN_BIN                                (explicit override)
  2. ~/markitdown/.venv/Scripts/markitdown.exe      (Windows venv install)
  3. ~/markitdown/.venv/bin/markitdown              (POSIX venv install)
  4. ``markitdown`` on PATH

Exit codes:
  0  success
  2  input file not found
  3  markitdown CLI not found
  4  output essentially empty -- likely a scanned/image PDF that needs OCR
  *  whatever markitdown itself exited with, on conversion failure
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

# Output with fewer than this many non-whitespace chars is treated as "empty"
# (the classic scanned-PDF-with-no-text-layer case).
EMPTY_THRESHOLD = 16


def find_markitdown() -> str | None:
    """Locate the markitdown executable, preferring an explicit override."""
    override = os.environ.get("MARKITDOWN_BIN")
    if override and Path(override).is_file():
        return override

    home = Path.home()
    candidates = [
        home / "markitdown" / ".venv" / "Scripts" / "markitdown.exe",
        home / "markitdown" / ".venv" / "bin" / "markitdown",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)

    return shutil.which("markitdown")


def resolve_output(src: Path, output: str | None, outdir: str | None) -> Path:
    if output:
        return Path(output).expanduser()
    if outdir:
        return Path(outdir).expanduser() / (src.stem + ".md")
    return src.with_suffix(".md")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert a document to Markdown via markitdown."
    )
    parser.add_argument(
        "input",
        help="Source file (pdf, docx, pptx, xlsx, html, ...).",
    )
    parser.add_argument(
        "-o", "--output",
        help="Output .md path. Default: <input stem>.md next to the input.",
    )
    parser.add_argument(
        "--outdir",
        help="Directory to write <input stem>.md into (overridden by --output).",
    )
    args = parser.parse_args()

    src = Path(args.input).expanduser()
    if not src.is_file():
        print(f"ERROR: input file not found: {src}", file=sys.stderr)
        return 2

    binary = find_markitdown()
    if not binary:
        print(
            "ERROR: markitdown CLI not found. Set $MARKITDOWN_BIN or install it "
            "(pip install 'markitdown[pdf]').",
            file=sys.stderr,
        )
        return 3

    out = resolve_output(src, args.output, args.outdir)
    out.parent.mkdir(parents=True, exist_ok=True)

    proc = subprocess.run(
        [binary, str(src), "-o", str(out)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        print(f"ERROR: markitdown exited with code {proc.returncode}", file=sys.stderr)
        return proc.returncode

    text = out.read_text(encoding="utf-8", errors="replace") if out.is_file() else ""
    non_whitespace = len(text.strip())
    if non_whitespace < EMPTY_THRESHOLD:
        print(
            f"WARNING: output is essentially empty ({non_whitespace} chars). "
            f"'{src.name}' is probably a scanned/image document with no text layer "
            f"-- it needs OCR (install markitdown[all] or run a separate OCR pass).",
            file=sys.stderr,
        )
        print(str(out.resolve()))  # still report the path; let the caller decide
        return 4

    # stdout: the path to Read. stderr: human-readable status.
    print(str(out.resolve()))
    print(f"OK: {non_whitespace} chars of Markdown written.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

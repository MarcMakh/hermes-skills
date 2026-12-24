---
name: markitdown
description: "Convert PDFs and Office docs to Markdown locally before reading them (token-cheap ingestion)."
version: 1.0.0
author: Mark Makhoul
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Document-Conversion, PDF, Markdown, Ingestion, Token-Savings, OCR]
    related_skills: [claude-code, research]
---

## Overview

This skill converts documents (PDF, DOCX, PPTX, XLSX, HTML, and more) to Markdown
**locally**, using Microsoft's [markitdown](https://github.com/microsoft/markitdown)
CLI, so the agent can read clean text instead of paying for raw document ingestion.

**Why bother:** feeding a raw PDF into a model processes each page as an image,
which is slow and expensive. Converting to Markdown first costs zero model tokens
and the resulting text is far cheaper to read and reason over. Always convert,
then read the `.md`.

## Prerequisites

- markitdown installed in its own venv (PDF support requires the `[pdf]` extra):
  `pip install 'markitdown[pdf]'` — or `[all]` for OCR/audio/image support.
- The wrapper finds the executable in this order:
  1. `$MARKITDOWN_BIN` (explicit override)
  2. `~/markitdown/.venv/Scripts/markitdown.exe` (Windows)
  3. `~/markitdown/.venv/bin/markitdown` (POSIX)
  4. `markitdown` on `PATH`
- The wrapper itself (`scripts/convert.py`) is pure standard library — no pip deps.

## Usage

Convert a file, then read the printed path:

```
terminal(command="python skills/productivity/markitdown/scripts/convert.py 'C:/path/to/report.pdf'",
         timeout=180)
```

`stdout` is **only** the absolute path of the generated `.md` (capture it, then
Read that file). `stderr` carries status/warnings. By default the `.md` is written
next to the source.

Choose where the output lands:

```
# Explicit output file
python scripts/convert.py "report.pdf" -o "out/report.md"

# Into a directory (keeps the source's base name)
python scripts/convert.py "report.pdf" --outdir "out/"
```

Pin a non-standard markitdown install for one call:

```
terminal(command="MARKITDOWN_BIN='C:/Users/<you>/markitdown/.venv/Scripts/markitdown.exe' "
                 "python skills/productivity/markitdown/scripts/convert.py 'deck.pptx'",
         timeout=180)
```

## Supported inputs

markitdown can read PDF, DOCX, PPTX, XLSX/XLS, HTML, CSV, JSON, XML, EPUB, images,
and audio — but **each family needs its optional extra installed**. A base install
has none; `[pdf]` adds PDFs; `[all]` adds everything (Office, OCR, audio). If a
format errors with `MissingDependencyException`, install the matching extra
(e.g. `pip install 'markitdown[docx]'`) or just `[all]`. Output is always a single
`.md` file.

## Exit codes

| Code | Meaning |
|------|---------|
| `0`  | Success — path printed to stdout |
| `2`  | Input file not found |
| `3`  | markitdown CLI not found (set `$MARKITDOWN_BIN` or install it) |
| `4`  | Output essentially empty — scanned/image doc with no text layer; **needs OCR** |
| other | markitdown's own failure code (stderr is forwarded) |

## Common pitfalls

- **Scanned / image-only PDFs** have no text layer and convert to an empty `.md`.
  The wrapper detects this and exits `4` with an OCR warning instead of silently
  handing the agent a blank file. Re-run with the `[all]` extra installed, or OCR
  the source first.
- The base markitdown install does **not** include PDF support — you need the
  `[pdf]` (or `[all]`) extra.
- Large PDFs can take a while; give `terminal()` a generous `timeout` (e.g. 180s+).

## Hermes integration rules

1. Convert before reading — never hand a raw PDF/Office file to the model.
2. Capture stdout (the `.md` path), then Read that file.
3. On exit code `4`, tell the user the source needs OCR rather than proceeding
   with empty content.
4. Prefer `--outdir` to keep a run's converted artifacts together.

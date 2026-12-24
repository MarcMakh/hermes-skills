---
name: jarvis
description: "Launch or query JARVIS — a local command center HUD for the dev toolchain, AI connectors (Claude/MCP/Hermes), updates, and Obsidian."
version: 1.0.0
author: Mark Makhoul
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [Command-Center, Dashboard, Toolchain, MCP, Updates, Obsidian, Voice]
    related_skills: [claude-code, markitdown, quantfin-nightly]
---

## Overview

JARVIS is a local web HUD (FastAPI + an Iron-Man-style browser dashboard) that
inventories the whole dev machine and shows the live state of everything wired
into the AI stack: Claude Code and its MCP servers, Hermes skills, OpenClaw,
Python/Node/uv runtimes, dev tools, available updates, and the Obsidian vault.
It speaks (edge-tts) and answers questions ("ask JARVIS") with the live system
state injected as context.

This skill is the Hermes front-end: it **launches** JARVIS if it isn't running
and **reports** its dashboard URL and health, so an agent can bring the command
center up on demand or check it before acting.

## Prerequisites

- The JARVIS project checked out locally (default `~/Documents/PythonProjects/JARVIS`).
  Override with `$JARVIS_HOME`.
- `uv` on PATH (JARVIS runs via `uv run jarvis`). First launch installs its own deps.
- The wrapper (`scripts/launch.py`) is pure standard library — no pip deps.

## Usage

Bring JARVIS up (or confirm it's already up) and capture the URL:

```
terminal(command="python skills/productivity/jarvis/scripts/launch.py", timeout=60)
```

`stdout` is **only** the dashboard URL (e.g. `http://127.0.0.1:7717`); capture it
and hand it to the user or open it. `stderr` carries human-readable status
("JARVIS already online (v0.1.0)" / "JARVIS started.").

Check status without starting it:

```
python skills/productivity/jarvis/scripts/launch.py --check
```

Pin a non-standard checkout or port for one call:

```
JARVIS_HOME="D:/tools/JARVIS" JARVIS_PORT=8800 \
  python skills/productivity/jarvis/scripts/launch.py
```

## What JARVIS exposes (HTTP API)

Once running, these endpoints are available at the printed URL — useful for an
agent that wants structured state rather than the visual HUD:

| Endpoint | Returns |
|----------|---------|
| `GET /api/state` | Full inventory: runtimes, dev tools, connectors, MCP health, Obsidian, projects |
| `GET /api/updates?refresh=true` | Available pip / npm / uv / Claude / winget updates |
| `POST /api/ask` `{question}` | JARVIS's answer, grounded in live system state |
| `POST /api/obsidian/snapshot` | Writes a dated system snapshot note into the vault |
| `GET /api/brain/status` | Which brain path (CLI vs SDK) is live |

## Exit codes

| Code | Meaning |
|------|---------|
| `0`  | JARVIS online — URL printed to stdout |
| `1`  | Server failed to come up within the timeout |
| `2`  | `--check` only: JARVIS is not running |
| `3`  | `$JARVIS_HOME` not found (set it or clone JARVIS) |

## Hermes integration rules

1. Launch before linking — call this skill, capture the stdout URL, then use it.
2. Prefer the JSON endpoints over scraping the HUD when you need machine-readable
   state (e.g. "what needs updating?" → `GET /api/updates`).
3. The brain (`/api/ask`) works headless only if the user is logged into the
   `claude` CLI or `ANTHROPIC_API_KEY` is set; otherwise it returns an actionable
   message — surface that rather than retrying.

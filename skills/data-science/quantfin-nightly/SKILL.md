---
name: quantfin-nightly
description: "Run Mark's QuantFin backtest pipeline nightly on fresh IB data and summarise it with Claude."
version: 1.0.0
author: Mark Makhoul
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [Quant, Backtest, Scheduled, Claude, Interactive-Brokers, Reporting]
    related_skills: [claude-code, markitdown]
---

## Overview

This skill is the Hermes front-end for the QuantFin nightly agent. The actual
work lives in the QuantFin app (`nightly_agent.py`) so the app and Hermes share
one engine and one on/off switch — this skill just fires it on Hermes's cron.

Each run: **refresh fresh IB data → run the pipeline → snapshot results →
summarise with Claude**, writing everything under
`<quantfin>/reports/nightly/<run>/`.

## The single switch

The job is gated by `<quantfin>/.nightly/state.json` (`enabled`, written by the
app's "🌙 Nightly Agent" toggle or `nightly_agent.py --enable`). `--run-if-enabled`
is a **no-op when the toggle is off**, so a scheduled Hermes run never does work
the user hasn't armed. Building/scheduling this skill does not arm it.

## Prerequisites

- Repo: `C:\Users\<you>\Documents\PythonProjects\QuantFin\trading_architecture`
- Python **3.13** with the pipeline deps + `ib_insync` (`py -3.13`). The default
  `python` (3.14) has no packages — use the 3.13 launcher.
- **IB Gateway** running with API access enabled (fresh data is pulled from it).
  Gateway force-restarts daily; the agent fails the run cleanly and leaves data
  untouched if Gateway is unreachable.
- Anthropic API key stored once via the app or
  `py -3.13 nightly_agent.py --set-key <KEY>` (used for the Claude summary; the
  pipeline itself runs regardless).

## Usage

Fire the nightly job (the normal scheduled call):

```
terminal(command="py -3.13 C:/Users/<you>/Documents/PythonProjects/QuantFin/trading_architecture/nightly_agent.py --run-if-enabled",
         workdir="C:/Users/<you>/Documents/PythonProjects/QuantFin/trading_architecture",
         timeout=5400)
```

Check the toggle / last run without doing any work:

```
terminal(command="py -3.13 .../nightly_agent.py --status",
         workdir="C:/Users/<you>/Documents/PythonProjects/QuantFin/trading_architecture")
```

After a run, read the latest briefing and surface it to the user:

```
# newest run dir under reports/nightly/, then read summary.md
```

`summary.md` is a short Markdown briefing; `digest.json` / `diff.json` hold the
raw metrics and drift; `pipeline.log` / `refresh.log` capture the subprocess
output for debugging.

## Recommended schedule

A cron a little after Gateway's daily restart, e.g. `0 2 * * *` (02:00 local).
Give `terminal()` a generous timeout — a full 38-ticker pull + pipeline can take
several minutes (5400s headroom).

## Hermes integration rules

1. Always invoke with `--run-if-enabled`, never `--run-now`, on a schedule — the
   user's toggle is the authority.
2. Treat a non-zero exit as a failed run; read `status.txt` / `*.log` in the run
   dir and report the reason (common one: "Gateway unreachable").
3. After a successful run, store the headline from `summary.md` in Hermes memory
   so drift can be tracked across nights, and surface it to the user.
4. Never edit `config.py`, strategy code, or run `execution_engine.py` — this is
   a read-and-report job with no order path.

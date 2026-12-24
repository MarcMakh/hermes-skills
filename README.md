# hermes-skills

Reusable [Hermes Agent](https://github.com/nousresearch/hermes-agent) skills.

The layout mirrors hermes-agent's own `skills/<category>/<name>/` structure, so a
skill folder drops straight into a hermes-agent checkout.

## Skills

| Skill | What it does |
|-------|--------------|
| [`markitdown`](skills/productivity/markitdown/SKILL.md) | Convert PDFs / Office docs to Markdown locally before reading them, to avoid expensive raw-document ingestion. Wraps the `markitdown` CLI; pure-stdlib, detects scanned PDFs that need OCR. |
| [`quantfin-nightly`](skills/data-science/quantfin-nightly/SKILL.md) | Run the QuantFin backtest pipeline nightly on fresh IB data and summarise it with Claude. Hermes front-end for the app's `nightly_agent.py`; gated by a shared on/off toggle, off by default. |
| [`jarvis`](skills/productivity/jarvis/SKILL.md) | Launch or query JARVIS — a local command-center HUD for the dev toolchain, AI connectors (Claude/MCP/Hermes), updates, and Obsidian. Pure-stdlib wrapper that starts the server and prints its URL. |

## Installing a skill into hermes-agent

Copy the skill folder into your hermes-agent checkout, preserving the path:

```
cp -r skills/productivity/markitdown <hermes-agent>/skills/productivity/markitdown
```

Hermes discovers it on its next skill scan.

## Trying a skill standalone

Each skill's wrapper scripts run on their own, no Hermes required:

```
python skills/productivity/markitdown/scripts/convert.py "some.pdf"
```

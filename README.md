# Quix

Quix turns a local project and a short brief into an editable, standalone landing page.
An agent does the creative work (brief, design, copy) following the bundled skill; the
Python CLI underneath does the mechanical work (project inventory, validation, rendering,
preview, QA). No API key is required in v1.

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended)

## Quick start with an agent

1. Install the skill: copy or symlink `skills/quix/` into your agent's skills folder
   (for example `~/.agents/skills/quix` or a project's `.agents/skills/quix`).
2. In the target project, ask your agent to use quix, e.g. *"make a landing page for
   this project"* — the skill walks through context → brief → design spec → render →
   QA and opens a local preview.

## Quick start manually

From the quix repo root:

```bash
uv sync
cp -r fixtures/sample-project /tmp/marigold
cd /tmp/marigold

uv run --project /path/to/quix quix context .
uv run --project /path/to/quix quix brief init        # edit .quix/brief.md, remove TODOs
uv run --project /path/to/quix quix brief check
uv run --project /path/to/quix quix spec init         # edit .quix/design-spec.json
uv run --project /path/to/quix quix content init      # edit .quix/content.json
uv run --project /path/to/quix quix render
uv run --project /path/to/quix quix qa
uv run --project /path/to/quix quix preview           # http://127.0.0.1:8000/
```

If quix is installed (`uv tool install` / pip), drop the `uv run --project ...` prefix
and just run `quix ...`.

## What gets generated

In the target project:

| Path | What |
|---|---|
| `.quix/project-context.json` | Deterministic file inventory with hashes and excerpts (cached by fingerprint) |
| `.quix/brief.md` | Goal, audience, facts, constraints — filled by you/agent |
| `.quix/design-spec.json` | Palette, typography, layout variant, principles |
| `.quix/content.json` | Page copy, sections (with `source_refs`), assets, assumptions |
| `.quix/qa-report.json` | Static QA result |
| `output/site/` | Standalone editable `index.html` + `style.css` + `app.js` + `assets/` |

Facts on the page must trace back to project files or the brief; anything assumed is
listed under `assumptions` in `content.json`, never invented silently.

Refinement loop: edit the spec/content JSON, re-run `quix render` and `quix qa`.
Hand-edits in `output/site/` are overwritten by rendering.

## Scope of v1

In: landing pages from a local project + brief, agent-driven, CLI-enforced pipeline.
Later (not yet): reference picking and multiple design directions, standalone generation
via a model API, slides/decks/PDF renderers, a web workbench UI, remote ingestion.

## Development

```bash
uv sync --extra dev
uv run pytest -q
uv run quix schemas schemas   # regenerate schemas/*.json after model changes
```

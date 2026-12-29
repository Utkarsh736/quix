# Quix

Quix turns a local project and a short brief into a landing page you can edit.

You point Quix at a project folder and describe what you want. Quix reads the files, drafts a brief and a design, and builds the page. You open a preview in your browser. You ask for changes. Quix rebuilds the page.

The page lands in `output/site/` as plain HTML, CSS, and JavaScript. Host those files anywhere. No API key required.

## Use Quix with your coding agent

1. Copy `skills/quix/` into your agent skills folder, such as `~/.agents/skills/quix`.
2. Open your project in your agent.
3. Ask: "Make a landing page for this project with Quix."

Your agent runs the Quix commands and fills the brief, design, and copy files with facts from your project.

## Run Quix yourself

You need Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp -r fixtures/sample-project /tmp/marigold
cd /tmp/marigold
uv run --project /path/to/quix quix context .
uv run --project /path/to/quix quix brief init
uv run --project /path/to/quix quix spec init
uv run --project /path/to/quix quix content init
uv run --project /path/to/quix quix render
uv run --project /path/to/quix quix qa
uv run --project /path/to/quix quix preview
```

Edit the files in `.quix/` between steps. Replace the `TODO` lines in `brief.md`. Replace the starter text in `design-spec.json` and `content.json` with real content from your project. Run `quix brief check`, `quix spec check`, and `quix content check` to catch mistakes.

If you install Quix with `uv tool install` or pip, run `quix` with no prefix.

## What you get

- `.quix/brief.md`: your goal, audience, facts, and constraints
- `.quix/design-spec.json`: colors, typefaces, and layout choices
- `.quix/content.json`: headlines, sections, and assets for the page
- `output/site/`: the finished page

Quix lists project files in `.quix/project-context.json` and writes check results to `.quix/qa-report.json`. Page facts come from your project files and your brief. Quix records guesses in `assumptions` inside `content.json` so you can spot and correct them.

To refine the page, edit `design-spec.json` or `content.json` and run `quix render` and `quix qa` again. Hand edits in `output/site/` disappear on the next render.

## Status

Version 1 makes landing pages from local projects. Design directions, slides, decks, and a web interface come later.

## Development

```bash
uv sync --extra dev
uv run pytest -q
```

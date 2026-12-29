---
name: quix
description: Build an editable landing page from a local project and a short brief. Use when the user asks to make a landing page, website page, or product page for a project on disk (not slides, decks, or a hosted web app).
---

# Quix

Quix turns a local project + brief into a standalone landing page in `output/site/`.
You (the agent) do the creative work; the `quix` CLI does the mechanical work
(inventory, validation, rendering, preview, QA). No API key is involved.

## Invocation

If `quix` is on your PATH, run `quix ...`. Otherwise run the CLI from the quix
repo checkout: `uv run --project <path-to-quix-repo> quix ...`.
Run every command from the target project directory (or pass `--root <path>`).

## Workflow

1. **Context.** Run `quix context .` and read `.quix/project-context.json`.
   It lists project files with short excerpts and content hashes; a re-run on an
   unchanged project reports `cached`. Trust these excerpts as your fact source.
2. **Brief.** Ask the user only for what matters and is missing (goal, audience).
   Run `quix brief init`, fill `.quix/brief.md` from the context + the user's own
   words, then `quix brief check` until it passes. Never leave `TODO` placeholders.
3. **Spec + content.** Run `quix spec init` and `quix content init`, then rewrite
   both files:
   - Every factual claim (prices, dates, numbers, features, contact details) must
     come from the project excerpts or the user. Put the files it came from in each
     section's `source_refs`. Invented statistics, reviews, customers, and
     testimonials are failures, not filler.
   - Anything you must assume goes in `content.assumptions` and is reported to the user.
   - Copy assets you want on the page into the family of paths listed in
     `content.assets` (and gallery item `image` fields); render copies them flat
     into `output/site/assets/`. Missing assets fail the render — that is intended.
4. **Validate + render.** `quix spec check`, `quix content check`, then `quix render`.
5. **QA + preview.** Run `quix qa`; fix every failure (not warnings) and re-render.
   Offer `quix preview` so the user can see the page. Report: output path,
   assumptions made, and QA result.

## Design rules

- Derive palette, typefaces, and layout from the subject and audience, and be able
  to say why they fit. `layout_variant` is one of `left`, `center`, `split`, `editorial`.
- Avoid the generic defaults unless the brief asks for them: warm cream + serif +
  terracotta, near-black + one acid accent, broadsheet hairlines, identical-card
  grids for everything, tracked all-caps eyebrows, arrow-suffixed buttons.
- Spend boldness in one place (usually the hero); keep the rest quiet and consistent.
- The template already provides responsive layout, visible focus, skip link, and
  reduced-motion handling — keep it that way when refining copy or tokens.

## Refinement

Edit `.quix/design-spec.json` / `.quix/content.json` and re-run `quix render` + `quix qa`.
Hand-edits inside `output/site/` are overwritten by the next render; warn the user
before doing either, and never silently erase unrelated content when applying a
focused change.

## Out of scope in v1

References/direction picking, standalone model-API generation, slides/decks/PDF,
hosted web UI, accounts, databases, remote URL/git ingestion, image generation.
If asked, say these are later phases and offer the landing-page flow instead.

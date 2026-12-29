from pathlib import Path

from quix.errors import QuixError

REQUIRED_HEADINGS = [
    "## Goal",
    "## Audience",
    "## Facts and offer",
    "## Required sections",
    "## Tone and constraints",
    "## Assets",
    "## Assumptions and open questions",
    "## Success criteria",
]

BRIEF_TEMPLATE = """# Creative brief

## Goal
TODO: What should this page make happen?

## Audience
TODO: Who is it for, and what do they care about?

## Facts and offer
TODO: Real facts from the project (products, prices, dates, links). No invented numbers.

## Required sections
TODO: e.g. hero, features, about, contact.

## Tone and constraints
TODO: Voice, things to avoid, brand constraints.

## Assets
TODO: Images, logo, files available in the project, or "none yet".

## Assumptions and open questions
TODO: Anything assumed or unresolved. Empty is fine if truly none.

## Success criteria
TODO: How will we know the page works?
"""


def init_brief(path: Path, force: bool = False) -> Path:
    if path.exists() and not force:
        raise QuixError(f"brief already exists: {path} (use --force to overwrite)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(BRIEF_TEMPLATE, encoding="utf-8")
    return path


def check_brief(path: Path) -> list[str]:
    if not path.exists():
        return [f"brief not found: {path}"]
    text = path.read_text(encoding="utf-8", errors="replace")
    problems: list[str] = []
    for heading in REQUIRED_HEADINGS:
        if heading not in text:
            problems.append(f"missing heading: {heading}")
    if "TODO" in text:
        problems.append("contains TODO placeholders — fill them in (or delete the line and note it under Assumptions)")
    return problems

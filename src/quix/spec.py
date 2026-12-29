import json
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from quix.errors import QuixError
from quix.models import DesignSpec, PageContent

ModelT = TypeVar("ModelT", bound=BaseModel)

DEFAULT_SPEC: dict = {
    "palette": {
        "base": "#FFFFFF",
        "surface": "#F4F4F2",
        "ink": "#1C1C1A",
        "accent": "#2456C8",
        "muted": "#6B6B66",
    },
    "typography": {
        "display": "Georgia, 'Times New Roman', serif",
        "body": "system-ui, -apple-system, 'Segoe UI', sans-serif",
    },
    "layout_variant": "left",
    "radius": "12px",
    "principles": [],
}

DEFAULT_CONTENT: dict = {
    "brand": "Replace this brand",
    "title": "Replace this title",
    "description": "Replace this description.",
    "hero_headline": "Replace this headline",
    "hero_subheadline": "Replace this subheadline with one honest sentence about the offer.",
    "primary_cta": {"label": "Get started", "href": "#contact"},
    "sections": [
        {
            "id": "about",
            "kind": "about",
            "title": "About",
            "body": ["Replace this body text with facts from the project."],
            "items": [],
            "source_refs": ["README.md"],
        },
        {
            "id": "contact",
            "kind": "contact",
            "title": "Contact",
            "body": ["Replace this with real contact details."],
            "items": [],
            "source_refs": [],
        },
    ],
    "footer_text": "Replace this footer text.",
    "assets": [],
    "assumptions": [],
}


def _load(path: Path, model: type[ModelT], label: str) -> ModelT:
    if not path.exists():
        raise QuixError(f"{label} not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise QuixError(f"{label} is not valid JSON ({path}): {exc}") from exc
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in exc.errors()
        )
        raise QuixError(f"{label} is invalid ({path}): {details}") from exc


def load_spec(path: Path) -> DesignSpec:
    return _load(path, DesignSpec, "design spec")


def load_content(path: Path) -> PageContent:
    return _load(path, PageContent, "page content")


def _init(path: Path, data: dict, label: str, force: bool) -> Path:
    if path.exists() and not force:
        raise QuixError(f"{label} already exists: {path} (use --force to overwrite)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def init_spec(path: Path, force: bool = False) -> Path:
    return _init(path, DEFAULT_SPEC, "design spec", force)


def init_content(path: Path, force: bool = False) -> Path:
    return _init(path, DEFAULT_CONTENT, "page content", force)

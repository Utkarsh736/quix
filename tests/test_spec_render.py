import json

import pytest

from quix.errors import QuixError
from quix.render import render_site
from quix.spec import init_content, init_spec, load_content, load_spec


def valid_spec() -> dict:
    return {
        "palette": {
            "base": "#FFFFFF",
            "surface": "#F4F4F2",
            "ink": "#1C1C1A",
            "accent": "#2456C8",
            "muted": "#6B6B66",
        },
        "typography": {"display": "Georgia, serif", "body": "system-ui, sans-serif"},
        "layout_variant": "split",
        "radius": "10px",
        "principles": ["subject-led"],
    }


def valid_content() -> dict:
    return {
        "brand": "Marigold Studio",
        "title": "Marigold Studio — Pottery Classes",
        "description": "Small pottery studio.",
        "hero_headline": "Clay, by hand, in small classes",
        "hero_subheadline": "Weekend pottery classes for beginners.",
        "primary_cta": {"label": "Book a class", "href": "#contact"},
        "sections": [
            {
                "id": "classes",
                "kind": "gallery",
                "title": "Classes",
                "body": [],
                "items": [{"heading": "The studio", "text": "Our wheels.", "image": "assets/studio.svg"}],
                "source_refs": ["README.md"],
            },
            {"id": "contact", "kind": "contact", "title": "Contact", "body": ["Write to us."], "items": []},
        ],
        "footer_text": "Marigold Studio",
        "assets": ["assets/studio.svg"],
    }


def _write_project(tmp_path):
    (tmp_path / "README.md").write_text("# Marigold Studio\nPottery classes.\n")
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "studio.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'></svg>")
    spec_path = tmp_path / ".quix" / "design-spec.json"
    content_path = tmp_path / ".quix" / "content.json"
    spec_path.parent.mkdir()
    spec_path.write_text(json.dumps(valid_spec()))
    content_path.write_text(json.dumps(valid_content()))
    return spec_path, content_path


def test_init_skeletons_validate(tmp_path):
    spec_path = init_spec(tmp_path / "design-spec.json")
    content_path = init_content(tmp_path / "content.json")
    assert load_spec(spec_path)
    assert load_content(content_path)


def test_load_spec_rejects_bad_hex(tmp_path):
    bad = valid_spec()
    bad["palette"]["accent"] = "blue-ish"
    path = tmp_path / "spec.json"
    path.write_text(json.dumps(bad))
    with pytest.raises(QuixError, match="accent"):
        load_spec(path)


def test_render_site(tmp_path):
    spec_path, content_path = _write_project(tmp_path)
    out = tmp_path / "output" / "site"
    outputs = render_site(tmp_path, spec_path, content_path, out)
    assert (out / "index.html").exists()
    assert (out / "assets" / "studio.svg").exists()
    html = (out / "index.html").read_text()
    assert "Clay, by hand" in html
    assert 'src="assets/studio.svg"' in html
    assert "#2456C8" in (out / "style.css").read_text()
    assert any(p.name == "app.js" for p in outputs)


def test_render_missing_asset_fails(tmp_path):
    spec_path, content_path = _write_project(tmp_path)
    content = valid_content()
    content["assets"] = ["assets/missing.png"]
    content_path.write_text(json.dumps(content))
    with pytest.raises(QuixError, match="missing.png"):
        render_site(tmp_path, spec_path, content_path, tmp_path / "out")

import json

import pytest
from typer.testing import CliRunner

from quix.cli import app
from quix.errors import QuixError
from quix.preview import serve_site
from quix.qa import run_qa
from quix.render import render_site

runner = CliRunner()


def _rendered_site(tmp_path):
    (tmp_path / "README.md").write_text("# Marigold Studio\nPottery classes.\n")
    quix_dir = tmp_path / ".quix"
    quix_dir.mkdir()
    spec = {
        "palette": {"base": "#FFFFFF", "surface": "#F4F4F2", "ink": "#1C1C1A", "accent": "#2456C8", "muted": "#6B6B66"},
        "typography": {"display": "Georgia, serif", "body": "system-ui, sans-serif"},
    }
    content = {
        "brand": "Marigold Studio",
        "title": "Marigold Studio",
        "description": "Pottery classes.",
        "hero_headline": "Clay, by hand",
        "hero_subheadline": "Weekend classes.",
        "primary_cta": {"label": "Book", "href": "#contact"},
        "sections": [{"id": "contact", "kind": "contact", "title": "Contact", "body": ["Write to us."]}],
        "footer_text": "Marigold Studio",
    }
    spec_path = quix_dir / "design-spec.json"
    content_path = quix_dir / "content.json"
    spec_path.write_text(json.dumps(spec))
    content_path.write_text(json.dumps(content))
    out = tmp_path / "output" / "site"
    render_site(tmp_path, spec_path, content_path, out)
    return out


def test_qa_passes_on_rendered_site(tmp_path):
    site = _rendered_site(tmp_path)
    result = run_qa(site)
    assert result.passed, [(c.name, c.detail) for c in result.checks if c.status == "fail"]


def test_qa_fails_on_broken_link(tmp_path):
    site = _rendered_site(tmp_path)
    index = site / "index.html"
    index.write_text(index.read_text().replace("style.css", "missing.css"))
    result = run_qa(site)
    assert not result.passed


def test_qa_fails_on_placeholder(tmp_path):
    site = _rendered_site(tmp_path)
    index = site / "index.html"
    index.write_text(index.read_text().replace("Clay, by hand", "TODO headline"))
    assert not run_qa(site).passed


def test_preview_missing_dir(tmp_path):
    with pytest.raises(QuixError):
        serve_site(tmp_path / "nope")


def test_cli_qa(tmp_path):
    _rendered_site(tmp_path)
    result = runner.invoke(app, ["qa", "--root", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert (tmp_path / ".quix" / "qa-report.json").exists()

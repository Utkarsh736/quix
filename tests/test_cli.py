import json
import shutil
from pathlib import Path

from typer.testing import CliRunner

from quix.cli import app

runner = CliRunner()
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "sample-project"


def test_end_to_end_on_fixture(tmp_path):
    project = tmp_path / "marigold"
    shutil.copytree(FIXTURE, project)

    def run(*args):
        result = runner.invoke(app, list(args))
        assert result.exit_code == 0, f"{args}: {result.output}"
        return result

    run("context", str(project))
    assert (project / ".quix" / "project-context.json").exists()

    run("brief", "init", "--root", str(project))
    brief = project / ".quix" / "brief.md"
    assert runner.invoke(app, ["brief", "check", "--root", str(project)]).exit_code == 1
    brief.write_text(brief.read_text().replace("TODO: ", ""))
    run("brief", "check", "--root", str(project))

    run("spec", "init", "--root", str(project))
    run("content", "init", "--root", str(project))

    content_path = project / ".quix" / "content.json"
    content = json.loads(content_path.read_text())
    content.update(
        {
            "brand": "Marigold Studio",
            "title": "Marigold Studio — Pottery Classes",
            "description": "Weekend beginner pottery classes.",
            "hero_headline": "Small pottery classes, made by hand",
            "hero_subheadline": "Weekend beginner classes; materials included.",
            "primary_cta": {"label": "Book a class", "href": "#contact"},
            "assets": ["assets/studio.svg"],
            "footer_text": "Marigold Studio",
        }
    )
    content["sections"][0].update(
        {
            "kind": "gallery",
            "title": "Classes",
            "body": ["Up to six people, materials included."],
            "items": [{"heading": "The studio", "text": "One small room, six wheels.", "image": "assets/studio.svg"}],
        }
    )
    content["sections"][1].update({"body": ["hello@marigold.example"]})
    content_path.write_text(json.dumps(content, indent=2))

    run("spec", "check", "--root", str(project))
    run("content", "check", "--root", str(project))
    run("render", "--root", str(project))
    run("qa", "--root", str(project))

    site = project / "output" / "site"
    html = (site / "index.html").read_text()
    assert "Small pottery classes" in html
    assert (site / "assets" / "studio.svg").exists()
    assert (project / ".quix" / "qa-report.json").exists()


def test_render_fails_on_invalid_spec(tmp_path):
    project = tmp_path / "p"
    project.mkdir()
    run = runner.invoke(app, ["spec", "init", "--root", str(project)])
    assert run.exit_code == 0
    spec_path = project / ".quix" / "design-spec.json"
    spec = json.loads(spec_path.read_text())
    spec["palette"]["accent"] = "not-a-colour"
    spec_path.write_text(json.dumps(spec))
    result = runner.invoke(app, ["spec", "check", "--root", str(project)])
    assert result.exit_code == 1
    assert "accent" in result.output

from typer.testing import CliRunner

from quix.brief import check_brief, init_brief
from quix.cli import app

runner = CliRunner()


def test_init_and_check_brief(tmp_path):
    target = tmp_path / ".quix" / "brief.md"
    init_brief(target)
    problems = check_brief(target)
    assert any("TODO" in p for p in problems)
    text = target.read_text()
    target.write_text(text.replace("TODO: ", ""))
    assert check_brief(target) == []


def test_check_missing_brief(tmp_path):
    assert check_brief(tmp_path / "nope.md")


def test_cli_brief_roundtrip(tmp_path):
    result = runner.invoke(app, ["brief", "init", "--root", str(tmp_path)])
    assert result.exit_code == 0, result.output
    result = runner.invoke(app, ["brief", "check", "--root", str(tmp_path)])
    assert result.exit_code == 1
    result = runner.invoke(app, ["context", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert (tmp_path / ".quix" / "project-context.json").exists()

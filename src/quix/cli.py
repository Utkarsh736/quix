import json
from pathlib import Path
from typing import Annotated, Optional

import typer

from quix import __version__
from quix.brief import check_brief, init_brief
from quix.context import refresh_context
from quix.errors import QuixError
from quix.models import DesignSpec, PageContent, ProjectContext, QAResult
from quix.paths import paths_for
from quix.render import render_site
from quix.preview import serve_site
from quix.qa import run_qa
from quix.spec import init_content, init_spec, load_content, load_spec

app = typer.Typer(
    name="quix",
    help="Turn a local project and a short brief into an editable landing page.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        Optional[bool],
        typer.Option("--version", callback=_version_callback, is_eager=True, help="Show version."),
    ] = None,
) -> None:
    pass


_SCHEMA_MODELS = {
    "project-context": ProjectContext,
    "design-spec": DesignSpec,
    "page-content": PageContent,
    "qa-report": QAResult,
}


@app.command("context")
def context_cmd(
    path: Annotated[Path, typer.Argument(help="Project directory.")] = Path("."),
    force: Annotated[bool, typer.Option("--force", help="Rebuild even if the fingerprint matches.")] = False,
) -> None:
    """Inventory a project into .quix/project-context.json (hash-cached)."""
    try:
        ctx, cached, target = refresh_context(path, force=force)
    except QuixError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)
    state = "cached" if cached else "wrote"
    typer.echo(f"{state} {target} ({ctx.file_count} files, fingerprint {ctx.fingerprint[:12]})")


brief_app = typer.Typer(help="Manage .quix/brief.md.", no_args_is_help=True)
app.add_typer(brief_app, name="brief")


@brief_app.command("init")
def brief_init(
    root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
    force: Annotated[bool, typer.Option("--force")] = False,
) -> None:
    """Scaffold .quix/brief.md."""
    try:
        target = init_brief(paths_for(root).brief_file, force=force)
    except QuixError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)
    typer.echo(f"wrote {target}")


@brief_app.command("check")
def brief_check(
    root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
) -> None:
    """Fail if the brief is missing headings or still has TODO placeholders."""
    problems = check_brief(paths_for(root).brief_file)
    if problems:
        for problem in problems:
            typer.echo(f"brief: {problem}", err=True)
        raise typer.Exit(1)
    typer.echo("brief ok")


def _file_command(kind: str, root: Path, force: bool, check_only: bool) -> None:
    paths = paths_for(root)
    try:
        if kind == "spec":
            target, init_fn, load_fn = paths.spec_file, init_spec, load_spec
        else:
            target, init_fn, load_fn = paths.content_file, init_content, load_content
        if check_only:
            load_fn(target)
            typer.echo(f"{kind} ok: {target}")
        else:
            typer.echo(f"wrote {init_fn(target, force=force)}")
    except QuixError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)


def _register_file_commands(name: str, kind: str) -> None:
    sub = typer.Typer(help=f"Manage .quix/{'design-spec.json' if kind == 'spec' else 'content.json'}.", no_args_is_help=True)

    @sub.command("init")
    def _init(
        root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
        force: Annotated[bool, typer.Option("--force")] = False,
    ) -> None:
        _file_command(kind, root, force, check_only=False)

    @sub.command("check")
    def _check(
        root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
    ) -> None:
        _file_command(kind, root, False, check_only=True)

    app.add_typer(sub, name=name)


_register_file_commands("spec", "spec")
_register_file_commands("content", "content")


@app.command()
def render(
    root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
    spec: Annotated[Optional[Path], typer.Option("--spec", help="Design spec JSON.")] = None,
    content: Annotated[Optional[Path], typer.Option("--content", help="Page content JSON.")] = None,
    out: Annotated[Path, typer.Option("--out", help="Output site directory.")] = Path("output/site"),
) -> None:
    """Render the landing page from .quix/design-spec.json + .quix/content.json."""
    paths = paths_for(root)
    out_dir = out if out.is_absolute() else paths.root / out
    try:
        outputs = render_site(paths.root, spec or paths.spec_file, content or paths.content_file, out_dir)
    except QuixError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)
    for output in outputs:
        typer.echo(f"wrote {output}")


@app.command()
def preview(
    site: Annotated[Path, typer.Argument(help="Built site directory.")] = Path("output/site"),
    root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
    port: Annotated[int, typer.Option("--port")] = 8000,
    no_open: Annotated[bool, typer.Option("--no-open", help="Do not open a browser.")] = False,
) -> None:
    """Serve a built site locally on 127.0.0.1."""
    paths = paths_for(root)
    directory = site if site.is_absolute() else paths.root / site
    try:
        serve_site(directory, port=port, open_browser=not no_open)
    except QuixError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)


@app.command()
def qa(
    site: Annotated[Path, typer.Argument(help="Built site directory.")] = Path("output/site"),
    root: Annotated[Path, typer.Option("--root", help="Project directory.")] = Path("."),
    report: Annotated[Optional[Path], typer.Option("--report", help="Report JSON path.")] = None,
) -> None:
    """Run static QA checks on a built site; writes .quix/qa-report.json."""
    paths = paths_for(root)
    directory = site if site.is_absolute() else paths.root / site
    result = run_qa(directory)
    report_path = report or paths.qa_report
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(result.model_dump_json(indent=2) + "\n", encoding="utf-8")
    for check in result.checks:
        suffix = f" — {check.detail}" if check.detail else ""
        typer.echo(f"{check.status.upper():4} {check.name}{suffix}")
    typer.echo(f"wrote {report_path}")
    if not result.passed:
        raise typer.Exit(1)


@app.command()
def schemas(out: Annotated[Path, typer.Argument(help="Directory for JSON Schemas.")] = Path("schemas")) -> None:
    """Export JSON Schemas for the .quix artifacts."""
    try:
        out.mkdir(parents=True, exist_ok=True)
        for name, model in _SCHEMA_MODELS.items():
            target = out / f"{name}.schema.json"
            target.write_text(json.dumps(model.model_json_schema(), indent=2) + "\n", encoding="utf-8")
            typer.echo(f"wrote {target}")
    except QuixError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(1)

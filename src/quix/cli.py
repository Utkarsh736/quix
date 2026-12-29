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

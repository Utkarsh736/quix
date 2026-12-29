import json
from pathlib import Path
from typing import Annotated, Optional

import typer

from quix import __version__
from quix.errors import QuixError
from quix.models import DesignSpec, PageContent, ProjectContext, QAResult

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

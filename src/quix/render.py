import shutil
from importlib.resources import files
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from quix.errors import QuixError
from quix.paths import paths_for
from quix.spec import load_content, load_spec


def _template_dir() -> Path:
    directory = files("quix").joinpath("templates", "landing-page")
    if not Path(str(directory)).is_dir():
        raise QuixError("landing page templates are missing from the quix package")
    return Path(str(directory))


def _declared_assets(content) -> list[str]:
    assets = list(content.assets)
    for section in content.sections:
        for item in section.items:
            if item.image:
                assets.append(item.image)
    return assets


def _copy_assets(root: Path, assets: list[str], out_dir: Path) -> dict[str, str]:
    """Copy declared assets flat into out/assets/. Returns source -> dest name."""
    mapping: dict[str, str] = {}
    seen: dict[str, str] = {}
    for rel in assets:
        source_rel = Path(rel)
        if source_rel.is_absolute() or ".." in source_rel.parts:
            raise QuixError(f"asset path must stay inside the project: {rel}")
        source = root / source_rel
        if not source.is_file():
            raise QuixError(f"asset not found: {rel}")
        dest_name = source_rel.name
        if dest_name in seen and seen[dest_name] != rel:
            raise QuixError(f"asset name collision: {dest_name} ({seen[dest_name]} vs {rel})")
        seen[dest_name] = rel
        dest = out_dir / "assets" / dest_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        mapping[rel] = dest_name
    return mapping


def render_site(root: Path, spec_path: Path, content_path: Path, out_dir: Path) -> list[Path]:
    paths = paths_for(root)
    root = paths.root
    spec = load_spec(spec_path)
    content = load_content(content_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    asset_map = _copy_assets(root, _declared_assets(content), out_dir)

    content_data = content.model_dump()
    for section in content_data["sections"]:
        for item in section["items"]:
            if item.get("image"):
                item["image"] = f"assets/{asset_map[item['image']]}"

    env = Environment(
        loader=FileSystemLoader(str(_template_dir())),
        autoescape=True,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    context = {"spec": spec.model_dump(), "content": content_data}
    outputs: list[Path] = []

    index = out_dir / "index.html"
    index.write_text(env.get_template("base.html.jinja").render(**context), encoding="utf-8")
    outputs.append(index)

    style = out_dir / "style.css"
    style.write_text(env.get_template("style.css.jinja").render(**context), encoding="utf-8")
    outputs.append(style)

    app_js_source = _template_dir() / "app.js"
    if app_js_source.is_file():
        app_js = out_dir / "app.js"
        shutil.copyfile(app_js_source, app_js)
        outputs.append(app_js)
    return outputs

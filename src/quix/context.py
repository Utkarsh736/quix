import hashlib
import os
from pathlib import Path

from quix.errors import QuixError
from quix.models import FileEntry, ProjectContext
from quix.paths import ensure_quix_dir, paths_for

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "__pycache__", "node_modules",
    ".quix", "output", "dist", "build", "target", ".pytest_cache", ".mypy_cache",
}
DOC_EXTS = {".md", ".rst", ".txt", ".adoc", ".org"}
DATA_EXTS = {".json", ".yaml", ".yml", ".toml", ".csv", ".tsv", ".xml", ".ini", ".cfg"}
CODE_EXTS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".htm", ".css", ".scss", ".sh",
    ".java", ".c", ".cc", ".cpp", ".h", ".hpp", ".rb", ".go", ".rs", ".php", ".swift", ".kt",
}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".ico", ".svg", ".bmp"}
EXCERPT_LIMIT = 4000
EXCERPT_MAX_BYTES = 512 * 1024
HASH_MAX_BYTES = 5 * 1024 * 1024


def _kind(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in DOC_EXTS:
        return "docs"
    if ext in DATA_EXTS:
        return "data"
    if ext in CODE_EXTS:
        return "code"
    if ext in IMAGE_EXTS:
        return "image"
    if ext == "":
        return "text"
    return "binary"


def _sha256(path: Path, size: int) -> str:
    if size > HASH_MAX_BYTES:
        return ""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _excerpt(path: Path, kind: str, size: int) -> str:
    if kind not in {"docs", "data", "code", "text"} or size > EXCERPT_MAX_BYTES:
        return ""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    if "\x00" in text[:8192]:
        return ""
    return text[:EXCERPT_LIMIT]


def build_context(root: Path) -> ProjectContext:
    root = root.resolve()
    if not root.is_dir():
        raise QuixError(f"not a directory: {root}")
    entries: list[FileEntry] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.is_symlink():
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            kind = _kind(path)
            entries.append(
                FileEntry(
                    path=path.relative_to(root).as_posix(),
                    size=size,
                    sha256=_sha256(path, size),
                    kind=kind,  # type: ignore[arg-type]
                    excerpt=_excerpt(path, kind, size),
                )
            )
    entries.sort(key=lambda e: e.path)
    lines = "\n".join(f"{e.path}:{e.size}:{e.sha256}" for e in entries)
    fingerprint = hashlib.sha256(lines.encode()).hexdigest()
    return ProjectContext(
        project_name=root.name,
        fingerprint=fingerprint,
        files=entries,
        file_count=len(entries),
        total_size=sum(e.size for e in entries),
    )


def refresh_context(root: Path, force: bool = False) -> tuple[ProjectContext, bool, Path]:
    """Return (context, cached, path). Rewrites the cache file when stale."""
    paths = paths_for(root)
    ensure_quix_dir(paths)
    fresh = build_context(paths.root)
    if not force and paths.context_file.exists():
        try:
            cached = ProjectContext.model_validate_json(paths.context_file.read_text(encoding="utf-8"))
        except Exception:
            cached = None
        if cached is not None and cached.fingerprint == fresh.fingerprint:
            return cached, True, paths.context_file
    paths.context_file.write_text(fresh.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return fresh, False, paths.context_file

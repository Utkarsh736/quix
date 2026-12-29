import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

from quix.models import QACheck, QAResult

PLACEHOLDER_RE = re.compile(r"\b(TODO|lorem ipsum|replace this)\b", re.IGNORECASE)
EXTERNAL_SCHEMES = {"http", "https", "mailto", "tel", "data"}


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.refs: list[str] = []
        self.ids: set[str] = set()
        self.missing_alt: list[str] = []
        self.h1_count = 0
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []
        self.landmarks: set[str] = set()
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        self.landmarks.add(tag)
        if attr.get("id"):
            self.ids.add(attr["id"])
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self._in_title = True
        if tag == "img" and not (attr.get("alt") or "").strip():
            self.missing_alt.append(attr.get("src") or "(no src)")
        ref = attr.get("href") or attr.get("src")
        if ref:
            self.refs.append(ref)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        self.text_parts.append(data)


def run_qa(site_dir: Path) -> QAResult:
    site_dir = site_dir.resolve()
    checks: list[QACheck] = []

    def add(name: str, ok: bool, detail: str = "", warn_only: bool = False) -> None:
        status = "pass" if ok else ("warn" if warn_only else "fail")
        checks.append(QACheck(name=name, status=status, detail=detail))

    index = site_dir / "index.html"
    add("index.html exists", index.is_file(), str(index))
    if not index.is_file():
        return QAResult(target=str(site_dir), passed=False, checks=checks)

    parser = _Parser()
    parser.feed(index.read_text(encoding="utf-8", errors="replace"))

    add("title present", bool("".join(parser.title_parts).strip()))
    add("exactly one h1", parser.h1_count == 1, f"found {parser.h1_count}")
    add("main landmark", "main" in parser.landmarks, warn_only=True)
    add("images have alt text", not parser.missing_alt, ", ".join(parser.missing_alt[:5]))

    missing_refs: list[str] = []
    missing_anchors: list[str] = []
    for ref in parser.refs:
        parsed = urlparse(ref)
        if parsed.scheme in EXTERNAL_SCHEMES:
            continue
        if ref.startswith("#"):
            anchor = unquote(ref[1:])
            if anchor and anchor not in parser.ids:
                missing_anchors.append(ref)
            continue
        target_path = unquote(parsed.path)
        if target_path and not (site_dir / target_path).exists():
            missing_refs.append(ref)
    add("local links/assets resolve", not missing_refs, ", ".join(missing_refs[:5]))
    add("in-page anchors resolve", not missing_anchors, ", ".join(missing_anchors[:5]))

    text = " ".join(parser.text_parts)
    hit = PLACEHOLDER_RE.search(text)
    add("no placeholder text", hit is None, hit.group(0) if hit else "")

    add("stylesheet present", (site_dir / "style.css").is_file())

    passed = all(c.status != "fail" for c in checks)
    return QAResult(target=str(site_dir), passed=passed, checks=checks)

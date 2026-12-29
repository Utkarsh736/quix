from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    output_dir: Path

    @property
    def quix_dir(self) -> Path:
        return self.root / ".quix"

    @property
    def context_file(self) -> Path:
        return self.quix_dir / "project-context.json"

    @property
    def brief_file(self) -> Path:
        return self.quix_dir / "brief.md"

    @property
    def spec_file(self) -> Path:
        return self.quix_dir / "design-spec.json"

    @property
    def content_file(self) -> Path:
        return self.quix_dir / "content.json"

    @property
    def qa_report(self) -> Path:
        return self.quix_dir / "qa-report.json"


def paths_for(root: Path) -> ProjectPaths:
    root = root.resolve()
    return ProjectPaths(root=root, output_dir=root / "output" / "site")


def ensure_quix_dir(paths: ProjectPaths) -> Path:
    paths.quix_dir.mkdir(parents=True, exist_ok=True)
    return paths.quix_dir

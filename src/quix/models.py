from typing import Annotated, Literal, Optional

from pydantic import BaseModel, Field, field_validator

HexColor = Annotated[str, Field(pattern=r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")]
FileKind = Literal["docs", "data", "code", "image", "text", "binary"]
LayoutVariant = Literal["left", "center", "split", "editorial"]
SectionKind = Literal["features", "about", "list", "quote", "gallery", "contact"]


class FileEntry(BaseModel):
    path: str
    size: int
    sha256: str = ""
    kind: FileKind = "text"
    excerpt: str = ""


class ProjectContext(BaseModel):
    project_name: str
    fingerprint: str
    files: list[FileEntry] = Field(default_factory=list)
    file_count: int = 0
    total_size: int = 0


class Palette(BaseModel):
    base: HexColor
    surface: HexColor
    ink: HexColor
    accent: HexColor
    muted: HexColor


class Typography(BaseModel):
    display: str = Field(min_length=1)
    body: str = Field(min_length=1)
    mono: str = "ui-monospace, SFMono-Regular, Menlo, monospace"


class DesignSpec(BaseModel):
    palette: Palette
    typography: Typography
    layout_variant: LayoutVariant = "left"
    radius: str = "12px"
    principles: list[str] = Field(default_factory=list)


class CallToAction(BaseModel):
    label: str = Field(min_length=1)
    href: str = Field(min_length=1)

    @field_validator("href")
    @classmethod
    def _safe_href(cls, value: str) -> str:
        value = value.strip()
        if value.startswith(("#", "/", "./", "../")) or "://" in value or value.startswith("mailto:"):
            return value
        return value


class ContentItem(BaseModel):
    heading: str = ""
    text: str = ""
    image: str = ""


class ContentSection(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-z0-9][a-z0-9-]*$")
    kind: SectionKind = "about"
    title: str = Field(min_length=1)
    body: list[str] = Field(default_factory=list)
    items: list[ContentItem] = Field(default_factory=list)
    source_refs: list[str] = Field(default_factory=list)


class PageContent(BaseModel):
    brand: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = ""
    hero_headline: str = Field(min_length=1)
    hero_subheadline: str = ""
    hero_eyebrow: str = ""
    primary_cta: CallToAction
    secondary_cta: Optional[CallToAction] = None
    sections: list[ContentSection] = Field(min_length=1)
    footer_text: str = ""
    assets: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


class QACheck(BaseModel):
    name: str
    status: Literal["pass", "fail", "warn"]
    detail: str = ""


class QAResult(BaseModel):
    target: str
    passed: bool
    checks: list[QACheck] = Field(default_factory=list)

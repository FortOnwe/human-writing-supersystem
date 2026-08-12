from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

RegionKind = Literal[
    "editable",
    "frontmatter",
    "preserve",
    "code_fence",
    "table",
    "blockquote",
    "markdown_link",
    "reference_link",
    "link_definition",
    "citation",
    "footnote",
    "inline_code",
    "url",
    "template_variable",
]


class DocumentRegion(BaseModel):
    kind: RegionKind
    text: str
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    protected: bool


class StructuredDocument(BaseModel):
    source: str
    regions: list[DocumentRegion]

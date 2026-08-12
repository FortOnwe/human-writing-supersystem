from typing import Literal

from pydantic import BaseModel, Field

RegionKind = Literal["editable","code_fence","inline_code","url","citation","quote","table","frontmatter","template_variable","preserve"]

class DocumentRegion(BaseModel):
    kind: RegionKind
    text: str
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    protected: bool

class StructuredDocument(BaseModel):
    source: str
    regions: list[DocumentRegion]

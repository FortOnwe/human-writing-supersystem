from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SourceType = Literal["human_first", "mixed", "generated_first"]

class CorpusRecord(BaseModel):
    id: str
    source_type: SourceType
    genre: str
    text: str
    voice_sample: str | None = None
    expected_preservations: list[str] = Field(default_factory=list)
    known_patterns: list[str] = Field(default_factory=list)
    human_reference: str | None = None

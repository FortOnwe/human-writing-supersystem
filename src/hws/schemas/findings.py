from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Span(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)


class PatternFinding(BaseModel):
    pattern_id: str
    severity: str
    scope: Literal["span", "document"] = "span"
    span: Span | None = None
    evidence: str
    rationale: str
    recommended_action: str
    confidence: float = Field(ge=0.0, le=1.0)
    line: int | None = Field(default=None, ge=1)
    column: int | None = Field(default=None, ge=1)

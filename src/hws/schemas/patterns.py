from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["low", "medium", "high", "critical"]
DetectionType = Literal["phrase", "regex", "lexicon_density", "structural", "custom"]

class ExamplePair(BaseModel):
    before: str
    after: str | None = None

class DetectionSpec(BaseModel):
    type: DetectionType
    patterns: list[str] = Field(default_factory=list)
    min_occurrences: int = 1

class PatternDefinition(BaseModel):
    id: str
    family: str
    severity: Severity
    description: str
    detection: DetectionSpec
    false_positive_guards: list[str] = Field(default_factory=list)
    rewrite_guidance: str
    examples: list[ExamplePair] = Field(default_factory=list)

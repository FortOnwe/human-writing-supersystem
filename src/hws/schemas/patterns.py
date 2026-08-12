from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field, model_validator

Severity = Literal["low", "medium", "high", "critical"]
DetectionType = Literal["phrase", "regex", "lexicon_density", "structural", "custom"]
Comparator = Literal["gte", "lte"]


class ExamplePair(BaseModel):
    before: str
    after: str | None = None


class DetectionSpec(BaseModel):
    type: DetectionType
    patterns: list[str] = Field(default_factory=list)
    regex: str | None = None
    terms: list[str] = Field(default_factory=list)
    min_occurrences: int = Field(default=1, ge=1)
    min_distinct_terms: int = Field(default=1, ge=1)
    window_words: int = Field(default=80, ge=5)
    metric: str | None = None
    threshold: float | None = None
    comparator: Comparator = "gte"
    min_samples: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def validate_detection(self) -> DetectionSpec:
        if self.type == "phrase" and not self.patterns:
            raise ValueError("phrase detection requires at least one pattern")
        if self.type == "regex":
            if not self.regex:
                raise ValueError("regex detection requires regex")
            try:
                re.compile(self.regex)
            except re.error as exc:
                raise ValueError(f"invalid regex: {exc}") from exc
        if self.type == "lexicon_density" and not self.terms:
            raise ValueError("lexicon_density detection requires terms")
        if self.type == "structural" and (self.metric is None or self.threshold is None):
            raise ValueError("structural detection requires metric and threshold")
        return self


class PatternDefinition(BaseModel):
    id: str
    family: str
    severity: Severity
    description: str
    detection: DetectionSpec
    false_positive_guards: list[str] = Field(default_factory=list)
    guard_regexes: list[str] = Field(default_factory=list)
    rewrite_guidance: str
    examples: list[ExamplePair] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_guards(self) -> PatternDefinition:
        for expression in self.guard_regexes:
            try:
                re.compile(expression)
            except re.error as exc:
                raise ValueError(f"invalid guard regex for {self.id}: {exc}") from exc
        return self

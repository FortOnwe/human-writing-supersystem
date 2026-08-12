from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from hws.schemas.findings import PatternFinding


class RhythmMetrics(BaseModel):
    sentence_count: int = 0
    paragraph_count: int = 0
    mean_sentence_words: float = 0.0
    sentence_length_stddev: float = 0.0
    sentence_length_cv: float = 0.0
    mean_paragraph_words: float = 0.0
    paragraph_length_stddev: float = 0.0
    paragraph_length_cv: float = 0.0
    repeated_opener_ratio: float = 0.0
    transition_opener_ratio: float = 0.0


class ScanSummary(BaseModel):
    word_count: int
    editable_word_count: int
    protected_region_count: int
    finding_count: int
    severity_counts: dict[str, int] = Field(default_factory=dict)
    weighted_density_per_1000_words: float
    density_class: Literal["low", "medium", "high"]


class ScanReport(BaseModel):
    source: str | None = None
    findings: list[PatternFinding]
    rhythm: RhythmMetrics
    summary: ScanSummary

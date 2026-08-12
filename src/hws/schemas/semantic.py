from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

InvariantKind = Literal[
    "number",
    "date",
    "citation",
    "negation",
    "modality",
    "causal_marker",
    "quoted_text",
    "entity_like",
]
IssueSeverity = Literal["warning", "hard_fail"]


class SemanticInvariant(BaseModel):
    kind: InvariantKind
    text: str
    normalized: str
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    sentence_index: int = Field(ge=0)
    context_terms: list[str] = Field(default_factory=list)


class SentenceLedger(BaseModel):
    index: int = Field(ge=0)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    text: str
    invariants: list[SemanticInvariant] = Field(default_factory=list)


class SemanticLedger(BaseModel):
    source_text: str
    sentences: list[SentenceLedger]
    invariants: list[SemanticInvariant]
    protected_regions: list[tuple[int, int, str]] = Field(default_factory=list)


class ValidationIssue(BaseModel):
    severity: IssueSeverity
    kind: str
    message: str
    source_text: str | None = None
    candidate_text: str | None = None
    sentence_index: int | None = Field(default=None, ge=0)


class SemanticValidationReport(BaseModel):
    passed: bool
    hard_fail_count: int = Field(ge=0)
    warning_count: int = Field(ge=0)
    issues: list[ValidationIssue] = Field(default_factory=list)


class EditOperation(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    replacement: str
    reason: str
    pattern_ids: list[str] = Field(default_factory=list)


class RewritePlan(BaseModel):
    operations: list[EditOperation]
    finding_count: int = Field(ge=0)


class CandidateScore(BaseModel):
    name: str
    valid: bool
    finding_count: int = Field(ge=0)
    changed_characters: int = Field(ge=0)
    changed_tokens: int = Field(ge=0)
    finding_reduction: int
    intervention_efficiency: float
    validation: SemanticValidationReport


class RewriteCandidate(BaseModel):
    name: str
    text: str
    score: CandidateScore | None = None


class RewriteResult(BaseModel):
    source: str | None = None
    original_text: str
    selected_text: str
    selected_candidate: str
    changed: bool
    candidates: list[RewriteCandidate]

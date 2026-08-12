from __future__ import annotations

import re
from difflib import SequenceMatcher

from hws.analyzer.report import analyze_text
from hws.schemas.patterns import PatternDefinition
from hws.schemas.semantic import CandidateScore, RewriteCandidate, RewriteResult
from hws.semantic.validator import validate_semantic_fidelity

TOKEN_RE = re.compile(r"\b[\w'-]+\b|[^\w\s]", flags=re.UNICODE)


def _changed_characters(source: str, candidate: str) -> int:
    matcher = SequenceMatcher(a=source, b=candidate, autojunk=False)
    unchanged = sum(block.size for block in matcher.get_matching_blocks())
    return max(len(source), len(candidate)) - unchanged


def _changed_tokens(source: str, candidate: str) -> int:
    before = TOKEN_RE.findall(source)
    after = TOKEN_RE.findall(candidate)
    matcher = SequenceMatcher(a=before, b=after, autojunk=False)
    unchanged = sum(block.size for block in matcher.get_matching_blocks())
    return max(len(before), len(after)) - unchanged


def score_candidate(
    source: str,
    candidate: RewriteCandidate,
    patterns: list[PatternDefinition],
    baseline_findings: int,
) -> RewriteCandidate:
    validation = validate_semantic_fidelity(source, candidate.text)
    finding_count = analyze_text(candidate.text, patterns).summary.finding_count
    changed_characters = _changed_characters(source, candidate.text)
    changed_tokens = _changed_tokens(source, candidate.text)
    reduction = baseline_findings - finding_count
    efficiency = reduction / max(changed_tokens, 1)

    candidate.score = CandidateScore(
        name=candidate.name,
        valid=validation.passed,
        finding_count=finding_count,
        changed_characters=changed_characters,
        changed_tokens=changed_tokens,
        finding_reduction=reduction,
        intervention_efficiency=efficiency,
        validation=validation,
    )
    return candidate


def select_candidate(
    source: str,
    candidates: list[RewriteCandidate],
    patterns: list[PatternDefinition],
    source_name: str | None = None,
) -> RewriteResult:
    baseline_findings = analyze_text(source, patterns).summary.finding_count
    scored = [score_candidate(source, candidate, patterns, baseline_findings) for candidate in candidates]

    valid = [candidate for candidate in scored if candidate.score is not None and candidate.score.valid]
    if not valid:
        selected = next(candidate for candidate in scored if candidate.name == "unchanged")
    else:
        selected = min(
            valid,
            key=lambda candidate: (
                candidate.score.finding_count if candidate.score else baseline_findings,
                candidate.score.changed_tokens if candidate.score else 0,
                -candidate.score.intervention_efficiency if candidate.score else 0.0,
                candidate.name != "unchanged",
            ),
        )

    return RewriteResult(
        source=source_name,
        original_text=source,
        selected_text=selected.text,
        selected_candidate=selected.name,
        changed=selected.text != source,
        candidates=scored,
    )

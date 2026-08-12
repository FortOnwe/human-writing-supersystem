from __future__ import annotations

from collections import Counter

from hws.document.protection import segment_document
from hws.schemas.semantic import (
    SemanticInvariant,
    SemanticValidationReport,
    ValidationIssue,
)
from hws.semantic.extractor import build_semantic_ledger

HARD_KINDS = {
    "number",
    "date",
    "citation",
    "negation",
    "modality",
    "causal_marker",
    "quoted_text",
    "entity_like",
}


def _multiset(invariants: list[SemanticInvariant], kind: str) -> Counter[str]:
    return Counter(item.normalized for item in invariants if item.kind == kind)


_CONTEXT_SENSITIVE = {"number", "date", "negation", "modality", "causal_marker"}
_CONTEXT_THRESHOLD = 0.55


def _jaccard(left: list[str], right: list[str]) -> float:
    left_set = set(left)
    right_set = set(right)
    if not left_set or not right_set:
        return 1.0
    return len(left_set & right_set) / len(left_set | right_set)


def _context_association_issues(
    source_invariants: list[SemanticInvariant],
    candidate_invariants: list[SemanticInvariant],
    kind: str,
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    values = sorted({item.normalized for item in source_invariants if item.kind == kind})

    for value in values:
        before = [item for item in source_invariants if item.kind == kind and item.normalized == value]
        after = [item for item in candidate_invariants if item.kind == kind and item.normalized == value]
        if len(before) != len(after):
            continue

        unmatched = set(range(len(after)))
        for source_item in before:
            ranked = sorted(
                (
                    (_jaccard(source_item.context_terms, after[index].context_terms), index)
                    for index in unmatched
                ),
                reverse=True,
            )
            if not ranked:
                continue
            similarity, best_index = ranked[0]
            unmatched.remove(best_index)

            # Sparse contexts do not provide enough evidence for a hard contextual veto.
            if len(source_item.context_terms) < 2 or len(after[best_index].context_terms) < 2:
                continue
            if similarity >= _CONTEXT_THRESHOLD:
                continue

            issues.append(
                ValidationIssue(
                    severity="hard_fail",
                    kind=f"{kind}_context_change",
                    message=(
                        f"{kind} invariant {value!r} moved to substantially different lexical context "
                        f"(anchor Jaccard={similarity:.3f})."
                    ),
                    source_text=source_item.text,
                    candidate_text=after[best_index].text,
                    sentence_index=source_item.sentence_index,
                )
            )
    return issues


def _protected_texts(text: str) -> list[tuple[str, str]]:
    document = segment_document(text)
    return [(region.kind, region.text) for region in document.regions if region.protected]


def validate_semantic_fidelity(source: str, candidate: str) -> SemanticValidationReport:
    issues: list[ValidationIssue] = []

    source_protected = _protected_texts(source)
    candidate_protected = _protected_texts(candidate)
    if source_protected != candidate_protected:
        issues.append(
            ValidationIssue(
                severity="hard_fail",
                kind="protected_region_change",
                message="Protected regions changed, disappeared, appeared, or changed order.",
            )
        )

    source_ledger = build_semantic_ledger(source)
    candidate_ledger = build_semantic_ledger(candidate)

    for kind in sorted(HARD_KINDS):
        before = _multiset(source_ledger.invariants, kind)
        after = _multiset(candidate_ledger.invariants, kind)
        if before == after:
            continue

        removed = list((before - after).elements())
        added = list((after - before).elements())
        issues.append(
            ValidationIssue(
                severity="hard_fail",
                kind=f"{kind}_change",
                message=f"{kind} invariants changed: removed={removed!r}, added={added!r}",
            )
        )

    for kind in sorted(_CONTEXT_SENSITIVE):
        if _multiset(source_ledger.invariants, kind) != _multiset(candidate_ledger.invariants, kind):
            continue
        issues.extend(
            _context_association_issues(
                source_ledger.invariants,
                candidate_ledger.invariants,
                kind,
            )
        )

    # Sentence-count changes are not always wrong, but they deserve explicit visibility.
    if len(source_ledger.sentences) != len(candidate_ledger.sentences):
        issues.append(
            ValidationIssue(
                severity="warning",
                kind="sentence_count_change",
                message=(
                    f"Sentence count changed from {len(source_ledger.sentences)} "
                    f"to {len(candidate_ledger.sentences)}."
                ),
            )
        )

    hard_fail_count = sum(issue.severity == "hard_fail" for issue in issues)
    warning_count = sum(issue.severity == "warning" for issue in issues)
    return SemanticValidationReport(
        passed=hard_fail_count == 0,
        hard_fail_count=hard_fail_count,
        warning_count=warning_count,
        issues=issues,
    )

from __future__ import annotations

import pytest

from hws.semantic.validator import validate_semantic_fidelity


@pytest.mark.parametrize(
    ("source", "candidate", "kind"),
    [
        ("Accuracy was 91%.", "Accuracy was 92%.", "number_change"),
        ("The result was not significant.", "The result was significant.", "negation_change"),
        ("The model may generalize.", "The model generalizes.", "modality_change"),
        ("It improved because latency fell.", "It improved while latency fell.", "causal_marker_change"),
        ('She called it "too brittle".', 'She called it "reliable".', "quoted_text_change"),
        ("NASA released the file.", "ESA released the file.", "entity_like_change"),
    ],
)
def test_hard_invariant_changes_fail(source: str, candidate: str, kind: str) -> None:
    report = validate_semantic_fidelity(source, candidate)
    assert not report.passed
    assert any(issue.kind == kind and issue.severity == "hard_fail" for issue in report.issues)


def test_protected_region_change_fails() -> None:
    source = "Before.\n```text\nkeep 91%\n```\nAfter."
    candidate = "Before.\n```text\nkeep 92%\n```\nAfter."
    report = validate_semantic_fidelity(source, candidate)
    assert not report.passed
    assert any(issue.kind == "protected_region_change" for issue in report.issues)


def test_safe_metadiscourse_removal_passes() -> None:
    source = "It is important to note that accuracy was 91%."
    candidate = "accuracy was 91%."
    report = validate_semantic_fidelity(source, candidate)
    assert report.passed



def test_same_negation_moved_between_claims_fails_context_gate() -> None:
    source = "The control group was not improved. The treatment group improved clearly."
    candidate = "The control group improved clearly. The treatment group was not improved."
    report = validate_semantic_fidelity(source, candidate)
    assert not report.passed
    assert any(issue.kind == "negation_context_change" for issue in report.issues)


def test_same_number_moved_between_claims_fails_context_gate() -> None:
    source = "Training accuracy was 91%. Test accuracy was 72%."
    candidate = "Training accuracy was 72%. Test accuracy was 91%."
    report = validate_semantic_fidelity(source, candidate)
    assert not report.passed
    assert any(issue.kind == "number_context_change" for issue in report.issues)


def test_iso_date_change_fails() -> None:
    source = "The deadline is 2026-08-15."
    candidate = "The deadline is 2026-08-16."
    report = validate_semantic_fidelity(source, candidate)
    assert not report.passed
    assert any(issue.kind == "date_change" for issue in report.issues)

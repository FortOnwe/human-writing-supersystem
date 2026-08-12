from __future__ import annotations

import pytest

from hws.semantic.extractor import build_semantic_ledger


@pytest.mark.parametrize(
    ("text", "kind", "normalized"),
    [
        ("Revenue rose to £1.2 million.", "number", "£1.2million"),
        ("Accuracy reached 91.4%.", "number", "91.4%"),
        ("The sample contained 1,250 rows.", "number", "1250"),
        ("The deadline is 2026-08-15.", "date", "2026-08-15"),
        ("The result was not significant.", "negation", "not"),
        ("The model may generalize.", "modality", "may"),
        ("Performance improved because latency fell.", "causal_marker", "because"),
        ('The user called it "too brittle".', "quoted_text", '"too brittle"'),
        ("NASA published the result.", "entity_like", "NASA"),
        ("University of Hull published the guide.", "entity_like", "University of Hull"),
    ],
)
def test_invariants_are_extracted(text: str, kind: str, normalized: str) -> None:
    ledger = build_semantic_ledger(text)
    assert any(item.kind == kind and item.normalized == normalized for item in ledger.invariants)


def test_protected_regions_do_not_enter_semantic_ledger() -> None:
    text = "Editable 91%.\n\n```text\nProtected 72% and not.\n```\n"
    ledger = build_semantic_ledger(text)
    values = {(item.kind, item.normalized) for item in ledger.invariants}
    assert ("number", "91%") in values
    assert ("number", "72%") not in values
    assert ("negation", "not") not in values

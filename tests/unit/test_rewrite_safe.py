from __future__ import annotations

from hws.patterns.catalog import load_catalog
from hws.rewrite.engine import rewrite_safely

PATTERNS = load_catalog("catalog/patterns.yaml")


def test_unchanged_baseline_is_always_present() -> None:
    result = rewrite_safely("Plain prose.", PATTERNS)
    assert {candidate.name for candidate in result.candidates} == {"unchanged", "conservative"}


def test_safe_cleanup_is_selected_when_it_reduces_findings() -> None:
    text = "It is important to note that accuracy was 91%."
    result = rewrite_safely(text, PATTERNS)
    assert result.selected_candidate == "conservative"
    assert result.changed
    assert "91%" in result.selected_text
    assert "important to note" not in result.selected_text.lower()


def test_protected_content_is_preserved_exactly() -> None:
    text = (
        "It is important to note that accuracy was 91%.\n\n"
        "```text\nIt is important to note that accuracy was 72%.\n```\n"
    )
    result = rewrite_safely(text, PATTERNS)
    assert "```text\nIt is important to note that accuracy was 72%.\n```" in result.selected_text


def test_no_change_wins_when_rewriter_has_nothing_safe_to_do() -> None:
    text = "This is a pivotal moment for NASA."
    result = rewrite_safely(text, PATTERNS)
    assert result.selected_candidate == "unchanged"
    assert not result.changed


def test_selected_candidate_must_pass_hard_validation() -> None:
    text = "It is important to note that NASA reported 91% accuracy."
    result = rewrite_safely(text, PATTERNS)
    selected = next(candidate for candidate in result.candidates if candidate.name == result.selected_candidate)
    assert selected.score is not None
    assert selected.score.validation.passed

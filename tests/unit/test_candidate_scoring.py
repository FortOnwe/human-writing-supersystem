from __future__ import annotations

from hws.patterns.catalog import load_catalog
from hws.schemas.semantic import RewriteCandidate
from hws.selection.semantic import select_candidate

PATTERNS = load_catalog("catalog/patterns.yaml")


def test_invalid_candidate_is_vetoed_even_if_it_has_fewer_findings() -> None:
    source = "It is important to note that accuracy was 91%."
    candidates = [
        RewriteCandidate(name="unchanged", text=source),
        RewriteCandidate(name="bad", text="Accuracy was 99%."),
    ]
    result = select_candidate(source, candidates, PATTERNS)
    assert result.selected_candidate == "unchanged"


def test_intervention_efficiency_is_reported() -> None:
    source = "It is important to note that accuracy was 91%."
    candidates = [
        RewriteCandidate(name="unchanged", text=source),
        RewriteCandidate(name="clean", text="accuracy was 91%."),
    ]
    result = select_candidate(source, candidates, PATTERNS)
    clean = next(candidate for candidate in result.candidates if candidate.name == "clean")
    assert clean.score is not None
    assert clean.score.finding_reduction >= 1
    assert clean.score.changed_tokens > 0
    assert clean.score.intervention_efficiency > 0

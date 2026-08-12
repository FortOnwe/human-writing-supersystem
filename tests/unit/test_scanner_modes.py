from __future__ import annotations

from hws.patterns.catalog import load_catalog
from hws.patterns.scanner import scan_text


def ids(text: str) -> set[str]:
    return {finding.pattern_id for finding in scan_text(text, load_catalog("catalog/patterns.yaml"))}


def test_regex_pattern_runs() -> None:
    assert "syntax.negative_parallelism" in ids("It is not only faster but easier to audit.")


def test_lexicon_density_runs() -> None:
    text = "We delve into a nuanced landscape shaped by competing incentives."
    assert "cluster.ai_abstraction" in ids(text)


def test_phrase_min_occurrences_prevents_single_not_just_hit() -> None:
    assert "syntactic.not_just" not in ids("This is not just a technical issue but a policy issue.")


def test_guard_regex_suppresses_sourced_studies_show() -> None:
    text = "Studies show [1] that the intervention can help."
    assert "vague_attribution.studies_show" not in ids(text)


def test_guard_does_not_suppress_unsourced_studies_show() -> None:
    text = "Studies show that the intervention can help."
    assert "vague_attribution.studies_show" in ids(text)

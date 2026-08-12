from __future__ import annotations

import pytest

from hws.patterns.catalog import load_catalog
from hws.patterns.scanner import scan_text

PATTERNS = load_catalog("catalog/patterns.yaml")
CASES = [
    (pattern.id, example.before, pattern.detection.type, pattern.detection.min_occurrences)
    for pattern in PATTERNS
    if pattern.detection.type in {"phrase", "regex", "lexicon_density"}
    for example in pattern.examples
]
assert len(CASES) >= 50


@pytest.mark.parametrize(
    ("pattern_id", "text", "detection_type", "min_occurrences"),
    CASES,
    ids=[item[0] for item in CASES],
)
def test_catalog_example_triggers(
    pattern_id: str,
    text: str,
    detection_type: str,
    min_occurrences: int,
) -> None:
    candidate = text
    if detection_type in {"phrase", "regex"} and min_occurrences > 1:
        candidate = " ".join([text] * min_occurrences)
    findings = scan_text(candidate, PATTERNS)
    ids = {finding.pattern_id for finding in findings}
    assert pattern_id in ids

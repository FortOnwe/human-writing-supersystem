from __future__ import annotations

import pytest

from hws.semantic.validator import validate_semantic_fidelity

PASS_CASES = [
    ("It is important to note that accuracy was 91%.", "Accuracy was 91%."),
    ("Overall, NASA may deploy the model.", "NASA may deploy the model."),
    ("The result was not significant.", "The result was not statistically significant."),
    ('The user called it "too brittle".', 'In testing, the user called it "too brittle".'),
]

FAIL_CASES = [
    ("Accuracy was 91%.", "Accuracy was 92%."),
    ("NASA may deploy the model.", "NASA will deploy the model."),
    ("The result was not significant.", "The result was significant."),
    ("Latency fell because caching improved.", "Latency fell although caching improved."),
    ('The report says "safe to deploy".', 'The report says "deploy immediately".'),
]


@pytest.mark.parametrize(("source", "candidate"), PASS_CASES)
def test_expected_safe_rewrites_pass(source: str, candidate: str) -> None:
    assert validate_semantic_fidelity(source, candidate).passed


@pytest.mark.parametrize(("source", "candidate"), FAIL_CASES)
def test_expected_semantic_drifts_fail(source: str, candidate: str) -> None:
    assert not validate_semantic_fidelity(source, candidate).passed

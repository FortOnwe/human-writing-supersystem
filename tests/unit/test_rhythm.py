from __future__ import annotations

from hws.analyzer.rhythm import analyze_rhythm


def test_rhythm_metrics_are_bounded_and_nonempty() -> None:
    text = (
        "The model trains quickly. The model tests quickly. The model ships quickly. "
        "However, the first run failed. Moreover, the second run failed. Therefore, we stopped."
    )
    metrics = analyze_rhythm(text)
    assert metrics.sentence_count == 6
    assert 0.0 <= metrics.repeated_opener_ratio <= 1.0
    assert 0.0 <= metrics.transition_opener_ratio <= 1.0
    assert metrics.mean_sentence_words > 0

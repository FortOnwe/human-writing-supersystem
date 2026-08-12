from __future__ import annotations

from hws.schemas.findings import PatternFinding
from hws.schemas.patterns import PatternDefinition
from hws.schemas.report import RhythmMetrics

METRICS = {
    "sentence_length_cv": lambda metrics: metrics.sentence_length_cv,
    "paragraph_length_cv": lambda metrics: metrics.paragraph_length_cv,
    "repeated_opener_ratio": lambda metrics: metrics.repeated_opener_ratio,
    "transition_opener_ratio": lambda metrics: metrics.transition_opener_ratio,
}

SAMPLES = {
    "sentence_length_cv": lambda metrics: metrics.sentence_count,
    "paragraph_length_cv": lambda metrics: metrics.paragraph_count,
    "repeated_opener_ratio": lambda metrics: metrics.sentence_count,
    "transition_opener_ratio": lambda metrics: metrics.sentence_count,
}


def structural_findings(
    patterns: list[PatternDefinition],
    metrics: RhythmMetrics,
) -> list[PatternFinding]:
    findings: list[PatternFinding] = []
    for pattern in patterns:
        spec = pattern.detection
        if spec.type != "structural" or spec.metric not in METRICS:
            continue
        sample_count = SAMPLES[spec.metric](metrics)
        if sample_count < spec.min_samples:
            continue
        value = METRICS[spec.metric](metrics)
        if spec.threshold is None:
            continue
        threshold = spec.threshold
        triggered = value >= threshold if spec.comparator == "gte" else value <= threshold
        if not triggered:
            continue
        findings.append(
            PatternFinding(
                pattern_id=pattern.id,
                severity=pattern.severity,
                scope="document",
                evidence=f"{spec.metric}={value:.3f} (threshold {spec.comparator} {threshold:.3f})",
                rationale=pattern.description,
                recommended_action=pattern.rewrite_guidance,
                confidence=0.82,
            )
        )
    return findings

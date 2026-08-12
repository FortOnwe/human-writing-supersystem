from __future__ import annotations

import re
from dataclasses import dataclass

from hws.patterns.guards import blocked_by_guard
from hws.schemas.findings import PatternFinding, Span
from hws.schemas.patterns import PatternDefinition

WORD_RE = re.compile(r"\b[\w'-]+\b")


@dataclass(frozen=True)
class _Hit:
    start: int
    end: int
    evidence: str


def _phrase_hits(text: str, pattern: PatternDefinition) -> list[_Hit]:
    hits: list[_Hit] = []
    for phrase in pattern.detection.patterns:
        regex = re.compile(re.escape(phrase), flags=re.IGNORECASE)
        hits.extend(_Hit(match.start(), match.end(), match.group(0)) for match in regex.finditer(text))
    return sorted(hits, key=lambda hit: (hit.start, hit.end))


def _regex_hits(text: str, pattern: PatternDefinition) -> list[_Hit]:
    assert pattern.detection.regex is not None
    regex = re.compile(pattern.detection.regex, flags=re.IGNORECASE | re.MULTILINE)
    return [_Hit(match.start(), match.end(), match.group(0)) for match in regex.finditer(text)]


def _lexicon_hits(text: str, pattern: PatternDefinition) -> list[_Hit]:
    spec = pattern.detection
    words = list(WORD_RE.finditer(text))
    if not words:
        return []

    terms = {term.lower() for term in spec.terms}
    hits: list[_Hit] = []
    seen_windows: set[tuple[int, int]] = set()

    for index in range(len(words)):
        window = words[index : index + spec.window_words]
        matched = [match for match in window if match.group(0).lower() in terms]
        distinct = {match.group(0).lower() for match in matched}
        if len(matched) < spec.min_occurrences or len(distinct) < spec.min_distinct_terms:
            continue
        start = matched[0].start()
        end = matched[-1].end()
        key = (start, end)
        if key in seen_windows:
            continue
        seen_windows.add(key)
        hits.append(_Hit(start, end, text[start:end]))
        # One finding per local cluster is enough; jump behavior emerges from de-duplication.
    return hits


def _make_finding(
    pattern: PatternDefinition,
    hit: _Hit,
    original_text: str,
) -> PatternFinding | None:
    if blocked_by_guard(pattern, original_text, hit.start, hit.end):
        return None
    evidence = original_text[hit.start:hit.end]
    return PatternFinding(
        pattern_id=pattern.id,
        severity=pattern.severity,
        span=Span(start=hit.start, end=hit.end),
        evidence=evidence,
        rationale=pattern.description,
        recommended_action=pattern.rewrite_guidance,
        confidence=0.90 if pattern.detection.type in {"phrase", "regex"} else 0.84,
    )


def scan_text(
    text: str,
    patterns: list[PatternDefinition],
    original_text: str | None = None,
) -> list[PatternFinding]:
    original = original_text if original_text is not None else text
    findings: list[PatternFinding] = []

    for pattern in patterns:
        spec = pattern.detection
        if spec.type == "phrase":
            hits = _phrase_hits(text, pattern)
        elif spec.type == "regex":
            hits = _regex_hits(text, pattern)
        elif spec.type == "lexicon_density":
            hits = _lexicon_hits(text, pattern)
        else:
            continue

        if len(hits) < spec.min_occurrences and spec.type != "lexicon_density":
            continue

        for hit in hits:
            finding = _make_finding(pattern, hit, original)
            if finding is not None:
                findings.append(finding)

    unique: dict[tuple[str, int, int], PatternFinding] = {}
    for finding in findings:
        assert finding.span is not None
        unique[(finding.pattern_id, finding.span.start, finding.span.end)] = finding

    return sorted(unique.values(), key=lambda item: (item.span.start if item.span else 0, item.pattern_id))

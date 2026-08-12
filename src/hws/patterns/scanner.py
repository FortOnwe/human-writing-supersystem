import re

from hws.schemas.findings import PatternFinding, Span
from hws.schemas.patterns import PatternDefinition


def scan_text(text: str, patterns: list[PatternDefinition]) -> list[PatternFinding]:
    findings: list[PatternFinding] = []
    for pattern in patterns:
        if pattern.detection.type != "phrase":
            continue
        for phrase in pattern.detection.patterns:
            for match in re.finditer(re.escape(phrase), text, flags=re.IGNORECASE):
                findings.append(PatternFinding(
                    pattern_id=pattern.id,
                    severity=pattern.severity,
                    span=Span(start=match.start(), end=match.end()),
                    evidence=match.group(0),
                    rationale=pattern.description,
                    recommended_action=pattern.rewrite_guidance,
                    confidence=0.90,
                ))
    return sorted(findings, key=lambda x: (x.span.start, x.pattern_id))

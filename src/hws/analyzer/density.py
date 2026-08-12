from __future__ import annotations

import re
from typing import Literal

from hws.schemas.findings import PatternFinding
from hws.schemas.report import ScanSummary

WORD_RE = re.compile(r"\b[\w'-]+\b")
SEVERITY_WEIGHT = {"low": 1, "medium": 2, "high": 4, "critical": 8}


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def summarize(
    source_text: str,
    editable_text: str,
    protected_region_count: int,
    findings: list[PatternFinding],
) -> ScanSummary:
    total_words = word_count(source_text)
    editable_words = word_count(editable_text)
    counts = {severity: 0 for severity in SEVERITY_WEIGHT}
    weighted = 0
    for finding in findings:
        counts[finding.severity] = counts.get(finding.severity, 0) + 1
        weighted += SEVERITY_WEIGHT.get(finding.severity, 1)

    density = (weighted / max(editable_words, 1)) * 1000
    density_class: Literal["low", "medium", "high"]
    if density < 3:
        density_class = "low"
    elif density < 8:
        density_class = "medium"
    else:
        density_class = "high"

    return ScanSummary(
        word_count=total_words,
        editable_word_count=editable_words,
        protected_region_count=protected_region_count,
        finding_count=len(findings),
        severity_counts=counts,
        weighted_density_per_1000_words=density,
        density_class=density_class,
    )

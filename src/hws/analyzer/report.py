from __future__ import annotations

from hws.analyzer.density import summarize
from hws.analyzer.rhythm import analyze_rhythm
from hws.analyzer.structure import structural_findings
from hws.document.positions import line_column
from hws.document.projection import editable_projection
from hws.document.protection import segment_document
from hws.patterns.scanner import scan_text
from hws.schemas.patterns import PatternDefinition
from hws.schemas.report import ScanReport


def analyze_text(
    text: str,
    patterns: list[PatternDefinition],
    source: str | None = None,
) -> ScanReport:
    document = segment_document(text)
    projection = editable_projection(document)

    findings = scan_text(projection, patterns, original_text=text)
    rhythm = analyze_rhythm(projection)
    findings.extend(structural_findings(patterns, rhythm))

    for finding in findings:
        if finding.span is None:
            continue
        line, column = line_column(text, finding.span.start)
        finding.line = line
        finding.column = column

    findings.sort(
        key=lambda item: (
            item.span.start if item.span is not None else len(text) + 1,
            item.pattern_id,
        )
    )

    summary = summarize(
        source_text=text,
        editable_text=projection,
        protected_region_count=sum(region.protected for region in document.regions),
        findings=findings,
    )
    return ScanReport(source=source, findings=findings, rhythm=rhythm, summary=summary)

from __future__ import annotations

import json

from hws.analyzer.report import analyze_text
from hws.patterns.catalog import load_catalog
from hws.reporting.json_report import report_json


def test_report_contains_evidence_summary_and_positions() -> None:
    text = "It is important to note that this is useful.\n\nGreat question! The result follows."
    report = analyze_text(text, load_catalog("catalog/patterns.yaml"), source="demo.md")
    assert report.summary.finding_count >= 2
    span_findings = [finding for finding in report.findings if finding.scope == "span"]
    assert all(finding.line is not None and finding.column is not None for finding in span_findings)

    payload = json.loads(report_json(report))
    assert payload["source"] == "demo.md"
    assert "weighted_density_per_1000_words" in payload["summary"]
    assert "sentence_length_cv" in payload["rhythm"]


def test_protected_pattern_is_not_scanned() -> None:
    text = "```text\nGreat question! It is important to note that this stays literal.\n```\nPlain text."
    report = analyze_text(text, load_catalog("catalog/patterns.yaml"))
    ids = {finding.pattern_id for finding in report.findings}
    assert "chatbot.great_question" not in ids
    assert "metadiscourse.important_to_note" not in ids

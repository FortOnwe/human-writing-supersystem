from hws.patterns.catalog import load_catalog
from hws.patterns.scanner import scan_text


def test_phrase_scanner_returns_span() -> None:
    text = "It is important to note that the dataset has 1,200 rows."
    findings = scan_text(text, load_catalog("catalog/patterns.yaml"))
    hit = next(f for f in findings if f.pattern_id == "metadiscourse.important_to_note")
    assert text[hit.span.start:hit.span.end].lower() == "it is important to note that"

from __future__ import annotations

from hws.rewrite.conservative import conservative_candidate, unchanged_candidate
from hws.schemas.patterns import PatternDefinition
from hws.schemas.semantic import RewriteResult
from hws.selection.semantic import select_candidate


def rewrite_safely(
    text: str,
    patterns: list[PatternDefinition],
    source_name: str | None = None,
) -> RewriteResult:
    candidates = [
        unchanged_candidate(text),
        conservative_candidate(text),
    ]
    return select_candidate(
        source=text,
        candidates=candidates,
        patterns=patterns,
        source_name=source_name,
    )

from __future__ import annotations

import re

from hws.schemas.patterns import PatternDefinition


def blocked_by_guard(
    pattern: PatternDefinition,
    original_text: str,
    start: int,
    end: int,
    radius: int = 140,
) -> bool:
    if not pattern.guard_regexes:
        return False

    left = max(0, start - radius)
    right = min(len(original_text), end + radius)
    context = original_text[left:right]

    return any(re.search(expression, context, flags=re.IGNORECASE) for expression in pattern.guard_regexes)

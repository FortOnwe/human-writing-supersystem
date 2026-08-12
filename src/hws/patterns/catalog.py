from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import TypeAdapter

from hws.schemas.patterns import PatternDefinition

_PATTERN_LIST = TypeAdapter(list[PatternDefinition])


def load_catalog(path: str | Path) -> list[PatternDefinition]:
    path = Path(path)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    patterns = _PATTERN_LIST.validate_python(data)

    ids = [pattern.id for pattern in patterns]
    duplicates = sorted({pattern_id for pattern_id in ids if ids.count(pattern_id) > 1})
    if duplicates:
        raise ValueError(f"duplicate pattern ids: {', '.join(duplicates)}")

    return patterns

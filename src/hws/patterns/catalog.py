from pathlib import Path

import yaml
from pydantic import TypeAdapter

from hws.schemas.patterns import PatternDefinition

_PATTERN_LIST = TypeAdapter(list[PatternDefinition])

def load_catalog(path: str | Path) -> list[PatternDefinition]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return _PATTERN_LIST.validate_python(data)

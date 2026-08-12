from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from hws.patterns.catalog import load_catalog


def test_production_catalog_loads_and_has_expected_scale() -> None:
    patterns = load_catalog("catalog/patterns.yaml")
    assert len(patterns) >= 40
    assert len({pattern.id for pattern in patterns}) == len(patterns)


def test_duplicate_ids_fail(tmp_path: Path) -> None:
    catalog = tmp_path / "patterns.yaml"
    catalog.write_text(
        """
- id: duplicate
  family: test
  severity: low
  description: first
  detection: {type: phrase, patterns: [hello]}
  rewrite_guidance: remove
- id: duplicate
  family: test
  severity: low
  description: second
  detection: {type: phrase, patterns: [world]}
  rewrite_guidance: remove
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate pattern ids"):
        load_catalog(catalog)


def test_invalid_regex_fails(tmp_path: Path) -> None:
    catalog = tmp_path / "patterns.yaml"
    catalog.write_text(
        """
- id: bad.regex
  family: test
  severity: low
  description: bad
  detection:
    type: regex
    regex: "["
  rewrite_guidance: remove
""",
        encoding="utf-8",
    )
    with pytest.raises(ValidationError):
        load_catalog(catalog)

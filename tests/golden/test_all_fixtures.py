from __future__ import annotations

from pathlib import Path

import pytest

from hws.document.projection import editable_projection
from hws.document.protection import segment_document
from hws.document.roundtrip import reconstruct

FIXTURES = sorted((Path(__file__).parent / "fixtures").glob("*.md"))
assert len(FIXTURES) >= 30


@pytest.mark.parametrize("fixture", FIXTURES, ids=[path.stem for path in FIXTURES])
def test_every_fixture_roundtrips_exactly(fixture: Path) -> None:
    text = fixture.read_text(encoding="utf-8")
    document = segment_document(text)
    assert reconstruct(document) == text
    projection = editable_projection(document)
    assert len(projection) == len(text)

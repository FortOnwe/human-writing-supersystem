from hws.document.protection import segment_document
from hws.document.roundtrip import reconstruct


def test_roundtrip_preserves_literals() -> None:
    text = """Use `pip install hws`.

```python
print("hello")
```

See https://example.com/docs and keep {{USER_NAME}} unchanged.
"""
    doc = segment_document(text)
    assert reconstruct(doc) == text
    assert any(r.protected for r in doc.regions)

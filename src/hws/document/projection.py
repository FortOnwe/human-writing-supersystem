from __future__ import annotations

from hws.schemas.document import StructuredDocument


def editable_projection(document: StructuredDocument) -> str:
    """Return same-length text with protected content replaced by spaces, preserving newlines."""
    pieces: list[str] = []
    for region in document.regions:
        if not region.protected:
            pieces.append(region.text)
            continue
        pieces.append("".join("\n" if char == "\n" else "\r" if char == "\r" else " " for char in region.text))
    return "".join(pieces)

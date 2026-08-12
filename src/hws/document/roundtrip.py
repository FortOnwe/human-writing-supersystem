from __future__ import annotations

from hws.schemas.document import StructuredDocument


def reconstruct(document: StructuredDocument) -> str:
    return "".join(region.text for region in document.regions)

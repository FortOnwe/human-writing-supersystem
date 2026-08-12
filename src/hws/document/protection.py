import re

from hws.schemas.document import DocumentRegion, RegionKind, StructuredDocument

TOKEN_PATTERNS: list[tuple[RegionKind, re.Pattern[str]]] = [
    ("code_fence", re.compile(r"```.*?```", re.DOTALL)),
    ("inline_code", re.compile(r"`[^`\n]+`")),
    ("url", re.compile(r"https?://[^\s)\]>]+")),
    ("template_variable", re.compile(r"\{\{.*?\}\}|\$\{.*?\}", re.DOTALL)),
]

def segment_document(text: str) -> StructuredDocument:
    spans: list[tuple[int, int, RegionKind]] = []
    for kind, regex in TOKEN_PATTERNS:
        spans.extend((m.start(), m.end(), kind) for m in regex.finditer(text))
    spans.sort(key=lambda x: (x[0], -(x[1]-x[0])))

    accepted: list[tuple[int, int, RegionKind]] = []
    cursor = -1
    for start, end, kind in spans:
        if start >= cursor:
            accepted.append((start, end, kind))
            cursor = end

    regions = []
    cursor = 0
    for start, end, kind in accepted:
        if start > cursor:
            regions.append(DocumentRegion(kind="editable", text=text[cursor:start], start=cursor, end=start, protected=False))
        regions.append(DocumentRegion(kind=kind, text=text[start:end], start=start, end=end, protected=True))
        cursor = end
    if cursor < len(text):
        regions.append(DocumentRegion(kind="editable", text=text[cursor:], start=cursor, end=len(text), protected=False))
    if not regions and text:
        regions.append(DocumentRegion(kind="editable", text=text, start=0, end=len(text), protected=False))
    return StructuredDocument(source=text, regions=regions)

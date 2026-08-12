from __future__ import annotations

import re
from dataclasses import dataclass

from hws.schemas.document import DocumentRegion, RegionKind, StructuredDocument


@dataclass(frozen=True)
class CandidateSpan:
    start: int
    end: int
    kind: RegionKind
    priority: int


PRIORITY: dict[RegionKind, int] = {
    "preserve": 100,
    "frontmatter": 95,
    "code_fence": 90,
    "table": 85,
    "blockquote": 80,
    "footnote": 78,
    "link_definition": 76,
    "markdown_link": 72,
    "reference_link": 71,
    "citation": 68,
    "inline_code": 65,
    "template_variable": 60,
    "url": 55,
    "editable": 0,
}


INLINE_PATTERNS: list[tuple[RegionKind, re.Pattern[str]]] = [
    (
        "markdown_link",
        re.compile(r"!?\[[^\]\r\n]*\]\([^) \r\n]+(?:\s+[\"'][^\"'\r\n]*[\"'])?\)"),
    ),
    ("reference_link", re.compile(r"!?\[[^\]\r\n]+\]\[[^\]\r\n]*\]")),
    ("citation", re.compile(r"\[@[^\]\r\n]+\]|\[\^[^\]\r\n]+\]|\[(?:\d{1,3})(?:\s*,\s*\d{1,3})*\]")),
    ("inline_code", re.compile(r"(?P<t>`+)(?P<body>[^\r\n]*?)(?P=t)")),
    ("template_variable", re.compile(r"\{\{.*?\}\}|\$\{.*?\}", re.DOTALL)),
    ("url", re.compile(r"https?://[^\s)\]>]+")),
]


def _line_offsets(text: str) -> list[tuple[int, int, str]]:
    lines: list[tuple[int, int, str]] = []
    cursor = 0
    for line in text.splitlines(keepends=True):
        end = cursor + len(line)
        lines.append((cursor, end, line))
        cursor = end
    if cursor < len(text):
        lines.append((cursor, len(text), text[cursor:]))
    return lines


def _frontmatter(text: str) -> list[CandidateSpan]:
    if not text.startswith(("---\n", "---\r\n")):
        return []
    lines = _line_offsets(text)
    for index, (_, end, line) in enumerate(lines[1:], start=1):
        if line.strip() in {"---", "..."}:
            return [CandidateSpan(0, end, "frontmatter", PRIORITY["frontmatter"])]
    return []


def _preserve_regions(text: str) -> list[CandidateSpan]:
    spans: list[CandidateSpan] = []
    pairs = [
        ("<!-- hws:preserve:start -->", "<!-- hws:preserve:end -->"),
        ("<!-- hws:preserve -->", "<!-- /hws:preserve -->"),
    ]
    lower = text.lower()
    for start_marker, end_marker in pairs:
        start_token = start_marker.lower()
        end_token = end_marker.lower()
        cursor = 0
        while True:
            start = lower.find(start_token, cursor)
            if start < 0:
                break
            end_pos = lower.find(end_token, start + len(start_token))
            end = len(text) if end_pos < 0 else end_pos + len(end_token)
            spans.append(CandidateSpan(start, end, "preserve", PRIORITY["preserve"]))
            cursor = max(end, start + len(start_token))
    return spans


def _code_fences(text: str) -> list[CandidateSpan]:
    lines = _line_offsets(text)
    spans: list[CandidateSpan] = []
    index = 0
    opener_re = re.compile(r"^[ \t]*(?P<fence>`{3,}|~{3,})")
    while index < len(lines):
        start, _, line = lines[index]
        opener = opener_re.match(line)
        if not opener:
            index += 1
            continue
        fence = opener.group("fence")
        char = re.escape(fence[0])
        closer_re = re.compile(rf"^[ \t]*{char}{{{len(fence)},}}[ \t]*$")
        end = len(text)
        probe = index + 1
        while probe < len(lines):
            _, candidate_end, candidate_line = lines[probe]
            if closer_re.match(candidate_line.strip("\r\n")):
                end = candidate_end
                index = probe
                break
            probe += 1
        spans.append(CandidateSpan(start, end, "code_fence", PRIORITY["code_fence"]))
        index += 1
    return spans


def _tables(text: str) -> list[CandidateSpan]:
    lines = _line_offsets(text)
    spans: list[CandidateSpan] = []
    delimiter = re.compile(
        r"^[ \t]*\|?[ \t]*:?-{3,}:?[ \t]*(?:\|[ \t]*:?-{3,}:?[ \t]*)+\|?[ \t]*(?:\r?\n)?$"
    )
    index = 0
    while index + 1 < len(lines):
        start, _, header = lines[index]
        _, second_end, second = lines[index + 1]
        if "|" not in header or not delimiter.match(second):
            index += 1
            continue
        end = second_end
        probe = index + 2
        while probe < len(lines):
            _, candidate_end, line = lines[probe]
            if "|" not in line or not line.strip():
                break
            end = candidate_end
            probe += 1
        spans.append(CandidateSpan(start, end, "table", PRIORITY["table"]))
        index = probe
    return spans


def _blockquotes(text: str) -> list[CandidateSpan]:
    lines = _line_offsets(text)
    spans: list[CandidateSpan] = []
    index = 0
    quote_re = re.compile(r"^[ \t]{0,3}>")
    while index < len(lines):
        start, end, line = lines[index]
        if not quote_re.match(line):
            index += 1
            continue
        probe = index + 1
        while probe < len(lines) and quote_re.match(lines[probe][2]):
            end = lines[probe][1]
            probe += 1
        spans.append(CandidateSpan(start, end, "blockquote", PRIORITY["blockquote"]))
        index = probe
    return spans


def _line_regions(text: str) -> list[CandidateSpan]:
    spans: list[CandidateSpan] = []
    footnote_re = re.compile(r"^[ \t]*\[\^[^\]]+\]:")
    link_def_re = re.compile(r"^[ \t]*\[[^\]^][^\]]*\]:[ \t]+\S+")
    for start, end, line in _line_offsets(text):
        if footnote_re.match(line):
            spans.append(CandidateSpan(start, end, "footnote", PRIORITY["footnote"]))
        elif link_def_re.match(line):
            spans.append(CandidateSpan(start, end, "link_definition", PRIORITY["link_definition"]))
    return spans


def _inline_regions(text: str) -> list[CandidateSpan]:
    spans: list[CandidateSpan] = []
    for kind, regex in INLINE_PATTERNS:
        for match in regex.finditer(text):
            spans.append(CandidateSpan(match.start(), match.end(), kind, PRIORITY[kind]))
    return spans


def _overlap(left: CandidateSpan, right: CandidateSpan) -> bool:
    return left.start < right.end and right.start < left.end


def resolve_candidates(candidates: list[CandidateSpan]) -> list[CandidateSpan]:
    ranked = sorted(
        candidates,
        key=lambda item: (-item.priority, -(item.end - item.start), item.start, item.kind),
    )
    accepted: list[CandidateSpan] = []
    for candidate in ranked:
        if candidate.end <= candidate.start:
            continue
        if any(_overlap(candidate, existing) for existing in accepted):
            continue
        accepted.append(candidate)
    return sorted(accepted, key=lambda item: (item.start, item.end))


def protected_candidates(text: str) -> list[CandidateSpan]:
    candidates: list[CandidateSpan] = []
    candidates.extend(_frontmatter(text))
    candidates.extend(_preserve_regions(text))
    candidates.extend(_code_fences(text))
    candidates.extend(_tables(text))
    candidates.extend(_blockquotes(text))
    candidates.extend(_line_regions(text))
    candidates.extend(_inline_regions(text))
    return resolve_candidates(candidates)


def segment_document(text: str) -> StructuredDocument:
    accepted = protected_candidates(text)
    regions: list[DocumentRegion] = []
    cursor = 0

    for candidate in accepted:
        if candidate.start > cursor:
            regions.append(
                DocumentRegion(
                    kind="editable",
                    text=text[cursor:candidate.start],
                    start=cursor,
                    end=candidate.start,
                    protected=False,
                )
            )
        regions.append(
            DocumentRegion(
                kind=candidate.kind,
                text=text[candidate.start:candidate.end],
                start=candidate.start,
                end=candidate.end,
                protected=True,
            )
        )
        cursor = candidate.end

    if cursor < len(text):
        regions.append(
            DocumentRegion(
                kind="editable",
                text=text[cursor:],
                start=cursor,
                end=len(text),
                protected=False,
            )
        )

    if not regions and text:
        regions.append(
            DocumentRegion(kind="editable", text=text, start=0, end=len(text), protected=False)
        )

    return StructuredDocument(source=text, regions=regions)

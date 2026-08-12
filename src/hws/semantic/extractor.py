from __future__ import annotations

import re
from collections.abc import Iterable

from hws.analyzer.rhythm import sentence_spans
from hws.document.protection import segment_document
from hws.schemas.semantic import InvariantKind, SemanticInvariant, SemanticLedger, SentenceLedger

NUMBER_RE = re.compile(
    r"(?<![\w.])"
    r"(?:[$£€¥]\s*)?"
    r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
    r"(?:\s?(?:%|percent|percentage|ms|s|sec|seconds?|minutes?|hours?|days?|weeks?|months?|years?|"
    r"kg|g|mg|km|m|cm|mm|GB|MB|KB|TB|Hz|kHz|MHz|GHz|°C|°F|thousand|million|billion|trillion))?"
    r"(?!\w)",
    flags=re.IGNORECASE,
)
DATE_RE = re.compile(
    r"\b(?:19|20)\d{2}[-/](?:0?[1-9]|1[0-2])[-/](?:0?[1-9]|[12]\d|3[01])\b"
)
CITATION_RES = [
    re.compile(r"\[@[^\]\r\n]+\]"),
    re.compile(r"\[\^[^\]\r\n]+\]"),
    re.compile(r"\[(?:\d{1,3})(?:\s*,\s*\d{1,3})*\]"),
    re.compile(r"\([A-Z][A-Za-z'’-]+(?:\s+et\s+al\.)?,?\s+(?:19|20)\d{2}[a-z]?\)"),
]
NEGATION_RE = re.compile(
    r"\b(?:not|no|never|neither|nor|without|cannot|can't|won't|isn't|aren't|wasn't|weren't|"
    r"don't|doesn't|didn't|haven't|hasn't|hadn't|shouldn't|wouldn't|couldn't|mustn't)\b",
    flags=re.IGNORECASE,
)
MODALITY_RE = re.compile(
    r"\b(?:may|might|could|can|should|would|must|likely|unlikely|possibly|probably|"
    r"approximately|roughly|about)\b",
    flags=re.IGNORECASE,
)
CAUSAL_RE = re.compile(
    r"\b(?:because|because of|due to|caused by|causes?|led to|leads? to|resulted in|results? in|"
    r"therefore|consequently|hence)\b",
    flags=re.IGNORECASE,
)
QUOTED_RE = re.compile(r'(?:"[^"\r\n]{1,240}"|“[^”\r\n]{1,240}”|‘[^’\r\n]{1,240}’)')
ENTITY_RE = re.compile(
    r"\b(?:[A-Z]{2,}(?:-[A-Z0-9]+)*|"
    r"[A-Z][a-z]+(?:\s+(?:of|the|and|for|in|on|at|de|van|von|[A-Z][a-z]+)){1,4})\b"
)

_SENTENCE_INITIAL_STOP = {
    "The",
    "This",
    "That",
    "These",
    "Those",
    "A",
    "An",
    "In",
    "On",
    "At",
    "For",
    "From",
    "As",
    "If",
    "When",
    "While",
    "However",
    "Moreover",
    "Furthermore",
    "Additionally",
    "Therefore",
    "Consequently",
    "Overall",
    "Ultimately",
}


ANCHOR_WORD_RE = re.compile(r"\b[A-Za-z][A-Za-z'-]{2,}\b")
ANCHOR_STOP = {
    "the", "and", "that", "this", "with", "from", "into", "onto", "over", "under",
    "was", "were", "are", "is", "be", "been", "being", "has", "have", "had",
    "for", "but", "not", "may", "might", "could", "can", "should", "would", "must",
    "because", "therefore", "consequently", "hence", "due", "resulted", "results",
}


def _context_terms(sentence: str, local_start: int, local_end: int) -> list[str]:
    masked = sentence[:local_start] + " " * (local_end - local_start) + sentence[local_end:]
    terms: list[str] = []
    for match in ANCHOR_WORD_RE.finditer(masked):
        value = match.group(0).lower()
        if value in ANCHOR_STOP or value in terms:
            continue
        terms.append(value)
    return terms[:12]


def _normalize(kind: str, text: str) -> str:
    compact = " ".join(text.split())
    if kind == "number":
        return compact.replace(",", "").replace(" ", "").lower()
    if kind in {"negation", "modality", "causal_marker"}:
        return compact.lower()
    return compact


def _iter_regex(regex: re.Pattern[str], text: str) -> Iterable[tuple[int, int, str]]:
    for match in regex.finditer(text):
        yield match.start(), match.end(), match.group(0)


def _entity_hits(sentence: str) -> Iterable[tuple[int, int, str]]:
    for match in ENTITY_RE.finditer(sentence):
        value = match.group(0)
        if match.start() == 0 and value in _SENTENCE_INITIAL_STOP:
            continue
        yield match.start(), match.end(), value


def _sentence_invariants(
    sentence: str,
    sentence_start: int,
    sentence_index: int,
) -> list[SemanticInvariant]:
    hits: list[tuple[InvariantKind, int, int, str]] = []

    date_spans: list[tuple[int, int]] = []
    for start, end, value in _iter_regex(DATE_RE, sentence):
        hits.append(("date", start, end, value))
        date_spans.append((start, end))
    for start, end, value in _iter_regex(NUMBER_RE, sentence):
        if any(date_start <= start and end <= date_end for date_start, date_end in date_spans):
            continue
        hits.append(("number", start, end, value))
    for regex in CITATION_RES:
        for start, end, value in _iter_regex(regex, sentence):
            hits.append(("citation", start, end, value))
    for start, end, value in _iter_regex(NEGATION_RE, sentence):
        hits.append(("negation", start, end, value))
    for start, end, value in _iter_regex(MODALITY_RE, sentence):
        hits.append(("modality", start, end, value))
    for start, end, value in _iter_regex(CAUSAL_RE, sentence):
        hits.append(("causal_marker", start, end, value))
    for start, end, value in _iter_regex(QUOTED_RE, sentence):
        hits.append(("quoted_text", start, end, value))
    for start, end, value in _entity_hits(sentence):
        hits.append(("entity_like", start, end, value))

    invariants: list[SemanticInvariant] = []
    seen: set[tuple[str, int, int, str]] = set()
    for kind, local_start, local_end, value in sorted(hits, key=lambda item: (item[1], item[2], item[0])):
        key = (kind, local_start, local_end, value)
        if key in seen:
            continue
        seen.add(key)
        invariants.append(
            SemanticInvariant(
                kind=kind,
                text=value,
                normalized=_normalize(kind, value),
                start=sentence_start + local_start,
                end=sentence_start + local_end,
                sentence_index=sentence_index,
                context_terms=_context_terms(sentence, local_start, local_end),
            )
        )
    return invariants


def build_semantic_ledger(text: str) -> SemanticLedger:
    document = segment_document(text)
    protected: list[tuple[int, int, str]] = [
        (region.start, region.end, region.kind) for region in document.regions if region.protected
    ]

    # Preserve source offsets by replacing protected characters with spaces but retaining newlines.
    projection = "".join(
        region.text
        if not region.protected
        else "".join("\n" if char == "\n" else "\r" if char == "\r" else " " for char in region.text)
        for region in document.regions
    )

    sentences: list[SentenceLedger] = []
    all_invariants: list[SemanticInvariant] = []
    for index, (start, end, sentence) in enumerate(sentence_spans(projection)):
        invariants = _sentence_invariants(sentence, start, index)
        sentences.append(
            SentenceLedger(
                index=index,
                start=start,
                end=end,
                text=text[start:end],
                invariants=invariants,
            )
        )
        all_invariants.extend(invariants)

    return SemanticLedger(
        source_text=text,
        sentences=sentences,
        invariants=all_invariants,
        protected_regions=protected,
    )

from __future__ import annotations

import math
import re
from collections import Counter

from hws.schemas.report import RhythmMetrics

WORD_RE = re.compile(r"\b[\w'-]+\b")
SENTENCE_RE = re.compile(r"(?s)(.*?)(?:[.!?]+(?=\s|$)|\Z)")
TRANSITIONS = {
    "additionally",
    "consequently",
    "furthermore",
    "however",
    "moreover",
    "nevertheless",
    "therefore",
    "thus",
}


def _words(text: str) -> list[str]:
    return WORD_RE.findall(text)


def sentence_spans(text: str) -> list[tuple[int, int, str]]:
    spans: list[tuple[int, int, str]] = []
    for match in SENTENCE_RE.finditer(text):
        sentence = match.group(0).strip()
        if _words(sentence):
            start = match.start()
            leading = len(match.group(0)) - len(match.group(0).lstrip())
            spans.append((start + leading, match.end(), sentence))
    return spans


def paragraphs(text: str) -> list[str]:
    return [block.strip() for block in re.split(r"(?:\r?\n){2,}", text) if _words(block)]


def _stddev(values: list[int]) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    return math.sqrt(sum((value - mean) ** 2 for value in values) / len(values))


def _cv(values: list[int]) -> float:
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return _stddev(values) / mean if mean else 0.0


def _opener(sentence: str) -> str:
    words = [word.lower() for word in _words(sentence)]
    return " ".join(words[:2])


def analyze_rhythm(text: str) -> RhythmMetrics:
    sentences = [item[2] for item in sentence_spans(text)]
    para = paragraphs(text)
    sentence_lengths = [len(_words(sentence)) for sentence in sentences]
    paragraph_lengths = [len(_words(block)) for block in para]

    opener_counts = Counter(_opener(sentence) for sentence in sentences if _opener(sentence))
    repeated = sum(count for count in opener_counts.values() if count >= 2)
    repeated_ratio = repeated / len(sentences) if sentences else 0.0

    transition_count = 0
    for sentence in sentences:
        words = _words(sentence.lower())
        if words and words[0] in TRANSITIONS:
            transition_count += 1
    transition_ratio = transition_count / len(sentences) if sentences else 0.0

    return RhythmMetrics(
        sentence_count=len(sentences),
        paragraph_count=len(para),
        mean_sentence_words=(sum(sentence_lengths) / len(sentence_lengths)) if sentence_lengths else 0.0,
        sentence_length_stddev=_stddev(sentence_lengths),
        sentence_length_cv=_cv(sentence_lengths),
        mean_paragraph_words=(sum(paragraph_lengths) / len(paragraph_lengths)) if paragraph_lengths else 0.0,
        paragraph_length_stddev=_stddev(paragraph_lengths),
        paragraph_length_cv=_cv(paragraph_lengths),
        repeated_opener_ratio=repeated_ratio,
        transition_opener_ratio=transition_ratio,
    )

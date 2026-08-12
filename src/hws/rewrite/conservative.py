from __future__ import annotations

import re
from dataclasses import dataclass

from hws.document.protection import segment_document
from hws.schemas.semantic import EditOperation, RewriteCandidate


@dataclass(frozen=True)
class SafeRule:
    pattern_id: str
    regex: re.Pattern[str]
    replacement: str


SAFE_RULES: tuple[SafeRule, ...] = (
    SafeRule(
        "metadiscourse.important_to_note",
        re.compile(r"\b(?:It is important to note that|It is worth noting that)\s+", re.IGNORECASE),
        "",
    ),
    SafeRule(
        "metadiscourse.worth_mentioning",
        re.compile(r"\b(?:It is worth mentioning that|It should be noted that)\s+", re.IGNORECASE),
        "",
    ),
    SafeRule(
        "chatbot.great_question",
        re.compile(r"(?:^|(?<=\n))Great question[!.]?\s*", re.IGNORECASE),
        "",
    ),
    SafeRule(
        "chatbot.hope_this_helps",
        re.compile(r"(?:^|(?<=\n))(?:I hope this helps|Hope this helps)[.!]?\s*", re.IGNORECASE),
        "",
    ),
    SafeRule(
        "formatting.final_answer",
        re.compile(r"(?m)^#{2,3}\s+Final Answer\s*\n+"),
        "",
    ),
    SafeRule(
        "formatting.humanized_version",
        re.compile(r"(?m)^#{2,3}\s+Humanized Version\s*\n+"),
        "",
    ),
)


def _apply_rules_to_editable_region(text: str) -> tuple[str, list[EditOperation]]:
    current = text
    operations: list[EditOperation] = []

    for rule in SAFE_RULES:
        rebuilt: list[str] = []
        cursor = 0
        changed = False
        for match in rule.regex.finditer(current):
            rebuilt.append(current[cursor:match.start()])
            rebuilt.append(rule.replacement)
            operations.append(
                EditOperation(
                    start=match.start(),
                    end=match.end(),
                    replacement=rule.replacement,
                    reason="Deterministic conservative cleanup.",
                    pattern_ids=[rule.pattern_id],
                )
            )
            cursor = match.end()
            changed = True
        if changed:
            rebuilt.append(current[cursor:])
            current = "".join(rebuilt)

    return current, operations


def conservative_candidate(text: str) -> RewriteCandidate:
    document = segment_document(text)
    pieces: list[str] = []

    for region in document.regions:
        if region.protected:
            pieces.append(region.text)
            continue
        rewritten, _ = _apply_rules_to_editable_region(region.text)
        pieces.append(rewritten)

    return RewriteCandidate(name="conservative", text="".join(pieces))


def unchanged_candidate(text: str) -> RewriteCandidate:
    return RewriteCandidate(name="unchanged", text=text)

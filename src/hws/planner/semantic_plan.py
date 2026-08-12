from __future__ import annotations

from hws.schemas.findings import PatternFinding
from hws.schemas.semantic import EditOperation, RewritePlan


def build_rewrite_plan(findings: list[PatternFinding]) -> RewritePlan:
    operations: list[EditOperation] = []
    for finding in findings:
        if finding.span is None or finding.scope != "span":
            continue
        operations.append(
            EditOperation(
                start=finding.span.start,
                end=finding.span.end,
                replacement="",
                reason=finding.recommended_action,
                pattern_ids=[finding.pattern_id],
            )
        )

    # The plan is advisory. Rewriters may support only a safe subset.
    operations.sort(key=lambda item: (item.start, item.end))
    return RewritePlan(operations=operations, finding_count=len(findings))

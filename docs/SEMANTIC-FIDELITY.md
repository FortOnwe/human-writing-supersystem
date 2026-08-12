# Semantic Fidelity Layer

Phase 2 introduces deterministic hard gates that sit between rewriting and candidate selection.

## Principle

A rewrite is not accepted merely because it reads better or triggers fewer writing-pattern findings.
It must also preserve protected regions and a conservative ledger of meaning-bearing invariants.

## Hard invariants

The initial deterministic ledger tracks:

- numbers, percentages, currencies and common units
- ISO-style dates
- citation markers
- explicit negation
- modality and uncertainty markers
- causal markers
- short quoted text
- conservative entity-like spans

These are intentionally conservative checks. They do not claim to solve semantic equivalence.

For numbers, dates, negation, modality and causal markers, Phase 2 also records lexical context anchors and performs one-to-one context association. This catches cases where the same token is preserved globally but silently moved to a different claim.

## Protected content

Protected Markdown regions remain a stronger invariant: their sequence, type and exact text must match.

## Candidate selection

Every rewrite competes with an unchanged baseline.

A candidate is eligible only when hard semantic validation passes. Eligible candidates are ranked by:

1. lower remaining scanner finding count
2. fewer changed tokens
3. higher finding reduction per changed token

This makes minimum intervention measurable rather than aspirational.

## Conservative rewriter

Phase 2 includes a deliberately small deterministic rewriter for transformations whose semantic risk is
low enough to test end-to-end, such as removing empty metadiscourse and copied chatbot wrappers.

General LLM rewriting is intentionally deferred until the hard-gate infrastructure is established.

# Controller

## Purpose

Coordinate the full editing pipeline while enforcing precedence rules.

## Pipeline

INPUT
→ context parse
→ fidelity freeze
→ genre selection
→ voice analysis
→ diagnostic pass
→ intervention routing
→ rewrite
→ pattern audit
→ targeted refinement
→ fidelity audit
→ final human read
→ OUTPUT

## Conflict resolution

When rules conflict, use:

1. User instruction
2. Fidelity
3. Meaning
4. Voice
5. Genre
6. Clarity
7. Naturalness
8. Pattern heuristics
9. Statistical preferences

## Rewrite stopping rule

Stop when:
- all hard fidelity gates pass
- no major unresolved writing defect remains
- genre fit is acceptable
- voice fit is acceptable when applicable
- further rewriting is unlikely to materially improve the text

Do not chase cosmetic variation.

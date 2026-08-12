# Architecture

## Pipeline

Input
→ deterministic document segmentation
→ protected-region projection
→ local pattern scanning
→ rhythm/structure analysis
→ density classification
→ evidence report
→ minimum-intervention planner
→ candidate generation
→ semantic/format/voice validation
→ candidate selection
→ targeted repair
→ final rewrite + evidence report

## Phase 1 invariants

1. Protected regions round-trip byte-for-character within Python text semantics.
2. The editable projection has exactly the same character length as the source.
3. Every span finding points back to source offsets.
4. Pattern definitions are validated before scanning.
5. Duplicate pattern IDs are rejected.
6. Structural metrics are descriptive diagnostics, not authorship probabilities.
7. Detector-oriented scores are not product truth.

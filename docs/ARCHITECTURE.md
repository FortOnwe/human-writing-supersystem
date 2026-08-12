# Architecture

Input
→ document segmentation
→ protected-region extraction
→ deterministic pattern analysis
→ voice discovery
→ minimum-intervention planning
→ candidate generation
→ semantic/format/voice validation
→ candidate selection
→ targeted repair
→ rewrite + evidence report

## Rules
1. Pattern catalog is a single source of truth.
2. Protected regions are never rewritten by default.
3. Hard validation failures veto candidates.
4. Conservative mode edits only justified spans.
5. Independent judging is preferred.
6. Detector scores are diagnostics only.

# Evaluation

## Core dimensions
- semantic fidelity: 30%
- blind human preference: 25%
- voice fidelity: 20%
- pattern reduction: 15%
- readability and format integrity: 10%

Track intervention efficiency separately:
- changed-token percentage
- edit distance
- quality gain per changed token

## Source strata
- human-first
- mixed
- generated-first

Always include unchanged input as Baseline 0.

## Hard failures
- changed protected literal
- fabricated citation/entity/quantitative claim
- changed negation or causal relation
- corrupted code/table/frontmatter

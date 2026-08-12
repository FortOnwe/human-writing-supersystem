# Pattern Taxonomy

Patterns are evidence-bearing diagnostics, not universal bans.

## Canonical fields

- `id`
- `family`
- `severity`
- `description`
- `detection`
- `false_positive_guards`
- `guard_regexes`
- `rewrite_guidance`
- `examples`

## Detection types

### phrase
Literal, case-insensitive phrase matching with optional minimum occurrence count.

### regex
Validated regular expressions for bounded syntactic or discourse patterns.

### lexicon_density
A local window must contain enough terms, including a minimum number of distinct terms. This avoids
treating one domain-appropriate word as a defect.

### structural
Document-level metrics such as sentence-length CV, paragraph-length CV, repeated opener ratio, and
formal-transition opener ratio.

## Guardrails

`guard_regexes` are executable local-context suppressors. They are intentionally narrow. Descriptive
`false_positive_guards` remain documentation for cases requiring semantic or genre judgment.

The scanner never scans protected regions.

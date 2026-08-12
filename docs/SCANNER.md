# Scanner MVP

Phase 1 makes the scanner a deterministic evidence layer rather than a phrase blacklist.

## Protected regions

HWS protects, by default:
- YAML-style frontmatter
- fenced code blocks using backticks or tildes
- inline code
- Markdown tables
- blockquotes
- Markdown inline links
- reference links and link definitions
- citation/footnote markers and footnote definitions
- URLs
- template variables
- explicit HWS preserve regions

Preserve directives:

```html
<!-- hws:preserve:start -->
This region is immutable.
<!-- hws:preserve:end -->
```

or:

```html
<!-- hws:preserve -->immutable<!-- /hws:preserve -->
```

## Detection modes

The canonical YAML catalog supports:
- phrase
- regex
- lexicon-density
- structural

Every local hit has a source span, exact evidence, confidence, rationale, and rewrite guidance.

## Density

The scanner computes a weighted diagnostic density per 1,000 editable words. This is an editing
signal, not an authorship probability.

## CLI

```bash
hws scan draft.md
hws scan draft.md --json
hws scan draft.md --json -o report.json
hws roundtrip-check draft.md
hws catalog-check
```

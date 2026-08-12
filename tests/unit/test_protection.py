from __future__ import annotations

import pytest

from hws.document.projection import editable_projection
from hws.document.protection import segment_document
from hws.document.roundtrip import reconstruct


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("---\ntitle: Demo\n---\nBody.", "frontmatter"),
        ("```python\nprint('x')\n```\nBody.", "code_fence"),
        ("~~~\ntext\n~~~\nBody.", "code_fence"),
        ("Use `inline code` here.", "inline_code"),
        ("See https://example.com/docs now.", "url"),
        ("Read [the docs](https://example.com).", "markdown_link"),
        ("Read [the docs][docs].", "reference_link"),
        ("[docs]: https://example.com\nBody.", "link_definition"),
        ("Claim [@smith2024] here.", "citation"),
        ("Claim [1] here.", "citation"),
        ("[^1]: Footnote text.\nBody.", "footnote"),
        ("> quoted line\n> second line\n\nBody.", "blockquote"),
        ("| A | B |\n|---|---|\n| 1 | 2 |\n\nBody.", "table"),
        ("Hello {{USER_NAME}}.", "template_variable"),
        ("Hello ${USER_NAME}.", "template_variable"),
        ("<!-- hws:preserve:start -->keep this<!-- hws:preserve:end -->", "preserve"),
    ],
)
def test_expected_regions_are_protected(text: str, kind: str) -> None:
    document = segment_document(text)
    assert reconstruct(document) == text
    assert any(region.kind == kind and region.protected for region in document.regions)


def test_nested_url_is_absorbed_by_markdown_link() -> None:
    text = "Read [docs](https://example.com/path)."
    document = segment_document(text)
    kinds = [region.kind for region in document.regions if region.protected]
    assert kinds == ["markdown_link"]


def test_code_fence_absorbs_patterns_inside_it() -> None:
    text = "```text\nhttps://example.com `code` {{NAME}}\n```\n"
    document = segment_document(text)
    kinds = [region.kind for region in document.regions if region.protected]
    assert kinds == ["code_fence"]


def test_projection_preserves_length_and_newlines() -> None:
    text = "Before `code`\nAfter."
    document = segment_document(text)
    projection = editable_projection(document)
    assert len(projection) == len(text)
    assert projection.count("\n") == text.count("\n")
    assert "code" not in projection

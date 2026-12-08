from __future__ import annotations

import zlib
from pathlib import Path

import pytest

import extract_pdf_links as epl


@pytest.mark.parametrize(
    "uri,expected",
    [
        ("https://app.clickup.com/t/abc123", "clickup"),
        ("https://gitlab.example.com/org/repo/-/merge_requests/12", "gitlab"),
        ("https://github.com/DikDns/upi-rpl-laporan-magang/pull/1", "github"),
        ("https://company.atlassian.net/browse/PROJ-42", "jira"),
        ("https://linear.app/team/issue/ENG-10", "linear"),
        ("https://www.notion.so/my-page-1234", "notion"),
        ("https://www.figma.com/file/xyz/Design-System", "figma"),
        ("https://docs.google.com/document/d/123", "google"),
        ("mailto:student@upi.edu", "email"),
        ("https://example.org/docs", "other"),
    ],
)
def test_classify_all_kinds(uri: str, expected: str) -> None:
    assert epl.classify(uri) == expected


def test_extract_handles_escaped_parens_and_flate_streams(tmp_path: Path) -> None:
    raw_part = b"%PDF-1.4\n/URI (https://en.wikipedia.org/wiki/Python_\\(programming_language\\))\n"
    compressed = zlib.compress(
        b"/URI (https://github.com/org/repo/blob/main/file\\(1\\).py)"
    )
    pdf_bytes = raw_part + b"stream\n" + compressed + b"\nendstream\n"
    pdf_file = tmp_path / "links.pdf"
    pdf_file.write_bytes(pdf_bytes)

    uris = epl.extract(pdf_file)
    assert "https://en.wikipedia.org/wiki/Python_(programming_language)" in uris
    assert "https://github.com/org/repo/blob/main/file(1).py" in uris

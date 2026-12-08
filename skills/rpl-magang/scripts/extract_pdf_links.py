#!/usr/bin/env python3
"""
Extract hyperlink annotations (URIs) embedded in a PDF — e.g. a logbook
exported from ClickUp/Notion/Docs where each entry links to a Merge Request,
task, or doc. Dependency-free: scans raw + zlib-inflated streams for
`/URI (...)`, so it works without pdfplumber/pypdf installed.

Usage:
  python extract_pdf_links.py --pdf "Logbook.pdf"
  python extract_pdf_links.py --pdf "Logbook.pdf" --only clickup,gitlab

Output (stdout): JSON {success, count, links:[{uri, kind}]}
  kind in {clickup, gitlab, github, jira, linear, notion, figma, google, email, other}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zlib
from pathlib import Path

_URI_RE = re.compile(rb"/URI\s*\(((?:\\.|[^\\)])*)\)")


def _unescape_pdf_string(raw: bytes) -> str:
    text = raw.decode("latin1", "replace")
    return re.sub(r"\\([()\\])", r"\1", text)


def classify(uri: str) -> str:
    u = uri.lower().strip()
    if u.startswith("mailto:"):
        return "email"
    if "clickup.com" in u:
        return "clickup"
    if "gitlab" in u:
        return "gitlab"
    if "github.com" in u or "githubusercontent.com" in u:
        return "github"
    if "atlassian.net" in u or "/jira" in u or "jira." in u:
        return "jira"
    if "linear.app" in u:
        return "linear"
    if "notion.so" in u or "notion.site" in u:
        return "notion"
    if "figma.com" in u:
        return "figma"
    if "docs.google.com" in u or "drive.google.com" in u or "sheets.google.com" in u:
        return "google"
    return "other"


def extract(pdf_path: Path) -> list[str]:
    data = pdf_path.read_bytes()
    uris: set[str] = set()
    for m in _URI_RE.finditer(data):
        uris.add(_unescape_pdf_string(m.group(1)))
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            inflated = zlib.decompress(m.group(1))
        except Exception:
            continue
        for mm in _URI_RE.finditer(inflated):
            uris.add(_unescape_pdf_string(mm.group(1)))
    return sorted(uris)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True)
    ap.add_argument(
        "--only",
        default="",
        help="comma-separated kinds to keep (e.g. clickup,gitlab,github)",
    )
    args = ap.parse_args()

    pdf = Path(args.pdf).expanduser()
    if not pdf.exists():
        print(json.dumps({"success": False, "error": f"Not found: {pdf}"}))
        sys.exit(1)

    keep = {k.strip() for k in args.only.split(",") if k.strip()}
    links = [{"uri": u, "kind": classify(u)} for u in extract(pdf)]
    if keep:
        links = [lnk for lnk in links if lnk["kind"] in keep]
    print(
        json.dumps(
            {"success": True, "count": len(links), "links": links},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()

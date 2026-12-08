#!/usr/bin/env python3
"""
Generate a PKS (Perjanjian Kerja Sama) DOCX by filling the official UPI
template's {{TOKEN}} placeholders.

The legal text (all pasal, the PIHAK KESATU / UPI side) stays verbatim;
only the partner-specific {{TOKEN}} placeholders are filled.

Usage:
  python generate_pks.py --data data.json --output PKS_Company.docx [--template tpl.docx]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

from common import (
    date_to_terbilang_id,
    ensure_parent_dir,
    get_assets_dir,
    load_config,
    versioned_path,
)

TOKENS: dict[str, str] = {
    "partner_org_upper": "PARTNER_ORG_UPPER",
    "partner_org_sub": "PARTNER_ORG_SUB",
    "partner_org": "PARTNER_ORG",
    "partner_rep_name": "PARTNER_REP_NAME",
    "partner_rep_title": "PARTNER_REP_TITLE",
    "partner_address": "PARTNER_ADDRESS",
    "partner_phone": "PARTNER_PHONE",
    "partner_fax": "PARTNER_FAX",
    "partner_email": "PARTNER_EMAIL",
    "partner_region": "PARTNER_REGION",
    "date_hari": "DATE_HARI",
    "date_tgl_word": "DATE_TGL_WORD",
    "date_bulan": "DATE_BULAN",
    "date_tahun_word": "DATE_TAHUN_WORD",
    "date_numeric": "DATE_NUMERIC",
}

_LEFTOVER_TOKEN_RE = re.compile(r"\{\{[A-Za-z0-9_]+\}\}")


def resolve_template(cli_template: str | None, config: dict[str, Any]) -> Path:
    if cli_template:
        return Path(cli_template).expanduser()
    cfg = config.get("pks_template_path")
    if cfg:
        return Path(cfg).expanduser()
    return get_assets_dir() / "pks_template.docx"


def _iter_table_paragraphs(table: Any) -> Iterable[Any]:
    """Yield all paragraphs inside a table, including nested tables."""
    seen_cells: set[Any] = set()
    for row in table.rows:
        for cell in row.cells:
            if cell._tc in seen_cells:
                continue
            seen_cells.add(cell._tc)
            for p in cell.paragraphs:
                yield p
            for nested in cell.tables:
                yield from _iter_table_paragraphs(nested)


def _iter_all_paragraphs(doc: Any) -> Iterable[Any]:
    """Yield every paragraph in body, tables (incl. nested), headers, and footers."""
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        yield from _iter_table_paragraphs(t)

    seen_hf: set[Any] = set()
    for sec in doc.sections:
        for hf in (
            sec.header,
            sec.first_page_header,
            sec.even_page_header,
            sec.footer,
            sec.first_page_footer,
            sec.even_page_footer,
        ):
            if hf is None:
                continue
            if hf._element in seen_hf:
                continue
            seen_hf.add(hf._element)
            for p in hf.paragraphs:
                yield p
            for t in hf.tables:
                yield from _iter_table_paragraphs(t)


def fill_runs(paragraphs: Iterable[Any], repl: dict[str, str]) -> int:
    """Replace {{TOKEN}} substrings in each paragraph.

    First performs per-run replacement (preserving exact run formatting).
    If a paragraph still contains '{{' across split runs, collapses the
    matching span in the first run of the paragraph while preserving its
    formatting and clearing subsequent runs.
    """
    n = 0
    for para in paragraphs:
        for run in para.runs:
            if "{{" not in run.text:
                continue
            new = run.text
            for token, value in repl.items():
                if token in new:
                    count = new.count(token)
                    new = new.replace(token, value)
                    n += count
            if new != run.text:
                run.text = new

        # Split-run fallback: check concatenated paragraph text
        if para.runs:
            full = "".join(r.text for r in para.runs)
            if "{{" in full:
                updated = full
                replaced_here = 0
                for token, value in repl.items():
                    if token in updated:
                        count = updated.count(token)
                        updated = updated.replace(token, value)
                        replaced_here += count
                if replaced_here > 0:
                    para.runs[0].text = updated
                    for r in para.runs[1:]:
                        r.text = ""
                    n += replaced_here
    return n


def build_replacements(data: dict[str, Any]) -> dict[str, str]:
    """Build {{TOKEN}} -> value map, auto-deriving Indonesian terbilang dates
    from optional `date_iso` (manual date fields override when provided)."""
    merged: dict[str, Any] = dict(data)
    date_iso = merged.get("date_iso")
    if date_iso is not None and str(date_iso).strip():
        derived = date_to_terbilang_id(str(date_iso).strip())
        for k, v in derived.items():
            if not str(merged.get(k) or "").strip():
                merged[k] = v

    repl: dict[str, str] = {}
    for key, token in TOKENS.items():
        repl["{{" + token + "}}"] = str(merged.get(key, "") or "")
    return repl


def fill_template(template: Path, data: dict[str, Any], output_path: Path) -> dict[str, Any]:
    from docx import Document

    if not template.exists():
        raise FileNotFoundError(f"Template not found: {template}")

    repl = build_replacements(data)
    doc = Document(str(template))

    all_paras = list(_iter_all_paragraphs(doc))
    replaced_count = fill_runs(all_paras, repl)

    # Scan for any leftover unreplaced tokens
    leftover: set[str] = set()
    for p in all_paras:
        text = "".join(r.text for r in p.runs) if p.runs else p.text
        for m in _LEFTOVER_TOKEN_RE.findall(text):
            leftover.add(m)

    warnings: list[str] = []
    if replaced_count == 0:
        warnings.append("No {{TOKEN}} placeholders were replaced in the template.")
    if leftover:
        warnings.append(
            f"Unreplaced placeholders remaining: {', '.join(sorted(leftover))}"
        )

    ensure_parent_dir(output_path)
    output_path = versioned_path(output_path)
    doc.save(str(output_path))
    return {
        "output": output_path,
        "replaced_count": replaced_count,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--template", default=None)
    args = parser.parse_args()

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    config = load_config()
    template = resolve_template(args.template, config)

    try:
        res = fill_template(template, data, Path(args.output).expanduser())
    except FileNotFoundError as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(3)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)

    print(
        json.dumps(
            {
                "success": True,
                "output": str(res["output"]),
                "template": str(template),
                "replaced_count": res["replaced_count"],
                "warnings": res["warnings"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()

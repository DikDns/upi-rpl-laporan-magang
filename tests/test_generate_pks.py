from __future__ import annotations

import re
import zipfile
from pathlib import Path

import pytest
from docx import Document

import generate_pks as gpks


def test_bundled_pks_template_has_zero_highlights_and_15_tokens(assets_dir: Path) -> None:
    tpl = assets_dir / "pks_template.docx"
    assert tpl.exists()
    with zipfile.ZipFile(tpl, "r") as z:
        xml = z.read("word/document.xml").decode("utf-8")
    highlights = re.findall(r"<w:highlight\b[^/>]*/?>", xml)
    tokens = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", xml)))
    assert len(highlights) == 0
    assert len(tokens) == 15


def test_pks_fill_bundled_template_with_date_iso_and_override(
    assets_dir: Path, tmp_path: Path
) -> None:
    data = {
        "partner_org_upper": "PT CONTOH TEKNOLOGI",
        "partner_org_sub": "",
        "partner_org": "PT Contoh Teknologi",
        "partner_rep_name": "BUDI HARTONO",
        "partner_rep_title": "Direktur",
        "partner_address": "Jl. Merdeka No. 10, Bandung",
        "partner_phone": "022-1234567",
        "partner_fax": "-",
        "partner_email": "info@contoh.id",
        "partner_region": "Bandung",
        "date_iso": "2026-06-01",
        "date_hari": "Selasa",  # manual override
    }

    res = gpks.fill_template(
        assets_dir / "pks_template.docx",
        data,
        tmp_path / "nested" / "PKS_Contoh.docx",
    )
    assert res["output"].exists()
    assert res["replaced_count"] > 0
    assert res["warnings"] == []

    with zipfile.ZipFile(res["output"], "r") as z:
        xml = z.read("word/document.xml").decode("utf-8")
    assert "{{" not in xml
    assert "PT CONTOH TEKNOLOGI" in xml
    assert "Selasa" in xml  # override applied
    assert "Dua Ribu Dua Puluh Enam" in xml  # auto-derived from date_iso
    assert "01-06-2026" in xml


def test_pks_split_run_nested_table_header_footer_and_warnings(tmp_path: Path) -> None:
    tpl_path = tmp_path / "custom_tpl.docx"
    doc = Document()

    # Split run in body
    p = doc.add_paragraph()
    p.add_run("Mitra: {{PARTNER_")
    p.add_run("ORG}} dan {{UNKNOWN_TOKEN}}")

    # Header & footer tokens
    doc.sections[0].header.paragraphs[0].add_run("Header {{PARTNER_ORG_UPPER}}")
    doc.sections[0].footer.paragraphs[0].add_run("Footer {{DATE_NUMERIC}}")

    # Nested table token
    outer = doc.add_table(rows=1, cols=1)
    inner = outer.cell(0, 0).add_table(rows=1, cols=1)
    inner.cell(0, 0).paragraphs[0].add_run("Rep: {{PARTNER_REP_NAME}}")

    doc.save(str(tpl_path))

    res = gpks.fill_template(
        tpl_path,
        {
            "partner_org": "PT Maju",
            "partner_org_upper": "PT MAJU",
            "partner_rep_name": "SITI",
            "date_iso": "2026-06-01",
        },
        tmp_path / "out.docx",
    )
    assert res["replaced_count"] == 4
    assert any("{{UNKNOWN_TOKEN}}" in w for w in res["warnings"])

    out_doc = Document(str(res["output"]))
    assert "PT Maju" in out_doc.paragraphs[0].text
    assert "PT MAJU" in out_doc.sections[0].header.paragraphs[0].text
    assert "01-06-2026" in out_doc.sections[0].footer.paragraphs[0].text
    assert "SITI" in out_doc.tables[0].cell(0, 0).tables[0].cell(0, 0).paragraphs[0].text


def test_pks_invalid_date_iso_raises(assets_dir: Path, tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        gpks.fill_template(
            assets_dir / "pks_template.docx",
            {"date_iso": "2026-99-99"},
            tmp_path / "bad.docx",
        )

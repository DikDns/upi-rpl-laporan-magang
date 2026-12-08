from __future__ import annotations

from pathlib import Path

from docx import Document

import generate_logbook as glb


def test_logbook_weeks_bold_italic_code_blank_periode_and_null_safe(tmp_path: Path) -> None:
    data = {
        "nama_mahasiswa": "Budi Santoso",
        "nim": "2201234",
        "nama_mitra": None,
        "nama_penyelia": "Rina",
        "weeks": [
            {
                "label": "Pekan 1",
                "periode": "",
                "entries": [
                    {
                        "tanggal": "Senin, 2 Juni 2026",
                        "items": [
                            "Memperbaiki **bug kritis** pada *payment service* dengan `pytest`.",
                            None,
                        ],
                    }
                ],
            },
            {
                "label": "Pekan 2",
                "periode": "9 - 13 Juni 2026",
                "entries": [
                    {"tanggal": None, "uraian_aktivitas": None},
                ],
            },
        ],
    }

    out = glb.generate(data, {}, tmp_path / "nested" / "Logbook.docx")
    assert out.exists()

    doc = Document(str(out))
    paras = [p.text for p in doc.paragraphs]
    assert "Pekan 1" in paras
    assert not any("Pekan 1 ()" in p for p in paras)
    assert "Pekan 2 (9 - 13 Juni 2026)" in paras

    # Verify bold, italic, and monospace runs inside the uraian cell
    activity_table = doc.tables[1]
    uraian_runs = activity_table.rows[1].cells[2].paragraphs[0].runs
    assert any(r.bold and "bug kritis" in r.text for r in uraian_runs)
    assert any(r.italic and "payment service" in r.text for r in uraian_runs)
    assert any(r.font.name == "Courier New" and "pytest" in r.text for r in uraian_runs)

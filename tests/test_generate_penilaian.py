from __future__ import annotations

from pathlib import Path

from docx import Document

import generate_penilaian as gp


def test_penilaian_prefilled_posisi_and_program_subtitle(tmp_path: Path) -> None:
    data = {
        "nama_penyelia": "Andi Wijaya",
        "nama_institusi": "PT Contoh Teknologi",
        "nama_mahasiswa": "Budi Santoso",
        "nim": "2201234",
        "waktu_pelaksanaan": "Februari - Juni 2026",
        "posisi_penyelia": "Lead Software Engineer",
        "tempat_tanggal": "Bandung, 1 Juni 2026",
        "nilai": {str(i): 90 for i in range(1, 11)},
    }
    cfg = {"program_subtitle": "MBKM Magang Riset Custom"}

    out = gp.generate(data, cfg, tmp_path / "nested" / "Penilaian.docx")
    assert out.exists()

    doc = Document(str(out))
    texts = [p.text for p in doc.paragraphs]
    assert any("MBKM Magang Riset Custom" in t for t in texts)
    assert "Lead Software Engineer" in texts

    # Verify Jumlah = 900, Rata-rata = 90.0
    score_tbl = doc.tables[1]
    assert score_tbl.rows[-2].cells[1].text == "Jumlah"
    assert score_tbl.rows[-2].cells[2].text == "900"
    assert score_tbl.rows[-1].cells[1].text == "Rata-rata"
    assert score_tbl.rows[-1].cells[2].text == "90.0"


def test_penilaian_blank_and_null_safe(tmp_path: Path) -> None:
    data = {
        "nama_penyelia": None,
        "nama_institusi": None,
        "nama_mahasiswa": None,
        "nim": None,
        "waktu_pelaksanaan": None,
        "posisi_penyelia": None,
        "tempat_tanggal": None,
        "nilai": None,
    }
    out = gp.generate(data, {}, tmp_path / "Blank.docx")
    assert out.exists()
    doc = Document(str(out))
    score_tbl = doc.tables[1]
    assert score_tbl.rows[-2].cells[2].text == ""
    assert score_tbl.rows[-1].cells[2].text == ""

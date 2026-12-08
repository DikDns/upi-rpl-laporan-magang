from __future__ import annotations

import builtins
import json
import subprocess
import sys
from pathlib import Path

import pytest

import init_pedoman


SAMPLE_PEDOMAN = """
HALAMAN JUDUL
LEMBAR PENGESAHAN
KATA PENGANTAR
DAFTAR ISI
DAFTAR TABEL
DAFTAR GAMBAR

Format penulisan memakai Arial 11 pt, margin 4 cm dari tepi kiri, 3 cm dari tepi atas,
3 cm dari tepi bawah, 3 cm dari tepi kanan, dengan gaya sitasi APA.

Bagian Isi
Bab I PENDAHULUAN
1.1 Latar Belakang
1.2 Tujuan
Bab IX EVALUASI LANJUTAN
9.1 Analisis Metrik
Bab XII PENUTUP AKHIR
12.1 Kesimpulan Akhir
Bagian Akhir
Daftar Pustaka
Lampiran

Komponen Penilaian
1. Aspek teknis
2. Aspek kolaborasi
Tata Tertib
1. Wajib hadir tepat waktu
"""


def test_extract_structure_supports_roman_up_to_xii() -> None:
    struct = init_pedoman.extract_structure(SAMPLE_PEDOMAN)
    isi = struct["bagian_isi"]
    assert "babI" in isi
    assert "babIX" in isi
    assert "babXII" in isi
    assert isi["babIX"]["sections"] == [{"number": "9.1", "title": "Analisis Metrik"}]
    assert isi["babXII"]["sections"] == [{"number": "12.1", "title": "Kesimpulan Akhir"}]
    assert "Daftar Pustaka" in struct["bagian_akhir"]
    assert "Lampiran" in struct["bagian_akhir"]


def test_build_config_includes_program_subtitle(tmp_path: Path) -> None:
    dummy = tmp_path / "pedoman.pdf"
    dummy.write_bytes(b"%PDF-1.4\n")
    cfg = init_pedoman.build_config(dummy, SAMPLE_PEDOMAN)
    assert cfg["program_subtitle"] == init_pedoman.DEFAULT_PROGRAM_SUBTITLE
    assert cfg["formatting"]["font"] == "Arial"
    assert cfg["formatting"]["font_size_body"] == 11
    assert cfg["assessment_criteria"] == ["Aspek teknis", "Aspek kolaborasi"]


def test_cli_missing_file_exits_1(scripts_dir: Path, tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, str(scripts_dir / "init_pedoman.py"), "--pdf", str(tmp_path / "nope.pdf")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert "error" in json.loads(proc.stdout)


def test_cli_unreadable_pdf_exits_2(scripts_dir: Path, tmp_path: Path) -> None:
    bad_pdf = tmp_path / "corrupt.pdf"
    bad_pdf.write_bytes(b"not a valid pdf")
    proc = subprocess.run(
        [sys.executable, str(scripts_dir / "init_pedoman.py"), "--pdf", str(bad_pdf)],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert json.loads(proc.stdout)["error"] == "pdf_parse_failed"


def test_missing_pdfplumber_raises_and_exits_3(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    dummy = tmp_path / "sample.pdf"
    dummy.write_bytes(b"%PDF-1.4\n")

    real_import = builtins.__import__

    def fake_import(name: str, *args, **kwargs):
        if name == "pdfplumber":
            raise ImportError("No module named 'pdfplumber'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    monkeypatch.setattr(sys, "argv", ["init_pedoman.py", "--pdf", str(dummy)])

    with pytest.raises(SystemExit) as exc:
        init_pedoman.main()
    assert exc.value.code == 3
    out = json.loads(capsys.readouterr().out)
    assert out["error"] == "pdfplumber_not_installed"

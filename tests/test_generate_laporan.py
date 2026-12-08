from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
from docx import Document
from docx.oxml.ns import qn
from PIL import Image

import generate_laporan as gl


def _make_png(path: Path, width: int, height: int, dpi: tuple[int, int] = (96, 96)) -> Path:
    img = Image.new("RGB", (width, height), color=(100, 150, 200))
    img.save(str(path), format="PNG", dpi=dpi)
    return path


def _footer_has_page_field(section) -> bool:
    xml = section.footer._element.xml
    return "PAGE" in xml


def test_full_compile_page_numbering_seq_and_dynamic_order(tmp_path: Path) -> None:
    sec_dir = tmp_path / "draft"
    sec_dir.mkdir()
    img_path = _make_png(sec_dir / "shot.png", 800, 600)

    (sec_dir / "cover.md").write_text("nama: Budi\nnim: 2201234\ntahun: 2026\n", encoding="utf-8")
    (sec_dir / "lembar-pengesahan.md").write_text(
        "dosen_pembimbing: Dr. Andi\npenyelia: Rina\nkaprodi: Dr. Siti\nkaprodi_nip: 19800101\n",
        encoding="utf-8",
    )
    (sec_dir / "kata-pengantar.md").write_text(
        "# KATA PENGANTAR\n\nPuji syukur.\n\n[SIGN]\nBandung, Juni 2026\nPenulis,\n\n\nBudi\n[/SIGN]\n",
        encoding="utf-8",
    )
    (sec_dir / "bab1.md").write_text("# BAB I: PENDAHULUAN\n\nIsi bab 1.\n", encoding="utf-8")
    (sec_dir / "bab2.md").write_text("# BAB II - PROFIL MITRA\n\nIsi bab 2.\n", encoding="utf-8")
    (sec_dir / "bab10.md").write_text(
        "# EVALUASI LANJUTAN\n\n"
        "Tabel: Metrik Kinerja\n\n"
        "| Metrik | Nilai |\n"
        "|--------|-------|\n"
        "| Latency | 120ms |\n\n"
        f"![Tangkapan layar]({img_path.name})\n",
        encoding="utf-8",
    )
    (sec_dir / "daftar-pustaka.md").write_text(
        "# DAFTAR PUSTAKA\n\nPressman, R. (2020). _Software Engineering_.\n",
        encoding="utf-8",
    )
    (sec_dir / "lampiran.md").write_text("# LAMPIRAN\n\nDokumen pendukung.\n", encoding="utf-8")

    cfg = {"program_subtitle": "MBKM Custom Subtitle 2026"}
    out = gl.compile_sections(sec_dir, tmp_path / "nested" / "Laporan.pdf", cfg)

    # Extension forced to .docx and parent dir created
    assert out.suffix == ".docx"
    assert out.exists()

    doc = Document(str(out))
    assert len(doc.sections) == 3

    # Cover: no footer PAGE field
    assert not _footer_has_page_field(doc.sections[0])

    # Front matter: lowerRoman start=1 + PAGE footer
    pg1 = doc.sections[1]._sectPr.find(qn("w:pgNumType"))
    assert pg1 is not None
    assert pg1.get(qn("w:fmt")) == "lowerRoman"
    assert pg1.get(qn("w:start")) == "1"
    assert _footer_has_page_field(doc.sections[1])

    # Body: decimal start=1 + PAGE footer
    pg2 = doc.sections[2]._sectPr.find(qn("w:pgNumType"))
    assert pg2 is not None
    assert pg2.get(qn("w:fmt")) == "decimal"
    assert pg2.get(qn("w:start")) == "1"
    assert _footer_has_page_field(doc.sections[2])

    # Verify SEQ captions have \s 1
    with zipfile.ZipFile(out, "r") as z:
        xml = z.read("word/document.xml").decode("utf-8")
    assert r"SEQ Gambar \* ARABIC \s 1" in xml
    assert r"SEQ Tabel \* ARABIC \s 1" in xml

    # Dynamic numeric order: BAB I -> BAB II -> BAB X -> DAFTAR PUSTAKA -> LAMPIRAN
    h1_texts = [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]
    idx_b1 = next(i for i, t in enumerate(h1_texts) if "BAB I" in t and "PENDAHULUAN" in t)
    idx_b2 = next(i for i, t in enumerate(h1_texts) if "BAB II" in t and "PROFIL MITRA" in t)
    idx_b10 = next(i for i, t in enumerate(h1_texts) if "BAB X" in t and "EVALUASI LANJUTAN" in t)
    idx_dp = next(i for i, t in enumerate(h1_texts) if "DAFTAR PUSTAKA" in t)
    idx_lamp = next(i for i, t in enumerate(h1_texts) if "LAMPIRAN" in t)
    assert idx_b1 < idx_b2 < idx_b10 < idx_dp < idx_lamp

    # Duplicate BAB prefix stripped cleanly
    assert "BAB I\nBAB I" not in h1_texts[idx_b1]
    assert "BAB II\nBAB II" not in h1_texts[idx_b2]

    # Custom program_subtitle present in both cover and lembar pengesahan
    all_text = "\n".join(p.text for p in doc.paragraphs)
    assert all_text.count("MBKM Custom Subtitle 2026") >= 2

    # Signature table [SIGN] fits within 14cm (left=8cm, right=6cm)
    sign_tables = [t for t in doc.tables if len(t.columns) == 2 and len(t.rows) == 1]
    assert sign_tables
    grid_cols = sign_tables[0]._tbl.findall(f".//{qn('w:gridCol')}")
    total_twips = sum(int(gc.get(qn("w:w"))) for gc in grid_cols)
    # 14cm ≈ 7937 twips (allow small rounding tolerance)
    assert 7900 <= total_twips <= 7960


def test_missing_cover_gives_front_roman_footer(tmp_path: Path) -> None:
    sec_dir = tmp_path / "nocover"
    sec_dir.mkdir()
    (sec_dir / "kata-pengantar.md").write_text("# KATA PENGANTAR\n\nHalo.\n", encoding="utf-8")
    (sec_dir / "bab1.md").write_text("# PENDAHULUAN\n\nIsi.\n", encoding="utf-8")

    out = gl.compile_sections(sec_dir, tmp_path / "NoCover.docx", {})
    doc = Document(str(out))
    assert len(doc.sections) == 2

    # sects[0] is front matter -> lowerRoman start=1 + PAGE footer
    pg0 = doc.sections[0]._sectPr.find(qn("w:pgNumType"))
    assert pg0 is not None and pg0.get(qn("w:fmt")) == "lowerRoman" and pg0.get(qn("w:start")) == "1"
    assert _footer_has_page_field(doc.sections[0])

    # sects[1] is body -> decimal start=1 + PAGE footer
    pg1 = doc.sections[1]._sectPr.find(qn("w:pgNumType"))
    assert pg1 is not None and pg1.get(qn("w:fmt")) == "decimal" and pg1.get(qn("w:start")) == "1"
    assert _footer_has_page_field(doc.sections[1])


def test_empty_sections_dir_raises_and_cli_fails(scripts_dir: Path, tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    (empty / "scratch_notes.md").write_text("unrelated", encoding="utf-8")

    with pytest.raises(ValueError):
        gl.compile_sections(empty, tmp_path / "out.docx", {})

    proc = subprocess.run(
        [
            sys.executable,
            str(scripts_dir / "generate_laporan.py"),
            "--sections-dir",
            str(empty),
            "--output",
            str(tmp_path / "out.docx"),
            "--also",
            "",
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "error" in json.loads(proc.stdout)


def test_fenced_code_blocks_and_inline_pipe_guard(tmp_path: Path) -> None:
    sec_dir = tmp_path / "code"
    sec_dir.mkdir()
    (sec_dir / "bab1.md").write_text(
        "# PENDAHULUAN\n\n"
        "Gunakan operator A | B untuk memilih opsi.\n\n"
        "```python\n"
        "# Ini komentar, bukan Heading 1\n"
        "x = a | b\n"
        "```\n\n"
        "~~~\n"
        "# Juga bukan Heading 1\n"
        "Tabel: Bukan caption tabel\n"
        "![Bukan gambar](fake.png)\n"
        "~~~\n",
        encoding="utf-8",
    )

    assert gl.scan_has_tables(sec_dir) is False
    assert gl.scan_has_images(sec_dir) is False

    out = gl.compile_sections(sec_dir, tmp_path / "Code.docx", {})
    doc = Document(str(out))
    # Zero tables created from prose inline '|' or code block '|'
    assert len(doc.tables) == 0
    # No Heading 1 for '# Ini komentar' or '# Juga bukan Heading 1'
    h1s = [p.text for p in doc.paragraphs if p.style.name == "Heading 1"]
    assert not any("Ini komentar" in h for h in h1s)
    assert not any("Juga bukan" in h for h in h1s)
    # Code lines rendered in Courier New
    code_runs = [r for p in doc.paragraphs for r in p.runs if r.font.name == "Courier New"]
    assert any("# Ini komentar" in r.text for r in code_runs)


def test_pillow_image_sizing_no_upscale_and_portrait_cap(tmp_path: Path) -> None:
    tiny = _make_png(tmp_path / "tiny.png", 60, 60, dpi=(96, 96))
    portrait = _make_png(tmp_path / "portrait.png", 400, 2000, dpi=(96, 96))
    wide = _make_png(tmp_path / "wide.png", 2000, 1000, dpi=(96, 96))

    tiny_w = gl._compute_image_width_cm(tiny)
    assert tiny_w < 3.0  # ~1.59 cm, definitely not upscaled to 14cm

    port_w = gl._compute_image_width_cm(portrait)
    port_h = port_w * (2000 / 400)
    assert port_h <= gl.IMG_MAX_HEIGHT_CM + 0.01

    wide_w = gl._compute_image_width_cm(wide)
    assert abs(wide_w - gl.IMG_MAX_WIDTH_CM) < 0.01

    # Respects dynamic max_width_cm (e.g. wider margins)
    narrow_w = gl._compute_image_width_cm(wide, max_width_cm=10.0)
    assert abs(narrow_w - 10.0) < 0.01

    # EXIF orientation=6 (90° rotated): raw 2000x400 becomes 400x2000 portrait
    from PIL import Image

    rot_path = tmp_path / "exif_rot.jpg"
    im = Image.new("RGB", (2000, 400), color=(0, 128, 255))
    exif = im.getexif()
    exif[274] = 6  # Rotate 90 CW -> portrait 400x2000
    im.save(rot_path, format="JPEG", exif=exif, dpi=(96, 96))
    rot_w = gl._compute_image_width_cm(rot_path)
    assert rot_w * (2000 / 400) <= gl.IMG_MAX_HEIGHT_CM + 0.01
    src = gl._load_oriented_image_source(rot_path)
    assert hasattr(src, "read")  # transposed BytesIO returned for orientation != 1


def test_scan_includes_lampiran(tmp_path: Path) -> None:
    sec_dir = tmp_path / "lamp"
    sec_dir.mkdir()
    (sec_dir / "bab1.md").write_text("# PENDAHULUAN\n\nTeks biasa.\n", encoding="utf-8")
    (sec_dir / "lampiran.md").write_text(
        "# LAMPIRAN\n\nTabel: Lampiran Data\n\n![Foto](img.png)\n",
        encoding="utf-8",
    )
    assert gl.scan_has_tables(sec_dir) is True
    assert gl.scan_has_images(sec_dir) is True


def test_convert_with_libreoffice_cleans_up_temp_dirs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    created: list[Path] = []
    real_mkdtemp = gl.tempfile.mkdtemp

    def tracking_mkdtemp(*args, **kwargs) -> str:
        d = real_mkdtemp(*args, **kwargs)
        created.append(Path(d))
        return d

    captured_cmd: list[str] = []

    def fake_run(cmd, **kwargs):
        captured_cmd.extend(cmd)
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(gl, "_libreoffice_bin", lambda: "/fake/soffice")
    monkeypatch.setattr(gl.tempfile, "mkdtemp", tracking_mkdtemp)
    monkeypatch.setattr(gl.subprocess, "run", fake_run)

    docx_file = tmp_path / "sample.docx"
    docx_file.write_bytes(b"")
    res = gl.convert_with_libreoffice(docx_file, "pdf")
    assert res is None
    assert any(arg.startswith("-env:UserInstallation=file://") for arg in captured_cmd)
    assert len(created) == 2
    for d in created:
        assert not d.exists()

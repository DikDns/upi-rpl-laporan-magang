#!/usr/bin/env python3
"""
Compile laporan section .md files into a single A4 DOCX.

Handles, per UPI/campus convention (sizes/margins/font from config.json):
  - cover & lembar-pengesahan: full-page templates rendered from key:value
    data (not markdown), spaced to fill the page
  - markdown bab sections: campus headings (BAB 14pt center, sub-bab 12pt
    left, black), lists, fenced code blocks, pipe tables, **bold**/*italic*,
    and embedded images via ![caption](path) with auto-numbered "Gambar X.Y"
    captions
Sections are ordered dynamically: front matter -> bab1..babN (numeric) ->
daftar-pustaka -> lampiran.

Usage:
  python generate_laporan.py --sections-dir ./laporan-draft --output Laporan.docx
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from common import (
    ensure_parent_dir,
    get_assets_dir,
    load_config,
    set_fixed_layout,
    versioned_path,
)

DEFAULT_PROGRAM_SUBTITLE = "MBKM Program MSIB / P3NK (Magang Mandiri)"

ROMAN: dict[int, str] = {
    1: "I",
    2: "II",
    3: "III",
    4: "IV",
    5: "V",
    6: "VI",
    7: "VII",
    8: "VIII",
    9: "IX",
    10: "X",
    11: "XI",
    12: "XII",
}

IMG_MAX_WIDTH_CM = 14.0
IMG_MAX_HEIGHT_CM = 16.0

_FENCE_OPEN_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_TABLE_SEP_RE = re.compile(
    r"^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)*\|?\s*$"
)
_DUPLICATE_BAB_RE = re.compile(
    r"^\s*BAB\s+(?:[IVX]+|\d+)\s*[:.\-\u2013\u2014]*\s*",
    re.IGNORECASE,
)


def _strip_fenced_blocks(text: str) -> str:
    """Remove fenced code blocks (``` or ~~~) from markdown text for scanning."""
    out_lines: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        if not in_fence:
            m = _FENCE_OPEN_RE.match(line)
            if m:
                in_fence = True
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                continue
            out_lines.append(line)
        else:
            if re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                in_fence = False
    return "\n".join(out_lines)


def _is_table_start(lines: list[str], idx: int) -> bool:
    """Return True if lines[idx] begins a genuine markdown pipe table."""
    line = lines[idx].strip()
    if "|" not in line:
        return False
    # Standard pipe table with separator row on next line
    if idx + 1 < len(lines):
        nxt = lines[idx + 1].strip()
        if "|" in nxt and _TABLE_SEP_RE.match(nxt):
            return True
    # Headerless / outer-pipe table: must start and end with '|' and have >= 2 pipes
    if line.startswith("|") and line.endswith("|") and line.count("|") >= 2:
        return True
    return False


def apply_inline(paragraph: Any, text: str, font_name: str, font_size_pt: float) -> None:
    from docx.shared import Pt

    # Split on **bold**, *italic*, _italic_, and `code`.
    parts = re.split(
        r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`"
        r"|(?<![A-Za-z0-9])_[^_]+(?:_[^_]+)*?_(?![A-Za-z0-9]))",
        text,
    )
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
            run.font.name = font_name
            run.font.size = Pt(font_size_pt)
        elif part.startswith("*") and part.endswith("*"):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
            run.font.name = font_name
            run.font.size = Pt(font_size_pt)
        elif len(part) >= 2 and part.startswith("_") and part.endswith("_"):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
            run.font.name = font_name
            run.font.size = Pt(font_size_pt)
        elif len(part) >= 2 and part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Courier New"
            run.font.size = Pt(font_size_pt - 1)
        else:
            run = paragraph.add_run(part)
            run.font.name = font_name
            run.font.size = Pt(font_size_pt)


def _compute_image_width_cm(
    image_path: Path, max_width_cm: float = IMG_MAX_WIDTH_CM
) -> float:
    """Compute target image width in cm using Pillow:
    - Respect EXIF orientation via ImageOps.exif_transpose.
    - Never upscale tiny images beyond their natural size.
    - Cap width at max_width_cm (printable area width, default 14 cm).
    - Cap height at IMG_MAX_HEIGHT_CM (16 cm) for tall portrait images.
    """
    try:
        from PIL import Image, ImageOps

        with Image.open(image_path) as raw_img:
            dpi = raw_img.info.get("dpi", (96, 96))
            img = ImageOps.exif_transpose(raw_img) or raw_img
            w_px, h_px = img.size
            if w_px <= 0 or h_px <= 0:
                return max_width_cm
            try:
                dpi_x = float(dpi[0]) if isinstance(dpi, (tuple, list)) and len(dpi) >= 1 and float(dpi[0]) >= 72 else 96.0
            except (TypeError, ValueError):
                dpi_x = 96.0
            nat_w_cm = (w_px / dpi_x) * 2.54
            target_w = min(nat_w_cm, max_width_cm)
            target_h = target_w * (h_px / w_px)
            if target_h > IMG_MAX_HEIGHT_CM:
                target_h = IMG_MAX_HEIGHT_CM
                target_w = target_h * (w_px / h_px)
            return max(target_w, 0.5)
    except Exception:
        return max_width_cm


def _load_oriented_image_source(image_path: Path) -> Any:
    """Return a BytesIO with pixels transposed if EXIF orientation != 1, else str(path)."""
    try:
        from io import BytesIO
        from PIL import Image, ImageOps

        with Image.open(image_path) as raw_img:
            exif = raw_img.getexif()
            orientation = exif.get(274, 1) if exif else 1
            if orientation and orientation != 1:
                fixed = ImageOps.exif_transpose(raw_img)
                buf = BytesIO()
                fmt = raw_img.format or "PNG"
                fixed.save(buf, format=fmt)
                buf.seek(0)
                return buf
    except Exception:
        pass
    return str(image_path)


def md_to_doc(
    doc: Any,
    md_text: str,
    font_name: str,
    font_size: int,
    base_dir: Path | None = None,
    chapter_label: str | None = None,
    fig_counter: dict[str, int] | None = None,
    heading_sizes: dict[int, tuple[int, str]] | None = None,
    hanging_para: bool = False,
) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement as _OE
    from docx.oxml.ns import qn as _qn
    from docx.shared import Cm, Emu, Pt, RGBColor

    if fig_counter is None:
        fig_counter = {}

    hs = heading_sizes or {
        1: (14, "center"),
        2: (12, "left"),
        3: (12, "left"),
        4: (font_size, "left"),
    }
    BLACK = RGBColor(0, 0, 0)

    def add_heading(level: int, text: str) -> Any:
        size, align = hs.get(level, (font_size, "left"))
        style_name = {
            1: "Heading 1",
            2: "Heading 2",
            3: "Heading 3",
            4: "Heading 4",
        }.get(level)
        p = doc.add_paragraph(style=style_name) if style_name else doc.add_paragraph()
        p.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.LEFT
        )
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = font_name
        r.font.size = Pt(size)
        r.font.color.rgb = BLACK
        return p

    def add_chapter_heading(roman: str, title: str) -> Any:
        size = hs.get(1, (14, "center"))[0]
        clean_title = _DUPLICATE_BAB_RE.sub("", title).strip()
        p = doc.add_paragraph(style="Heading 1")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_with_next = True
        r1 = p.add_run(f"BAB {roman}")
        r1.bold = True
        r1.font.name = font_name
        r1.font.size = Pt(size)
        r1.font.color.rgb = BLACK
        if clean_title:
            r1.add_break()
            r2 = p.add_run(clean_title)
            r2.bold = True
            r2.font.name = font_name
            r2.font.size = Pt(size)
            r2.font.color.rgb = BLACK
        return p

    def add_image(alt_text: str, img_ref: str) -> None:
        p = Path(img_ref).expanduser()
        if not p.is_absolute() and base_dir is not None:
            p = (base_dir / img_ref).resolve()
        key = chapter_label or "_"
        fig_counter[key] = fig_counter.get(key, 0) + 1
        n = fig_counter[key]
        if not p.exists():
            warn = doc.add_paragraph()
            warn.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = warn.add_run(f"[Gambar tidak ditemukan: {img_ref}]")
            r.italic = True
            r.font.name = font_name
            r.font.size = Pt(font_size)
        else:
            pic_p = doc.add_paragraph()
            pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = pic_p.add_run()
            sec0 = doc.sections[-1]
            usable_emu = sec0.page_width - sec0.left_margin - sec0.right_margin
            usable_cm = usable_emu / 360000.0 if usable_emu > 0 else IMG_MAX_WIDTH_CM
            width_cm = _compute_image_width_cm(p, max_width_cm=usable_cm)
            run.add_picture(_load_oriented_image_source(p), width=Cm(width_cm))

        try:
            cap_p = doc.add_paragraph(style="Caption")
        except KeyError:
            cap_p = doc.add_paragraph()
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_after = Pt(6)

        def _cap_run(text: str) -> Any:
            rr = cap_p.add_run(text)
            rr.italic = False
            rr.font.name = font_name
            rr.font.size = Pt(font_size - 1)
            rr.font.color.rgb = BLACK
            return rr

        _cap_run(f"Gambar {chapter_label}." if chapter_label else "Gambar ")

        rb = cap_p.add_run()
        _fb = _OE("w:fldChar")
        _fb.set(_qn("w:fldCharType"), "begin")
        rb._r.append(_fb)
        ri = cap_p.add_run()
        _it = _OE("w:instrText")
        _it.set(_qn("xml:space"), "preserve")
        _it.text = " SEQ Gambar \\* ARABIC \\s 1 "
        ri._r.append(_it)
        rs = cap_p.add_run()
        _fs = _OE("w:fldChar")
        _fs.set(_qn("w:fldCharType"), "separate")
        rs._r.append(_fs)
        _cap_run(str(n))
        rE = cap_p.add_run()
        _fe = _OE("w:fldChar")
        _fe.set(_qn("w:fldCharType"), "end")
        rE._r.append(_fe)

        if alt_text.strip():
            _cap_run(f" {alt_text.strip()}")

    def add_table_caption(text: str) -> int:
        key = f"Tabel:{chapter_label or '_'}"
        fig_counter[key] = fig_counter.get(key, 0) + 1
        n = fig_counter[key]
        try:
            cap_p = doc.add_paragraph(style="Caption")
        except KeyError:
            cap_p = doc.add_paragraph()
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_before = Pt(6)
        cap_p.paragraph_format.space_after = Pt(2)

        def _tcr(t: str) -> Any:
            rr = cap_p.add_run(t)
            rr.italic = False
            rr.font.name = font_name
            rr.font.size = Pt(font_size - 1)
            rr.font.color.rgb = BLACK
            return rr

        _tcr(f"Tabel {chapter_label}." if chapter_label else "Tabel ")
        rb = cap_p.add_run()
        _fb = _OE("w:fldChar")
        _fb.set(_qn("w:fldCharType"), "begin")
        rb._r.append(_fb)
        ri = cap_p.add_run()
        _it = _OE("w:instrText")
        _it.set(_qn("xml:space"), "preserve")
        _it.text = " SEQ Tabel \\* ARABIC \\s 1 "
        ri._r.append(_it)
        rs = cap_p.add_run()
        _fs = _OE("w:fldChar")
        _fs.set(_qn("w:fldCharType"), "separate")
        rs._r.append(_fs)
        _tcr(str(n))
        rE = cap_p.add_run()
        _fe = _OE("w:fldChar")
        _fe.set(_qn("w:fldCharType"), "end")
        rE._r.append(_fe)
        if text.strip():
            _tcr(f" {text.strip()}")
        return n

    def add_signature(sign_lines: list[str]) -> Any:
        from docx.enum.table import WD_TABLE_ALIGNMENT

        t = doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.RIGHT
        widths = [Cm(8.0), Cm(6.0)]
        set_fixed_layout(t, widths)
        _no_borders(t)
        left, right = t.rows[0].cells
        left.width = widths[0]
        right.width = widths[1]
        first = True
        for sl in sign_lines:
            p = right.paragraphs[0] if first else right.add_paragraph()
            first = False
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if sl.strip():
                apply_inline(p, sl.strip(), font_name, font_size)
        return t

    def add_code_block(code_lines: list[str]) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(6)
        for idx_c, cl in enumerate(code_lines):
            r = p.add_run(cl)
            r.font.name = "Courier New"
            r.font.size = Pt(max(font_size - 1, 8))
            if idx_c < len(code_lines) - 1:
                r.add_break()

    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        if not line.strip():
            i += 1
            continue

        # ── Fenced code block (``` or ~~~) ──
        fence_m = _FENCE_OPEN_RE.match(line)
        if fence_m:
            fence_char = fence_m.group(1)[0]
            fence_len = len(fence_m.group(1))
            close_re = re.compile(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$")
            i += 1
            code_lines: list[str] = []
            while i < len(lines) and not close_re.match(lines[i]):
                code_lines.append(lines[i].rstrip())
                i += 1
            if i < len(lines):
                i += 1  # consume closing fence
            add_code_block(code_lines)
            continue

        # ── Signature block: [SIGN] ... [/SIGN] ──
        if line.strip() == "[SIGN]":
            i += 1
            sign_lines: list[str] = []
            while i < len(lines) and lines[i].strip() != "[/SIGN]":
                sign_lines.append(lines[i].rstrip())
                i += 1
            if i < len(lines):
                i += 1  # skip the closing [/SIGN]
            add_signature(sign_lines)
            continue

        # ── Image: ![caption](path) on its own line ──
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line)
        if img_m:
            add_image(img_m.group(1), img_m.group(2).strip())
            i += 1
            continue

        # ── Headings (longest prefix first) ──
        if line.startswith("#### "):
            add_heading(4, line[5:].strip())
            i += 1
            continue
        if line.startswith("### "):
            add_heading(3, line[4:].strip())
            i += 1
            continue
        if line.startswith("## "):
            add_heading(2, line[3:].strip())
            i += 1
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            if chapter_label and chapter_label.isdigit():
                add_chapter_heading(ROMAN.get(int(chapter_label), chapter_label), title)
            else:
                add_heading(1, title)
            i += 1
            continue

        # ── Bullet list ──
        if line.startswith("- ") or line.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            apply_inline(p, line[2:].strip(), font_name, font_size)
            i += 1
            continue

        # ── Numbered list ──
        num_m = re.match(r"^(\d+)\.\s+(.+)", line)
        if num_m:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
            p.paragraph_format.space_after = Pt(0)
            nr = p.add_run(f"{num_m.group(1)}.\t")
            nr.font.name = font_name
            nr.font.size = Pt(font_size)
            apply_inline(p, num_m.group(2).strip(), font_name, font_size)
            i += 1
            continue

        # ── Table caption: "Tabel: ..." on its own line (above the table) ──
        cap_m = re.match(r"^(?:Tabel|Table)\s*:\s*(.+)$", line)
        if cap_m:
            add_table_caption(cap_m.group(1).strip())
            i += 1
            continue

        # ── Table (guarded markdown pipe table) ──
        if _is_table_start(lines, i):
            table_lines: list[str] = []
            while i < len(lines) and "|" in lines[i] and not _FENCE_OPEN_RE.match(lines[i]):
                table_lines.append(lines[i])
                i += 1
            data_rows = [
                r for r in table_lines if not re.match(r"^\s*[\|:\-\s]+$", r)
            ]
            if data_rows:
                parsed: list[list[str]] = []
                for row in data_rows:
                    cells = [c.strip() for c in row.strip().strip("|").split("|")]
                    parsed.append(cells)
                if parsed:
                    max_cols = max(len(r) for r in parsed)
                    tbl = doc.add_table(rows=len(parsed), cols=max_cols)
                    tbl.style = "Table Grid"
                    sec0 = doc.sections[-1]
                    usable = sec0.page_width - sec0.left_margin - sec0.right_margin
                    col_w = Emu(int(usable) // max_cols)
                    set_fixed_layout(tbl, [col_w] * max_cols)
                    for ri, row in enumerate(parsed):
                        for ci, cell_text in enumerate(row):
                            if ci < max_cols:
                                cell = tbl.cell(ri, ci)
                                cell.width = col_w
                                p = cell.paragraphs[0]
                                apply_inline(p, cell_text, font_name, font_size)
                                if ri == 0:
                                    for r in p.runs:
                                        r.bold = True
            continue

        # ── Horizontal rule ──
        if re.match(r"^[-*_]{3,}$", line.strip()):
            doc.add_paragraph()
            i += 1
            continue

        # ── Regular paragraph ──
        p = doc.add_paragraph()
        if hanging_para:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Cm(1.27)
            p.paragraph_format.first_line_indent = Cm(-1.27)
            p.paragraph_format.space_after = Pt(6)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(1.27)
            p.paragraph_format.space_after = Pt(0)
        apply_inline(p, line.strip(), font_name, font_size)
        i += 1


def parse_kv(md_text: str) -> dict[str, str]:
    """Parse simple `key: value` lines (cover / lembar-pengesahan data)."""
    out: dict[str, str] = {}
    for line in md_text.splitlines():
        m = re.match(r"^\s*([A-Za-z_]+)\s*:\s*(.*)$", line)
        if m:
            out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


def _scannable_md_files(sections_dir: Path) -> list[Path]:
    files: list[Path] = []
    for pattern in ("bab*.md", "lampiran*.md"):
        files.extend(sections_dir.glob(pattern))
    return sorted(set(files))


def scan_has_tables(sections_dir: Path) -> bool:
    """Return True if any bab*.md or lampiran*.md has a captioned table
    outside fenced code blocks."""
    for md in _scannable_md_files(sections_dir):
        cleaned = _strip_fenced_blocks(md.read_text(encoding="utf-8"))
        if re.search(r"(?im)^\s*(?:Tabel|Table)\s*:\s*\S", cleaned):
            return True
    return False


def scan_has_images(sections_dir: Path) -> bool:
    """Return True if any bab*.md or lampiran*.md contains a standalone image
    reference outside fenced code blocks."""
    for md in _scannable_md_files(sections_dir):
        cleaned = _strip_fenced_blocks(md.read_text(encoding="utf-8"))
        if re.search(r"(?m)^\s*!\[[^\]]*\]\([^)]+\)\s*$", cleaned):
            return True
    return False


def _insert_toc_field(
    doc: Any, font_name: str, font_size: int, title: str, toc_instruction: str
) -> None:
    """Insert a section title (H1 style) and a Word TOC field paragraph."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    try:
        title_p = doc.add_paragraph(style="Heading 1")
    except KeyError:
        title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(12)
    title_p.paragraph_format.line_spacing = 1.0
    r = title_p.add_run(title)
    r.bold = True
    r.font.name = font_name
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0, 0, 0)

    toc_p = doc.add_paragraph()
    toc_p.paragraph_format.space_after = Pt(0)

    run1 = toc_p.add_run()
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    run1._r.append(fc1)

    run2 = toc_p.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {toc_instruction} "
    run2._r.append(instr)

    run_sep = toc_p.add_run()
    fc_sep = OxmlElement("w:fldChar")
    fc_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fc_sep)

    run_ph = toc_p.add_run(
        "Perbarui field ini (klik kanan → Update Field) "
        "untuk menampilkan daftar beserta nomor halaman."
    )
    run_ph.italic = True
    run_ph.font.name = font_name
    run_ph.font.size = Pt(font_size)

    run3 = toc_p.add_run()
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    run3._r.append(fc3)


def _set_pg_num_type(sectPr: Any, page_num_fmt: str, start: int | None = None) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    for existing in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(existing)
    if page_num_fmt != "none":
        pgNumType = OxmlElement("w:pgNumType")
        pgNumType.set(qn("w:fmt"), page_num_fmt)
        if start is not None:
            pgNumType.set(qn("w:start"), str(start))
        sectPr.append(pgNumType)


def _end_section(last_para: Any, page_num_fmt: str, start: int | None = None) -> None:
    """Insert w:sectPr into last_para's pPr to end the current DOCX section."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    pPr = last_para._p.get_or_add_pPr()
    for existing in pPr.findall(qn("w:sectPr")):
        pPr.remove(existing)

    sectPr = OxmlElement("w:sectPr")
    sectType = OxmlElement("w:type")
    sectType.set(qn("w:val"), "nextPage")
    sectPr.append(sectType)

    _set_pg_num_type(sectPr, page_num_fmt, start=start)
    pPr.append(sectPr)


def _add_page_num_footer(section: Any, font_name: str, font_size: int) -> None:
    """Add a centered PAGE field footer to a document section."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt

    footer = section.footer
    footer.is_linked_to_previous = False

    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for run in list(p.runs):
        run._r.getparent().remove(run._r)

    run1 = p.add_run()
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    run1._r.append(fc1)

    run2 = p.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    run2._r.append(instr)

    run3 = p.add_run()
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    run3._r.append(fc3)

    for r in p.runs:
        r.font.name = font_name
        r.font.size = Pt(font_size)


def _gap(doc: Any, n: int = 1) -> None:
    from docx.shared import Pt

    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)


def _block(doc: Any, font_name: str, lines: list[tuple[str, int, bool]], align: str = "center") -> Any:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    p = doc.add_paragraph()
    p.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.LEFT
    )
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    for idx, (text, size, bold) in enumerate(lines):
        r = p.add_run(text)
        r.bold = bold
        r.font.name = font_name
        r.font.size = Pt(size)
        if idx < len(lines) - 1:
            r.add_break()
    return p


def render_cover(doc: Any, fields: dict[str, str], config: dict[str, Any]) -> None:
    """Full-page cover per pedoman (Lampiran Contoh Cover, hal. 13)."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm

    fmt = config.get("formatting", {})
    font_name = fmt.get("font", "Arial")
    program = config.get("program", "Rekayasa Perangkat Lunak")
    subtitle = config.get("program_subtitle", DEFAULT_PROGRAM_SUBTITLE)
    campus = config.get("campus", "Kampus UPI di Cibiru").upper()

    nama = fields.get("nama", "Nama Mahasiswa")
    nim = fields.get("nim", "NIM")
    tahun = fields.get("tahun", "Tahun")

    _block(doc, font_name, [
        ("Laporan Pelaksanaan Kegiatan MBKM", 12, True),
        (subtitle, 12, True),
    ])
    _gap(doc, 1)
    _block(doc, font_name, [
        ("Diajukan sebagai salah satu syarat Kegiatan MBKM", 10, False),
        (f"pada Program Studi {program}", 10, False),
    ])
    _gap(doc, 8)

    logo = get_assets_dir() / "upi-logo.png"
    if logo.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(str(logo), height=Cm(4))
    else:
        _block(doc, font_name, [("LOGO UPI", 12, False)])

    _gap(doc, 8)
    _block(doc, font_name, [
        ("Oleh.", 12, False),
        (nama, 12, True),
        (nim, 12, False),
    ])
    _gap(doc, 13)
    _block(doc, font_name, [
        (campus, 14, True),
        (program.upper(), 14, True),
        ("UNIVERSITAS PENDIDIKAN INDONESIA", 14, True),
        (str(tahun), 14, True),
    ])


def _no_borders(table: Any) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "none")
        e.set(qn("w:sz"), "0")
        e.set(qn("w:space"), "0")
        borders.append(e)
    tblPr.append(borders)


def _lp_kv_table(doc: Any, font_name: str, font_size: int, rows: list[tuple[str, str]]) -> Any:
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.shared import Cm, Pt

    t = doc.add_table(rows=len(rows), cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [Cm(4.5), Cm(0.6), Cm(8.0)]
    set_fixed_layout(t, widths)
    _no_borders(t)
    for ri, (label, val) in enumerate(rows):
        for ci, txt in enumerate((label, ":", val)):
            cell = t.rows[ri].cells[ci]
            cell.width = widths[ci]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(txt)
            r.font.name = font_name
            r.font.size = Pt(font_size)
    return t


def render_lembar_pengesahan(doc: Any, fields: dict[str, str], config: dict[str, Any]) -> None:
    """Lembar Pengesahan per pedoman (Lampiran Contoh, hal. 14)."""
    fmt = config.get("formatting", {})
    font_name = fmt.get("font", "Arial")
    font_size = fmt.get("font_size_body", 11)
    program = config.get("program", "Rekayasa Perangkat Lunak")
    subtitle = config.get("program_subtitle", DEFAULT_PROGRAM_SUBTITLE)

    dosen = fields.get("dosen_pembimbing", "")
    penyelia = fields.get("penyelia", "")
    kaprodi = fields.get("kaprodi", "")
    kaprodi_nip = fields.get("kaprodi_nip", "")

    _block(doc, font_name, [
        ("Laporan Pelaksanaan Kegiatan MBKM", 14, True),
        (subtitle, 14, True),
    ])
    _gap(doc, 4)
    _block(doc, font_name, [("Lembar Pengesahan", 12, True)])
    _gap(doc, 5)
    _block(doc, font_name, [
        ("Diajukan sebagai salah satu syarat kegiatan MBKM", 10, False),
        (f"pada Program Studi {program}", 10, False),
    ])
    _gap(doc, 8)
    _lp_kv_table(doc, font_name, font_size, [
        ("Dosen Pembimbing", dosen),
        ("Penyelia", penyelia),
    ])
    _gap(doc, 10)
    _block(doc, font_name, [
        ("Mengetahui,", font_size, False),
        (f"Ketua Program Studi {program},", font_size, False),
    ])
    _gap(doc, 6)
    sig_lines: list[tuple[str, int, bool]] = [
        ("__________________________", font_size, False),
        (kaprodi if kaprodi else "Tandatangan, Nama Jelas & NIP", font_size, bool(kaprodi)),
    ]
    if kaprodi_nip:
        sig_lines.append((f"NIP. {kaprodi_nip}", font_size, False))
    _block(doc, font_name, sig_lines)


def _collect_ordered_sections(sections_dir: Path) -> list[tuple[str, Path | None]]:
    """Collect recognized sections in canonical order:
    cover -> lembar-pengesahan -> kata-pengantar -> daftar-isi ->
    bab1..babN (numeric order) -> daftar-pustaka -> lampiran (and lampiranN).
    Raises ValueError if no recognized section .md files exist.
    """
    all_md = {f.stem: f for f in sections_dir.glob("*.md")}
    ordered: list[tuple[str, Path | None]] = []
    real_count = 0

    for name in ("cover", "lembar-pengesahan", "kata-pengantar"):
        if name in all_md:
            ordered.append((name, all_md.pop(name)))
            real_count += 1

    # Dynamic bab\d+ sorted numerically BEFORE daftar-pustaka and lampiran
    bab_keys = sorted(
        (k for k in all_md if re.fullmatch(r"bab\d+", k)),
        key=lambda k: int(k[3:]),
    )

    back_matter: list[tuple[str, Path]] = []
    if "daftar-pustaka" in all_md:
        back_matter.append(("daftar-pustaka", all_md.pop("daftar-pustaka")))
    if "lampiran" in all_md:
        back_matter.append(("lampiran", all_md.pop("lampiran")))
    extra_lampiran = sorted(
        (k for k in all_md if re.fullmatch(r"lampiran\d+", k)),
        key=lambda k: int(k[8:]),
    )
    for lk in extra_lampiran:
        back_matter.append((lk, all_md.pop(lk)))

    real_count += len(bab_keys) + len(back_matter)
    if real_count == 0:
        raise ValueError(f"No recognized section .md files found in {sections_dir}")

    # Auto-generated DAFTAR ISI (plus DAFTAR TABEL / DAFTAR GAMBAR if applicable)
    ordered.append(("daftar-isi", None))

    for bk in bab_keys:
        ordered.append((bk, all_md.pop(bk)))

    for name, path in back_matter:
        ordered.append((name, path))

    return ordered


def compile_sections(sections_dir: Path, output_path: Path, config: dict[str, Any]) -> Path:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement as _OE
    from docx.oxml.ns import qn as _qn
    from docx.shared import Cm, Pt, RGBColor as _RGB

    ordered = _collect_ordered_sections(sections_dir)

    fmt = config.get("formatting", {})
    margins = fmt.get("margins_cm", {"left": 4, "top": 3, "bottom": 3, "right": 3})
    font_name = fmt.get("font", "Arial")
    font_size = fmt.get("font_size_body", 11)
    spacing = fmt.get("line_spacing", 1.5)
    h_chapter = fmt.get("font_size_chapter_title", 14)
    h_section = fmt.get("font_size_section_title", 12)
    heading_sizes: dict[int, tuple[int, str]] = {
        1: (h_chapter, "center"),
        2: (h_section, "left"),
        3: (h_section, "left"),
        4: (font_size, "left"),
    }

    PAGE = {"a4": (21.0, 29.7), "letter": (21.59, 27.94)}
    pw, ph = PAGE.get(str(fmt.get("page_size", "A4")).lower(), (21.0, 29.7))

    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(pw)
    sec.page_height = Cm(ph)
    sec.left_margin = Cm(margins["left"])
    sec.right_margin = Cm(margins["right"])
    sec.top_margin = Cm(margins["top"])
    sec.bottom_margin = Cm(margins["bottom"])

    style = doc.styles["Normal"]
    style.font.name = font_name
    style.font.size = Pt(font_size)
    style.paragraph_format.line_spacing = spacing

    try:
        cap_style = doc.styles["Caption"]
        cap_style.font.name = font_name
        cap_style.font.size = Pt(font_size - 1)
        cap_style.font.italic = False
        cap_style.font.bold = True
        cap_style.font.color.rgb = _RGB(0, 0, 0)
    except KeyError:
        pass

    has_tables = scan_has_tables(sections_dir)
    has_images = scan_has_images(sections_dir)
    fig_counter: dict[str, int] = {}

    def chapter_label_for(name: str) -> str | None:
        m = re.search(r"bab(\d+)", name)
        if m:
            return m.group(1)
        if "lampiran" in name:
            return "L"
        return None

    COVER_SECTIONS = {"cover"}
    FRONT_MATTER_SECTIONS = {
        "lembar-pengesahan",
        "kata-pengantar",
        "daftar-isi",
        "daftar-tabel",
        "daftar-gambar",
    }

    def _pg_num_spec(cat: str) -> tuple[str, int | None]:
        if cat == "cover":
            return ("none", None)
        if cat == "front":
            return ("lowerRoman", 1)
        return ("decimal", 1)

    section_categories: list[str] = []
    prev_category: str | None = None

    for idx, (name, md_file) in enumerate(ordered):
        if name in COVER_SECTIONS:
            category = "cover"
        elif name in FRONT_MATTER_SECTIONS:
            category = "front"
        else:
            category = "body"

        if idx == 0:
            section_categories.append(category)
        else:
            if prev_category != category:
                pg_fmt, pg_start = _pg_num_spec(prev_category or "cover")
                _end_section(doc.paragraphs[-1], pg_fmt, start=pg_start)
                section_categories.append(category)
            else:
                doc.add_page_break()

        prev_category = category

        md_content = md_file.read_text(encoding="utf-8") if md_file else ""
        if name == "cover":
            render_cover(doc, parse_kv(md_content), config)
        elif name == "lembar-pengesahan":
            render_lembar_pengesahan(doc, parse_kv(md_content), config)
        elif name == "daftar-isi":
            _insert_toc_field(
                doc, font_name, font_size, "DAFTAR ISI", 'TOC \\o "1-3" \\h \\z \\u'
            )
            if has_tables:
                doc.add_page_break()
                _insert_toc_field(
                    doc, font_name, font_size, "DAFTAR TABEL", 'TOC \\h \\z \\c "Tabel"'
                )
            if has_images:
                doc.add_page_break()
                _insert_toc_field(
                    doc, font_name, font_size, "DAFTAR GAMBAR", 'TOC \\h \\z \\c "Gambar"'
                )
        else:
            md_to_doc(
                doc,
                md_content,
                font_name,
                font_size,
                base_dir=sections_dir,
                chapter_label=chapter_label_for(name),
                fig_counter=fig_counter,
                heading_sizes=heading_sizes,
                hanging_para=(name == "daftar-pustaka"),
            )

    # Set pgNumType on the final section (body sectPr)
    if section_categories:
        last_fmt, last_start = _pg_num_spec(section_categories[-1])
        _set_pg_num_type(doc.sections[-1]._sectPr, last_fmt, start=last_start)

    # Normalize page size + margins across ALL sections
    for s in doc.sections:
        s.orientation = WD_ORIENT.PORTRAIT
        s.page_width = Cm(pw)
        s.page_height = Cm(ph)
        s.left_margin = Cm(margins["left"])
        s.right_margin = Cm(margins["right"])
        s.top_margin = Cm(margins["top"])
        s.bottom_margin = Cm(margins["bottom"])

    # Configure page numbering footers per section category
    for s, cat in zip(doc.sections, section_categories):
        if cat == "cover":
            s.footer.is_linked_to_previous = False
        else:
            _add_page_num_footer(s, font_name, font_size)

    # Request automatic field updates on open
    _settings = doc.settings.element
    _uf = _settings.find(_qn("w:updateFields"))
    if _uf is None:
        _uf = _OE("w:updateFields")
        _settings.append(_uf)
    _uf.set(_qn("w:val"), "true")

    if output_path.suffix.lower() != ".docx":
        output_path = output_path.with_suffix(".docx")
    ensure_parent_dir(output_path)
    output_path = versioned_path(output_path)
    doc.save(str(output_path))
    return output_path


def _libreoffice_bin() -> str | None:
    """Locate a LibreOffice binary for headless conversion across Linux/macOS/Windows."""
    for cand in ("soffice", "libreoffice"):
        found = shutil.which(cand)
        if found:
            return found

    system = platform.system()
    if system == "Darwin":
        mac = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
        if mac.exists():
            return str(mac)
    elif system == "Windows":
        candidates: list[Path] = []
        for env_key in ("ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(env_key)
            if base:
                candidates.append(Path(base) / "LibreOffice" / "program" / "soffice.exe")
        local_app = os.environ.get("LOCALAPPDATA")
        if local_app:
            candidates.append(
                Path(local_app) / "Programs" / "LibreOffice" / "program" / "soffice.exe"
            )
        candidates.extend([
            Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
            Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
        ])
        for cand in candidates:
            if cand.exists():
                return str(cand)
    return None


def convert_with_libreoffice(docx_path: Path, fmt: str) -> Path | None:
    """Convert .docx to `fmt` (e.g. 'pdf', 'odt') via headless LibreOffice."""
    soffice = _libreoffice_bin()
    if not soffice:
        return None
    tmp_out = Path(tempfile.mkdtemp(prefix="lo_out_"))
    tmp_profile = Path(tempfile.mkdtemp(prefix="lo_profile_"))
    profile = tmp_profile.as_uri()
    ext = fmt.split(":")[0]
    try:
        try:
            subprocess.run(
                [
                    soffice,
                    "--headless",
                    f"-env:UserInstallation={profile}",
                    "--convert-to",
                    fmt,
                    "--outdir",
                    str(tmp_out),
                    str(docx_path),
                ],
                check=True,
                capture_output=True,
                timeout=180,
            )
        except Exception:
            return None
        produced = tmp_out / (docx_path.stem + "." + ext)
        if not produced.exists():
            return None
        dest = docx_path.with_suffix("." + ext)
        try:
            shutil.move(str(produced), str(dest))
        except Exception:
            return None
        return dest
    finally:
        shutil.rmtree(tmp_out, ignore_errors=True)
        shutil.rmtree(tmp_profile, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sections-dir", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--also",
        default="odt",
        help="Comma list of extra formats via LibreOffice "
        "(e.g. 'odt' or 'odt,pdf'). Empty string to produce the .docx only.",
    )
    args = parser.parse_args()

    sections_dir = Path(args.sections_dir).expanduser().resolve()
    if not sections_dir.exists():
        print(json.dumps({"error": f"Not found: {sections_dir}"}))
        sys.exit(1)

    config = load_config()
    try:
        out = compile_sections(sections_dir, Path(args.output).expanduser(), config)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)

    result: dict[str, Any] = {"success": True, "output": str(out)}

    fmts = [f.strip() for f in args.also.split(",") if f.strip()]
    if fmts:
        if _libreoffice_bin():
            also: dict[str, str] = {}
            for fmt in fmts:
                conv = convert_with_libreoffice(out, fmt)
                if conv:
                    also[fmt] = str(conv)
            if also:
                result["also"] = also
        else:
            result["also_note"] = (
                "LibreOffice tidak ditemukan; hanya .docx yang dibuat."
            )
    print(json.dumps(result))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Shared utilities for rpl-magang generator scripts.
"""

from __future__ import annotations

import datetime
import json
import os
import re
from pathlib import Path
from typing import Any, Sequence


def get_skill_root() -> Path:
    """Return the root directory of the rpl-magang skill."""
    return Path(__file__).resolve().parent.parent


def get_assets_dir() -> Path:
    """Return the bundled assets directory inside the skill."""
    return get_skill_root() / "assets"


def get_home() -> Path:
    """Return the runtime home directory (RPL_MAGANG_HOME or ~/.rpl-magang)."""
    env_home = os.environ.get("RPL_MAGANG_HOME", "").strip()
    if env_home:
        return Path(env_home).expanduser()
    return Path.home() / ".rpl-magang"


def get_legacy_home() -> Path:
    """Return the legacy pre-v1.0.0 home directory (~/.claude/magang-tools)."""
    return Path.home() / ".claude" / "magang-tools"


def get_config_path(for_write: bool = False) -> Path:
    """Return the path to config.json.

    When reading (for_write=False) and RPL_MAGANG_HOME is unset, falls back to
    the legacy ~/.claude/magang-tools/config.json if the primary config does
    not yet exist.
    """
    primary = get_home() / "config.json"
    if for_write or primary.exists():
        return primary
    if not os.environ.get("RPL_MAGANG_HOME", "").strip():
        legacy = get_legacy_home() / "config.json"
        if legacy.exists():
            return legacy
    return primary


def load_config(path: Path | None = None) -> dict[str, Any]:
    """Load config.json if it exists, otherwise return an empty dict."""
    cfg_path = path if path is not None else get_config_path(for_write=False)
    if cfg_path.exists():
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    return {}


def ensure_parent_dir(path: Path) -> Path:
    """Ensure the parent directory of `path` exists and return `path`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def save_config(config: dict[str, Any], path: Path | None = None) -> Path:
    """Write config dict as UTF-8 JSON and return the written path."""
    cfg_path = path if path is not None else get_config_path(for_write=True)
    ensure_parent_dir(cfg_path)
    cfg_path.write_text(
        json.dumps(config, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return cfg_path


def versioned_path(base: Path) -> Path:
    """Return `base` if it does not exist, else `base_v2`, `base_v3`, ..."""
    if not base.exists():
        return base
    v = 2
    while True:
        candidate = base.parent / f"{base.stem}_v{v}{base.suffix}"
        if not candidate.exists():
            return candidate
        v += 1


def set_cell_border(cell: Any) -> None:
    """Apply thin black single borders to all four sides of a python-docx cell."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for existing in tcPr.findall(qn("w:tcBorders")):
        tcPr.remove(existing)
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), "000000")
        tcBorders.append(border)
    tcPr.append(tcBorders)


def set_fixed_layout(table: Any, widths: Sequence[Any]) -> None:
    """Force fixed table layout and explicit tblGrid so Word honors column widths."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tbl = table._tbl
    tblPr = tbl.tblPr
    for el in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(el)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for el in tbl.findall(qn("w:tblGrid")):
        tbl.remove(el)
    grid = OxmlElement("w:tblGrid")
    for w in widths:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(w.twips)))
        grid.append(gc)
    tbl.insert(list(tbl).index(tblPr) + 1, grid)
    table.allow_autofit = False


# ── Indonesian legal date terbilang ──────────────────────────

_HARI_ID = (
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
)

_BULAN_ID = (
    "",
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
)

_SATUAN_ID = (
    "",
    "Satu",
    "Dua",
    "Tiga",
    "Empat",
    "Lima",
    "Enam",
    "Tujuh",
    "Delapan",
    "Sembilan",
    "Sepuluh",
    "Sebelas",
)


def _int_to_terbilang_id(n: int) -> str:
    """Convert a positive integer (1..9999) into Title Case Indonesian words."""
    if n < 0 or n > 9999:
        raise ValueError(f"Number out of supported range (0..9999): {n}")
    if n == 0:
        return "Nol"
    if n < 12:
        return _SATUAN_ID[n]
    if n < 20:
        return f"{_SATUAN_ID[n - 10]} Belas"
    if n < 100:
        tens, rem = divmod(n, 10)
        head = f"{_SATUAN_ID[tens]} Puluh"
        return f"{head} {_int_to_terbilang_id(rem)}" if rem else head
    if n < 200:
        rem = n - 100
        return f"Seratus {_int_to_terbilang_id(rem)}" if rem else "Seratus"
    if n < 1000:
        hundreds, rem = divmod(n, 100)
        head = f"{_SATUAN_ID[hundreds]} Ratus"
        return f"{head} {_int_to_terbilang_id(rem)}" if rem else head
    if n < 2000:
        rem = n - 1000
        return f"Seribu {_int_to_terbilang_id(rem)}" if rem else "Seribu"
    thousands, rem = divmod(n, 1000)
    head = f"{_SATUAN_ID[thousands]} Ribu"
    return f"{head} {_int_to_terbilang_id(rem)}" if rem else head


def date_to_terbilang_id(iso_date: str) -> dict[str, str]:
    """Convert an ISO date string ('YYYY-MM-DD') to Indonesian legal date parts.

    Returns a dict with keys:
      - date_hari: e.g. 'Senin'
      - date_tgl_word: e.g. 'Satu'
      - date_bulan: e.g. 'Juni'
      - date_tahun_word: e.g. 'Dua Ribu Dua Puluh Enam'
      - date_numeric: e.g. '01-06-2026'

    Raises ValueError on malformed or invalid dates.
    """
    if not isinstance(iso_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso_date.strip()):
        raise ValueError(f"Invalid ISO date format (expected YYYY-MM-DD): {iso_date!r}")
    s = iso_date.strip()
    try:
        dt = datetime.date.fromisoformat(s)
    except ValueError as exc:
        raise ValueError(f"Invalid calendar date: {iso_date!r}") from exc

    return {
        "date_hari": _HARI_ID[dt.weekday()],
        "date_tgl_word": _int_to_terbilang_id(dt.day),
        "date_bulan": _BULAN_ID[dt.month],
        "date_tahun_word": _int_to_terbilang_id(dt.year),
        "date_numeric": dt.strftime("%d-%m-%Y"),
    }

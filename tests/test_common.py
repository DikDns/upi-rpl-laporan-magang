from __future__ import annotations

from pathlib import Path

import pytest

import common


def test_skill_and_assets_paths(skill_dir: Path, assets_dir: Path) -> None:
    assert common.get_skill_root() == skill_dir
    assert common.get_assets_dir() == assets_dir
    assert (assets_dir / "upi-logo.png").exists()
    assert (assets_dir / "pks_template.docx").exists()


def test_get_home_respects_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    custom = tmp_path / "custom-home"
    monkeypatch.setenv("RPL_MAGANG_HOME", str(custom))
    assert common.get_home() == custom


def test_get_config_path_legacy_fallback(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_home = tmp_path / "home"
    legacy_dir = fake_home / ".claude" / "magang-tools"
    legacy_dir.mkdir(parents=True)
    legacy_cfg = legacy_dir / "config.json"
    legacy_cfg.write_text('{"program": "Legacy"}', encoding="utf-8")

    monkeypatch.delenv("RPL_MAGANG_HOME", raising=False)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))

    # Read falls back to legacy when primary missing and RPL_MAGANG_HOME unset
    assert common.get_config_path(for_write=False) == legacy_cfg
    assert common.load_config()["program"] == "Legacy"

    # Write always targets primary ~/.rpl-magang/config.json
    primary = fake_home / ".rpl-magang" / "config.json"
    assert common.get_config_path(for_write=True) == primary

    # Once primary exists, read prefers primary
    common.save_config({"program": "Primary"})
    assert common.get_config_path(for_write=False) == primary
    assert common.load_config()["program"] == "Primary"


def test_get_config_path_no_legacy_fallback_when_env_set(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_home = tmp_path / "home"
    legacy_cfg = fake_home / ".claude" / "magang-tools" / "config.json"
    legacy_cfg.parent.mkdir(parents=True)
    legacy_cfg.write_text('{"program": "Legacy"}', encoding="utf-8")

    custom = tmp_path / "isolated"
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))
    monkeypatch.setenv("RPL_MAGANG_HOME", str(custom))

    assert common.get_config_path(for_write=False) == custom / "config.json"
    assert common.load_config() == {}


def test_versioned_path_and_ensure_parent_dir(tmp_path: Path) -> None:
    nested = tmp_path / "a" / "b" / "out.docx"
    common.ensure_parent_dir(nested)
    assert nested.parent.is_dir()

    assert common.versioned_path(nested) == nested
    nested.write_text("v1", encoding="utf-8")
    v2 = common.versioned_path(nested)
    assert v2.name == "out_v2.docx"
    v2.write_text("v2", encoding="utf-8")
    v3 = common.versioned_path(nested)
    assert v3.name == "out_v3.docx"


@pytest.mark.parametrize(
    "iso_date,expected",
    [
        (
            "2026-06-01",
            {
                "date_hari": "Senin",
                "date_tgl_word": "Satu",
                "date_bulan": "Juni",
                "date_tahun_word": "Dua Ribu Dua Puluh Enam",
                "date_numeric": "01-06-2026",
            },
        ),
        (
            "2026-08-17",
            {
                "date_hari": "Senin",
                "date_tgl_word": "Tujuh Belas",
                "date_bulan": "Agustus",
                "date_tahun_word": "Dua Ribu Dua Puluh Enam",
                "date_numeric": "17-08-2026",
            },
        ),
        (
            "2000-02-29",
            {
                "date_hari": "Selasa",
                "date_tgl_word": "Dua Puluh Sembilan",
                "date_bulan": "Februari",
                "date_tahun_word": "Dua Ribu",
                "date_numeric": "29-02-2000",
            },
        ),
        (
            "1999-12-11",
            {
                "date_hari": "Sabtu",
                "date_tgl_word": "Sebelas",
                "date_bulan": "Desember",
                "date_tahun_word": "Seribu Sembilan Ratus Sembilan Puluh Sembilan",
                "date_numeric": "11-12-1999",
            },
        ),
    ],
)
def test_date_to_terbilang_id_valid(iso_date: str, expected: dict[str, str]) -> None:
    assert common.date_to_terbilang_id(iso_date) == expected


@pytest.mark.parametrize(
    "bad_date",
    ["2026-02-30", "2026-6-1", "01-06-2026", "not-a-date", "", "2026-13-01"],
)
def test_date_to_terbilang_id_invalid(bad_date: str) -> None:
    with pytest.raises(ValueError):
        common.date_to_terbilang_id(bad_date)

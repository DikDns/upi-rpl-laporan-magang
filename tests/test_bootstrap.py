from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import bootstrap


def test_bootstrap_check_is_read_only_on_missing_home(
    scripts_dir: Path, tmp_path: Path
) -> None:
    missing_home = tmp_path / "does-not-exist"
    proc = subprocess.run(
        [sys.executable, str(scripts_dir / "bootstrap.py"), "--check", "--home", str(missing_home)],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert not missing_home.exists()
    payload = json.loads(proc.stdout)
    expected_keys = {
        "ok",
        "python_version",
        "home",
        "venv_python",
        "deps_installed",
        "config_path",
        "config_exists",
        "libreoffice",
        "warnings",
    }
    assert expected_keys.issubset(payload.keys())
    assert payload["ok"] is False
    assert payload["deps_installed"] is False
    assert payload["config_exists"] is False


def test_venv_python_cross_os(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    venv_dir = tmp_path / "venv"
    monkeypatch.setattr(bootstrap.platform, "system", lambda: "Windows")
    assert bootstrap._venv_python(venv_dir) == venv_dir / "Scripts" / "python.exe"

    monkeypatch.setattr(bootstrap.platform, "system", lambda: "Linux")
    monkeypatch.setattr(bootstrap.os, "name", "posix")
    assert bootstrap._venv_python(venv_dir) == venv_dir / "bin" / "python"


def test_detect_libreoffice_windows_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake_pf = tmp_path / "Program Files"
    soffice = fake_pf / "LibreOffice" / "program" / "soffice.exe"
    soffice.parent.mkdir(parents=True)
    soffice.write_text("", encoding="utf-8")

    monkeypatch.setattr(bootstrap.shutil, "which", lambda _: None)
    monkeypatch.setattr(bootstrap.platform, "system", lambda: "Windows")
    monkeypatch.setenv("ProgramFiles", str(fake_pf))
    monkeypatch.delenv("ProgramFiles(x86)", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)

    assert bootstrap._detect_libreoffice() == str(soffice)

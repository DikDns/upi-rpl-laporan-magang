#!/usr/bin/env python3
"""
Cross-OS bootstrapper and doctor check for rpl-magang (pure stdlib, Python 3.9+).

Usage:
  python bootstrap.py [--check] [--reinstall] [--home /path/to/home]
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import venv
from pathlib import Path


def _skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _resolve_home(cli_home: str | None) -> Path:
    if cli_home:
        return Path(cli_home).expanduser()
    env_home = os.environ.get("RPL_MAGANG_HOME", "").strip()
    if env_home:
        return Path(env_home).expanduser()
    return Path.home() / ".rpl-magang"


def _resolve_config_path(home: Path, explicit_home: bool) -> Path:
    primary = home / "config.json"
    if primary.exists():
        return primary
    if not explicit_home and not os.environ.get("RPL_MAGANG_HOME", "").strip():
        legacy = Path.home() / ".claude" / "magang-tools" / "config.json"
        if legacy.exists():
            return legacy
    return primary


def _venv_python(venv_dir: Path) -> Path:
    if platform.system() == "Windows" or os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _detect_libreoffice() -> str | None:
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
        candidates = []
        for env_key in ("ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(env_key)
            if base:
                candidates.append(Path(base) / "LibreOffice" / "program" / "soffice.exe")
        local_app = os.environ.get("LOCALAPPDATA")
        if local_app:
            candidates.append(Path(local_app) / "Programs" / "LibreOffice" / "program" / "soffice.exe")
        candidates.extend([
            Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
            Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
        ])
        for cand in candidates:
            if cand.exists():
                return str(cand)
    return None


def _check_deps(python_exe: Path) -> bool:
    if not python_exe.exists():
        return False
    try:
        proc = subprocess.run(
            [str(python_exe), "-c", "import docx, pdfplumber, PIL"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return proc.returncode == 0
    except Exception:
        return False


def run_bootstrap(
    home: Path,
    *,
    check_only: bool = False,
    reinstall: bool = False,
    explicit_home: bool = False,
) -> dict[str, object]:
    warnings: list[str] = []
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if sys.version_info < (3, 9):
        warnings.append(f"Python 3.9+ required, found {py_ver}.")

    venv_dir = home / "venv"
    venv_py = _venv_python(venv_dir)
    req_file = _skill_root() / "requirements.txt"

    if not check_only:
        home.mkdir(parents=True, exist_ok=True)
        if reinstall and venv_dir.exists():
            shutil.rmtree(venv_dir)
        if not venv_py.exists():
            try:
                venv.create(str(venv_dir), with_pip=True)
            except Exception as exc:
                warnings.append(f"Failed to create venv: {exc}")

        if venv_py.exists() and (reinstall or not _check_deps(venv_py)):
            if not req_file.exists():
                warnings.append(f"requirements.txt not found at {req_file}")
            else:
                try:
                    proc = subprocess.run(
                        [str(venv_py), "-m", "pip", "install", "-q", "-r", str(req_file)],
                        capture_output=True,
                        text=True,
                        timeout=300,
                    )
                    if proc.returncode != 0:
                        err = (proc.stderr or proc.stdout or "").strip()
                        warnings.append(f"pip install failed: {err}")
                except Exception as exc:
                    warnings.append(f"pip install error: {exc}")

    deps_ok = _check_deps(venv_py)
    if check_only and not venv_py.exists():
        warnings.append(f"Virtual environment not found at {venv_dir}. Run bootstrap.py without --check.")
    elif check_only and not deps_ok:
        warnings.append("Required dependencies (python-docx, pdfplumber, Pillow) are not installed in venv.")

    cfg_path = _resolve_config_path(home, explicit_home=explicit_home)
    cfg_exists = cfg_path.exists()
    lo_bin = _detect_libreoffice()
    if lo_bin is None:
        warnings.append("LibreOffice not found (optional; needed only for ODT/PDF export).")

    ok = sys.version_info >= (3, 9) and venv_py.exists() and deps_ok

    return {
        "ok": ok,
        "python_version": py_ver,
        "home": str(home),
        "venv_python": str(venv_py),
        "deps_installed": deps_ok,
        "config_path": str(cfg_path),
        "config_exists": cfg_exists,
        "libreoffice": lo_bin,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Bootstrap or check the rpl-magang Python runtime environment."
    )
    parser.add_argument("--check", action="store_true", help="Read-only doctor check (no writes).")
    parser.add_argument("--reinstall", action="store_true", help="Recreate venv and reinstall dependencies.")
    parser.add_argument("--home", default=None, help="Override runtime home directory.")
    args = parser.parse_args()

    home = _resolve_home(args.home)
    result = run_bootstrap(
        home,
        check_only=args.check,
        reinstall=args.reinstall,
        explicit_home=bool(args.home),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()

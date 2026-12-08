# Berkontribusi

Makasih udah mau bantu! Laporan bug, perbaikan, dan masukan sangat dihargai.

## Lapor Bug / Minta Fitur

Buka [issue](https://github.com/DikDns/upi-rpl-laporan-magang/issues). Untuk bug, sertakan:
- Versi pedoman yang dipakai
- Agent + subcommand (`init`, `logbook`, `bab <N>`, `compile`, `pks`, `penilaian`, `doctor`)
- Sistem operasi dan versi Python (`python3 --version`)
- Yang diharapkan vs yang terjadi
- Jika memungkinkan: output `bootstrap.py --check` dan sampel DOCX (tanpa data pribadi)

## Setup Development

```bash
git clone https://github.com/DikDns/upi-rpl-laporan-magang
cd upi-rpl-laporan-magang
python3 skills/rpl-magang/scripts/bootstrap.py --home .venv-dev
```

Install `pytest` ke venv dev lalu jalankan test suite:

```bash
.venv-dev/venv/bin/pip install pytest
.venv-dev/venv/bin/pytest -v
```

(Di Windows PowerShell, gunakan `.venv-dev\venv\Scripts\pip.exe` dan `.venv-dev\venv\Scripts\pytest.exe`.)

## Struktur Repo

```text
skills/rpl-magang/
  SKILL.md             definisi Agent Skill utama + tabel routing
  requirements.txt     dependensi Python dengan batas versi atas
  assets/              logo UPI & template PKS resmi (tokenized, tanpa highlight)
  references/          panduan workflow terpisah per subcommand
  scripts/             bootstrap.py, common.py, dan 6 generator script (Python 3.9+)
tests/                 offline pytest suite
.github/workflows/     CI matrix Ubuntu & Windows (Python 3.9 & 3.12)
```

## Pedoman Kode

- Semua script harus kompatibel dengan **Python 3.9+** (`from __future__ import annotations`).
- Gunakan helper dari `common.py` untuk path, config, versioning, dan layout tabel.
- Pastikan seluruh test di `tests/` lulus sebelum membuka Pull Request.
- Gunakan Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`).

## Lisensi

Kontribusi tunduk pada lisensi [MIT](LICENSE).

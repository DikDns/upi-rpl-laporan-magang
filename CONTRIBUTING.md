# Berkontribusi

Nemu bug, pake pedoman edisi baru, atau mau kirim pull request? Gas aja.

## Lapor bug atau request fitur

Buka [issue](https://github.com/DikDns/upi-rpl-laporan-magang/issues) dan sertain:

- Versi pedoman yang lu pake
- Perintah sama langkah yang dijalanin
- Yang diharapin vs yang kejadian
- Contoh DOCX atau PDF pedoman (sensor data pribadi dulu)

## Setup lokal

```bash
git clone https://github.com/DikDns/upi-rpl-laporan-magang
cd upi-rpl-laporan-magang
npx skills add .
```

### Struktur repo

```text
skills/rpl-magang/
  SKILL.md            router skill sama aturan bersama
  references/         panduan tiap workflow (init, logbook, laporan, pks, penilaian)
  scripts/            script Python (common, bootstrap, init, generator DOCX)
  assets/             logo UPI sama template PKS
  requirements.txt    dependencies Python
tests/                test suite offline (pytest)
.github/workflows/    CI GitHub Actions (Linux & Windows, Python 3.9 & 3.12)
```

### Jalanin test

```bash
python3 skills/rpl-magang/scripts/bootstrap.py --home /tmp/rpl-dev
/tmp/rpl-dev/venv/bin/python -m pip install pytest
/tmp/rpl-dev/venv/bin/python -m pytest -v
```

Di Windows PowerShell, ganti `bin/python` jadi `Scripts/python.exe`.

## Commit

Pake Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`). Subjek singkat aja, jelasin alasannya di body kalau ga keliatan langsung dari diff.

## Lisensi

Kontribusi ngikut lisensi [MIT](LICENSE).

# Berkontribusi

Laporan bug, masukan pedoman edisi baru, dan pull request selalu terbuka.

## Lapor bug atau minta fitur

Buka [issue](https://github.com/DikDns/upi-rpl-laporan-magang/issues) dan sertakan:
- Versi pedoman yang dipakai
- Perintah dan langkah yang dijalankan
- Hasil yang diharapkan vs yang terjadi
- Contoh DOCX atau PDF pedoman (sensor data pribadi lebih dulu)

## Setup lokal

```bash
git clone https://github.com/DikDns/upi-rpl-laporan-magang
cd upi-rpl-laporan-magang
npx skills add .
```

### Struktur repo

```text
skills/rpl-magang/
  SKILL.md            router skill dan aturan bersama
  references/         panduan tiap workflow (init, logbook, laporan, pks, penilaian)
  scripts/            script Python (common, bootstrap, init, generator DOCX)
  assets/             logo UPI dan template PKS
  requirements.txt    dependensi Python
tests/                test suite offline (pytest)
.github/workflows/    CI GitHub Actions (Linux & Windows, Python 3.9 & 3.12)
```

### Menjalankan tes

```bash
python3 skills/rpl-magang/scripts/bootstrap.py --home /tmp/rpl-dev
/tmp/rpl-dev/venv/bin/python -m pip install pytest
/tmp/rpl-dev/venv/bin/python -m pytest -v
```

Di Windows PowerShell, ganti `bin/python` dengan `Scripts/python.exe`.

## Commit

Pakai Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`), subjek singkat, dan jelaskan alasan di body bila tidak jelas dari diff.

## Lisensi

Kontribusi tunduk pada lisensi [MIT](LICENSE).

# Changelog

Semua perubahan penting pada proyek ini dicatat di file ini.
Format mengikuti [Keep a Changelog](https://keepachangelog.com/),
dan proyek ini memakai [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-08

Rilis stabil pertama. Migrasi ke satu skill mandiri di `skills/rpl-magang/` yang diinstall pake `npx skills` (works di Claude Code, Codex, Cursor, Antigravity CLI, Linux, macOS, dan Windows), plus fix bug P0/P1 di generator dan test suite offline penuh.

### Added

- Skill mandiri di `skills/rpl-magang/` (`SKILL.md`, 8 panduan workflow di `references/`, `assets/upi-logo.png`, `assets/pks_template.docx`, `requirements.txt` dengan upper bounds) buat install lewat `npx skills add DikDns/upi-rpl-laporan-magang`.
- `skills/rpl-magang/scripts/common.py` buat helper lintas OS (`RPL_MAGANG_HOME` / `~/.rpl-magang` dengan fallback baca `~/.claude/magang-tools/config.json`, helper DOCX bersama, sama `date_to_terbilang_id`).
- `skills/rpl-magang/scripts/bootstrap.py` buat bikin venv Python 3.9+ otomatis, cek environment pake `--check`, sama deteksi LibreOffice di Linux, macOS, dan Windows.
- Penulisan bab dinamis di `references/laporan-bab.md` yang baca struktur bab langsung dari `config.json` (gantiin `generate_bab_skills.py`, gausah restart agent).
- Konversi tanggal terbilang otomatis di `generate_pks.py` dari field `date_iso` (`YYYY-MM-DD`), override manual tetap jalan.
- Support fenced code block (` ``` ` dan ` ~~~ `) di `generate_laporan.py` biar komentar `#` sama tanda `|` di dalam kode ga salah kebaca jadi heading atau tabel.
- Test suite offline `pytest` di `tests/` sama GitHub Actions CI di `.github/workflows/ci.yml` (`ubuntu-latest` & `windows-latest`, Python `3.9` & `3.12`).

### Fixed

- `generate_laporan.py`: reset nomor halaman body ke desimal mulai `1`, fix footer front matter kalau `cover.md` ga ada, tambah `\s 1` di field caption `SEQ`, urutin `bab1..bab12` secara numerik sebelum `daftar-pustaka` dan `lampiran`, hapus duplikat awalan `BAB` di heading, jaga parser pipe table biar `|` di prosa biasa ga jadi tabel, skala gambar pake Pillow dengan orientasi EXIF dan lebar area cetak dinamis (tinggi maks 16 cm), sesuaikan lebar blok `[SIGN]` jadi 14 cm, scan `lampiran*.md` di `scan_has_tables`/`scan_has_images`, fix deteksi LibreOffice Windows, URI profil `Path.as_uri()`, cleanup folder temp, paksa ekstensi `.docx`, dan bikin parent dir otomatis.
- `init_pedoman.py`: tambah `from __future__ import annotations` buat Python 3.9, pisah error `pdfplumber_not_installed` (exit code `3`) dari `pdf_parse_failed` (exit code `2`), perluas angka Romawi sampe `XII`, dan tambah `program_subtitle`.
- `generate_logbook.py`: support `**bold**`, aman buat nilai `None`, hilangin `()` kosong pas `periode` kosong, dan bikin parent dir otomatis.
- `generate_penilaian.py`: render `posisi_penyelia` di blok tanda tangan, support `program_subtitle` dari config, aman buat nilai `None`, dan bikin parent dir otomatis.
- `generate_pks.py`: hapus 13 sisa `<w:highlight w:val="yellow"/>` di `pks_template.docx`, ganti token di body, tabel bersarang, header/footer, dan split-run pake deduplikasi elemen `lxml` langsung, plus balikin `replaced_count` sama `warnings`.
- `extract_pdf_links.py`: tambah klasifikasi link buat `github`, `jira`, `linear`, `notion`, dan `figma`, plus handle kurung ter-escape `\(` `\)` di URI PDF.
- Bersihin typo karakter Cyrillic di `README.md` dan `KNOWN_LIMITATIONS.md`.

### Removed

- `install.sh`, `install.ps1`, `uninstall.sh`, `.claude-plugin/`, `generate_bab_skills.py`, `.planning/codebase/`, folder root `scripts/`, `assets/`, `templates/`, `docs/`, sama folder skill lama `skills/{init,laporan,laporan-compile,logbook,penilaian-penyelia,pks}/`.

## [1.0.0-rc.1] — 2026-06-12

Rilis perbaikan mesin compile laporan setelah uji pemakaian nyata (peran Test
Engineer). Fokus: **DAFTAR ISI/TABEL/GAMBAR yang beneran kebaca Word**, tata
letak A4 konsisten, sitasi APA, dan output multi-format.

### Added
- Skill `penilaian-penyelia`: generate the official Lembar Penilaian Penyelia DOCX (pedoman v6) — blank for hand-scoring or prefilled with auto-computed Jumlah & Rata-rata.
- `init` now extracts `penilaian_penyelia` indicators from the pedoman into config (with a pedoman-v6 default fallback for existing configs).
- **Output multi-format** via LibreOffice — `--also odt` (default) / `--also pdf` menghasilkan ODT/PDF di samping DOCX. Tahan path berisi spasi (convert lewat tempdir tanpa spasi).
- **Sitasi APA & Daftar Pustaka** — skill `laporan` Step 5: setiap klaim faktual butuh in-text `(Penulis, Tahun)` + entri `daftar-pustaka.md`; section `daftar-pustaka` otomatis hanging indent (APA-7). Bab skills sekarang mengingatkan klaim yang belum tersitasi.
- **Konvensi markdown baru** yang didukung engine: `_italic_`, caption tabel `Tabel: <judul>` (→ DAFTAR TABEL), dan blok tanda tangan `[SIGN] … [/SIGN]`.

### Fixed
- **A4 + PORTRAIT di semua section.**
- **DAFTAR ISI/TABEL/GAMBAR tidak lagi kosong.**
- **Judul bab "BAB I … IV"** dirender dua baris terpusat dalam satu Heading 1.
- **Italic `_..._`** kini ter-parse.
- **Caption gambar & tabel via field SEQ** warna dipaksa hitam.
- **Hanya section dikenal yang di-compile**.
- **Numbered list** restart per list.
- **Paragraf justify**; **Daftar Pustaka** hanging indent (APA).
- **Lembar Pengesahan & blok tanda tangan** memakai tabel borderless.

## [1.0.0-beta.2] — 2026-06-01

Rilis perbaikan setelah uji pemakaian nyata (logbook Test Engineer, ~2 bulan
magang). Fokus: **bug tata letak tabel yang sistemik** + dukungan logbook
yang sesuai praktik (per-pekan, bullet, istilah teknis).

### Fixed
- **Lebar kolom tabel kini dihormati Word** (`tblLayout=fixed` + `tblGrid`).
- **Titik dua blok identitas logbook kini sejajar.**
- **Blok tanda tangan logbook** menjadi 3 baris dengan baris tinggi (~3cm).

### Added
- **Logbook mode per-pekan**, **bullet points per hari**, **rendering inline**, **enrich dari sumber data**, dan **cache identitas mahasiswa** di `config.json`.

## [1.0.0-beta.1] — 2026-05-31

Rilis **public beta** pertama. Empat skill awal lengkap, diuji pada pedoman RPL UPI Cibiru "Versi ke-6 MBKM/P3NK".

[1.0.0]: https://github.com/DikDns/upi-rpl-laporan-magang/releases/tag/v1.0.0
[1.0.0-rc.1]: https://github.com/DikDns/upi-rpl-laporan-magang/releases/tag/v1.0.0-rc.1
[1.0.0-beta.2]: https://github.com/DikDns/upi-rpl-laporan-magang/releases/tag/v1.0.0-beta.2
[1.0.0-beta.1]: https://github.com/DikDns/upi-rpl-laporan-magang/releases/tag/v1.0.0-beta.1

# Changelog

Semua perubahan penting pada proyek ini dicatat di file ini.
Format mengikuti [Keep a Changelog](https://keepachangelog.com/),
dan proyek ini memakai [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-08

Rilis stabil pertama. Migrasi ke satu skill di `skills/rpl-magang/` yang dipasang lewat `npx skills` (jalan di Claude Code, Codex, Cursor, Antigravity, Linux, macOS, dan Windows), disertai perbaikan bug P0/P1 pada generator dan test suite offline penuh.

### Added
- Skill mandiri di `skills/rpl-magang/` (`SKILL.md`, 8 panduan workflow di `references/`, `assets/upi-logo.png`, `assets/pks_template.docx`, dan `requirements.txt` dengan upper bounds) untuk instalasi lewat `npx skills add DikDns/upi-rpl-laporan-magang`.
- `skills/rpl-magang/scripts/common.py` untuk helper lintas OS (`RPL_MAGANG_HOME` / `~/.rpl-magang` dengan fallback baca `~/.claude/magang-tools/config.json`, helper DOCX bersama, dan `date_to_terbilang_id`).
- `skills/rpl-magang/scripts/bootstrap.py` untuk membuat venv Python 3.9+ otomatis, mengecek lingkungan lewat `--check`, dan mendeteksi LibreOffice di Linux, macOS, dan Windows.
- Penulisan bab dinamis di `references/laporan-bab.md` yang membaca struktur bab langsung dari `config.json` (menggantikan `generate_bab_skills.py`, tanpa restart agent).
- Konversi tanggal terbilang otomatis di `generate_pks.py` dari field `date_iso` (`YYYY-MM-DD`), tetap mendukung override manual.
- Dukungan fenced code block (` ``` ` dan ` ~~~ `) di `generate_laporan.py` agar komentar `#` dan karakter `|` di dalam kode tidak salah dibaca sebagai heading atau tabel.
- Test suite offline `pytest` di `tests/` dan GitHub Actions CI di `.github/workflows/ci.yml` (`ubuntu-latest` dan `windows-latest`, Python `3.9` dan `3.12`).

### Fixed
- `generate_laporan.py`: reset nomor halaman body ke desimal mulai `1`, perbaiki footer front matter saat `cover.md` tidak ada, tambah `\s 1` pada field caption `SEQ`, urutkan `bab1..bab12` secara numerik sebelum `daftar-pustaka` dan `lampiran`, bersihkan duplikasi awalan `BAB` di heading, jaga parser pipe table dari `|` di prosa biasa, skalakan gambar lewat Pillow dengan orientasi EXIF dan lebar area cetak dinamis (maks tinggi 16 cm), sesuaikan lebar blok `[SIGN]` menjadi 14 cm, pindai `lampiran*.md` pada `scan_has_tables`/`scan_has_images`, perbaiki deteksi LibreOffice Windows, URI profil `Path.as_uri()`, cleanup folder temp, paksa ekstensi `.docx`, dan buat parent dir otomatis.
- `init_pedoman.py`: tambahkan `from __future__ import annotations` untuk kompatibilitas Python 3.9, pisahkan error `pdfplumber_not_installed` (exit code `3`) dari `pdf_parse_failed` (exit code `2`), perluas angka Romawi ke `I..XII`, dan tambahkan `program_subtitle`.
- `generate_logbook.py`: dukung `**bold**`, tahan nilai `None`, hapus `()` kosong saat `periode` kosong, dan buat parent dir otomatis.
- `generate_penilaian.py`: tampilkan `posisi_penyelia` pada blok tanda tangan, dukung `program_subtitle` dari config, tahan nilai `None`, dan buat parent dir otomatis.
- `generate_pks.py`: hapus 13 sisa `<w:highlight w:val="yellow"/>` dari `pks_template.docx`, dukung penggantian token pada body, tabel bersarang, header/footer, dan split-run dengan deduplikasi elemen `lxml` langsung, serta kembalikan `replaced_count` dan `warnings`.
- `extract_pdf_links.py`: perluas klasifikasi tautan ke `github`, `jira`, `linear`, `notion`, dan `figma`, serta tangani tanda kurung ter-escape `\(` `\)` di URI PDF.
- Bersihkan typo karakter Cyrillic di `README.md` dan `KNOWN_LIMITATIONS.md`.

### Removed
- `install.sh`, `install.ps1`, `uninstall.sh`, `.claude-plugin/`, `generate_bab_skills.py`, `.planning/codebase/`, direktori root `scripts/`, `assets/`, `templates/`, `docs/`, dan folder skill lama `skills/{init,laporan,laporan-compile,logbook,penilaian-penyelia,pks}/`.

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

# Changelog

Semua perubahan penting pada proyek ini dicatat di file ini.
Format mengikuti [Keep a Changelog](https://keepachangelog.com/),
dan proyek ini memakai [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2026-12-08

Rilis stabil pertama! Migrasi penuh ke arsitektur **Unified Agent Skill** (`skills/rpl-magang/`) yang kompatibel lintas agent (Claude Code, Codex, Cursor, Antigravity) dan lintas OS (Linux, macOS, Windows), disertai perbaikan seluruh bug P0/P1 engine dan test suite offline penuh.

### Added
- **Unified Agent Skill** di `skills/rpl-magang/` (instalasi via `npx skills add DikDns/upi-rpl-laporan-magang`) lengkap dengan `SKILL.md`, 8 panduan workflow di `references/`, bundled assets (`upi-logo.png`, `pks_template.docx`), dan `requirements.txt` dengan upper bounds.
- **`scripts/common.py`**: helper lintas OS terpusat (`get_skill_root`, `get_assets_dir`, `get_home` via `RPL_MAGANG_HOME` / `~/.rpl-magang` dengan fallback baca legacy `~/.claude/magang-tools`, `load_config`, `save_config`, `ensure_parent_dir`, `versioned_path`, `set_cell_border`, `set_fixed_layout`, dan `date_to_terbilang_id`).
- **`scripts/bootstrap.py`**: bootstrapper venv & doctor check pure-stdlib (Python 3.9+) dengan flag `--check`, `--reinstall`, `--home`, serta deteksi LibreOffice lintas Linux/macOS/Windows.
- **Dynamic chapter writer** (`references/laporan-bab.md`): menggantikan generator skill statis `generate_bab_skills.py` sehingga `bab <N>` langsung membaca outline dari `config.json` tanpa perlu restart agent.
- **Auto terbilang tanggal PKS**: `generate_pks.py` kini menerima `date_iso` (`YYYY-MM-DD`) dan menurunkan 5 field tanggal hukum Indonesia secara otomatis (dengan override manual tetap didukung).
- **Fenced code blocks** (` ``` ` / ` ~~~ `) di `generate_laporan.py` agar komentar `#` dan karakter `|` di dalam kode tidak salah di-parse sebagai heading atau tabel.
- **Offline `pytest` suite** di `tests/` + **GitHub Actions CI** (`.github/workflows/ci.yml`) pada matrix `ubuntu-latest` × `windows-latest` dan Python `3.9` × `3.12`.

### Fixed
- **Reset nomor halaman body ke `1`**: section isi kini menyetel `w:pgNumType w:fmt="decimal" w:start="1"`, front matter memakai `lowerRoman start=1`, cover tanpa footer, dan kasus tanpa `cover.md` tetap memberi footer Romawi pada `sects[0]`.
- **Reset caption `SEQ` per bab**: field caption kini memakai `SEQ Gambar \* ARABIC \s 1` dan `SEQ Tabel \* ARABIC \s 1`.
- **Urutan bab dinamis**: `bab\d+` diurutkan secara numerik sebelum `daftar-pustaka` dan `lampiran`, mendukung angka Romawi `I..XII`, dan melempar `ValueError` pada direktori section kosong.
- **Anti-duplikasi judul bab**: awalan `BAB [IVX0-9]+[:.\-–—]*` pada heading `# ` bab dibersihkan otomatis.
- **Guard pipe table**: tanda `|` di dalam prosa biasa tidak lagi dianggap sebagai tabel Markdown.
- **Sizing gambar via Pillow**: gambar kecil tidak lagi di-*upscale* dan tinggi gambar portrait dibatasi maksimal 16cm.
- **Lebar blok tanda tangan `[SIGN]`**: disesuaikan menjadi `8cm + 6cm = 14cm` agar pas di area cetak A4.
- **Scan tabel & gambar**: `scan_has_tables` dan `scan_has_images` kini memindai `bab*.md` dan `lampiran*.md` serta mengabaikan isi blok kode.
- **LibreOffice lintas OS & cleanup**: deteksi path Windows, URI profil via `Path.as_uri()`, pembersihan direktori temp di blok `finally`, pemaksaan ekstensi `.docx` jika output berakhiran `.pdf`, dan `ensure_parent_dir`.
- **`init_pedoman.py`**: memisahkan error `pdfplumber_not_installed` (exit code 3) dari `pdf_parse_failed` (exit code 2), memperluas `ROMAN` ke `I..XII`, dan menambahkan default `program_subtitle`.
- **`generate_logbook.py`**: mendukung `**bold**` selain `*italic*` dan `` `code` ``, aman terhadap nilai `None`, menghilangkan `()` kosong bila `periode` kosong, dan `ensure_parent_dir`.
- **`generate_penilaian.py`**: merender `posisi_penyelia` di blok tanda tangan bila diisi, mendukung `program_subtitle` dari config, null-safe, dan `ensure_parent_dir`.
- **`generate_pks.py`**: membersihkan 13 sisa `<w:highlight w:val="yellow"/>` dari `pks_template.docx`, mengganti token di body, tabel (termasuk nested), header/footer, dan split-run fallback, serta mengembalikan `replaced_count` dan `warnings`.
- **`extract_pdf_links.py`**: memperluas klasifikasi ke `clickup`, `gitlab`, `github`, `jira`, `linear`, `notion`, `figma`, `google`, `email`, `other`, serta menangani tanda kurung ter-escape `\(` `\)` di URI PDF.
- Memperbaiki typo karakter Cyrillic confusable di `README.md` dan `KNOWN_LIMITATIONS.md`.

### Removed
- Installer lama (`install.sh`, `install.ps1`, `uninstall.sh`), `.claude-plugin/`, `generate_bab_skills.py`, direktori root `scripts/`, `assets/`, `templates/`, `docs/`, dan skill terpisah lama `skills/{init,laporan,laporan-compile,logbook,penilaian-penyelia,pks}/`.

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

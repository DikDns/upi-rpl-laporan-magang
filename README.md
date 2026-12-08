<div align="center">

# rpl-magang

**magang, ~~tulis~~ prompting, beres**

Unified Agent Skill buat anak RPL UPI Cibiru. Bikin logbook, laporan magang, PKS, sama lembar penilaian penyelia yang ngikut pedoman dan format dokumen kampus — jalan di Claude Code, Codex, Cursor, Antigravity, dan agent lain yang mendukung [Agent Skills](https://agentskills.io/).

Kasih PDF pedoman sekali doang, sisanya biar skill yang handle. Dari struktur bab dinamis, cover, lembar pengesahan, heading, daftar isi otomatis, sampai PKS dan lembar penilaian, semua otomatis.

![Status](https://img.shields.io/badge/status-stable-brightgreen) ![Versi](https://img.shields.io/badge/versi-1.0.0-blue) ![Lisensi](https://img.shields.io/badge/lisensi-MIT-green)

</div>

## Installation

Install langsung via [`skills` CLI](https://github.com/vercel-labs/skills) (lintas OS: Linux, macOS, Windows):

```bash
npx skills add DikDns/upi-rpl-laporan-magang
```

Runtime Python (`python-docx`, `pdfplumber`, `Pillow`) di-bootstrap otomatis ke `~/.rpl-magang/venv` saat pertama kali dipakai — tidak perlu installer terpisah atau restart agent.

> 💡 Tetap periksa hasil DOCX sebelum dikumpulkan. Detail batasan ada di [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).

## Workflows

Semua alur tergabung dalam satu skill unified (`rpl-magang`):

| Subcommand / Intent | Buat apa |
|---------------------|----------|
| `init` | Jalanin sekali di awal. Baca PDF pedoman, ekstrak struktur bab, format, komponen penilaian, dan simpan ke `~/.rpl-magang/config.json`. |
| `logbook` | Bikin logbook mingguan / dua mingguan (*Catatan Harian & Kehadiran*) jadi DOCX. Mendukung mode satuan, batch, dan import PDF/catatan (termasuk ekstraksi link ClickUp, GitLab, GitHub, Jira, Linear, Notion, Figma, Google Docs). |
| `cover`, `lembar-pengesahan`, `kata-pengantar`, `daftar-pustaka`, `lampiran` | Tulis section front matter & back matter laporan sebagai draft `.md`. |
| `bab <N>` | Tulis bab apa pun secara dinamis (`bab 1`, `bab 2`, `bab 3`, `bab 4`, ... hingga `bab 12`) langsung mengikuti struktur pedoman di `config.json` — tanpa perlu generate skill baru atau restart. Mengingatkan sisi RPL/SE dan sitasi APA. |
| `compile` | Gabung semua section `.md` jadi satu DOCX A4 lengkap — DAFTAR ISI/TABEL/GAMBAR otomatis, nomor halaman Romawi/Arabic, bisa ekspor ODT/PDF opsional via LibreOffice. |
| `pks` | Isi template resmi PKS UPI (hanya data mitra + tanggal; dukung `date_iso` konversi terbilang otomatis). Semua pasal dan bagian UPI tetap verbatim. |
| `penilaian` | Bikin *Lembar Penilaian Penyelia* sesuai pedoman — kosong buat diisi tangan atau prefilled dengan hitung Jumlah & Rata-rata otomatis. |
| `doctor` | Cek kesehatan runtime Python, dependensi, config, dan LibreOffice (read-only). |
| *(tanpa argumen)* | Tampilkan status dashboard: kondisi config, identitas tersimpan, progress draft bab, dan langkah selanjutnya. |

## Examples

### Claude Code

```text
/rpl-magang init ~/Downloads/Pedoman_MBKM.pdf
/rpl-magang logbook
/rpl-magang cover
/rpl-magang bab 1
/rpl-magang compile
/rpl-magang pks
/rpl-magang penilaian
/rpl-magang doctor
```

### Codex

```text
$rpl-magang init ~/Downloads/Pedoman_MBKM.pdf
$rpl-magang bab 3
$rpl-magang compile
```

### Natural Language (Claude Code, Codex, Cursor, Antigravity)

```text
"Tolong setup rpl-magang pakai pedoman di ~/Downloads/Pedoman_MBKM.pdf"
"Bikinin logbook minggu ke-4 dari catatan ini..."
"Bantu tulis Bab 3 laporan magang saya"
"Compile semua draft di ./laporan-draft jadi Laporan_MBKM.docx dan PDF"
"Buatkan PKS untuk PT Contoh Teknologi tanggal 2026-06-01"
```

## How It Works

1. **Bootstrap otomatis**: `scripts/bootstrap.py` membuat virtual environment terisolasi di `~/.rpl-magang/venv` (bisa di-override lewat `RPL_MAGANG_HOME`) dan menginstall dependensi. Jika kamu punya config lama dari `~/.claude/magang-tools/config.json`, config tersebut tetap terbaca otomatis.
2. **Satu skill, banyak referensi**: `skills/rpl-magang/SKILL.md` merutekan permintaan ke panduan spesifik di `skills/rpl-magang/references/`.
3. **Engine Python teruji**: Script generator di `skills/rpl-magang/scripts/` menghasilkan DOCX A4 sesuai standar kampus:
   - Cover dan Lembar Pengesahan satu halaman penuh lengkap dengan logo UPI dan `program_subtitle` yang dapat dikonfigurasi.
   - Heading hitam bergaya kampus (BAB 14pt tengah, sub-bab 12pt kiri) yang terbaca oleh Word TOC.
   - Nomor halaman tepat: cover tanpa nomor, front matter Romawi kecil (`i, ii, ...`), body mulai `1` (`w:pgNumType w:fmt="decimal" w:start="1"`).
   - Caption `SEQ` per bab (`\s 1`), blok kode (` ``` ` / ` ~~~ `), tabel fixed-layout, gambar otomatis disesuaikan dengan Pillow (tidak *upscale* foto kecil, tinggi potret maks 16cm), blok tanda tangan `[SIGN]` pas di 14cm, dan daftar pustaka APA hanging indent.

Sintaks Markdown lengkap yang didukung compiler ada di [skills/rpl-magang/references/markdown-conventions.md](skills/rpl-magang/references/markdown-conventions.md).

## Dependencies

- **Python 3.9+** (`python-docx`, `pdfplumber`, `Pillow` terinstall otomatis di venv oleh `bootstrap.py`)
- **Node.js / `npx`** — hanya untuk instalasi lewat `npx skills add`
- **LibreOffice** — opsional, hanya bila ingin ekspor ODT/PDF pada `compile`

## Docs

| Dokumen | Isinya |
|---------|--------|
| [skills/rpl-magang/SKILL.md](skills/rpl-magang/SKILL.md) | Definisi Agent Skill utama & tabel routing |
| [skills/rpl-magang/references/markdown-conventions.md](skills/rpl-magang/references/markdown-conventions.md) | Sintaks Markdown yang dikenali engine laporan |
| [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) | Batasan rilis v1.0.0 dan hal yang perlu dicek manual |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Cara lapor bug, setup dev, dan menjalankan test |
| [CHANGELOG.md](CHANGELOG.md) | Riwayat perubahan tiap versi |

## License

[MIT](LICENSE).

<div align="center">

Dibikin buat anak RPL UPI Cibiru.
Nemu bug atau ada masukan? Mampir ke [Issues](https://github.com/DikDns/upi-rpl-laporan-magang/issues).

</div>

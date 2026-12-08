<div align="center">

# rpl-magang

**magang, ~~tulis~~ prompting, beres**

Skill buat anak RPL UPI Cibiru. Bikin logbook, laporan magang, PKS, sama lembar penilaian penyelia yang ngikut pedoman dan format dokumen kampus. Works di Claude Code, Codex, Cursor, dan Antigravity CLI.

Kasih PDF pedoman sekali doang, sisanya biar skill yang handle. Dari struktur bab, cover, lembar pengesahan, heading, daftar isi, sampe PKS, keluar jadi DOCX rapi.

![Status](https://img.shields.io/badge/status-stable-brightgreen) ![Versi](https://img.shields.io/badge/versi-1.0.0-blue) ![Lisensi](https://img.shields.io/badge/lisensi-MIT-green) [![skills.sh](https://skills.sh/b/DikDns/upi-rpl-laporan-magang)](https://skills.sh/DikDns/upi-rpl-laporan-magang)

</div>

## Instalasi

Install pake `npx skills` (jalan di Linux, macOS, dan Windows):

```bash
npx skills add DikDns/upi-rpl-laporan-magang
```

Install globally:

```bash
npx skills add DikDns/upi-rpl-laporan-magang -g
```

Update atau hapus:

```bash
npx skills update
npx skills remove rpl-magang
```

Dependensi Python (`python-docx`, `pdfplumber`, `Pillow`) otomatis dipasang ke `~/.rpl-magang/venv` pas pertama kali dipake. Gausah ribet restart agent.

Tetap periksa hasil DOCX sebelum dikumpulin. Baca beberapa limitation yang ada di [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md).

## Cara pakai

Panggil skill `rpl-magang` pake subcommand atau terserah gaperlu panggil skill juga bisa

Claude Code:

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

Codex:

```text
$rpl-magang init ~/Downloads/Pedoman_MBKM.pdf
$rpl-magang logbook
$rpl-magang bab 1
$rpl-magang compile
```

Contoh, tanpa panggil skill:

- "Setup pedoman magang dari ~/Downloads/Pedoman_MBKM.pdf"
- "Bikin logbook minggu 3"
- "Tulis bab 2 laporan magang"
- "Compile laporan magang jadi docx sama pdf"
- "Bikin PKS buat PT Contoh"

| Perintah                                                                     | Kegunaan                                                                                                                                     |
| ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `init`                                                                       | Baca PDF pedoman sekali, review struktur bab dan format, simpan ke `~/.rpl-magang/config.json`.                                              |
| `logbook`                                                                    | Bikin logbook mingguan, batch, atau import dari catatan/PDF jadi DOCX.                                                                       |
| `cover`, `lembar-pengesahan`, `kata-pengantar`, `daftar-pustaka`, `lampiran` | Tulis section non-bab sebagai draft `.md`.                                                                                                   |
| `bab <N>`                                                                    | Tulis bab ke-N (`bab 1` sampai `bab 12`) langsung ngikut outline pedoman di `config.json`.                                                   |
| `compile`                                                                    | Gabung semua draft `.md` jadi satu DOCX A4 lengkap dengan DAFTAR ISI/TABEL/GAMBAR, nomor halaman Romawi/Arabic, dan ekspor ODT/PDF opsional. |
| `pks`                                                                        | Isi template resmi PKS UPI (hanya data mitra dan tanggal, terbilang otomatis dari `YYYY-MM-DD`).                                             |
| `penilaian`                                                                  | Bikin Lembar Penilaian Penyelia (kosong buat diisi tangan, atau prefilled dengan Jumlah dan Rata-rata).                                      |
| `doctor`                                                                     | Cek Python, venv, dependensi, config, dan LibreOffice.                                                                                       |
| _(tanpa argumen)_                                                            | Tampilkan status config dan progress draft laporan.                                                                                          |

## Cara kerja

Pas `init`, script langsung baca PDF pedoman untuk mengambil struktur bab, aturan format (font, margin, spasi, sitasi), dan komponen penilaian. Lu review dulu, baru disimpan ke `~/.rpl-magang/config.json` (bisa diubah lewat `RPL_MAGANG_HOME`).

> [!NOTE]
> Config lama di `~/.claude/magang-tools/config.json` masih kebaca otomatis (deprecated; config baru disimpen di `~/.rpl-magang/config.json`).

Tiap bagian laporan ditulis dulu sebagai `.md` di `./laporan-draft/`, lalu `compile` menggabungkannya jadi satu DOCX A4:

- Cover dan Lembar Pengesahan satu halaman penuh lengkap dengan logo UPI.
- Heading mengikuti gaya kampus (BAB 14pt tebal rata tengah, sub-bab 12pt tebal rata kiri, hitam).
- DAFTAR ISI, DAFTAR TABEL, dan DAFTAR GAMBAR pakai field Word (`updateFields=true`).
- Gambar `![keterangan](path)` diskalakan otomatis lewat Pillow (orientasi EXIF aman, gambar kecil tidak pecah, foto portrait dibatasi tinggi 16 cm) dengan caption `Gambar B.N`.
- Blok kode ` ``` ` tetap monospace; `#` dan `|` di dalam kode tidak salah dibaca sebagai heading atau tabel.
- Sitasi dan Daftar Pustaka mengikuti format APA dengan hanging indent otomatis.

Aturan sintaks Markdown lengkap ada di [skills/rpl-magang/references/markdown-conventions.md](skills/rpl-magang/references/markdown-conventions.md).

Untuk PKS, script mengisi placeholder mitra pada template resmi tanpa mengubah pasal atau teks PIHAK KESATU.

## Dependencies

- Node.js (untuk `npx skills`)
- Python 3.9 ke atas (`python-docx`, `pdfplumber`, `Pillow` dipasang otomatis ke `~/.rpl-magang/venv`)
- LibreOffice (opsional, untuk ekspor `.odt` dan `.pdf` saat `compile`)

## Dokumen lain

| File                                                                                                         | Isi                                     |
| ------------------------------------------------------------------------------------------------------------ | --------------------------------------- |
| [skills/rpl-magang/references/markdown-conventions.md](skills/rpl-magang/references/markdown-conventions.md) | Sintaks Markdown yang dikenali compiler |
| [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md)                                                                 | Batasan yang diketahui                  |
| [CONTRIBUTING.md](CONTRIBUTING.md)                                                                           | Panduan kontribusi dan tes lokal        |
| [CHANGELOG.md](CHANGELOG.md)                                                                                 | Catatan perubahan tiap versi            |

## Lisensi

[MIT](LICENSE).

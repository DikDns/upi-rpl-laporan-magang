# Batasan yang Diketahui (v1.0.0)

> Status: **`1.0.0` (Stable)** — teruji otomatis lintas OS (Linux & Windows) pada Python 3.9–3.12.
> Selalu **periksa hasil DOCX secara manual** sebelum dikumpulkan ke prodi atau mitra.

## Parsing Pedoman (`init`)
- Divalidasi pada pedoman RPL UPI Cibiru "Versi ke-6 MBKM/P3NK". **Versi pedoman lain** atau tata letak PDF yang jauh berbeda dapat menghasilkan ekstraksi yang kurang lengkap — selalu periksa pada tahap review `init`.
- PDF hasil scan / berbasis gambar tanpa lapisan teks **tidak dapat diekstrak otomatis** dan akan beralih ke fallback input manual.
- Komponen penilaian dan struktur bab diekstrak secara heuristik; konfirmasi pengguna tetap diperlukan.

## Laporan (`compile`, `cover`, `lembar-pengesahan`, `bab <N>`)
- Distribusi vertikal cover & lembar pengesahan memakai jarak tetap yang dioptimalkan untuk A4 — nama atau judul yang sangat panjang dapat menggeser posisi blok ke halaman berikutnya.
- Gambar diskalakan otomatis memakai Pillow (tidak *upscale* gambar kecil, lebar maks 14cm, tinggi portrait maks 16cm). Gambar dengan rasio aspek sangat ekstrem tetap disarankan dicek tampilannya di Word/LibreOffice.
- Penomoran `Gambar X.Y` dan `Tabel X.Y` berbasis nama file section (`bab3.md` → `3.x`, `lampiran.md` → `L.x`); section dengan nama lain memakai penomoran berurutan biasa.
- Skenario peran magang **non-coding** (admin, desain, QA, ops) dibantu lewat pengingat sisi RPL — kedalaman teknis tetap bergantung pada materi yang diberikan mahasiswa.

## PKS (`pks`)
- Pengisian terikat pada 15 `{{TOKEN}}` di template bawaan (`skills/rpl-magang/assets/pks_template.docx`). Jika template resmi kampus berubah total, template kustom baru perlu diberi token yang sesuai.
- Logo UPI & logo perusahaan serta nomor surat kedua pihak (`NOMOR: ___`) tetap diisi manual di DOCX sebelum dicetak.
- Tanggal terbilang kini dapat diturunkan otomatis dari `date_iso` (`YYYY-MM-DD`), dan tetap bisa di-override manual per field bila diperlukan.

## Field Word & Output Multi-Format
- DAFTAR ISI, DAFTAR TABEL/GAMBAR, caption `SEQ`, dan nomor halaman memakai **field Word** dengan `updateFields=true`. Saat dibuka di **Microsoft Word / LibreOffice Writer**, field diperbarui otomatis (atau klik kanan → **Update Field** bila diminta).
- Di **Google Docs**, DAFTAR ISI tampil native, namun daftar tabel/gambar mungkin memerlukan satu kali buka & Update Field di Word/LibreOffice (atau ekspor PDF) agar nomor halaman terisi akurat.
- Output tambahan **ODT/PDF** (`--also`) membutuhkan **LibreOffice** terpasang; tanpa LibreOffice, compiler tetap menghasilkan `.docx`.

## Lingkungan
- Diuji otomatis via GitHub Actions pada **Ubuntu Linux** dan **Windows** (Python 3.9 dan 3.12). macOS didukung dengan jalur deteksi LibreOffice `/Applications/LibreOffice.app`.
- Membutuhkan **Python 3.9+** (`python-docx`, `pdfplumber`, `Pillow` di-bootstrap otomatis ke `~/.rpl-magang/venv`).

## Cara Melapor
Menemukan bug? Buka issue di <https://github.com/DikDns/upi-rpl-laporan-magang/issues> — sertakan versi pedoman, subcommand yang dijalankan, pesan error, dan (jika memungkinkan) contoh hasil DOCX tanpa data pribadi.

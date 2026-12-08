# Batasan yang diketahui

Status: `1.0.0`. Selalu periksa hasil DOCX secara manual sebelum dikumpulkan.

Skill ini sudah diuji pada pedoman RPL UPI Cibiru Versi ke-6 (MBKM/P3NK) beserta test suite offline lintas OS. Hal-hal berikut tetap perlu diperhatikan.

## Parsing pedoman (`init`)

- Ekstraktor PDF divalidasi pada pedoman Versi ke-6. Edisi pedoman lain atau format PDF berbeda bisa meleset, jadi selalu cek hasil ekstraksi di Step 4 review.
- PDF hasil scan tanpa lapisan teks tidak bisa diparse otomatis dan akan jatuh ke input manual (exit code `2`).
- Komponen penilaian dan struktur bab diekstrak secara heuristik; koreksi di tahap review sebelum menyimpan config.

## Laporan (`laporan` dan `compile`)

- Distribusi vertikal cover dan lembar pengesahan memakai jarak tetap yang disetel untuk kertas A4. Nama atau judul yang sangat panjang dapat menggeser posisi vertikal.
- Penomoran `Gambar B.N` dan `Tabel B.N` mengikuti nama file (`bab3.md` menjadi `3.x`, `lampiran.md` menjadi `L.x`). File dengan nama di luar pola itu memakai penomoran berurutan biasa.
- Skenario magang non-coding (admin, desain, QA, ops) dibantu lewat pengingat aspek RPL, tetapi kualitas isi tetap bergantung pada input mahasiswa.

## PKS (`pks`)

- Pengisian mengandalkan placeholder `{{TOKEN}}` pada template bawaan (`skills/rpl-magang/assets/pks_template.docx`). Jika kampus merilis template resmi dengan tata letak baru, gunakan `--template` atau perbarui tokennya.
- Data PIHAK KESATU (UPI) bersifat tetap di template bawaan. Jika pejabat penandatangan berubah, pakai `--template` dengan file yang sudah disesuaikan.
- Logo instansi dan nomor dokumen (`NOMOR: ___`) tetap diisi manual setelah DOCX jadi.

## Field Word dan ekspor

- DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR, caption `SEQ`, dan nomor halaman memakai field Word (`updateFields=true`). Microsoft Word dan LibreOffice Writer memperbaruinya saat file dibuka; jika belum terisi, klik kanan lalu pilih Update Field.
- Di Google Docs murni, DAFTAR ISI tampil native, tetapi daftar tabel dan gambar hanya berupa snapshot. Update sekali di Word/LibreOffice atau ekspor ke PDF agar nomor halaman akurat.
- Ekspor ODT dan PDF (`--also`) memerlukan LibreOffice. Tanpa LibreOffice, compiler hanya membuat `.docx`.

## Lapor bug

Buka issue di <https://github.com/DikDns/upi-rpl-laporan-magang/issues> dengan menyertakan versi pedoman, perintah yang dijalankan, dan contoh hasil DOCX jika memungkinkan.

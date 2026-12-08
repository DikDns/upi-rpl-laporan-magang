# Known limitations

> [!WARNING]
> Status: `1.0.0`. Tetap cek hasil DOCX secara manual sebelum dikumpulin.

Skill ini udah dites pake pedoman RPL UPI Cibiru Versi ke-6 (MBKM/P3NK) dan test suite offline lintas OS. Beberapa hal di bawah masih perlu lu perhatiin.

## Parsing pedoman (`init`)

- Ekstraktor PDF divalidasi di pedoman Versi ke-6. Kalau pedoman lu edisi lain atau format PDF-nya beda, hasil parse bisa meleset. Selalu cek di Step 4 review sebelum disimpan.
- PDF hasil scan tanpa teks ga bisa diparse otomatis dan langsung jatuh ke input manual (exit code `2`).
- Komponen penilaian sama struktur bab diambil secara heuristik, jadi koreksi dulu kalau ada yang aneh.

## Laporan (`laporan` dan `compile`)

- Jarak vertikal di cover sama lembar pengesahan pake spasi tetap buat kertas A4. Kalau nama atau judul kepanjangan, posisinya bisa agak geser.
- Penomoran `Gambar B.N` dan `Tabel B.N` ngikut nama file (`bab3.md` jadi `3.x`, `lampiran.md` jadi `L.x`). File di luar pola itu pake nomor urut biasa.
- Buat peran magang non-coding (admin, desain, QA, ops), skill kasih reminder sisi RPL-nya, tapi kualitas akhirnya tetap tergantung input lu.

## PKS (`pks`)

- Pengisian PKS ngandelin placeholder `{{TOKEN}}` di template bawaan (`skills/rpl-magang/assets/pks_template.docx`). Kalau kampus ganti format template resmi, pake `--template` atau update tokennya.
- Bagian PIHAK KESATU (UPI) fix di template bawaan. Kalau pejabat penandatangan ganti, pake `--template` dengan file yang udah lu ubah.
- Logo instansi sama nomor dokumen (`NOMOR: ___`) tetap lu isi manual setelah DOCX jadi.

## Field Word dan export

- DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR, caption `SEQ`, sama nomor halaman pake field Word (`updateFields=true`). Word sama LibreOffice Writer auto-refresh pas dibuka; kalau belum keisi, klik kanan terus pilih Update Field.
- Di Google Docs murni, DAFTAR ISI tampil native, tapi daftar tabel dan gambar cuma snapshot. Update sekali di Word/LibreOffice atau export ke PDF biar nomor halamannya pas.
- Export ODT dan PDF (`--also`) butuh LibreOffice. Tanpa LibreOffice, compiler cuma bikin `.docx`.

## Lapor bug

Buka issue di <https://github.com/DikDns/upi-rpl-laporan-magang/issues>. Sertain versi pedoman, perintah yang lu jalanin, sama contoh DOCX-nya kalau bisa.

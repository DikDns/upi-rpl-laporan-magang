# Konvensi Markdown (`generate_laporan.py`)

Referensi sintaks Markdown yang dikenali oleh mesin kompilasi `generate_laporan.py` saat menyusun draft `.md` menjadi DOCX A4.

## Sintaks yang Didukung

| Sintaks | Hasil di DOCX |
|---------|---------------|
| `**tebal**` | **bold** |
| `*miring*` atau `_miring_` | *italic* — pakai untuk istilah teknis/asing |
| `` `kode` `` | monospace (`Courier New`) — perintah, nama file, simbol |
| ```` ``` ```` atau `~~~` | blok kode monospace (`Courier New`, rata kiri, `#` dan `\|` tidak di-parse sebagai heading/tabel) |
| `# JUDUL` | Heading 1 (rata tengah, tebal, masuk DAFTAR ISI). Di file `babN.md`, otomatis menjadi dua baris `BAB <ROMAN>` / `JUDUL` (awalan duplikat `BAB I` dll. dibersihkan otomatis) |
| `## Sub` / `### Sub-sub` / `#### Sub-4` | Heading 2/3/4 (rata kiri, hitam, masuk DAFTAR ISI hingga level 3) |
| `- item` / `* item` | bullet list |
| `1. item` / `2. item` | numbered list (restart per list, tidak melanjutkan nomor dari bab sebelumnya) |
| `![keterangan](images/x.png)` (baris sendiri) | gambar rata tengah (skala otomatis via Pillow: tidak *upscale* gambar kecil, lebar maks 14cm, tinggi maks 16cm) + caption `Gambar B.N` (`SEQ Gambar \* ARABIC \s 1`) |
| `Tabel: <judul>` (baris sendiri di atas tabel) | caption `Tabel B.N` (`SEQ Tabel \* ARABIC \s 1`) + masuk DAFTAR TABEL |
| pipe table (`\| a \| b \|`) | tabel `Table Grid` fixed-layout selebar area cetak (tanda `\|` di tengah prosa biasa tidak dianggap tabel) |
| `[SIGN] ... [/SIGN]` | blok tanda tangan rata kanan (tabel borderless 2 kolom: kiri 8cm, kanan 6cm, pas di area cetak 14cm) |
| `daftar-pustaka.md` | paragraf rata kiri dengan *hanging indent* APA otomatis |

## Contoh

### Gambar

```markdown
![Dashboard aplikasi internal](images/dashboard.png)
```

### Tabel dengan Caption

```markdown
Tabel: Teknologi yang digunakan

| Kategori | Tools |
|----------|-------|
| Bahasa   | Go, Python |
| CI/CD    | GitLab CI |
```

### Blok Kode

````markdown
```python
# Komentar ini tidak akan menjadi Heading 1
result = a | b
```
````

### Blok Tanda Tangan

```markdown
[SIGN]
Bandung, Juni 2026
Penulis,



Nama Mahasiswa
[/SIGN]
```

## Penomoran Gambar, Tabel, dan Halaman

- Prefix `B` pada `Gambar B.N` / `Tabel B.N` diambil dari nama file (`bab3.md` → `3`, `lampiran.md` → `L`), dan field `SEQ` menyertakan `\s 1` agar reset otomatis di setiap Heading 1.
- Urutan kompilasi otomatis: `cover` → `lembar-pengesahan` → `kata-pengantar` → `daftar-isi` (+ `daftar-tabel` / `daftar-gambar` bila ada caption di `bab*.md` atau `lampiran*.md`) → `bab1..babN` (urut numerik, mendukung hingga `BAB XII`) → `daftar-pustaka` → `lampiran`.
- Nomor halaman: cover tanpa nomor, front matter Romawi kecil mulai `i`, body (`BAB I` dst.) desimal mulai `1`.

## Catatan Field Word

DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR, caption `SEQ`, dan nomor halaman menggunakan field Word dengan `updateFields=true`. Saat dibuka pertama kali di Microsoft Word atau LibreOffice Writer, field diperbarui otomatis (atau klik kanan → **Update Field**). File lain di folder draft (logbook, PKS, catatan bebas) tidak ikut ter-compile.

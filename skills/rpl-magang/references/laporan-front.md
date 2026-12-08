# Workflow: Front Matter & Back Matter (`cover`, `lembar-pengesahan`, `kata-pengantar`, `daftar-pustaka`, `lampiran`)

Draft front-matter and back-matter `.md` files inside the report draft directory (default: `./laporan-draft/`).

## Prerequisites

1. Run `bootstrap.py` to obtain `config_path` and verify `config_exists` is `true` (if missing, direct user to `init`).
2. Load `config.json` (`student_identity`, `program`, `program_subtitle`, `campus`, `document_structure`, `formatting`).
3. Confirm the draft output directory (default `./laporan-draft/`) and create it if needed.

## Section Guides

### 1. `cover` → `cover.md`

The compiler renders the full-page cover from key-value pairs (never prose markdown).

1. Prefill `nama` and `nim` from `config.student_identity` if available (confirm rather than re-asking).
2. Ask for any missing fields: `nama`, `nim`, `tahun`.
3. Write `cover.md` with only key-value lines:

```text
nama: <Nama Mahasiswa>
nim: <NIM>
tahun: <Tahun>
```

The compiler automatically adds the title, `program_subtitle`, UPI logo (`assets/upi-logo.png`), and institution footer block.

### 2. `lembar-pengesahan` → `lembar-pengesahan.md`

Fixed full-page template rendered from 4 key-value fields.

1. Prefill `penyelia` from `student_identity.penyelia` if available.
2. Ask for:
   - `dosen_pembimbing` (nama lengkap + gelar)
   - `penyelia` (nama penyelia di mitra)
   - `kaprodi` (nama Ketua Program Studi + gelar)
   - `kaprodi_nip` (NIP Ketua Program Studi)
3. Write `lembar-pengesahan.md` with ONLY these 4 lines (no headings, tables, or prose):

```text
dosen_pembimbing: <Nama + gelar>
penyelia: <Nama penyelia>
kaprodi: <Nama kaprodi + gelar>
kaprodi_nip: <NIP>
```

### 3. `kata-pengantar` → `kata-pengantar.md`

1. Ask for names/roles to thank (Kaprodi, Dosen Pembimbing, Penyelia, orang tua, rekan) plus city and month/year for the signature.
2. Start with `# KATA PENGANTAR` (H1, centered, included in DAFTAR ISI).
3. Write formal Indonesian opening prose (puji syukur, tujuan laporan, ucapan terima kasih, harapan penulis).
4. End with a `[SIGN] ... [/SIGN]` block (blank lines create space for wet signature):

```markdown
[SIGN]
Bandung, Juni 2026
Penulis,



Nama Mahasiswa
[/SIGN]
```

### 4. `daftar-pustaka` → `daftar-pustaka.md`

1. Start with `# DAFTAR PUSTAKA` (H1).
2. Scan existing `bab*.md` drafts in the draft directory to collect in-text citations `(Penulis, Tahun)` and ensure every cited source has a matching APA-7 entry.
3. Format one paragraph per reference, sorted alphabetically by first author's surname, book/journal titles in `_italic_`. The compiler applies APA hanging indent automatically.
4. Ensure all cited sources are real and verifiable; confirm year/edition/URL with the student.

### 5. `lampiran` → `lampiran.md`

1. Start with `# LAMPIRAN` (H1).
2. Ask the student what supporting documents or figures belong in the appendix (e.g., dokumentasi kegiatan, screenshot sistem, surat tugas, diagram).
3. Use `## Lampiran A — ...` for subsections, standalone `![Deskripsi](path/ke/gambar.png)` for images (numbered `Gambar L.1`, `Gambar L.2`, ...), and `Tabel: Judul` above pipe tables (numbered `Tabel L.1`, ...).

## Completion Summary

After saving the section `.md` file, inspect the draft directory and display a concise progress checklist (existing vs missing `.md` files) and suggest the next step (`bab <N>` or `compile`).

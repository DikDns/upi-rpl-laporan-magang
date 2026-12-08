# Workflow: front matter and back matter

Draft `cover.md`, `lembar-pengesahan.md`, `kata-pengantar.md`, `daftar-pustaka.md`, and `lampiran.md` in the report draft directory (default `./laporan-draft/`).

## Prerequisites

1. Run `bootstrap.py`, verify `config_exists` is `true`, and load `config.json`.
2. Confirm the draft directory (default `./laporan-draft/`) and create it if missing.

## `cover` -> `cover.md`

The compiler builds the full-page cover from `key: value` lines, not markdown prose.

1. Prefill `nama` and `nim` from `config.student_identity` if saved; confirm rather than re-asking.
2. Ask for missing values among `nama`, `nim`, and `tahun`.
3. Write `cover.md` with only those three lines:

```text
nama: <Nama Mahasiswa>
nim: <NIM>
tahun: <Tahun>
```

The compiler inserts the title, `program_subtitle`, `assets/upi-logo.png`, and institution block.

## `lembar-pengesahan` -> `lembar-pengesahan.md`

The compiler renders this fixed full-page template from 4 `key: value` fields.

1. Prefill `penyelia` from `student_identity.penyelia` if saved.
2. Collect `dosen_pembimbing` (full name and academic titles), `penyelia`, `kaprodi` (name and titles), and `kaprodi_nip`.
3. Write `lembar-pengesahan.md` with only these 4 lines (no headings, tables, or prose):

```text
dosen_pembimbing: <Nama + gelar>
penyelia: <Nama penyelia>
kaprodi: <Nama kaprodi + gelar>
kaprodi_nip: <NIP>
```

## `kata-pengantar` -> `kata-pengantar.md`

1. Ask who to thank (Kaprodi, Dosen Pembimbing, Penyelia, parents, colleagues) plus city and month/year for the signature.
2. Start with `# KATA PENGANTAR` (H1, centered, included in DAFTAR ISI).
3. Draft formal Bahasa Indonesia opening prose covering gratitude, report purpose, acknowledgments, and closing hopes.
4. End with a `[SIGN] ... [/SIGN]` block (blank lines reserve space for a wet signature):

```markdown
[SIGN]
Bandung, Juni 2026
Penulis,



Nama Mahasiswa
[/SIGN]
```

## `daftar-pustaka` -> `daftar-pustaka.md`

1. Start with `# DAFTAR PUSTAKA` (H1).
2. Scan existing `bab*.md` files in the draft directory for in-text `(Penulis, Tahun)` citations so every cited work has a matching APA-7 entry.
3. Write one paragraph per entry, sorted alphabetically by first author's surname, with book and journal titles in `_italic_`. The compiler applies APA hanging indent automatically.
4. Confirm years, editions, and URLs with the student; keep every source real and verifiable.

## `lampiran` -> `lampiran.md`

1. Start with `# LAMPIRAN` (H1).
2. Ask which supporting materials belong in the appendix (activity photos, screenshots, assignment letters, diagrams).
3. Use `## Lampiran A: ...` for subsections, standalone `![Deskripsi](path/to/image.png)` for figures (`Gambar L.1`, `Gambar L.2`, ...), and `Tabel: Judul` above pipe tables (`Tabel L.1`, ...).

## Completion summary

After saving the file, list `.md` files in the draft directory, show completed vs missing sections, and suggest the next step (`bab <N>` or `compile`).

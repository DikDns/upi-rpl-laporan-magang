# Workflow: `bab <N>` — Dynamic Chapter Writer

Write any chapter (`bab 1`, `bab 2`, `bab 3`, `bab 4`, ..., up to `bab 12`) dynamically by reading the chapter outline directly from `config.json`.

## Step 1 — Load Config & Target Chapter

1. Run `bootstrap.py` to get `config_path` and verify `config_exists` is `true` (if missing, direct user to `init`).
2. Load `config.json` and read `document_structure.bagian_isi`, `document_structure.sections_flexible`, `rpl_emphasis`, and `formatting.citation_style`.
3. Map requested chapter number `N` to Roman key (`1 -> babI`, `2 -> babII`, ..., `12 -> babXII`) and filename `bab<N>.md`.
   - If the chapter exists in `bagian_isi`, load its `title` and `sections`.
   - If not in `bagian_isi`, ask the user for the chapter title and sub-sections, then proceed.
4. Confirm draft output directory (default `./laporan-draft/`) and create it if needed.

## Step 2 — Surface Reminders

Before drafting:
1. **RPL / SE Emphasis**: Remind the student to highlight software engineering aspects (requirements, design, implementation/tooling, testing, process, quality) — even for non-coding roles (QA, UI/UX, admin, ops).
2. **Flexible Sections (especially Bab III)**: If `sections_flexible` is `true` for this chapter, ask the student's internship role first. Offer to adapt sub-section titles if their role is non-coding while keeping the SE/RPL angle strong, and confirm before writing.

## Step 3 — Gather Input & Draft Chapter

Start `bab<N>.md` with `# <JUDUL BAB HURUF KAPITAL>` (do not duplicate `BAB I` in the heading; the compiler prepends `BAB <ROMAN>` automatically, though duplicate prefixes are stripped safely).

Walk through each sub-section (`## <number> <title>`), asking the student for raw facts/notes and expanding them into formal Indonesian academic prose.

### Formatting Hints by Sub-section Topic

| Topic Keyword | What to Ask | Recommended Format |
|---------------|-------------|--------------------|
| Latar Belakang | fenomena/masalah RPL, relevansi mitra, tujuan belajar | 3–4 paragraphs; close with justification for MBKM at the partner |
| Manfaat, Tujuan | manfaat & tujuan magang | numbered lists (`1.`, `2.`, ...) |
| Waktu dan Tempat | start/end dates, address, division | short paragraph + pipe table (`Waktu \| Tempat \| Divisi`) |
| Ruang Lingkup | scope & boundaries | paragraph + bullet list |
| Gambaran Umum | history, vision/mission, org structure, scale | 2–3 paragraphs |
| Bidang Kerja, Usaha, Layanan | products/services | 1–2 paragraphs + bullet list |
| Peran Mahasiswa | role title, team, responsibilities | paragraph + numbered list |
| Jadwal | monthly activity plan | `Tabel: ...` + pipe table (`No \| Kegiatan \| Bulan 1 \| ...`) |
| Rencana, Jobdesk, Deskripsi Project | assigned projects & deliverables | paragraph + jobdesk list |
| Implementasi, Proses | methodology, sprints/milestones, collaboration | narrative per project/sprint |
| Teknologi, Metode | languages, frameworks, tools | `Tabel: ...` + pipe table (`Kategori \| Teknologi/Tools \| Kegunaan`) |
| Hasil, Pencapaian | shipped deliverables, metrics | deliverable list + description |
| Judul Tugas Akhir | thesis topic proposals from internship | `Tabel: ...` + pipe table (`No \| Usulan Judul TA \| Deskripsi Singkat`) |
| Kesimpulan | outcomes, skills gained, RPL curriculum relevance | 3–5 paragraphs |
| Saran | student reflections | recommendations for (1) next interns, (2) Prodi RPL UPI Cibiru, (3) partner |

If a sub-section does not match the table above, ask the student what they want to cover and write appropriate academic prose.

## Step 4 — Citations & Visual Documentation

1. **APA Citations**: Flag any external/factual claims (company stats, theory, methodology) lacking citations and offer `(Penulis, Tahun)` in-text citations plus matching entries for `daftar-pustaka.md`.
2. **Images**: Ask if the student has photos/screenshots/diagrams for this chapter (especially Bab III). Insert standalone `![Deskripsi singkat](path/ke/gambar.png)` lines at relevant positions.
3. **Tables & Code**: Place `Tabel: <judul>` on its own line above captioned pipe tables. Use fenced code blocks (` ``` ` or ` ~~~ `) for code/CLI snippets so `#` comments and `|` pipes are preserved verbatim.

## Step 5 — Save & Report Progress

Save `<output_dir>/bab<N>.md`, check all `.md` files in `<output_dir>`, display the progress checklist, and suggest writing the next chapter or running `compile`.

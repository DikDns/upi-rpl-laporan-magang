# Workflow: `bab <N>`

Draft any chapter (`bab 1` through `bab 12`) dynamically from the outline stored in `config.json`.

## Step 1. Load config and target chapter

1. Run `bootstrap.py`, verify `config_exists` is `true`, and load `config.json`.
2. Read `document_structure.bagian_isi`, `document_structure.sections_flexible`, `rpl_emphasis`, and `formatting.citation_style`.
3. Map chapter number `N` to its Roman key (`1 -> babI`, `2 -> babII`, ..., `12 -> babXII`) and output file `bab<N>.md`.
   - If the key exists in `bagian_isi`, load its `title` and `sections`.
   - Otherwise ask the user for the chapter title and sub-sections.
4. Confirm the draft directory (default `./laporan-draft/`) and create it if missing.

## Step 2. Surface reminders

Before drafting:
1. Remind the student to highlight software engineering aspects (requirements, design, implementation/tooling, testing, process, quality), even for non-coding roles such as QA, UI/UX, admin, or ops.
2. When `sections_flexible` is `true` (especially for Bab III), ask for the student's internship role first. Offer to adapt sub-section titles for non-coding roles while keeping the software engineering focus, and confirm before writing.

## Step 3. Gather facts and draft the chapter

Start `bab<N>.md` with `# <CHAPTER_TITLE_UPPERCASE>`. Omit `BAB I` from the heading because the compiler prepends `BAB <ROMAN>` automatically (duplicate prefixes are stripped if present).

Walk through each sub-section (`## <number> <title>`). Ask the student for raw facts or notes and expand them into formal Bahasa Indonesia academic prose.

### Sub-section format hints

| Topic keyword | What to ask | Output shape |
|---|---|---|
| Latar Belakang | RPL problem or context, partner relevance, learning goals | 3 to 4 paragraphs; close with justification for MBKM at the partner |
| Manfaat, Tujuan | internship benefits and goals | numbered lists (`1.`, `2.`, ...) |
| Waktu dan Tempat | start/end dates, address, division | short paragraph + pipe table (`Waktu \| Tempat \| Divisi`) |
| Ruang Lingkup | scope and boundaries | paragraph + bullet list |
| Gambaran Umum | history, vision/mission, org structure, scale | 2 to 3 paragraphs |
| Bidang Kerja, Usaha, Layanan | products and services | 1 to 2 paragraphs + bullet list |
| Peran Mahasiswa | role title, team, responsibilities | paragraph + numbered list |
| Jadwal | monthly activity schedule | `Tabel: ...` + pipe table (`No \| Kegiatan \| Bulan 1 \| ...`) |
| Rencana, Jobdesk, Deskripsi Project | assigned projects and deliverables | paragraph + jobdesk list |
| Implementasi, Proses | methodology, sprints/milestones, collaboration | narrative per project or sprint |
| Teknologi, Metode | languages, frameworks, tools | `Tabel: ...` + pipe table (`Kategori \| Teknologi/Tools \| Kegunaan`) |
| Hasil, Pencapaian | shipped deliverables and metrics | deliverable list with descriptions |
| Judul Tugas Akhir | thesis topic ideas from internship | `Tabel: ...` + pipe table (`No \| Usulan Judul TA \| Deskripsi Singkat`) |
| Kesimpulan | outcomes, skills gained, RPL curriculum relevance | 3 to 5 paragraphs |
| Saran | student reflections | recommendations for next interns, Prodi RPL UPI Cibiru, and partner |

If a sub-section does not match the table, ask what the student wants to cover and write appropriate academic prose.

## Step 4. Citations, images, tables, and code

1. Flag external or factual claims (company metrics, theory, methodology) that lack citations, and offer `(Penulis, Tahun)` in-text citations plus matching entries for `daftar-pustaka.md`.
2. Ask if the student has photos, screenshots, or diagrams for the chapter (especially Bab III). Insert standalone `![Deskripsi singkat](path/to/image.png)` lines where relevant.
3. Put `Tabel: <judul>` on its own line directly above captioned pipe tables. Wrap code or CLI snippets in fenced code blocks (` ``` ` or ` ~~~ `) so `#` comments and `|` pipes stay verbatim.

## Step 5. Save and report progress

Save `<output_dir>/bab<N>.md`, check all `.md` files in `<output_dir>`, display completed vs missing sections, and suggest the next chapter or `compile`.

# Workflow: `compile` — Export Full Report to DOCX (+ ODT/PDF)

Compile all draft `.md` files in the draft directory into a single formatted A4 `.docx` report with automatic TOC fields, Roman/Arabic page numbering, and optional ODT/PDF conversion via LibreOffice.

## Step 1 — Bootstrap & Check Config

1. Run `bootstrap.py` to get `venv_python`, `config_path`, `config_exists`, and `libreoffice`.
2. If `config_exists` is `false`, tell the user to run `init` first and stop.

## Step 2 — Determine Draft Directory & Output Filename

1. Draft directory: use `--output-dir` if specified, otherwise `./laporan-draft/`.
2. Default filename: read `config.file_naming.laporan` (e.g., `Laporan_MBKM_{nama_mhs}.pdf`), expand `{nama_mhs}` from `student_identity.nama` (spaces replaced with underscores), and use `.docx` extension (the compiler enforces `.docx` even if `.pdf` is passed). Fallback: `Laporan_MBKM.docx`.
3. Ask whether the user wants extra formats via `--also` (`odt`, `pdf`, `odt,pdf`, or empty for `.docx` only) if LibreOffice is available.

## Step 3 — Verify Required Sections

List `.md` files in `<output_dir>` and compare against `config.document_structure.bagian_awal`:
- Halaman Judul → `cover.md`
- Lembar Pengesahan → `lembar-pengesahan.md`
- Kata Pengantar → `kata-pengantar.md`

If any required front-matter file is missing, warn the user and ask whether to draft it first or compile anyway.

## Step 4 — Run Compiler

```bash
"<venv_python>" "<SKILL_DIR>/scripts/generate_laporan.py" \
  --sections-dir "<output_dir>" \
  --output "<output_docx_path>" \
  --also "<formats_or_empty>"
```

Parse the JSON output:
- `output`: final `.docx` path (auto-versioned if a file with that name already existed).
- `also`: dict of converted extra formats (e.g., `odt`, `pdf`) if LibreOffice succeeded.
- `also_note`: informational note if LibreOffice was not found.
- If exit code is non-zero or `error` is present, show the error and stop.

## Step 5 — Post-Compile Checklist

Report the generated file path(s) and remind the user:
1. Open the `.docx` in Microsoft Word or LibreOffice Writer (fields are marked `updateFields=true` to refresh on open; right-click DAFTAR ISI / TABEL / GAMBAR → **Update Field** if needed).
2. Verify page numbering: cover (no page number), front matter (`i, ii, iii, ...`), `BAB I` onward (`1, 2, 3, ...`).
3. Verify figures, captions, and margins before converting/submitting as final PDF.

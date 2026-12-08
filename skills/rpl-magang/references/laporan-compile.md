# Workflow: `compile`

Compile all report `.md` drafts in the draft directory into one A4 `.docx` with automatic TOC fields, Roman/Arabic page numbering, and optional `.odt`/`.pdf` exports via LibreOffice.

## Step 1. Bootstrap and check config

1. Run `bootstrap.py` and read `venv_python`, `config_path`, `config_exists`, and `libreoffice`.
2. If `config_exists` is `false`, tell the user to run `init` first and stop.

## Step 2. Resolve draft directory and output filename

1. Use `--output-dir` if given, otherwise `./laporan-draft/`.
2. Derive the default output filename from `config.file_naming.laporan` (example: `Laporan_MBKM_{nama_mhs}.pdf`): replace `{nama_mhs}` using `student_identity.nama` (spaces to underscores) and change the extension to `.docx`. Fallback: `Laporan_MBKM.docx`.
3. If `libreoffice` is not `null`, ask whether the user wants extra formats via `--also` (`odt`, `pdf`, `odt,pdf`, or empty for `.docx` only).

## Step 3. Check required front matter

List `.md` files in `<output_dir>` and compare with `config.document_structure.bagian_awal`:
- Halaman Judul -> `cover.md`
- Lembar Pengesahan -> `lembar-pengesahan.md`
- Kata Pengantar -> `kata-pengantar.md`

If any required file is missing, warn the user and ask whether to draft it first or compile without it.

## Step 4. Run the compiler

```bash
"<venv_python>" "<SKILL_DIR>/scripts/generate_laporan.py" \
  --sections-dir "<output_dir>" \
  --output "<output_docx_path>" \
  --also "<formats_or_empty>"
```

Read the JSON response:
- `output`: final `.docx` path (auto-versioned if a file already existed).
- `also`: map of converted formats (`odt`, `pdf`) when LibreOffice succeeds.
- `also_note`: message shown when LibreOffice is unavailable.

If the exit code is non-zero or `error` is present, display the error and stop.

## Step 5. Post-compile checklist

Report the output path(s) and tell the user to:
1. Open the `.docx` in Microsoft Word or LibreOffice Writer. Fields carry `updateFields=true` to refresh on open; right-click DAFTAR ISI, DAFTAR TABEL, or DAFTAR GAMBAR and choose Update Field if numbers do not populate immediately.
2. Check page numbering: no number on cover, lowercase Roman (`i, ii, iii`) on front matter, and Arabic (`1, 2, 3`) starting at `BAB I`.
3. Check figures, captions, and margins before submitting the final PDF.

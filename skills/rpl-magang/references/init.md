# Workflow: `init` — Setup Pedoman PDF

Run once to parse the campus guideline PDF, review extracted structure and formatting, and save `config.json`. All other workflows read this configuration.

## Step 1 — Bootstrap & Check Existing Config

1. Run `python3 "<SKILL_DIR>/scripts/bootstrap.py"` and capture `venv_python`, `config_path`, and `config_exists`.
2. If `config_exists` is `true`, warn the user that re-running `init` will overwrite the existing configuration at `config_path` and ask for confirmation before continuing.

## Step 2 — Collect Pedoman PDF Path

1. If the user already provided a PDF path, use it; otherwise ask for the path to their campus guideline PDF (e.g., `~/Downloads/Pedoman_MBKM.pdf`).
2. Verify that the file exists before proceeding. If not found, ask again.

## Step 3 — Parse Pedoman PDF

Run:

```bash
"<venv_python>" "<SKILL_DIR>/scripts/init_pedoman.py" --pdf "<PDF_PATH>"
```

Handle exit codes:
- **Exit 0**: Parse the JSON config from stdout and go to Step 4.
- **Exit 3 (`pdfplumber_not_installed`)**: Re-run `bootstrap.py --reinstall` and retry once.
- **Exit 2 (`pdf_parse_failed`)**: Tell the user the PDF could not be extracted automatically (e.g., scanned image PDF) and go to Step 3b.
- **Exit 1**: File not found — ask for a valid path.

## Step 3b — Manual Config Fallback

Ask the user for the following values (showing defaults):
- Program studi (default: `Rekayasa Perangkat Lunak`)
- Program subtitle (default: `MBKM Program MSIB / P3NK (Magang Mandiri)`)
- Nama kampus (default: `Kampus UPI di Cibiru`)
- Font laporan (default: `Arial`) & ukuran body (default: `11`)
- Spasi baris (default: `1.5`)
- Margin kiri/atas/bawah/kanan in cm (default: `4/3/3/3`)
- Gaya sitasi (default: `APA`)
- Struktur tiap bab (`babI`, `babII`, `babIII`, `babIV`, ...) dan sub-babnya
- Komponen penilaian

Build the config dictionary from their answers and proceed to Step 5.

## Step 4 — Review & Sanity-Check Extracted Config

Before displaying the extracted config, sanity-check `document_structure.bagian_isi`:
- Remove duplicate section numbers within the same chapter.
- Drop any stray section whose chapter digit does not match its parent chapter.
- Clean truncated titles or stray PDF artifacts and flag any auto-fixes for confirmation.

Display the extracted formatting, chapter outline, and assessment criteria clearly, then ask:
> "Ada yang perlu dikoreksi? Sebutkan field dan nilai yang benar, atau ketik 'lanjut'."

Apply any corrections requested by the user.

## Step 5 — Optional Customizations

Ask concisely (user may skip any item):
1. **Custom PKS template**: Path to a custom `.docx` template if they do not want to use the bundled official template (`pks_template_path`).
2. **Student identity (`student_identity`)**: `nama`, `nim`, `mitra`, `penyelia` — cached so `logbook`, `laporan`, `pks`, and `penilaian` only confirm instead of re-asking.
3. **File naming (`file_naming`)**: Show defaults and allow overrides if desired.

## Step 6 — Save Config & Confirm

Write the finalized JSON config to `config_path` (creating parent directories if needed; always write to `~/.rpl-magang/config.json` or `$RPL_MAGANG_HOME/config.json`).

Display a confirmation summary showing:
- Saved `config_path`
- Number of chapters detected (e.g., `Bab I` .. `Bab IV`)
- Available next actions: `logbook`, `cover` / `lembar-pengesahan` / `kata-pengantar`, `bab 1`..`bab N`, `compile`, `pks`, `penilaian`.

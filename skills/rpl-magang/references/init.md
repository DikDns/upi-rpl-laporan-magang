# Workflow: `init`

Parse the student's campus guideline PDF once, review the extracted structure and formatting, and write `config.json`.

## Step 1. Bootstrap and check existing config

1. Run `python3 "<SKILL_DIR>/scripts/bootstrap.py"` (or `python` on Windows) and read `venv_python`, `config_path`, and `config_exists`.
2. If `config_exists` is `true`, warn that re-running `init` overwrites `config_path` and confirm before continuing.

## Step 2. Collect the pedoman PDF path

Use the PDF path from the user's message if given; otherwise ask for it (example: `~/Downloads/Pedoman_MBKM.pdf`). Verify the file exists before running the parser.

## Step 3. Parse the pedoman PDF

```bash
"<venv_python>" "<SKILL_DIR>/scripts/init_pedoman.py" --pdf "<PDF_PATH>"
```

Handle the exit code:
- `0`: Parse the JSON config from stdout and continue to Step 4.
- `3` (`pdfplumber_not_installed`): Run `bootstrap.py --reinstall` and retry once.
- `2` (`pdf_parse_failed`): Inform the user that the PDF could not be extracted (such as a scanned PDF) and go to Step 3b.
- `1`: File not found. Ask for a valid path.

## Step 3b. Manual config fallback

Ask for these values with defaults shown:
- Program studi (default: `Rekayasa Perangkat Lunak`)
- Program subtitle (default: `MBKM Program MSIB / P3NK (Magang Mandiri)`)
- Campus name (default: `Kampus UPI di Cibiru`)
- Font and body size (default: `Arial`, `11`)
- Line spacing (default: `1.5`)
- Margins in cm: left, top, bottom, right (default: `4/3/3/3`)
- Citation style (default: `APA`)
- Chapter outline (`babI`, `babII`, `babIII`, `babIV`, ...) and sub-sections
- Assessment components (`assessment_criteria`)

Assemble the config dictionary and go to Step 5.

## Step 4. Review and sanity-check extracted config

Before showing the extracted config, inspect `document_structure.bagian_isi`:
- Remove duplicate section numbers inside the same chapter.
- Drop stray sections whose chapter digit does not match the parent chapter.
- Clean truncated titles or PDF line-break artifacts, and flag every auto-fix for confirmation.

Show formatting, chapter outline, and assessment criteria, then ask:

> "Ada yang perlu dikoreksi? Sebutkan field dan nilai yang benar, atau ketik 'lanjut'."

Apply requested edits.

## Step 5. Optional settings

Ask concisely (the student may skip any item):
1. Custom PKS `.docx` template path (`pks_template_path`), if not using the bundled UPI template.
2. Student identity (`student_identity`: `nama`, `nim`, `mitra`, `penyelia`), saved so other workflows confirm instead of re-asking.
3. File naming patterns (`file_naming`), showing defaults and applying any overrides.

## Step 6. Save config and confirm

Write the final JSON to `config_path` (always saving to `~/.rpl-magang/config.json` or `$RPL_MAGANG_HOME/config.json`, creating parent folders if needed).

Report the saved `config_path`, the chapters detected (`Bab I` through `Bab N`), and available next commands (`logbook`, `cover`, `bab 1`, `compile`, `pks`, `penilaian`).

# Workflow: `logbook` — Weekly / Biweekly Activity Logbook

Generate *Catatan Harian & Kehadiran Peserta* following the UPI RPL template. Supports single week, batch weeks, and importing from existing notes or PDFs.

## Supported Data Formats

`generate_logbook.py` accepts two JSON shapes:

1. **Flat** (single table + signature):
   ```json
   {
     "nama_mahasiswa": "...",
     "nim": "...",
     "nama_mitra": "...",
     "nama_penyelia": "...",
     "entries": [
       {"tanggal": "Senin, 2 Juni 2026", "uraian_aktivitas": "..."}
     ]
   }
   ```
2. **Per-week** (one table + signature per week, page break between weeks):
   ```json
   {
     "nama_mahasiswa": "...",
     "nim": "...",
     "nama_mitra": "...",
     "nama_penyelia": "...",
     "weeks": [
       {
         "label": "Pekan 1",
         "periode": "2 – 6 Juni 2026",
         "entries": [
           {"tanggal": "Senin, 2 Juni 2026", "items": ["Aktivitas 1", "Aktivitas 2"]}
         ]
       }
     ]
   }
   ```

Inline formatting supported inside `uraian_aktivitas` / `items`: `**bold**`, `*italic*` (technical/foreign terms), and `` `code` `` (commands/filenames). If `periode` is omitted or blank, the week heading displays only `label` without empty parentheses.

## Step 1 — Bootstrap & Check Config

1. Run `bootstrap.py` to get `venv_python`, `config_path`, and `config_exists`.
2. If `config_exists` is `false`, direct the user to run `init` first and stop.
3. Load `config.json` (`logbook_template`, `formatting`, `student_identity`).

## Step 2 — Choose Mode

- **Single week (default)**: Ask week number and start/end dates.
- **Batch**: Ask how many weeks and date ranges for each week.
- **Import (`--import <path>`)**: Read the source file and extract dates, activities, and supervisor name.
  - If the source is a PDF with embedded hyperlinks, extract URIs using:
    ```bash
    "<venv_python>" "<SKILL_DIR>/scripts/extract_pdf_links.py" --pdf "<path.pdf>"
    ```
  - Supported link kinds: `clickup`, `gitlab`, `github`, `jira`, `linear`, `notion`, `figma`, `google`, `email`, `other`.
  - Optionally enrich descriptions if the user has connected issue-tracker/Git tools and approves fetching details; otherwise proceed with the extracted text and links directly.
  - Show parsed entries for user review before generating.

## Step 3 — Confirm Student Identity

Read `student_identity` from `config.json`. If present, confirm (`nama`, `nim`, `mitra`, `penyelia`) instead of re-asking. If missing or updated, ask and save the updated `student_identity` back into `config.json`.

## Step 4 — Collect & Polish Daily Activities

For each working day, accept raw notes in any language and rewrite them into concise, formal Indonesian sentences (or bullet `items` when a day has multiple distinct activities). Mark holidays/leave as `Tidak masuk — <alasan>` if applicable.

## Step 5 — Save Markdown Draft & Export DOCX

1. Save a readable Markdown draft (`Logbook_<NamaMhs>_Minggu<N>.md`) in the chosen output directory (default: current working directory) for review.
2. Ask if the user wants to export to `.docx` now.
3. If yes:
   - Write the JSON payload to a temporary file in the working directory or OS temp directory.
   - Run:
     ```bash
     "<venv_python>" "<SKILL_DIR>/scripts/generate_logbook.py" \
       --data "<temp_json_path>" \
       --output "<output_dir>/Logbook_<NamaMhs>_Minggu<N>.docx"
     ```
   - Parse the JSON output for the final (auto-versioned) `.docx` path and remove the temporary JSON file.

## Step 6 — Summary

Show the saved draft path, `.docx` path, entry count, and reminder: print, obtain supervisor initials/signatures, and scan to `Logbook_<NamaMhs>.pdf`.

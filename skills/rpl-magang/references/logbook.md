# Workflow: `logbook`

Generate *Catatan Harian & Kehadiran Peserta* following the UPI RPL template in single-week, batch, or import mode.

## Supported JSON shapes

`generate_logbook.py` accepts two payload shapes.

Flat (one table and one signature block):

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

Per-week (one table and signature block per week, with page breaks between weeks):

```json
{
  "nama_mahasiswa": "...",
  "nim": "...",
  "nama_mitra": "...",
  "nama_penyelia": "...",
  "weeks": [
    {
      "label": "Pekan 1",
      "periode": "2 - 6 Juni 2026",
      "entries": [
        {"tanggal": "Senin, 2 Juni 2026", "items": ["Aktivitas 1", "Aktivitas 2"]}
      ]
    }
  ]
}
```

Inside `uraian_aktivitas` and `items`, the generator renders `**bold**`, `*italic*` (technical or foreign terms), and `` `code` `` (commands or filenames). If `periode` is blank or omitted, the week heading prints `label` alone.

## Step 1. Bootstrap and check config

1. Run `bootstrap.py` and verify `config_exists` is `true` (otherwise direct the user to `init`).
2. Load `config.json` (`logbook_template`, `formatting`, `student_identity`).

## Step 2. Choose mode

- Single week (default): ask for the week number and start/end dates.
- Batch: ask how many weeks and the date range for each week.
- Import (`--import <path>`): read the source file and extract dates, activities, and supervisor name.
  - For PDFs with embedded hyperlinks, extract URIs first:
    ```bash
    "<venv_python>" "<SKILL_DIR>/scripts/extract_pdf_links.py" --pdf "<path.pdf>"
    ```
  - Recognized link kinds: `clickup`, `gitlab`, `github`, `jira`, `linear`, `notion`, `figma`, `google`, `email`, `other`.
  - If the user has connected Git or issue-tracker tools and approves fetching details, enrich descriptions from those links; otherwise use the extracted text directly.
  - Show parsed entries for confirmation before writing output.

## Step 3. Confirm student identity

Prefill `nama`, `nim`, `mitra`, and `penyelia` from `config.student_identity` and confirm. If missing or edited, save the updated `student_identity` back to `config.json`.

## Step 4. Collect and polish daily activities

Accept raw notes in any language and rewrite them into formal Bahasa Indonesia sentences, or bullet `items` when a day covers multiple distinct tasks. Mark holidays or leave as `Tidak masuk: <alasan>`.

## Step 5. Save markdown draft and export DOCX

1. Save a readable markdown draft (`Logbook_<NamaMhs>_Minggu<N>.md`) in the chosen output directory (default: current working directory) for review.
2. Ask whether to export to `.docx` now.
3. When confirmed, write the JSON payload to a temporary file in the working directory or OS temp directory and run:
   ```bash
   "<venv_python>" "<SKILL_DIR>/scripts/generate_logbook.py" \
     --data "<temp_json_path>" \
     --output "<output_dir>/Logbook_<NamaMhs>_Minggu<N>.docx"
   ```
4. Read the final auto-versioned `.docx` path from stdout JSON and delete the temporary JSON file.

## Step 6. Summary

Report the draft path, `.docx` path, and entry count. Remind the student to print the file, collect supervisor initials and signatures, and scan to `Logbook_<NamaMhs>.pdf`.

# Workflow: `penilaian` — Lembar Penilaian Penyelia

Generate the official *Lembar Penilaian Penyelia* (supervisor assessment form) `.docx` — blank by default for hand-scoring on partner letterhead, or prefilled with scores and auto-computed `Jumlah` & `Rata-rata`.

## Step 1 — Bootstrap & Check Config

1. Run `bootstrap.py` to get `venv_python`, `config_path`, and `config_exists`.
2. If `config_exists` is `false`, direct the user to run `init` first and stop.
3. Load `config.json` (`student_identity`, `penilaian_penyelia`, `program_subtitle`, `formatting`).

## Step 2 — Collect Identity & Form Details

Prefill from `config.student_identity` where available and confirm:
- `nama_penyelia` (from `student_identity.penyelia`)
- `nama_institusi` (from `student_identity.mitra`)
- `nama_mahasiswa` (from `student_identity.nama`)
- `nim` (from `student_identity.nim`)
- `waktu_pelaksanaan` (e.g., `Februari 2026 – Juni 2026`)
- `posisi_penyelia` (e.g., `Lead Engineer` — rendered under the supervisor's name in the signature block)
- `tempat_tanggal` (e.g., `Bandung, 1 Juni 2026`)

## Step 3 — Blank or Prefilled Scores

Ask whether the form should be left blank (for the supervisor to score by hand) or prefilled:
- **Blank**: leave `nilai` as `{}`.
- **Prefilled**: display the numbered indicators from `config.penilaian_penyelia.indicators`, collect scores (`0–100`), and map them as `{"1": 90, "2": 88, ...}`.

## Step 4 — Generate DOCX

Write the JSON payload to a temporary file (in the working directory or OS temp directory):

```json
{
  "nama_penyelia": "...",
  "nama_institusi": "...",
  "nama_mahasiswa": "...",
  "nim": "...",
  "waktu_pelaksanaan": "...",
  "posisi_penyelia": "...",
  "tempat_tanggal": "...",
  "nilai": {}
}
```

Run:

```bash
"<venv_python>" "<SKILL_DIR>/scripts/generate_penilaian.py" \
  --data "<temp_json_path>" \
  --output "<output_dir>/Penilaian_Penyelia_<NamaMahasiswa>.docx"
```

Parse the JSON output for the final (auto-versioned) `.docx` path and delete the temporary JSON file.

## Step 5 — Summary

Show the generated file path, mode (`kosong` / `terisi`), and next steps:
1. Print on official partner letterhead (replace `[ KOP SURAT INSTITUSI MITRA ]`).
2. If blank, have the supervisor fill in scores (scale `0–100`).
3. Obtain supervisor signature, title, and company stamp. (Note: if the partner already uses its own official assessment form, this form is not required.)

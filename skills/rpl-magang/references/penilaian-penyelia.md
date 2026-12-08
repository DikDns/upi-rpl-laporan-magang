# Workflow: `penilaian`

Generate the official *Lembar Penilaian Penyelia* (supervisor assessment form) `.docx`, either blank for hand-scoring on partner letterhead or prefilled with scores and automatic `Jumlah` and `Rata-rata` rows.

## Step 1. Bootstrap and check config

1. Run `bootstrap.py` and verify `config_exists` is `true` (otherwise direct the user to `init`).
2. Load `config.json` (`student_identity`, `penilaian_penyelia`, `program_subtitle`, `formatting`).

## Step 2. Collect form details

Prefill from `config.student_identity` where available and confirm:
- `nama_penyelia` (from `student_identity.penyelia`)
- `nama_institusi` (from `student_identity.mitra`)
- `nama_mahasiswa` (from `student_identity.nama`)
- `nim` (from `student_identity.nim`)
- `waktu_pelaksanaan` (example: `Februari 2026 - Juni 2026`)
- `posisi_penyelia` (example: `Lead Engineer`, printed below the supervisor name in the signature block)
- `tempat_tanggal` (example: `Bandung, 1 Juni 2026`)

## Step 3. Choose blank or prefilled mode

Ask whether the form should stay blank or include scores:
- Blank: pass `"nilai": {}`.
- Prefilled: show the numbered indicators from `config.penilaian_penyelia.indicators`, collect scores (`0` to `100`), and map them as `{"1": 90, "2": 88, ...}`.

## Step 4. Generate DOCX

Write the JSON payload to a temporary file in the working directory or OS temp directory:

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

Read the final auto-versioned `.docx` path from stdout JSON and delete the temporary JSON file.

## Step 5. Summary

Report the generated file path and mode (`kosong` or `terisi`), then remind the student to:
1. Print on official partner letterhead and replace `[ KOP SURAT INSTITUSI MITRA ]`.
2. If blank, have the supervisor fill in each indicator score (`0` to `100`).
3. Collect the supervisor signature, job title, and company stamp. If the partner provides its own official evaluation form, this form is not needed.

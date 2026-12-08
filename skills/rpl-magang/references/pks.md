# Workflow: `pks`

Fill the official UPI PKS template (`<SKILL_DIR>/assets/pks_template.docx`, or `pks_template_path` from `config.json`) with partner (PIHAK KEDUA) details and the agreement date. Legal articles (pasal) and PIHAK KESATU (UPI) text stay verbatim.

## Step 1. Bootstrap and check config

1. Run `bootstrap.py` and verify `config_exists` is `true` (otherwise direct the user to `init`).
2. Load `config.json` (`student_identity`, `pks_template_path`).

## Step 2. Collect partner (PIHAK KEDUA) details

Prefill the company name from `student_identity.mitra` if present and confirm. Ask for:
- Full organization name (example: `PT Contoh Teknologi Nusantara`)
- Sub-unit line (optional, leave empty if unused)
- Signatory full name (usually uppercase)
- Signatory title (example: `Direktur`, `Head of Engineering`)
- Full company address
- Phone number (`-` if none)
- Fax number (`-` if none)
- Company email
- City or region (for the clause "di wilayah ___", example: `Bandung`)

Do not ask for PIHAK KESATU (UPI) fields; they are fixed in the template.

## Step 3. Collect the agreement date

Ask for the agreement date as `YYYY-MM-DD` (example: `2026-06-01`).

`generate_pks.py` converts `date_iso` into Indonesian legal date fields (`date_hari`, `date_tgl_word`, `date_bulan`, `date_tahun_word`, `date_numeric`) through `date_to_terbilang_id()`. If the user wants custom wording for any part, pass that field explicitly alongside or instead of `date_iso`.

## Step 4. Generate DOCX

Write this JSON payload to a temporary file in the working directory or OS temp directory:

```json
{
  "partner_org_upper": "PT CONTOH TEKNOLOGI NUSANTARA",
  "partner_org_sub": "",
  "partner_org": "PT Contoh Teknologi Nusantara",
  "partner_rep_name": "NAMA PENANDATANGAN",
  "partner_rep_title": "Direktur",
  "partner_address": "Jl. Contoh No. 123, Bandung",
  "partner_phone": "022-1234567",
  "partner_fax": "-",
  "partner_email": "info@contoh.co.id",
  "partner_region": "Bandung",
  "date_iso": "2026-06-01"
}
```

Run:

```bash
"<venv_python>" "<SKILL_DIR>/scripts/generate_pks.py" \
  --data "<temp_json_path>" \
  --output "<output_dir>/PKS_<NamaPerusahaan>.docx"
```

Pass `--template "<path>"` only when overriding the bundled or configured template. Read `output`, `replaced_count`, and `warnings` from stdout JSON, delete the temporary JSON file, and surface any warnings to the user.

## Step 5. Summary

Report the generated `.docx` path and replacement count, then list the manual steps:
1. Open the `.docx` and insert the UPI logo and partner logo in the header.
2. Fill in both parties' document numbers (`NOMOR: ___`).
3. Print 2 copies, attach stamp duty (materai), collect signatures from both parties, and scan to `PKS_<NamaPerusahaan>.pdf`.

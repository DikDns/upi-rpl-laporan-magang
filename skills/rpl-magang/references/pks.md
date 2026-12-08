# Workflow: `pks` — Perjanjian Kerja Sama (Cooperation Agreement)

Fill the official UPI PKS template (`<SKILL_DIR>/assets/pks_template.docx`, or custom `pks_template_path` from `config.json`) with partner (PIHAK KEDUA) details and agreement date. All legal articles (pasal) and PIHAK KESATU (UPI) text stay verbatim.

## Step 1 — Bootstrap & Check Config

1. Run `bootstrap.py` to get `venv_python`, `config_path`, and `config_exists`.
2. If `config_exists` is `false`, direct the user to run `init` first and stop.
3. Load `config.json` (`student_identity`, `pks_template_path`).

## Step 2 — Collect Partner (PIHAK KEDUA) Information

If `student_identity.mitra` exists in `config.json`, prefill the company name and confirm. Ask for:
- Nama perusahaan/instansi lengkap (e.g., `PT Contoh Teknologi Nusantara`)
- Sub-unit organisasi (opsional, biarkan kosong jika tidak ada)
- Nama penandatangan pihak perusahaan (biasanya HURUF KAPITAL)
- Jabatan penandatangan (e.g., `Direktur`, `Head of Engineering`)
- Alamat lengkap perusahaan
- Nomor telepon (ketik `-` jika tidak ada)
- Fax (ketik `-` jika tidak ada)
- Email perusahaan
- Wilayah/kota perusahaan (untuk frasa "di wilayah ___", e.g., `Bandung`)

Never ask for PIHAK KESATU (UPI) fields — they are fixed in the template.

## Step 3 — Agreement Date

Ask for the agreement date in ISO format (`YYYY-MM-DD`, e.g., `2026-06-01`).

- `generate_pks.py` automatically converts `date_iso` into Indonesian legal date parts (`date_hari`, `date_tgl_word`, `date_bulan`, `date_tahun_word`, `date_numeric`) via `date_to_terbilang_id()`.
- If the user wants custom wording for any part, supply the explicit override field (`date_hari`, `date_tgl_word`, `date_bulan`, `date_tahun_word`, or `date_numeric`) alongside or instead of `date_iso`.

## Step 4 — Generate DOCX

Prepare JSON data with these keys:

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

Write to a temporary JSON file (in the working directory or OS temp directory), run:

```bash
"<venv_python>" "<SKILL_DIR>/scripts/generate_pks.py" \
  --data "<temp_json_path>" \
  --output "<output_dir>/PKS_<NamaPerusahaan>.docx"
```

(Pass `--template "<path>"` only if overriding the bundled/config template.)

Parse the JSON response (`output`, `replaced_count`, `warnings`) and delete the temporary JSON file. If `warnings` is non-empty, display them to the user.

## Step 5 — Summary

Report the generated `.docx` path, replacement count, and post-generation steps:
1. Open the `.docx` and insert the UPI logo + partner logo manually in the header.
2. Fill in both parties' document reference numbers (`NOMOR: ___`).
3. Print 2 copies, affix stamp duty (materai), obtain both signatures, and scan to `PKS_<NamaPerusahaan>.pdf`.

---
name: rpl-magang
description: "Use when a UPI RPL Cibiru student sets up a pedoman PDF or writes, compiles, or generates MBKM/P3NK internship documents (logbook, laporan magang, PKS, or lembar penilaian penyelia)."
license: MIT
compatibility: "Requires Python 3.9+. LibreOffice is optional for ODT and PDF export."
metadata:
  author: DikDns
  version: "1.0.0"
  repository: "https://github.com/DikDns/upi-rpl-laporan-magang"
---

# rpl-magang

Generate MBKM and P3NK internship documents for Program Studi Rekayasa Perangkat Lunak (RPL), Kampus UPI di Cibiru. Scripts live in `<SKILL_DIR>/scripts/`, assets in `<SKILL_DIR>/assets/`, and workflow guides in `<SKILL_DIR>/references/`.

## When to use

- Setting up a campus guideline PDF (`pedoman`) into `config.json`
- Creating weekly, batch, or imported internship logbooks
- Drafting report sections (`cover`, `lembar-pengesahan`, `kata-pengantar`, `bab 1`..`bab 12`, `daftar-pustaka`, `lampiran`)
- Compiling report `.md` drafts into A4 `.docx`, `.odt`, or `.pdf`
- Filling the official UPI PKS template or generating a supervisor assessment form

Do not use this skill for general academic papers or non-UPI document templates unless the student supplies a matching `config.json` or custom `--template`.

## Bootstrap before running scripts

Run the bootstrapper through Python before calling any generator script:

```bash
python3 "<SKILL_DIR>/scripts/bootstrap.py"
```

On Windows, run `python "<SKILL_DIR>/scripts/bootstrap.py"`. Read the JSON output and reuse `venv_python` for every generator script call. If `ok` is `false`, report `warnings` to the user and stop.

All workflows except `init` and `doctor` require `config_exists: true`. When `config_exists` is `false`, direct the user to `init` first.

Write temporary `--data` JSON files in the current working directory or OS temp directory and delete them after the script returns.

## Quick reference

Load only the reference file matching the user's request.

| Command or intent | Action | Reference |
|---|---|---|
| `init` | Parse pedoman PDF and save `config.json` | [references/init.md](references/init.md) |
| `logbook` | Draft and export weekly, batch, or imported logbook | [references/logbook.md](references/logbook.md) |
| `cover`, `lembar-pengesahan`, `kata-pengantar`, `daftar-pustaka`, `lampiran` | Draft front-matter or back-matter `.md` | [references/laporan-front.md](references/laporan-front.md) |
| `bab <N>` | Draft chapter `N` from `config.json` | [references/laporan-bab.md](references/laporan-bab.md) |
| `compile` | Compile `.md` drafts to A4 `.docx` (+ optional `.odt`/`.pdf`) | [references/laporan-compile.md](references/laporan-compile.md) |
| `pks` | Fill UPI PKS template with partner data and date | [references/pks.md](references/pks.md) |
| `penilaian` | Generate blank or prefilled supervisor assessment form | [references/penilaian-penyelia.md](references/penilaian-penyelia.md) |
| `doctor` | Run `python3 "<SKILL_DIR>/scripts/bootstrap.py" --check` and report Python, venv, deps, config, and LibreOffice status | inline |
| No arguments | Run `bootstrap.py --check`, inspect `./laporan-draft/*.md` against `config.json`, show progress, and suggest the next step | inline |

When drafting or editing report `.md` files, follow [references/markdown-conventions.md](references/markdown-conventions.md).

## Shared writing contract

1. Accept rough notes in Indonesian, English, or mixed bullets, then write formal Bahasa Indonesia academic prose with technical and foreign terms in `*italic*`.
2. Read `rpl_emphasis` from `config.json` and remind the student to highlight software engineering aspects (requirements, design, tooling, testing, process, quality), even for non-coding roles. Treat this as a prompt, not a block.
3. Follow `config.formatting.citation_style` (default APA). Flag uncited external claims and offer `(Penulis, Tahun)` citations with verifiable entries in `daftar-pustaka.md`.
4. Reuse `student_identity` from `config.json` as defaults and confirm rather than re-asking from scratch.

## Common mistakes

- Writing markdown prose in `cover.md` or `lembar-pengesahan.md`. Both files take plain `key: value` lines only.
- Passing a `.pdf` path from `config.file_naming.laporan` to `generate_laporan.py`. Always pass `.docx` and request PDF via `--also pdf`.
- Asking the student for PIHAK KESATU (UPI) details during `pks`. Those fields stay fixed in `assets/pks_template.docx`.
- Running scripts directly without `venv_python` from `bootstrap.py`, or hardcoding POSIX-only temp paths.

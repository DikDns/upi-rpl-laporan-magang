---
name: rpl-magang
description: "Generate UPI RPL Cibiru MBKM/P3NK internship documents from your campus guideline PDF: weekly logbooks, full A4 internship reports (front matter, dynamic chapters, auto TOC/captions, APA references, DOCX/ODT/PDF export), PKS cooperation agreements, and supervisor assessment forms."
license: MIT
compatibility: "Requires Python 3.9+ (auto-bootstraps isolated venv with python-docx, pdfplumber, Pillow). Optional LibreOffice for ODT/PDF export."
metadata:
  author: DikDns
  version: "1.0.0"
  repository: "https://github.com/DikDns/upi-rpl-laporan-magang"
---

# rpl-magang

Unified Agent Skill for producing MBKM / P3NK (Magang Mandiri) documents for Program Studi Rekayasa Perangkat Lunak (RPL), Kampus UPI di Cibiru.

Let `<SKILL_DIR>` be the directory containing this `SKILL.md`. All bundled scripts live in `<SKILL_DIR>/scripts/`, assets in `<SKILL_DIR>/assets/`, and detailed workflow guides in `<SKILL_DIR>/references/`.

## Runtime Bootstrap Rule

Before running any generator script (`init_pedoman.py`, `generate_*.py`, `extract_pdf_links.py`), ensure the Python runtime is ready by executing:

```bash
python3 "<SKILL_DIR>/scripts/bootstrap.py"
```

(On Windows, use `python "<SKILL_DIR>/scripts/bootstrap.py"`.)

Parse the JSON output:
- `venv_python`: absolute path to the managed virtual environment's Python executable. Always invoke generator scripts with this interpreter.
- `config_path`: active `config.json` path (defaults to `~/.rpl-magang/config.json`, or `RPL_MAGANG_HOME/config.json`; reads legacy config automatically if present).
- `config_exists`: whether `init` has been completed.
- `libreoffice`: detected LibreOffice path (or `null` if unavailable; optional for ODT/PDF export).
- If `ok` is `false`, show `warnings` to the user and stop before running generators.

For temporary JSON inputs passed to generator scripts (`--data`), write the file inside the current working directory or system temp directory (avoid hardcoding POSIX-only paths) and delete it once the script completes.

## Routing Table

Route the user's request (explicit subcommand or natural language) to the matching workflow:

| Subcommand / Intent | Action | Reference Guide |
|---------------------|--------|-----------------|
| `init` (setup pedoman PDF) | Parse campus guideline PDF, review extracted structure & formatting, save `config.json` | [references/init.md](references/init.md) |
| `logbook` (catatan harian) | Create single-week, batch, or imported weekly logbook (`.md` draft + `.docx`) | [references/logbook.md](references/logbook.md) |
| `cover`, `lembar-pengesahan`, `kata-pengantar`, `daftar-pustaka`, `lampiran` | Draft front-matter or back-matter report section `.md` | [references/laporan-front.md](references/laporan-front.md) |
| `bab <N>` (e.g. `bab 1`, `bab 2`, `bab 3`, `bab 4`) | Dynamically draft chapter `N` using the chapter outline in `config.json` | [references/laporan-bab.md](references/laporan-bab.md) |
| `compile` (ekspor laporan) | Compile all section `.md` files into one formatted A4 `.docx` (+ optional `.odt`/`.pdf`) | [references/laporan-compile.md](references/laporan-compile.md) |
| `pks` (perjanjian kerja sama) | Fill official UPI PKS template with partner data & auto-derived Indonesian terbilang dates | [references/pks.md](references/pks.md) |
| `penilaian` (lembar penilaian penyelia) | Generate blank or prefilled supervisor assessment form `.docx` | [references/penilaian-penyelia.md](references/penilaian-penyelia.md) |
| `doctor` (cek lingkungan) | Run `bootstrap.py --check` (read-only) and report environment diagnostics | *(inline below)* |
| *(no arguments / status)* | Show Status Dashboard | *(inline below)* |

For Markdown syntax supported by the report compiler, see [references/markdown-conventions.md](references/markdown-conventions.md).

## Inline Workflows

### `doctor` — Environment Diagnostics

1. Run read-only check:
   ```bash
   python3 "<SKILL_DIR>/scripts/bootstrap.py" --check
   ```
2. Display a concise summary:
   - Python version & `venv_python` path
   - Dependencies installed (`python-docx`, `pdfplumber`, `Pillow`)
   - Active `config_path` and whether it exists
   - LibreOffice status (detected path or optional warning)
   - Any items in `warnings`
3. If `deps_installed` is `false`, offer to run `bootstrap.py` (or `bootstrap.py --reinstall`).

### No-Argument Status Dashboard

When invoked without a specific subcommand or task:

1. Run `bootstrap.py --check` to inspect runtime & config status.
2. If `config_exists` is `false`, tell the user that initial setup is needed and offer to start `init` with their campus guideline PDF.
3. If `config_exists` is `true`, read `config_path` and check `./laporan-draft/` (if present) for existing `.md` files (`cover.md`, `lembar-pengesahan.md`, `kata-pengantar.md`, `bab1.md`..`babN.md`, `daftar-pustaka.md`, `lampiran.md`).
4. Present a compact dashboard:
   - Runtime status (`ok` / needs bootstrap) & LibreOffice availability
   - Student identity summary (from `student_identity`, if saved)
   - Draft progress checklist (done vs missing sections from `document_structure`)
   - Recommended next command (`logbook`, next unwritten `bab <N>`, `compile`, `pks`, or `penilaian`).

## Shared Academic Writing Rules

Apply these rules across all report and logbook writing workflows:

1. **Formal Indonesian Prose**: Users may share rough notes in Indonesian, English, or mixed bullet points. Always output formal Indonesian academic prose (expanded paragraphs, passive voice where appropriate, foreign/technical terms in `*italic*`).
2. **RPL / Software Engineering Emphasis**: Read `rpl_emphasis` from `config.json`. Remind the student to highlight software engineering aspects (requirements, design, implementation/tooling, testing, process, quality) in every chapter — even for non-coding roles (QA, UI/UX, admin, ops). Treat this as a supportive reminder, never a hard block.
3. **APA Citations**: Follow `config.formatting.citation_style` (default APA). Flag uncited factual/external claims and offer `(Penulis, Tahun)` in-text citations paired with verifiable entries in `daftar-pustaka.md`.
4. **Markdown Engine Compatibility**: Follow [references/markdown-conventions.md](references/markdown-conventions.md) so headings, captions, tables, fenced code blocks, images, and `[SIGN]` blocks compile cleanly.

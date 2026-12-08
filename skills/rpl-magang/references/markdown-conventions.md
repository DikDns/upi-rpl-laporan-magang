# Markdown conventions (`generate_laporan.py`)

Syntax recognized by `generate_laporan.py` when compiling draft `.md` files into an A4 `.docx`.

## Supported syntax

| Syntax | Output in DOCX |
|---|---|
| `**bold**` | Bold text |
| `*italic*` or `_italic_` | Italic text (use for foreign and technical terms) |
| `` `code` `` | Inline monospace (`Courier New`) for commands, paths, or identifiers |
| ```` ``` ```` or `~~~` | Left-aligned monospace code block (`#` and `\|` stay literal, never parsed as headings or tables) |
| `# TITLE` | Centered bold Heading 1 (appears in DAFTAR ISI). In `babN.md`, renders as two lines (`BAB <ROMAN>` / `TITLE`); duplicate `BAB I` prefixes are stripped automatically |
| `##`, `###`, `####` | Left-aligned black Headings 2, 3, and 4 (levels 1 to 3 appear in DAFTAR ISI) |
| `- item` or `* item` | Bullet list |
| `1. item` | Numbered list (restarts at 1 per list instead of carrying across chapters) |
| `![caption](images/x.png)` (own line) | Centered image scaled via Pillow (EXIF-oriented, never upscaled, max width fits margins, max height 16 cm) with `Gambar B.N` caption (`SEQ Gambar \* ARABIC \s 1`) |
| `Tabel: <title>` (own line above table) | `Tabel B.N` caption (`SEQ Tabel \* ARABIC \s 1`) collected into DAFTAR TABEL |
| Pipe table (`\| a \| b \|`) | Fixed-layout `Table Grid` sized to printable width (`\|` inside regular prose is ignored) |
| `[SIGN] ... [/SIGN]` | Right-aligned borderless 2-column signature block (8 cm + 6 cm = 14 cm printable width) |
| `daftar-pustaka.md` | Left-aligned paragraphs with APA hanging indent |

## Examples

Image:

```markdown
![Dashboard aplikasi internal](images/dashboard.png)
```

Captioned table:

```markdown
Tabel: Teknologi yang digunakan

| Kategori | Tools |
|----------|-------|
| Bahasa   | Go, Python |
| CI/CD    | GitLab CI |
```

Fenced code block:

````markdown
```python
# Comment stays literal, not Heading 1
result = a | b
```
````

Signature block:

```markdown
[SIGN]
Bandung, Juni 2026
Penulis,



Nama Mahasiswa
[/SIGN]
```

## Section order and numbering

- Chapter prefix `B` in `Gambar B.N` and `Tabel B.N` comes from the filename (`bab3.md` -> `3`, `lampiran.md` -> `L`). Each `SEQ` field includes `\s 1` so counters reset at every Heading 1.
- Compilation order: `cover`, `lembar-pengesahan`, `kata-pengantar`, `daftar-isi` (plus `daftar-tabel` and `daftar-gambar` when captions exist in `bab*.md` or `lampiran*.md`), `bab1`..`babN` sorted numerically (up to `BAB XII`), `daftar-pustaka`, `lampiran`.
- Page numbers: omitted on cover, lowercase Roman (`i, ii, iii`) on front matter, Arabic (`1, 2, 3`) starting at `BAB I`.
- Unrecognized `.md` files in the draft folder (logbooks, PKS drafts, scratch notes) are ignored during compilation.

## Word fields

DAFTAR ISI, DAFTAR TABEL, DAFTAR GAMBAR, `SEQ` captions, and page numbers use Word fields with `updateFields=true`. Microsoft Word and LibreOffice Writer refresh them on open; if numbers do not appear, right-click the table and select Update Field.

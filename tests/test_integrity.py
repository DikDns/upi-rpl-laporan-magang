from __future__ import annotations

import ast
import re
from pathlib import Path


EXPECTED_REFERENCES = {
    "init.md",
    "laporan-front.md",
    "laporan-bab.md",
    "laporan-compile.md",
    "logbook.md",
    "pks.md",
    "penilaian-penyelia.md",
    "markdown-conventions.md",
}

EXPECTED_SCRIPTS = {
    "common.py",
    "bootstrap.py",
    "init_pedoman.py",
    "generate_laporan.py",
    "generate_logbook.py",
    "generate_penilaian.py",
    "generate_pks.py",
    "extract_pdf_links.py",
}


def test_all_scripts_valid_python39_ast_and_future_annotations(scripts_dir: Path) -> None:
    found = {p.name for p in scripts_dir.glob("*.py")}
    assert found == EXPECTED_SCRIPTS
    for script in sorted(scripts_dir.glob("*.py")):
        src = script.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(script), feature_version=(3, 9))
        assert any(
            isinstance(node, ast.ImportFrom)
            and node.module == "__future__"
            and any(alias.name == "annotations" for alias in node.names)
            for node in tree.body
        ), f"{script.name} missing `from __future__ import annotations`"


def test_skill_md_frontmatter_and_portability(skill_dir: Path) -> None:
    skill_md = skill_dir / "SKILL.md"
    assert skill_md.exists()
    content = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
    assert m, "SKILL.md must start with YAML frontmatter"
    fm = m.group(1)
    assert re.search(r"^name:\s*rpl-magang\s*$", fm, re.MULTILINE)
    desc_m = re.search(r'^description:\s*"([^"]+)"\s*$', fm, re.MULTILINE)
    assert desc_m, "description missing in SKILL.md frontmatter"
    desc = desc_m.group(1)
    assert desc.startswith("Use when "), "SKILL.md description should start with 'Use when '"
    assert len(desc) <= 500
    assert re.search(r"^license:\s*MIT\s*$", fm, re.MULTILINE)
    assert "compatibility:" in fm
    assert "metadata:" in fm

    for forbidden in ("AskUserQuestion", "~/.claude", "/tmp/", "—"):
        assert forbidden not in content, f"Forbidden token {forbidden!r} in SKILL.md"


def test_references_complete_and_clean(skill_dir: Path) -> None:
    ref_dir = skill_dir / "references"
    found = {p.name for p in ref_dir.glob("*.md")}
    assert found == EXPECTED_REFERENCES
    for ref in sorted(ref_dir.glob("*.md")):
        text = ref.read_text(encoding="utf-8")
        for forbidden in ("AskUserQuestion", "~/.claude", "/tmp/", "IR-9633", "IR-xxxx", "—"):
            assert forbidden not in text, f"Forbidden token {forbidden!r} in {ref.name}"


def test_zero_cyrillic_confusables_across_repo(repo_root: Path) -> None:
    cyrillic_re = re.compile(r"[\u0400-\u04FF]")
    offenders: list[str] = []
    for ext in ("*.md", "*.py", "*.yml", "*.yaml", "*.txt"):
        for path in repo_root.rglob(ext):
            if ".git" in path.parts or ".pytest_cache" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if cyrillic_re.search(text):
                offenders.append(str(path.relative_to(repo_root)))
    assert offenders == [], f"Cyrillic characters found in: {offenders}"

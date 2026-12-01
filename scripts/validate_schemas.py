#!/usr/bin/env python3
"""
Structural validation for the parts of the repository that follow a fixed schema.

1. Flagship problems (content/dsa/problems/<slug>/): meta.yaml keys and enums,
   tests.json shape, required files present.
2. scripts/verify_skips.json: every skipped path still exists (no stale skips).
3. Folder names under content/, roadmaps/, scripts/, assets/ match [a-z0-9-],
   except the toolchain-mandated folders in scripts/platform_dir_exceptions.txt.
4. Mermaid blocks in every Markdown file: closed fence, non-empty, starts with a
   known diagram type, balanced quotes and brackets on each line. This is a lint,
   not a render: it catches the common breakages, not every Mermaid syntax error.
5. No leftover placeholder markers in authored Markdown.
6. No live dependency manifests (package.json, requirements.txt, lockfiles) under
   content/projects/legacy-archive/.

Exit code 1 if any problem is found.

Usage: python scripts/validate_schemas.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = ROOT / "content" / "dsa" / "problems"
LEVELS = {"beginner", "intermediate", "experienced"}
SHEETS = {"blind-75", "neetcode-150", "striver-sde", "babbar-450"}
META_KEYS = {"title", "slug", "level", "topics", "sheets", "source", "complexity", "solutions"}
PROBLEM_FILES = ("meta.yaml", "problem.md", "tests.json", "solution.cpp", "solution.py", "Solution.java")
DIAGRAM_TYPES = (
    "flowchart", "graph", "sequenceDiagram", "classDiagram", "stateDiagram", "erDiagram", "gantt", "pie",
    "journey", "mindmap", "timeline", "quadrantChart", "gitGraph", "block-beta", "xychart-beta",
)
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".ruff_cache"}
PLACEHOLDER_RE = re.compile(r"to be (?:authored|populated)|coming soon|\bTBD\b|lorem ipsum", re.IGNORECASE)
# Historical logs quote old placeholder text on purpose.
PLACEHOLDER_EXEMPT = {"AUDIT_REPORT.md", "MIGRATION_MAP.md"}

problems: list[str] = []


def fail(msg: str) -> None:
    problems.append(msg)


def check_problem_folders() -> int:
    if not PROBLEMS.is_dir():
        return 0
    n = 0
    for d in sorted(p for p in PROBLEMS.iterdir() if p.is_dir()):
        n += 1
        rel = d.relative_to(ROOT)
        for name in PROBLEM_FILES:
            if not (d / name).is_file():
                fail(f"{rel}: missing {name}")
        meta_path = d / "meta.yaml"
        if meta_path.is_file():
            try:
                meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError as exc:
                fail(f"{rel}/meta.yaml: invalid YAML: {exc}")
                meta = {}
            missing = META_KEYS - set(meta)
            if missing:
                fail(f"{rel}/meta.yaml: missing keys {sorted(missing)}")
            if meta.get("slug") != d.name:
                fail(f"{rel}/meta.yaml: slug {meta.get('slug')!r} does not match folder name")
            if meta.get("level") not in LEVELS:
                fail(f"{rel}/meta.yaml: level must be one of {sorted(LEVELS)}")
            sheets = meta.get("sheets") or []
            if not sheets or not set(sheets) <= SHEETS:
                fail(f"{rel}/meta.yaml: sheets must be a non-empty subset of {sorted(SHEETS)}")
            if not isinstance(meta.get("topics"), list) or not meta.get("topics"):
                fail(f"{rel}/meta.yaml: topics must be a non-empty list")
            cx = meta.get("complexity") or {}
            if not (isinstance(cx, dict) and cx.get("time") and cx.get("space")):
                fail(f"{rel}/meta.yaml: complexity.time and complexity.space are required")
            for sol in meta.get("solutions") or []:
                if not (d / sol).is_file():
                    fail(f"{rel}/meta.yaml: listed solution {sol} does not exist")
        tests_path = d / "tests.json"
        if tests_path.is_file():
            try:
                data = json.loads(tests_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                fail(f"{rel}/tests.json: invalid JSON: {exc}")
                continue
            tests = data.get("tests")
            if not isinstance(data.get("io"), str) or not data["io"].strip():
                fail(f"{rel}/tests.json: 'io' (format description) is required")
            if not isinstance(tests, list) or len(tests) < 4:
                fail(f"{rel}/tests.json: at least 4 test cases are required")
            else:
                for i, t in enumerate(tests, 1):
                    if not (isinstance(t, dict) and isinstance(t.get("input"), str) and isinstance(t.get("expected"), str)):
                        fail(f"{rel}/tests.json: test {i} needs string 'input' and 'expected'")
    return n


def check_skips() -> int:
    path = ROOT / "scripts" / "verify_skips.json"
    if not path.is_file():
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    n = 0
    for key, reason in data.items():
        if key.startswith("_"):
            continue
        n += 1
        if not (ROOT / key).exists():
            fail(f"verify_skips.json: skipped path no longer exists: {key}")
        if not isinstance(reason, str) or len(reason) < 15:
            fail(f"verify_skips.json: {key} needs a real reason")
    return n


def check_folder_names() -> int:
    exc_file = ROOT / "scripts" / "platform_dir_exceptions.txt"
    allowed = set()
    if exc_file.is_file():
        allowed = {ln.strip() for ln in exc_file.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")}
    n = 0
    for top in ("content", "roadmaps", "scripts", "assets"):
        for dirpath, dirnames, _files in os.walk(ROOT / top):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and d != ".pytest_cache"]
            for d in dirnames:
                n += 1
                rel = str((Path(dirpath) / d).relative_to(ROOT))
                if not re.fullmatch(r"[a-z0-9-]+", d) and rel not in allowed:
                    fail(f"folder name is not [a-z0-9-] and is not an approved exception: {rel}")
    return n


def balanced(line: str) -> bool:
    """Brackets balanced outside double-quoted labels; quotes paired."""
    if line.count('"') % 2:
        return False
    stripped = re.sub(r'"[^"]*"', '""', line)
    stripped = re.sub(r"--+>|==+>|-\.->|<--+|--+|\|>|<\||->>|-->>|->|=>", " ", stripped)  # arrows contain > and <
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []
    for ch in stripped:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack


def check_markdown() -> tuple[int, int]:
    files = blocks = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if not name.lower().endswith(".md"):
                continue
            path = Path(dirpath) / name
            rel = path.relative_to(ROOT)
            files += 1
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            in_mermaid = in_other = False
            start = 0
            body: list[tuple[int, str]] = []
            for no, line in enumerate(lines, 1):
                s = line.strip()
                if not in_mermaid and not in_other:
                    if s.startswith("```mermaid"):
                        in_mermaid, start, body = True, no, []
                    elif s.startswith("```") or s.startswith("~~~"):
                        in_other = True
                    elif name not in PLACEHOLDER_EXEMPT and str(rel).split(os.sep)[0] in {"content", "roadmaps"} and PLACEHOLDER_RE.search(line):
                        fail(f"{rel}:{no}: placeholder text: {s[:80]}")
                elif in_other:
                    if s.startswith("```") or s.startswith("~~~"):
                        in_other = False
                elif s.startswith("```"):
                    in_mermaid = False
                    blocks += 1
                    code = [(n_, ln) for n_, ln in body if ln.strip() and not ln.strip().startswith("%%")]
                    if not code:
                        fail(f"{rel}:{start}: empty mermaid block")
                    elif not code[0][1].strip().startswith(DIAGRAM_TYPES):
                        fail(f"{rel}:{code[0][0]}: mermaid block does not start with a diagram type: {code[0][1].strip()[:40]}")
                    else:
                        # flowchart nodes are one per line; class / ER / state diagrams have
                        # multi-line `{ ... }` bodies, so brackets are balanced per block there.
                        per_line = code[0][1].strip().startswith(("flowchart", "graph"))
                        for n_, ln in code[1:]:
                            if ln.count('"') % 2 or (per_line and not balanced(ln)):
                                fail(f"{rel}:{n_}: unbalanced quotes/brackets in mermaid line: {ln.strip()[:70]}")
                        if not per_line and not code[0][1].strip().startswith(("sequenceDiagram", "erDiagram")):  # ER cardinality tokens contain braces
                            if not balanced(" ".join(ln for _n, ln in code[1:])):
                                fail(f"{rel}:{start}: unbalanced brackets in mermaid block")
                else:
                    body.append((no, line))
            if in_mermaid:
                fail(f"{rel}:{start}: mermaid block is never closed")
    return files, blocks


SCANNER_MANIFESTS = {
    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "requirements.txt", "Pipfile", "Pipfile.lock",
    "pyproject.toml", "poetry.lock", "Gemfile", "Gemfile.lock", "go.mod", "pom.xml", "build.gradle", "composer.json",
}


def check_legacy_archive() -> int:
    """The archived projects must not carry manifests that dependency scanners pick up."""
    base = ROOT / "content" / "projects" / "legacy-archive"
    n = 0
    if base.is_dir():
        for p in base.rglob("*"):
            if p.is_file() and "node_modules" not in p.parts:
                n += 1
                # GitHub's dependency graph treats any *requirements*.txt as a pip manifest
                if p.name in SCANNER_MANIFESTS or re.fullmatch(r".*requirements.*\.txt", p.name, re.I):
                    fail(f"{p.relative_to(ROOT)}: rename to a .legacy name (see content/projects/legacy-archive/README.md)")
    return n


def main() -> None:
    check_legacy_archive()
    n_prob = check_problem_folders()
    n_skip = check_skips()
    n_dirs = check_folder_names()
    n_md, n_blocks = check_markdown()
    print(f"Problem folders validated:   {n_prob}")
    print(f"Verifier skip entries:       {n_skip}")
    print(f"Folder names checked:        {n_dirs}")
    print(f"Markdown files scanned:      {n_md}")
    print(f"Mermaid blocks linted:       {n_blocks}")
    for p in problems[:80]:
        print("  PROBLEM:", p)
    if len(problems) > 80:
        print(f"  ... {len(problems) - 80} more")
    print(f"{len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

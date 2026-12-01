#!/usr/bin/env python3
"""
build_catalog.py
================
Walk content/ and emit catalog.json — a machine-readable index of every
solution file, grouped by topic/subtopic/language.

Usage:
    python scripts/build_catalog.py            # writes catalog.json to repo root
    python scripts/build_catalog.py --pretty   # pretty-printed JSON
    python scripts/build_catalog.py --md       # also writes CATALOG.md summary table

Schema (each entry):
    {
        "topic":        str,   # e.g. "dsa/foundation/data-structures"
        "subtopic":     str,   # e.g. "01-arrays"
        "language":     str,   # e.g. "cpp" | "java" | "python" | "js" | "ts" | "sql" | "markdown"
        "path":         str,   # relative path from repo root
        "filename":     str,   # basename
        "has_solution": bool,  # True if file is non-empty (> 10 bytes and not whitespace-only)
        "size_bytes":   int
    }
"""

import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
CONTENT_DIR = REPO_ROOT / "content"

LANG_MAP = {
    ".cpp": "cpp",
    ".c":   "c",
    ".py":  "python",
    ".java":"java",
    ".js":  "javascript",
    ".jsx": "javascript",
    ".ts":  "typescript",
    ".tsx": "typescript",
    ".sql": "sql",
    ".md":  "markdown",
    ".ipynb": "notebook",
    ".html": "html",
    ".css":  "css",
    ".sh":   "shell",
    ".txt":  "text",
}

# Files to skip (OS junk, caches, lock files)
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini", ".gitkeep"}
SKIP_EXTS  = {".pyc", ".class", ".out", ".exe", ".lock", ".ico", ".png",
              ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf", ".zip",
              ".xlsx", ".pptx", ".docx", ".jar", ".wasm"}


def is_solution(path: Path) -> bool:
    """Return True if the file has non-trivial content (>10 bytes, not whitespace-only)."""
    try:
        size = path.stat().st_size
        if size < 10:
            return False
        content = path.read_bytes()
        return bool(content.strip())
    except Exception:
        return False


def topic_from_path(rel: Path) -> tuple[str, str]:
    """
    Given a path like content/dsa/foundation/data-structures/01-arrays/cpp/Solution.cpp
    return (topic, subtopic) = ("dsa/foundation/data-structures", "01-arrays").
    """
    parts = rel.parts  # ("content", "dsa", "foundation", ...)
    # Strip leading "content"
    parts = parts[1:]  # ("dsa", "foundation", ...)
    if not parts:
        return ("", "")
    # Last segment before the language dir is the subtopic; everything before is topic
    # Heuristic: if the grandparent is a known lang dir, use great-grandparent as subtopic
    lang_dirs = {"cpp", "c", "python", "java", "javascript", "typescript",
                 "sql", "notebook", "html", "css", "shell", "text"}
    # Walk from the right to find first non-lang dir
    idx = len(parts) - 1
    while idx >= 0 and (parts[idx].lower() in lang_dirs or parts[idx].lower() == rel.name.lower()):
        idx -= 1
    subtopic = parts[idx] if idx >= 0 else ""
    topic    = "/".join(parts[:idx]) if idx > 0 else ""
    return (topic, subtopic)


def build_catalog() -> list[dict]:
    entries = []
    for dirpath, dirnames, filenames in os.walk(CONTENT_DIR):
        # Skip hidden dirs and virtual envs
        dirnames[:] = [d for d in dirnames
                       if not d.startswith(".") and d not in {"__pycache__", "node_modules", ".venv"}]
        dirnames.sort()
        for fname in sorted(filenames):
            if fname.lower() in SKIP_NAMES:
                continue
            fpath = Path(dirpath) / fname
            ext   = fpath.suffix.lower()
            if ext in SKIP_EXTS:
                continue
            lang = LANG_MAP.get(ext, "other")
            rel  = fpath.relative_to(REPO_ROOT)
            topic, subtopic = topic_from_path(rel)
            try:
                size = fpath.stat().st_size
            except OSError:
                size = 0
            entries.append({
                "topic":        topic,
                "subtopic":     subtopic,
                "language":     lang,
                "path":         str(rel).replace("\\", "/"),
                "filename":     fname,
                "has_solution": is_solution(fpath),
                "size_bytes":   size,
            })
    return entries


def build_md_summary(entries: list[dict]) -> str:
    """Build a markdown summary table grouped by top-level topic."""
    from collections import Counter
    topic_lang: dict[str, Counter] = {}
    topic_solved: dict[str, int] = {}
    topic_total: dict[str, int] = {}
    for e in entries:
        top = e["topic"].split("/")[0] if e["topic"] else "other"
        topic_lang.setdefault(top, Counter())
        topic_lang[top][e["language"]] += 1
        topic_total[top] = topic_total.get(top, 0) + 1
        if e["has_solution"]:
            topic_solved[top] = topic_solved.get(top, 0) + 1

    lines = [
        "# Repository Catalog",
        "",
        f"**Total files indexed:** {len(entries)}  ",
        f"**Files with solutions:** {sum(1 for e in entries if e['has_solution'])}  ",
        "",
        "| Topic | Total Files | With Solutions | Languages |",
        "|-------|-------------|----------------|-----------|",
    ]
    for top in sorted(topic_total):
        total   = topic_total[top]
        solved  = topic_solved.get(top, 0)
        langs   = ", ".join(sorted(topic_lang[top]))
        lines.append(f"| `{top}` | {total} | {solved} | {langs} |")
    return "\n".join(lines) + "\n"


def main():
    pretty = "--pretty" in sys.argv
    emit_md = "--md" in sys.argv

    print(f"[build_catalog] Scanning {CONTENT_DIR} ...", file=sys.stderr)
    entries = build_catalog()
    print(f"[build_catalog] Indexed {len(entries)} files.", file=sys.stderr)

    out_path = REPO_ROOT / "catalog.json"
    with open(out_path, "w", encoding="utf-8") as f:
        if pretty:
            json.dump(entries, f, indent=2, ensure_ascii=False)
        else:
            json.dump(entries, f, separators=(",", ":"), ensure_ascii=False)
    print(f"[build_catalog] Written: {out_path}", file=sys.stderr)

    if emit_md:
        md = build_md_summary(entries)
        md_path = REPO_ROOT / "CATALOG.md"
        md_path.write_text(md, encoding="utf-8")
        print(f"[build_catalog] Written: {md_path}", file=sys.stderr)

    # Print stats to stdout
    total   = len(entries)
    solved  = sum(1 for e in entries if e["has_solution"])
    langs   = {}
    for e in entries:
        langs[e["language"]] = langs.get(e["language"], 0) + 1
    print(f"Total: {total}, With solutions: {solved}")
    for lang, cnt in sorted(langs.items(), key=lambda x: -x[1]):
        print(f"  {lang}: {cnt}")


if __name__ == "__main__":
    main()

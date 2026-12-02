#!/usr/bin/env python3
"""
Internal link checker for every Markdown file in the repository.

Checks (exit code 1 if any fail):
  1. Every relative Markdown link / image / reference definition and every
     HTML href/src resolves to an existing file or directory, with exact case
     (GitHub is case-sensitive even though macOS is not).
  2. No self-referential GitHub URL to this repo's tree/blob/raw remains
     (those must be relative links), in any branch.
  3. No link target still contains a legacy v1 path fragment (`%5D`, `]. `).

Fenced code blocks and inline code spans are ignored. `#anchor` fragments are
not validated (only the file part is). MIGRATION_MAP.md is skipped: it lists
old paths as data, not links.

Usage: python scripts/check_links.py [--json report.json]
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
# prepverse-docs holds the website's lessons; their "/docs/..." links are website paths, not repo files.
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".ruff_cache", "prepverse-docs"}
SKIP_FILES = {"MIGRATION_MAP.md"}
EXTERNAL = ("http://", "https://", "mailto:", "tel:", "javascript:", "data:", "attachment:", "ftp://", "//")

HTML_ATTR_RE = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
REF_DEF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+[\"'(].*)?$")
SELF_URL_RE = re.compile(
    r"https?://(?:www\.)?github\.com/[^/\s\"')]+/The-Complete-FAANG-Preparation/(?:tree|blob|raw)/[^\s\"')]*",
    re.IGNORECASE,
)
RAW_SELF_RE = re.compile(
    r"https?://raw\.githubusercontent\.com/[^/\s\"')]+/The-Complete-FAANG-Preparation/[^\s\"')]*", re.IGNORECASE
)
LEGACY_RE = re.compile(r"%5D|%5B|\]\. ")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def md_link_targets(line: str) -> list[str]:
    """Targets of `[text](target "title")`, honouring balanced parentheses."""
    out, i, n = [], 0, len(line)
    while True:
        pos = line.find("](", i)
        if pos == -1:
            return out
        j, depth = pos + 2, 1
        while j < n and depth:
            if line[j] == "(":
                depth += 1
            elif line[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth == 0:
            inner = line[pos + 2 : j].strip()
            if inner.startswith("<") and ">" in inner:
                inner = inner[1 : inner.index(">")]
            else:
                inner = re.split(r"\s+[\"']", inner, maxsplit=1)[0].strip()
            if inner:
                out.append(inner)
        i = pos + 2


def exists_exact_case(path: Path) -> bool:
    try:
        rel = path.relative_to(ROOT)
    except ValueError:
        return False
    cur = ROOT
    for seg in rel.parts:
        try:
            if seg not in os.listdir(cur):
                return False
        except (NotADirectoryError, FileNotFoundError):
            return False
        cur = cur / seg
    return True


def main() -> None:
    md_files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        md_files += [Path(dirpath) / f for f in sorted(filenames) if f.lower().endswith(".md") and f not in SKIP_FILES]

    broken: list[dict] = []
    self_urls: list[dict] = []
    legacy: list[dict] = []
    n_internal = n_external = 0

    for md in md_files:
        rel_md = str(md.relative_to(ROOT))
        in_fence = False
        fence = ""
        for line_no, raw in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            stripped = raw.lstrip()
            m = re.match(r"(`{3,}|~{3,})", stripped)
            if m:
                if not in_fence:
                    in_fence, fence = True, m.group(1)[0]
                elif stripped.startswith(fence * 3):
                    in_fence = False
                continue
            if in_fence:
                continue
            line = INLINE_CODE_RE.sub("", raw)

            for u in SELF_URL_RE.findall(line) + RAW_SELF_RE.findall(line):
                self_urls.append({"file": rel_md, "line": line_no, "target": u})

            targets = md_link_targets(line) + HTML_ATTR_RE.findall(line)
            rm = REF_DEF_RE.match(line)
            if rm:
                targets.append(rm.group(1))

            for tgt in targets:
                tgt = tgt.strip()
                if not tgt or tgt.startswith("#"):
                    continue
                if tgt.lower().startswith(EXTERNAL):
                    n_external += 1
                    continue
                n_internal += 1
                if LEGACY_RE.search(tgt):
                    legacy.append({"file": rel_md, "line": line_no, "target": tgt})
                path_part = unquote(tgt.split("#", 1)[0].split("?", 1)[0])
                if not path_part:
                    continue
                cand = ROOT / path_part.lstrip("/") if path_part.startswith("/") else md.parent / path_part
                cand = Path(os.path.normpath(cand))
                if not exists_exact_case(cand):
                    broken.append({"file": rel_md, "line": line_no, "target": tgt})

    print(f"Markdown files scanned:            {len(md_files)}")
    print(f"Internal (relative) links checked: {n_internal}")
    print(f"External links seen (not fetched): {n_external}")
    print(f"Broken internal links:             {len(broken)}")
    print(f"Self-referential GitHub repo URLs: {len(self_urls)}")
    print(f"Links with legacy v1 path syntax:  {len(legacy)}")
    for label, items in (("BROKEN", broken), ("SELF-URL", self_urls), ("LEGACY", legacy)):
        for it in items[:40]:
            print(f"  {label}: {it['file']}:{it['line']} -> {it['target'][:150]}")
        if len(items) > 40:
            print(f"  ... {len(items) - 40} more {label}")

    if "--json" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--json") + 1])
        out.write_text(json.dumps({"broken": broken, "self_urls": self_urls, "legacy": legacy}, indent=2), encoding="utf-8")

    sys.exit(1 if (broken or self_urls or legacy) else 0)


if __name__ == "__main__":
    main()

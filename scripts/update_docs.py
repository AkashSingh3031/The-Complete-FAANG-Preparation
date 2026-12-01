#!/usr/bin/env python3
"""
Phase 2 documentation refresh (idempotent).

1. Retires dead Google Coding Competitions links (Code Jam / Kick Start /
   Hash Code were discontinued in 2023 and codingcompetitions.withgoogle.com
   now returns 404): every such URL is pointed at Google's official archive
   repository and the archived folder gets a "discontinued" banner.
2. Replaces the stale v1 "Tree of Index" in CONTRIBUTING.md with a tree
   generated from the real v2 directory layout.

Usage: python scripts/update_docs.py [--apply]
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_URL = "https://github.com/google/coding-competitions-archive"
DEAD_GOOGLE_RE = re.compile(r"https?://codingcompetitions\.withgoogle\.com[^\s)\"'>]*")
GOOGLE_README = ROOT / "content/competitive-programming/legacy-archive/google-competitions/README.md"
BANNER = (
    "> **Archived / discontinued.** Google ended Code Jam, Kick Start and Hash Code in 2023 and took "
    "`codingcompetitions.withgoogle.com` offline. The solutions below are kept for reference only; "
    f"all past problems live in Google's official archive: <{ARCHIVE_URL}>.\n\n"
)
TREE_BEGIN = "### `Tree of Index`"
TREE_DEPTH = {"content": 3, "roadmaps": 2, "assets": 2, "scripts": 1}


def md_files() -> list[Path]:
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".venv", "node_modules"}]
        out += [Path(dirpath) / f for f in filenames if f.endswith(".md") and f not in {"MIGRATION_MAP.md", "AUDIT_REPORT.md"}]
    return sorted(out)


def build_tree() -> str:
    lines = ["The-Complete-FAANG-Preparation/"]

    def walk(d: Path, prefix: str, depth: int) -> None:
        subdirs = sorted(p for p in d.iterdir() if p.is_dir() and not p.name.startswith((".", "__")))
        for i, sub in enumerate(subdirs):
            last = i == len(subdirs) - 1
            lines.append(f"{prefix}{'└── ' if last else '├── '}{sub.name}/")
            if depth > 1:
                walk(sub, prefix + ("    " if last else "│   "), depth - 1)

    tops = [t for t in TREE_DEPTH if (ROOT / t).is_dir()]
    for i, top in enumerate(tops):
        last = i == len(tops) - 1
        lines.append(f"{'└── ' if last else '├── '}{top}/")
        if TREE_DEPTH[top] > 1:
            walk(ROOT / top, "    " if last else "│   ", TREE_DEPTH[top] - 1)
    return "\n".join(lines)


def main() -> None:
    apply = "--apply" in sys.argv
    url_fixes = 0
    for md in md_files():
        text = md.read_text(encoding="utf-8")
        new, n = DEAD_GOOGLE_RE.subn(ARCHIVE_URL, text)
        if md == GOOGLE_README and "Archived / discontinued" not in new:
            new = BANNER + new
            n += 1
        if n:
            url_fixes += n
            print(f"{n:3d} change(s): {md.relative_to(ROOT)}")
            if apply:
                md.write_text(new, encoding="utf-8")

    contributing = ROOT / "CONTRIBUTING.md"
    text = contributing.read_text(encoding="utf-8")
    start = text.index(TREE_BEGIN)
    fence_open = text.index("```", start)
    fence_close = text.index("```", fence_open + 3)
    new_block = "```text\n" + build_tree() + "\n"
    new_text = text[:fence_open] + new_block + text[fence_close:]
    tree_changed = new_text != text
    print(f"CONTRIBUTING.md tree needs update: {tree_changed}")
    if apply and tree_changed:
        contributing.write_text(new_text, encoding="utf-8")
    print(f"Dead Google competition links/banners {'fixed' if apply else 'to fix'}: {url_fixes}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Resolve committed Git merge-conflict markers (idempotent).

* If both sides are identical ignoring whitespace, keep the HEAD side.
* Otherwise the file must be listed in MANUAL with the side to keep; the
  choice is documented in AUDIT_REPORT.md.

Usage: python scripts/resolve_conflicts.py [--apply]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFLICT_RE = re.compile(r"^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n?", re.S | re.M)
TEXT_EXTS = {".py", ".java", ".cpp", ".c", ".js", ".ts", ".md", ".sql", ".html", ".css"}
# file -> "ours" | "theirs"
MANUAL = {
    # HEAD side is the standard O(n) two-pointer solution; the other side is a harder-to-read variant.
    "content/competitive-programming/leetcode/1-problems/python/0011-container-with-most-water.py": "ours",
}


def main() -> None:
    apply = "--apply" in sys.argv
    resolved = unresolved = 0
    for path in sorted(p for p in (ROOT / "content").rglob("*") if p.suffix in TEXT_EXTS and p.is_file()):
        text = path.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"^<<<<<<< ", text, re.M):
            continue
        rel = str(path.relative_to(ROOT))

        def pick(m: re.Match[str]) -> str:
            ours, theirs = m.group(1), m.group(2)
            if re.sub(r"\s+", "", ours) == re.sub(r"\s+", "", theirs):
                return ours
            side = MANUAL.get(rel)
            if side is None:
                raise KeyError(rel)
            return ours if side == "ours" else theirs

        try:
            new = CONFLICT_RE.sub(pick, text)
        except KeyError:
            unresolved += 1
            print("UNRESOLVED (sides differ, no MANUAL rule):", rel)
            continue
        resolved += 1
        print("resolved:", rel)
        if apply:
            path.write_text(new, encoding="utf-8")
    print(f"Files resolved: {resolved}; unresolved: {unresolved}")
    sys.exit(1 if unresolved else 0)


if __name__ == "__main__":
    main()

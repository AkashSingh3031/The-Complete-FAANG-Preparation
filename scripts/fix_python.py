#!/usr/bin/env python3
"""
Fix Python files that fail to parse or use undefined names (idempotent).

* Mixed tabs/spaces (TabError) -> tabs expanded to the file's space indent.
* ruff F821 (undefined name), resolved from a fixed table only:
    typing names        -> `from typing import ...`
    stdlib module names -> `import ...`
    well-known members  -> `from collections import deque`, etc.
    ListNode / TreeNode -> minimal class definition (judge-provided types)
  Anything else is reported for manual review; nothing is guessed.

Usage: python scripts/fix_python.py [--apply]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUFF = str(ROOT / ".venv/bin/ruff")
TYPING = {"List", "Optional", "Dict", "Tuple", "Set", "Deque", "DefaultDict", "Any", "Union", "Callable", "Iterable", "Iterator"}
MODULES = {"itertools", "collections", "math", "heapq", "bisect", "functools", "re", "sys", "os", "random", "string", "operator", "copy", "time", "json"}
MEMBERS = {
    "deque": "collections", "defaultdict": "collections", "Counter": "collections", "OrderedDict": "collections",
    "heappush": "heapq", "heappop": "heapq", "heapify": "heapq", "lru_cache": "functools", "cache": "functools",
    "reduce": "functools", "bisect_left": "bisect", "bisect_right": "bisect", "inf": "math", "gcd": "math",
    "accumulate": "itertools", "permutations": "itertools", "combinations": "itertools",
}
NODE_DEFS = {
    "ListNode": "class ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next\n",
    "TreeNode": "class TreeNode:\n    def __init__(self, val=0, left=None, right=None):\n        self.val = val\n        self.left = left\n        self.right = right\n",
}


def undefined(paths: list[Path]) -> dict[str, set[str]]:
    p = subprocess.run([RUFF, "check", "--isolated", "--no-cache", "--select", "F821", "--output-format", "json", *map(str, paths)], capture_output=True, text=True)
    out: dict[str, set[str]] = {}
    for it in json.loads(p.stdout or "[]"):
        m = re.search(r"`([^`]+)`", it["message"])
        if m:
            out.setdefault(it["filename"], set()).add(m.group(1))
    return out


def parses(text: str) -> bool:
    try:
        compile(text, "<f>", "exec")
        return True
    except (SyntaxError, ValueError):
        return False


def prelude_insert(text: str, block: str) -> str:
    """Insert after a leading shebang / comment / docstring-free header, before the first code line."""
    lines = text.split("\n")
    i = 0
    while i < len(lines) and (lines[i].startswith("#") or not lines[i].strip()):
        i += 1
    while i > 0 and not lines[i - 1].strip():
        i -= 1
    head = "\n".join(lines[:i])
    return (head + "\n" if head else "") + block + "\n\n" + "\n".join(lines[i:]).lstrip("\n")


def main() -> None:
    apply = "--apply" in sys.argv
    files = sorted(p for p in (ROOT / "content").rglob("*.py"))
    tab_fixed = 0
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        if not parses(text):
            new = text.expandtabs(4)
            if new != text and parses(new):
                tab_fixed += 1
                print("tabs expanded:", path.relative_to(ROOT))
                if apply:
                    path.write_text(new, encoding="utf-8")

    fixed = 0
    manual: list[tuple[str, list[str]]] = []
    for fname, names in sorted(undefined([p for p in files if parses(p.read_text(encoding="utf-8", errors="replace"))]).items()):
        path = Path(fname)
        text = path.read_text(encoding="utf-8")
        imports, defs, unknown = [], [], []
        typing = sorted(n for n in names if n in TYPING)
        if typing:
            imports.append(f"from typing import {', '.join(typing)}")
        for n in sorted(names - TYPING):
            if n in MODULES:
                imports.append(f"import {n}")
            elif n in MEMBERS:
                imports.append(f"from {MEMBERS[n]} import {n}")
            elif n in NODE_DEFS:
                defs.append(NODE_DEFS[n])
            else:
                unknown.append(n)
        rel = str(path.relative_to(ROOT))
        if unknown:
            manual.append((rel, unknown))
        if not (imports or defs):
            continue
        block = "\n".join(imports)
        if defs:
            block += ("\n\n\n" if imports else "") + "# Node type normally supplied by the online judge.\n" + "\n\n".join(defs).rstrip("\n")
        new = prelude_insert(text, block)
        if parses(new):
            fixed += 1
            if apply:
                path.write_text(new, encoding="utf-8")
    print(f"TabError files fixed: {tab_fixed}")
    print(f"Files with undefined names fixed from the table: {fixed}")
    print(f"Files needing manual review: {len(manual)}")
    for rel, names in manual:
        print("  MANUAL:", rel, names)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Make standalone Java files under content/ compile with plain `javac` (idempotent).

1. `public class X` in a file not named X.java -> the class (and every reference
   to it inside the file) is renamed to the file name. Renaming the file instead
   is not possible: many folders hold several files that all declare `Solution`.
2. Snippets that use java.util types without importing them get `import java.util.*;`.
3. Judge-provided `ListNode` / `TreeNode` used but not defined are added as
   package-private classes at the end of the file.

A file is rewritten only if the result compiles. Android / Gradle sources are
listed in scripts/verify_skips.json and are not touched.

Usage: python scripts/fix_java.py [--apply]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAVAC = "/opt/homebrew/opt/openjdk/bin/javac" if Path("/opt/homebrew/opt/openjdk/bin/javac").exists() else "javac"
SKIPS = json.loads((ROOT / "scripts" / "verify_skips.json").read_text()) if (ROOT / "scripts" / "verify_skips.json").exists() else {}

NODE_DEFS = {
    "ListNode": (
        "\n// Node type normally supplied by the online judge.\n"
        "class ListNode {\n    int val;\n    ListNode next;\n\n    ListNode() {}\n\n"
        "    ListNode(int val) { this.val = val; }\n\n"
        "    ListNode(int val, ListNode next) { this.val = val; this.next = next; }\n}\n"
    ),
    "TreeNode": (
        "\n// Node type normally supplied by the online judge.\n"
        "class TreeNode {\n    int val;\n    TreeNode left;\n    TreeNode right;\n\n    TreeNode() {}\n\n"
        "    TreeNode(int val) { this.val = val; }\n\n"
        "    TreeNode(int val, TreeNode left, TreeNode right) {\n"
        "        this.val = val;\n        this.left = left;\n        this.right = right;\n    }\n}\n"
    ),
}


def compiles(path_name: str, text: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / path_name
        f.write_text(text, encoding="utf-8")
        p = subprocess.run([JAVAC, "-proc:none", "-nowarn", "-d", tmp + "/out", str(f)], capture_output=True, text=True)
        return p.returncode == 0, p.stderr


def add_import(text: str, imp: str) -> str:
    if re.search(rf"^\s*import\s+{re.escape(imp)}\s*;", text, re.M):
        return text
    m = re.search(r"^\s*package\s+[\w.]+\s*;\s*\n", text, re.M)
    line = f"import {imp};\n"
    if m:
        return text[: m.end()] + "\n" + line + text[m.end():]
    # keep a leading comment block (author/problem header) above the import
    lead = re.match(r"\s*(/\*.*?\*/\s*|(?://[^\n]*\n\s*)+)", text, re.S)
    if lead and not re.match(r"\s*(/\*.*?\*/\s*|(?://[^\n]*\n\s*)+)\s*import", text, re.S):
        return text[: lead.end()] + line + "\n" + text[lead.end():]
    return line + "\n" + text if not text.lstrip().startswith("import") else line + text


def fix(path: Path) -> tuple[str, str | None]:
    text = path.read_text(encoding="utf-8", errors="replace")
    ok, err = compiles(path.name, text)
    if ok:
        return "ok", None
    new = text
    for _ in range(4):
        m = re.search(r"class (\w+) is public, should be declared in a file named", err)
        if m and re.fullmatch(r"[A-Za-z_]\w*", path.stem):
            new = re.sub(rf"\b{m.group(1)}\b", path.stem, new)
        elif "cannot find symbol" in err or "does not exist" in err:
            before = new
            for name, definition in NODE_DEFS.items():
                code = re.sub(r"//[^\n]*|/\*.*?\*/", " ", new, flags=re.S)  # ignore commented-out definitions
                if re.search(rf"\b{name}\b", code) and not re.search(rf"\bclass\s+{name}\b", code):
                    new = new.rstrip("\n") + "\n" + definition
            if before == new:
                for imp in ("java.util.*", "java.io.*", "java.math.*", "java.util.stream.*", "java.util.function.*"):
                    cand = add_import(new, imp)
                    if cand != new:
                        new = cand
                        break
                else:
                    break
        else:
            break
        ok, err = compiles(path.name, new)
        if ok:
            return "fixed", new
    line = next((ln for ln in err.splitlines() if "error" in ln), "")
    return "still-failing: " + re.sub(r"^.*?error: ", "", line)[:120], None


def main() -> None:
    apply = "--apply" in sys.argv
    counts: dict[str, int] = {}
    for path in sorted((ROOT / "content").rglob("*.java")):
        rel = str(path.relative_to(ROOT))
        if any(rel == k or rel.startswith(k.rstrip("/") + "/") for k in SKIPS if not k.startswith("_")):
            counts["skipped (verify_skips.json)"] = counts.get("skipped (verify_skips.json)", 0) + 1
            continue
        status, new = fix(path)
        key = status.split(":")[0]
        counts[key] = counts.get(key, 0) + 1
        if status.startswith("still"):
            print(rel, "|", status)
        if apply and new is not None:
            path.write_text(new, encoding="utf-8")
    for k, v in sorted(counts.items()):
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()

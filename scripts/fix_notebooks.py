#!/usr/bin/env python3
"""
Notebook hygiene for Phase 2 (idempotent).

* Classifies every .ipynb: notebooks that import a data-science / ML / vision
  stack are genuine and stay as .ipynb; any pure-note notebook is reported so
  it can be converted to .md + .py (none exist in this repo as of Phase 2).
* Replaces bare IPython introspection lines (`obj?` / `obj??`), which are not
  valid Python, with the portable equivalent `help(obj)`.
* Verifies every code cell parses with `ast` (IPython `%magic` / `!shell`
  lines are ignored).

Usage: python scripts/fix_notebooks.py [--apply]
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTROSPECT_RE = re.compile(r"^(\s*)([A-Za-z_][\w.]*)\?{1,2}(\s*)$")
DS_IMPORT_RE = re.compile(
    r"^\s*(?:import|from)\s+(numpy|pandas|matplotlib|seaborn|sklearn|cv2|mediapipe|tensorflow|keras|torch|"
    r"transformers|scipy|plotly|PIL|nltk|spacy)\b",
    re.MULTILINE,
)


def cell_source(cell: dict) -> str:
    src = cell.get("source", "")
    return "".join(src) if isinstance(src, list) else src


def parses(src: str) -> bool:
    lines = [ln for ln in src.splitlines() if not ln.lstrip().startswith(("%", "!"))]
    try:
        ast.parse("\n".join(lines))
        return True
    except SyntaxError:
        return False


def main() -> None:
    apply = "--apply" in sys.argv
    notebooks = sorted(p for p in ROOT.rglob("*.ipynb") if ".venv" not in p.parts and ".git" not in p.parts)
    fixed_cells = 0
    fixed_files = 0
    pure_notes: list[str] = []
    bad_cells: list[tuple[str, int]] = []

    for nb_path in notebooks:
        raw = nb_path.read_text(encoding="utf-8")
        nb = json.loads(raw)
        code = "\n".join(cell_source(c) for c in nb["cells"] if c["cell_type"] == "code")
        if not DS_IMPORT_RE.search(code):
            pure_notes.append(str(nb_path.relative_to(ROOT)))

        changed = False
        for cell in nb["cells"]:
            if cell["cell_type"] != "code":
                continue
            src = cell["source"]
            lines = src if isinstance(src, list) else src.splitlines(keepends=True)
            new_lines = []
            hit = False
            for ln in lines:
                body, nl = (ln[:-1], "\n") if ln.endswith("\n") else (ln, "")
                m = INTROSPECT_RE.match(body)
                if m:
                    new_lines.append(f"{m.group(1)}help({m.group(2)}){nl}")
                    hit = True
                else:
                    new_lines.append(ln)
            if hit:
                cell["source"] = new_lines if isinstance(src, list) else "".join(new_lines)
                fixed_cells += 1
                changed = True

        if changed:
            fixed_files += 1
            if apply:
                # Preserve the file's existing serialisation style to keep the diff minimal.
                for kwargs in ({"indent": 1, "ensure_ascii": False}, {"indent": 1, "ensure_ascii": True}):
                    if json.dumps(json.loads(raw), **kwargs) + "\n" == raw:
                        nb_path.write_text(json.dumps(nb, **kwargs) + "\n", encoding="utf-8")
                        break
                else:
                    raise SystemExit(f"Unknown JSON style, refusing to rewrite: {nb_path}")

        final = json.loads(nb_path.read_text(encoding="utf-8")) if apply else nb
        for idx, cell in enumerate(final["cells"]):
            if cell["cell_type"] == "code" and not parses(cell_source(cell)):
                bad_cells.append((str(nb_path.relative_to(ROOT)), idx))

    print(f"Notebooks scanned: {len(notebooks)}")
    print(f"Genuine DS/ML/vision notebooks kept as .ipynb: {len(notebooks) - len(pure_notes)}")
    print(f"Pure-note notebooks needing .md/.py conversion: {len(pure_notes)}")
    for p in pure_notes:
        print("  PURE-NOTE:", p)
    print(f"IPython introspection cells {'fixed' if apply else 'to fix'}: {fixed_cells} (in {fixed_files} notebooks)")
    print(f"Code cells failing ast.parse after fix: {len(bad_cells)}")
    for b in bad_cells:
        print("  BAD CELL:", b)
    if apply and (bad_cells or pure_notes):
        sys.exit(1)


if __name__ == "__main__":
    main()

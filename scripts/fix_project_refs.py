#!/usr/bin/env python3
"""
Repair in-project references broken by the Phase 2 URL-safe renames (idempotent).

Renaming project-internal folders/files (`Components` -> `components`,
`face_detector` -> `face-detector`, `Test images` -> `test-images`, ...) breaks
string paths and JS imports that still use the old names. Every replacement
below is an explicit, reviewed literal; nothing is pattern-guessed.

After rewriting, the script verifies:
  * every relative JS import in the touched React app resolves to a real file
    with exactly matching case (macOS is case-insensitive, Linux/CI is not);
  * every touched .py file byte-compiles; every touched .ipynb/.json parses.

Usage: python scripts/fix_project_refs.py [--apply]
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = "content/projects/"
HMS_SRC = P + "web/javascript-projects/02-blog-page-based-project/23-hms-react-php-golang/client/src"
FACE_MASK = P + "legacy-archive/008-real-time-face-mask-detection"
FAULT = P + "ai-ml/python/deep-learning-projects/computer-vision/012-fault-detection-in-image"

# file -> [(old literal, new literal)]
LITERAL_FIXES: dict[str, list[tuple[str, str]]] = {
    f"{FACE_MASK}/detect_mask_video.py": [
        (r'r"face_detector\deploy.prototxt"', '"face-detector/deploy.prototxt"'),
        (
            r'r"face_detector\res10_300x300_ssd_iter_140000.caffemodel"',
            '"face-detector/res10_300x300_ssd_iter_140000.caffemodel"',
        ),
    ],
    f"{FACE_MASK}/train_mask_detector.py": [
        ('CATEGORIES = ["with_mask", "without_mask"]', 'CATEGORIES = ["with-mask", "without-mask"]'),
    ],
    f"{FAULT}/Fault_Detection.py": [("Test images", "test-images")],
    f"{FAULT}/fault-detection.ipynb": [
        ("os.listdir('Test images')", "os.listdir('test-images')"),
        ("'Test images/'", "'test-images/'"),
    ],
    P + "ai-ml/python/machine-learning-projects/01-linear-regression/LinearRegression.ipynb": [
        ("pd.read_csv('Life Expectancy Data.csv')", "pd.read_csv('life-expectancy-data.csv')"),
    ],
    P + "iot-and-desktop/desktop/gui-projects/11-image-filter/src/main.py": [
        ("Output images/Image after equalization.jpg", "output-images/image-after-equalization.jpg"),
        ("Output images", "output-images"),
    ],
    P + "mobile/ios-application/favouriteplaces/FavouritePlaces/Assets.xcassets/AppIcon.appiconset/Contents.json": [
        ('"Group 121.png"', '"group-121.png"'),
    ],
}

# Directory segments renamed inside the HMS React app; applied only inside import/require strings.
HMS_DIR_SEGMENTS = {
    "Components": "components",
    "Routes": "routes",
    "Patient": "patient",
    "Doctor": "doctor",
    "Admin": "admin",
    "Department": "department",
    "Feedback": "feedback",
}
IMPORT_RE = re.compile(r"""(\bfrom\s+|\bimport\s+|\brequire\(\s*)(["'])(\.{1,2}/[^"']+)\2""")


def fix_import_path(spec: str) -> str:
    parts = spec.split("/")
    # never touch the final segment: it is a file/module name, not a directory
    head = [HMS_DIR_SEGMENTS.get(seg, seg) for seg in parts[:-1]]
    return "/".join([*head, parts[-1]])


def exists_exact_case(path: Path) -> bool:
    """True if `path` exists with exactly this spelling (case-sensitive, even on macOS)."""
    cur = Path(path.anchor)
    for seg in path.parts[1:]:
        if not cur.is_dir() or seg not in {e.name for e in cur.iterdir()}:
            return False
        cur = cur / seg
    return True


def resolve_js_import(from_file: Path, spec: str) -> bool:
    base = Path(os.path.normpath(from_file.parent / spec))
    candidates = [base] + [Path(str(base) + ext) for ext in (".js", ".jsx", ".css", ".json")]
    candidates += [base / "index.js", base / "index.jsx"]
    return any(c.is_file() and exists_exact_case(c) for c in candidates)


def main() -> None:
    apply = "--apply" in sys.argv
    total = 0
    touched: list[Path] = []

    for rel, fixes in LITERAL_FIXES.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        new = text
        n = 0
        for old, repl in fixes:
            n += new.count(old)
            new = new.replace(old, repl)
        if n:
            print(f"{n:3d} literal fix(es): {rel}")
            total += n
            touched.append(path)
            if apply:
                path.write_text(new, encoding="utf-8")

    hms = ROOT / HMS_SRC
    js_files = sorted(p for p in hms.rglob("*") if p.suffix in {".js", ".jsx"})
    for path in js_files:
        text = path.read_text(encoding="utf-8")
        count = 0

        def sub(m: re.Match[str]) -> str:
            nonlocal count
            fixed = fix_import_path(m.group(3))
            if fixed != m.group(3):
                count += 1
            return f"{m.group(1)}{m.group(2)}{fixed}{m.group(2)}"

        new = IMPORT_RE.sub(sub, text)
        if count:
            print(f"{count:3d} import fix(es):  {path.relative_to(ROOT)}")
            total += count
            touched.append(path)
            if apply:
                path.write_text(new, encoding="utf-8")

    print(f"Total reference fixes {'applied' if apply else 'planned'}: {total}")

    # ---- verification (always runs against what is on disk) ----
    unresolved = []
    n_imports = 0
    for path in js_files:
        for m in IMPORT_RE.finditer(path.read_text(encoding="utf-8")):
            n_imports += 1
            if not resolve_js_import(path, m.group(3)):
                unresolved.append((str(path.relative_to(ROOT)), m.group(3)))
    print(f"HMS React relative imports checked: {n_imports}, unresolved (case-exact): {len(unresolved)}")
    for u in unresolved:
        print("  UNRESOLVED:", u)

    failures = 0
    for rel in LITERAL_FIXES:
        path = ROOT / rel
        try:
            if path.suffix == ".py":
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
            elif path.suffix in {".ipynb", ".json"}:
                json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001 - report every failure kind
            failures += 1
            print(f"  VERIFY FAILED: {rel}: {exc}")
    print(f"Touched-file parse/compile failures: {failures}")
    if apply and (unresolved or failures):
        sys.exit(1)


if __name__ == "__main__":
    main()

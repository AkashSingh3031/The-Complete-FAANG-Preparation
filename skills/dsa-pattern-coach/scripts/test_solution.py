#!/usr/bin/env python3
"""Run a solution file against a problem's test cases and report pass/fail per test.

The solution must be a complete program: read the test input from standard input and
print the answer to standard output (the format is in the problem's `io_format`).

Usage:
    python scripts/test_solution.py <problem-slug> <solution-file> [--timeout 5]
    python scripts/test_solution.py --list

Languages by extension: .py (python3), .cpp (g++ -std=c++17), .java (javac + java; the
public class must be `Solution`). Test data comes from assets/problems.json next to this
skill, so the script works without the source repository.
Exit code: 0 all tests passed, 1 a test failed or the build failed, 2 usage error.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "problems.json"


def norm(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def build(src: Path, tmp: Path) -> list[str] | str:
    ext = src.suffix.lower()
    if ext == ".py":
        return [sys.executable, str(src)]
    if ext == ".cpp":
        if not shutil.which("g++"):
            return "g++ not found on PATH"
        exe = tmp / "solution"
        p = subprocess.run(["g++", "-std=c++17", "-O1", "-o", str(exe), str(src)], capture_output=True, text=True)
        return [str(exe)] if p.returncode == 0 else "compile error:\n" + p.stderr[-2000:]
    if ext == ".java":
        if not shutil.which("javac"):
            return "javac not found on PATH"
        p = subprocess.run(["javac", "-d", str(tmp), str(src)], capture_output=True, text=True)
        return ["java", "-cp", str(tmp), src.stem] if p.returncode == 0 else "compile error:\n" + p.stderr[-2000:]
    return f"unsupported file type {ext!r} (use .py, .cpp or .java)"


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    problems = {p["slug"]: p for p in json.loads(ASSETS.read_text(encoding="utf-8"))["problems"]}
    if "--list" in sys.argv:
        for slug, p in problems.items():
            print(f"{slug:55s} {p['level']:13s} {', '.join(p['topics'])}")
        return 0
    if len(args) != 2:
        print(__doc__)
        return 2
    slug, src = args[0], Path(args[1]).resolve()
    timeout = float(sys.argv[sys.argv.index("--timeout") + 1]) if "--timeout" in sys.argv else 5.0
    if slug not in problems:
        print(f"Unknown problem '{slug}'. Run with --list to see the {len(problems)} available problems.")
        return 2
    if not src.is_file():
        print(f"Solution file not found: {src}")
        return 2
    tests = problems[slug]["tests"]
    with tempfile.TemporaryDirectory() as tmp:
        cmd = build(src, Path(tmp))
        if isinstance(cmd, str):
            print(cmd)
            return 1
        passed = 0
        for i, t in enumerate(tests, 1):
            try:
                p = subprocess.run(cmd, input=t["input"], capture_output=True, text=True, timeout=timeout)
                ok = p.returncode == 0 and norm(p.stdout) == norm(t["expected"])
                detail = "" if ok else (f"exit code {p.returncode}: {p.stderr.strip()[-300:]}" if p.returncode else f"expected {norm(t['expected'])!r}, got {norm(p.stdout)!r}")
            except subprocess.TimeoutExpired:
                ok, detail = False, f"timed out after {timeout}s (likely too slow or an infinite loop)"
            passed += ok
            print(f"test {i}: {'PASS' if ok else 'FAIL'}" + ("" if ok else f"\n  input: {t['input']!r}\n  {detail}"))
        print(f"{passed}/{len(tests)} tests passed")
        return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    sys.exit(main())

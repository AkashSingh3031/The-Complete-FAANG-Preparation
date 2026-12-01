#!/usr/bin/env python3
"""
verify_all.py - compile / parse / run every source file under content/.

What "verified" means per language (be precise about this when quoting results):

  C / C++   `g++ -std=c++17 -fsyntax-only -Werror=vla` (full parse + semantic check, no
            link/run; variable-length arrays are rejected)
  Python    `compile()` of the source + ruff critical rules (E9, F63, F7, F82)
  Java      `javac` to a temp dir (single file; falls back to the whole folder)
  JS        `node --check`; files containing JSX are parsed with a JSX-aware
            fallback only if one is available, otherwise reported as SKIPPED
  TS        `node --experimental-strip-types --check`
  SQL       executed with `sqlite3` against the nearest schema.sql + seed.sql
  Problems  every folder holding `tests.json` (flagship problems): each
            solution.{cpp,py,java} is BUILT AND RUN against every test case
  pytest    every `test_*.py` suite under content/ is EXECUTED

Only the "Problems" check executes code against expected output. Everything
else is a compile/parse-level check.

Files listed in scripts/verify_skips.json are skipped with a recorded reason
(e.g. Android sources that need the Android SDK).

Usage:
    python scripts/verify_all.py                 # everything
    python scripts/verify_all.py --lang cpp java # subset
    python scripts/verify_all.py --json out.json # machine-readable report
    python scripts/verify_all.py --max 40        # print at most N failures per language
Exit code: 0 only if there are 0 failures.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SKIPS_FILE = ROOT / "scripts" / "verify_skips.json"
VENV_BIN = ROOT / ".venv" / "bin"

CXX = os.environ.get("CXX", "g++")
CXX_STD = "-std=c++17"
JAVAC = next((p for p in ("/opt/homebrew/opt/openjdk/bin/javac", shutil.which("javac") or "") if p and Path(p).exists()), "javac")
JAVA = str(Path(JAVAC).with_name("java")) if Path(JAVAC).exists() else "java"
NODE = shutil.which("node") or "node"
RUFF = str(VENV_BIN / "ruff") if (VENV_BIN / "ruff").exists() else "ruff"
SKIP_DIRS = {"node_modules", "__pycache__", ".git", ".venv"}
TIMEOUT = 60


def run(cmd: list[str], *, cwd: Path | None = None, stdin: str | None = None, timeout: int = TIMEOUT) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True, timeout=timeout, errors="replace")
        return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s"
    except FileNotFoundError as exc:
        return 127, str(exc)


def load_skips() -> dict[str, str]:
    if not SKIPS_FILE.exists():
        return {}
    data = json.loads(SKIPS_FILE.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if not k.startswith("_")}


def skip_reason(rel: str, skips: dict[str, str]) -> str | None:
    for prefix, reason in skips.items():
        if rel == prefix or rel.startswith(prefix.rstrip("/") + "/"):
            return reason
    return None


def collect(exts: set[str]) -> list[Path]:
    out = []
    for dirpath, dirnames, filenames in os.walk(CONTENT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        out += [Path(dirpath) / f for f in sorted(filenames) if Path(f).suffix.lower() in exts]
    return out


def is_problem_dir(d: Path) -> bool:
    return (d / "tests.json").is_file()


# ---------------------------------------------------------------- per-language checks


def check_cpp(path: Path) -> tuple[bool, str]:
    std = CXX_STD if path.suffix.lower() != ".c" else "-std=c11"
    compiler = CXX if path.suffix.lower() != ".c" else (shutil.which("gcc") or "gcc")
    # Warnings are silenced except variable-length arrays, which are promoted to errors:
    # VLAs are a compiler extension, not ISO C++ (Clang's -Wno-everything is ignored by GCC).
    flags = ["-Wno-everything", "-Werror=vla"] if path.suffix.lower() != ".c" else ["-w"]
    code, out = run([compiler, std, "-fsyntax-only", *flags, str(path)])
    return code == 0, first_error(out)


def first_error(out: str) -> str:
    for line in out.splitlines():
        if "error" in line.lower():
            return line.strip()[:240]
    return out.strip().splitlines()[0][:240] if out.strip() else ""


def check_python(path: Path) -> tuple[bool, str]:
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
        return True, ""
    except (SyntaxError, ValueError, UnicodeDecodeError) as exc:
        return False, f"{type(exc).__name__}: {exc}"[:240]


def ruff_critical(paths: list[Path]) -> dict[str, str]:
    """Undefined names / syntax-level problems for all Python files in one ruff run."""
    if not paths:
        return {}
    code, out = run(
        [RUFF, "check", "--isolated", "--select", "E9,F63,F7,F82", "--output-format", "json", "--no-cache", *map(str, paths)],
        timeout=300,
    )
    try:
        items = json.loads(out[out.index("[") :]) if "[" in out else []
    except json.JSONDecodeError:
        return {"<ruff>": out[:240]}
    res: dict[str, str] = {}
    for it in items:
        res.setdefault(it["filename"], f"{it['code']} line {it['location']['row']}: {it['message']}"[:240])
    return res


def check_java(path: Path) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        code, out = run([JAVAC, "-proc:none", "-nowarn", "-d", tmp, str(path)])
        if code == 0:
            return True, ""
        siblings = sorted(str(p) for p in path.parent.glob("*.java"))
        if len(siblings) > 1:
            code2, _ = run([JAVAC, "-proc:none", "-nowarn", "-d", tmp, *siblings])
            if code2 == 0:
                return True, ""
        return False, first_error(out)


def looks_like_jsx(text: str) -> bool:
    import re

    return bool(re.search(r"(return|=>|\()\s*\(?\s*<[A-Za-z][\w.]*[\s/>]", text)) or "</" in text and "React" in text


def check_js(path: Path) -> tuple[bool | None, str]:
    code, out = run([NODE, "--check", str(path)])
    if code == 0:
        return True, ""
    text = path.read_text(encoding="utf-8", errors="replace")
    if looks_like_jsx(text):
        return None, "JSX source: needs a React/Babel toolchain to parse (not installed)"
    if "Cannot use import statement" in out or "Unexpected token 'export'" in out:
        with tempfile.TemporaryDirectory() as tmp:
            mjs = Path(tmp) / (path.stem + ".mjs")
            mjs.write_text(text, encoding="utf-8")
            code, out = run([NODE, "--check", str(mjs)])
            if code == 0:
                return True, ""
    return False, first_error(out) or out[:240]


TS_CHECK_JS = (
    "const m=require('node:module');const fs=require('node:fs');"
    "const js=m.stripTypeScriptTypes(fs.readFileSync(process.argv[1],'utf8'));"
    "new (require('node:vm').Script)(js,{filename:process.argv[1]});"
)


def check_ts(path: Path) -> tuple[bool, str]:
    """Strip the type annotations with Node's built-in stripper, then syntax-check the JavaScript."""
    code, out = run([NODE, "--no-warnings", "-e", TS_CHECK_JS, str(path)])
    return code == 0, first_error(out) or out[:240]


def check_sql(path: Path) -> tuple[bool | None, str]:
    """Run a .sql file in a fresh in-memory SQLite DB after the nearest schema.sql/seed.sql.

    If `<schema dir>/expected/<query name>.txt` exists, the query output must match it.
    """
    sqlite = shutil.which("sqlite3")
    if not sqlite:
        return None, "sqlite3 not installed"
    d = path.parent
    base = None
    while True:
        if (d / "schema.sql").is_file():
            base = d
            break
        if d == CONTENT or d == d.parent:
            break
        d = d.parent
    if base is None:
        return None, "no schema.sql found for this query file"
    if path.name == "schema.sql":
        chain = [path]
    elif path.name == "seed.sql":
        chain = [base / "schema.sql", path]
    else:
        chain = [base / "schema.sql"] + ([base / "seed.sql"] if (base / "seed.sql").is_file() else []) + [path]
    script = "".join(f".read '{p}'\n" for p in chain)
    code, out = run([sqlite, "-bail", ":memory:"], stdin=script)
    if code != 0:
        return False, first_error(out) or out[:240]
    expected = base / "expected" / (path.stem + ".txt")
    if path.name not in {"schema.sql", "seed.sql"}:
        if not expected.is_file():
            return False, f"no expected output file ({expected.relative_to(ROOT)})"
        if norm(out) != norm(expected.read_text(encoding="utf-8")):
            return False, "output differs from " + str(expected.relative_to(ROOT))
    return True, ""


# ---------------------------------------------------------------- flagship problems (build + run)


def norm(s: str) -> str:
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def check_problem(d: Path) -> list[tuple[str, bool, str]]:
    """Build and run every solution in a problem folder against tests.json."""
    results: list[tuple[str, bool, str]] = []
    rel = str(d.relative_to(ROOT))
    try:
        tests = json.loads((d / "tests.json").read_text(encoding="utf-8"))["tests"]
        assert tests, "tests.json has no test cases"
    except Exception as exc:  # noqa: BLE001
        return [(f"{rel}/tests.json", False, f"invalid tests.json: {exc}")]
    for required in ("meta.yaml", "problem.md"):
        if not (d / required).is_file():
            results.append((f"{rel}/{required}", False, "missing required file"))

    with tempfile.TemporaryDirectory() as tmp:
        runners: dict[str, list[str]] = {}
        cpp, py = d / "solution.cpp", d / "solution.py"
        javas = sorted(d.glob("*.java"))
        if cpp.is_file():
            exe = str(Path(tmp) / "sol")
            code, out = run([CXX, CXX_STD, "-O1", "-w", "-o", exe, str(cpp)], timeout=120)
            if code:
                results.append((f"{rel}/solution.cpp", False, "build: " + first_error(out)))
            else:
                runners[f"{rel}/solution.cpp"] = [exe]
        if py.is_file():
            runners[f"{rel}/solution.py"] = [sys.executable, str(py)]
        if javas:
            jdir = str(Path(tmp) / "java")
            code, out = run([JAVAC, "-proc:none", "-nowarn", "-d", jdir, *map(str, javas)], timeout=120)
            main = "Solution" if (d / "Solution.java").is_file() else javas[0].stem
            if code:
                results.append((f"{rel}/{javas[0].name}", False, "build: " + first_error(out)))
            else:
                runners[f"{rel}/{main}.java"] = [JAVA, "-cp", jdir, main]
        if not (cpp.is_file() or py.is_file() or javas):
            results.append((rel, False, "problem folder has no solution file"))

        for name, cmd in runners.items():
            ok, msg = True, ""
            for i, t in enumerate(tests, 1):
                code, out = run(cmd, stdin=t["input"], timeout=20)
                if code != 0 or norm(out) != norm(t["expected"]):
                    ok = False
                    msg = f"test {i}: exit {code}, expected {norm(t['expected'])[:60]!r}, got {norm(out)[:60]!r}"
                    break
            results.append((name, ok, msg if not ok else f"{len(tests)} tests"))
    return results


def run_pytest() -> dict:
    """Run every pytest suite under content/ (the LLD machine-coding designs)."""
    import re

    if not any(CONTENT.rglob("test_*.py")):
        return {"total": 0, "passed": 0, "failed": [], "skipped": []}
    code, out = run([sys.executable, "-m", "pytest", str(CONTENT), "-q", "-p", "no:cacheprovider"], cwd=ROOT, timeout=600)
    tail = out.strip().splitlines()[-1] if out.strip() else ""
    passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", tail)) else 0
    failed_n = int(m.group(1)) if (m := re.search(r"(\d+) failed", tail)) else 0
    errors_n = int(m.group(1)) if (m := re.search(r"(\d+) errors?", tail)) else 0
    fails = [(ln.split(" ")[1], "pytest " + ln.split(" ")[0]) for ln in out.splitlines() if ln.startswith(("FAILED ", "ERROR "))]
    if code != 0 and not fails:
        fails = [("pytest", tail or f"exit code {code}")]
    return {"total": passed + failed_n + errors_n, "passed": passed, "failed": fails, "skipped": []}


# ---------------------------------------------------------------- driver


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", nargs="*", default=["cpp", "python", "java", "js", "ts", "sql", "problems", "pytest"])
    ap.add_argument("--json")
    ap.add_argument("--max", type=int, default=25)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 4)
    args = ap.parse_args()

    skips = load_skips()
    report: dict[str, dict] = {}
    pool = ThreadPoolExecutor(max_workers=args.jobs)

    def record(lang: str, files: list[Path], checker) -> None:
        todo, skipped = [], []
        for f in files:
            rel = str(f.relative_to(ROOT))
            reason = skip_reason(rel, skips)
            if reason:
                skipped.append((rel, reason))
            else:
                todo.append(f)
        results = list(pool.map(checker, todo))
        fails, passed = [], 0
        for f, (ok, msg) in zip(todo, results):
            rel = str(f.relative_to(ROOT))
            if ok is None:
                skipped.append((rel, msg))
            elif ok:
                passed += 1
            else:
                fails.append((rel, msg))
        report[lang] = {"total": len(files), "passed": passed, "failed": fails, "skipped": skipped}

    problem_dirs = sorted({p.parent for p in CONTENT.rglob("tests.json")})
    in_problem = lambda p: is_problem_dir(p.parent)  # noqa: E731

    if "cpp" in args.lang:
        record("cpp", collect({".cpp", ".cc", ".cxx", ".c"}), check_cpp)
    if "python" in args.lang:
        py_files = collect({".py"})
        record("python", py_files, check_python)
        failed = {r for r, _ in report["python"]["failed"]}
        skipped = {r for r, _ in report["python"]["skipped"]}
        clean = [f for f in py_files if str(f.relative_to(ROOT)) not in failed | skipped]
        for fname, msg in sorted(ruff_critical(clean).items()):
            rel = os.path.relpath(fname, ROOT) if os.path.isabs(fname) else fname
            report["python"]["failed"].append((rel, "ruff " + msg))
            report["python"]["passed"] -= 1
    if "java" in args.lang:
        record("java", [f for f in collect({".java"}) if not in_problem(f)], check_java)
    if "js" in args.lang:
        record("js", collect({".js", ".mjs", ".cjs"}), check_js)
    if "ts" in args.lang:
        record("ts", collect({".ts"}), check_ts)
    if "sql" in args.lang:
        record("sql", collect({".sql"}), check_sql)
    if "problems" in args.lang:
        fails, passed, n = [], 0, 0
        for res in pool.map(check_problem, problem_dirs):
            for name, ok, msg in res:
                n += 1
                if ok:
                    passed += 1
                else:
                    fails.append((name, msg))
        report["problems (built + run against tests.json)"] = {
            "total": n,
            "passed": passed,
            "failed": fails,
            "skipped": [],
            "folders": len(problem_dirs),
        }

    if "pytest" in args.lang:
        report["unit tests (pytest, executed)"] = run_pytest()

    total_fail = 0
    print(f"{'check':<44}{'total':>7}{'passed':>8}{'failed':>8}{'skipped':>9}")
    for lang, r in report.items():
        total_fail += len(r["failed"])
        print(f"{lang:<44}{r['total']:>7}{r['passed']:>8}{len(r['failed']):>8}{len(r['skipped']):>9}")
    for lang, r in report.items():
        for rel, msg in r["failed"][: args.max]:
            print(f"FAIL [{lang.split()[0]}] {rel}\n       {msg}")
        if len(r["failed"]) > args.max:
            print(f"... {len(r['failed']) - args.max} more {lang} failures")
    skip_counts: dict[str, int] = {}
    for r in report.values():
        for _rel, reason in r["skipped"]:
            skip_counts[reason] = skip_counts.get(reason, 0) + 1
    for reason, n in sorted(skip_counts.items(), key=lambda kv: -kv[1]):
        print(f"SKIPPED {n:4d}: {reason}")
    print(f"\nTOTAL FAILURES: {total_fail}")

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1), encoding="utf-8")
    sys.exit(0 if total_fail == 0 else 1)


if __name__ == "__main__":
    main()

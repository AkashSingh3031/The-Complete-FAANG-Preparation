#!/usr/bin/env python3
"""
Second C++ pass (idempotent). Run after scripts/fix_cpp.py.

A. InterviewBit-style files define `RET Solution::method(args) { ... }` without
   declaring the class. A matching `class Solution` declaration is generated
   from the definitions found in the file.

B. Variable-length arrays (`int dp[n + 1];`, `bool used[n] = {0};`) are a
   compiler extension, not ISO C++. Every VLA that Clang reports (-Wvla) is
   converted to `std::vector`, one declaration at a time:
       T a[n];            ->  vector<T> a(n);
       T a[n] = {0};      ->  vector<T> a(n);
       T a[n][m];         ->  vector<vector<T>> a(n, vector<T>(m));
   Uses that only make sense for raw arrays are rewritten too
   (`memset(a, 0, sizeof(a))` -> `fill`, `sizeof(a)/sizeof(a[0])` -> `a.size()`,
   `sort(a, a + n)` -> `sort(a.begin(), a.begin() + n)`), and an array passed to
   a function declared with `T arr[]` / `T *arr` is passed as `a.data()`.
   If neither form compiles (the array is used through pointer arithmetic or
   handed to several pointer-taking helpers), the storage still moves into a
   vector and the name stays a pointer into it:
       T a[n];            ->  vector<T> a_storage(n); T *a = a_storage.data();
   A conversion is kept only if the file still compiles and no `sizeof(a)`
   remains; otherwise that declaration is left alone and reported.
   Note: a vector is zero-initialised, a raw local array is not. Code that read
   uninitialised elements had undefined behaviour before and now reads 0.

Usage: python scripts/fix_cpp_pass2.py [--apply]
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CXX = os.environ.get("CXX", "g++")
VLA_DIAG_RE = re.compile(r":(\d+):\d+: (?:warning: variable length array|error: variable-sized object may not be initialized)")
# cheap pre-filter: an array declarator whose size contains an identifier
MAYBE_VLA_RE = re.compile(r"^\s*[A-Za-z_][\w:<>, ]*\s+[A-Za-z_]\w*\s*\[[^\]\n]*[a-z_][^\]\n]*\]", re.M)
ALGOS = ("sort|stable_sort|reverse|fill|accumulate|max_element|min_element|lower_bound|upper_bound|unique|"
         "next_permutation|prev_permutation|binary_search|count|find|rotate|partial_sum|nth_element|iota|copy|equal_range")
SAFE_MEMSET = {"0": "0", "-1": "-1", "false": "false", "'\\0'": "'\\0'", "0x3f": "0x3f3f3f3f", "true": "true"}


def compile_out(text: str, *flags: str) -> tuple[int, str]:
    with tempfile.NamedTemporaryFile("w", suffix=".cpp", delete=False, encoding="utf-8") as tmp:
        tmp.write(text)
        name = tmp.name
    try:
        p = subprocess.run([CXX, "-std=c++17", "-fsyntax-only", *flags, name], capture_output=True, text=True, errors="replace")
        return p.returncode, p.stderr
    finally:
        os.unlink(name)


def vla_lines(text: str) -> list[int]:
    _code, err = compile_out(text, "-Wno-everything", "-Wvla")
    return sorted({int(m.group(1)) for m in VLA_DIAG_RE.finditer(err)})


# ---------------------------------------------------------------- A. Solution:: declarations

DEF_RE = re.compile(r"^([A-Za-z_][\w:<>,\s\*&]*?)\s*\bSolution::(\w+)\s*\(([^)]*)\)\s*(const)?\s*\{", re.M)


def add_solution_class(text: str) -> str | None:
    if "Solution::" not in text or re.search(r"\b(class|struct)\s+Solution\b", text):
        return None
    protos = []
    for m in DEF_RE.finditer(text):
        ret = " ".join(m.group(1).split())
        args = " ".join(m.group(3).split())
        protos.append(f"    {ret} {m.group(2)}({args}){' const' if m.group(4) else ''};")
    if not protos:
        return None
    # helper functions used as members without the Solution:: prefix stay free functions
    decl = "// Class declaration normally supplied by the online judge.\nclass Solution {\n  public:\n" + "\n".join(dict.fromkeys(protos)) + "\n};\n\n"
    first = DEF_RE.search(text)
    # insert before the first definition, but after any free helper it may call: put it right
    # after the prelude (includes / using / generated node types) so helpers can still precede use.
    last = 0
    for m in re.finditer(r"^[ \t]*(?:#[ \t]*include[^\n]*|using\s+namespace\s+std\s*;)[ \t]*\n", text, re.M):
        if m.start() < first.start():
            last = m.end()
    node_end = 0
    for m in re.finditer(r"^// Node type normally supplied by the online judge\.\n(?:.*\n)*?\};\n", text, re.M):
        if m.start() < first.start():
            node_end = m.end()
    pos = max(last, node_end)
    return text[:pos] + "\n" + decl + text[pos:].lstrip("\n")


# ---------------------------------------------------------------- B. VLAs

STMT_RE = re.compile(r"^(?P<indent>\s*)(?P<body>[^;{}()=]*\[[^;]*)\s*;\s*(?P<trail>//.*)?$")
ONE_RE = re.compile(r"^(?P<name>[A-Za-z_]\w*)\s*\[(?P<d1>[^\[\]]+)\]\s*(?:\[(?P<d2>[^\[\]]+)\])?\s*(?P<init>=\s*\{[\s0,falsenullptr'\\]*\})?$")
SCALAR_RE = re.compile(r"^\*?\s*[A-Za-z_]\w*(?:\s*=\s*[^,\[\]]+)?$")
NOT_TYPES = {"return", "delete", "new", "else", "case", "goto", "cin", "cout", "typedef", "using", "throw"}


def split_top(s: str) -> list[str]:
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([{<":
            depth += 1
        elif ch in ")]}>":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    parts.append(cur.strip())
    return parts


def parse_decl(line: str):
    """Split `T a[n], i, b[m][k];` into (indent, type, scalars, arrays, trailing comment) or None."""
    m = STMT_RE.match(line)
    if not m:
        return None
    body = m.group("body").strip()
    tokens = re.split(r"(\s+)", body)
    # the type is the first k whitespace-separated words; try the shortest split that parses
    for k in range(1, len(tokens), 2):
        typ = "".join(tokens[:k]).strip()
        rest = "".join(tokens[k:]).strip()
        if not typ or not rest or typ.split()[0] in NOT_TYPES or not re.fullmatch(r"[\w:<>,\s]+", typ):
            continue
        scalars, arrays = [], []
        for d in split_top(rest):
            one = ONE_RE.match(d)
            if one:
                arrays.append((one.group("name"), one.group("d1").strip(), one.group("d2")))
            elif SCALAR_RE.match(d):
                scalars.append(d)
            else:
                break
        else:
            if arrays:
                return m.group("indent"), " ".join(typ.split()), scalars, arrays, m.group("trail")
    return None


def convert_line(line: str, mode: str = "vector") -> tuple[str, list[tuple[str, bool]]] | None:
    """Rewrite a plain array declaration. mode "vector": the name becomes a std::vector.
    mode "pointer": storage is a std::vector and the name stays a raw pointer into it, so
    every existing use (indexing, pointer arithmetic, `T arr[]` parameters) keeps working."""
    parsed = parse_decl(line)
    if parsed is None:
        return None
    indent, typ, scalars, arrays, trail = parsed
    elem = typ.replace("static ", "").strip()
    out, names = [], []
    if scalars:
        out.append(f"{typ} {', '.join(scalars)};")
    for name, d1, d2 in arrays:
        if d2:
            out.append(f"vector<vector<{elem}>> {name}({d1}, vector<{elem}>({d2.strip()}));")
        elif mode == "pointer":
            if elem == "bool":  # vector<bool> is bit-packed and has no data()
                out.append(f"unique_ptr<bool[]> {name}_storage(new bool[{d1}]()); bool *{name} = {name}_storage.get();")
            else:
                out.append(f"vector<{elem}> {name}_storage({d1}); {elem} *{name} = {name}_storage.data();")
        else:
            out.append(f"vector<{elem}> {name}({d1});")
        names.append((name, bool(d2)))
    return indent + " ".join(out) + (f"  {trail}" if trail else ""), names


def rewrite_uses(text: str, name: str, is_2d: bool) -> str:
    n = re.escape(name)

    def memset(m: re.Match[str]) -> str:
        val = m.group(1).strip()
        if val not in SAFE_MEMSET:
            return m.group(0)
        v = SAFE_MEMSET[val]
        if is_2d:
            return f"for (auto &row_ : {name}) fill(row_.begin(), row_.end(), {v})"
        return f"fill({name}.begin(), {name}.end(), {v})"

    text = re.sub(rf"\bmemset\s*\(\s*{n}\s*,\s*([^,]+?)\s*,\s*sizeof\s*\(?\s*{n}\s*\)?\s*\)", memset, text)
    text = re.sub(rf"\bsizeof\s*\(\s*{n}\s*\)\s*/\s*sizeof\s*\(\s*{n}\s*\[\s*0\s*\]\s*\)", f"{name}.size()", text)
    if not is_2d:
        text = re.sub(rf"\b({ALGOS})\s*\(\s*{n}\s*,", rf"\1({name}.begin(),", text)
        text = re.sub(rf"([(,]\s*){n}\s*\+\s*(?=[\w(])", rf"\1{name}.begin() + ", text)
    return text


def ensure_vector_header(text: str) -> str:
    if re.search(r"#\s*include\s*<vector>", text):
        return text
    m = re.search(r"^[ \t]*#[ \t]*include[^\n]*\n", text, re.M)
    return (text[: m.start()] + "#include <vector>\n" + text[m.start():]) if m else "#include <vector>\n" + text


def fix_vlas(text: str) -> tuple[str, int, int]:
    """Convert VLAs one declaration at a time. Returns (text, converted, left)."""
    converted = 0
    skipped: set[str] = set()
    base_ok = compile_out(text, "-w")[0] == 0
    for _ in range(60):
        lines = text.split("\n")
        todo = [ln for ln in vla_lines(text) if lines[ln - 1].strip() not in skipped]
        if not todo:
            break
        ln = todo[0]
        res = convert_line(lines[ln - 1])
        if res is None:
            skipped.add(lines[ln - 1].strip())
            continue
        new_line, names = res
        cand_lines = lines[:]
        cand_lines[ln - 1] = new_line
        cand = "\n".join(cand_lines)
        for name, is_2d in names:
            cand = rewrite_uses(cand, name, is_2d)
        cand = ensure_vector_header(cand)
        if not re.search(r"using\s+namespace\s+std", cand):
            cand = cand.replace("vector<", "std::vector<")
        ok = compile_out(cand, "-w")[0] == 0
        if not ok and base_ok and all(not two_d for _n, two_d in names):
            # The array is handed to a function that takes `T arr[]` / `T *arr`:
            # pass the vector's underlying buffer instead (same memory, same semantics).
            cand2 = cand
            for name, _two_d in names:
                cand2 = re.sub(rf"(?<=[(,])(\s*){re.escape(name)}(\s*)(?=[,)])", rf"\1{name}.data()\2", cand2)
            if cand2 != cand and compile_out(cand2, "-w")[0] == 0:
                cand, ok = cand2, True
        if not ok and base_ok:
            # Last resort: keep the name as a raw pointer into vector-owned storage.
            res_p = convert_line(lines[ln - 1], mode="pointer")
            if res_p is not None and not any(f"{nm}_storage" in text for nm, _ in names):
                cand_lines = lines[:]
                cand_lines[ln - 1] = res_p[0]
                cand3 = ensure_vector_header("\n".join(cand_lines))
                if "unique_ptr<" in cand3 and not re.search(r"#\s*include\s*<memory>", cand3):
                    cand3 = cand3.replace("#include <vector>", "#include <memory>\n#include <vector>", 1)
                if not re.search(r"using\s+namespace\s+std", cand3):
                    cand3 = cand3.replace("vector<", "std::vector<").replace("unique_ptr<", "std::unique_ptr<")
                if compile_out(cand3, "-w")[0] == 0:
                    cand, ok = cand3, True
        leftover_sizeof = any(re.search(rf"\bsizeof\s*\(?\s*{re.escape(nm)}\b", cand) for nm, _ in names)
        if (ok or not base_ok and len(vla_lines(cand)) < len(vla_lines(text))) and not leftover_sizeof:
            if ok or compile_out(cand, "-w")[1].count("error") <= compile_out(text, "-w")[1].count("error"):
                text = cand
                converted += len(names)
                base_ok = ok
                continue
        skipped.add(lines[ln - 1].strip())
    return text, converted, len(vla_lines(text))


FORCE = False  # set when explicit files are given: skip the cheap pre-filter


def process(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    orig = text
    res = {"file": str(path.relative_to(ROOT)), "class": 0, "vla": 0, "left": 0}
    with_class = add_solution_class(text)
    if with_class and compile_out(with_class, "-w")[0] == 0:
        text = with_class
        res["class"] = 1
    if FORCE or MAYBE_VLA_RE.search(text):
        text, res["vla"], res["left"] = fix_vlas(text)
    res["new"] = text if text != orig else None
    return res


def main() -> None:
    apply = "--apply" in sys.argv
    only = [a for a in sys.argv[1:] if a.endswith(".cpp")]
    files = [ROOT / a for a in only] if only else sorted((ROOT / "content").rglob("*.cpp"))
    global FORCE
    FORCE = bool(only) or "--all" in sys.argv
    with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        results = list(pool.map(process, files))
    for r in results:
        if apply and r["new"] is not None:
            (ROOT / r["file"]).write_text(r["new"], encoding="utf-8")
    print(f"Solution class declarations added: {sum(r['class'] for r in results)}")
    print(f"VLA declarations converted to std::vector: {sum(r['vla'] for r in results)} in {sum(1 for r in results if r['vla'])} files")
    left = [r for r in results if r["left"]]
    print(f"VLA declarations left (not a plain declaration, or conversion did not compile): {sum(r['left'] for r in left)} in {len(left)} files")
    for r in left[:80]:
        print(f"  LEFT {r['left']}: {r['file']}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Make every C++ file under content/ compile standalone on Clang and GCC (idempotent).

Per file, in order, each step verified with `g++ -std=c++17 -fsyntax-only`:

1. `#include <bits/stdc++.h>` (GCC-only) -> the explicit standard headers the
   file actually uses (token-based detection; falls back to the full list).
2. Online-judge snippets (class Solution / bare functions with no includes) get
   the headers they use plus `using namespace std;`.
3. Judge-provided types that the snippet uses but does not define (TreeNode,
   ListNode, Node, BinaryTreeNode<T>, LinkedListNode<T>, ...) are defined, with
   the members the snippet accesses.
4. Files with no `main` get a compile-check entry point. It runs no test cases:
   it only makes the translation unit a complete, linkable program.
5. `register` storage class (removed in C++17) is dropped.
6. Midpoint `(l + r) / 2` / `(l + r) >> 1` -> `l + (r - l) / 2` (no int overflow).

A file is only rewritten if the result compiles, or if it did not compile
before either (partial improvements are kept and the file is reported).

Usage: python scripts/fix_cpp.py [--apply] [--json report.json]
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CXX = os.environ.get("CXX", "g++")

# header -> identifiers that require it
HEADER_TOKENS: dict[str, list[str]] = {
    "algorithm": [
        "sort", "reverse", "max", "min", "swap", "lower_bound", "upper_bound", "binary_search", "max_element",
        "min_element", "next_permutation", "prev_permutation", "unique", "fill", "count", "find", "stable_sort",
        "nth_element", "rotate", "for_each", "all_of", "any_of", "none_of", "minmax", "partial_sort", "equal_range",
        "is_sorted", "remove", "remove_if", "replace", "copy", "transform", "merge", "__gcd", "minmax_element",
        "count_if", "find_if", "make_heap", "push_heap", "pop_heap", "clamp", "includes", "set_union",
        "set_intersection", "shuffle", "random_shuffle", "partition", "iter_swap", "fill_n", "mismatch", "equal",
        "lexicographical_compare", "sort_heap", "inplace_merge", "set_difference",
    ],
    "array": ["array"],
    "bitset": ["bitset"],
    "cassert": ["assert"],
    "cctype": ["isdigit", "isalpha", "isalnum", "tolower", "toupper", "isupper", "islower", "isspace", "ispunct"],
    "chrono": ["chrono", "high_resolution_clock", "steady_clock"],
    "climits": ["INT_MAX", "INT_MIN", "LLONG_MAX", "LLONG_MIN", "LONG_MAX", "LONG_MIN", "UINT_MAX", "CHAR_BIT",
                "ULLONG_MAX", "SHRT_MAX", "CHAR_MAX", "LONG_LONG_MAX", "LONG_LONG_MIN"],
    "cmath": ["sqrt", "pow", "abs", "ceil", "floor", "log", "log2", "log10", "fabs", "round", "sin", "cos", "tan",
              "atan", "atan2", "exp", "cbrt", "hypot", "fmod", "sqrtl", "powl", "acos", "asin", "trunc", "M_PI",
              "llround", "lround", "isnan", "INFINITY", "NAN", "fmax", "fmin", "ceill", "floorl", "log1p"],
    "complex": ["complex"],
    "cstdint": ["int64_t", "uint64_t", "int32_t", "uint32_t", "int8_t", "uint8_t", "int16_t", "uint16_t",
                "INT64_MAX", "INT32_MAX", "INT64_MIN", "INT32_MIN", "SIZE_MAX", "UINT64_MAX"],
    "cstdio": ["printf", "scanf", "puts", "getchar", "putchar", "freopen", "fopen", "fclose", "sprintf", "sscanf",
               "fgets", "stdin", "stdout", "EOF", "getchar_unlocked", "putchar_unlocked", "fflush", "fprintf",
               "gets", "snprintf", "fscanf", "fread", "fwrite", "stderr", "getc", "putc"],
    "cstdlib": ["malloc", "free", "exit", "rand", "srand", "atoi", "atol", "atoll", "calloc", "realloc", "qsort",
                "system", "strtol", "strtoll", "EXIT_SUCCESS", "EXIT_FAILURE", "llabs", "labs", "atof", "abort",
                "strtoul", "strtoull", "RAND_MAX", "div"],
    "cstring": ["memset", "memcpy", "strlen", "strcmp", "strcpy", "strcat", "memmove", "strncpy", "strchr",
                "strstr", "memcmp", "strncmp", "strtok", "strrev", "strncat", "strrchr"],
    "ctime": ["time", "clock", "CLOCKS_PER_SEC", "time_t", "clock_t"],
    "deque": ["deque"],
    "fstream": ["ifstream", "ofstream", "fstream"],
    "functional": ["function", "greater", "less", "hash", "bind", "plus", "minus", "multiplies", "ref",
                   "greater_equal", "less_equal", "equal_to", "not_fn"],
    "iomanip": ["setprecision", "setw", "setfill", "fixed", "setbase", "showpoint", "quoted"],
    "iostream": ["cin", "cout", "cerr", "endl", "clog", "ios", "ios_base", "getline", "istream", "ostream", "ws",
                 "flush", "boolalpha"],
    "iterator": ["back_inserter", "ostream_iterator", "istream_iterator", "inserter", "distance", "advance", "next",
                 "prev", "begin", "end", "rbegin", "rend", "front_inserter", "reverse_iterator"],
    "limits": ["numeric_limits"],
    "list": ["list"],
    "map": ["map", "multimap"],
    "memory": ["unique_ptr", "shared_ptr", "make_unique", "make_shared", "weak_ptr", "allocator"],
    "numeric": ["accumulate", "iota", "gcd", "lcm", "partial_sum", "inner_product", "adjacent_difference",
                "reduce"],
    "optional": ["optional", "nullopt"],
    "queue": ["queue", "priority_queue"],
    "random": ["mt19937", "mt19937_64", "uniform_int_distribution", "random_device", "default_random_engine",
               "uniform_real_distribution"],
    "set": ["set", "multiset"],
    "sstream": ["stringstream", "istringstream", "ostringstream"],
    "stack": ["stack"],
    "stdexcept": ["runtime_error", "invalid_argument", "out_of_range", "logic_error", "exception",
                  "overflow_error", "underflow_error", "length_error", "domain_error", "range_error"],
    "string": ["string", "to_string", "stoi", "stol", "stoll", "stod", "stoul", "stoull", "stof", "getline",
               "wstring", "u16string"],
    "string_view": ["string_view"],
    "tuple": ["tuple", "tie", "make_tuple", "get"],
    "unordered_map": ["unordered_map", "unordered_multimap"],
    "unordered_set": ["unordered_set", "unordered_multiset"],
    "utility": ["pair", "make_pair", "move", "forward", "exchange"],
    "vector": ["vector"],
}
ALL_HEADERS = sorted(HEADER_TOKENS)
C_COMPAT = {"stdio.h": "cstdio", "stdlib.h": "cstdlib", "string.h": "cstring", "math.h": "cmath",
            "limits.h": "climits", "ctype.h": "cctype", "assert.h": "cassert", "time.h": "ctime"}

BITS_RE = re.compile(r"^[ \t]*#[ \t]*include[ \t]*[<\"][ \t]*bits/stdc\+\+\.h[ \t]*[>\"][ \t]*(?://[^\n]*)?\n?", re.M)
INCLUDE_RE = re.compile(r"^[ \t]*#[ \t]*include[ \t]*[<\"]([^>\"]+)[>\"]", re.M)
USING_STD_RE = re.compile(r"^\s*using\s+namespace\s+std\s*;", re.M)
MAIN_RE = re.compile(r"\bmain\s*\(")
REGISTER_RE = re.compile(r"\bregister\s+(?=[A-Za-z_])")
COMMENT_RE = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)
STRING_RE = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')

BOUND_NAMES = r"(?:l|r|lo|hi|low|high|left|right|start|end|s|e|st|en|beg|first|last|i|j|lb|ub|L|R|lft|rgt|strt)"
UPPER_NAMES = {"r", "hi", "high", "right", "end", "e", "en", "last", "ub", "R", "rgt", "j"}
MID_RE = re.compile(rf"\(\s*({BOUND_NAMES})\s*\+\s*({BOUND_NAMES})\s*\)\s*(?:/\s*2(?![\d.])|>>\s*1(?!\d))")

NODE_TYPES = ["TreeNode", "ListNode", "BinaryTreeNode", "LinkedListNode", "Node", "graphNode", "DLLNode",
              "TrieNode", "BSTNode", "GraphNode", "DoublyLinkedListNode", "SinglyLinkedListNode"]
PTR_MEMBERS = ["next", "prev", "left", "right", "random", "bottom", "child", "down", "parent", "nextRight", "arb",
               "back", "up"]
VAL_MEMBERS = ["val", "data", "key", "value", "info"]
INT_MEMBERS = ["height", "hd", "count", "size", "freq", "level", "isEnd", "isLeaf", "flag", "col", "row"]
VEC_MEMBERS = ["neighbors", "children", "neighbours"]
MAIN_STUB = (
    "\n\n// Compile-check entry point: this file is an online-judge solution with no driver.\n"
    "// It runs no test cases; it only makes the file a complete program that builds on its own.\n"
    "int main() { return 0; }\n"
)


def strip_code(text: str) -> str:
    """Source with comments and string/char literals blanked out (for token detection)."""
    return STRING_RE.sub('""', COMMENT_RE.sub(" ", text))


def compiles(text: str, suffix: str = ".cpp") -> tuple[bool, str]:
    with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8") as tmp:
        tmp.write(text)
        name = tmp.name
    try:
        p = subprocess.run([CXX, "-std=c++17", "-fsyntax-only", "-w", name], capture_output=True, text=True, errors="replace")
        return p.returncode == 0, p.stderr
    finally:
        os.unlink(name)


def needed_headers(code: str) -> list[str]:
    words = set(re.findall(r"[A-Za-z_]\w*", code))
    return [h for h, toks in HEADER_TOKENS.items() if words.intersection(toks)]


def include_block(headers: list[str]) -> str:
    return "".join(f"#include <{h}>\n" for h in sorted(set(headers)))


def node_definition(name: str, code: str) -> str:
    """Definition of a judge-provided node type, shaped by the members the snippet uses."""
    used = set(re.findall(r"(?:->|\.)\s*([A-Za-z_]\w*)", code))
    is_template = bool(re.search(rf"\b{name}\s*<", code))
    vals = [m for m in VAL_MEMBERS if m in used]
    if not vals:
        vals = ["val"] if name in {"TreeNode", "ListNode"} else ["data"]
    ptrs = [m for m in PTR_MEMBERS if m in used]
    if not ptrs:
        ptrs = ["left", "right"] if "Tree" in name or name == "BSTNode" else ["next"]
    ints = [m for m in INT_MEMBERS if m in used]
    vecs = [m for m in VEC_MEMBERS if m in used]
    t = "T" if is_template else "int"
    self_t = f"{name}<T>" if is_template else name
    lines = []
    if is_template:
        lines.append("template <typename T>")
    lines.append(f"struct {name} {{")
    for v in vals:
        lines.append(f"    {t} {v};")
    for i in ints:
        lines.append(f"    int {i};")
    for p in ptrs:
        lines.append(f"    {self_t} *{p};")
    for v in vecs:
        lines.append(f"    std::vector<{self_t} *> {v};")
    inits = [f"{v}()" for v in vals] + [f"{i}(0)" for i in ints] + [f"{p}(nullptr)" for p in ptrs]
    inits_x = [f"{v}(x)" for v in vals] + [f"{i}(0)" for i in ints] + [f"{p}(nullptr)" for p in ptrs]
    lines.append(f"    {name}() : {', '.join(inits)} {{}}")
    lines.append(f"    {name}({t} x) : {', '.join(inits_x)} {{}}")
    if len(ptrs) == 1:
        extra = [f"{v}(x)" for v in vals] + [f"{i}(0)" for i in ints] + [f"{ptrs[0]}(a)"]
        lines.append(f"    {name}({t} x, {self_t} *a) : {', '.join(extra)} {{}}")
    elif len(ptrs) >= 2:
        extra = [f"{v}(x)" for v in vals] + [f"{i}(0)" for i in ints]
        extra += [f"{ptrs[0]}(a)", f"{ptrs[1]}(b)"] + [f"{p}(nullptr)" for p in ptrs[2:]]
        lines.append(f"    {name}({t} x, {self_t} *a, {self_t} *b) : {', '.join(extra)} {{}}")
    for v in vecs:
        extra = [f"{x}(x)" for x in vals] + [f"{i}(0)" for i in ints] + [f"{p}(nullptr)" for p in ptrs] + [f"{v}(c)"]
        lines.append(f"    {name}({t} x, std::vector<{self_t} *> c) : {', '.join(extra)} {{}}")
        break
    lines.append("};")
    return "\n".join(lines) + "\n"


def missing_node_types(code: str) -> list[str]:
    out = []
    for name in NODE_TYPES:
        if not re.search(rf"\b{name}\b", code):
            continue
        if re.search(rf"\b(?:struct|class)\s+{name}\b\s*(?:final\s*)?[{{:]", code) or re.search(rf"\btypedef\b[^;]*\b{name}\s*;", code):
            continue
        out.append(name)
    return out


def insert_after_prelude(text: str, block: str) -> str:
    """Insert `block` after the last top-level #include / using-namespace line (or at the top)."""
    last = 0
    for m in list(INCLUDE_RE.finditer(text)) + list(USING_STD_RE.finditer(text)):
        end = text.find("\n", m.end())
        last = max(last, len(text) if end == -1 else end + 1)
    return text[:last] + ("\n" if last and not block.startswith("\n") else "") + block + ("\n" if last == 0 else "") + text[last:]


def transform(text: str, *, full_headers: bool) -> str:
    code = strip_code(text)
    new = REGISTER_RE.sub("", text) if re.search(r"\bregister\s", code) else text

    # 6. overflow-safe midpoints (skip matches inside comments by working line-wise on code lines)
    def mid(m: re.Match[str]) -> str:
        a, b = m.group(1), m.group(2)
        # (high + low) / 2 must become low + (high - low) / 2: with the operands the other way
        # round the division would truncate towards the upper bound and change the result.
        if a in UPPER_NAMES and b not in UPPER_NAMES:
            a, b = b, a
        return f"({a} + ({b} - {a}) / 2)"

    new = "\n".join(ln if ln.lstrip().startswith("//") else MID_RE.sub(mid, ln) for ln in new.split("\n"))

    had_bits = bool(BITS_RE.search(new))
    existing = {C_COMPAT.get(h.strip(), h.strip()) for h in INCLUDE_RE.findall(new)}
    wanted = ALL_HEADERS if full_headers else needed_headers(code)
    add = [h for h in wanted if h not in existing]
    block = include_block(add)

    if had_bits:
        first = BITS_RE.search(new)
        new = new[: first.start()] + block + BITS_RE.sub("", new[first.start():], count=0)
    elif add:
        if INCLUDE_RE.search(new):
            m = list(INCLUDE_RE.finditer(new))[-1]
            end = new.find("\n", m.end())
            end = len(new) if end == -1 else end + 1
            new = new[:end] + block + new[end:]
        else:
            new = block + "\n" + new

    code2 = strip_code(new)
    is_snippet = not INCLUDE_RE.search(text)
    if not USING_STD_RE.search(code2) and (is_snippet or not re.search(r"\bstd\s*::", code2)):
        new = insert_after_prelude(new, "using namespace std;\n")

    missing = missing_node_types(strip_code(new))
    if missing:
        if "vector" not in {h.strip() for h in INCLUDE_RE.findall(new)}:
            new = insert_after_prelude(new, "") if False else new.replace("#include", "#include <vector>\n#include", 1) if "#include" in new else "#include <vector>\n" + new
        defs = "\n".join(node_definition(n, strip_code(new)) for n in missing)
        new = insert_after_prelude(new, "\n// Node type normally supplied by the online judge.\n" + defs)

    if not MAIN_RE.search(strip_code(new)):
        new = new.rstrip("\n") + MAIN_STUB
    return new


def process(path: Path) -> dict:
    rel = str(path.relative_to(ROOT))
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.strip():
        return {"file": rel, "status": "empty"}
    ok_before, _ = compiles(text)
    code = strip_code(text)
    wants_change = (
        not ok_before
        or BITS_RE.search(text)
        or MID_RE.search(code)
        or not MAIN_RE.search(code)
        or re.search(r"\bregister\s", code)
    )
    if not wants_change:
        return {"file": rel, "status": "unchanged"}
    best, err = None, ""
    for full in (False, True):
        cand = transform(text, full_headers=full)
        ok, err = compiles(cand)
        if ok:
            best = cand
            break
        if full and not ok_before:
            best = cand  # keep the partial improvement; still reported as failing
    if best is None or best == text:
        return {"file": rel, "status": "unchanged" if ok_before else "still-failing", "error": first_error(err)}
    ok_after, err = compiles(best)
    return {
        "file": rel,
        "status": "fixed" if ok_after and not ok_before else ("normalized" if ok_after else "still-failing"),
        "error": "" if ok_after else first_error(err),
        "new": best,
    }


def first_error(err: str) -> str:
    for line in err.splitlines():
        if "error" in line:
            return re.sub(r"^.*?error: ", "", line)[:200]
    return ""


def main() -> None:
    apply = "--apply" in sys.argv
    files = sorted(p for p in (ROOT / "content").rglob("*.cpp"))
    with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        results = list(pool.map(process, files))
    counts: dict[str, int] = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
        if apply and "new" in r:
            (ROOT / r["file"]).write_text(r["new"], encoding="utf-8")
    print(f"C++ files: {len(files)}")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")
    still = [r for r in results if r["status"] == "still-failing"]
    for r in still[:60]:
        print(f"STILL FAILING {r['file']}\n      {r.get('error', '')}")
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        Path(out).write_text(json.dumps([{k: v for k, v in r.items() if k != "new"} for r in results], indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

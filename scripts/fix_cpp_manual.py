#!/usr/bin/env python3
"""
Hand-reviewed C++ fixes that the generic passes cannot make (idempotent).
Run after fix_cpp.py and fix_cpp_pass2.py.

Every edit is an explicit literal or a narrowly scoped regex on a named file;
see AUDIT_REPORT.md (Phase 3) for the reason behind each one. Afterwards any
file still carrying the "every standard header" fallback block from fix_cpp.py
is reduced to the headers it actually uses, provided it still compiles.

Usage: python scripts/fix_cpp_manual.py [--apply]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_cpp import ALL_HEADERS, compiles, include_block, needed_headers, strip_code  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
C = "content/"
CP = C + "competitive-programming/"
DSA = C + "dsa/"
CF726 = CP + "codeforces/2-contests/rounds/726/div-2/cpp/"

MAIN_STUB_RE = re.compile(r"\n*// Compile-check entry point:[^\n]*\n//[^\n]*\nint main\(\) \{ return 0; \}\n?")

# file -> list of (old literal, new literal)
LITERALS: dict[str, list[tuple[str, str]]] = {
    # invalid declaration `int i, j, int n;` and a missing block around the outer loop body
    CP + "work-at-tech/1-basic-coding-for-beginners/1-beginner/cpp/26-star-pattern-2.cpp": [
        ("\tint  i, j, int n;\n", "\tint i, j, n;\n"),
        (
            "\tfor(i = 1; i <= n; i++)\n\t    for(j = 1; j <= i; j++)\n\t\t    cout << \"*\";\n\t    cout << endl;\n",
            "\tfor(i = 1; i <= n; i++) {\n\t    for(j = 1; j <= i; j++)\n\t\t    cout << \"*\";\n\t    cout << endl;\n\t}\n",
        ),
    ],
    # `n` was never declared; also guard the empty array (arr[0] would be out of bounds)
    CP + "work-at-tech/2-data-structures-and-algorithms/1-topics/01-arrays/1-easy/01-cumulative-sum.cpp": [
        (
            "   vector<int> cumulativeSum(n);\n   cumulativeSum[0] = arr[0];\n",
            "   if (arr.empty()) return {};\n   vector<int> cumulativeSum(arr.size());\n   cumulativeSum[0] = arr[0];\n",
        ),
    ],
    # __gcd is a libstdc++ internal; std::gcd (<numeric>, C++17) is the portable spelling
    CP + "coding-ninjas/2-contests/monthly-contest/monthly-contest-03/cpp/3-zeros.cpp": [("(a/__gcd(a,B))", "(a/gcd(a,B))")],
    # user class named `stack` collides with std::stack under `using namespace std`;
    # the print loop also ran n+1 times and peeked an empty stack
    DSA + "foundation/data-structures/09-stack/cpp/05-basics-of-array-imple-of-stack.cpp": [
        ("class stack{", "class Stack{"),
        ("    stack(int n)\n", "    Stack(int n)\n"),
        ("        stack st(n);", "        Stack st(n);"),
        ("        for(int i=n;i>=0;i--)\n", "        for(int i=n;i>0;i--)\n"),
    ],
    # a URL line that was never commented out
    DSA + "sheets/love-babbar-450/cpp/04-searching-and-sorting/13-count-triplets-with-sum-smaller-than-x.cpp": [
        ("Link : https://practice.geeksforgeeks.org/", "// Link : https://practice.geeksforgeeks.org/"),
    ],
    # abbreviated function template (`auto` parameter) is C++20; spell it as a C++17 template
    CF726 + "03-challenging-cliffs.cpp": [("auto prep(auto a, int p) {", "template <typename Container>\nauto prep(Container a, int p) {")],
}

# file -> code inserted after `using namespace std;` (judge-provided declarations)
PRELUDES: dict[str, str] = {
    CP + "coding-ninjas/2-contests/beginner-contest/beginner-contest-09/cpp/3-team-captian.cpp": (
        "\n// Linked-list node normally supplied by the online judge.\n"
        "class List {\n  public:\n    int data;\n    List *next;\n    List() : data(0), next(nullptr) {}\n    List(int v) : data(v), next(nullptr) {}\n};\n"
    ),
}

CELEBRITY = DSA + "sheets/striver-sde-sheet/cpp/14-day-14-stack-and-queue/codestudio/10-the-celebrity-problem.cpp"
CELEBRITY_PRELUDE = (
    "\n// The judge supplies knows(A, B). This stand-in is backed by a matrix so the file builds and\n"
    "// the solution can be exercised: ACQUAINTED[a][b] is true when person a knows person b.\n"
    "static vector<vector<bool>> ACQUAINTED;\n"
    "bool knows(int A, int B) { return ACQUAINTED[A][B]; }\n"
)
CELEBRITY_MAIN = (
    "\n\nint main() {\n"
    "    ACQUAINTED = {{false, true, false}, {false, false, false}, {true, true, false}};\n"
    "    assert(findCelebrity(3) == 1);  // everyone knows 1, 1 knows nobody\n"
    "    ACQUAINTED = {{false, true}, {true, false}};\n"
    "    assert(findCelebrity(2) == -1);  // they know each other: no celebrity\n"
    "    ACQUAINTED = {{false}};\n"
    "    assert(findCelebrity(1) == 0);\n"
    "    return 0;\n}\n"
)


def rewrite(rel: str, text: str) -> str:
    new = text
    for old, repl in LITERALS.get(rel, []):
        if repl not in new:
            if old not in new:
                raise SystemExit(f"{rel}: expected text not found: {old!r}")
            new = new.replace(old, repl)
    if rel in PRELUDES and PRELUDES[rel].strip().splitlines()[0] not in new:
        new = new.replace("using namespace std;\n", "using namespace std;\n" + PRELUDES[rel], 1)
    if rel == CELEBRITY and "ACQUAINTED" not in new:
        new = new.replace("using namespace std;\n", "using namespace std;\n" + CELEBRITY_PRELUDE, 1)
        new = MAIN_STUB_RE.sub("", new).rstrip("\n") + CELEBRITY_MAIN
    if rel.startswith(CF726):
        # GCC-only policy-based containers are included but never used in these four files
        new = re.sub(r"^#include <ext/pb_ds/[^\n]*\n", "", new, flags=re.M)
        new = re.sub(r"^using namespace __gnu_pbds;\n", "", new, flags=re.M)
        new = re.sub(r"^(?:template\s*<[^\n]*>\s*\n)?(?:typedef|using)\s[^\n]*\btree\s*<[^\n]*\n", "", new, flags=re.M)
        new = re.sub(r"^#define\s+gcd\(a, b\)[^\n]*\n", "", new, flags=re.M)  # std::gcd / std::lcm replace these
        new = re.sub(r"^#define\s+lcm\(a, b\)[^\n]*\n", "", new, flags=re.M)
    if rel.endswith("06-linked-list/cpp/05-insert-at-a-given-position-of-linkedlist.cpp"):
        # global `size` is ambiguous with std::size under `using namespace std`
        new = re.sub(r"\bsize\b(?!\s*\()", "listSize", new) if "listSize" not in new else new
    if rel.endswith("25-day-25-dynamic-programming/codestudio/2-longest-increasing-subsequence.cpp"):
        if not re.search(r"using\s+namespace\s+std", new):
            last = list(re.finditer(r"^#include[^\n]*\n", new, re.M))[-1]
            new = new[: last.end()] + "\nusing namespace std;\n" + new[last.end():]
    return new


def minimize_headers(text: str) -> str:
    """Replace the all-headers fallback block with the headers the file really uses."""
    block = include_block(ALL_HEADERS)
    if block not in text:
        return text
    wanted = needed_headers(strip_code(text.replace(block, "")))
    cand = text.replace(block, include_block(wanted))
    return cand if compiles(cand)[0] else text


def main() -> None:
    apply = "--apply" in sys.argv
    targets = set(LITERALS) | set(PRELUDES) | {CELEBRITY}
    targets |= {str(p.relative_to(ROOT)) for p in (ROOT / CF726).glob("*.cpp")}
    targets |= {
        DSA + "foundation/data-structures/06-linked-list/cpp/05-insert-at-a-given-position-of-linkedlist.cpp",
        DSA + "sheets/striver-sde-sheet/cpp/25-day-25-dynamic-programming/codestudio/2-longest-increasing-subsequence.cpp",
    }
    full_block = include_block(ALL_HEADERS)
    targets |= {str(p.relative_to(ROOT)) for p in (ROOT / "content").rglob("*.cpp") if full_block in p.read_text(encoding="utf-8", errors="replace")}

    changed = failing = 0
    for rel in sorted(targets):
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        new = minimize_headers(rewrite(rel, text))
        ok, err = compiles(new)
        if not ok:
            failing += 1
            line = next((ln for ln in err.splitlines() if "error" in ln), "")
            print(f"STILL FAILING {rel}\n      {re.sub(r'^.*?error: ', '', line)[:160]}")
        if new != text:
            changed += 1
            if apply:
                path.write_text(new, encoding="utf-8")
    print(f"Files reviewed: {len(targets)}; changed: {changed}; still failing: {failing}")


if __name__ == "__main__":
    main()

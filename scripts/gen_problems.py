#!/usr/bin/env python3
"""
Generate the standardized flagship problem folders under content/dsa/problems/.

Source of truth: scripts/problem_defs.py (one dict per problem: metadata, the
layered write-up, test cases and the core `solve` function in C++/Python/Java).
This script wraps each `solve` in a tiny stdin -> stdout driver so that every
solution is a complete program, then writes:

    content/dsa/problems/<slug>/
        meta.yaml      title, level (beginner|intermediate|experienced), topics, sheets, complexity
        problem.md     statement + three layers (intuition / optimal approach / going deeper)
        tests.json     {"io": ..., "tests": [{"input": ..., "expected": ...}]}
        solution.cpp   solution.py   Solution.java

`scripts/verify_all.py` builds and runs all three solutions against tests.json.

Usage: python scripts/gen_problems.py            # (re)generate everything
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "dsa" / "problems"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from problem_defs import PROBLEMS  # noqa: E402

LEVELS = {"beginner", "intermediate", "experienced"}
SHEETS = {"blind-75", "neetcode-150", "striver-sde", "babbar-450"}

# ------------------------------------------------------------------ C++

CPP_HELPERS = {
    "line": "static string readLine() {\n    string line;\n    getline(cin, line);\n    if (!line.empty() && line.back() == '\\r') line.pop_back();\n    return line;\n}\n",
    "ints": "static vector<int> readInts() {\n    istringstream in(readLine());\n    vector<int> v;\n    int x;\n    while (in >> x) v.push_back(x);\n    return v;\n}\n",
    "int": "static int readInt() { return stoi(readLine()); }\n",
    "strs": "static vector<string> readStrs() {\n    istringstream in(readLine());\n    vector<string> v;\n    string w;\n    while (in >> w) v.push_back(w);\n    return v;\n}\n",
    "lines": "static vector<string> readLines() {\n    int n = stoi(readLine());\n    vector<string> v(n);\n    for (auto &s : v) s = readLine();\n    return v;\n}\n",
    "matrix": "static vector<vector<int>> readMatrix() {\n    int n = stoi(readLine());\n    vector<vector<int>> m(n);\n    for (auto &row : m) {\n        istringstream in(readLine());\n        int x;\n        while (in >> x) row.push_back(x);\n    }\n    return m;\n}\n",
    "tree": (
        "struct TreeNode {\n    int val;\n    TreeNode *left = nullptr, *right = nullptr;\n    explicit TreeNode(int v) : val(v) {}\n};\n\n"
        "// Builds a tree from a level-order line such as \"3 9 20 null null 15 7\".\n"
        "static TreeNode *readTree() {\n    vector<string> t = readStrs();\n    if (t.empty() || t[0] == \"null\") return nullptr;\n"
        "    TreeNode *root = new TreeNode(stoi(t[0]));\n    queue<TreeNode *> q;\n    q.push(root);\n    size_t i = 1;\n"
        "    while (!q.empty() && i < t.size()) {\n        TreeNode *cur = q.front();\n        q.pop();\n"
        "        if (i < t.size() && t[i] != \"null\") q.push(cur->left = new TreeNode(stoi(t[i])));\n        i++;\n"
        "        if (i < t.size() && t[i] != \"null\") q.push(cur->right = new TreeNode(stoi(t[i])));\n        i++;\n    }\n    return root;\n}\n"
    ),
    "list": (
        "struct ListNode {\n    int val;\n    ListNode *next = nullptr;\n    explicit ListNode(int v) : val(v) {}\n};\n\n"
        "static ListNode *readList() {\n    ListNode dummy(0), *tail = &dummy;\n    for (int x : readInts()) tail = tail->next = new ListNode(x);\n    return dummy.next;\n}\n"
    ),
}
CPP_DEPS = {"ints": ["line"], "int": ["line"], "str": ["line"], "strs": ["line"], "lines": ["line"], "matrix": ["line"],
            "tree": ["line", "strs"], "list": ["line", "ints"]}
CPP_READ = {"ints": "readInts()", "int": "readInt()", "str": "readLine()", "strs": "readStrs()", "lines": "readLines()",
            "matrix": "readMatrix()", "tree": "readTree()", "list": "readList()"}
CPP_PRINT = {
    "int": '    cout << ans << "\\n";\n',
    "long": '    cout << ans << "\\n";\n',
    "bool": '    cout << (ans ? "true" : "false") << "\\n";\n',
    "str": '    cout << ans << "\\n";\n',
    "double": '    printf("%.1f\\n", ans);\n',
    "ints": '    for (size_t i = 0; i < ans.size(); i++) cout << (i ? " " : "") << ans[i];\n    cout << "\\n";\n',
    "strs": '    for (size_t i = 0; i < ans.size(); i++) cout << (i ? " " : "") << ans[i];\n    cout << "\\n";\n',
    "matrix": '    for (auto &row : ans) {\n        for (size_t i = 0; i < row.size(); i++) cout << (i ? " " : "") << row[i];\n        cout << "\\n";\n    }\n',
    "groups": '    for (auto &row : ans) {\n        for (size_t i = 0; i < row.size(); i++) cout << (i ? " " : "") << row[i];\n        cout << "\\n";\n    }\n',
    "list": '    for (ListNode *p = ans; p; p = p->next) cout << p->val << (p->next ? " " : "");\n    cout << "\\n";\n',
}
CPP_HEADERS = ["algorithm", "climits", "cstdio", "functional", "iostream", "numeric", "queue", "sstream", "stack", "string",
               "unordered_map", "unordered_set", "utility", "vector"]


def build_cpp(p: dict) -> str:
    need: list[str] = []
    for t in p["inputs"] + ([p["output"]] if p["output"] == "list" else []):
        for dep in CPP_DEPS.get(t, []) + [t]:
            if dep in CPP_HELPERS and dep not in need:
                need.append(dep)
    order = [k for k in CPP_HELPERS if k in need]
    reads = "".join(f"    auto a{i} = {CPP_READ[t]};\n" for i, t in enumerate(p["inputs"]))
    args = ", ".join(f"a{i}" for i in range(len(p["inputs"])))
    head = f"// {p['title']}\n// {p['url']}\n// Time: {p['time']}   Space: {p['space']}\n"
    includes = "".join(f"#include <{h}>\n" for h in CPP_HEADERS)
    helpers = "\n".join(CPP_HELPERS[k] for k in order)
    return (
        f"{head}{includes}using namespace std;\n\n"
        + (f"// ---- input helpers (driver only) ----\n{helpers}\n" if helpers else "")
        + f"// ---- solution ----\n{p['cpp'].strip()}\n\n"
        + f"int main() {{\n{reads}    auto ans = solve({args});\n{CPP_PRINT[p['output']]}    return 0;\n}}\n"
    )


# ------------------------------------------------------------------ Python

PY_HELPERS = {
    "tree": (
        "class TreeNode:\n    def __init__(self, val=0, left=None, right=None):\n        self.val = val\n        self.left = left\n        self.right = right\n\n\n"
        "def read_tree():\n    \"\"\"Build a tree from a level-order line such as '3 9 20 null null 15 7'.\"\"\"\n"
        "    tokens = sys.stdin.readline().split()\n    if not tokens or tokens[0] == \"null\":\n        return None\n"
        "    root = TreeNode(int(tokens[0]))\n    queue = deque([root])\n    i = 1\n    while queue and i < len(tokens):\n        cur = queue.popleft()\n"
        "        if i < len(tokens) and tokens[i] != \"null\":\n            cur.left = TreeNode(int(tokens[i]))\n            queue.append(cur.left)\n        i += 1\n"
        "        if i < len(tokens) and tokens[i] != \"null\":\n            cur.right = TreeNode(int(tokens[i]))\n            queue.append(cur.right)\n        i += 1\n    return root\n"
    ),
    "list": (
        "class ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next\n\n\n"
        "def read_list():\n    dummy = tail = ListNode()\n    for x in map(int, sys.stdin.readline().split()):\n        tail.next = ListNode(x)\n        tail = tail.next\n    return dummy.next\n"
    ),
}
PY_READ = {
    "ints": "list(map(int, sys.stdin.readline().split()))",
    "int": "int(sys.stdin.readline())",
    "str": "sys.stdin.readline().rstrip(\"\\r\\n\")",
    "strs": "sys.stdin.readline().split()",
    "lines": "[sys.stdin.readline().rstrip(\"\\r\\n\") for _ in range(int(sys.stdin.readline()))]",
    "matrix": "[list(map(int, sys.stdin.readline().split())) for _ in range(int(sys.stdin.readline()))]",
    "tree": "read_tree()",
    "list": "read_list()",
}
PY_PRINT = {
    "int": "    print(ans)\n",
    "long": "    print(ans)\n",
    "bool": "    print(\"true\" if ans else \"false\")\n",
    "str": "    print(ans)\n",
    "double": "    print(f\"{ans:.1f}\")\n",
    "ints": "    print(\" \".join(map(str, ans)))\n",
    "strs": "    print(\" \".join(ans))\n",
    "matrix": "    for row in ans:\n        print(\" \".join(map(str, row)))\n",
    "groups": "    for row in ans:\n        print(\" \".join(row))\n",
    "list": "    out = []\n    while ans:\n        out.append(str(ans.val))\n        ans = ans.next\n    print(\" \".join(out))\n",
}


def build_py(p: dict) -> str:
    kinds = [t for t in ("tree", "list") if t in p["inputs"] or t == p["output"]]
    head = f'"""{p["title"]}\n{p["url"]}\nTime: {p["time"]}   Space: {p["space"]}\n"""\n'
    imports = ["import sys"] + p.get("py_imports", [])
    if "tree" in kinds and "from collections import deque" not in imports:
        imports.append("from collections import deque")
    imports = sorted(set(imports), key=lambda s: (s.startswith("from"), s))
    helpers = "\n\n".join(PY_HELPERS[k].rstrip("\n") for k in kinds)
    reads = "".join(f"    a{i} = {PY_READ[t]}\n" for i, t in enumerate(p["inputs"]))
    args = ", ".join(f"a{i}" for i in range(len(p["inputs"])))
    return (
        head + "\n".join(imports) + "\n\n\n"
        + (helpers + "\n\n\n" if helpers else "")
        + p["py"].strip() + "\n\n\n"
        + f"def main():\n{reads}    ans = solve({args})\n{PY_PRINT[p['output']]}\n\nif __name__ == \"__main__\":\n    main()\n"
    )


# ------------------------------------------------------------------ Java

JAVA_HELPERS = {
    "ints": (
        "    static int[] readInts(BufferedReader br) throws IOException {\n        String line = br.readLine();\n"
        "        if (line == null || line.trim().isEmpty()) return new int[0];\n        String[] parts = line.trim().split(\"\\\\s+\");\n"
        "        int[] a = new int[parts.length];\n        for (int i = 0; i < parts.length; i++) a[i] = Integer.parseInt(parts[i]);\n        return a;\n    }\n"
    ),
    "strs": (
        "    static String[] readStrs(BufferedReader br) throws IOException {\n        String line = br.readLine();\n"
        "        if (line == null || line.trim().isEmpty()) return new String[0];\n        return line.trim().split(\"\\\\s+\");\n    }\n"
    ),
    "lines": (
        "    static String[] readLines(BufferedReader br) throws IOException {\n        int n = Integer.parseInt(br.readLine().trim());\n"
        "        String[] lines = new String[n];\n        for (int i = 0; i < n; i++) lines[i] = br.readLine();\n        return lines;\n    }\n"
    ),
    "matrix": (
        "    static int[][] readMatrix(BufferedReader br) throws IOException {\n        int n = Integer.parseInt(br.readLine().trim());\n"
        "        int[][] m = new int[n][];\n        for (int i = 0; i < n; i++) m[i] = readInts(br);\n        return m;\n    }\n"
    ),
    "tree": (
        "    static class TreeNode {\n        int val;\n        TreeNode left, right;\n\n        TreeNode(int val) { this.val = val; }\n    }\n\n"
        "    // Builds a tree from a level-order line such as \"3 9 20 null null 15 7\".\n"
        "    static TreeNode readTree(BufferedReader br) throws IOException {\n        String[] t = readStrs(br);\n"
        "        if (t.length == 0 || t[0].equals(\"null\")) return null;\n        TreeNode root = new TreeNode(Integer.parseInt(t[0]));\n"
        "        Deque<TreeNode> q = new ArrayDeque<>();\n        q.add(root);\n        int i = 1;\n        while (!q.isEmpty() && i < t.length) {\n"
        "            TreeNode cur = q.poll();\n            if (i < t.length && !t[i].equals(\"null\")) { cur.left = new TreeNode(Integer.parseInt(t[i])); q.add(cur.left); }\n"
        "            i++;\n            if (i < t.length && !t[i].equals(\"null\")) { cur.right = new TreeNode(Integer.parseInt(t[i])); q.add(cur.right); }\n"
        "            i++;\n        }\n        return root;\n    }\n"
    ),
    "list": (
        "    static class ListNode {\n        int val;\n        ListNode next;\n\n        ListNode(int val) { this.val = val; }\n    }\n\n"
        "    static ListNode readList(BufferedReader br) throws IOException {\n        ListNode dummy = new ListNode(0), tail = dummy;\n"
        "        for (int x : readInts(br)) { tail.next = new ListNode(x); tail = tail.next; }\n        return dummy.next;\n    }\n"
    ),
}
JAVA_DEPS = {"matrix": ["ints"], "tree": ["strs"], "list": ["ints"]}
JAVA_TYPE = {"ints": "int[]", "int": "int", "str": "String", "strs": "String[]", "lines": "String[]", "matrix": "int[][]",
             "tree": "TreeNode", "list": "ListNode"}
JAVA_READ = {"ints": "readInts(br)", "int": "Integer.parseInt(br.readLine().trim())", "str": "readStr(br)", "strs": "readStrs(br)",
             "lines": "readLines(br)", "matrix": "readMatrix(br)", "tree": "readTree(br)", "list": "readList(br)"}
JAVA_OUT_TYPE = {"int": "int", "long": "long", "bool": "boolean", "str": "String", "double": "double", "ints": "int[]",
                 "strs": "List<String>", "matrix": "int[][]", "groups": "List<List<String>>", "list": "ListNode"}
JAVA_PRINT = {
    "int": "        System.out.println(ans);\n",
    "long": "        System.out.println(ans);\n",
    "bool": "        System.out.println(ans ? \"true\" : \"false\");\n",
    "str": "        System.out.println(ans);\n",
    "double": "        System.out.println(String.format(\"%.1f\", ans));\n",
    "ints": "        StringBuilder sb = new StringBuilder();\n        for (int i = 0; i < ans.length; i++) sb.append(i > 0 ? \" \" : \"\").append(ans[i]);\n        System.out.println(sb);\n",
    "strs": "        System.out.println(String.join(\" \", ans));\n",
    "matrix": "        StringBuilder sb = new StringBuilder();\n        for (int[] row : ans) {\n            for (int i = 0; i < row.length; i++) sb.append(i > 0 ? \" \" : \"\").append(row[i]);\n            sb.append(\"\\n\");\n        }\n        System.out.print(sb);\n",
    "groups": "        StringBuilder sb = new StringBuilder();\n        for (List<String> row : ans) sb.append(String.join(\" \", row)).append(\"\\n\");\n        System.out.print(sb);\n",
    "list": "        StringBuilder sb = new StringBuilder();\n        for (ListNode p = ans; p != null; p = p.next) sb.append(p.val).append(p.next != null ? \" \" : \"\");\n        System.out.println(sb);\n",
}
JAVA_READ_STR = (
    "    static String readStr(BufferedReader br) throws IOException {\n        String line = br.readLine();\n        return line == null ? \"\" : line;\n    }\n"
)


def indent(code: str, n: int = 4) -> str:
    pad = " " * n
    return "\n".join(pad + ln if ln.strip() else "" for ln in code.strip("\n").split("\n"))


def build_java(p: dict) -> str:
    need: list[str] = []
    for t in p["inputs"] + ([p["output"]] if p["output"] == "list" else []):
        for dep in JAVA_DEPS.get(t, []) + [t]:
            if dep in JAVA_HELPERS and dep not in need:
                need.append(dep)
    helpers = "\n".join(JAVA_HELPERS[k] for k in JAVA_HELPERS if k in need)
    if "str" in p["inputs"]:
        helpers = JAVA_READ_STR + ("\n" + helpers if helpers else "")
    reads = "".join(f"        {JAVA_TYPE[t]} a{i} = {JAVA_READ[t]};\n" for i, t in enumerate(p["inputs"]))
    args = ", ".join(f"a{i}" for i in range(len(p["inputs"])))
    head = f"// {p['title']}\n// {p['url']}\n// Time: {p['time']}   Space: {p['space']}\n"
    return (
        f"{head}import java.io.BufferedReader;\nimport java.io.IOException;\nimport java.io.InputStreamReader;\nimport java.util.*;\n\n"
        "public class Solution {\n"
        + "    // ---- solution ----\n" + indent(p["java"]) + "\n\n"
        + ("    // ---- input helpers (driver only) ----\n" + helpers + "\n" if helpers else "")
        + "    public static void main(String[] args) throws IOException {\n"
        "        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));\n"
        f"{reads}        {JAVA_OUT_TYPE[p['output']]} ans = solve({args});\n{JAVA_PRINT[p['output']]}    }}\n}}\n"
    )


# ------------------------------------------------------------------ docs / metadata


def yaml_list(items: list[str]) -> str:
    return "[" + ", ".join(items) + "]"


def build_meta(p: dict) -> str:
    return (
        f"title: \"{p['title']}\"\nslug: {p['slug']}\nlevel: {p['level']}\n"
        f"topics: {yaml_list(p['topics'])}\nsheets: {yaml_list(p['sheets'])}\n"
        f"source: {p['url']}\ncomplexity:\n  time: \"{p['time']}\"\n  space: \"{p['space']}\"\n"
        f"solutions: [solution.cpp, solution.py, Solution.java]\n"
    )


def build_problem_md(p: dict) -> str:
    ex_in, ex_out = p["tests"][0]
    return (
        f"# {p['title']}\n\n"
        f"**Level:** {p['level']} · **Topics:** {', '.join(p['topics'])} · **Sheets:** {', '.join(p['sheets'])} · "
        f"[Original problem]({p['url']})\n\n"
        f"## Problem\n\n{p['statement'].strip()}\n\n"
        f"### Input / output format (used by `tests.json`)\n\n{p['io'].strip()}\n\n"
        f"Example input:\n\n```text\n{ex_in.rstrip()}\n```\n\nExample output:\n\n```text\n{ex_out.rstrip()}\n```\n\n"
        f"## Layer 1 - Intuition (beginner)\n\n{p['intuition'].strip()}\n\n"
        f"## Layer 2 - Optimal approach (intermediate)\n\n{p['approach'].strip()}\n\n"
        f"**Complexity:** time `{p['time']}`, space `{p['space']}`.\n\n"
        f"## Layer 3 - Going deeper (experienced)\n\n{p['deeper'].strip()}\n\n"
        "## Solutions\n\n[C++](solution.cpp) · [Python](solution.py) · [Java](Solution.java). "
        "All three are run against [`tests.json`](tests.json) by `scripts/verify_all.py`.\n"
    )


SHEET_SIZES = {"blind-75": 75, "neetcode-150": 150}

PATTERNS = [
    ("Hash map / hash set lookups", ["hash-map", "hash-set"], "Trade memory for time: remember what you have seen so each lookup is O(1)."),
    ("Two pointers", ["two-pointers"], "Two indices moving towards each other or in the same direction over a sorted array, a string or a linked list."),
    ("Sliding window", ["sliding-window"], "A contiguous range that grows on the right and shrinks on the left while an invariant holds."),
    ("Binary search", ["binary-search"], "Halve a sorted range or a monotonic answer space each step."),
    ("Prefix / suffix accumulation", ["prefix-sum"], "Precompute running aggregates so 'everything before / after i' is O(1)."),
    ("Sorting and intervals", ["sorting", "intervals", "bucket-sort"], "Sort first so related items become neighbours, then make one linear pass."),
    ("Stack", ["stack"], "Last-in first-out matching and 'nearest previous / next' questions."),
    ("Linked lists", ["linked-list"], "Pointer rewiring with a dummy head and prev / current / next."),
    ("Trees (DFS / BFS)", ["tree"], "Combine the answers of the children (post-order) or process level by level."),
    ("Graphs", ["graph", "topological-sort"], "Flood fill, BFS / DFS and topological ordering with cycle detection."),
    ("Dynamic programming", ["dynamic-programming"], "Define a state, write the recurrence, fill it in dependency order, then shrink the memory."),
    ("Greedy", ["greedy"], "A locally optimal choice that can be proven never to hurt the global answer."),
]


def write_sheet_index() -> None:
    lines = [
        "# Blind 75 & NeetCode 150",
        "",
        "Problems from the two most widely used interview sheets that have been standardized in",
        "[`content/dsa/problems/`](../../problems/README.md): each has a layered write-up, test cases and",
        "C++ / Python / Java solutions that are built and run by `scripts/verify_all.py`.",
        "",
        "This page is generated by `scripts/gen_problems.py`.",
        "",
    ]
    for sheet, size in SHEET_SIZES.items():
        done = [p for p in PROBLEMS if sheet in p["sheets"]]
        lines += [
            f"## {sheet} - {len(done)} of {size} standardized",
            "",
            "| # | Problem | Level | Topics |",
            "|---|---|---|---|",
        ]
        for i, p in enumerate(done, 1):
            lines.append(f"| {i} | [{p['title']}](../../problems/{p['slug']}/problem.md) | {p['level']} | {', '.join(p['topics'])} |")
        lines.append("")
    lines += [
        "The remaining problems of both sheets are not standardized yet. Unverified LeetCode solutions",
        "for many of them are in [`content/competitive-programming/leetcode/`](../../../competitive-programming/leetcode/README.md).",
        "",
    ]
    (ROOT / "content/dsa/sheets/blind-75-neetcode-150/README.md").write_text("\n".join(lines), encoding="utf-8")


def write_pattern_index() -> None:
    lines = [
        "# DSA Problem-Solving Patterns",
        "",
        "Most interview problems are variations of a small number of patterns. Each pattern below lists",
        "the standardized problems in [`content/dsa/problems/`](../problems/README.md) that use it; every",
        "linked solution is built and run against test cases by `scripts/verify_all.py`.",
        "",
        "This page is generated by `scripts/gen_problems.py`.",
        "",
    ]
    for title, topics, blurb in PATTERNS:
        probs = [p for p in PROBLEMS if set(topics) & set(p["topics"])]
        if not probs:
            continue
        lines += [f"## {title}", "", blurb, "", "| Problem | Level | Time | Space |", "|---|---|---|---|"]
        for p in probs:
            lines.append(f"| [{p['title']}](../problems/{p['slug']}/problem.md) | {p['level']} | `{p['time']}` | `{p['space']}` |")
        lines.append("")
    lines += [
        "Patterns with no standardized problem yet: monotonic stack / queue, fast and slow pointers,",
        "union-find, backtracking, tries, heaps and bit manipulation.",
        "",
    ]
    (ROOT / "content/dsa/patterns/README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    slugs = set()
    for p in PROBLEMS:
        assert p["slug"] not in slugs, f"duplicate slug {p['slug']}"
        slugs.add(p["slug"])
        assert p["level"] in LEVELS, p["slug"]
        assert set(p["sheets"]) <= SHEETS and p["sheets"], p["slug"]
        assert len(p["tests"]) >= 4, f"{p['slug']}: need at least 4 tests"
        d = OUT / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "meta.yaml").write_text(build_meta(p), encoding="utf-8")
        (d / "problem.md").write_text(build_problem_md(p), encoding="utf-8")
        tests = {"io": p["io"].strip(), "tests": [{"input": i, "expected": e} for i, e in p["tests"]]}
        (d / "tests.json").write_text(json.dumps(tests, indent=2) + "\n", encoding="utf-8")
        (d / "solution.cpp").write_text(build_cpp(p), encoding="utf-8")
        (d / "solution.py").write_text(build_py(p), encoding="utf-8")
        (d / "Solution.java").write_text(build_java(p), encoding="utf-8")

    levels = {lv: [p for p in PROBLEMS if p["level"] == lv] for lv in ("beginner", "intermediate", "experienced")}
    lines = [
        "# Flagship DSA Problems",
        "",
        "Each folder is one problem in a fixed layout: `meta.yaml` (level, topics, sheets), a layered",
        "`problem.md`, `tests.json`, and verified solutions in C++, Python and Java. Every solution is a",
        "complete program (stdin -> stdout) and is built and run against `tests.json` by",
        "`python scripts/verify_all.py --lang problems`.",
        "",
        f"**{len(PROBLEMS)} problems** so far, drawn from Blind 75, NeetCode 150, Striver SDE Sheet and Love Babbar 450.",
        "The folders are generated from `scripts/problem_defs.py` by `scripts/gen_problems.py`; edit the",
        "definitions, not the generated files.",
        "",
    ]
    for lv, title in (("beginner", "Beginner"), ("intermediate", "Intermediate"), ("experienced", "Experienced")):
        lines += [f"## {title}", "", "| Problem | Topics | Sheets | Time | Space |", "|---|---|---|---|---|"]
        for p in levels[lv]:
            lines.append(f"| [{p['title']}]({p['slug']}/problem.md) | {', '.join(p['topics'])} | {', '.join(p['sheets'])} | `{p['time']}` | `{p['space']}` |")
        lines.append("")
    (OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")
    write_sheet_index()
    write_pattern_index()
    print(f"Generated {len(PROBLEMS)} problem folders in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

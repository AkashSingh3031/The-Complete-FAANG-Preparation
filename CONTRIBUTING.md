# Contributing Guidelines

Thank you for helping improve this repository. Contributions of every size are welcome:
a verified solution, a fix to an explanation, a new case study, or a typo.

By participating you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## The one rule

**Nothing is merged unless the verification gate passes.** Run these three commands
before you open a pull request; CI runs the same ones on every PR.

```bash
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt   # once

.venv/bin/python scripts/verify_all.py        # compile / parse every source file, run every tested solution
.venv/bin/python scripts/check_links.py       # every internal Markdown link
.venv/bin/python scripts/validate_schemas.py  # meta.yaml, tests.json, Mermaid blocks
```

You also need `g++` (C++17), a JDK, Node.js and `sqlite3` on your PATH for `verify_all.py`.

## Where things go

### `Tree of Index`
```text
The-Complete-FAANG-Preparation/
├── content/
│   ├── behavioral-and-career/
│   ├── competitive-programming/
│   │   ├── atcoder/
│   │   ├── codechef/
│   │   ├── codeforces/
│   │   ├── coding-ninjas/
│   │   ├── geeksforgeeks/
│   │   ├── hackerearth/
│   │   ├── hackerrank/
│   │   ├── interviewbit/
│   │   ├── leetcode/
│   │   ├── legacy-archive/
│   │   ├── meta-facebook/
│   │   └── work-at-tech/
│   ├── cs-fundamentals/
│   │   ├── computer-networks/
│   │   ├── dbms-and-sql/
│   │   ├── mcqs/
│   │   ├── oops-and-concurrency/
│   │   └── operating-systems/
│   ├── dsa/
│   │   ├── foundation/
│   │   ├── patterns/
│   │   ├── problems/
│   │   └── sheets/
│   ├── projects/
│   │   ├── ai-ml/
│   │   ├── blockchain/
│   │   ├── iot-and-desktop/
│   │   ├── legacy-archive/
│   │   ├── mobile/
│   │   └── web/
│   ├── resources/
│   │   └── cheat-sheet-by-codewithharry/
│   └── system-design/
│       ├── ai-llm-system-design/
│       ├── hld-distributed-systems/
│       └── lld-machine-coding/
├── roadmaps/
│   ├── 01-beginner-foundation/
│   ├── 02-intermediate-sde/
│   └── 03-experienced-senior-ai/
├── assets/
│   └── images/
└── scripts/
```

| You are adding | Put it in | Requirements |
|---|---|---|
| A solution to a problem on a coding platform | `content/competitive-programming/<platform>/...` | Must compile standalone: standard headers only (no `<bits/stdc++.h>`), no variable-length arrays; Java public class name equals the file name |
| A standardized problem (write-up + tests + 3 languages) | `scripts/problem_defs.py`, then run `python scripts/gen_problems.py` | At least 4 test cases; C++, Python and Java solutions must all pass. Do not edit the generated files under `content/dsa/problems/` by hand |
| A data-structure or algorithm implementation | `content/dsa/foundation/...` | Include a `main` with a small example or assertions |
| CS-fundamentals notes | `content/cs-fundamentals/<subject>/` | Diagrams as Mermaid blocks, not images |
| An LLD design | `content/system-design/lld-machine-coding/<design>/` | `README.md` + code + `pytest` tests that pass |
| An HLD or AI system design case study | `content/system-design/...` | Label every scale number as an assumption; do not describe a design as a real company's architecture |
| A project | `content/projects/<web\|mobile\|ai-ml\|blockchain\|iot-and-desktop>/<project-name>/` | A `README.md` that says how to run it; no lockfiles for sample apps, no secrets, no build output |

## Naming rules

- Folders: lowercase letters, digits and hyphens only (`two-sum`, `01-array`). The only exceptions are folder names a toolchain requires, listed in `scripts/platform_dir_exceptions.txt`.
- Files: lowercase kebab-case with a normal extension (`binary-search.cpp`). Java files use the class name (`BinarySearch.java`).
- Links between files in this repository must be **relative** (`../sql/README.md`), never `https://github.com/.../blob/master/...`.

## Workflow

1. Fork the repository and clone your fork.
   ```bash
   git clone https://github.com/<your-github-username>/The-Complete-FAANG-Preparation.git
   cd The-Complete-FAANG-Preparation
   ```
2. Create a branch from `master`.
   ```bash
   git checkout -b <short-description-of-change> master
   ```
3. Make your change. If you move or rename a file, use `git mv` so history is preserved, and update every link to it.
4. Run the three verification commands above.
5. Commit with a message that says what changed and why, then push.
   ```bash
   git add <files>
   git commit -m "fix: correct off-by-one in binary search explanation"
   git push -u origin <short-description-of-change>
   ```
6. Open a pull request against **`master`** and fill in the template.

## What reviewers look for

- The change is correct and the checks pass.
- No placeholders, `TODO` stubs or copied problem statements under copyright.
- Explanations say *why* an approach works and state time and space complexity.
- Claims are checkable: no invented statistics, benchmarks or company facts.
- One topic per pull request.

## Adding yourself to the community page

After your first pull request is merged you may add yourself to [`COMMUNITY.md`](COMMUNITY.md) in a follow-up pull request.

## Questions

Ideas and questions go in [Discussions](https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/discussions); bugs go in [Issues](https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/issues).
New to Git? GitHub's guides on [forking a repository](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo) and [creating a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request) cover the basics.

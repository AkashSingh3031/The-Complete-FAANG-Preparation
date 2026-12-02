<h1 align="center">The Complete FAANG Preparation</h1>

<p align="center">
  A verified, multi-level interview-preparation curriculum: DSA, CS fundamentals, system design (LLD, HLD and AI/LLM), projects and behavioral rounds.
</p>

<p align="center">
  <a href="https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/actions/workflows/verify-code.yml"><img alt="verify-code" src="https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/actions/workflows/verify-code.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <a href="CONTRIBUTING.md"><img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg"></a>
</p>

<p align="center">
  <a href="https://prepverse.vercel.app/"><b>Web portal: prepverse.vercel.app</b></a>
  &nbsp;·&nbsp;
  <a href="https://prepverse.vercel.app/docs/getting-started/use-with-ai"><b>Use with AI / MCP</b></a>
  &nbsp;·&nbsp;
  <a href="#choose-your-level"><b>Pick a roadmap</b></a>
</p>

**Start in one step.** Read everything in the browser at [prepverse.vercel.app](https://prepverse.vercel.app/), or connect the hosted MCP server to your AI assistant with nothing to install or clone:

```bash
claude mcp add --transport http prepverse https://prepverse.vercel.app/mcp
```

Any MCP client that supports remote (Streamable HTTP) servers can use the same URL. More options, including the Agent Skills and the local server that runs your code, are under [Use it with an AI assistant](#use-it-with-an-ai-assistant).

<p align="center">
  <img src="assets/images/faangm.gif" alt="FAANG / MAANG" width="560">
</p>

---

## Choose your level

| | Beginner / Foundation | Intermediate / Job-ready | Experienced / Senior / AI Eng |
|---|---|---|---|
| **Who** | Students, first-time coders, 0-1 YOE | SDE-1 / SDE-2, 1-3 YOE | SDE-3 / Staff / AI-ML, 3-8+ YOE |
| **Goal** | Write correct code, understand complexity, finish core DSA | Clear coding + LLD + CS-fundamentals rounds | Lead HLD, AI/LLM design and leadership rounds |
| **Start here** | [Beginner roadmap](roadmaps/01-beginner-foundation/README.md) | [Intermediate roadmap](roadmaps/02-intermediate-sde/README.md) | [Experienced roadmap](roadmaps/03-experienced-senior-ai/README.md) |

```mermaid
flowchart LR
    B["Beginner<br/>language basics, complexity,<br/>recursion, core DSA, Git"] --> I["Intermediate<br/>patterns, sheets, CS fundamentals,<br/>LLD machine coding, projects"]
    I --> E["Experienced<br/>HLD and distributed systems,<br/>AI / LLM system design, leadership"]
```

Not sure where you fit? Open the beginner roadmap and try its self-check; each roadmap ends with exit criteria that tell you when to move on.

## At a glance

| | |
|---|---|
| Source files compiled or parsed on every pull request | 1,700+ across C / C++, Python, Java, JavaScript and TypeScript |
| Solutions executed against test cases | 93 (31 problems x 3 languages) plus 114 LLD unit tests and 14 SQL queries |
| System design | 5 LLD designs, 10 HLD case studies, 5 AI / LLM design guides |
| Diagrams | 80+ Mermaid diagrams, rendered by GitHub |
| Broken internal links | 0 (checked in CI) |

## How to use this repository

1. **Pick a roadmap** from the table above and follow it in order. Each one is a week-by-week plan that links into the modules below.
2. **Attempt before you read.** Every flagship problem and LLD design states the requirements first; solve it yourself, then compare.
3. **Run the code.** Solutions read standard input and print the answer, and LLD designs ship with unit tests, so you can check your own version the same way the repository does.
4. **Revise on a schedule.** Re-solve a problem two days and two weeks after the first attempt; the roadmaps build this in.

| If you have | Do this |
|---|---|
| 2 weeks before an interview | 2 timed problems a day from the [pattern index](content/dsa/patterns/README.md), the Top 25 questions of each CS subject, and 8 stories from the [behavioral guide](content/behavioral-and-career/README.md) |
| 2-3 months | The full [intermediate roadmap](roadmaps/02-intermediate-sde/README.md) |
| A senior or staff loop | The [experienced roadmap](roadmaps/03-experienced-senior-ai/README.md): one HLD case study every two days, then the AI / LLM track |

## Module index

| Module | What is inside | Level |
|---|---|---|
| [DSA foundation](content/dsa/foundation/data-structures/README.md) | Data structures and algorithms by topic in C++, Java, Python and more; [searching](content/dsa/foundation/algorithms/01-searching-algorithms/searching-algorithms-explanations.md) and [sorting](content/dsa/foundation/algorithms/02-sorting-algorithms/sorting-algorithms-explanations.md) explained | Beginner |
| [Flagship problems](content/dsa/problems/README.md) | Standardized problems with a layered write-up, `tests.json` and C++ / Python / Java solutions that are run against tests | All |
| [Patterns](content/dsa/patterns/README.md) | Problems grouped by technique (two pointers, sliding window, binary search, DP, graphs) | Intermediate |
| [Sheets](content/dsa/sheets/blind-75-neetcode-150/README.md) | Blind 75 and NeetCode 150 progress, [Striver SDE sheet](content/dsa/sheets/striver-sde-sheet/README.md), [Love Babbar 450](content/dsa/sheets/love-babbar-450/README.md) | Intermediate |
| [Competitive programming](content/competitive-programming/README.md) | LeetCode, Codeforces, CodeChef, HackerRank, HackerEarth, InterviewBit, GeeksforGeeks, AtCoder solutions | All |
| [Operating systems](content/cs-fundamentals/operating-systems/README.md) · [DBMS and SQL](content/cs-fundamentals/dbms-and-sql/README.md) · [Networks](content/cs-fundamentals/computer-networks/README.md) · [OOP and concurrency](content/cs-fundamentals/oops-and-concurrency/README.md) | Notes with diagrams, comparison tables and a Top 25 question set per subject; a [runnable SQL practice set](content/cs-fundamentals/dbms-and-sql/sql/practice/README.md) | Intermediate |
| [LLD and machine coding](content/system-design/lld-machine-coding/README.md) | Parking lot, Splitwise, LRU cache, rate limiter, elevator, each with code and unit tests | Intermediate |
| [HLD and distributed systems](content/system-design/hld-distributed-systems/README.md) | Trade-off matrices and ten diagrammed case studies | Experienced |
| [AI / LLM system design](content/system-design/ai-llm-system-design/README.md) | Production RAG, hybrid search, LLM serving, agentic sandboxes, evals and guardrails | Experienced |
| [Projects](roadmaps/02-intermediate-sde/project-blueprints.md) | Blueprints plus source for [web](content/projects/web), [mobile](content/projects/mobile), [AI/ML](content/projects/ai-ml), [blockchain](content/projects/blockchain) and [desktop/IoT](content/projects/iot-and-desktop) projects | All |
| [Behavioral and career](content/behavioral-and-career/README.md) | STAR and CARL story bank by level, Amazon Leadership Principles, resume and negotiation guides | All |
| [Resources](content/resources/README.md) | Books, engineering blogs and tools, organized by level | All |

## Quickstart

```bash
git clone https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation.git
cd The-Complete-FAANG-Preparation

# optional: tooling used by the verification scripts
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt

# solve a problem the way the repository tests it
cat content/dsa/problems/two-sum/problem.md
echo "2 7 11 15
9" | python3 content/dsa/problems/two-sum/solution.py      # prints: 0 1
```

Every flagship problem folder has the same layout, so once you have run one you can run them all:

```text
content/dsa/problems/<slug>/
    meta.yaml       level, topics, sheets, complexity
    problem.md      statement + beginner / intermediate / experienced layers
    tests.json      input and expected output for every test case
    solution.cpp    solution.py    Solution.java
```

## Use it with an AI assistant

Seven [Agent Skills](skills) and an [MCP server](mcp-server/README.md) turn this repository into a coach inside Claude Code, Cursor, VS Code or Codex.

```bash
# install all seven skills (or one with --skill dsa-pattern-coach)
npx skills add AkashSingh3031/The-Complete-FAANG-Preparation

# hosted MCP server: nothing to install (read-only; it cannot run your code or SQL)
claude mcp add --transport http prepverse https://prepverse.vercel.app/mcp

# local MCP server, from a clone (see mcp-server/README.md for the build steps and other clients)
claude mcp add faang-prep -- node /absolute/path/to/mcp-server/build/src/index.js
```

| Skill | Use it to |
|---|---|
| [`dsa-pattern-coach`](skills/dsa-pattern-coach/SKILL.md) | Practise a problem with hints instead of answers; runs your code against the tests |
| [`project-builder-coach`](skills/project-builder-coach/SKILL.md) | Build a web, mobile, AI/ML, blockchain or IoT/desktop project milestone by milestone |
| [`system-design-architect`](skills/system-design-architect/SKILL.md) | Take a timed 45-minute LLD, HLD or AI/LLM design interview with scored feedback |
| [`cs-fundamentals-tutor`](skills/cs-fundamentals-tutor/SKILL.md) | Be quizzed on OS, DBMS, networks and OOP |
| [`sql-query-trainer`](skills/sql-query-trainer/SKILL.md) | Write SQL that is executed and graded |
| [`behavioral-star-coach`](skills/behavioral-star-coach/SKILL.md) | Audit behavioral stories against STAR / CARL |
| [`study-plan-generator`](skills/study-plan-generator/SKILL.md) | Get a 2-week to 6-month plan for your level |

The local MCP server adds tools (`search_problems`, `evaluate_solution`, `run_sql_drill`, `generate_study_plan`, spaced-repetition tracking and more) and serves the same skills over MCP. The hosted server at `https://prepverse.vercel.app/mcp` offers the read-only tools (search, problem bundles with tests and solutions, project blueprints, study plans, SQL drill checking, skills) without code execution or progress tracking. It is not on npm yet, so `npx @prepverse/faang-mcp` works only after it is published; `npx skills add` needs these folders on the default branch.

## Verification

Nothing in this repository is claimed to work without a check behind it.

```bash
python3 scripts/verify_all.py        # compile / parse every source file, run every tested solution
python3 scripts/check_links.py       # every internal Markdown link, case-exact
python3 scripts/validate_schemas.py  # meta.yaml, tests.json and diagram blocks
python3 scripts/validate_skills.py   # Agent Skills format and structure
(cd mcp-server && npm test)           # MCP server: tools, SQL drills, code evaluation, skills endpoints
```

| What | How it is checked |
|---|---|
| Flagship problems, LLD designs, SQL practice set | Built and **executed against tests** |
| All other C / C++, Java, Python, JavaScript, TypeScript | Compiled or parsed (C++ with `-std=c++17`, standard headers only, no VLAs) |
| Android sources, HackerRank MySQL answers | Skipped, with the reason recorded in [`scripts/verify_skips.json`](scripts/verify_skips.json) |

The same three commands run on every pull request ([workflow](.github/workflows/verify-code.yml)). What was fixed, what was verified and what is still open is logged in [`AUDIT_REPORT.md`](AUDIT_REPORT.md); old file paths are mapped in [`MIGRATION_MAP.md`](MIGRATION_MAP.md).

## Repository layout

```text
roadmaps/      three level-based study plans (start here)
content/
  dsa/                      foundation, patterns, problems, sheets
  competitive-programming/  solutions by platform
  cs-fundamentals/          OS, DBMS and SQL, networks, OOP and concurrency
  system-design/            LLD machine coding, HLD, AI / LLM system design
  projects/                 web, mobile, AI/ML, blockchain, IoT and desktop
  behavioral-and-career/    story bank, leadership principles, resume, negotiation
  resources/                books, blogs, tools
scripts/       verification, link checking, catalog and migration tooling
assets/        images
```

A machine-readable index of every content file is generated into `catalog.json` by `python3 scripts/build_catalog.py --md` (summary in [`CATALOG.md`](CATALOG.md)).

## Contributing

Contributions are welcome: new verified solutions, fixes, and better explanations.

1. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
2. Branch from `master`, keep folder names lowercase with hyphens, and put files in the matching module above.
3. Run the three verification commands; a pull request that fails them cannot be merged.

Questions and ideas go in [Discussions](https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/discussions); bugs go in [Issues](https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/issues).

## Community

This repository exists because of its contributors. The maintainer, the full contributor list and messages from learners who got placed are on the [Community page](COMMUNITY.md).

## License

Released under the [MIT License](LICENSE).

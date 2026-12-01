# @prepverse/faang-mcp

An MCP server for [The Complete FAANG Preparation](../README.md). It gives an AI assistant
verified practice data and tools that run locally: search problems, evaluate a solution
against real test cases, grade SQL, coach a project build, generate a study plan and track
spaced-repetition reviews. It also serves the repository's seven Agent Skills over MCP.

Requires **Node.js 22.13 or later** (it uses the built-in `node:sqlite`; no native modules).

## Run it

The package is **not published to npm yet**. Until it is, run it from a clone:

```bash
git clone https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation.git
cd The-Complete-FAANG-Preparation
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/export_prepverse_api.py     # writes dist/api/*.json
cd mcp-server && npm ci && npm run build             # bundles data/ and compiles to build/
```

Then point your MCP client at `node /absolute/path/to/mcp-server/build/src/index.js`.
After the package is published, the same server is `npx -y @prepverse/faang-mcp`.

### Client configuration

Claude Code:

```bash
claude mcp add faang-prep -- node /absolute/path/to/mcp-server/build/src/index.js
```

Cursor (`.cursor/mcp.json`), VS Code (`.vscode/mcp.json`, under `"servers"`) and other
clients that use the common JSON shape:

```json
{
  "mcpServers": {
    "faang-prep": {
      "command": "node",
      "args": ["/absolute/path/to/mcp-server/build/src/index.js"]
    }
  }
}
```

Codex (`~/.codex/config.toml`):

```toml
[mcp_servers.faang-prep]
command = "node"
args = ["/absolute/path/to/mcp-server/build/src/index.js"]
```

Once published, replace `command` / `args` with `"npx"` and `["-y", "@prepverse/faang-mcp"]`.

## Tools

| Tool | What it does |
|---|---|
| `search_problems` | Filter the verified problems by free text (SQLite FTS5), `topic`, `pattern`, `difficulty`, `level`, `sheet` or `company` |
| `get_problem_bundle` | Prompt, I/O format, example and graded hints; C++ / Python / Java solutions and complexity only with `include_solutions: true` |
| `evaluate_solution` | Compiles and runs submitted code against the problem's `tests.json` with a per-test timeout |
| `run_sql_drill` | Runs one SQL statement on a fresh in-memory SQLite database and compares the result set with the drill's expected rows |
| `search_projects`, `get_project_blueprint` | Blueprints for web, mobile, AI/ML, blockchain and IoT/desktop: scope, milestones, verification, interview questions |
| `audit_project_readme` | Scores README text out of 100 against the portfolio rubric |
| `generate_study_plan` | Deterministic 2-week, 4-week, 12-week or 6-month plan for a level |
| `track_progress`, `get_due_reviews` | SM-2 spaced repetition stored in `~/.faang-prep/progress.db` |

## Resources and prompts

- Resources: `prepverse://catalog`, `prepverse://projects`, `prepverse://roadmap`, `prepverse://stats`, and `prepverse://sheets/{id}` (`blind-75`, `neetcode-150`, `striver-sde`, `babbar-450`).
- Prompts: `daily-challenge`, `mock-system-design`, `star-audit`, `build-project`.

## Skills over MCP

The server declares `capabilities.extensions["io.modelcontextprotocol/skills"]` and implements:

- `skills/list` and `skills/get`: each skill's `SKILL.md` URI, its frontmatter, and a manifest of every file with a `sha256:` digest and byte size.
- `resources/read` for `skill://<name>/SKILL.md` and every supporting file (`skill://<name>/references/...`, `assets/...`, `scripts/...`).

The optional `resources/directory/read` method is not implemented (`directoryRead` is not declared).
The extension is new and host support varies; hosts without it can still read the same
files as ordinary resources.

## Things to know

- **`evaluate_solution` is not a security sandbox.** Code runs in a child process with a temp
  working directory, a minimal environment, a timeout and an output cap, but with your user's
  privileges. Run only code you trust. Python needs `python3`, C++ needs `g++`, Java needs a JDK;
  a missing toolchain is reported as `toolchain_missing`.
- **No company tags.** The repository has no verified company data, so the `company` filter
  returns nothing and says why.
- **Coverage is what the repository has verified:** 31 problems, 14 SQL drills, 8 project blueprints.
- `run_sql_drill` rejects `ATTACH`, `DETACH`, `PRAGMA`, `VACUUM`, `load_extension` and multiple statements.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `FAANG_PREP_HOME` | `~/.faang-prep` | Folder for `progress.db` |
| `FAANG_MCP_DATA` | the package's `data/` | Alternative data bundle |
| `FAANG_MCP_PYTHON` | `python3` | Interpreter used by `evaluate_solution` |
| `CXX` | `g++` | C++ compiler used by `evaluate_solution` |

## Develop and test

```bash
npm test     # bundles data, compiles, runs the integration tests over an in-memory transport and stdio
```

The tests call every tool, check all SQL reference queries against their drills, run real
Python / C++ / Java submissions (skipped if a toolchain is absent), verify every skill file
against its digest and size, and launch the built binary over stdio.

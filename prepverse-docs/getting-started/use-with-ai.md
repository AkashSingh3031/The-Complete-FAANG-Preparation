---
id: use-with-ai
title: "Use with AI / MCP"
sidebar_label: "Use with AI / MCP"
description: "Connect Claude and other AI assistants to PrepVerse over MCP, and install the interview-coaching Agent Skills."
---

PrepVerse content is available to AI assistants in two ways: a hosted **MCP server** that any [Model Context Protocol](https://modelcontextprotocol.io) client can connect to, and installable **Agent Skills** that teach an assistant how to coach you.

:::tip
Prefer clicking to reading? The [AI & Skills Hub](/ai-hub) has copy-ready setup for each client, the skills, and a playground that calls the live server from your browser.
:::

## Connect the MCP server

The server is hosted, read-only and needs no account or API key.

```text
https://prepverse.vercel.app/mcp
```

### Claude Code

```bash
claude mcp add --scope user --transport http prepverse https://prepverse.vercel.app/mcp
```

### Other MCP clients

Add a remote (Streamable HTTP) server with the URL above. For clients configured with JSON:

```json
{
  "mcpServers": {
    "prepverse": {
      "type": "http",
      "url": "https://prepverse.vercel.app/mcp"
    }
  }
}
```

`https://prepverse.vercel.app/api/mcp` is the same endpoint. Opening `/mcp` in a browser shows the hub page; MCP clients are not affected because they send `POST` requests.

### What you can ask for

| Tool | What it does |
|------|--------------|
| `search_problems` | Find verified DSA problems by text, topic, difficulty, level or sheet (Blind 75, NeetCode 150, Striver SDE, Love Babbar 450) |
| `get_problem_bundle` | A problem with graded hints; test cases and C++, Python and Java solutions on request |
| `search_projects`, `get_project_blueprint` | Portfolio project blueprints with scope, milestones and interview questions |
| `audit_project_readme` | Score a README against the portfolio rubric |
| `generate_study_plan` | A week-by-week plan for your level and time frame |
| `get_sql_drill`, `check_sql_drill_rows` | SQL practice drills on a sample company database |
| `search_content` | Search problems, projects, SQL drills, notes and skills together |
| `list_skills`, `read_skill_file` | Read the coaching skills from clients without skill support |

Try prompts such as:

- "Give me a medium sliding-window problem and coach me with hints, not the answer."
- "Build me a 12-week intermediate study plan."
- "Audit this README for my portfolio."

:::note
The hosted server cannot run your code or SQL, and it stores nothing about you. It returns the test cases and seed data so you can run things on your own machine.
:::

## Install the Agent Skills

Skills are coaching instructions for DSA patterns, SQL, CS fundamentals, system design, behavioral interviews, project building and study planning. Install them into a skills-compatible agent with:

```bash
npx skills add AkashSingh3031/The-Complete-FAANG-Preparation
```

The repository is about 500 MB and the CLI stops cloning after 5 minutes by default. On a slow connection, raise the limit with `SKILLS_CLONE_TIMEOUT_MS=600000`, or clone the repository yourself and pass the local folder to `skills add`.

The same skills are served by the MCP server at `skill://<name>/SKILL.md`, so a connected client can read them without installing anything.

## Raw data

The catalog behind the server is also published as plain JSON:

- [`/api/catalog.json`](pathname:///api/catalog.json): problems, sheets, patterns, CS notes, system design and SQL drills
- [`/api/projects.json`](pathname:///api/projects.json): project blueprints
- [`/api/roadmap.json`](pathname:///api/roadmap.json): beginner, intermediate and experienced milestones
- [`/api/stats.json`](pathname:///api/stats.json): counts

Source: [The-Complete-FAANG-Preparation](https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation) on GitHub.

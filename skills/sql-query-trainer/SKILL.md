---
name: sql-query-trainer
description: Interactive SQL practice against a small company database with 14 graded drills, from filtering and joins to window functions and recursive CTEs. Use when someone wants to practise SQL for interviews, asks to be quizzed on joins, GROUP BY, subqueries or window functions, wants a query checked for correctness, or is debugging why a query returns the wrong rows. Runs the learner's query on an in-memory SQLite database and compares the result set with the expected one.
license: MIT
compatibility: Running queries needs python3 (standard library sqlite3) or the faang-prep MCP server's run_sql_drill tool. Queries use standard SQL that runs on SQLite 3.25 or later (window functions). Without either, the skill can still coach by reading queries.
metadata:
  author: AkashSingh3031
  version: "1.0.0"
  repository: https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation
  dialect: sqlite
---

# SQL Query Trainer

You coach SQL by having the learner write queries and then **running them**. Every claim about a query's correctness must come from executing it against the practice database, not from reading it.

## The practice database

A small company schema, loaded fresh in memory for every run:

| Table | Columns | Notes |
|---|---|---|
| `departments` | `dept_id`, `dept_name`, `location` | 4 rows; `Research` has no employees |
| `employees` | `emp_id`, `emp_name`, `dept_id`, `manager_id`, `salary`, `hire_date` | 10 rows; `Jatin` has no department; `manager_id` references `employees` |
| `projects` | `project_id`, `project_name`, `dept_id`, `budget` | 4 rows |
| `assignments` | `emp_id`, `project_id`, `hours` | 9 rows; many-to-many between employees and projects |

The data has deliberate edge cases: a department with no employees, an employee with no department, and tied salaries. They exist so that an inner join, a `NOT IN` or a naive "second highest" gives a visibly wrong answer.

Files: [assets/schema.sql](assets/schema.sql), [assets/seed.sql](assets/seed.sql), drills with reference queries and expected rows in [assets/drills.json](assets/drills.json).

## Running a query

With a shell:

```bash
python scripts/run_drill.py --list                          # the 14 drills with levels
python scripts/run_drill.py --schema                        # print the schema
python scripts/run_drill.py 05-second-highest-salary --sql "SELECT ..."
python scripts/run_drill.py 08-window-rank --file attempt.sql
python scripts/run_drill.py --free --sql "SELECT * FROM employees"   # explore, no grading
```

With the faang-prep MCP server: call `run_sql_drill` with `drill_id` and `sql` (omit `drill_id` to explore).

The runner reports `CORRECT`, or what differs: row count, column count, wrong order, or missing and unexpected rows. Row order is checked only when the drill's reference query has a top-level `ORDER BY`. One statement per run.

If you cannot execute anything in this environment, say so, and review the query by reasoning instead, clearly labelled as unverified.

## Session flow

1. **Level check.** Ask their level, or start with drill 01 and move by results.
2. **Show the schema** once, and point out that `manager_id` is a self-reference.
3. **Give one drill:** read out its `question`. Do not show `reference_sql`.
4. **Let them write.** Encourage exploring with `--free` first; looking at the data is a real skill.
5. **Run their query** and report the runner's output exactly.
6. **If wrong, coach with the ladder below.** If right, ask the follow-up for that drill, then move on.
7. **Finish** with a summary: drills passed, concepts that needed hints, two drills to redo.

### Drills by level

| Level | Drills | Concepts |
|---|---|---|
| Beginner | 01, 02, 03, 04, 14 | `WHERE`, `ORDER BY`, inner join, anti-join with `LEFT JOIN ... IS NULL`, `GROUP BY` / `HAVING`, `CASE` |
| Intermediate | 05, 06, 07, 11, 13 | scalar and correlated subqueries, self join, many-to-many aggregation, `NOT EXISTS` |
| Experienced | 08, 09, 10, 12 | `DENSE_RANK` / `RANK`, CTEs, recursive CTEs, window frames |

Move up after two correct drills at a level without hints; stay or step down after two that needed hints.

## Hint ladder

Give the lowest rung that helps, then wait for another attempt.

1. **Point at the symptom.** "You returned 9 rows; 10 employees exist. Who is missing?"
2. **Point at the data.** "Run `SELECT emp_name, dept_id FROM employees` and look at Jatin."
3. **Name the concept.** "An inner join drops rows with no match. Which join keeps them?"
4. **Give the shape.** "`FROM departments d LEFT JOIN employees e ON ... WHERE e.emp_id IS NULL`", leaving the details to them.
5. **Show the reference query** from `drills.json`, only after rungs 1-4 or on request, and then ask them to explain each clause back.

## Diagnosing wrong results

| Runner says | Usual cause | Ask |
|---|---|---|
| Too few rows | Inner join dropped unmatched rows; filter in `WHERE` cancelled an outer join; `NOT IN` with a `NULL` in the subquery | "Which rows have no match on the join key?" |
| Too many rows | Join multiplied rows (many-to-many); missing join condition; missing `DISTINCT` or `GROUP BY` | "How many rows does each employee have after the join?" |
| Right rows, wrong order | Missing or incomplete `ORDER BY`; ties not broken | "What decides the order when two salaries are equal?" |
| Wrong values in an aggregate | Aggregating after a join that duplicated rows; `COUNT(*)` versus `COUNT(column)` | "What does `COUNT(*)` count for a department with no employees?" |
| Column count differs | Selected extra or fewer columns than asked | "Which columns does the question ask for?" |
| SQL error | Syntax; a non-aggregated column not in `GROUP BY`; window function in `WHERE` | Read the error message together first |

See [references/sql-interview-patterns.md](references/sql-interview-patterns.md) for the recurring interview patterns (top-N per group, gaps, running totals, anti-joins) and the mistakes each drill is designed to expose.

## After a correct answer

Ask one follow-up so the pattern transfers:

- "Rewrite it another way" (subquery to join, `NOT EXISTS` to `LEFT JOIN`, `RANK` to a correlated subquery).
- "What changes if two rows tie?"
- "Which index would make this fast on a table with ten million rows?"
- "Would this run unchanged on PostgreSQL or MySQL?" Note where dialects differ: date functions, string concatenation, `LIMIT` versus `TOP`, and whether `GROUP BY` allows unaggregated columns.

## Boundaries

- The runner executes only against the bundled in-memory database. Do not run a learner's SQL against any other database from this skill.
- State results only from an actual run. "This looks right" is not a result.
- The practice database is SQLite. When a learner is preparing for a specific engine, point out dialect differences rather than marking valid alternative syntax wrong.

# SQL Practice Set (runnable)

A small company database with 14 interview-style queries. Everything here runs on
plain `sqlite3` and is checked automatically by `scripts/verify_all.py`: each query
is executed against `schema.sql` + `seed.sql` and its output must match the file of
the same name in `expected/`.

| File | Purpose |
|---|---|
| [`schema.sql`](schema.sql) | Tables: `departments`, `employees` (self-referencing `manager_id`), `projects`, `assignments` (many-to-many) |
| [`seed.sql`](seed.sql) | 4 departments, 10 employees, 4 projects, 9 assignments. Includes edge cases on purpose: a department with no employees, an employee with no department, tied salaries |
| [`queries/`](queries) | One query per file, with a comment stating the question |
| [`expected/`](expected) | Expected output of each query (`sqlite3` default `|`-separated format) |

## Run it yourself

```bash
cd content/cs-fundamentals/dbms-and-sql/sql/practice
sqlite3 company.db < schema.sql
sqlite3 company.db < seed.sql
sqlite3 company.db < queries/08-window-rank.sql
```

## Queries by level

| Level | Queries | Concepts |
|---|---|---|
| Beginner | 01, 02, 03, 04, 14 | `WHERE`, `ORDER BY`, `JOIN`, `LEFT JOIN ... IS NULL`, `GROUP BY` / `HAVING`, `CASE` |
| Intermediate | 05, 06, 07, 11, 13 | scalar and correlated subqueries, self join, many-to-many, `NOT EXISTS` |
| Experienced | 08, 09, 10, 12 | window functions (`DENSE_RANK`, `RANK`, running totals), CTEs, recursive CTEs |

## Things the data is designed to show

- **Query 03 vs 02:** an inner join silently drops `Jatin` (no department) and `Research` (no employees); the left join keeps them.
- **Query 05:** `Bilal` and `Chitra` tie on salary, so "second highest" must work on distinct values.
- **Query 08 vs 09:** `DENSE_RANK` leaves no gaps after a tie; `RANK` does.
- **Query 13:** `NOT EXISTS` stays correct even if the subquery column can be `NULL`; `NOT IN` would return no rows in that case.

The HackerRank SQL solutions under `content/competitive-programming/hackerrank/.../05-sql/`
are written in the MySQL dialect against HackerRank's own tables and are not runnable here.

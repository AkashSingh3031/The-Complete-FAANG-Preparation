# SQL interview patterns

Each pattern below maps to at least one drill. "The trap" is the mistake the seed data is built to expose.

| Pattern | Shape | Drill | The trap |
|---|---|---|---|
| Filter and sort | `WHERE ... ORDER BY a DESC, b` | 01 | Forgetting the tie-breaker, so the order is not deterministic |
| Inner join | `FROM a JOIN b ON ...` | 02 | Not noticing that unmatched rows (Jatin, Research) disappear |
| Anti-join | `LEFT JOIN ... WHERE b.key IS NULL` or `NOT EXISTS` | 03, 13 | `NOT IN (subquery)` returns nothing if the subquery yields a `NULL` |
| Group and filter groups | `GROUP BY ... HAVING` | 04 | Putting an aggregate condition in `WHERE` |
| N-th highest | `MAX` below the max, or `DENSE_RANK` | 05 | Ties: `LIMIT 1 OFFSET 1` returns the tied top value, not the second distinct one |
| Self join | `FROM employees e JOIN employees m ON m.emp_id = e.manager_id` | 06 | Joining the wrong direction; losing the row with no manager |
| Correlated subquery | `WHERE x > (SELECT AVG(x) FROM t WHERE t.g = outer.g)` | 07 | Comparing with the global average instead of the group's |
| Rank within a group | `DENSE_RANK() OVER (PARTITION BY g ORDER BY x DESC)` | 08 | `RANK` leaves gaps after ties; `ROW_NUMBER` breaks ties arbitrarily |
| Top-N per group | Rank in a CTE, filter `rnk <= N` outside | 09 | Filtering on a window function in the same `SELECT` (not allowed) |
| Hierarchy | `WITH RECURSIVE` anchor `UNION ALL` recursive step | 10 | No termination; joining child to parent the wrong way round |
| Many-to-many aggregation | Join through the link table, then `GROUP BY` | 11 | Double counting when a second one-to-many join is added |
| Running total | `SUM(x) OVER (ORDER BY d ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` | 12 | The default frame is `RANGE`, which groups ties together |
| Conditional buckets | `CASE WHEN ... END` then `GROUP BY` | 14 | Overlapping conditions; order of `WHEN` branches matters |

## Logical order of evaluation

Most "why is this an error" questions come from this order, which differs from the order the clauses are written in:

1. `FROM` and `JOIN`
2. `WHERE`
3. `GROUP BY`
4. `HAVING`
5. window functions
6. `SELECT`
7. `DISTINCT`
8. `ORDER BY`
9. `LIMIT` / `OFFSET`

Consequences: a column alias from `SELECT` is not visible in `WHERE`; an aggregate cannot appear in `WHERE`; a window function cannot be filtered in the same query level.

## NULL rules worth drilling

| Expression | Result |
|---|---|
| `NULL = NULL` | unknown (not true); use `IS NULL` |
| `x NOT IN (1, NULL)` | never true |
| `COUNT(*)` vs `COUNT(col)` | all rows vs rows where `col` is not null |
| `SUM` / `AVG` over nulls | nulls are skipped; all-null gives `NULL` |
| `LEFT JOIN` then `WHERE right.col = 'x'` | turns the outer join back into an inner join; put the condition in `ON` |

## Join choice

| You want | Use |
|---|---|
| Only rows with a match on both sides | `INNER JOIN` |
| Every row from the left, with matches if any | `LEFT JOIN` |
| Rows from the left with **no** match | `LEFT JOIN ... IS NULL` or `NOT EXISTS` |
| Rows from the left that have **some** match, without duplicating them | `EXISTS` or `IN` (a semi-join) |
| Every combination | `CROSS JOIN` |

## Follow-up questions interviewers ask

- How would you index for this query? (Equality columns first, then the range or sort column; consider a covering index.)
- How does the plan change if the table has ten million rows?
- Rewrite this without a window function / without a subquery.
- What happens to this query under concurrent writes at different isolation levels?

#!/usr/bin/env python3
"""Run a learner's SQL against a drill and compare the result set with the reference.

A fresh in-memory SQLite database is created from assets/schema.sql and assets/seed.sql
for every run, so nothing the query does can persist.

Usage:
    python scripts/run_drill.py --list
    python scripts/run_drill.py <drill-id> --sql "SELECT ..."
    python scripts/run_drill.py <drill-id> --file my_query.sql
    python scripts/run_drill.py --schema            # print the schema
    python scripts/run_drill.py --free --sql "..."  # run any query, no comparison

Row order is compared only when the reference query has an ORDER BY at the top level.
Exit code: 0 correct (or --list/--schema/--free), 1 wrong or SQL error, 2 usage error.
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript((ASSETS / "schema.sql").read_text(encoding="utf-8"))
    db.executescript((ASSETS / "seed.sql").read_text(encoding="utf-8"))
    return db


def rows_of(db: sqlite3.Connection, sql: str) -> tuple[list[str], list[tuple[str, ...]]]:
    cur = db.execute(sql)
    cols = [d[0] for d in cur.description or []]
    return cols, [tuple("" if v is None else str(v) for v in row) for row in cur.fetchall()]


def show(cols: list[str], rows: list[tuple[str, ...]], limit: int = 20) -> None:
    if cols:
        print(" | ".join(cols))
    for r in rows[:limit]:
        print(" | ".join(r))
    if len(rows) > limit:
        print(f"... {len(rows) - limit} more rows")


def main() -> int:
    argv = sys.argv[1:]
    drills = {d["id"]: d for d in json.loads((ASSETS / "drills.json").read_text(encoding="utf-8"))["drills"]}
    if "--list" in argv:
        for d in drills.values():
            print(f"{d['id']:32s} {d['level']:13s} {d['question']}")
        return 0
    if "--schema" in argv:
        print((ASSETS / "schema.sql").read_text(encoding="utf-8"))
        return 0
    sql = None
    if "--sql" in argv:
        sql = argv[argv.index("--sql") + 1]
    elif "--file" in argv:
        sql = Path(argv[argv.index("--file") + 1]).read_text(encoding="utf-8")
    if not sql:
        print(__doc__)
        return 2
    sql = sql.strip().rstrip(";")
    if ";" in re.sub(r"'[^']*'", "", sql):
        print("Submit a single statement (no ';' inside the query).")
        return 2
    db = connect()
    try:
        cols, got = rows_of(db, sql)
    except sqlite3.Error as exc:
        print(f"SQL error: {exc}")
        return 1
    if "--free" in argv:
        show(cols, got)
        return 0
    drill_id = next((a for a in argv if a in drills), None)
    if drill_id is None:
        print("Unknown or missing drill id. Use --list.")
        return 2
    drill = drills[drill_id]
    expected = [tuple(r) for r in drill["expected_rows"]]
    ordered = bool(re.search(r"\border\s+by\b(?![^()]*\))", drill["reference_sql"], re.I))
    same = got == expected if ordered else sorted(got) == sorted(expected)
    print(f"Drill {drill_id}: {drill['question']}")
    if same:
        print(f"CORRECT ({len(got)} rows{', order checked' if ordered else ''})")
        return 0
    print("NOT YET CORRECT")
    if len(got) != len(expected):
        print(f"  row count: expected {len(expected)}, got {len(got)}")
    elif got and len(got[0]) != len(expected[0]):
        print(f"  column count: expected {len(expected[0])}, got {len(got[0])}")
    elif sorted(got) == sorted(expected):
        print("  the rows are right but the order is wrong")
    else:
        missing = [r for r in expected if r not in got]
        extra = [r for r in got if r not in expected]
        print(f"  {len(missing)} expected row(s) missing, {len(extra)} unexpected row(s)")
    print("Your result:")
    show(cols, got, 10)
    return 1


if __name__ == "__main__":
    sys.exit(main())

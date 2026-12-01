#!/usr/bin/env python3
"""Copy repository data into each skill's assets/ and references/ so every skill is
self-contained when installed on its own (`npx skills add ...` copies only the skill folder).

Generated files (do not edit by hand; edit the source and re-run):
  skills/dsa-pattern-coach/assets/problems.json          <- content/dsa/problems
  skills/sql-query-trainer/assets/{schema,seed}.sql      <- content/cs-fundamentals/dbms-and-sql/sql/practice
  skills/sql-query-trainer/assets/drills.json            <- the practice queries and expected output
  skills/project-builder-coach/assets/blueprints.json    <- content/projects/blueprints.yaml
  skills/study-plan-generator/assets/roadmap.json        <- roadmaps/roadmap.yaml
  skills/cs-fundamentals-tutor/references/<subject>-top-25.md <- the Top 25 section of each CS page

Usage:
    python scripts/sync_skill_assets.py           # write
    python scripts/sync_skill_assets.py --check   # exit 1 if anything is out of date
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_prepverse_api as api  # noqa: E402

ROOT = api.ROOT
SKILLS = ROOT / "skills"
SQL = ROOT / "content/cs-fundamentals/dbms-and-sql/sql/practice"
SUBJECTS = {
    "operating-systems": "Operating Systems",
    "dbms-and-sql": "DBMS and SQL",
    "computer-networks": "Computer Networks",
    "oops-and-concurrency": "OOP and Concurrency",
}


def dump(data: object) -> str:
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def planned() -> dict[Path, str]:
    catalog = api.build_catalog()
    projects = api.build_projects()
    roadmap = api.build_roadmap({p["slug"] for p in catalog["problems"]}, {b["id"] for b in projects["blueprints"]})
    if api.errors:
        raise SystemExit("\n".join(api.errors))
    out: dict[Path, str] = {}

    problems = []
    for p in catalog["problems"]:
        tests = json.loads((ROOT / p["path"] / "tests.json").read_text(encoding="utf-8"))["tests"]
        problems.append({k: p[k] for k in ("slug", "title", "level", "difficulty", "topics", "sheets", "source", "complexity", "statement", "io_format", "hints", "going_deeper")} | {"tests": tests})
    out[SKILLS / "dsa-pattern-coach/assets/problems.json"] = dump({"problems": problems})

    out[SKILLS / "sql-query-trainer/assets/schema.sql"] = (SQL / "schema.sql").read_text(encoding="utf-8")
    out[SKILLS / "sql-query-trainer/assets/seed.sql"] = (SQL / "seed.sql").read_text(encoding="utf-8")
    out[SKILLS / "sql-query-trainer/assets/drills.json"] = dump({"drills": [{k: d[k] for k in ("id", "number", "title", "question", "level", "reference_sql", "expected_rows")} for d in catalog["sql_drills"]]})

    out[SKILLS / "project-builder-coach/assets/blueprints.json"] = dump({"blueprints": projects["blueprints"]})
    out[SKILLS / "study-plan-generator/assets/roadmap.json"] = dump({"levels": roadmap["levels"]})

    for sub, title in SUBJECTS.items():
        text = (ROOT / "content/cs-fundamentals" / sub / "README.md").read_text(encoding="utf-8")
        top = api.section(text, "Top 25")
        top = re.sub(r"\]\((?!https?://)[^)]*\)", "]", top)  # drop relative links: they do not resolve outside the repo
        out[SKILLS / f"cs-fundamentals-tutor/references/{sub}-top-25.md"] = (
            f"# {title}: Top 25 interview questions\n\n"
            "Generated from the repository's notes by `scripts/sync_skill_assets.py`. Each question has a model\n"
            "answer and the signals that separate a strong answer from a weak one. Ask them roughly in order:\n"
            "they run from beginner to experienced.\n\n" + top.strip() + "\n"
        )
    return out


def main() -> int:
    check = "--check" in sys.argv
    stale = []
    for path, content in planned().items():
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            stale.append(path)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    for p in stale:
        print(("OUT OF DATE: " if check else "wrote ") + str(p.relative_to(ROOT)))
    print(f"{len(stale)} file(s) {'out of date' if check else 'written'}")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())

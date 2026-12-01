#!/usr/bin/env python3
"""
Export frontend-ready JSON bundles to dist/api/ (generated; not committed).

    dist/api/catalog.json   verified DSA problems, sheets, patterns, companies, CS notes,
                            system-design docs, SQL drills, behavioral guides
    dist/api/projects.json  structured project blueprints (content/projects/blueprints.yaml)
                            plus the project source folders found per domain
    dist/api/roadmap.json   Beginner / Intermediate / Experienced milestones (roadmaps/roadmap.yaml)
    dist/api/stats.json     counts derived from the three files above and from the repository

Everything is derived from files in this repository. Nothing is invented: a field with
no source data is exported empty (for example `companies`, see the note in the output).
The script fails if a referenced path or problem slug does not exist.

Usage: python scripts/export_prepverse_api.py [--out dist/api]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
PROBLEMS_DIR = CONTENT / "dsa" / "problems"
SCHEMA_VERSION = 1

DIFFICULTY = {"beginner": "easy", "intermediate": "medium", "experienced": "hard"}
SHEETS = {
    "blind-75": {"title": "Blind 75", "total": 75, "path": "content/dsa/sheets/blind-75-neetcode-150/README.md"},
    "neetcode-150": {"title": "NeetCode 150", "total": 150, "path": "content/dsa/sheets/blind-75-neetcode-150/README.md"},
    "striver-sde": {"title": "Striver SDE Sheet", "total": None, "path": "content/dsa/sheets/striver-sde-sheet/README.md"},
    "babbar-450": {"title": "Love Babbar 450", "total": 450, "path": "content/dsa/sheets/love-babbar-450/README.md"},
}
PROJECT_DOMAINS = {
    "web": "content/projects/web",
    "mobile": "content/projects/mobile",
    "ai-ml": "content/projects/ai-ml",
    "blockchain": "content/projects/blockchain",
    "iot-and-desktop": "content/projects/iot-and-desktop",
}
LEVELS = ("beginner", "intermediate", "experienced")
errors: list[str] = []


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT)).replace("\\", "/")


def need(path: str, where: str) -> None:
    if not (ROOT / path).exists():
        errors.append(f"{where}: path does not exist: {path}")


def h1(path: Path) -> str:
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"#\s+(.*)", line)
        if m:
            return re.sub(r"[`*]", "", m.group(1)).strip()
        m = re.search(r"<h1[^>]*>(.*?)</h1>", line)
        if m:
            return re.sub(r"<[^>]+>", "", m.group(1)).strip()
    return path.stem.replace("-", " ").title()


def section(md: str, heading_prefix: str) -> str:
    """Text of the first `## <heading_prefix>...` section, up to the next `## ` heading."""
    m = re.search(rf"^## {re.escape(heading_prefix)}[^\n]*\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1).strip() if m else ""


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # noqa: BLE001 - export must also work outside a git checkout
        return "unknown"


# ---------------------------------------------------------------- catalog


def load_problems() -> list[dict]:
    out = []
    for d in sorted(p for p in PROBLEMS_DIR.iterdir() if p.is_dir()):
        meta = yaml.safe_load((d / "meta.yaml").read_text(encoding="utf-8"))
        md = (d / "problem.md").read_text(encoding="utf-8")
        tests = json.loads((d / "tests.json").read_text(encoding="utf-8"))
        problem_block = section(md, "Problem")
        statement = problem_block.split("### Input / output format", 1)[0].strip()
        langs = {"solution.cpp": "cpp", "solution.py": "python", "Solution.java": "java"}
        out.append({
            "slug": meta["slug"],
            "title": meta["title"],
            "level": meta["level"],
            "difficulty": DIFFICULTY[meta["level"]],
            "topics": meta["topics"],
            "sheets": meta["sheets"],
            "companies": [],
            "source": meta["source"],
            "complexity": meta["complexity"],
            "statement": statement,
            "io_format": tests["io"],
            "hints": [section(md, "Layer 1"), re.sub(r"\n\n\*\*Complexity:\*\*.*", "", section(md, "Layer 2"), flags=re.S)],
            "going_deeper": section(md, "Layer 3"),
            "tests_count": len(tests["tests"]),
            "example": tests["tests"][0],
            "path": rel(d),
            "solutions": {langs[s]: f"{rel(d)}/{s}" for s in meta["solutions"]},
        })
    return out


def load_sql_drills() -> list[dict]:
    base = CONTENT / "cs-fundamentals" / "dbms-and-sql" / "sql" / "practice"
    readme = (base / "README.md").read_text(encoding="utf-8")
    level_of: dict[str, str] = {}
    for m in re.finditer(r"^\| (Beginner|Intermediate|Experienced) \| ([\d, ]+) \|", readme, re.M):
        for num in m.group(2).split(","):
            level_of[num.strip()] = m.group(1).lower()
    drills = []
    for q in sorted((base / "queries").glob("*.sql")):
        text = q.read_text(encoding="utf-8")
        comment = " ".join(ln[2:].strip() for ln in text.splitlines() if ln.startswith("--"))
        sql = "\n".join(ln for ln in text.splitlines() if not ln.startswith("--")).strip()
        expected = base / "expected" / f"{q.stem}.txt"
        need(rel(expected), f"sql drill {q.stem}")
        drills.append({
            "id": q.stem,
            "number": int(q.stem[:2]),
            "title": q.stem[3:].replace("-", " "),
            "question": comment,
            "level": level_of.get(q.stem[:2], "intermediate"),
            "reference_sql": sql,
            "expected_rows": [ln.split("|") for ln in expected.read_text(encoding="utf-8").splitlines()],
            "path": rel(q),
        })
    return drills


def doc_entries(folder: str, level: str, track: str) -> list[dict]:
    out = []
    for p in sorted((ROOT / folder).rglob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        doc_id = rel(p).removeprefix(folder + "/").removesuffix(".md").replace("/README", "").replace("/", "--")
        out.append({
            "id": f"{track}-index" if doc_id == "README" else doc_id,
            "track": track,
            "title": h1(p),
            "level": level,
            "path": rel(p),
            "diagrams": text.count("```mermaid"),
        })
    return out


def build_catalog() -> dict:
    problems = load_problems()
    sheets = []
    for sid, info in SHEETS.items():
        need(info["path"], f"sheet {sid}")
        slugs = [p["slug"] for p in problems if sid in p["sheets"]]
        sheets.append({"id": sid, **info, "standardized": len(slugs), "problem_slugs": slugs})
    topics: dict[str, list[str]] = {}
    for p in problems:
        for t in p["topics"]:
            topics.setdefault(t, []).append(p["slug"])
    patterns = [{"id": t, "title": t.replace("-", " "), "problem_slugs": s} for t, s in sorted(topics.items())]

    cs_notes = []
    for sub in ("operating-systems", "dbms-and-sql", "computer-networks", "oops-and-concurrency"):
        p = CONTENT / "cs-fundamentals" / sub / "README.md"
        text = p.read_text(encoding="utf-8")
        top = section(text, "Top 25")
        cs_notes.append({
            "id": sub,
            "title": h1(p),
            "path": rel(p),
            "level": "intermediate",
            "top_questions": re.findall(r"^\*\*\d+\.\s*(.+?)\*\*\s*$", top, re.M),
            "diagrams": text.count("```mermaid"),
        })

    system_design = (
        doc_entries("content/system-design/lld-machine-coding", "intermediate", "lld")
        + doc_entries("content/system-design/hld-distributed-systems", "experienced", "hld")
        + doc_entries("content/system-design/ai-llm-system-design", "experienced", "ai-llm")
    )
    behavioral = [
        {"id": p.stem, "title": h1(p), "path": rel(p)}
        for p in sorted((CONTENT / "behavioral-and-career").glob("*.md"))
    ]
    return {
        "schema_version": SCHEMA_VERSION,
        "source_commit": git_commit(),
        "problems": problems,
        "sheets": sheets,
        "patterns": patterns,
        "companies": [],
        "companies_note": "No verified company tags exist in this repository, so none are exported. The field is reserved.",
        "cs_notes": cs_notes,
        "system_design": system_design,
        "sql_drills": load_sql_drills(),
        "behavioral": behavioral,
    }


# ---------------------------------------------------------------- projects / roadmap


def build_projects() -> dict:
    data = yaml.safe_load((CONTENT / "projects" / "blueprints.yaml").read_text(encoding="utf-8"))
    required = {"id", "title", "domain", "level", "summary", "skills_practiced", "scope", "milestones", "verification", "interview_questions"}
    seen = set()
    for b in data["blueprints"]:
        missing = required - set(b)
        if missing:
            errors.append(f"blueprint {b.get('id')}: missing {sorted(missing)}")
        if b["id"] in seen:
            errors.append(f"blueprint id duplicated: {b['id']}")
        seen.add(b["id"])
        if b["domain"] not in PROJECT_DOMAINS:
            errors.append(f"blueprint {b['id']}: unknown domain {b['domain']}")
        if b["level"] not in LEVELS:
            errors.append(f"blueprint {b['id']}: unknown level {b['level']}")
        for path in b.get("reference_paths", []):
            need(path, f"blueprint {b['id']}")
        for m in b["milestones"]:
            if not (m.get("title") and m.get("done_when")):
                errors.append(f"blueprint {b['id']}: every milestone needs title and done_when")
    domains = []
    for dom, folder in PROJECT_DOMAINS.items():
        sources = []
        base = ROOT / folder
        for readme in sorted(base.rglob("README.md")):
            if "node_modules" in readme.parts:
                continue
            sources.append({"title": h1(readme), "path": rel(readme.parent)})
        domains.append({
            "id": dom,
            "path": folder,
            "blueprint_ids": [b["id"] for b in data["blueprints"] if b["domain"] == dom],
            "source_projects_with_readme": sources,
        })
        if not any(b["domain"] == dom for b in data["blueprints"]):
            errors.append(f"domain {dom} has no blueprint")
    return {"schema_version": SCHEMA_VERSION, "source_commit": git_commit(), "domains": domains, "blueprints": data["blueprints"]}


def build_roadmap(problem_slugs: set[str], blueprint_ids: set[str]) -> dict:
    data = yaml.safe_load((ROOT / "roadmaps" / "roadmap.yaml").read_text(encoding="utf-8"))
    for level in data["levels"]:
        need(level["doc"], f"roadmap {level['id']}")
        for m in level["milestones"]:
            where = f"roadmap {level['id']}/{m['id']}"
            for path in m.get("resources", []):
                need(path, where)
            for slug in m.get("problems", []):
                if slug not in problem_slugs:
                    errors.append(f"{where}: unknown problem slug {slug}")
            for pid in m.get("projects", []):
                if pid not in blueprint_ids:
                    errors.append(f"{where}: unknown project id {pid}")
            m.setdefault("problems", [])
            m.setdefault("projects", [])
            m.setdefault("resources", [])
    return {"schema_version": SCHEMA_VERSION, "source_commit": git_commit(), "levels": data["levels"]}


def build_stats(catalog: dict, projects: dict, roadmap: dict) -> dict:
    ext_lang = {".cpp": "cpp", ".c": "c", ".py": "python", ".java": "java", ".js": "javascript", ".ts": "typescript", ".sql": "sql"}
    files_by_language: dict[str, int] = {}
    for p in CONTENT.rglob("*"):
        if p.is_file() and p.suffix in ext_lang and "node_modules" not in p.parts:
            files_by_language[ext_lang[p.suffix]] = files_by_language.get(ext_lang[p.suffix], 0) + 1
    problems = catalog["problems"]
    return {
        "schema_version": SCHEMA_VERSION,
        "source_commit": git_commit(),
        "problems": {
            "total": len(problems),
            "by_level": {lv: sum(1 for p in problems if p["level"] == lv) for lv in LEVELS},
            "test_cases": sum(p["tests_count"] for p in problems),
            "verified_languages": sorted({lang for p in problems for lang in p["solutions"]}),
            "verified_solutions": sum(len(p["solutions"]) for p in problems),
        },
        "sheets": {s["id"]: {"standardized": s["standardized"], "total": s["total"]} for s in catalog["sheets"]},
        "patterns": len(catalog["patterns"]),
        "subjects": {"cs_fundamentals": len(catalog["cs_notes"]), "top_questions": sum(len(n["top_questions"]) for n in catalog["cs_notes"])},
        "system_design": {t: sum(1 for d in catalog["system_design"] if d["track"] == t) for t in ("lld", "hld", "ai-llm")},
        "sql_drills": len(catalog["sql_drills"]),
        "projects": {
            "blueprints": len(projects["blueprints"]),
            "by_domain": {d["id"]: len(d["blueprint_ids"]) for d in projects["domains"]},
            "source_projects_with_readme": sum(len(d["source_projects_with_readme"]) for d in projects["domains"]),
        },
        "roadmap": {lv["id"]: {"weeks": lv["weeks"], "milestones": len(lv["milestones"])} for lv in roadmap["levels"]},
        "source_files_by_language": dict(sorted(files_by_language.items())),
    }


def main() -> None:
    out = ROOT / "dist" / "api"
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
    catalog = build_catalog()
    projects = build_projects()
    roadmap = build_roadmap({p["slug"] for p in catalog["problems"]}, {b["id"] for b in projects["blueprints"]})
    stats = build_stats(catalog, projects, roadmap)
    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit(1)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("catalog", catalog), ("projects", projects), ("roadmap", roadmap), ("stats", stats)):
        (out / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}/{{catalog,projects,roadmap,stats}}.json")
    print(json.dumps({k: v for k, v in stats.items() if k in {"problems", "sql_drills", "projects", "system_design", "subjects"}}, indent=1))


if __name__ == "__main__":
    main()

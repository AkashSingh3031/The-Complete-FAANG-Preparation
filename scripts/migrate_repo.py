#!/usr/bin/env python3
"""
Phase 2: Deduplicate identical files, remove defunct/junk items, and migrate
the repository via `git mv` into a clean, URL-safe monorepo structure.
Generates MIGRATION_MAP.md and scripts/_migration_map.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKIP_ROOT_FILES = {
    "AGENTS.md",
    "AUDIT_REPORT.md",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "README.md",
    "REMAINING_STUBS.md",
    ".gitignore",
}

LEGACY_PROJECTS = {
    "01). Google Clone",
    "02). Netflix Clone",
    "008]. Real Time Face Mask Detection",
}


def slugify_text(s: str) -> str:
    s = s.replace("C++", "cpp").replace("c++", "cpp")
    s = s.replace("C#", "csharp").replace("c#", "csharp")
    s = s.replace("&", "-and-")
    s = s.replace("+", "-plus-")
    s = s.replace("’", "").replace("'", "")
    s = re.sub(r"[\]\[\)\(,.:;!?\s_/@]+", "-", s)
    s = s.lower()
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s or "item"


def clean_dir_segment(seg: str) -> str:
    if seg in {".github", "ISSUE_TEMPLATE", "workflows"}:
        return seg
    if seg.startswith("."):
        return slugify_text(seg[1:])
    return slugify_text(seg)


def clean_filename(fname: str, is_project_internal: bool = False) -> str:
    p = Path(fname)
    stem, ext = p.stem, p.suffix.lower()
    if fname in {"README.md", "Readme.md", "readme.md"}:
        return "README.md"
    if fname in {
        "Dockerfile",
        "Makefile",
        "LICENSE",
        "AndroidManifest.xml",
        "Info.plist",
        "build.gradle",
        "settings.gradle",
        "gradle.properties",
        "proguard-rules.pro",
        "gradlew",
        "gradlew.bat",
        "package.json",
        "requirements.txt",
        "robots.txt",
        ".gitkeep",
        ".env.example",
        ".firebaserc",
        "firebase.json",
    }:
        return fname

    if ext == ".java":
        if is_project_internal and re.match(r"^[A-Za-z0-9_.-]+$", fname):
            return fname
        cleaned = re.sub(r"^[_0-9\]\)\(\.\s-]+", "", stem)
        cleaned = re.sub(r"[^A-Za-z0-9]+", "", cleaned)
        if not cleaned:
            cleaned = "Solution"
        if cleaned[0].isdigit():
            cleaned = "P" + cleaned
        return f"{cleaned}.java"

    if is_project_internal and re.match(r"^[A-Za-z0-9._-]+$", fname):
        return fname

    stem_clean = stem.lstrip("_")
    slug = slugify_text(stem_clean)
    return f"{slug}{ext}"


def map_path(rel_path: str) -> tuple[str | None, str]:
    p = Path(rel_path)
    parts = list(p.parts)
    top = parts[0]

    if len(parts) == 1:
        if rel_path in SKIP_ROOT_FILES:
            return rel_path, "keep-root"
        if rel_path in {"Repository_Status.md", "Learn.md"}:
            return None, "retired-stale-index"
        return rel_path, "keep-root"

    if top in {".github", "scripts", "roadmaps"}:
        return rel_path, "keep-infra"

    if top == "images":
        new_parts = ["assets", "images"] + [clean_dir_segment(x) for x in parts[1:-1]] + [clean_filename(parts[-1])]
        return "/".join(new_parts), "migrate-images"

    if top == "0]. Miscellaneous Stuff":
        if parts[1:] == ["Readme.md"]:
            return "content/cs-fundamentals/mcqs/README.md", "migrate-mcqs"
        if len(parts) >= 3 and parts[1] == "Basic Programming MCQs":
            topic = re.sub(r"^\d+-", "", clean_dir_segment(parts[2]))
            fname = clean_filename(parts[-1])
            return f"content/cs-fundamentals/mcqs/{topic}/{fname}", "migrate-mcqs"
        rest = [clean_dir_segment(x) for x in parts[1:-1]] + [clean_filename(parts[-1])]
        return "content/cs-fundamentals/mcqs/" + "/".join(rest), "migrate-mcqs"

    if top == "1]. DSA + CP":
        sub = parts[1]
        if sub == "1]. DSA":
            cat = parts[2]
            if cat == "1]. Data Structures":
                rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
                rest_dirs = ["11-deque" if x == "11-deueue" else x for x in rest_dirs]
                fname = clean_filename(parts[-1])
                return "/".join(["content", "dsa", "foundation", "data-structures", *rest_dirs, fname]), "migrate-dsa-ds"
            if cat == "2]. Algorithms":
                rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
                rest_dirs = ["08-divide-and-conquer" if x == "08-divide-and-counqer" else x for x in rest_dirs]
                fname = clean_filename(parts[-1])
                if fname == "sorting-algorithm-explainations.md":
                    fname = "sorting-algorithms-explanations.md"
                if fname == "BinarSearch.java":
                    fname = "BinarySearch.java"
                return "/".join(["content", "dsa", "foundation", "algorithms", *rest_dirs, fname]), "migrate-dsa-algo"
            if cat == "3]. 450 DSA by Love Babbar":
                rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
                fname = clean_filename(parts[-1])
                return "/".join(["content", "dsa", "sheets", "love-babbar-450", *rest_dirs, fname]), "migrate-dsa-sheet"
            if cat == "4]. Striver Series":
                sheet_map = {
                    "30 Days of SDE Sheet": "striver-sde-sheet",
                    "Algorithms for Coding Round Sheet": "striver-algorithms-sheet",
                    "Competitive Programming Sheet": "striver-cp-sheet",
                }
                sheet = sheet_map.get(parts[3], clean_dir_segment(parts[3]))
                rest_dirs = [clean_dir_segment(x) for x in parts[4:-1]]
                fname = clean_filename(parts[-1])
                return "/".join(["content", "dsa", "sheets", sheet, *rest_dirs, fname]), "migrate-dsa-sheet"
            if cat == "5]. DSA Sheet by Apna College":
                rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
                fname = clean_filename(parts[-1])
                return "/".join(["content", "dsa", "sheets", "apna-college", *rest_dirs, fname]), "migrate-dsa-sheet"

        if sub == "3]. Company Specific DSA Questions":
            rest_dirs = [clean_dir_segment(x) for x in parts[2:-1]]
            fname = clean_filename(parts[-1])
            return "/".join(["content", "dsa", "sheets", "company-wise", *rest_dirs, fname]), "migrate-dsa-company"

        if sub == "2]. Competitive Programming":
            if len(parts) == 3:
                return f"content/competitive-programming/{clean_filename(parts[2])}", "migrate-cp"
            plat = parts[2]
            if plat == "01]. Google":
                rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
                fname = clean_filename(parts[-1])
                return "/".join(["content", "competitive-programming", "legacy-archive", "google-competitions", *rest_dirs, fname]), "archive-defunct-cp"
            plat_slug = re.sub(r"^\d+-", "", clean_dir_segment(plat))
            if plat_slug == "facebook":
                plat_slug = "meta-facebook"
            elif plat_slug == "sphere-online-judge-spoj":
                plat_slug = "spoj"
            elif plat_slug == "australian-maths-trust-amt":
                plat_slug = "amt"
            elif plat_slug == "work-at-tech":
                plat_slug = "workattech"
            rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
            fname = clean_filename(parts[-1])
            return "/".join(["content", "competitive-programming", plat_slug, *rest_dirs, fname]), "migrate-cp"

    if top == "2]. Technical Subjects":
        sub = parts[1]
        subj_map = {
            "0]. Object Oriented Programming (OOP)": "oops-and-concurrency",
            "1]. Operating System (OS)": "operating-systems",
            "2]. Database Management System (DBMS)": "dbms-and-sql",
            "3]. Structured Query Language (SQL)": "dbms-and-sql/sql",
            "4]. Computer Network (CN)": "computer-networks",
            "5]. Software Engineering": "oops-and-concurrency/software-engineering",
        }
        if sub in subj_map:
            rest_dirs = [clean_dir_segment(x) for x in parts[2:-1]]
            fname = clean_filename(parts[-1])
            return "/".join(["content", "cs-fundamentals", subj_map[sub], *rest_dirs, fname]), "migrate-cs"
        if sub == "Interview Questions" and len(parts) >= 4:
            iq_map = {
                "0). Object Oriented Programming (OOP)": "oops-and-concurrency",
                "1). Operating System (OS)": "operating-systems",
                "2). Database Management System (DBMS)": "dbms-and-sql",
                "3). Structured Query Languge (SQL)": "dbms-and-sql/sql",
                "4). Computer Network (CN)": "computer-networks",
            }
            target_sub = iq_map.get(parts[2], clean_dir_segment(parts[2]))
            rest_dirs = [clean_dir_segment(x) for x in parts[3:-1]]
            fname = clean_filename(parts[-1])
            return "/".join(["content", "cs-fundamentals", target_sub, "interview-questions", *rest_dirs, fname]), "migrate-cs-iq"

    if top == "3]. System Design":
        fname = clean_filename(parts[-1])
        return f"content/system-design/{fname}", "migrate-sd"

    if top == "4]. Projects":
        # Normalize nested .github inside privex to url-safe github-templates
        norm_parts = ["github-templates" if x == ".github" else ("issue-template" if x == "ISSUE_TEMPLATE" else x) for x in parts]
        if norm_parts[1] == "Web Development":
            if len(norm_parts) >= 4 and norm_parts[3] in LEGACY_PROJECTS:
                proj = clean_dir_segment(norm_parts[3])
                rest_dirs = [clean_dir_segment(x) for x in norm_parts[4:-1]]
                fname = clean_filename(norm_parts[-1], is_project_internal=True)
                return "/".join(["content", "projects", "legacy-archive", proj, *rest_dirs, fname]), "archive-legacy-project"
            rest_dirs = [clean_dir_segment(x) for x in norm_parts[2:-1]]
            fname = clean_filename(norm_parts[-1], is_project_internal=True)
            return "/".join(["content", "projects", "web", *rest_dirs, fname]), "migrate-project"

        if norm_parts[1] == "Mobile Development":
            rest_dirs = [clean_dir_segment(x) for x in norm_parts[2:-1]]
            fname = clean_filename(norm_parts[-1], is_project_internal=True)
            return "/".join(["content", "projects", "mobile", *rest_dirs, fname]), "migrate-project"

        if norm_parts[1] == "Data Science":
            if "008]. Real Time Face Mask Detection" in norm_parts:
                idx = norm_parts.index("008]. Real Time Face Mask Detection")
                proj = clean_dir_segment(norm_parts[idx])
                rest_dirs = [clean_dir_segment(x) for x in norm_parts[idx + 1 : -1]]
                fname = clean_filename(norm_parts[-1], is_project_internal=True)
                return "/".join(["content", "projects", "legacy-archive", proj, *rest_dirs, fname]), "archive-legacy-project"
            rest_dirs = [clean_dir_segment(x) for x in norm_parts[2:-1]]
            fname = clean_filename(norm_parts[-1], is_project_internal=True)
            return "/".join(["content", "projects", "ai-ml", *rest_dirs, fname]), "migrate-project"

        if norm_parts[1] == "Blockchain Development":
            rest_dirs = [clean_dir_segment(x) for x in norm_parts[2:-1]]
            fname = clean_filename(norm_parts[-1], is_project_internal=True)
            return "/".join(["content", "projects", "blockchain", *rest_dirs, fname]), "migrate-project"

        if norm_parts[1] in {"Internet of Things (IOT)", "Desktop Development"}:
            cat = "iot" if norm_parts[1].startswith("Internet") else "desktop"
            rest_dirs = [clean_dir_segment(x) for x in norm_parts[2:-1]]
            fname = clean_filename(norm_parts[-1], is_project_internal=True)
            return "/".join(["content", "projects", "iot-and-desktop", cat, *rest_dirs, fname]), "migrate-project"

    if top == "5]. Important Books and Resources":
        rest_dirs = [clean_dir_segment(x) for x in parts[1:-1]]
        fname = clean_filename(parts[-1])
        return "/".join(["content", "resources", *rest_dirs, fname]), "migrate-resources"

    if top == "6]. Behavioural Interview":
        rest_dirs = [clean_dir_segment(x) for x in parts[1:-1]]
        fname = clean_filename(parts[-1])
        return "/".join(["content", "behavioral-and-career", *rest_dirs, fname]), "migrate-behavioral"

    raise ValueError(f"Unmapped path: {rel_path}")


def collect_tracked_files() -> list[str]:
    out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    return [line for line in out.splitlines() if line and (ROOT / line).exists()]


def choose_canonical_duplicates(files: list[str]) -> tuple[dict[str, str], list[str]]:
    by_hash: dict[str, list[str]] = defaultdict(list)
    for rel in files:
        if not rel.startswith("1]. DSA + CP/"):
            continue
        p = ROOT / rel
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        by_hash[h].append(rel)

    dedup_redirect: dict[str, str] = {}
    to_remove: list[str] = []

    for h, grp in by_hash.items():
        if len(grp) < 2:
            continue

        cc_divs = [f for f in grp if "12]. CodeChef/" in f and "/Div. " in f]
        if len(cc_divs) >= 2:
            by_contest: dict[tuple[str, str], list[str]] = defaultdict(list)
            for f in cc_divs:
                contest_dir = f.split("/Div. ")[0]
                fname = Path(f).name
                by_contest[(contest_dir, fname)].append(f)
            for (contest_dir, fname), cfiles in by_contest.items():
                if len(cfiles) > 1:
                    cfiles_sorted = sorted(cfiles)
                    canonical = cfiles_sorted[0]
                    for dup in cfiles_sorted[1:]:
                        dedup_redirect[dup] = canonical
                        to_remove.append(dup)

        lc_probs = [f for f in grp if "03]. LeetCode/1]. Problems/" in f]
        lc_contests = [f for f in grp if "03]. LeetCode/2]. Contests/" in f]
        if lc_probs and lc_contests:
            canonical = sorted(lc_probs)[0]
            for dup in lc_contests:
                dedup_redirect[dup] = canonical
                to_remove.append(dup)

        striver_canon = [f for f in grp if "1]. DSA/4]. Striver Series/30 Days of SDE Sheet/" in f]
        cn_striver = [f for f in grp if "1]. Striver SDE Sheet Problems/" in f]
        if striver_canon and cn_striver:
            canonical = sorted(striver_canon)[0]
            for dup in cn_striver:
                dedup_redirect[dup] = canonical
                to_remove.append(dup)

        he_cm = [f for f in grp if "11]. HackerEarth/1]. Practice/6]. Codemonk Series/" in f]
        he_all = [f for f in grp if "11]. HackerEarth/1]. Practice/1]. All Problems/" in f]
        if he_cm and he_all:
            canonical = sorted(he_cm)[0]
            for dup in he_all:
                dedup_redirect[dup] = canonical
                to_remove.append(dup)

    return dedup_redirect, sorted(set(to_remove))


def main() -> None:
    dry_run = "--apply" not in sys.argv
    files = collect_tracked_files()
    dedup_redirect, dup_removals = choose_canonical_duplicates(files)
    dup_set = set(dup_removals)

    # Remove IDE / Firebase hosting build cache junk
    junk_files = [f for f in files if "/.idea/" in f or "/.firebase/" in f]

    active_files = [f for f in files if f not in dup_set and f not in junk_files]
    mapping: dict[str, str] = {}
    retired: list[tuple[str, str]] = []
    target_owners: dict[str, list[str]] = defaultdict(list)

    for rel in active_files:
        new_rel, reason = map_path(rel)
        if new_rel is None:
            retired.append((rel, reason))
            continue
        target_owners[new_rel].append(rel)
        mapping[rel] = new_rel

    collisions = {t: srcs for t, srcs in target_owners.items() if len(srcs) > 1}
    for target, srcs in collisions.items():
        p = Path(target)
        for idx, src in enumerate(sorted(srcs)[1:], 2):
            if p.suffix.lower() == ".java":
                new_name = f"{p.stem}V{idx}{p.suffix}"
            else:
                new_name = f"{p.stem}-{idx}{p.suffix}"
            disambig = str(p.parent / new_name)
            while disambig in target_owners:
                idx += 1
                new_name = f"{p.stem}V{idx}{p.suffix}" if p.suffix.lower() == ".java" else f"{p.stem}-{idx}{p.suffix}"
                disambig = str(p.parent / new_name)
            mapping[src] = disambig
            target_owners[disambig].append(src)

    bad_dirs = set()
    for new_rel in mapping.values():
        p = Path(new_rel)
        if p.parts[0] not in {"content", "roadmaps", "scripts", "assets"}:
            continue
        for d in p.parts[:-1]:
            if not re.match(r"^[a-z0-9-]+$", d):
                bad_dirs.add((new_rel, d))

    print(f"Total tracked existing files: {len(files)}")
    print(f"Deduplicated removals: {len(dup_removals)}")
    print(f"IDE/cache junk (.idea/.firebase) removals: {len(junk_files)}")
    print(f"Retired stale index files: {len(retired)}")
    print(f"Mapped files: {len(mapping)}")
    print(f"Collisions resolved: {len(collisions)}")
    print(f"Non-[a-z0-9-] dirs in planned targets: {len(bad_dirs)}")
    if bad_dirs:
        for b in sorted(bad_dirs):
            print("  BAD DIR:", b)
        sys.exit(1)

    if dry_run:
        print("Dry-run passed with 0 bad dirs.")
        return

    # Remove duplicates, junk, and retired files
    to_rm = dup_removals + junk_files + [r[0] for r in retired]
    for i in range(0, len(to_rm), 200):
        subprocess.run(["git", "rm", "-q", "-f", "--", *to_rm[i : i + 200]], cwd=ROOT, check=True)

    # Remove temporary preview JSON if it exists
    preview = ROOT / "scripts" / "_migration_plan_preview.json"
    if preview.exists():
        preview.unlink()

    moves = [(old, new) for old, new in mapping.items() if old != new]
    print(f"Executing {len(moves)} git mv operations...")
    for old, new in moves:
        dest = ROOT / new
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "mv", "--", old, new], cwd=ROOT, check=True)

    for dirpath, dirnames, filenames in os.walk(ROOT, topdown=False):
        dp = Path(dirpath)
        if ".git" in dp.parts or ".venv" in dp.parts or dp == ROOT:
            continue
        if not any(dp.iterdir()):
            dp.rmdir()

    full_map = dict(mapping)
    for dup, canon_old in dedup_redirect.items():
        full_map[dup] = mapping.get(canon_old, canon_old)

    (ROOT / "scripts" / "_migration_map.json").write_text(
        json.dumps({"moves": full_map, "dedup_redirect": dedup_redirect, "retired": retired, "junk_removed": junk_files}, indent=2),
        encoding="utf-8",
    )

    md_lines = [
        "# Migration Map (`v1` Legacy Paths -> `v2` URL-Safe Structure)",
        "",
        f"- **Files moved (`git mv`):** {len(moves)}",
        f"- **Duplicate files consolidated:** {len(dup_removals)}",
        f"- **IDE/cache junk removed (`.idea`, `.firebase`):** {len(junk_files)}",
        f"- **Retired stale index files (`Learn.md`, `Repository_Status.md`):** {len(retired)}",
        "",
        "| Old Path | New Canonical Path | Status |",
        "|---|---|---|",
    ]
    for old in sorted(full_map):
        new = full_map[old]
        if old == new:
            continue
        status = "Consolidated duplicate" if old in dedup_redirect else "Moved (`git mv`)"
        md_lines.append(f"| `{old}` | `{new}` | {status} |")
    for old, reason in retired:
        md_lines.append(f"| `{old}` | — | Retired ({reason}) |")

    (ROOT / "MIGRATION_MAP.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("Migration complete and MIGRATION_MAP.md written.")


if __name__ == "__main__":
    main()

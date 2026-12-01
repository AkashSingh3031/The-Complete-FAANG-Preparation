#!/usr/bin/env python3
"""
Phase 2 completion pass (idempotent). Run after `migrate_repo.py --apply`.

`migrate_repo.py` read `git ls-files` with git's default path quoting, so every
tracked file with a non-ASCII character in its name (e.g. the typographic
apostrophe in "Kadane’s Algorithm.cpp") was silently skipped. This script:

1. Moves every file still tracked under a legacy top-level directory.
2. Consolidates the remaining safe-to-merge identical files (rule based).
3. Renames `competitive-programming/work-tech` -> `work-at-tech` and strips
   remaining non-URL-safe characters from file names.
4. Rewrites scripts/_migration_map.json and regenerates MIGRATION_MAP.md.

Usage:
    python scripts/finish_migration.py            # dry run
    python scripts/finish_migration.py --apply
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

from migrate_repo import map_path

ROOT = Path(__file__).resolve().parent.parent
MAP_JSON = ROOT / "scripts" / "_migration_map.json"
LEGACY_TOPS = (
    "0]. Miscellaneous Stuff",
    "1]. DSA + CP",
    "2]. Technical Subjects",
    "3]. System Design",
    "4]. Projects",
    "5]. Important Books and Resources",
    "6]. Behavioural Interview",
    "images",
)
NEW_TOPS = ("content", "roadmaps", "assets")
SAFE_FILE_RE = re.compile(r"^[A-Za-z0-9._-]+$")

CN_STRIVER = "content/competitive-programming/coding-ninjas/1-practice/2-problem-lists/1-lists-by-experts/1-striver-sde-sheet-problems/"
STRIVER_SHEET = "content/dsa/sheets/striver-sde-sheet/"
FACE_MASK_DATASET = "content/projects/legacy-archive/008-real-time-face-mask-detection/dataset/"
GFG_CURATED = "content/competitive-programming/geeksforgeeks/1-problems/3-curated-lists/"
HR_DS = "content/competitive-programming/hackerrank/1-prepare/1-prepare-by-topics/08-problem-solving/data-structures/"
WEATHER_RES = "content/projects/mobile/android-application-java/weather-application/app/src/main/res/"


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, text=True)


def tracked(*pathspecs: str) -> list[str]:
    out = git("ls-files", "-z", "--", *pathspecs)
    return [p for p in out.split("\0") if p and (ROOT / p).exists()]


def ascii_safe_name(name: str) -> str:
    """Force a file name into [a-z0-9.-] (used only for names that are not already safe)."""
    p = Path(name)
    stem = re.sub(r"[^a-z0-9]+", "-", p.stem.lower()).strip("-") or "file"
    return stem + p.suffix.lower()


def unique_target(target: str, taken: set[str]) -> str:
    if target not in taken and not (ROOT / target).exists():
        return target
    p = Path(target)
    idx = 2
    while True:
        cand = str(p.parent / (f"{p.stem}V{idx}{p.suffix}" if p.suffix == ".java" else f"{p.stem}-{idx}{p.suffix}"))
        if cand not in taken and not (ROOT / cand).exists():
            return cand
        idx += 1


def plan_leftover_moves() -> dict[str, str]:
    existing_tops = [t for t in LEGACY_TOPS if (ROOT / t).exists()]
    if not existing_tops:
        return {}
    moves: dict[str, str] = {}
    taken: set[str] = set()
    for old in sorted(tracked(*existing_tops)):
        new, _reason = map_path(old)
        if new is None:
            continue
        p = Path(new)
        if not SAFE_FILE_RE.match(p.name):
            new = str(p.parent / ascii_safe_name(p.name))
        new = unique_target(new, taken)
        taken.add(new)
        moves[old] = new
    return moves


def plan_unsafe_renames() -> dict[str, str]:
    """Already-migrated files whose names still contain characters outside [A-Za-z0-9._-]."""
    renames: dict[str, str] = {}
    taken: set[str] = set()
    for cur in tracked(*NEW_TOPS):
        p = Path(cur)
        if SAFE_FILE_RE.match(p.name):
            continue
        new = unique_target(str(p.parent / ascii_safe_name(p.name)), taken)
        taken.add(new)
        renames[cur] = new
    return renames


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def plan_dedup(files: list[str]) -> dict[str, str]:
    """Return {duplicate_path: canonical_path} for rule-approved consolidations only."""
    groups: dict[str, list[str]] = defaultdict(list)
    for f in files:
        if (ROOT / f).stat().st_size > 1:
            groups[sha(f)].append(f)

    redirect: dict[str, str] = {}
    for grp in groups.values():
        if len(grp) < 2:
            continue
        grp = sorted(grp)

        # Coding Ninjas "Striver SDE Sheet" copies of the canonical Striver sheet solutions.
        sheet = [f for f in grp if f.startswith(STRIVER_SHEET)]
        for f in grp:
            if f.startswith(CN_STRIVER) and sheet:
                redirect[f] = sheet[0]

        # Byte-identical images inside the face-mask training dataset (same class folder or not).
        ds = [f for f in grp if f.startswith(FACE_MASK_DATASET)]
        for f in ds[1:]:
            redirect[f] = ds[0]

        # GfG curated lists: same solution filed under two lists.
        gfg = [f for f in grp if f.startswith(GFG_CURATED)]
        for f in gfg[1:]:
            redirect[f] = gfg[0]

        # HackerRank: tree traversal solutions mis-filed a second time under "stacks".
        trees = [f for f in grp if f.startswith(HR_DS + "03-trees/")]
        for f in grp:
            if f.startswith(HR_DS + "05-stacks/") and trees:
                redirect[f] = trees[0]

        # Android: stray copy of a drawable placed directly in res/ (invalid resource location).
        drawable = [f for f in grp if f.startswith(WEATHER_RES + "drawable/")]
        for f in grp:
            if f.startswith(WEATHER_RES) and Path(f).parent == Path(WEATHER_RES) and drawable:
                redirect[f] = drawable[0]
    return redirect


def write_migration_map(data: dict) -> None:
    moves: dict[str, str] = data["moves"]
    dedup: dict[str, str] = data["dedup_redirect"]
    retired = data.get("retired", [])
    junk = data.get("junk_removed", [])
    n_moved = sum(1 for o, n in moves.items() if o != n and o not in dedup)
    lines = [
        "# Migration Map (`v1` Legacy Paths -> `v2` URL-Safe Structure)",
        "",
        f"- **Files moved (`git mv`):** {n_moved}",
        f"- **Duplicate files consolidated into a canonical path:** {len(dedup)}",
        f"- **IDE/cache junk removed (`.idea`, `.firebase`):** {len(junk)}",
        f"- **Retired stale index files (`Learn.md`, `Repository_Status.md`):** {len(retired)}",
        "",
        "Generated by `scripts/migrate_repo.py` + `scripts/finish_migration.py` from `scripts/_migration_map.json`.",
        "",
        "| Old Path | New Canonical Path | Status |",
        "|---|---|---|",
    ]
    for old in sorted(moves):
        new = moves[old]
        if old == new:
            continue
        status = "Consolidated duplicate" if old in dedup else "Moved (`git mv`)"
        lines.append(f"| `{old}` | `{new}` | {status} |")
    for old, reason in retired:
        lines.append(f"| `{old}` | — | Retired ({reason}) |")
    for old in junk:
        lines.append(f"| `{old}` | — | Removed (IDE/cache junk) |")
    (ROOT / "MIGRATION_MAP.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    apply = "--apply" in sys.argv
    data = json.loads(MAP_JSON.read_text(encoding="utf-8"))
    moves: dict[str, str] = data["moves"]
    dedup: dict[str, str] = data["dedup_redirect"]

    leftover = plan_leftover_moves()
    unsafe = plan_unsafe_renames()
    wt_old, wt_new = "content/competitive-programming/work-tech", "content/competitive-programming/work-at-tech"
    rename_wt = (ROOT / wt_old).exists()

    print(f"Leftover legacy-path files to move: {len(leftover)}")
    print(f"Migrated files with non-URL-safe names to rename: {len(unsafe)}")
    print(f"Rename work-tech -> work-at-tech: {rename_wt}")

    if apply:
        for old, new in {**leftover, **unsafe}.items():
            (ROOT / new).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "mv", "--", old, new], cwd=ROOT, check=True)
        moves.update(leftover)
        for old, new in list(moves.items()):
            if new in unsafe:
                moves[old] = unsafe[new]
        if rename_wt:
            subprocess.run(["git", "mv", "--", wt_old, wt_new], cwd=ROOT, check=True)
            for old, new in list(moves.items()):
                if new.startswith(wt_old + "/"):
                    moves[old] = wt_new + new[len(wt_old):]

    redirect = plan_dedup(tracked(*NEW_TOPS)) if apply or not leftover else {}
    if not apply and leftover:
        print("Duplicate consolidation is planned after the leftover moves (run with --apply).")
    print(f"Duplicate files to consolidate: {len(redirect)}")
    by_rule: dict[str, int] = defaultdict(int)
    for dup in redirect:
        by_rule["/".join(Path(dup).parts[1:3])] += 1
    for k, v in sorted(by_rule.items()):
        print(f"  {k}: {v}")

    if not apply:
        print("Dry run only. Re-run with --apply.")
        return

    if redirect:
        dups = sorted(redirect)
        for i in range(0, len(dups), 200):
            subprocess.run(["git", "rm", "-q", "-f", "--", *dups[i : i + 200]], cwd=ROOT, check=True)
        new_to_old = {n: o for o, n in moves.items() if o not in dedup}
        for old, new in list(moves.items()):
            if new in redirect:
                canon_new = redirect[new]
                moves[old] = canon_new
                dedup[old] = new_to_old.get(canon_new, canon_new)

    for dirpath, _dirnames, _filenames in os.walk(ROOT, topdown=False):
        dp = Path(dirpath)
        if ".git" in dp.parts or ".venv" in dp.parts or dp == ROOT:
            continue
        entries = [e for e in dp.iterdir() if e.name != ".DS_Store"]
        if not entries:
            for e in dp.iterdir():
                e.unlink()
            dp.rmdir()

    MAP_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    write_migration_map(data)
    print(f"Map entries: {len(moves)} | consolidated duplicates recorded: {len(dedup)}")
    print("MIGRATION_MAP.md regenerated.")


if __name__ == "__main__":
    main()

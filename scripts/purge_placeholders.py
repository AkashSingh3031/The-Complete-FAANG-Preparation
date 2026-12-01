#!/usr/bin/env python3
"""Purge empty/placeholder Add* .txt files, corrupted blank xlsx Readme.md files, and legacy lockfiles.

Idempotent: re-running purges nothing new, re-detects the remaining genuine stubs at
their current (v2) paths, and keeps the cumulative purge totals already recorded in
REMAINING_STUBS.md.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER_NAMES = {"add contents.txt", "add context.txt", "add_context.txt"}
STUBS_MD = ROOT / "REMAINING_STUBS.md"
LEGACY_ARCHIVE = "content/projects/legacy-archive/"
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "npm-shrinkwrap.json"}
BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".apk", ".aab", ".jar", ".mp3", ".mp4",
    ".model", ".pb", ".caffemodel", ".xlsx", ".pptx", ".docx", ".woff", ".woff2", ".ttf", ".eot",
}


def previous_totals() -> list[int]:
    """Cumulative purge totals recorded by earlier runs (txt, xlsx-md, lockfiles, empty dirs)."""
    if not STUBS_MD.exists():
        return [0, 0, 0, 0]
    section = STUBS_MD.read_text(encoding="utf-8").split("## Purged in Phase 2", 1)
    nums = re.findall(r"\*\*(\d+)\*\*", section[1]) if len(section) == 2 else []
    return [int(n) for n in nums[:4]] if len(nums) >= 4 else [0, 0, 0, 0]


def git_rm_batch(paths: list[Path]) -> int:
    if not paths:
        return 0
    rels = [str(p.relative_to(ROOT)) for p in paths]
    chunk_size = 200
    for i in range(0, len(rels), chunk_size):
        chunk = rels[i : i + chunk_size]
        subprocess.run(["git", "rm", "-q", "-f", "--", *chunk], cwd=ROOT, check=True)
    return len(rels)


def main() -> None:
    placeholder_txt: list[Path] = []
    other_zero_txt: list[Path] = []
    corrupt_xlsx_md: list[Path] = []
    legacy_lockfiles: list[Path] = []

    for dirpath, dirnames, filenames in os.walk(ROOT):
        for skip in (".git", ".venv", ".ruff_cache"):
            if skip in dirnames:
                dirnames.remove(skip)
        for fname in filenames:
            p = Path(dirpath) / fname
            rel = str(p.relative_to(ROOT))
            low = fname.lower()
            if low in PLACEHOLDER_NAMES:
                placeholder_txt.append(p)
            elif low.endswith(".txt"):
                txt = p.read_text(encoding="utf-8", errors="replace").strip()
                if not txt:
                    other_zero_txt.append(p)
            elif low.endswith(".md"):
                data = p.read_bytes()
                if data[:4] == b"PK\x03\x04":
                    corrupt_xlsx_md.append(p)
            elif fname in LOCKFILES and (
                "01). Google Clone" in rel or "02). Netflix Clone" in rel or rel.startswith(LEGACY_ARCHIVE)
            ):
                legacy_lockfiles.append(p)

    # Remove untracked .ruff_cache if present
    ruff_cache = ROOT / ".ruff_cache"
    if ruff_cache.exists():
        import shutil
        shutil.rmtree(ruff_cache)

    prev = previous_totals()
    removed_txt = git_rm_batch(placeholder_txt + other_zero_txt)
    removed_xlsx_md = git_rm_batch(corrupt_xlsx_md)
    removed_locks = git_rm_batch(legacy_lockfiles)

    # Prune now-empty directories left behind by git rm (git doesn't track empty dirs)
    removed_empty_dirs = 0
    for dirpath, dirnames, filenames in os.walk(ROOT, topdown=False):
        dp = Path(dirpath)
        if ".git" in dp.parts or ".venv" in dp.parts:
            continue
        if dp == ROOT:
            continue
        if not any(dp.iterdir()):
            dp.rmdir()
            removed_empty_dirs += 1

    # Record remaining genuine 0-byte / whitespace stubs for Phase 3 & 4
    remaining_stubs = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        for skip in (".git", ".venv"):
            if skip in dirnames:
                dirnames.remove(skip)
        for fname in filenames:
            p = Path(dirpath) / fname
            rel = str(p.relative_to(ROOT))
            if fname == ".gitkeep":
                continue
            sz = p.stat().st_size
            if sz == 0:
                remaining_stubs.append((rel, "0-byte file"))
            elif sz <= 64 and p.suffix.lower() not in BINARY_EXTS and fname != ".DS_Store":
                if p.read_text(encoding="utf-8", errors="replace").strip() == "":
                    remaining_stubs.append((rel, "whitespace-only file"))

    lines = [
        "# Remaining Stubs & Incomplete Files (For Phase 3 & 4)",
        "",
        "These genuine structural/code stubs were intentionally preserved during Phase 2 placeholder cleanup so they can be properly authored/completed in Phases 3 and 4.",
        "",
        "## Empty / Whitespace-Only Genuine Files",
        "",
        "| Path | Status |",
        "|---|---|",
    ]
    for rel, reason in sorted(remaining_stubs):
        lines.append(f"| `{rel}` | {reason} |")
    if not remaining_stubs:
        lines.append("| _none: every stub listed after Phase 2 was completed in Phase 3_ | - |")

    lines.extend([
        "",
        "## Purged in Phase 2",
        f"- Placeholder `Add Contents.txt` / `Add Context.txt` / `Add_context.txt` + empty `.txt`: **{prev[0] + removed_txt}**",
        f"- Corrupted blank `.xlsx` files named `Readme.md` (LeetCode Study Plan / Explore Card): **{prev[1] + removed_xlsx_md}**",
        f"- Vulnerable legacy lockfiles (`legacy-archive/01-google-clone`, `02-netflix-clone`): **{prev[2] + removed_locks}**",
        f"- Empty directories pruned: **{prev[3] + removed_empty_dirs}**",
        "",
    ])
    # The tracking file exists only while stubs remain; once empty it is retired.
    if remaining_stubs:
        STUBS_MD.write_text("\n".join(lines), encoding="utf-8")
    elif STUBS_MD.exists():
        STUBS_MD.unlink()

    summary = {
        "removed_txt": removed_txt,
        "removed_xlsx_md": removed_xlsx_md,
        "removed_locks": removed_locks,
        "removed_empty_dirs": removed_empty_dirs,
        "remaining_stubs": remaining_stubs,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

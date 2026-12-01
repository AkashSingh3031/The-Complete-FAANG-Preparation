#!/usr/bin/env python3
"""
Rewrite all self-referential GitHub URLs (master branch, encoded %5D/%20 paths)
and relative Markdown links across all .md files using scripts/_migration_map.json.
Handles parentheses inside URLs (e.g. `(OOP)`, `_001)_`) and nested badge links `[![...](...)](...)`.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.parse import unquote

from migrate_repo import map_path  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
MAP_DATA = json.loads((ROOT / "scripts" / "_migration_map.json").read_text(encoding="utf-8"))
OLD_TO_NEW: dict[str, str] = MAP_DATA["moves"]
RETIRED: set[str] = {r[0] for r in MAP_DATA.get("retired", [])}
NEW_TO_OLD: dict[str, str] = {}
for old, new in OLD_TO_NEW.items():
    if old not in MAP_DATA.get("dedup_redirect", {}):
        NEW_TO_OLD[new] = old

DIR_MAP: dict[str, str] = {}
for old, new in OLD_TO_NEW.items():
    old_p = Path(old)
    new_p = Path(new)
    for i in range(1, len(old_p.parts)):
        od = "/".join(old_p.parts[:i])
        if len(old_p.parts) - i <= len(new_p.parts):
            nd = "/".join(new_p.parts[: len(new_p.parts) - (len(old_p.parts) - i)])
            if od not in DIR_MAP and nd:
                DIR_MAP[od] = nd

# Explicit directory overrides for known top-level/renamed dirs
DIR_MAP.update({
    "2]. Technical Subjects/0]. Object Oriented Programming (OOP)": "content/cs-fundamentals/oops-and-concurrency",
    "2]. Technical Subjects/1]. Operating System (OS)": "content/cs-fundamentals/operating-systems",
    "2]. Technical Subjects/2]. Database Management System (DBMS)": "content/cs-fundamentals/dbms-and-sql",
    "2]. Technical Subjects/3]. Structured Query Language (SQL)": "content/cs-fundamentals/dbms-and-sql/sql",
    "2]. Technical Subjects/4]. Computer Network (CN)": "content/cs-fundamentals/computer-networks",
    "4]. Projects/Internet of Things (IOT)": "content/projects/iot-and-desktop/iot",
    "1]. DSA + CP/2]. Competitive Programming/15]. Sphere Online Judge (SPOJ)": "content/competitive-programming/spoj",
    "1]. DSA + CP/2]. Competitive Programming/18]. Australian  Maths Trust (AMT)": "content/competitive-programming/amt",
    "1]. DSA + CP/2]. Competitive Programming/01]. Google/1]. Code Jam": "content/competitive-programming/legacy-archive/google-competitions/1-code-jam",
    "1]. DSA + CP/2]. Competitive Programming/01]. Google/2]. Hash Code": "content/competitive-programming/legacy-archive/google-competitions",
    "1]. DSA + CP/2]. Competitive Programming/01]. Google/3]. Kick Start": "content/competitive-programming/legacy-archive/google-competitions/3-kick-start",
    "1]. DSA + CP/2]. Competitive Programming/03]. LeetCode/3]. Study Plan": "content/competitive-programming/leetcode",
    "1]. DSA + CP/2]. Competitive Programming/03]. LeetCode/4]. Explore Card": "content/competitive-programming/leetcode",
    "1]. DSA + CP/1]. DSA/FAANG Interview DSA Questions": "content/dsa/sheets/company-wise",
    "5]. Projects": "content/projects",
    "6]. Important Books and Resources": "content/resources",
    "7]. Behavioural Interview": "content/behavioral-and-career",
})


V2_ALIASES = {
    "content/competitive-programming/work-tech": "content/competitive-programming/work-at-tech",
}


def normalize_legacy_typos(p: str) -> str:
    p = p.replace("3]. 3]. 450 DSA by ( Love Babbar Bhaiya )", "3]. 450 DSA by Love Babbar")
    p = p.replace("3]. 450 DSA by ( Love Babbar Bhaiya )", "3]. 450 DSA by Love Babbar")
    if p.startswith("1]. DSA/"):
        p = "1]. DSA + CP/" + p
    return p


def resolve_repo_target(decoded_path: str) -> str | None:
    decoded_path = decoded_path.strip("/")
    if not decoded_path:
        return "README.md"

    # v2 paths renamed again after the first migration pass (see finish_migration.py)
    for stale, current in V2_ALIASES.items():
        if decoded_path == stale or decoded_path.startswith(stale + "/"):
            decoded_path = current + decoded_path[len(stale):]

    variants = [decoded_path, normalize_legacy_typos(decoded_path)]
    for cand_p in variants:
        if cand_p in OLD_TO_NEW:
            return OLD_TO_NEW[cand_p]
        if cand_p in RETIRED:
            return "MIGRATION_MAP.md"
        if (ROOT / cand_p).exists():
            return cand_p
        if cand_p in DIR_MAP and (ROOT / DIR_MAP[cand_p]).exists():
            return DIR_MAP[cand_p]
        if "Striver Series" in cand_p:
            fuzzy = re.sub(r"Day-0*(\d+)\s*\(", lambda mm: f"{int(mm.group(1)):02d}]. Day-{int(mm.group(1))} (", cand_p)
            if fuzzy in OLD_TO_NEW:
                return OLD_TO_NEW[fuzzy]
        try:
            mapped, _ = map_path(cand_p)
            if mapped and (ROOT / mapped).exists():
                return mapped
        except Exception:
            pass

    # Fallback: walk up parent directories
    parent = str(Path(variants[-1]).parent)
    while parent and parent != ".":
        if parent in DIR_MAP and (ROOT / DIR_MAP[parent]).exists():
            return DIR_MAP[parent]
        try:
            mapped, _ = map_path(parent + "/README.md")
            mp = str(Path(mapped).parent) if mapped else None
            if mp and (ROOT / mp).exists():
                return mp
        except Exception:
            pass
        parent = str(Path(parent).parent)

    return None


def make_rel(from_file: Path, target_repo_path: str, anchor: str = "") -> str:
    rel = os.path.relpath(ROOT / target_repo_path, from_file.parent).replace(os.sep, "/")
    return f"{rel}#{anchor}" if anchor else rel


GH_SELF_RE = re.compile(
    r"^https?://github\.com/(?:AkashSingh3031|Wenodh)/The-Complete-FAANG-Preparation"
    r"(?:/(?:tree|blob|raw)/(?:master|main|wenodh)/([^#?]+))?(?:#(.+))?$"
)

HTML_ATTR_RE = re.compile(r"""((?:href|src)\s*=\s*["'])([^"']+)(["'])""", re.IGNORECASE)


def rewrite_target(raw_target: str, current_file: Path, old_file_dir: Path | None) -> tuple[str, bool]:
    m = GH_SELF_RE.fullmatch(raw_target.strip())
    if m:
        subpath_enc, anchor = m.group(1), m.group(2) or ""
        if not subpath_enc:
            return make_rel(current_file, "README.md", anchor), True
        decoded = unquote(subpath_enc.split("?")[0])
        resolved = resolve_repo_target(decoded)
        if resolved:
            return make_rel(current_file, resolved, anchor), True
        return raw_target, False

    if raw_target.startswith(("http://", "https://", "#", "mailto:", "javascript:", "data:", "attachment:")):
        return raw_target, False

    path_part, anchor = (raw_target.split("#", 1) + [""])[:2]
    path_part = path_part.split("?", 1)[0]
    if not path_part:
        return raw_target, False
    decoded = unquote(path_part)

    cand = (ROOT / decoded.lstrip("/")) if decoded.startswith("/") else (current_file.parent / decoded).resolve()
    if cand.exists() and str(cand).startswith(str(ROOT)):
        return raw_target, False

    if old_file_dir is not None:
        old_target = os.path.normpath(str(old_file_dir / decoded)).replace(os.sep, "/")
        resolved = resolve_repo_target(old_target)
        if resolved:
            return make_rel(current_file, resolved, anchor), True

    resolved = resolve_repo_target(decoded.lstrip("/"))
    if resolved:
        return make_rel(current_file, resolved, anchor), True

    return raw_target, False


def rewrite_md_links_in_line(line: str, md_path: Path, old_dir: Path) -> tuple[str, int]:
    """Rewrite Markdown `[...](url)` links including nested `[![...](img)](url)` and balanced parens."""
    out = []
    i = 0
    n = len(line)
    count = 0
    while i < n:
        idx = line.find("](", i)
        if idx == -1:
            out.append(line[i:])
            break
        out.append(line[i : idx + 2])
        j = idx + 2
        depth = 1
        while j < n and depth > 0:
            ch = line[j]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth != 0:
            out.append(line[idx + 2 :])
            break
        inner = line[idx + 2 : j]
        # Handle optional title: url "title"
        target = inner.strip()
        suffix = ""
        if " " in target and not target.startswith("<"):
            parts = target.split(" ", 1)
            if parts[1].startswith(('"', "'")):
                target, suffix = parts[0], " " + parts[1]
        new_t, did = rewrite_target(target.strip("<>"), md_path, old_dir)
        if did:
            count += 1
            out.append(new_t + suffix + ")")
        else:
            out.append(inner + ")")
        i = j + 1
    return "".join(out), count


def main() -> None:
    md_files = sorted(
        p for p in ROOT.rglob("*.md")
        if ".git" not in p.parts and ".venv" not in p.parts and p.name not in {"MIGRATION_MAP.md", "AUDIT_REPORT.md"}
    )

    files_modified = 0
    links_rewritten = 0
    broken_after: list[tuple[str, int, str]] = []
    remaining_gh_self: list[tuple[str, int, str]] = []

    for md_path in md_files:
        rel_cur = str(md_path.relative_to(ROOT))
        old_rel = NEW_TO_OLD.get(rel_cur, rel_cur)
        old_dir = Path(old_rel).parent

        text = md_path.read_text(encoding="utf-8", errors="replace")
        new_lines = []
        changed = False

        for line_no, line in enumerate(text.splitlines(keepends=True), 1):
            orig = line

            def sub_html(mm: re.Match[str]) -> str:
                nonlocal links_rewritten
                prefix, target, suffix = mm.group(1), mm.group(2), mm.group(3)
                new_t, did = rewrite_target(target, md_path, old_dir)
                if did:
                    links_rewritten += 1
                return f"{prefix}{new_t}{suffix}"

            line = HTML_ATTR_RE.sub(sub_html, line)
            line, c2 = rewrite_md_links_in_line(line, md_path, old_dir)
            links_rewritten += c2
            if line != orig:
                changed = True
            new_lines.append(line)

        updated_text = "".join(new_lines)
        if changed:
            md_path.write_text(updated_text, encoding="utf-8")
            files_modified += 1

        # Verify zero broken relative links and check remaining self-repo blob/tree URLs
        for line_no, line in enumerate(updated_text.splitlines(), 1):
            if re.search(r"The-Complete-FAANG-Preparation/(?:tree|blob|raw)/|Wenodh/The-Complete-FAANG-Preparation", line):
                remaining_gh_self.append((rel_cur, line_no, line.strip()[:140]))
            for mm in HTML_ATTR_RE.finditer(line):
                tgt = mm.group(2).strip("<>")
                if not tgt or tgt.startswith(("http://", "https://", "#", "mailto:", "javascript:", "data:", "attachment:")):
                    continue
                rel_part = unquote(tgt.split("#")[0].split("?")[0])
                if not rel_part:
                    continue
                cand = (ROOT / rel_part.lstrip("/")) if rel_part.startswith("/") else (md_path.parent / rel_part).resolve()
                if not cand.exists():
                    broken_after.append((rel_cur, line_no, tgt))
            # Also check markdown links
            idx = 0
            while True:
                pos = line.find("](", idx)
                if pos == -1:
                    break
                j = pos + 2
                depth = 1
                while j < len(line) and depth > 0:
                    if line[j] == "(":
                        depth += 1
                    elif line[j] == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                if depth == 0:
                    tgt = line[pos + 2 : j].strip().split(" ")[0].strip("<>")
                    if tgt and not tgt.startswith(("http://", "https://", "#", "mailto:", "javascript:", "data:", "attachment:")):
                        rel_part = unquote(tgt.split("#")[0].split("?")[0])
                        if rel_part:
                            cand = (ROOT / rel_part.lstrip("/")) if rel_part.startswith("/") else (md_path.parent / rel_part).resolve()
                            if not cand.exists():
                                broken_after.append((rel_cur, line_no, tgt))
                idx = pos + 2

    print(f"Markdown files scanned: {len(md_files)}")
    print(f"Markdown files modified: {files_modified}")
    print(f"Total links rewritten: {links_rewritten}")
    print(f"Broken relative links remaining: {len(broken_after)}")
    for b in broken_after[:30]:
        print("  BROKEN:", b)
    print(f"Remaining self-repo blob/tree URLs: {len(remaining_gh_self)}")
    for r in remaining_gh_self[:30]:
        print("  SELF-URL:", r)


if __name__ == "__main__":
    main()

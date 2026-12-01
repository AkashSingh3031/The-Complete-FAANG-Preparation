#!/usr/bin/env python3
"""
Restore platform-mandated folder names that the `[a-z0-9-]` rule broke (idempotent).

Xcode identifies bundles by folder extension (`.xcodeproj`, `.xcassets`,
`.xcdatamodeld`, `.docc`, ...) and `project.pbxproj` references group folders by
their exact original names; Gradle discovers instrumented tests only in
`src/androidTest`. Inside the project roots listed in PLATFORM_ROOTS every
folder therefore gets its original v1 name back (taken from the migration map).
The project root folders themselves, and all file names, stay URL-safe.

`scripts/platform_dir_exceptions.txt` is (re)written with every restored folder;
the verification gate treats exactly those paths as allowed exceptions.

Usage: python scripts/restore_platform_dirs.py [--apply]
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from finish_migration import write_migration_map

ROOT = Path(__file__).resolve().parent.parent
MAP_JSON = ROOT / "scripts" / "_migration_map.json"
EXCEPTIONS = ROOT / "scripts" / "platform_dir_exceptions.txt"

# v2 project root -> v1 project root
PLATFORM_ROOTS = {
    "content/projects/mobile/ios-application/favouriteplaces": "4]. Projects/Mobile Development/IOS Application/FavouritePlaces",
    "content/projects/mobile/android-application-java/weather-application": None,  # v1 root resolved from the map
}


def find_old_root(moves: dict[str, str], new_root: str) -> str:
    depth = len(Path(new_root).parts)
    for old, new in moves.items():
        if new.startswith(new_root + "/"):
            rel_len = len(Path(new).parts) - depth
            return "/".join(Path(old).parts[: len(Path(old).parts) - rel_len])
    raise SystemExit(f"No map entries under {new_root}")


def main() -> None:
    apply = "--apply" in sys.argv
    data = json.loads(MAP_JSON.read_text(encoding="utf-8"))
    moves: dict[str, str] = data["moves"]
    dedup = data["dedup_redirect"]

    # current dir path -> restored dir path (same parent chain, original last segment)
    wanted: dict[str, str] = {}
    file_moves: dict[str, str] = {}  # old v1 path -> restored v2 path
    for new_root, old_root in PLATFORM_ROOTS.items():
        old_root = old_root or find_old_root(moves, new_root)
        for old, new in moves.items():
            if old in dedup or not old.startswith(old_root + "/") or not new.startswith(new_root + "/"):
                continue
            old_rel = Path(old).relative_to(old_root).parts
            new_rel = Path(new).relative_to(new_root).parts
            if len(old_rel) != len(new_rel):
                raise SystemExit(f"Depth mismatch: {old} -> {new}")
            restored_dirs = list(old_rel[:-1])
            file_moves[old] = "/".join([new_root, *restored_dirs, new_rel[-1]])
            for i in range(len(restored_dirs)):
                cur = "/".join([new_root, *new_rel[: i + 1]])
                res = "/".join([new_root, *restored_dirs[: i + 1]])
                if Path(cur).name != Path(res).name:
                    wanted[cur] = res

    # A folder still needs renaming if its current (lower-case) spelling is what is on disk.
    def on_disk_name(path: Path) -> str | None:
        parent = path.parent
        if not parent.is_dir():
            return None
        names = {e.name for e in parent.iterdir()}
        return path.name if path.name in names else None

    todo = []
    for cur, res in wanted.items():
        # after deeper/shallower renames the parent chain may already be restored
        res_parent = ROOT / Path(res).parent
        if on_disk_name(res_parent / Path(res).name) is None and (res_parent / Path(cur).name).exists():
            todo.append((str((res_parent / Path(cur).name).relative_to(ROOT)), res))
        elif on_disk_name(ROOT / cur) is not None and on_disk_name(ROOT / res) is None:
            todo.append((cur, res))

    print(f"Platform folders with a different original name: {len(wanted)}")
    print(f"Folders still to restore: {len(todo)}")
    for cur, res in sorted(wanted.items()):
        print(f"  {Path(cur).name} -> {Path(res).name}   ({Path(res).parent})")

    if apply:
        # shallowest first, recomputing each source path under already-restored parents
        for cur, res in sorted(wanted.items(), key=lambda kv: len(Path(kv[1]).parts)):
            src = Path(res).parent / Path(cur).name
            if on_disk_name(ROOT / res) is not None:
                continue  # already restored
            if on_disk_name(ROOT / src) is None:
                raise SystemExit(f"Cannot find {src} to restore")
            tmp = str(src) + "--restore-tmp"
            # two steps so case-only renames work on case-insensitive filesystems
            subprocess.run(["git", "mv", "--", str(src), tmp], cwd=ROOT, check=True)
            subprocess.run(["git", "mv", "--", tmp, res], cwd=ROOT, check=True)
        moves.update(file_moves)
        MAP_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        write_migration_map(data)

    restored = sorted(set(wanted.values()))
    if apply:
        EXCEPTIONS.write_text(
            "# Folders exempt from the [a-z0-9-] rule: names mandated by Xcode / Gradle.\n"
            "# Generated by scripts/restore_platform_dirs.py - do not edit by hand.\n" + "\n".join(restored) + "\n",
            encoding="utf-8",
        )
        missing = [m for m in moves.values() if any(m.startswith(r + "/") for r in PLATFORM_ROOTS) and not (ROOT / m).is_file()]
        print(f"Restored folders recorded as exceptions: {len(restored)}")
        print(f"Map entries under platform roots that do not exist on disk: {len(missing)}")
        if missing:
            sys.exit(1)


if __name__ == "__main__":
    main()

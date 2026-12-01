#!/usr/bin/env python3
"""
Validate every skill under skills/ against the Agent Skills specification
(https://agentskills.io/specification) plus this repository's own rules.

Specification rules checked:
  * skills/<name>/SKILL.md exists and starts with YAML frontmatter
  * name: 1-64 chars, lowercase a-z 0-9 and hyphens, no leading/trailing hyphen, no "--",
    equal to the directory name
  * description: 1-1024 chars
  * compatibility (optional): 1-500 chars
  * metadata (optional): a map from string keys to string values
  * SKILL.md under 500 lines

Repository rules checked:
  * license, compatibility and metadata are present (required here, optional in the spec)
  * the description says when to use the skill ("Use when ...")
  * every relative link in SKILL.md resolves inside the skill and is one level deep
  * only the standard sub-directories exist (references/, scripts/, assets/) and none is empty
  * Python scripts compile and print usage with no arguments without crashing; JSON assets parse
  * Mermaid templates (*.mmd) start with a diagram type
  * no placeholder text; size limits of the MCP skills extension (512 files, 16 MiB per skill)
  * generated assets are in sync with their sources (scripts/sync_skill_assets.py --check)

Usage: python scripts/validate_skills.py [--expect N]
Exit code 1 if any problem is found.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_DIRS = {"references", "scripts", "assets"}
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
DIAGRAMS = ("flowchart", "graph", "sequenceDiagram", "classDiagram", "stateDiagram", "erDiagram")
PLACEHOLDER_RE = re.compile(r"\bTODO\b|\bTBD\b|coming soon|lorem ipsum|to be (?:authored|populated)", re.I)
MAX_FILES, MAX_BYTES = 512, 16 * 1024 * 1024

problems: list[str] = []


def fail(skill: str, msg: str) -> None:
    problems.append(f"{skill}: {msg}")


def parse_frontmatter(text: str) -> tuple[dict | None, str]:
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    try:
        data = yaml.safe_load(text[4:end])
    except yaml.YAMLError:
        return None, text
    return (data if isinstance(data, dict) else None), text[end + 4:]


def validate(skill_dir: Path) -> None:
    name = skill_dir.name
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        fail(name, "SKILL.md is missing")
        return
    text = md.read_text(encoding="utf-8")
    front, body = parse_frontmatter(text)
    if front is None:
        fail(name, "SKILL.md must start with valid YAML frontmatter between --- lines")
        return

    unknown = set(front) - ALLOWED_KEYS
    if unknown:
        fail(name, f"unknown frontmatter keys: {sorted(unknown)}")
    n = front.get("name")
    if not isinstance(n, str) or not (1 <= len(n) <= 64) or not NAME_RE.match(n):
        fail(name, "name must be 1-64 chars of a-z, 0-9 and single hyphens, not starting or ending with a hyphen")
    elif n != name:
        fail(name, f"name {n!r} must equal the directory name")
    desc = front.get("description")
    if not isinstance(desc, str) or not (1 <= len(desc) <= 1024):
        fail(name, "description must be a string of 1-1024 characters")
    elif "use when" not in desc.lower():
        fail(name, "description should say when to use the skill ('Use when ...')")
    if not isinstance(front.get("license"), str) or not front["license"].strip():
        fail(name, "license is required in this repository")
    comp = front.get("compatibility")
    if not isinstance(comp, str) or not (1 <= len(comp) <= 500):
        fail(name, "compatibility is required here and must be 1-500 characters")
    meta = front.get("metadata")
    if not isinstance(meta, dict) or not meta:
        fail(name, "metadata is required here and must be a non-empty map")
    elif not all(isinstance(k, str) and isinstance(v, str) for k, v in meta.items()):
        fail(name, "metadata must map string keys to string values (quote numbers and versions)")

    lines = text.count("\n") + 1
    if lines >= 500:
        fail(name, f"SKILL.md has {lines} lines; keep it under 500")
    if len(body.strip()) < 200:
        fail(name, "SKILL.md body is too short to be useful")

    for target in re.findall(r"\]\(([^)\s]+)\)", body):
        if re.match(r"[a-z]+://|#|mailto:", target):
            continue
        path = target.split("#", 1)[0]
        resolved = (skill_dir / path).resolve()
        if not resolved.is_file() or skill_dir.resolve() not in resolved.parents:
            fail(name, f"SKILL.md links to a missing file or one outside the skill: {target}")
        elif len(Path(path).parts) > 2:
            fail(name, f"file references must be one level deep from SKILL.md: {target}")

    files = [p for p in skill_dir.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    if len(files) > MAX_FILES:
        fail(name, f"{len(files)} files; the limit is {MAX_FILES}")
    total = sum(p.stat().st_size for p in files)
    if total > MAX_BYTES:
        fail(name, f"{total} bytes; the limit is {MAX_BYTES}")
    for child in skill_dir.iterdir():
        if child.name == "__pycache__":
            continue
        if child.is_dir():
            if child.name not in ALLOWED_DIRS:
                fail(name, f"unexpected directory {child.name}/ (use references/, scripts/ or assets/)")
            elif not any(p.is_file() for p in child.rglob("*") if "__pycache__" not in p.parts):
                fail(name, f"{child.name}/ is empty")
        elif child.name != "SKILL.md":
            fail(name, f"unexpected top-level file {child.name}")

    referenced = set(re.findall(r"\]\(([^)\s#]+)", body)) | set(re.findall(r"(?:scripts|assets|references)/[\w.\-]+", body))
    for p in files:
        rel = p.relative_to(skill_dir).as_posix()
        if p.suffix == ".py":
            try:
                compile(p.read_text(encoding="utf-8"), str(p), "exec")
            except SyntaxError as exc:
                fail(name, f"{rel}: syntax error: {exc}")
                continue
            run = subprocess.run([sys.executable, str(p)], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
            if "Traceback" in run.stderr:
                fail(name, f"{rel}: crashes when run with no arguments")
            elif "usage" not in (run.stdout + run.stderr).lower():
                fail(name, f"{rel}: should print usage when run with no arguments")
        elif p.suffix == ".json":
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                fail(name, f"{rel}: invalid JSON: {exc}")
        elif p.suffix == ".mmd":
            first = next((ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()), "")
            if not first.startswith(DIAGRAMS):
                fail(name, f"{rel}: must start with a Mermaid diagram type")
        if p.suffix in {".md", ".mmd"} and PLACEHOLDER_RE.search(p.read_text(encoding="utf-8")):
            fail(name, f"{rel}: contains placeholder text")
        if rel != "SKILL.md" and rel not in referenced and p.name not in " ".join(referenced):
            fail(name, f"{rel}: not referenced from SKILL.md (the agent would never find it)")


def main() -> int:
    if not SKILLS.is_dir():
        print("skills/ directory not found")
        return 1
    dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for d in dirs:
        if not NAME_RE.match(d.name) or len(d.name) > 64:
            fail(d.name, "directory name must be lowercase [a-z0-9-], at most 64 characters")
        validate(d)
    sync = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_skill_assets.py"), "--check"], capture_output=True, text=True)
    if sync.returncode != 0:
        for line in sync.stdout.splitlines():
            if line.startswith("OUT OF DATE"):
                problems.append("generated asset " + line.lower())
    if "--expect" in sys.argv:
        want = int(sys.argv[sys.argv.index("--expect") + 1])
        if len(dirs) != want:
            problems.append(f"expected {want} skills, found {len(dirs)}")

    print(f"Skills validated: {len(dirs)}")
    for d in dirs:
        md = d / "SKILL.md"
        n_lines = md.read_text(encoding="utf-8").count("\n") + 1 if md.is_file() else 0
        n_files = sum(1 for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
        print(f"  {d.name:26s} SKILL.md {n_lines:3d} lines, {n_files:2d} files")
    for p in problems:
        print("  PROBLEM:", p)
    print(f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

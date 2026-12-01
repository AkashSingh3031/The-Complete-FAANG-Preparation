#!/usr/bin/env python3
"""Score a project README against the portfolio rubric (assets/readme-rubric.json).

Usage:
    python scripts/audit_readme.py path/to/README.md [--json]

The score is a checklist of what a reviewer looks for, detected by pattern matching.
It cannot judge whether the content is true or the project is good; use it to find
missing sections, then read references/portfolio-readme-rubric.md for the qualitative bar.
Exit code: 0 if the score is 70 or more, 1 otherwise, 2 on usage error.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RUBRIC = Path(__file__).resolve().parent.parent / "assets" / "readme-rubric.json"


def audit(text: str, rubric: dict) -> dict:
    lines = text.splitlines()
    headings = [re.sub(r"^#+\s*", "", ln).strip().lower() for ln in lines if re.match(r"#{1,6}\s", ln)]
    prose = re.sub(r"```.*?```", " ", text, flags=re.S)
    words = len(re.findall(r"\b\w+\b", prose))
    has_code = "```" in text or bool(re.search(r"^( {4}|\t)\S", text, re.M))
    results = []
    for c in rubric["criteria"]:
        kind = c.get("check")
        if kind == "intro":
            body = [ln.strip() for ln in lines[:20] if ln.strip() and not ln.lstrip().startswith(("#", "!", "<", "[!", "|", "-", "```"))]
            ok = any(len(ln.split()) >= 6 for ln in body)
        elif kind == "length":
            ok = c["min_words"] <= words <= c["max_words"]
        elif kind == "no_secrets":
            ok = not any(re.search(p, text) for p in c["none"])
        elif "heading" in c:
            ok = any(re.search(rf"\b(?:{p})\b", h) for p in c["heading"] for h in headings)
            if ok and c.get("requires_code_block"):
                ok = has_code
        else:
            ok = any(re.search(p, text, re.I) for p in c["any"])
        results.append({"id": c["id"], "title": c["title"], "weight": c["weight"], "passed": ok, "advice": None if ok else c["advice"]})
    score = sum(r["weight"] for r in results if r["passed"])
    return {"score": score, "max_score": sum(r["weight"] for r in results), "words": words, "criteria": results}


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not Path(args[0]).is_file():
        print(__doc__)
        return 2
    report = audit(Path(args[0]).read_text(encoding="utf-8", errors="replace"), json.loads(RUBRIC.read_text(encoding="utf-8")))
    if "--json" in sys.argv:
        print(json.dumps(report, indent=2))
    else:
        print(f"README score: {report['score']}/{report['max_score']}  ({report['words']} words)")
        for r in report["criteria"]:
            print(f"  [{'x' if r['passed'] else ' '}] {r['title']} ({r['weight']})")
        missing = [r for r in report["criteria"] if not r["passed"]]
        if missing:
            print("\nFix next, highest weight first:")
            for r in sorted(missing, key=lambda r: -r["weight"]):
                print(f"  - {r['title']}: {r['advice']}")
    return 0 if report["score"] >= 70 else 1


if __name__ == "__main__":
    sys.exit(main())

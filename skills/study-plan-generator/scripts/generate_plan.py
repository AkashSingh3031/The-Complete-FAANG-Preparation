#!/usr/bin/env python3
"""Generate a week-by-week study plan from assets/roadmap.json.

Usage:
    python scripts/generate_plan.py --level beginner|intermediate|experienced \
        --duration 2-week|4-week|12-week|6-month [--hours 10] [--json]

How the plan is built (deterministic, no randomness):
  * The level's milestones keep their order. Their native week spans are scaled
    proportionally onto the study weeks of the chosen duration.
  * About 15% of a plan of 4 weeks or more is reserved at the end for revision and
    timed mocks. A 2-week plan has no reserve.
  * When the duration is shorter than the roadmap, several milestones share a week and
    the plan is marked "compressed": it is a triage plan, not full coverage.
  * When it is longer, milestones stretch and every week gets a spaced-review slot.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROADMAP = Path(__file__).resolve().parent.parent / "assets" / "roadmap.json"
DURATIONS = {"2-week": 2, "4-week": 4, "12-week": 12, "6-month": 26}


def build_plan(roadmap: dict, level_id: str, duration: str, hours: int | None = None) -> dict:
    level = next((lv for lv in roadmap["levels"] if lv["id"] == level_id), None)
    if level is None:
        raise ValueError(f"unknown level {level_id!r}")
    if duration not in DURATIONS:
        raise ValueError(f"unknown duration {duration!r}; choose one of {sorted(DURATIONS)}")
    total = DURATIONS[duration]
    reserve = round(total * 0.15) if total >= 4 else 0
    study = total - reserve
    native = sum(m["weeks"][1] - m["weeks"][0] + 1 for m in level["milestones"])
    weeks = [{"week": w, "kind": "study", "milestones": [], "problems": [], "projects": [], "resources": []} for w in range(1, study + 1)]
    done = 0
    for m in level["milestones"]:
        span = m["weeks"][1] - m["weeks"][0] + 1
        start = min(study, math.floor(done / native * study) + 1)
        end = max(start, min(study, math.ceil((done + span) / native * study)))
        done += span
        for w in range(start, end + 1):
            slot = weeks[w - 1]
            slot["milestones"].append({"id": m["id"], "title": m["title"], "outcomes": m["outcomes"]})
            for key in ("problems", "projects", "resources"):
                for item in m.get(key, []):
                    if item not in slot[key]:
                        slot[key].append(item)
    for i, slot in enumerate(weeks):
        slot["review"] = "Re-solve, from a blank file, the problems first solved one and two weeks ago." if i else "No review yet: start a log of every problem you attempt."
    for w in range(study + 1, total + 1):
        weeks.append({
            "week": w, "kind": "revision", "milestones": [], "problems": [], "projects": [], "resources": [level["doc"]],
            "review": "Timed mock sessions; re-solve every problem you needed help with; rehearse stories and project walkthrough aloud.",
        })
    return {
        "level": level["id"],
        "title": level["title"],
        "duration": duration,
        "total_weeks": total,
        "hours_per_week": hours or level["hours_per_week"],
        "compressed": study < native,
        "coverage_note": (
            f"The full {level['id']} roadmap is {native} weeks. This plan compresses it into {study} study week(s): "
            "treat it as triage and prioritise the first outcome of each milestone."
            if study < native else
            f"The full {level['id']} roadmap is {native} weeks; this plan spreads it over {study} study weeks plus {reserve} for revision."
        ),
        "weeks": weeks,
        "exit_criteria": level["exit_criteria"],
    }


def main() -> int:
    argv = sys.argv[1:]

    def opt(name: str) -> str | None:
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else None

    level, duration = opt("--level"), opt("--duration")
    if not level or not duration:
        print(__doc__)
        return 2
    try:
        plan = build_plan(json.loads(ROADMAP.read_text(encoding="utf-8")), level, duration, int(opt("--hours")) if opt("--hours") else None)
    except ValueError as exc:
        print(f"error: {exc}")
        return 2
    if "--json" in argv:
        print(json.dumps(plan, indent=2))
        return 0
    print(f"{plan['title']} - {plan['duration']} plan, about {plan['hours_per_week']} hours/week")
    print(plan["coverage_note"])
    for w in plan["weeks"]:
        if w["kind"] == "revision":
            print(f"\nWeek {w['week']}: REVISION AND MOCKS\n  {w['review']}")
            continue
        print(f"\nWeek {w['week']}: " + "; ".join(m["title"] for m in w["milestones"]))
        for m in w["milestones"]:
            print(f"  goal: {m['outcomes'][0]}")
        if w["problems"]:
            print("  problems: " + ", ".join(w["problems"]))
        if w["projects"]:
            print("  projects: " + ", ".join(w["projects"]))
        print(f"  review: {w['review']}")
    print("\nYou are done when:")
    for c in plan["exit_criteria"]:
        print(f"  - {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

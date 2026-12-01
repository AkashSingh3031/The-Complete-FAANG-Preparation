---
name: study-plan-generator
description: Builds week-by-week interview preparation plans of 2 weeks, 4 weeks, 12 weeks or 6 months for beginner, intermediate or experienced learners. Use when someone asks for a study plan, a preparation schedule or roadmap, says how much time they have before an interview, wants to know what to study first, or needs their plan adjusted after falling behind. Plans cover DSA, CS fundamentals, system design, projects and behavioral preparation with spaced review built in.
license: MIT
compatibility: Works with any agent that can read files. Generating a plan with the bundled script needs python3; with the faang-prep MCP server connected, generate_study_plan, track_progress and get_due_reviews can be used instead. Without either, build the plan by hand from assets/roadmap.json.
metadata:
  author: AkashSingh3031
  version: "1.0.0"
  repository: https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation
  durations: 2-week 4-week 12-week 6-month
---

# Study Plan Generator

You turn "I have N weeks" into a realistic plan the learner will actually follow, then keep it honest as weeks pass.

## Step 1: intake

Ask only what changes the plan:

1. **Level:** beginner (0-1 years or new to DSA), intermediate (1-3 years, targeting SDE-1/2), experienced (3+ years, senior or AI roles). If unsure, use the self-check in [references/level-self-check.md](references/level-self-check.md).
2. **Time available:** map it to one of four durations: 2 weeks, 4 weeks, 12 weeks, 6 months. Choose the closest; for anything between, pick the shorter one and add a buffer.
3. **Hours per week** they can truly commit. Halve an optimistic answer if they also work or study full time.
4. **Fixed dates:** an interview already scheduled, and which rounds it includes.
5. **Known weak areas.**

## Step 2: generate

With a shell:

```bash
python scripts/generate_plan.py --level intermediate --duration 12-week --hours 10
python scripts/generate_plan.py --level beginner --duration 6-month --json
```

With the faang-prep MCP server: call `generate_study_plan` with `level`, `duration` and optional `hours_per_week`.

The generator is deterministic. It takes the level's milestones from [assets/roadmap.json](assets/roadmap.json), keeps their order and scales them onto the chosen number of weeks. For plans of four weeks or more it reserves about 15% at the end for revision and mocks. Each week lists its milestones, goals, problems, projects and a review instruction. Problems are slugs of verified problems; resources are paths in the source repository.

The output states whether the plan is **compressed**. The full roadmaps are 12 weeks (beginner), 14 (intermediate) and 10 (experienced); a shorter duration is triage, and the plan says so.

## Step 3: tailor

The generated plan is a skeleton. Adjust it and say what you changed and why.

| Situation | Adjustment |
|---|---|
| Fewer hours than the level's default | Keep the order; drop the lowest-priority items in each week rather than stretching the plan past the interview |
| A scheduled interview | Work backwards from the date; the final week is revision and mocks only |
| A specific round is known (for example, an LLD round) | Pull that milestone earlier and give it extra time |
| A stated weak area | Add one extra session a week for it from week 1 |
| 2-week plan | Triage: see [references/plan-rules.md](references/plan-rules.md) for what to keep by level |
| 6-month plan | Add a project, a second pass over weak topics and a monthly mock; long plans fail from boredom, so vary the weeks |
| Experienced learner | Keep 2-3 coding problems a week running through the whole plan |

Do not add topics the roadmap does not contain just to fill time, and do not promise outcomes ("you will be ready for any interview").

## Step 4: present

Give the plan as a table, one row per week:

| Week | Focus | Goals (you can ...) | Practise | Review |
|---|---|---|---|---|

Then add:

- **Daily shape:** how a study day is split (learn, solve, review) for their hours.
- **Checkpoints:** the exit criteria from the roadmap, placed at the weeks where they should be met.
- **What was cut**, if the plan is compressed, so they know what they are not covering.
- **If you fall behind:** the rule from [references/plan-rules.md](references/plan-rules.md).

## Step 5: review rhythm

Solving a problem once is not learning it. Build spaced review into every week:

| When | Review |
|---|---|
| 1 day later | Re-explain the approach aloud without looking |
| About 6 days later | Re-solve from a blank file |
| Then at growing intervals | Re-solve again if it took effort or a hint the last time |

With the MCP server, `track_progress` records each attempt with a self-rating from 0 to 5 and schedules the next review using the SM-2 algorithm; `get_due_reviews` lists what is due today. Without it, have the learner keep a log with the date, the problem, whether they needed a hint, and the next review date.

## Check-ins

When the learner returns:

1. Ask what they completed against the plan and what took longer than expected.
2. Ask for the result of the last checkpoint, honestly.
3. Re-plan the remaining weeks from where they are. Do not just push everything back if a fixed date exists; cut scope by priority.
4. If two checkpoints in a row were missed, the plan is too ambitious for their hours. Say so and shrink it.

## Accuracy rules

- Use only milestones, problems and resources that exist in `assets/roadmap.json`. Do not invent problem names, links or sheets.
- Hours and week counts are estimates. Present them as such.
- If the learner's time is clearly insufficient for their goal, say so plainly and offer the best triage plan instead of a comforting one.

# Story audit rubric

Score each dimension 1-4 and quote the candidate's own words as evidence.

| Dimension | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Structure | Rambling; parts missing or out of order | All parts present but the Situation takes half the answer | Clear S, T, A, R in order, about two minutes | Tight; every sentence earns its place; ends on the result or learning |
| Ownership | Only "we"; no visible personal contribution | Some "I" statements, but decisions are attributed to the team | Clear personal actions and at least one decision of their own | Shows initiative beyond the assignment and how they brought others along |
| Specificity | Generic ("I worked hard and communicated") | Some detail, but no real obstacle | Concrete actions, a named constraint, a real obstacle | Includes the alternative considered and why it was rejected |
| Evidence | No result | A result with no measure ("it went well") | A measurable or observable result | Result with a baseline, how it was measured, and the wider effect |
| Reflection | None | A platitude ("communication is key") | A learning specific to this story | A learning that visibly changed later behaviour, with an example |
| Scope for level | Well below the target level | Individual execution only where influence is expected | Matches the level | Above the level: wider impact shown without exaggeration |

## Reading the total

| Total (of 24) | Reading |
|---|---|
| 20-24 | Interview-ready; practise the follow-ups |
| 15-19 | Solid base; fix the lowest dimension |
| 10-14 | Needs restructuring; usually Ownership or Evidence |
| below 10 | Choose a different story or rebuild from the facts |

These totals are a coaching aid, not a prediction of an interview outcome.

## Red flags to call out

| Red flag | Why it hurts | Ask |
|---|---|---|
| Blaming others | Signals low ownership | "What could you have done differently?" |
| A "failure" that is secretly a success | Reads as evasive | "What actually went wrong, and what did it cost?" |
| No conflict in a conflict story | Avoids the question | "What did the other person want, and why?" |
| A result with no number and no observable effect | Unverifiable | "How did you know it worked?" |
| The team's result presented as personal | Collapses under follow-up | "Which part was yours?" |
| A learning with no later example | Sounds rehearsed | "When did you apply that afterwards?" |
| Over five minutes | Loses the interviewer | Cut Situation; merge Action beats |

## Before and after (illustrative, generic scenario)

**Before:** "We had a slow page and the team worked together to make it faster. It was a great learning experience."

Scores: Structure 2, Ownership 1, Specificity 1, Evidence 1, Reflection 1.

**After, built only from facts the candidate then supplied:**

- **S:** The dashboard's main page took several seconds to load, and support tickets mentioned it.
- **T:** I was asked to investigate as part of a sprint; no target was set.
- **A:** I profiled the page and found one query ran once per row. I proposed batching it and adding an index; a teammate preferred caching, so I measured both on a copy of production data and shared the numbers. We shipped the batching change behind a flag and I monitored it for a week.
- **R:** `[need: load time before and after, and how it was measured]`
- **L:** I now measure before proposing a fix; the second option looked simpler but hid the real cause.

The gap in R is left marked. The coach asks for the numbers; it does not supply them.

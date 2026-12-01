# STAR and CARL Frameworks

Behavioral questions ("Tell me about a time...") are answered with a true story from your own
experience. STAR and CARL are two ways of ordering that story so the interviewer hears the
evidence they need in about two minutes. This page explains both, when to use which, gives a
template, and ends with fully written example answers at three experience levels.

## STAR

| Letter | Part | What to say | Share of the answer |
|---|---|---|---|
| S | Situation | The context: team, system, what was at stake. Just enough for a stranger to follow | About 10-15% |
| T | Task | Your specific responsibility or goal in that situation | About 10% |
| A | Action | What **you** did, step by step, and why you chose that approach | About 60% |
| R | Result | What happened, quantified where possible, plus what it led to | About 15-20% |

STAR is the default. It suits questions about achievement: ownership, delivery, technical
judgement, influence, prioritisation, customer focus.

## CARL

| Letter | Part | What to say | Share of the answer |
|---|---|---|---|
| C | Context | The situation and your role in it, combined (STAR's S and T in one) | About 15% |
| A | Action | What you did, including the decision that turned out badly if this is a failure story | About 40% |
| R | Result | What happened, stated honestly, including the negative impact | About 15% |
| L | Learning | What you understood afterwards, what you changed, and where you have applied it since | About 30% |

CARL merges situation and task to make room for an explicit **Learning** step. In a failure or
growth story the learning is the point of the answer, so it gets a section of its own instead
of a closing sentence.

## When to use which

| Question type | Example | Use | Why |
|---|---|---|---|
| Achievement or delivery | "Tell me about a project you are proud of" | STAR | The result is the evidence |
| Technical judgement | "Describe a difficult trade-off you made" | STAR | The action and its reasoning carry the signal |
| Conflict | "Tell me about a disagreement with a colleague" | STAR, with a line of reflection | Resolution matters most; reflection shows maturity |
| Failure or mistake | "Tell me about a time you failed" | CARL | The interviewer is assessing what you learned |
| Feedback and growth | "Describe difficult feedback you received" | CARL | Change in behaviour is the evidence |
| Hindsight | "What would you do differently?" | CARL | The question is literally asking for the L |

If you are unsure, tell it as STAR and add one or two sentences of learning at the end. That
hybrid is never wrong.

## Story template

Fill this in for each story in your story bank. Write notes, not a script.

```text
Story name:
Themes it covers:            (for example: ownership, technical judgement)
Level and time:              (role you held, roughly when)

Context / Situation (2-3 sentences):
  - What was the team or system?
  - What was the problem and why did it matter?

Task (1 sentence):
  - What were you personally responsible for?

Actions (3-5 bullets, each starting with "I"):
  - What did you do first, and why?
  - What alternatives did you consider?
  - What was the hardest part, and how did you handle it?
  - Who did you have to convince or coordinate with?

Result (1-3 sentences):
  - What changed, with a number if you have one?
  - What happened next because of it?

Learning (1-3 sentences):
  - What would you do differently?
  - Where have you applied this since?

Likely follow-ups and my answers:
  -
```

## Common mistakes

| Mistake | Why it hurts | Fix |
|---|---|---|
| Saying "we" throughout | The interviewer cannot tell what you did | Use "I" for your actions; credit the team by name of role for theirs |
| Spending half the answer on the situation | No time left for the evidence | Cap the set-up at about twenty seconds |
| No result, or a vague one | The story has no point | State a measurable outcome, or an honest qualitative one |
| Inflated or invented numbers | Follow-up questions expose them | Use real figures; say "roughly" when estimating |
| A failure that is secretly a success | Reads as lacking self-awareness | Pick a real failure with a real cost and own your part |
| Blaming others | Signals low ownership | Describe the circumstances neutrally; focus on what you controlled |
| Hypothetical answers ("I would...") | The question asked what you did | Always answer with a specific past event |
| Reciting a memorised script | Sounds rehearsed and collapses under follow-ups | Memorise bullet points, not sentences |
| A story too small or too large for your level | Mismatch with the role you are interviewing for | Match scope to level (see the examples below) |
| Running past three minutes | The interviewer has less time for other signals | Practise with a timer; stop after the result and let them ask |

## Scope by level

The same framework is used at every level. What changes is the scope the interviewer expects.

| Level | Typical scope of a strong story | What is being looked for |
|---|---|---|
| Junior (0-2 YOE) | A task or feature, a bug, an internship or university project | Learning speed, reliability, asking for help well, ownership of your own work |
| Mid (2-5 YOE) | A project or service owned end to end, coordination with one or two other teams | Independent delivery, sound trade-offs, raising issues early, helping juniors |
| Senior / Staff (5+ YOE) | Multi-team or organisation-wide outcomes, ambiguous problems, technical direction | Setting direction, influence without authority, multiplying others, business impact |

## Example answers

All nine stories below are **generic illustrative scenarios** written for this guide. They do
not describe any real company, product or person, and every number in them is illustrative.
Use them to study structure and scope, then write your own from your real experience. Never
present someone else's story as yours.

### Junior (0-2 YOE)

#### Junior example 1 (STAR): ownership of a recurring test failure

**Question:** Tell me about a time you took ownership of a problem nobody asked you to fix.

**Situation.** In my first year as an engineer on a small web team, our continuous integration
pipeline had a test suite that failed intermittently. People had got used to pressing "re-run"
until it passed.

**Task.** Nobody was assigned to it. I had been blocked by it three times in one week, so I
decided to find out why it was failing rather than keep re-running it.

**Action.** I started by collecting data: I went through the last month of pipeline runs and
listed which tests had failed and passed on retry. Most of the failures came from four tests in
the same module. I read those tests and found they all depended on a shared test database that
was not reset between tests, so the result depended on execution order. I wrote a small script
that reproduced the failure by running the tests in a fixed order, which proved the cause. I
then proposed the fix to my team lead, giving each test its own isolated data, and asked for a
review because I had not changed test infrastructure before. After her feedback I made the
change and added a note to our contributing guide about test isolation.

**Result.** Over the following month the intermittent failure rate in that suite dropped from
roughly one run in five to almost none (illustrative figures). The team stopped re-running
pipelines as a habit, and my lead asked me to do the same analysis on another suite.

#### Junior example 2 (CARL): a mistake in a database migration

**Question:** Tell me about a mistake you made.

**Context.** About eight months into my first job I was given a small task: add a non-null
column to a table used by our order service and deploy it.

**Action.** I wrote the migration and tested it on my machine, where the table had a few dozen
rows. I did not check the size of the table in production or ask how migrations were normally
rolled out. I merged it on a weekday afternoon. In production the table was large, the
migration locked it while it backfilled the column, and requests to the order service timed
out. When I saw the alerts, I told my team in the incident channel straight away that my
migration was the likely cause, and a senior engineer helped me cancel and revert it.

**Result.** Orders failed for about ten minutes (illustrative). Nothing was lost, but it was a
customer-facing outage that I caused.

**Learning.** I had treated "works on my machine" as "safe to ship". Afterwards I wrote up the
incident and worked with the senior engineer on a migration checklist: check table size, add
the column as nullable first, backfill in batches, then add the constraint. I added a check to
our pipeline that flags migrations on large tables for manual review. Since then I test every
schema change against production-sized data, and I ask about the rollout process before the
first time I do something new.

#### Junior example 3 (STAR): disagreement in a code review

**Question:** Tell me about a time you disagreed with a teammate.

**Situation.** I had implemented a feature that fetched user preferences, and a more
experienced teammate reviewing my pull request asked me to replace my approach with a caching
layer he had in mind.

**Task.** I thought the cache was unnecessary for our traffic and would add complexity, but he
had far more experience with the system than I did. I needed to either be convinced or make my
case properly.

**Action.** Instead of arguing in review comments, I asked him for fifteen minutes to talk it
through. I first asked what problem he was worried about; it turned out he had seen that
endpoint become slow in the past. I then measured the actual latency and call volume of my
implementation in our staging environment and shared the numbers. They showed the endpoint was
well within our target at current load. I suggested a compromise: ship without the cache, add
a latency alert on the endpoint, and write down the caching design in a ticket so it could be
added quickly if the alert fired.

**Result.** He agreed and approved the change. The alert has not fired in the months since
(illustrative), and we avoided maintaining a cache we did not need. I also learned the history
of that endpoint, which I would not have found from the code.

### Mid (2-5 YOE)

#### Mid example 1 (STAR): prioritisation under a fixed deadline

**Question:** Tell me about a time you had to cut scope to meet a deadline.

**Situation.** I was the lead engineer for a new export feature that a group of business
customers had been promised by the end of the quarter. Four weeks before the date, my estimate
of the remaining work was about seven weeks.

**Task.** I owned delivery. I had to either find a way to meet the date or tell the product
manager early enough that she could reset expectations.

**Action.** I broke the remaining work into individual capabilities and, with the product
manager, went through which ones customers had explicitly asked for. I pulled the support
tickets behind the request and found that almost all of them needed one export format; the
other two formats and the scheduling option were our own additions. I proposed a first release
with the single format and manual export only, and wrote a one-page plan showing what was in,
what was deferred and why. I also identified the riskiest technical piece, exports of very
large accounts, and built that first, so that if it went wrong we would know in week one
rather than week four. I shared progress weekly with the customer-facing team so nothing came
as a surprise.

**Result.** We shipped the reduced scope three days before the deadline. In the first month
the deferred formats were requested by only a handful of customers (illustrative), and we
delivered scheduling the following quarter with a better design informed by real usage.

#### Mid example 2 (CARL): a launch without a rollback plan

**Question:** Tell me about a time a project did not go as planned.

**Context.** I led the migration of our notification service from one message queue to
another. It was my first time leading a migration, with two other engineers on the project.

**Action.** I planned a single cutover during a low-traffic window. We had tested the new
path in staging and I was confident, so I did not build a way to run both paths side by side
or to switch back quickly. During the cutover, a message format difference that staging data
had not exercised caused a subset of notifications to be dropped. Reverting meant redeploying
the old configuration and replaying messages by hand, which took most of the night. I led the
recovery, kept stakeholders updated every thirty minutes, and wrote the incident review the
next day.

**Result.** About two percent of notifications were delayed by several hours (illustrative)
and my team lost a night. The migration was completed two weeks later than planned.

**Learning.** My mistake was treating the migration as a deployment rather than as a risky
change that needed a reversible path. For the second attempt I ran both queues in parallel,
compared outputs automatically, and moved traffic in steps of a few percent with a switch to
go back in under a minute. That attempt had no customer impact. I now write the rollback plan
before the rollout plan for any migration, and I have reviewed two other teams' migration
plans using the same checklist.

#### Mid example 3 (STAR): influencing another team

**Question:** Tell me about a time you needed something from a team that had other priorities.

**Situation.** My team's service depended on an internal authentication library owned by a
platform team. A limitation in it forced every client to make an extra network call, which
added noticeable latency to our most-used endpoint.

**Task.** I wanted the platform team to change the library. They had a full roadmap and no
obligation to prioritise my request.

**Action.** I began by finding out what the platform team's own goals were for the quarter;
reducing the load on their token service was one of them. I measured how many extra calls the
limitation caused across all client teams, not just mine, using existing request logs, and
showed that fixing it would remove a meaningful share of the traffic to their service. I wrote
a short proposal framed around their goal, with the data, and offered to implement the change
myself under their review so that the cost to them was review time only. I presented it at
their weekly planning meeting and incorporated two design changes their lead asked for.

**Result.** They accepted the proposal. I implemented it over two weeks, they reviewed and
released it, and our endpoint's median latency fell by about a fifth while calls to their
token service dropped by roughly a third (illustrative). Two other client teams adopted the
change within the month.

### Senior / Staff (5+ YOE)

#### Senior example 1 (STAR): driving an organisation-wide reliability change

**Question:** Tell me about a time you drove a change beyond your own team.

**Situation.** As a senior engineer in a product organisation of about ten teams, I noticed
that several of our recent incidents shared a cause: services calling each other without
timeouts or retry limits, so one slow dependency cascaded into wide outages. Each team had
fixed its own incident locally, and nobody owned the pattern.

**Task.** I was not asked to solve this and had no authority over the other teams. I decided
it was the highest-leverage reliability problem we had and took it on.

**Action.** I first made the problem visible: I reviewed the previous two quarters of incident
reports, classified them by cause, and showed that a clear plurality were cascading failures
of this kind. I shared that analysis with the engineering managers and asked for one engineer
from each of three interested teams to form a working group. Together we wrote a short
standard for timeouts, retries with budgets, and circuit breaking, and, more importantly,
built it into the shared service client library so that the safe behaviour was the default
rather than something each team had to remember. I piloted it on my own team's services
first and published the before-and-after results from a failure-injection test. For rollout,
I avoided a mandate; instead I added a dashboard showing each service's adoption, offered
office hours, and paired with the two teams that had the most complex call patterns.

**Result.** Within two quarters, most services in the organisation had adopted the library
defaults, and incidents classified as cascading failures fell from several per quarter to one
(illustrative). The standard was later adopted by a neighbouring organisation, and the
working group continued as the owner of the shared client library.

#### Senior example 2 (CARL): a technical direction that had to be reversed

**Question:** Tell me about a significant technical decision you got wrong.

**Context.** As the technical lead for a group of four teams, I proposed and championed
splitting a large shared service into many small services, expecting it to let teams deploy
independently. I wrote the design, won approval, and three teams began the work.

**Action.** I drove the decomposition along boundaries that looked clean on a diagram. I did
not spend enough time validating those boundaries against how the data was actually read and
written, and I discounted concerns from two engineers who said the domains were more coupled
than the design assumed. Six months in, most features needed coordinated changes across
several of the new services, deploys had become slower rather than faster, and on-call load
had risen. I gathered the evidence, including lead-time and incident data, told my director
plainly that the direction I had set was not working, and proposed consolidating the most
tightly coupled services back into two larger ones.

**Result.** We spent roughly a quarter on consolidation (illustrative), which was real cost
that I was responsible for. After it, lead time for changes returned to below where it had
started and on-call pages dropped.

**Learning.** I had optimised for an architecture I believed in rather than for the measured
problem, and I had not created a cheap way to be proven wrong. I now require a design of that
size to state the metric it is meant to improve, a checkpoint date at which we review that
metric, and the criteria for stopping. I also seek out the strongest objection before a
decision rather than after: for my next large proposal I asked one of the engineers who had
raised those concerns to write the case against it, and we changed the plan because of what
she found.

#### Senior example 3 (STAR): mentoring an engineer into a lead role

**Question:** Tell me about a time you developed someone on your team.

**Situation.** A mid-level engineer on my team was technically strong and wanted to grow into
a senior role, but she had never led a project and tended to stay quiet in design discussions.
At the same time I was the default lead for every significant project, which made me a
bottleneck.

**Task.** I wanted her to be able to lead a project end to end, both for her growth and so
that the team did not depend on me.

**Action.** I asked what she wanted and where she felt least confident; it was running design
discussions and handling disagreement with more senior engineers. I gave her the lead on a
well-scoped project with real consequences, a rewrite of our import pipeline, and told the
team and stakeholders that she was the decision-maker. I agreed with her in advance how I
would support her: I reviewed her design document privately before it went to the wider
group, we rehearsed the review meeting once, and in the meeting I deliberately stayed quiet
and redirected questions addressed to me back to her. We held a short weekly session where
she brought the hardest decision of the week and I asked questions instead of giving answers.
When the project hit a schedule risk, I let her propose and communicate the trade-off herself.

**Result.** She delivered the project on the revised schedule, and the new pipeline cut import
failures substantially (illustrative). She led the next project without my involvement, was
promoted in the following review cycle, and began mentoring a new graduate using the same
weekly format. My own time on project leadership dropped enough to take on cross-team work.

## Practice checklist

- [ ] Every story has a one-sentence takeaway you could say first if interrupted.
- [ ] Actions use "I" and include at least one decision and the reason for it.
- [ ] Every result has a number or an honest qualitative outcome.
- [ ] Every failure story has a learning you can show you applied later.
- [ ] Each story is under about two and a half minutes when spoken.
- [ ] You have answers ready for "What would you do differently?" on every story.

Next: map your stories to the [question bank](question-bank.md), then to the
[Amazon Leadership Principles](amazon-leadership-principles.md) if you are interviewing there.

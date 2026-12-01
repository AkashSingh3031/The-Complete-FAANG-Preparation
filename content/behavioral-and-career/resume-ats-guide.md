# Resume and ATS Guide

A resume has one job: to get you an interview. It is read twice, first by software that
extracts its text (an applicant tracking system, or ATS) and then by a person who typically
skims it quickly. This guide covers a structure that survives both readers, a formula for
bullet points, worked rewrites, and a final checklist.

## 1. One-page structure

One page is the norm for students and for engineers with up to roughly ten years of
experience. A second page is reasonable only when it is filled with relevant, recent work.
Whatever the length, the top third of page one must make the case on its own.

Order the sections so the strongest evidence comes first.

| Order | Section | Contents | Notes |
|---|---|---|---|
| 1 | Header | Name, email, phone, city and country, links to code profile and professional profile | No photo, date of birth or full postal address unless local convention requires them |
| 2 | Summary (optional) | Two lines: role, years of experience, main strengths | Skip it if it only repeats what follows; useful for career changers and senior engineers |
| 3 | Experience | Reverse chronological; company, title, location, dates; 3-5 bullets per role | Most space goes to the most recent and most relevant role |
| 4 | Projects | Two or three, each with what it does, the technology and a result or link | Essential for students; optional once you have several years of experience |
| 5 | Education | Degree, institution, graduation year; grades if strong and recent | Moves above Experience for students and new graduates |
| 6 | Skills | Languages, frameworks, tools, grouped by category | Only what you could be interviewed on |
| 7 | Achievements (optional) | Publications, patents, open-source contributions, competition results | Only verifiable items |

Formatting basics: one clean font, body text large enough to read comfortably, consistent
date format, generous margins, and no dense blocks of text. Use bold sparingly, for role
titles and nothing else.

## 2. The bullet formula

```text
Action verb + what you did + how you did it + measurable result
```

| Part | Question it answers | Example fragment |
|---|---|---|
| Action verb | What kind of contribution was it? | Reduced, Designed, Migrated, Automated, Led |
| What | What did you work on? | checkout API latency |
| How | With what approach or technology? | by adding a read-through cache and batching database queries |
| Measurable result | What changed, and by how much? | cutting p95 latency from 800 ms to 300 ms |

Put together: *Reduced checkout API p95 latency from 800 ms to 300 ms by adding a read-through
cache and batching database queries.* (All numbers in this guide's examples are illustrative.)

Guidelines:

- Start every bullet with a strong past-tense verb. Avoid "Responsible for", "Worked on" and
  "Helped with".
- One bullet, one accomplishment, ideally one or two lines.
- Lead with the result when it is the most impressive part.
- Use real numbers. If you do not have an exact figure, give an honest estimate ("about 30%")
  or a scale indicator (requests per day, number of users, size of the team, size of the data).
- Not everything has a percentage. Valid results include time saved, incidents avoided,
  adoption by other teams, tests added, or a deadline met.
- Never invent metrics. Interviewers ask how you measured them.

### Useful verbs by type of contribution

| Contribution | Verbs |
|---|---|
| Building | Built, Designed, Implemented, Developed, Launched, Shipped |
| Improving | Reduced, Improved, Optimised, Accelerated, Simplified, Refactored |
| Scaling and reliability | Scaled, Migrated, Hardened, Automated, Stabilised |
| Leading | Led, Drove, Coordinated, Mentored, Established |
| Investigating | Diagnosed, Analysed, Identified, Resolved, Debugged |

## 3. Before and after rewrites

All figures below are illustrative.

| Before | After | What changed |
|---|---|---|
| Worked on backend APIs for the payments team | Built 6 REST endpoints for payment refunds in Java and Spring Boot, handling about 40,000 requests per day with 99.9% success | Specific scope, technology, scale and outcome |
| Responsible for fixing bugs | Resolved 30+ production defects in the order service over two quarters, reducing weekly support tickets by about 25% | Count, duration and effect instead of a duty |
| Improved database performance | Cut a reporting query from 12 s to 0.8 s by adding a composite index and rewriting a correlated subquery as a join | States how, and before and after values |
| Helped migrate services to the cloud | Migrated 4 services from virtual machines to Kubernetes with zero-downtime cutovers, reducing deployment time from 45 to 8 minutes | Own contribution, method and measurable gain |
| Wrote unit tests | Raised test coverage of the billing module from 48% to 85% and added the suite to the CI pipeline, catching 3 regressions before release in the first month | Outcome of the testing, not the activity |
| Team lead for a project | Led a team of 4 engineers to deliver a notification service on schedule, coordinating with 2 partner teams and running weekly design reviews | Team size, deliverable and leadership actions |
| Built a machine learning model | Trained a gradient-boosted classifier for ticket routing that raised top-1 accuracy from 71% to 86% on a held-out set and replaced manual triage for about 60% of tickets | Model type, evaluation method and product effect |
| Final-year project on a chat app | Built a real-time chat application with WebSockets and Redis pub/sub supporting 500 concurrent connections in load tests; deployed with Docker | A project bullet with technology and a tested limit |

## 4. ATS parsing rules

An ATS stores applications and extracts text from your file into fields (name, employers,
dates, skills) that recruiters search and filter. Systems differ, so the goal is a document
that any reasonable parser reads correctly. If the text comes out scrambled or missing, the
recruiter's search may never find you.

| Rule | Why |
|---|---|
| Use a single-column layout | Multi-column layouts are often read straight across, mixing unrelated lines |
| Use standard section headings: Experience, Education, Skills, Projects | Parsers map content to fields using common heading names |
| Keep all content as real text, never inside images | Text in an image is invisible to a text extractor |
| Avoid tables and text boxes for layout | Cell and box order can be lost or shuffled on extraction |
| Keep contact details in the body, not the page header or footer | Some parsers skip header and footer regions |
| Submit a PDF with selectable text, unless the application asks for another format | Preserves layout; a scanned or image-only PDF contains no text |
| Use a common font and simple round bullets | Decorative fonts and symbols can turn into unreadable characters |
| Write dates consistently, for example `Jan 2023 - Mar 2025` | Lets the parser compute durations |
| Spell out a term once with its abbreviation, for example "Continuous Integration (CI)" | Matches a search for either form |
| Name the file sensibly, for example `firstname-lastname-resume.pdf` | Easy for a recruiter to find later |

**Quick self-test:** open your PDF, select all, copy, and paste into a plain-text editor. If
the text appears in the right order with nothing missing, a parser will most likely cope too.

### Keywords, used truthfully

- Read the job description and note the skills and terms it repeats.
- Where you genuinely have that skill, use the same wording the job description uses
  ("Kubernetes" rather than only "container orchestration").
- Put keywords in context inside Experience bullets as well as in the Skills list; a skill
  demonstrated in a bullet is more convincing to the human reader.
- Do not list technologies you cannot discuss in an interview.
- Do not hide keywords in white text or paste in the job description. It is dishonest, it is
  easy to detect once the text is extracted, and it can get an application rejected.

Tailoring means reordering and rewording true content for the role, usually ten to fifteen
minutes per application. It never means adding things that are not true.

## 5. Sections by level

| Level | Section order | Emphasise | Leave out |
|---|---|---|---|
| Student / new graduate (0-1 YOE) | Education, Projects, Internships, Skills, Achievements | Two or three substantial projects with links, internships, relevant coursework, competition or open-source results | School-level details, unrelated hobbies, long skill lists |
| Early career (1-3 YOE) | Experience, Projects, Skills, Education | Features and services you owned, measurable results, technologies used in production | Coursework, most university projects |
| Mid-level (3-6 YOE) | Summary (optional), Experience, Skills, Education | End-to-end ownership, design decisions, cross-team work, mentoring | Minor tasks, technologies you no longer use |
| Senior / Staff (6+ YOE) | Summary, Experience, Selected achievements, Skills, Education | Scope and impact: systems designed, teams influenced, business outcomes, technical direction | Exhaustive tool lists, early-career detail (compress old roles to one line each) |

As you become more senior, bullets should shift from what you built to what changed because
of it, and from individual tasks to outcomes across teams.

## 6. Common mistakes

- Listing duties instead of accomplishments.
- Bullets with no result.
- A skills section containing every technology you have ever touched.
- Spelling and grammar errors; inconsistent tense or date formats.
- Graphics, skill bars, icons and multi-column templates that break text extraction.
- An unexplained gap. A one-line explanation is enough.
- Sending the identical resume to every role.
- Links that are broken or lead to empty profiles.
- Exaggeration. Anything on the page can be the subject of a full interview question.

## 7. Checklist

Content:

- [ ] Fits on one page (or two full, relevant pages for long careers).
- [ ] Most relevant experience is in the top third of page one.
- [ ] Every bullet starts with an action verb.
- [ ] Most bullets include a number or a concrete outcome.
- [ ] Every claim is true and you can talk about it for five minutes.
- [ ] Skills listed match what the bullets demonstrate.
- [ ] Tailored to the job description using its wording where truthful.

Format and parsing:

- [ ] Single column, standard headings, no images, tables or text boxes.
- [ ] Contact details are in the body and correct.
- [ ] Consistent dates, fonts and bullet style.
- [ ] Exported as a PDF with selectable text; copy-paste test passes.
- [ ] File name includes your name.

Final pass:

- [ ] No spelling or grammar errors (read it aloud once).
- [ ] All links open and point to maintained profiles.
- [ ] Someone else has read it and can say in one sentence what you are good at.

Once the resume gets you interviews, prepare the stories behind each bullet with the
[STAR and CARL frameworks](star-and-carl-frameworks.md); interviewers pick bullets and ask
for the detail. When offers arrive, see the [salary negotiation guide](salary-negotiation-guide.md).

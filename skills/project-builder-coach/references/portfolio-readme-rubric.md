# Portfolio README rubric

A reviewer gives a project README less than a minute. This rubric is what they are looking for. `scripts/audit_readme.py` (and the MCP tool `audit_project_readme`) checks whether each section **exists**; the "what good looks like" column is what you must judge by reading.

| Criterion | Weight | Detected automatically by | What good looks like | Common failure |
|---|---:|---|---|---|
| Says what it is in the first lines | 12 | A sentence of six or more words in the first 20 lines | One or two plain sentences: what it does and for whom | A title and badges only; a slogan |
| Shows it working | 12 | An image, GIF, or the words demo / screenshot | A screenshot or short GIF of the main flow, or a live link that works | A broken image; a link to a dead deployment |
| Lists features or scope | 10 | A "Features" / "Scope" heading | Three to six bullets, plus what is deliberately out of scope | A wish list including unbuilt features |
| Run instructions that can be copied | 16 | A run / install / setup heading and a code block | Exact commands that work from a clean clone, with required versions | "Just run it"; steps that assume the author's machine |
| Explains how it works | 12 | An architecture / "how it works" heading | Main components, data model, a diagram when there is more than one moving part | A file listing with no explanation |
| States decisions and trade-offs | 12 | The words trade-off, decision, "instead of", alternative | One or more real decisions: what was chosen, what was rejected, why | Listing technologies without reasons |
| Says how it is tested | 10 | The words test, CI, a test framework name | How to run the tests and what they cover; a link to a green CI run | "Tested manually" |
| Admits limitations and next steps | 8 | An improvements / limitations / future heading | Honest gaps and what would be done with more time | Nothing, which reads as not knowing the gaps |
| Reasonable length | 4 | 120 to 2,500 words outside code blocks | Long enough to explain, short enough to read | A wall of generated text; three lines |
| No secrets | 4 | No credential-like strings | Secrets loaded from the environment, with a sample env file | An API key pasted into the setup section |

## Score bands

| Score | Meaning |
|---|---|
| 85-100 | Ready to show. Read it once more for accuracy. |
| 70-84 | Solid; fix the highest-weight missing item. |
| 50-69 | A reviewer will leave with questions. Add run instructions, a demo and trade-offs first. |
| below 50 | Rewrite using the template below. |

A high score means the sections exist. It does not mean the claims are true: the coach or reviewer must still check that the commands run and the numbers have a source.

## Template

```markdown
# Project name

One or two sentences: what it does and who it is for.

![demo](docs/demo.gif)

## Features
- ...
Out of scope: ...

## Run it
    git clone ...
    cd ...
    <exact commands, with required versions>

## How it works
Components, data model, a diagram.

## Decisions and trade-offs
- Chose X instead of Y because ...; the cost is ...

## Tests
    <command>
What they cover; link to CI.

## What I would improve
- ...
```

## Honesty rules

- Every number has a source in the repository (a script, a test, a benchmark you ran).
- If the project began from a tutorial or a team project, say what you built yourself.
- Do not list a technology you cannot answer questions about.

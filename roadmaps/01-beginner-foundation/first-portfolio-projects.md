# First Portfolio Projects

Two small, finished projects are worth more than one large unfinished one. A reviewer spends under a minute on each: they look for a clear README, code that runs, and evidence that you built it step by step.

## What makes a beginner project count

| Signal | How to show it |
|---|---|
| It works | A live link or a 20-second GIF, plus exact run instructions that work from a clean clone |
| You built it | 15+ small commits over several days, not one giant "initial commit" |
| You can explain it | A README section "How it works" and "What I would improve" |
| You care about quality | Input validation, sensible names, no dead code, no secrets in the repository |
| It is yours | One feature that the tutorial did not have |

## Pick two: one from each column

| Logic-first (console or script) | Interface-first (web page) |
|---|---|
| Expense tracker that saves to a file | Calculator |
| Quiz game that reads questions from JSON | To-do list with local storage |
| Text-based tic-tac-toe with a simple computer opponent | Digital and analog clock |
| Contact book with search | Weather page using a public API |

## Reference implementations in this repository

Study these for structure, then build your own version without copying. They are learning examples, not production code, and are checked only for syntax by the repository's verifier.

| Project type | Where to look |
|---|---|
| Calculators | [`web/javascript-projects/05-calculators-based-project`](../../content/projects/web/javascript-projects/05-calculators-based-project) |
| Clocks | [`web/javascript-projects/06-clock-based-project`](../../content/projects/web/javascript-projects/06-clock-based-project) |
| Small browser games | [`web/javascript-projects/03-games`](../../content/projects/web/javascript-projects/03-games) |
| Pages that call an API | [`web/javascript-projects/01-api-based-project`](../../content/projects/web/javascript-projects/01-api-based-project) |
| Text editors | [`web/javascript-projects/04-editor-based-project`](../../content/projects/web/javascript-projects/04-editor-based-project) |
| Python desktop apps (tic-tac-toe, notepad, calculator, login system) | [`iot-and-desktop/desktop/gui-projects`](../../content/projects/iot-and-desktop/desktop/gui-projects) |
| Python console apps | [`iot-and-desktop/desktop/console-projects`](../../content/projects/iot-and-desktop/desktop/console-projects) |

## A plan for each project (about one week)

```mermaid
flowchart LR
    A["Day 1<br/>Write the README first:<br/>what it does, 3-5 features"] --> B["Day 2<br/>Smallest working version<br/>of one feature"]
    B --> C["Days 3-4<br/>Remaining features,<br/>one commit each"]
    C --> D["Day 5<br/>Handle bad input<br/>and empty states"]
    D --> E["Day 6<br/>Clean up, screenshots,<br/>run from a fresh clone"]
    E --> F["Day 7<br/>Add one feature<br/>of your own"]
```

### Worked example: expense tracker (console)

**Features**

1. Add an expense: amount, category, date, note.
2. List expenses, newest first.
3. Show the total per category for a chosen month.
4. Data survives a restart (saved to a JSON or CSV file).
5. Reject invalid input (negative amount, bad date) with a clear message.

**Design decisions to make and write down**

| Decision | A reasonable choice | Why |
|---|---|---|
| How to store money | Whole paise / cents as integers | Floating point cannot represent values like 0.1 exactly, so totals drift |
| File format | JSON | Human-readable and one line of code to load |
| Code structure | One module for storage, one for commands | You can test the logic without typing into the console |
| Dates | ISO format `YYYY-MM-DD` | Sorts correctly as text |

**Stretch features:** monthly budget with a warning, export to CSV, a simple bar chart printed with `#` characters.

### Worked example: to-do list (web)

**Features**

1. Add, complete, edit and delete tasks.
2. Filter: all / active / completed.
3. Tasks persist in the browser's `localStorage`.
4. Keyboard support: Enter to add, Escape to cancel an edit.
5. Empty state message when there are no tasks.

**Things reviewers notice**

- Blank tasks are rejected.
- The page works at phone width.
- Buttons have text or an accessible label, not just an icon.
- User-entered text is inserted with `textContent`, not `innerHTML`, so a task named `<img src=x onerror=...>` cannot run code.

## README template

```markdown
# Project name

One sentence: what it does and who it is for.

![screenshot or GIF](docs/demo.gif)

## Features
- ...

## Run it
    git clone ...
    cd ...
    <exact commands>

## How it works
Two or three short paragraphs: the main files, the data format, one decision you made and why.

## What I would improve
- ...
```

## Before you call it done

- [ ] A stranger can run it using only the README.
- [ ] No API keys, passwords or personal data are committed.
- [ ] Bad input does not crash it.
- [ ] `node_modules`, virtual environments and build output are in `.gitignore`.
- [ ] The repository is pinned on your GitHub profile with a one-line description.

You have finished the beginner roadmap. Check the [exit criteria](README.md#exit-criteria), then continue with the [intermediate roadmap](../02-intermediate-sde/README.md), where projects become [full blueprints](../02-intermediate-sde/project-blueprints.md) with a backend, a database and tests.

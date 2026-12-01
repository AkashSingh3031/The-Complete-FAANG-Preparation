# Git and GitHub Basics

Git records snapshots of your project so you can go back, work on several things at once and collaborate. GitHub hosts Git repositories and adds pull requests and code review. You need both from your first internship onwards.

## The mental model

A file moves through three places on your machine before it reaches GitHub.

```mermaid
flowchart LR
    W["Working directory<br/>files you edit"] -- "git add" --> S["Staging area<br/>what the next commit will contain"]
    S -- "git commit" --> L["Local repository<br/>history of commits"]
    L -- "git push" --> R["Remote repository<br/>GitHub"]
    R -- "git pull" --> W
```

- A **commit** is a snapshot of the staged files plus a message, an author and a pointer to the previous commit.
- A **branch** is a movable name pointing at a commit. Creating one is instant and costs nothing.
- **`HEAD`** is "where you are now": normally the branch you have checked out.

## One-time setup

```bash
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

## The everyday loop

```bash
git status                      # what changed? run this constantly
git diff                        # exactly which lines changed
git add path/to/file            # stage specific files (prefer this to "git add .")
git commit -m "Add binary search with tests"
git push                        # upload your commits
```

Commit small and often. A good commit does one thing and its message says what and why:

| Weak message | Better message |
|---|---|
| `update` | `Fix off-by-one in binary search loop condition` |
| `changes` | `Add input validation to signup form` |
| `final final v2` | `Remove unused CSS and compress hero image` |

## Starting a project

```bash
# a new project
mkdir my-project && cd my-project
git init
echo "# My Project" > README.md
git add README.md
git commit -m "Initial commit"
# create an empty repository on GitHub, then:
git remote add origin https://github.com/<your-username>/my-project.git
git push -u origin main

# or copy an existing one
git clone https://github.com/<owner>/<repository>.git
```

## Branches

Never work directly on the main branch of a shared project. Make a branch per change.

```bash
git switch -c fix-login-bug     # create a branch and move to it
# ... edit, add, commit ...
git push -u origin fix-login-bug
git switch main                 # go back
git pull                        # get everyone else's changes
```

```mermaid
flowchart LR
    A["commit A"] --> B["commit B"]
    B --> C["commit C on main"]
    B --> D["commit D on fix-login-bug"]
    D --> E["commit E"]
    C --> M["merge commit"]
    E --> M
```

## Contributing to someone else's repository (the pull-request flow)

This is the flow used by this repository and almost every open-source project.

1. **Fork** the repository on GitHub (your own copy under your account).
2. **Clone** your fork: `git clone https://github.com/<you>/<repository>.git`
3. **Branch:** `git switch -c add-two-sum-java`
4. Make the change, commit, and `git push -u origin add-two-sum-java`.
5. On GitHub, open a **pull request** from your branch to the original repository's default branch.
6. Respond to review comments by pushing more commits to the same branch; the pull request updates automatically.

To keep your fork up to date:

```bash
git remote add upstream https://github.com/<owner>/<repository>.git   # once
git fetch upstream
git switch main
git merge upstream/main          # use the upstream's default branch name
git push
```

## Merge conflicts

A conflict happens when two branches changed the same lines. Git stops and marks the file:

```text
<<<<<<< HEAD
total = price * quantity
=======
total = price * quantity * (1 + tax_rate)
>>>>>>> add-tax
```

To resolve it: edit the file so it contains the correct final code, **delete all three marker lines**, then `git add` the file and `git commit` (or `git merge --continue`). Never commit the markers themselves: the code will not compile. (This repository once had 12 files committed with markers left in; see `AUDIT_REPORT.md`.)

## Undoing things

| Situation | Command | Safe? |
|---|---|---|
| Discard unstaged edits to a file | `git restore <file>` | Loses those edits |
| Unstage a file but keep the edits | `git restore --staged <file>` | Yes |
| Fix the last commit message, not yet pushed | `git commit --amend` | Yes, before pushing |
| Undo a commit that is already pushed | `git revert <commit>` (adds a new commit that reverses it) | Yes |
| Set work aside temporarily | `git stash`, later `git stash pop` | Yes |
| See where things were, to recover a "lost" commit | `git reflog` | Read-only |

Avoid `git reset --hard` and `git push --force` on shared branches until you understand exactly what they discard.

## `.gitignore`

List files Git should never track: build output, dependencies, editor settings and above all secrets.

```gitignore
node_modules/
__pycache__/
.venv/
*.class
.env
.DS_Store
```

If you ever commit a password or API key, treat it as leaked: rotate the key. Deleting the file in a later commit does not remove it from history.

## Check yourself

- [ ] You can explain the difference between the working directory, the staging area and a commit.
- [ ] You have created a repository, pushed it, and made at least 10 small commits.
- [ ] You have opened one pull request (to your own repository from a branch is fine) and merged it.
- [ ] You have caused a merge conflict on purpose and resolved it.

Reference: the free [Pro Git book](https://git-scm.com/book/en/v2), chapters 1-3.

Next: [First portfolio projects](first-portfolio-projects.md).

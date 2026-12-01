# Repository Audit Report — Phase 1: Discovery & Defect Audit

**Repository:** `AkashSingh3031/The-Complete-FAANG-Preparation`  
**Audit Date:** 2026-12-01  
**Base Commit:** `685cf8a9` (`Bump @babel/plugin-transform-modules-systemjs (#493)`)  
**Active Branch:** `feat/v2-modernization` *(Note: `AGENTS.md` specifies `refactor/v2-modernization`, while the workspace was initialized on `feat/v2-modernization` alongside `archive/v1-legacy` and `master`. No files were renamed or deleted except untracked OS junk `./.DS_Store`.)*

---

## Executive Summary

| Audit Area | Scope Checked | Key Findings | Highest Severity |
|---|---|---|---|
| **File & Tree Structure** | 9,593 files, 4,319 dirs (excl. `.git`, `.venv`) | **4,315 dirs** & **9,548 files** have non-URL-safe paths; **2,227** 0-byte files; **662** whitespace-only files; **330** content-duplicate groups | **High** |
| **OS Junk & Build Artifacts** | Full tree | 1 untracked `./.DS_Store` (**removed in Phase 1**); 0 `node_modules` / `__pycache__`; 1 `.apk`, 1 `.aab`, 1 `.jar`, 3 `.zip` | **Low** |
| **Links & Documentation** | 89 `.md`, 12 `.ipynb`, `.github/*` | **350** broken self-referential GitHub URLs; **507** hardcoded `master` links; **50** discontinued platform refs; stale CodeQL/PR templates | **High** |
| **Code & Notebooks** | 1,189 `.cpp`, 11 `.c`, 322 `.py`, 154 `.java`, 193 `.js`, 12 `.ipynb`, 19 `.json`, 12 `.sql`, 2 `.ts` | **12** files contain unresolved Git merge conflict markers; **2** Python syntax errors; **736** C++ & **91** Java compile failures; **1,138** Ruff issues; **4** notebooks with IPython `??` cells | **Critical** |
| **DSA Explanations & Algorithms** | DSA guides & implementations | Off-by-one `while l < r` bug in Binary Search guide; **28** `(l+r)/2` overflow bugs; broken MergeSort/QuickSort pseudocode; **102** non-standard C++ VLAs; JS float-index bug in `Heap.ts` | **Critical** |

---

## 0. Environment & Toolchain Verification

| Tool | Status | Version / Path | Notes |
|---|---|---|---|
| `git` | Available | Current branch `feat/v2-modernization` | `.gitignore` modified locally (`.venv/`); `AGENTS.md` untracked |
| `g++` / `clang++` | Available | Apple Clang 21.0.0 (`arm64-apple-darwin27.2.0`) | `<bits/stdc++.h>` & `<ext/pb_ds/...>` not shipped natively on macOS Clang |
| `python3` | Available | Python `3.11.16` (`.venv/bin/python`) | `ast.parse` / `py_compile` verified |
| `pytest` | Available | `9.2.0` (`.venv/bin/pytest`) | System `pytest` absent; `.venv` provides it |
| `ruff` | Available | `0.17.6` (`.venv/bin/ruff`) | System `ruff`/`flake8` absent; `.venv` provides `ruff` |
| `javac` | Available | OpenJDK `27.0.1.1` (`/opt/homebrew/opt/openjdk/bin/javac`) | `/usr/bin/javac` macOS stub has no JDK; Homebrew OpenJDK works |
| `node` | Available | `v22.23.2` | `node --check` verified for `.js` |
| `sqlite3` | Available | `3.54.0` | Available for Phase 2 SQL verification |

*Note on External Links:* The Phase 1 sandbox has no network access, so external HTTP status checks were not executed. Discontinued services/platforms were identified deterministically from domain and platform patterns.

---

## 1. Environment & Repository Inventory

### 1.1 File Inventory by Type & Top-Level Directory
Total scanned prior to `.DS_Store` cleanup: **9,593 files** across **4,319 directories** (after removing `./.DS_Store`: **9,592 files**).

<details>
<summary>Full Extension Breakdown (67 extensions)</summary>

| Extension | Count | Extension | Count | Extension | Count |
|---|---:|---|---:|---|---:|
| `.jpg` | 3,801 | `.md` | 89 | `.go` / `.scala` / `.c` | 11 each |
| `.txt` | 2,891 | `.pdf` | 60 | `.swift` | 10 |
| `.cpp` | 1,189 | `.dart` | 47 | `.mp3` / `.scss` | 9 each |
| `.py` | 322 | `.xml` | 29 | `.gif` / `.sh` | 7 each |
| `.png` | 265 | `.php` | 25 | `.csv` | 6 |
| `.js` | 193 | `.json` | 19 | `.svg` | 4 |
| `.java` | 154 | `.wav` | 14 | `.gradle` / `.zip` | 3 each |
| `.css` | 106 | `<no_ext>` | 13 | `.ts` / `.yml` / `.plist` / `.properties` / `.example` / `.cache` | 2 each |
| `.html` | 103 | `.ipynb` / `.sql` / `.ico` | 12 each | Singletons (`.apk`, `.aab`, `.jar`, `.mp4`, `.sol`, `.rs`, `.caffemodel`, `.pb`, `.model`, etc.) | 22 |
| `.jpeg` | 97 | `.webp` | 11 | **Total (incl. `.DS_Store`)** | **9,593** |

</details>

**Files by Top-Level Directory (post `.DS_Store` removal = 9,592):**
- `4]. Projects`: **4,770** (includes 3,800+ dataset images in CV projects)
- `1]. DSA + CP`: **4,711**
- `images`: **36**
- `2]. Technical Subjects`: **26**
- `0]. Miscellaneous Stuff`: **18**
- `5]. Important Books and Resources`: **15**
- `<root>`: **8** (`AGENTS.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `LICENSE`, `Learn.md`, `README.md`, `Repository_Status.md`, `.gitignore`)
- `.github`: **4**
- `3]. System Design`: **3**
- `6]. Behavioural Interview`: **1**

### 1.2 Non-URL-Safe Names (Severity: High)
Paths containing spaces, `]`, `[`, `)`, `(`, `+`, `&`, `'`, or commas require ugly `%5D`/`%20` encoding and frequently break links:
- **Directories:** **4,315 of 4,319** directories (**99.9%**) have at least one non-URL-safe path segment, including all 7 numbered top-level content folders:
  - `0]. Miscellaneous Stuff`
  - `1]. DSA + CP`
  - `2]. Technical Subjects`
  - `3]. System Design`
  - `4]. Projects`
  - `5]. Important Books and Resources`
  - `6]. Behavioural Interview`
- **Files:** **9,548 of 9,593** files have non-URL-safe paths (**5,186** have non-URL-safe basenames themselves, e.g., `_01)_Reverse_String.cpp`, `0035]. Search Insert Position.cpp`, `02). Netflix Clone`).
- **Typographical errors in directory/file names:**
  - `1]. DSA + CP/1]. DSA/2]. Algorithms/08]. Divide and Counqer` (`Counqer` -> `Conquer`)
  - `1]. DSA + CP/1]. DSA/2]. Algorithms/01]. Searching Algorithms/Java/BinarSearch.java` (`BinarSearch` -> `BinarySearch`)
  - `1]. DSA + CP/1]. DSA/2]. Algorithms/02]. Sorting Algorithms/Sorting_Algorithm_Explainations.md` (`Explainations` -> `Explanations`)
  - `2]. Technical Subjects/Interview Questions/3). Structured Query Languge (SQL)` (`Languge` -> `Language`)
  - `4]. Projects/Desktop Development/GUI Projects/08). Scientific_Calculator/Scientific_Calculater.py` (`Calculater` -> `Calculator`)
  - `1]. DSA + CP/2]. Competitive Programming/10]. HackerRank/1]. Prepare/1]. Prepare By Topics/05]. SQL/...HARD_ADAVANCED_JOIN.sql` (`ADAVANCED` -> `ADVANCED`)

### 1.3 Empty Files, Whitespace-Only Files, Duplicates & OS Junk
- **OS Junk Cleaned in Phase 1 (Severity: Low):**
  - Removed untracked `./.DS_Store`. Confirmed 0 `Thumbs.db`, `desktop.ini`, `._*`, `node_modules`, `__pycache__`, `.pyc`, `.class`, `.exe`, or `.out` files exist in the tree.
- **0-Byte Empty Files — 2,227 files (Severity: Medium–High):**
  - **2,218** placeholder context files: `Add Contents.txt` (`2,215`), `Add_context.txt` (`3`).
  - **4** empty CodeChef C++ files (`STNGAME.cpp` under `1]. DSA + CP/2]. Competitive Programming/12]. CodeChef/3]. Compete/4]. Starters/26]. Starters-26/Div. {1,2,3,4}/STNGAME.cpp`) (**High**).
  - **1** empty Striver SDE C++ file: `1]. DSA + CP/1]. DSA/4]. Striver Series/30 Days of SDE Sheet/C++/01]. Day-1 (Arrays)/Interviewbit/6]. Stock buy and Sell.cpp` (**High**).
  - **1** completely empty System Design index: `3]. System Design/Readme.md` (**High** — entire `3]. System Design/` directory contains only this 0-byte `Readme.md` and two 0-byte `Add Contents.txt` files).
  - **2** empty project CSS files: `4]. Projects/Web Development/ReactJS Projects/01). Google Clone/src/App.css`, `4]. Projects/Web Development/JavaScript Projects/04]. Editor Based Project/07). JavaScript-Textogram/css/utilities.css`.
  - **1** intentional `.gitkeep` (`4]. Projects/Blockchain Development/Data Sharing platform/privex/client/src/hooks/.gitkeep`).
- **Whitespace-Only Files — 662 files (Severity: Medium):**
  - **661** `Add Context.txt` files containing only whitespace/newlines.
  - **1** whitespace-only README: `1]. DSA + CP/2]. Competitive Programming/14]. AtCoder/Readme.md` (**High**).
- **Duplicate Files (SHA-256) — 332 groups (Severity: Medium):**
  - 1 group of 2,227 0-byte files + 1 group of 663 `<=10B` whitespace files.
  - **330 content duplicate groups** (704 files total); **258 non-dataset duplicate groups**, including:
    - CodeChef `Starters-26`, `Starters-29`, etc. duplicating identical `.cpp` solutions across `Div. 1`, `Div. 2`, `Div. 3`, `Div. 4` (e.g., `DIVIDEARR.cpp`, `SMOKE.cpp`, `COST_MANIA.cpp`).
    - `4]. Projects/Desktop Development/GUI Projects/04). Basic Notepad/` and `05). Advanced Notepad/` duplicating `TextEditor.py` (15,157 B) and icon assets.
    - `4]. Projects/Web Development/ReactJS Projects/01). Google Clone/` and `02). Netflix Clone/` duplicating boilerplate CRA assets (`logo512.png`, etc.).
- **Large Binaries / Archives (Severity: Low–Medium):**
  - `652333414.mp4` (`43.55 MB`), `frozen_inference_graph.pb` (`12.83 MB`), `mask_detector.model` (`10.96 MB`), `song6.mp3` (`10.61 MB`), `res10_300x300_ssd_iter_140000.caffemodel` (`10.17 MB`), `with_mask057.jpg` (`7.09 MB`), `app-debug.apk` (`6.99 MB`), `app-release.aab` (`4.25 MB`), `package-lock.json` x2 (`~790 KB` each causing Dependabot churn), and 3 small HackerRank JS `.zip` archives.

### 1.4 Placeholders, `TODO`s, Empty Markdown Sections & Stubs (Severity: Medium–High)
- **Explicit `TODO` / `WIP` Markers (4 files):**
  - `4]. Projects/Web Development/JavaScript Projects/01]. API Based Project/05). JS-Issue-Tracker/script.js:85` — `// Work in progress`
  - `1]. DSA + CP/1]. DSA/3]. 450 DSA by Love Babbar/Java/15]. Bit Manipulation/_03)_Bits_To_Flip.java:17` — `// TODO Auto-generated method stub`
  - `4]. Projects/Web Development/JavaScript Projects/05]. Calculators Based Project/02). JavaScript Percentage Calculator/FileSaver.js:89` — `// TODO: detect chrome extensions & packaged apps` (vendored library)
  - `AGENTS.md:13` — policy rule text
- **Python Stubs (`pass` / `raise NotImplementedError`):**
  - `1]. DSA + CP/2]. Competitive Programming/10]. HackerRank/1]. Prepare/2]. Tutorials/1]. 30 Days of Code/Python/Day_19.py:6,16` (`raise NotImplementedError`, `pass` in abstract base class `AdvancedArithmetic` — valid OOP pattern, not a broken stub)
  - `Day_27.py:47`, `Notepad.py:156,163,168`, `Scientific_Calculater.py:133,426`, `Alexa.py:351` (`pass` blocks in UI/exception handlers)
- **Empty Markdown Sections (17 detected):**
  - `1]. DSA + CP/1]. DSA/2]. Algorithms/02]. Sorting Algorithms/Sorting_Algorithm_Explainations.md:13` (`## First let's write MERGESORT` followed immediately by `# Algorithm: MergeSort`, plus lines `188-191` empty `<details>` block for **Insertion Sort**).
  - `1]. DSA + CP/1]. DSA/4]. Striver Series/Algorithms for Coding Round Sheet/Readme.md:1` and `Competitive Programming Sheet/Readme.md:1` (link-only headings with no overview/content).
  - `1]. DSA + CP/2]. Competitive Programming/01]. Google/Readme.md:23` (`### 2. Hash Code` empty section), `03]. LeetCode/Readme.md:6`, `13]. CodeForces/Readme.md:6,8`, `02]. Facebook/Readme.md:19`, `11]. HackerEarth/Readme.md:37`, `Readme.md:321`.
  - `4]. Projects/Web Development/JavaScript Projects/02]. Blog Page Based Project/23). HMS-React-Php-GOLANG/README.md:4,8,9,25` (commands placed as `###` headings instead of code blocks).

---

## 2. Dead Links, Outdated References & Documentation Audit

### 2.1 Broken Internal / Self-Referential Links (**350 broken GitHub self-links**, Severity: High)
Almost all internal navigation uses absolute `https://github.com/AkashSingh3031/The-Complete-FAANG-Preparation/(tree|blob)/master/...` URLs instead of relative Markdown links. **350 of these self-links resolve to non-existent paths** in the repository:

| Source File | Broken Self-Links | Primary Cause / Examples |
|---|---:|---|
| `Repository_Status.md` | **152** | Outdated folder numbers (`5]. Projects` instead of `4]. Projects` at L2868–2885; `7]. Behavioural Interview` at L2895; `6]. Important Books` at L2905) and non-existent subpaths |
| `1]. DSA + CP/1]. DSA/3]. 450 DSA by Love Babbar/Readme.md` | **101** | Points to `1]. DSA/3]. 450 DSA by ( Love Babbar Bhaiya )/...` instead of `1]. DSA + CP/1]. DSA/3]. 450 DSA by Love Babbar/...` (L12+) |
| `Learn.md` | **37** | Points to `1]. DSA/FAANG Interview DSA Questions/...` (L579–585; actual folder is `1]. DSA + CP/3]. Company Specific DSA Questions`), missing `1]. DSA + CP/` (L592, L595, L614), wrong numbering (`09]. HackerRank`..`12]. CodeForces` vs `10]`..`13]`) |
| `1]. DSA + CP/1]. DSA/1]. Data Structures/Readme.md` | **18** | Links point to `1]. DSA/...` (missing `1]. DSA + CP/`) and contributor fork `github.com/Wenodh/...` |
| `1]. DSA + CP/1]. DSA/1]. Data Structures/01]. Array/Readme.md` | **18** | Near-duplicate of `Data Structures/Readme.md` with same 18 broken links + `#arrays` anchor mismatch |
| `1]. DSA + CP/1]. DSA/4]. Striver Series/30 Days of SDE Sheet/Readme.md` | **11** | Points to `1]. DSA/.../Day-01 (Arrays)/...` instead of `1]. DSA + CP/1]. DSA/.../01]. Day-1 (Arrays)/...` (L11–14+) |
| `README.md` | **10** | L624–660 link to non-existent `03]. LeetCode/3]. Study Plan/1]. Comprehensive Study Plans/...` & `2]. In-Depth Topics/...` |
| `1]. DSA + CP/1]. DSA/2]. Algorithms/02]. Sorting Algorithms/Sorting_Algorithm_Explainations.md` | **2** | L8, L65 point to `1]. DSA/2]. Algorithms/...` (missing `1]. DSA + CP/`) |
| `1]. DSA + CP/1]. DSA/2]. Algorithms/01]. Searching Algorithms/Searching_Algorithms_Explanations.md` | **1** | L8 points to `1]. DSA/2]. Algorithms/...` (missing `1]. DSA + CP/`) |

*(Note: 4 `.ipynb` hits on `attachment:image.png` in CV notebooks `009]`, `010]`, `011]`, `012]` were verified to have valid inline `cell["attachments"]["image.png"]` payloads.)*

### 2.2 Discontinued Platforms & Dead/Fragile External Services (Severity: Medium–High)
- **Hardcoded `master` branch self-links:** **507** occurrences across Markdown docs and `.github/` templates.
- **Google Code Jam, Kick Start, and Hash Code (Discontinued 2023):** **48** references (`codingcompetitions.withgoogle.com` in `README.md:563-571`, `Learn.md:79,97,106,589-591`, `CONTRIBUTING.md:157-173`, `Repository_Status.md:2582-2584`, `1]. DSA + CP/2]. Competitive Programming/Readme.md:3-6`, `01]. Google/Readme.md:1-35`).
- **`binarysearch.com` (Shut down 2023):** **2** references (`1]. DSA + CP/2]. Competitive Programming/Readme.md:143`, `5]. Important Books and Resources/Important_resources.md:32`).
- **`profile-counter.glitch.me` (Glitch hosting shut down 2025):** `README.md:10`.
- **URL shorteners (`bit.ly/3FvaHo9`):** **38** occurrences across `README.md`, `Important_Books_Link.md`, `5]. Important Books and Resources/Readme.md` (fragile opaque links).
- **Deprecated platform URLs:** **50** `codingninjas.com/codestudio` links (rebranded to Naukri Code360) and **42** `practice.geeksforgeeks.org` links (migrated URLs).

### 2.3 Root Documentation & `.github/` Audit
- **`README.md` (1,966 lines, Severity: Medium–High):**
  - L54 has wrong email `akashsingh03031@gmail.com` vs L47 `akashsingh030318@gmail.com`.
  - HTML defects: unclosed `<tr>` tags (L52, L59, L66, L84, L90, L96, L102, L108, L1923), stray `</a>` (L64), typo `hright="65"` (L92, L104), invalid `<h4>Vikky<h>` and `<img src="#">` (L1860–1868).
  - L251–380 & L382–395 contain large commented-out legacy HTML blocks.
  - L1912 instructs contributors to open PRs against `develop` (branch does not exist).
  - L1884–1908 & L1944 tag shell commands and license text with ```` ```css ```` / ```` ```py ````.
  - L624–660 contain 10 broken LeetCode Study Plan links.
- **`Learn.md` (676 lines, Severity: High):**
  - 37 broken self-links (L579–616), outdated ASCII tree, and repeated `#tree-of-index` anchors (L654, L659, L660).
- **`Repository_Status.md` (2,908 lines, Severity: High):**
  - 152 broken self-links; TOC anchors at L8–15 (`#-------------miscellaneous-stuff----`, etc.) do not match `<h2 align='center'>` headings; top-level numbering at L2868–2908 is off by 1.
- **`CONTRIBUTING.md` (550 lines, Severity: Medium):**
  - L111 uses ```` ```js ```` for ASCII directory tree; tree structure no longer matches actual directories; L504–528 tag shell snippets as `css`/`py`; L532 tells contributors to PR to `develop`.
- **`.github/workflows/codeql-analysis.yml` (Severity: High):**
  - Uses retired `actions/checkout@v2` (L42) and retired `github/codeql-action/*@v1` (L46, L57, L71); triggers only on `master`; language matrix omits `cpp` and `java`.
- **`.github/PULL_REQUEST_TEMPLATE.md` (Severity: Medium):**
  - Hardcodes `master` links (L1, L28); empty `- []()` at L6; non-accessible math Unicode fonts (L12–18); says `Low Level Design` instead of `System Design`; L32 forbids fixing existing code (`I've not deleted/modified previous codes`).

---

## 3. Code & Notebook Static / Compile Audit

### 3.1 Summary of Automated Checks Run

| Language / Format | Total | Passed | Failed / Issues | Command / Tool Used |
|---|---:|---:|---:|---|
| **C++ (`.cpp`)** | 1,189 | 138 native / 448 w/ `bits` shim | **736** errors (w/ shim), **310** `bits/stdc++.h` only, **5** 0-byte | `g++ -std=c++20 -fsyntax-only` |
| **C (`.c`)** | 11 | **11** | 0 | `gcc -fsyntax-only` |
| **Python (`.py`)** | 322 | 320 AST | **2** syntax errors; **1,138** Ruff issues (**73** `F821` undef) | `python3` `ast.parse` + `ruff check` |
| **Java (`.java`)** | 154 | 63 | **91** compile errors | `javac` (OpenJDK 27.0.1.1) |
| **JavaScript (`.js`)** | 193 | **193** | 0 | `node --check` |
| **Notebooks (`.ipynb`)** | 12 | 12 JSON / 8 pure-AST | **4** cells with IPython `??` syntax | `json.load` + `ast.parse` |
| **JSON (`.json`)** | 19 | **19** | 0 | `json.load` |
| **SQL (`.sql`)** | 12 | — | HackerRank MySQL/Oracle query collections (need test harness in Phase 2) | Inspected |
| **TypeScript (`.ts`)** | 2 | — | `Heap.ts` has 2 critical runtime logic bugs (see Section 4) | Inspected |

### 3.2 Critical Defect: Unresolved Git Merge Conflicts (**12 files**, Severity: Critical)
12 source files were committed with raw `<<<<<<< HEAD` / `=======` / `>>>>>>>` conflict markers and fail to compile/parse:
1. `1]. DSA + CP/2]. Competitive Programming/03]. LeetCode/1]. Problems/Python/0011)_Container_With_Most_Water.py` (L2, L15, L38)
2. `1]. DSA + CP/1]. DSA/2]. Algorithms/02]. Sorting Algorithms/Java/SelectionSort.java` (L1, L29, L57)
3. `1]. DSA + CP/2]. Competitive Programming/10]. HackerRank/1]. Prepare/1]. Prepare By Topics/04]. Java/2]. Strings/_01)_Java_Strings_Introduction.java` (L1, L21, L41)
4. `.../_02)_Java_Substring.java` (L1, L18, L35)
5. `.../_03)_Java_Substring_Comparisons.java` (L1, L28, L55)
6. `.../_04)_Java_String_Reverse.java` (L1, L21, L41)
7. `.../_05)_Java_Anagrams.java` (L1, L33, L65)
8. `.../_06)_Java_String_Tokens.java` (L1, L21, L41)
9. `.../_07)_Pattern_Syntax_Checker.java` (L1, L21, L41)
10. `.../_08)_Java_Regex.java` (L1, L22, L43)
11. `.../04]. Java/6]. Exception Handling/_01)_Java_Exception_Handling_TryCatch.java` (L1, L23, L45)
12. `.../04]. Java/6]. Exception Handling/_02)_Java_Exception_Handling.java` (L1, L31, L61)

### 3.3 Python Defects (Severity: Critical–Medium)
- **2 Syntax Errors:**
  1. `1]. DSA + CP/2]. Competitive Programming/03]. LeetCode/1]. Problems/Python/0011)_Container_With_Most_Water.py:38` — unresolved merge conflict markers.
  2. `1]. DSA + CP/2]. Competitive Programming/10]. HackerRank/1]. Prepare/2]. Tutorials/1]. 30 Days of Code/Python/Day_14.py:7` — `TabError` (tab before `def computeDifference(self):` mixed with spaces).
- **Ruff Findings (1,138 total):** `F401` unused imports (`409`), `I001` import sorting (`121`), `EXE001`/`EXE005` (`92` each), `SIM115` (`85`), **`F821` undefined names (`73`)** (primarily LeetCode `List`/`Optional`/`TreeNode` snippets without `typing` imports), `F841` unused variables (`40`), `E722` bare `except` (`22`).

### 3.4 C++ Compile Error Breakdown (736 errors w/ shim + 310 `<bits/stdc++.h>`-only, Severity: High–Critical)
- **~682 incomplete LeetCode / GFG / CodeStudio `Solution` snippets:** Missing `#include <vector>`, `using namespace std;`, `TreeNode`, `ListNode`, `BinaryTreeNode`, `LinkedListNode`, `Node`, and `main()` driver. Cannot be compiled or unit-tested standalone.
- **310 `#include <bits/stdc++.h>`-only failures:** Compile when a GCC `bits/stdc++.h` header is supplied, but fail on macOS Apple Clang / MSVC out of the box.
- **54 non-snippet C++ errors:**
  - **Non-standard Variable-Length Arrays (VLAs) with `={0}`** (forbidden in ISO C++20 and rejected by Clang): e.g., `01]. Array/C++/_040)_Print_N_bonacci_Numbers.cpp:7` (`int a[m] = {0};`), `07]. Dynamic Programming/C++/_3)_Number of Coins.cpp:5` (`int dp[V+1]={0};`), `_5)_Ladders Problem Bottom up dp.cpp:4` (`int dp[n+1]={0};`), `_7)_Friends pairing problem bottom up.cpp:4` (`int dp[n+1]={0};`), `4]. M coloring Problem.cpp:36` (`int color[n] = {0};`), `4. Maximum Party Enjoyment.cpp:32` (`bool used[n + 1] = {0};`).
  - **C++20 `register` keyword errors (5 files):** `register int c;` in CodeChef January 2022 Cook-off/Lunchtime files (`Mean Maximization.cpp:43`, `Palindromes Not Allowed.cpp:33`, `Subsegment Divisibility.cpp:32`, `Prefix Zeros.cpp:42`, `Subarray Permutations.cpp:42`) — `register` was removed in C++17.
  - **Syntax / Name Resolution Bugs:**
    - `1]. DSA + CP/2]. Competitive Programming/08]. Work@Tech/1]. Basic Coding For Beginners/1]. Beginner/C++/26]. Star Pattern 2.cpp:6` — `int  i, j, int n;` (invalid syntax; also missing braces around outer `for` loop at L8–11).
    - `1]. DSA + CP/1]. DSA/1]. Data Structures/09]. Stack/C++/_05)_basics_of_array_imple_of_stack.cpp:65` — `stack st(n);` clashes with `std::stack`.
    - `1]. DSA + CP/2]. Competitive Programming/13]. CodeForces/2]. Contests/Rounds/726/Div_2/C++/*.cpp` — `#include <ext/pb_ds/assoc_container.hpp>` (GCC-only extension).
  - **5 empty 0-byte `.cpp` files** (`STNGAME.cpp` x4, `6]. Stock buy and Sell.cpp`).

### 3.5 Java Compile Error Breakdown (91 errors, Severity: High)
- **60 `public class` vs filename mismatches:** e.g. `_01)_Reverse_String.java` declares `public class ReverseArray` (fails `javac` directly).
- **11 unresolved Git merge conflicts:** `SelectionSort.java` + 10 HackerRank Java files.
- **9 `cannot find symbol` snippet errors:** LeetCode/InterviewBit snippets missing `ListNode`/`TreeNode`/`imports` (e.g., `0001]. Two Sum.java`, `0002]. Add Two Numbers.java`, `0046]. Permutations.java`, `0051] N-Queens.java`, `0399]. EvaluateDivision.java`, `IdenticalBinaryTree.java`, `ScrambleString.java`).
- **1 syntax error:** `1]. DSA + CP/2]. Competitive Programming/11]. Level 6/.../PostorderTraversal.java` (`illegal start of expression`).
- **10 Android Gradle project dependencies:** `Weather Application` Java files fail standalone `javac` because Android SDK & JUnit JARs are not on classpath (expected outside Gradle).

### 3.6 Jupyter Notebooks (12 files)
- All 12 `.ipynb` files are valid JSON.
- **4 CV notebooks** contain bare IPython introspection cells (`mp_drawing.DrawingSpec??` in `002]`, `003]`, `006]` cell 6; `mp_drawing.draw_landmarks??` in `004]` cell 12), which fail pure-Python `ast.parse`.

---

## 4. DSA Algorithmic & Educational Content Audit

### 4.1 Critical Algorithmic & Documentation Bugs

1. **`1]. DSA + CP/1]. DSA/2]. Algorithms/01]. Searching Algorithms/Searching_Algorithms_Explanations.md`** (**Critical**)
   - **L1:** Heading says `# Sorting Algorithm Explainations` (wrong topic).
   - **L8:** Broken GitHub link (`1]. DSA/2]. Algorithms/...` missing `1]. DSA + CP/`).
   - **L27 & L39 (Off-by-one Binary Search bug):** Pseudocode writes `while l<r do` (and explanation repeats `While Left is smaller then Right`). On a 1-element array or when `l == r` points to the target, the loop exits early and incorrectly returns `-1`. Must be `l <= r`.
   - **L28 & L40 (Integer overflow):** `mid<-[l+r]/2` / `mid=(l+r)/2` instead of `l + (r - l) / 2`.
   - **L10, L15:** Typo `ordered lits`; missing `)` in `Binary Search (A[0...n-1], K`.

2. **`1]. DSA + CP/1]. DSA/2]. Algorithms/02]. Sorting Algorithms/Sorting_Algorithm_Explainations.md`** (**Critical**)
   - Filename typo (`Explainations`); broken links at L8 & L65.
   - **L23 (MergeSort bug):** `Copy A[(n-2)....n-1] to C[0....(n/2)-1].` — `n-2` should be `n/2`, and for odd `n` the right subarray has length `n - n/2`, not `n/2`.
   - **L30–34 (Trace error):** Merges `B=[2,3,8,9]` and `C=[1,4,5,7]` (8 elements) into `A=[1,2,3,4,5,6,7,8,9]` (9 elements — `6` appears out of nowhere).
   - **L45 (Indentation bug):** `if i=p` is indented inside the `while` loop instead of after it.
   - **L99–114 (QuickSort Partition bugs):** L99 writes `l<-l; j<-r+1` (`i` is never initialized; `l<-l` is a typo for `i<-l`); L103–104 `repeat i<-i+1 until A[i]>=pivot` can read past `A[r]` if `pivot` is largest; L114 explanation says *"Choose the highest index value has pivot"* contradicting L98 `pivot<-A[l]`.
   - **L143–146 (SelectionSort bug):** Contains both `swap A[i] and A[min]` and `temp<-A[i]...` unindented, executing a double swap.
   - **L188–191:** **Insertion Sort** `<details>` section is completely empty.

3. **`1]. DSA + CP/1]. DSA/1]. Data Structures/14]. Heap/TypeScript/Heap.ts`** (**Critical**)
   - **L14:** `let parentindex = i / 2;` — in JavaScript/TypeScript, `/` produces a floating-point number (e.g., `3 / 2 = 1.5`), so `this.list[1.5]` evaluates to `undefined`! Must use `Math.floor(i / 2)` (or `(i / 2) | 0`).
   - **L16:** `if (compare > 1)` — standard comparators like `(a, b) => a - b` can return `1`, which fails `> 1` and breaks heapify-up! Must be `compare > 0`.

4. **`1]. DSA + CP/1]. DSA/2]. Algorithms/01]. Searching Algorithms/Java/BinarSearch.java`** (**High**)
   - Class & filename typo (`BinarSearch`).
   - **L5, L42, L48:** Allocates `int arr[] = new int[MAX]` (`MAX = 10`) and passes `last = arr.length - 1` (`9`) instead of `n - 1`! For `n < 10`, trailing zeroes remain in the search range; for `n > 10`, throws `ArrayIndexOutOfBoundsException`.
   - **L20, L30:** Uses `(first + last) / 2` (overflow risk) and computes `mid` outside/at bottom of loop unnecessarily.

5. **`1]. DSA + CP/1]. DSA/2]. Algorithms/02]. Sorting Algorithms/Java/MergeSort.java` & `QuickSort.java`** (**High**)
   - Both hardcode `static int MAX = 10;` (`MergeSort.java:4,39`, `QuickSort.java:4,76`), crashing on `n > 10`. `MergeSort.java:29` also uses `(low + high) / 2` and allocates `new int[MAX]` inside every recursive `Combine` call.

6. **`1]. DSA + CP/1]. DSA/2]. Algorithms/01]. Searching Algorithms/Python/02) Recursive Binary Search.py`** (**Medium**)
   - Function typo `recusive_binary_search`; slicing `array[midpoint + 1 :]` / `array[:midpoint]` makes time complexity `O(n)` instead of `O(log n)` and does not return the original index.

7. **Binary Search Midpoint Integer Overflow (`(low + high) / 2`) — 28 hits (Severity: High)**
   - Found across 28 C++, Java, and Markdown lines, including:
     - `1]. DSA + CP/2]. Competitive Programming/03]. LeetCode/1]. Problems/C++/0035]. Search Insert Position.cpp:10` (`int mid = (low+high)/2;`, plus non-standard `high = nums.size()` with `low <= high && low < nums.size()`)
     - `1]. DSA + CP/1]. DSA/4]. Striver Series/30 Days of SDE Sheet/C++/11]. Day-11 (Binary Search)/Leetcode/4]. Search element in a sorted and rotated array.cpp:6` (`int mid = (l+r) / 2;`)
     - `1]. DSA + CP/1]. DSA/4]. Striver Series/30 Days of SDE Sheet/C++/11]. Day-11 (Binary Search)/SPOJ/8]. Aggressive Cows.cpp:31` (`int mid = (low + high) >> 1;`)
     - `1]. DSA + CP/1]. DSA/3]. 450 DSA by Love Babbar/C++/01]. Array/_16)_Count_Inversions.cpp:16`, `Java/01]. Array/_02)_Max_Min_Element.java:42`, `_06)_Union_intersection_ofSorted_Arrays.java:64`
     - `1]. DSA + CP/2]. Competitive Programming/04]. Coding Ninjas/.../066]. Kth Element of Two Sorted Arrays.cpp:19`, `012]. Count Inversions.cpp:26`, `018]. Reverse Pairs.cpp:34`

8. **Dynamic Programming & C++ VLA Defects — 102 VLA hits (Severity: High)**
   - Non-standard VLAs (`int dp[n+1]={0};`) fail compilation under `-std=c++20` with Clang/MSVC in `_3)_Number of Coins.cpp:5`, `_5)_Ladders Problem Bottom up dp.cpp:4`, `_7)_Friends pairing problem bottom up.cpp:4`, etc.
   - `_5)_Ladders Problem Bottom up dp.cpp:5`: `dp[0]=dp[1]=1;` writes out-of-bounds if `n == 0`.
   - `memset` macro `#define mem(a,x) memset(a,x,sizeof(a))` appears in 25+ HackerEarth Codemonk files (safe only for `0`/`-1`, hazardous for general ints).

9. **Duplicate / Stale DSA Index (`1]. Data Structures/Readme.md` vs `01]. Array/Readme.md`, Severity: Medium)**
   - Both files contain nearly identical 44-line `## Arrays` tables claiming `Arrays-44` while listing only 28 rows, with typo `Stock Buy & Shell`, 18 broken `master` links, and external fork links (`github.com/Wenodh/...`).

---

## 5. Prioritized Recommendations for Phase 2+

| Priority | Action Item | Scope |
|---|---|---|
| **P0 (Critical)** | Resolve the 12 files with Git merge conflict markers (`<<<<<<< HEAD`), fix `Day_14.py` indentation, and fix `Heap.ts` (`Math.floor`, `compare > 0`). | 14 files |
| **P0 (Critical)** | Fix algorithmic bugs in `Searching_Algorithms_Explanations.md` (`l <= r`, `l + (r-l)/2`), `Sorting_Algorithm_Explainations.md` (MergeSort/QuickSort/SelectionSort + complete Insertion Sort), `BinarSearch.java`, `MergeSort.java`, `QuickSort.java`, and all 28 `(low+high)/2` instances. | ~36 files |
| **P1 (High)** | Confirm branch (`feat/v2-modernization` vs `refactor/v2-modernization`), migrate via `git mv` to URL-safe lowercase kebab-case structure (`content/dsa/...`, `projects/...`), and generate `MIGRATION_MAP.md`. | Full tree |
| **P1 (High)** | Convert all 682+ C++ / Java / Python LeetCode-style snippets into standalone, compilable, testable programs (with driver + `main()` / `pytest` / `assert` suites), replace VLAs with `std::vector`, remove `register`, and guard/replace `<bits/stdc++.h>`. | ~1,000+ code files |
| **P1 (High)** | Replace all 350 broken GitHub self-links and 507 `master` URLs with verified relative Markdown links; update `README.md`, `Learn.md`, `Repository_Status.md`, `CONTRIBUTING.md`, `.github/workflows/codeql-analysis.yml` (`checkout@v4`, `codeql-action@v3`), and `.github/PULL_REQUEST_TEMPLATE.md`. | Docs & CI |
| **P1 (High)** | Populate `3]. System Design/` (LLD + HLD), `1]. DSA + CP/2]. Competitive Programming/14]. AtCoder/Readme.md`, and empty CodeChef/Striver files (`STNGAME.cpp`, `6]. Stock buy and Sell.cpp`). | Empty content |
| **P2 (Medium)** | Remove the 2,218 empty `Add Contents.txt` / `Add_context.txt` and 661 whitespace-only `Add Context.txt` files; deduplicate identical CodeChef `Div. 1-4` and project duplicates; archive/annotate discontinued platforms (Google Code Jam/Kick Start/Hash Code, `binarysearch.com`). | ~3,000+ junk/dup files |
| **P3 (Low)** | Clean up CV dataset duplicates, check large binary assets / `package-lock.json` policy, and strip IPython `??` cells from the 4 CV notebooks. | Projects & media |

---

# Phase 2: Cleanup, Deduplication & URL-Safe Restructure

**Branch:** `feat/v2-modernization` · **Date:** 2026-12-01 · **Status:** complete, uncommitted (awaiting maintainer commit)

Phase 2 was started by one tool and finished by another. The first pass (`purge_placeholders.py`, `migrate_repo.py --apply`, `rewrite_links.py`, `build_catalog.py`) stopped with the work below unfinished; the completion pass is logged separately so nothing is double counted.

## P2.1 Scripts (all in `scripts/`, all re-runnable; a second run reports 0 changes)

| Script | Purpose |
|---|---|
| `purge_placeholders.py` | Purges placeholder `.txt`, corrupted `.xlsx`-as-`Readme.md`, legacy lockfiles; regenerates `REMAINING_STUBS.md` |
| `migrate_repo.py` | First-pass dedup + `git mv` into the v2 tree; writes `_migration_map.json` |
| `finish_migration.py` | Completion pass: leftover moves, rule-based dedup, final renames; regenerates `MIGRATION_MAP.md` |
| `fix_project_refs.py` | Repairs code references broken by renamed project folders/files, then verifies them |
| `fix_notebooks.py` | Classifies notebooks, replaces IPython `??` cells, `ast`-checks every code cell |
| `rewrite_links.py` | Rewrites self-referential GitHub URLs and relative links from the migration map |
| `update_docs.py` | Retires dead Google contest links; regenerates the `CONTRIBUTING.md` tree from the real layout |
| `restore_platform_dirs.py` | Restores Xcode/Gradle-mandated folder names; writes `platform_dir_exceptions.txt` |
| `check_links.py` | Verification gate: case-exact internal link checker |
| `build_catalog.py` | Generates `catalog.json` / `CATALOG.md` from `content/` |

## P2.2 Defects found in the first pass and fixed in the completion pass

| # | Defect | Fix |
|---|---|---|
| 1 | **44 tracked files were never migrated.** `migrate_repo.py` parsed `git ls-files` with default path quoting, so every file with a non-ASCII character in its name (21 solutions containing a typographic `’`, 23 face-mask dataset images) failed the `exists()` check and was silently skipped, leaving `1]. DSA + CP/` and `4]. Projects/` on disk. | `finish_migration.py` reads `git ls-files -z` with `core.quotepath=off`; all 44 moved. |
| 2 | Because those legacy folders still existed, `rewrite_links.py` treated **28 legacy links in `README.md` and 1 in `content/competitive-programming/README.md`** as valid and left them pointing at `1]. DSA + CP/...`. | Re-ran after the folders were gone: 32 links rewritten. |
| 3 | 1 migrated file name still contained `=` (`0-0-u=458093892-...jpg`). | Renamed to `[a-z0-9.-]`. |
| 4 | `Work@Tech` was slugified to the meaningless `work-tech`. | `git mv` to `work-at-tech`; 4 README links updated. |
| 5 | **Renaming project-internal folders broke code that referenced them** (not detected by the first pass). | 62 references fixed by `fix_project_refs.py` — see P2.5. |
| 6 | Only 212 duplicates were consolidated; 133 identical groups remained. | 99 more consolidated; 46 groups retained deliberately — see P2.4. |
| 7 | `REMAINING_STUBS.md` listed pre-migration paths and missed a 1-byte `.rs` stub. | Regenerated with v2 paths; stub detection now covers every small text file. |
| 8 | `AGENTS.md` Rule #2 named `refactor/v2-modernization`. | Now `feat/v2-modernization`. `CLAUDE.md` is a one-line `@AGENTS.md` import so the two cannot drift. |

## P2.3 Purge (exact counts, from `git diff --cached --no-renames HEAD`)

- Placeholder files removed: **2,883** = `Add Contents.txt` 2,219 + `Add Context.txt` 661 + `Add_context.txt` 3. (Phase 1 estimated 2,879; the request cited ~2,889.)
- Corrupted blank `.xlsx` files saved as `Readme.md` (LeetCode Study Plan / Explore Card): **18**.
- Legacy lockfiles removed from `legacy-archive/01-google-clone` and `02-netflix-clone`: **2**. Lockfiles remaining anywhere in the repo: **0**.
- IDE / hosting cache files removed (`.idea/`, `.firebase/`): **8**.
- Stale indexes retired: `Repository_Status.md`, `Learn.md` (**2**).
- Genuine stubs kept for Phase 3/4: **7** (listed in `REMAINING_STUBS.md`).

## P2.4 Deduplication

**311 duplicate files consolidated** into a canonical path, each recorded in `MIGRATION_MAP.md` as `Consolidated duplicate`:

| Pass | Files | Rules |
|---|---|---|
| First | 212 | CodeChef `Div. 1-4` copies; LeetCode contest vs problem copies; Coding Ninjas "Striver sheet" vs Striver sheet; HackerEarth Codemonk vs All Problems |
| Completion | 99 | Face-mask dataset byte-identical images (85); Coding Ninjas "Striver sheet" copies hidden by defect #1 (7); GfG curated-list copies (3); HackerRank tree solutions mis-filed under stacks (3); stray `res/img.png` duplicate of `drawable/wind_icon.png` (1) |

**46 identical groups (95 files) deliberately NOT consolidated**, because merging them would break something:

- 37 groups are assets each project needs its own copy of to run standalone: `04-basic-notepad` / `05-advanced-notepad` icons + `TextEditor.py` (26), Create-React-App boilerplate shared by three React apps (8), analog-clock assets (2), `_img.jpg` shared by two JS demos (1).
- 3 groups are platform-mandated twins (Android `ic_launcher.xml` / `ic_launcher_round.xml`, `ic_main*.xml`, Xcode `Contents.json`).
- 6 groups are **content defects for Phase 3**, not storage duplicates — two different problems carrying the same file:
  - `hackerrank/.../03-python/1-introduction/05-division.py` == `06-loops.py`
  - `striver-sde-sheet/cpp/23-day-23-graph/leetcode/05-detect-a-cycle-in-undirected-graph-using-dfs.cpp` == `06-...-directed-graph-using-dfs.cpp`
  - `.../23-day-23-graph/leetcode/04-...-undirected-graph-using-bfs.cpp` == `07-...-directed-graph-using-bfs.cpp`
  - `.../17-day-17-binary-tree/leetcode/1-inorder-traversal.cpp` == `4-morris-inorder-traversal.cpp`
  - `.../08-day-8-greedy-algorithm/geeksforgeeks/1-n-meetings-in-one-room.cpp` == `6-activity-selection.cpp` (plausibly legitimate)
  - `.../12-day-12-heaps/leetcode/4-find-median-from-data-stream.cpp` == `.../22-day-22-.../2-find-median-in-a-stream-of-running-integers.cpp` (same problem listed on two days)

## P2.5 Restructure and renames

- **6,358 files moved with `git mv`** into `content/`, `roadmaps/`, `assets/`. Tracked files: 9,593 at `HEAD` -> 6,369 staged.
- Java files keep `ClassName.java` casing; files inside projects that were already URL-safe keep their names (imports depend on them).
- Defunct Google Code Jam / Kick Start / Hash Code solutions archived under `content/competitive-programming/legacy-archive/google-competitions/`. `codingcompetitions.withgoogle.com` was verified dead (HTTP 404, 2026-12-01); **33 links** repointed to `https://github.com/google/coding-competitions-archive` (verified HTTP 200) and a "discontinued" banner added.
- 2021-era clones archived under `content/projects/legacy-archive/` (`01-google-clone`, `02-netflix-clone`, `008-real-time-face-mask-detection`).

**Code references repaired after folder/file renames (62, `fix_project_refs.py`):**

| Project | Change | Verification run |
|---|---|---|
| `23-hms-react-php-golang` | 29 imports across 8 files (`./Components/...` -> `./components/...`, `Routes`, `Patient`, `Doctor`, `Admin`, `Department`, `Feedback`) | All 60 relative imports resolve to a real file with exact case: **0 unresolved** |
| `11-image-filter/src/main.py` | 25 `Output images` paths -> `output-images` | `compile()` OK; `ruff --select E9,F63,F7,F82` clean |
| `008-real-time-face-mask-detection` | `face_detector\...` -> `face-detector/...` (also removes a Windows-only backslash path); dataset categories -> `with-mask` / `without-mask` | `compile()` OK; ruff clean |
| `012-fault-detection-in-image` | `Test images` -> `test-images` in `.py` (2) and `.ipynb` (1) | `compile()` OK; notebook JSON + `ast` OK |
| `01-linear-regression` | `Life Expectancy Data.csv` -> `life-expectancy-data.csv` | notebook JSON + `ast` OK |
| `favouriteplaces` app icon | `Group 121.png` -> `group-121.png` in `Contents.json` | JSON parses |

These were syntax/resolution checks only. **No project was built or executed** (no `npm install`, no TensorFlow/OpenCV/PyQt run).

## P2.6 Platform-mandated folder names (approved exceptions to the `[a-z0-9-]` rule)

The strict folder rule broke two toolchains whose folder names are part of the format. With maintainer approval (2026-12-01) the original names were restored by `scripts/restore_platform_dirs.py` (`git mv`, original names taken from the migration map) and are listed in `scripts/platform_dir_exceptions.txt`:

- **iOS `favouriteplaces`** (16 folders): `FavouritePlaces.xcodeproj`, `project.xcworkspace`, `Aanuj.xcuserdatad` (x2), `FavouritePlaces`, `Assets.xcassets`, `AccentColor.colorset`, `AppIcon.appiconset`, `Documentation.docc`, `Places.xcdatamodeld`, `Model.xcdatamodel`, `Preview Content`, `Preview Assets.xcassets`, `Views`, `FavouritePlacesTests`, `FavouritePlacesUITests`.
- **Android `weather-application`** (1 folder): `app/src/androidTest`.

The project root folders and every file name remain URL-safe. Verification: all 14 group-relative `path =` entries in `project.pbxproj` resolve to an existing file/folder (0 missing). `xcodebuild -list` could **not** be run (only Command Line Tools are installed, no full Xcode), and no Gradle build was run, so neither project has been opened or built.

## P2.7 Notebooks

- 12 notebooks scanned; **all 12 are genuine ML / computer-vision / NLP notebooks and stay `.ipynb`**. There are no pure-note or DSA notebooks in the repository, so nothing was converted to `.md` + `.py`.
- 4 IPython introspection cells replaced with `help(...)` (`mp_drawing.DrawingSpec??` in `002`, `003`, `006`; `mp_drawing.draw_landmarks??` in `004`). All code cells in all 12 notebooks now pass `ast.parse`. Notebooks were not executed.
- Stored cell *outputs* in `fault-detection.ipynb` still print the old `Test image N.jpg` names (historical output, left untouched).

## P2.8 Verification gate (final run)

| Check | Command | Result |
|---|---|---|
| Non-URL-safe folder names under `content/`, `roadmaps/`, `scripts/`, `assets/` | `find ... -type d` vs `^[a-z0-9-]+$`, minus `scripts/platform_dir_exceptions.txt` | **0** unapproved; 17 approved platform exceptions (P2.6) |
| File names outside `[A-Za-z0-9._-]` | `find ... -type f` | **0** |
| Legacy top-level folders remaining | `git ls-files` | **0** |
| Broken internal links | `scripts/check_links.py` (82 `.md`, 351 internal links, case-exact) | **0** |
| Self-referential GitHub `tree/blob/raw` URLs | `scripts/check_links.py` | **0** |
| Links with legacy `%5D` / `]. ` syntax | `scripts/check_links.py` | **0** |
| Lockfiles | `find` | **0** |
| Scripts | `py_compile` on all 10; `ruff --select E,F,W,B,I` | compile OK; 8 style findings remain in first-pass scripts (unused loop variables, `B023`), no errors |

Not covered by the gate: the 3,402 external links were not fetched; `#anchor` fragments are not validated; links inside notebook Markdown cells are not checked.

## P2.9 Carried into Phase 3

- `content/dsa/problems/` does not exist yet: no existing file maps to it, and an empty folder or placeholder README would violate Rule 4.
- 7 stubs in `REMAINING_STUBS.md`; 6 same-file-for-different-problem defects in P2.4.
- First-pass authored READMEs (`roadmaps/*`, `content/dsa/patterns`, `content/system-design/*`, `blind-75-neetcode-150`, `apna-college`) are 226–1,062 bytes each and need real content.
- `catalog.json` (760 KB) and `scripts/_migration_map.json` (1.7 MB) are generated artifacts; decide whether to commit or gitignore them.
- All Phase 1 code defects (merge-conflict markers, compile failures) are untouched by Phase 2.

---

# Phase 3: Bug Fixes, Completion & Verification

**Branch:** `feat/v2-modernization` (on top of Phase 2 commit `533dc146`) · **Date:** 2026-12-01 · **Status:** complete, uncommitted

## P3.0 What "verified" means in this phase (read this first)

`scripts/verify_all.py` exits 0 with **0 failures**. The strength of that statement differs by file type:

| Scope | Files | Check performed |
|---|---:|---|
| Flagship problems (`content/dsa/problems/`) | 93 solutions (31 problems x C++/Python/Java) | **Built and executed against test cases** (190 cases in total); output must match |
| SQL practice set | 16 `.sql` | **Executed** with `sqlite3`; 14 query outputs compared with expected files |
| All other C++ / C | 980 | Compiles with `g++ -std=c++17 -fsyntax-only -Werror=vla`; separately, all 1,000 `.cpp` files were **built and linked** (0 link failures) |
| All other Python | 316 | `compile()` + ruff `E9,F63,F7,F82` (syntax errors, undefined names) |
| All other Java | 142 | `javac` |
| JavaScript / TypeScript | 193 / 2 | `node --check` / Node type-stripping + syntax check |

So: **every file compiles or parses; only the flagship problems, the SQL set and the individually listed fixes below were run.** 586 C++ online-judge snippets now build as standalone programs but carry a compile-check `main()` that runs **no test cases** (see P3.4). 23 files are skipped with a recorded reason (P3.8).

Compiler: Apple Clang 21 only. GCC on Linux was **not** available here, so "also builds with GCC" is unverified; the changes (standard headers only, no VLAs, no `register`, no `ext/pb_ds`) remove the known Clang/GCC differences.

## P3.1 Baseline -> result (`scripts/verify_all.py`)

| Language | Baseline failures | After Phase 3 |
|---|---:|---:|
| C / C++ | 835 of 980 | 0 of 1,011 |
| Python | 40 of 318 | 0 of 347 |
| Java | 65 of 153 | 0 of 142 checked (11 skipped) |
| TypeScript | 2 of 2 (checker could not parse TS; fixed in the verifier) | 0 of 2 |
| JavaScript | 0 of 193 | 0 of 193 |
| **Total** | **942** | **0** |

## P3.2 Merge conflicts (12 files) — `scripts/resolve_conflicts.py`

- 11 files (`SelectionSort.java` + 10 HackerRank Java files): both sides were identical apart from whitespace; HEAD side kept. All 11 compile; `SelectionSort`, `JavaAnagrams`, `JavaStringReverse` were run with sample input and printed the expected output.
- `0011-container-with-most-water.py`: sides differed. Kept the HEAD side (standard two-pointer); added the missing `typing` import and assertions for the two LeetCode examples (pass).

## P3.3 Documented teaching / algorithm bugs (Phase 1 section 4)

| File | Fix | Verified by |
|---|---|---|
| `searching-algorithms-explanations.md` | Heading (said "Sorting"), `while l <= r`, `mid <- l + (r - l) / 2`, typos; added a "two details that are easy to get wrong" section and a worked trace | Review |
| `sorting-algorithms-explanations.md` | MergeSort right half `A[m...n-1]` with `n - m` elements; trace now 8 elements; `if i = p` moved out of the loop; QuickSort `i <- l`, bounded left scan, pivot description consistent; SelectionSort single swap; BubbleSort early exit; **Insertion Sort section written** (algorithm, trace, stability); complexity table added | Review |
| `heap.ts` | `Math.floor(i / 2)`; `compare > 0` | Executed with Node: extracts `99 93 54 45 24 4` |
| `BinarySearch.java` (class was `BinarSearch`) | Array sized to `n`, search bound `n - 1`, overflow-safe midpoint, returns the index | Executed: found at index 0 (1 element) and 4 |
| `MergeSort.java`, `QuickSort.java` | Removed `MAX = 10`; temp buffer sized to the range; overflow-safe midpoint | Executed with 13 elements (previously crashed above 10): sorted correctly |
| `02-recursive-binary-search.py` | Index-bound recursion (`O(log n)`, returns the index); name typo fixed | 6 assertions pass |
| Midpoint overflow `(l + r) / 2`, `>> 1` | 35 sites in 33 C++ files + 2 Java files -> `l + (r - l) / 2` | Compile; see note below |
| `0035-search-insert-position.cpp` | Rewritten as a half-open lower bound | 7 assertions pass |
| `5-ladders-...dp.cpp`, `7-friends-pairing...cpp`, `040-print-n-bonacci-numbers.cpp` | Out-of-bounds writes when `n == 0` / `m <= n` | Executed under ASan + UBSan, including `n = 0` |
| `26-star-pattern-2.cpp` | `int i, j, int n;` and missing loop braces | Compile |

Midpoint note: 13 of the rewrites were first generated as `high + (low - high) / 2`, which rounds the other way; this was caught in review and corrected to `low + (high - low) / 2` before anything was kept. For ranges with a negative `l + r` the new form floors where the old one truncated toward zero.

## P3.4 C++ (`fix_cpp.py`, `fix_cpp_pass2.py`, `fix_cpp_manual.py`)

| Change | Count |
|---|---:|
| `#include <bits/stdc++.h>` replaced by the standard headers each file uses | 404 files (Phase 1 estimated 310) |
| Snippets given headers + `using namespace std;` | 588 files |
| Judge-provided types defined (`TreeNode`, `ListNode`, `Node`, `BinaryTreeNode<T>`, ...) from the members each snippet uses | 121 files |
| `class Solution` declaration generated for InterviewBit `Solution::method` files | 14 files |
| Compile-check `main()` added (**no test cases**) | 586 files |
| Variable-length arrays converted to `std::vector` | 135 declarations (132 by script, 3 by hand; Phase 1 estimated 102). 22 files use the fallback form `vector<T> a_storage(n); T *a = a_storage.data();` because the array is passed to pointer-taking helpers |
| `register` removed | 5 files |
| GCC-only `ext/pb_ds` includes (unused) removed | 4 Codeforces files |
| CRLF line endings normalised to LF as a side effect of rewriting | 148 files |

Individual fixes: undeclared `n` in `01-cumulative-sum.cpp` (plus empty-array guard); `__gcd` -> `std::gcd`; user class `stack` renamed (clashed with `std::stack`) and its print loop off-by-one fixed; global `size` renamed (clashed with `std::size`); un-commented URL line; C++20 `auto` parameter rewritten as a template; `List` node defined; the celebrity problem given a matrix-backed `knows()` and 3 assertions (pass).

Known limits: a vector is zero-initialised where the raw array was not (code that read uninitialised elements had undefined behaviour before and now reads 0). The 586 snippet files and the VLA conversions other than the four programs in P3.3 were compiled and linked but **not executed**.

## P3.5 Java (`fix_java.py`) and Python (`fix_python.py`)

- Java: 41 files fixed by script — public class renamed to match the file name (the Phase 2 rename had left e.g. `ReverseString.java` declaring `ReverseArray`), `import java.util.*` added, `ListNode` / `TreeNode` defined. By hand: stray `.` in `PostorderTraversal.java`; `NQueens.java` class name (its own `main` referenced `NQueens`), executed for `n = 4` (2 solutions, correct).
- Python: `day-14.py` `TabError` fixed and executed; 33 files given `typing` imports / node classes / stdlib imports from a fixed table. By hand: `18-tree-inorder-traversal.py` called `postOrder` (executed: `1 2 3`); both notepad `TextEditor.py` files read an undefined `replace_text` and passed an invalid `widget=30` option (now `replace_input.get()` / `width=30`; compiled, GUI not run); `10-curve-fitting.../main.py` missing `wave` / `Thread` imports. Removed `tempCodeRunnerFile.py` (a one-word editor temp file).

## P3.6 Stubs completed (all 7 from `REMAINING_STUBS.md`) and wrong-content files

| File | Result |
|---|---|
| `stngame.cpp` (CodeChef START26) | Statement fetched from the CodeChef API; greedy solution; sample output matches; **agrees with a brute-force minimax on 385 random games** |
| `6-stock-buy-and-sell.cpp` (InterviewBit) | Implemented; 6 assertions pass |
| `001-search-element.rs` | Implemented; **not compiled — no Rust toolchain on this machine** |
| `system-design/README.md`, `atcoder/README.md` | Written (interview framework and track guide; platform guide). No solutions exist for AtCoder yet and the README says so |
| `App.css`, `utilities.css` | Legitimately empty stylesheets that are imported by the apps; now carry a comment saying so |

Phase 2 flagged pairs of *different* problems with identical files. Resolved: `05-division.py` was a copy of the loops solution (removed; `06-loops.py` -> `05-loops.py`); the two "undirected graph cycle" files contained Course Schedule (directed) code and were rewritten (6 assertions each pass); `4-morris-inorder-traversal.cpp` was a stack traversal and is now a real Morris traversal (assertions pass, including that the tree is restored). Left as is: n-meetings / activity-selection and the two find-median files (same problem under two names).

## P3.7 Flagship problems and SQL

- `content/dsa/problems/`: **31 problems**, each `<slug>/` with `meta.yaml` (level: 13 beginner, 16 intermediate, 2 experienced), layered `problem.md`, `tests.json`, `solution.cpp`, `solution.py`, `Solution.java`. Generated from `scripts/problem_defs.py` by `scripts/gen_problems.py`. All 93 solutions pass all tests; a deliberately wrong expected value makes all three fail (checked).
- **Coverage is partial:** 27 of Blind 75, 31 of NeetCode 150, 17 of the Striver SDE sheet, 16 of Love Babbar 450. The existing sheet folders were not restructured into slug folders.
- `content/cs-fundamentals/dbms-and-sql/sql/practice/`: `schema.sql`, `seed.sql`, 14 queries (beginner to recursive CTE / window functions) with expected outputs that were checked by hand before being frozen.

## P3.8 Skipped by the verifier (`scripts/verify_skips.json`)

- 11 Android app Java files: need the Android SDK and Gradle. Documented in the app's new `README.md`.
- 12 HackerRank SQL files: MySQL dialect, several unterminated statements per file, HackerRank's tables not included.

## P3.9 Not done / carried forward

- Real test cases for the 586 compile-only C++ snippets and for the Java/Python judge snippets.
- The remaining Blind 75 / NeetCode 150 / Striver / Babbar problems in the standardized layout.
- A GCC/Linux run of `verify_all.py` (for example in CI).
- Non-critical ruff findings (unused imports, import order, bare `except`) in content were not touched.
- Roadmap and system-design track READMEs are still short overviews.

---

# Phases 4 & 5: Curriculum, CI/CD and Final Polish

**Branch:** `feat/v2-modernization` (on top of Phase 3 commit `a0fda47c`) · **Date:** 2026-12-02 · **Status:** complete, uncommitted

## P4.1 What was added

| Area | Files | How it was checked |
|---|---|---|
| Beginner roadmap | `roadmaps/01-beginner-foundation/`: track + `language-basics`, `complexity-visual-guide`, `recursion-intuition`, `git-basics`, `first-portfolio-projects` | All 15 code blocks extracted and run (Python executed with assertions; the Java and C++ word-count programs compiled and run, same output) |
| Intermediate roadmap | `roadmaps/02-intermediate-sde/README.md`, `project-blueprints.md` (web, mobile, AI/ML, blockchain) | Links |
| Experienced roadmap | `roadmaps/03-experienced-senior-ai/README.md` | Links |
| CS fundamentals | OS, DBMS, networks, OOP and concurrency rewritten: 25 Mermaid diagrams, 43 comparison tables, a Top 25 question set with answer rubrics per subject | The 12 Java blocks in the OOP page compile and were run; the page-replacement example was checked by script; the rest by review |
| LLD machine coding | 5 designs (parking lot, Splitwise, LRU cache, rate limiter, elevator): README + Python module + tests each | **114 unit tests pass** (`pytest`, re-run independently; also part of `verify_all.py` and CI) |
| HLD | `trade-off-matrices.md` + 10 case studies, each with an architecture flowchart and a sequence diagram | Review. Every scale number is labelled an assumption; designs are framed as interview reference designs, not real company architectures. Estimation arithmetic was hand-checked, not computed |
| AI / LLM system design | Production RAG, hybrid search, LLM serving and inference, agentic sandboxes, evals and guardrails | Review; worked examples (RRF, nDCG, cost model) hand-checked; cost numbers labelled assumed |
| Behavioral and career | `question-bank.md` (72 questions, renamed with `git mv` from the 55-line file), STAR/CARL with 9 example answers by level, Amazon's 16 Leadership Principles (paraphrased), company rubrics, resume/ATS and negotiation guides | Review. Example stories are generic and labelled illustrative; no salary figures or internal rubrics are invented |
| Resources | `content/resources/README.md` rewritten by level | All 43 external links fetched: 39 returned 200; 4 (`leetcode.com`, `codeforces.com`, `netflixtechblog.com`, `uber.com/blog/engineering`) returned 403/406 to an automated client and are assumed live |

Most of the prose in the CS-fundamentals, HLD, AI and behavioral sections was produced by delegated writing passes and then spot-checked, not line-by-line reviewed. Treat it as a solid first edition that benefits from expert review, especially the HLD and AI documents.

## P4.2 What was removed or retired

- `content/resources/important-books-link.md`, `important-resources.md`, `computer-science-prep.md`: affiliate short links (`amzn.to`), tracking redirects (`click.linksynergy.com`), hot-linked cover images and a dead `binarysearch.com` link. Replaced by plain title/author lists.
- All `bit.ly` links and the `profile-counter.glitch.me` view counter (gone with the old README). Remaining occurrences of each pattern in the repository: 0.
- `binarysearch.com` link in `content/competitive-programming/README.md`; Google contests there are now marked discontinued.
- Three YouTube links from the old behavioral file (could not be verified).
- `REMAINING_STUBS.md`: empty after Phase 3, retired. `scripts/purge_placeholders.py` recreates it only if a stub reappears.
- Later renames and removals are recorded in `MIGRATION_MAP.md` (7 retired entries).

## P5.1 CI/CD and governance

| File | Change |
|---|---|
| `.github/workflows/codeql-analysis.yml` | `actions/checkout@v4`, `github/codeql-action@v3`; `autobuild` step dropped (only JavaScript/TypeScript and Python are analysed); legacy archive excluded |
| `.github/workflows/verify-code.yml` (new) | On every PR and push to `master`: ruff, `check_links.py`, `validate_schemas.py`, `pytest`, `verify_all.py`; uploads the JSON report |
| `.github/dependabot.yml` (new) | Version updates only for GitHub Actions and `scripts/requirements.txt` |
| `.github/PULL_REQUEST_TEMPLATE.md`, `ISSUE_TEMPLATE/` | Rewritten for the v2 modules; PRs target `master`; added a content-request template and `config.yml` |
| `CONTRIBUTING.md` | Rewritten (was a copy of the Code of Conduct plus a v1 tree); `develop` references removed |
| `scripts/validate_schemas.py` (new) | `meta.yaml` / `tests.json` schema, stale skip entries, folder-name rule, Mermaid lint, placeholder text |

**Limits to be aware of**

- **The workflows have never run.** They were parsed as YAML and their commands pass locally, but no GitHub Actions run has happened. In particular everything was compiled with Apple Clang only; the first run on Ubuntu/GCC may expose files that rely on Clang's standard library including headers transitively.
- **Dependabot security alerts are not controlled by `dependabot.yml`.** Alerts raised from the `package.json` files in `content/projects/legacy-archive/` must be dismissed or disabled in the repository settings.
- **Mermaid diagrams are linted, not rendered.** The lint checks diagram type, closed fences and balanced quotes/brackets; a diagram can pass it and still fail to render on GitHub.

## P5.2 README

`README.md` went from 1,966 lines to 152: level chooser, module index, quickstart, verification commands and layout. The maintainer block, the contributor table (90 entries) and the placed-students section were moved verbatim to `COMMUNITY.md`.

---

# Final Before vs After

"Before" is the Phase 1 baseline (commit `2393984a`); "After" is the working tree at the end of Phase 5.

| Measure | Before | After |
|---|---:|---:|
| Tracked files | 9,593 | 6,668 |
| Empty placeholder files | 2,883 | 0 |
| Folders with non-URL-safe names | 4,315 | 0 (17 toolchain-mandated exceptions, listed) |
| Identical-content duplicate groups | 330 | 46 kept deliberately (project assets), documented |
| Broken self-referential GitHub links | 350 | 0 |
| Hardcoded `master` blob/tree links | 507 | 0 |
| Internal links checked / broken | not checked | 848 / 0 |
| Files with committed merge-conflict markers | 12 | 0 |
| C++ files compiling standalone on Clang | 138 of 1,189 | 1,011 of 1,011 (and all link) |
| C++ files depending on `bits/stdc++.h` | 404 | 0 |
| Variable-length arrays in C++ | 135 | 0 (rejected by the gate) |
| Java files failing `javac` | 91 of 154 | 0 of 142 checked; 11 Android files skipped |
| Python syntax errors / undefined-name errors | 2 / 73 | 0 / 0 |
| `verify_all.py` failures | 942 (first run) | 0 |
| Solutions executed against tests | 0 | 93 (31 problems x 3 languages, 190 test cases) |
| Unit tests | 0 | 114 (5 LLD designs) |
| Runnable SQL with expected output | 0 | 14 queries |
| Stub / empty content files | 9 | 0 |
| Roadmaps | none | 3 levels, 9 documents |
| System-design content | 1 empty README | 5 LLD designs, 10 HLD case studies + trade-off matrices, 5 AI/LLM guides |
| Behavioral content | 1 file, 55 lines | 7 files, about 1,600 lines |
| Mermaid diagrams | 0 | 81 |
| `README.md` | 1,966 lines | 152 lines |
| CI | CodeQL on retired `@v1`/`@v2` actions | CodeQL `@v3` + a verification workflow on every PR |
| Verification scripts | none | `verify_all.py`, `check_links.py`, `validate_schemas.py` |

## Final gate (2026-12-02)

| Command | Result |
|---|---|
| `python scripts/verify_all.py` | `TOTAL FAILURES: 0` — C/C++ 1,011, Python 357, Java 142 (+11 skipped), JS 193, TS 2, SQL 16 (+12 skipped), problem solutions 93, unit tests 114 |
| `python scripts/check_links.py` | 148 Markdown files, 848 internal links, 0 broken |
| `python scripts/validate_schemas.py` | 31 problem folders, 876 folder names, 81 Mermaid blocks, 0 problems |
| `ruff check content --select E9,F63,F7,F82` | clean |
| `python scripts/build_catalog.py --md` | 2,439 content files indexed |

## Still open after Phase 5

1. First real CI run, including GCC on Linux.
2. Real test cases for the 586 compile-only C++ judge snippets and for the Java / Python judge snippets.
3. Flagship problem coverage: 27 of Blind 75, 31 of NeetCode 150, 17 of Striver SDE, 16 of Love Babbar 450.
4. Expert review of the delegated prose (HLD, AI/LLM, CS fundamentals, behavioral) and a rendered check of all Mermaid diagrams.
5. Skipped by the verifier: 11 Android sources and 12 HackerRank MySQL files. The Rust stub is uncompiled (no toolchain).
6. Legacy-archive Dependabot alerts (repository setting).
7. The `content/dsa/sheets/*` folders keep their original per-day layout; only the 31 flagship problems use the standardized `<slug>/` layout.

---

# Agent Skills and MCP Server (`feat/skills-and-mcp`)

**Date:** 2026-12-02 · **Status:** complete, uncommitted

## What was added

| Area | Files | How it was checked |
|---|---|---|
| Agent Skills | `skills/<name>/` x 7: `dsa-pattern-coach`, `project-builder-coach`, `system-design-architect`, `cs-fundamentals-tutor`, `sql-query-trainer`, `behavioral-star-coach`, `study-plan-generator`. Each `SKILL.md` is about 100 lines with `name`, `description`, `license`, `compatibility`, `metadata`; guides in `references/`, runners in `scripts/`, data and templates in `assets/` | `scripts/validate_skills.py --expect 7`: 0 problems. `npx skills add <repo> --list` discovers all 7 |
| Structured sources | `content/projects/blueprints.yaml` (8 blueprints, all five domains), `roadmaps/roadmap.yaml` (27 milestones, three levels) | The export fails on any missing path, problem slug or project id |
| API exports | `scripts/export_prepverse_api.py` -> `dist/api/{catalog,projects,roadmap,stats}.json` (generated, gitignored) | Run in CI; consumed by the MCP server tests |
| Skill assets | `scripts/sync_skill_assets.py` copies problems, SQL schema/seed/drills, blueprints, roadmap and the four Top 25 banks into the skills so each works when installed alone | `--check` mode is part of `validate_skills.py` |
| MCP server | `mcp-server/` (TypeScript, `@modelcontextprotocol/sdk` 1.32, stdio, `bin: faang-mcp`): 10 tools, 5 resources (one templated), 4 prompts, and the `io.modelcontextprotocol/skills` extension (`skills/list`, `skills/get`, `resources/read` for `skill://` URIs with SHA-256 digests) | `npm test`: **29 tests pass** over an in-memory transport and a real stdio launch |
| CI | `.github/workflows/validate-skills-mcp.yml` | YAML parses; every command in it passes locally. The workflow itself has not run |

## What the MCP tests cover

Every tool is called. Real Python, C++ and Java submissions are compiled and run (accepted, wrong answer, runtime error, timeout, compile error). All 14 SQL reference queries are graded against their own drills; wrong-order and wrong-row-count cases are detected; `ATTACH`, `PRAGMA` and multi-statement input are rejected; writes do not persist. Study plans are checked for length, revision weeks and full milestone coverage for all 12 level/duration pairs. SM-2 intervals are checked against known values. All 44 skill files are read through `resources/read` and compared with the digest and size in the `skills/list` manifest.

Separately, the Python skill scripts and their TypeScript counterparts were compared on 17 inputs (12 plans, 5 README audits): identical output.

## Limits

- **Not published.** `@prepverse/faang-mcp` does not exist on npm, so `npx @prepverse/faang-mcp` does not work yet; the README documents running from a clone. `npx skills add AkashSingh3031/The-Complete-FAANG-Preparation` needs `skills/` on the default branch.
- **`evaluate_solution` is not a security sandbox.** It uses a child process with a temp directory, minimal environment, timeout and output cap, with the user's privileges.
- **No company tags.** The repository has no verified company data; the `company` filter returns nothing and says so.
- **Skills extension.** Implemented from the published extension page (`skills/list`, `skills/get`, manifests, `resources/read`). `resources/directory/read` is not implemented. It was tested only against this server's own client calls, not against a host that consumes the extension.
- **FTS5 index is built in memory at start-up** from the bundled JSON, not at compile time.
- **Coverage follows the repository:** 31 problems, 14 SQL drills, 8 blueprints.
- **Skill content was not tested with a live agent.** The skills are validated for format, links and working scripts; how well an agent follows them was not evaluated.
- Requires Node.js 22.13+ (`node:sqlite`, still flagged experimental by Node).

## Pre-commit fixes on `feat/skills-and-mcp` (2026-12-02)

| Item | Finding | Fix | Check |
|---|---|---|---|
| `gets()` | Still present in 3 files (`01-hello.c`, `04-playing-with-characters.c`, `32-words-in-sentence.cpp`). `gets` was removed from C11 and C++14, so glibc does not declare it and GCC rejects the call; Apple Clang's SDK still declares it, which is why the local gate passed | `fgets` plus newline strip in the two C files; `std::getline` in the C++ file | Compiled with `-std=c11 -Werror=implicit-function-declaration` / `-std=c++17` and run with sample input: output identical in form to the originals. `gets(` occurrences left in `content/`: 0 |
| Legacy-archive manifests | `requirements.txt` (face-mask detection) and two `package.json` files were still live manifests; `requirements.txt` had been edited by merged Dependabot PRs (for example `keras==3.13.2` beside `tensorflow>=1.15.2`) | Renamed with `git mv` to `requirements.legacy.txt` / `package.legacy.json`; added `legacy-archive/README.md` and a README for the face-mask project listing the recorded dependencies; `validate_schemas.py` now fails if a scanner-visible manifest reappears there | `validate_schemas.py`: 0 problems; links: 0 broken |
| CI Node version | Workflow used `'22'` | Now `'>=22.13.0 <23'` with a comment (`node:sqlite`) | YAML parses |

Not resolved by this change: Dependabot security pull requests for the sample projects **outside** `legacy-archive/` that keep real manifests (for example the open `pillow` branch targets `content/projects/iot-and-desktop/.../11-image-filter/src/requirements.txt`). Those need either the same rename or a repository setting. The Ubuntu/GCC result is still unconfirmed until `verify-code` runs on GitHub.

## Dependabot alerts cleared (`fix/clear-dependabot-alerts`, 2026-12-02)

88 open alerts, all on three manifests (queried from the GitHub API before the change).

| Manifest | Alerts | Cause | Fix | Check |
|---|---:|---|---|---|
| `legacy-archive/008-real-time-face-mask-detection/requirements.legacy.txt` | 8 (keras) | The earlier rename still matched `*requirements*.txt`, which GitHub's dependency graph treats as a pip manifest | `git mv` to `legacy-deps.txt`; READMEs and `MIGRATION_MAP.md` updated; `validate_schemas.py` now rejects any `*requirements*.txt` under `legacy-archive/` | Validator: 0 problems, and it flags a file named `x-requirements-old.txt` when one is added |
| `iot-and-desktop/.../11-image-filter/src/requirements.txt` | 56 (Pillow) | Exact pins from a 2021 freeze, plus `skimage==0.0` (a dummy PyPI package; the real one is `scikit-image`) | Replaced with six minimum constraints matching what `main.py` imports: `numpy>=1.26`, `opencv-python>=4.8.1.78`, `matplotlib>=3.8`, `pillow>=13.0.0`, `PyQt5>=5.15.6`, `scikit-image>=0.22` | Installed into a clean Python 3.11 environment (numpy 2.4.6, OpenCV 5.1.0, matplotlib 3.11.2, Pillow 13.0.0, scikit-image 0.26.0) and ran, headless, every OpenCV / scikit-image / Pillow / matplotlib call the app uses on `img/lenna.png`, and loaded `filter.ui` with PyQt5 (37 widgets). The GUI was not operated interactively |
| `web/.../23-hms-react-php-golang/client/package.json` | 24 (axios 23, js-cookie 1) | `axios ^0.21.1`, `js-cookie ^2.2.1` | Kept the project active: `axios ^0.35.0` (same 0.x API), `js-cookie ^3.0.7`. Also added the missing `jwt-decode ^3.1.2`, which three source files import but the manifest never declared | The full manifest resolves (`npm install --package-lock-only`: axios 0.35.0, js-cookie 3.0.8, jwt-decode 3.1.2, react-scripts 4.0.3). A Node script exercised `axios.post` / `axios.get` with headers against a local server, `Cookies.get/set/remove`, and the default `jwt-decode` import, in the shapes the client uses. The React app itself was not built or run |

Not verified until GitHub rescans after merge: that the open-alert count actually reaches 0. The HMS client still depends on `react-scripts 4.0.3`; its transitive dependencies would raise alerts if a lockfile were ever committed there.

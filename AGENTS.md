# Repository Agent & Contributor Guidelines (v2)

## Overview
`The-Complete-FAANG-Preparation` is a multi-level (Beginner -> Intermediate -> Experienced) interview & software engineering platform organized into `roadmaps/`, `content/`, and `scripts/`.

## Engineering Rules
1. **Default Branch:** Target pull requests against `master`. Keep `archive/v1-legacy` untouched.
2. **URL-Safe Naming:** All directories and new content files must use lowercase kebab-case (`[a-z0-9-]`), except where Java `ClassName.java` rules require PascalCase.
3. **Never Claim Unverified Code:** Every added or modified solution/test must pass `python scripts/verify_all.py`.
4. **Problem Structure:** Normalized DSA problems under `content/dsa/problems/<slug>/` must include `meta.yaml`, `problem.md`, `tests.json`, and verified `solutions/`.
5. **No Broken Links or Junk:** Do not commit `.DS_Store`, `node_modules/`, `.venv/`, build binaries, or empty placeholder `.txt` files. Keep `catalog.json` synced via `scripts/build_catalog.py`.

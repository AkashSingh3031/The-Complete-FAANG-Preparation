# PrepVerse lessons

These Markdown files are the lessons shown at [prepverse.vercel.app/docs](https://prepverse.vercel.app/docs).
Each lesson page on the site has an **Edit this page** link that opens the matching file here.

## How an edit reaches the site

1. Open a pull request that changes a file in this folder.
2. After it is merged to `master`, the site's scheduled sync copies this folder into the site.
   The sync runs twice a day; a maintainer can also run it by hand.
3. The site rebuilds and the change is live.

## What lives here

| Folder | Track on the site |
|---|---|
| `getting-started/` | Getting Started (the docs home page itself is part of the site, not this folder) |
| `python-foundation/` | Python |
| `java/` | Java |
| `dsa/` | Data Structures & Algorithms |
| `os/`, `dbms/`, `networks/` | CS Fundamentals |
| `web-dev/` | Web Development |
| `ml-ds/` | ML and Data Science |
| `system-design/` | System Design |
| `interview/` | Interview Preparation |
| `projects/`, `resources/` | Projects, Books and Resources |

## Writing rules

- Keep the front matter at the top of each file (`id`, `title`, `description`). The `id` and the
  file name decide the page's address, so do not rename either: the site's navigation refers to them.
- A new lesson also needs an entry in the site's navigation. Open an issue for that; the navigation
  is not in this repository.
- Links that start with `/docs/` or another `/` path point at pages on the website, not at files
  in this repository. That is why this folder is skipped by `scripts/check_links.py`.
- Callouts use the site's syntax: `:::tip`, `:::note`, `:::info`, `:::caution`, `:::danger`,
  each closed with `:::`.
- Plain Markdown only. Files here must not import site components.
- One sentence for `description`, 60 to 160 characters: it is the text search engines show.

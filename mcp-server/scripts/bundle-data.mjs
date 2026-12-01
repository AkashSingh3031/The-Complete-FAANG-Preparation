#!/usr/bin/env node
// Copy everything the server needs at runtime into mcp-server/data/ so the published
// package is self-contained:
//   data/api/*.json          <- ../dist/api (python scripts/export_prepverse_api.py)
//   data/skills/<name>/...   <- ../skills
//   data/problems/<slug>/... <- tests.json + verified solutions
//   data/sql/{schema,seed}.sql
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const pkg = join(here, '..');
const repo = join(pkg, '..');
const out = join(pkg, 'data');
const api = join(repo, 'dist', 'api');

if (!existsSync(join(api, 'catalog.json'))) {
  console.error('dist/api/catalog.json not found. Run from the repository root first:\n  python scripts/export_prepverse_api.py');
  process.exit(1);
}
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });

cpSync(api, join(out, 'api'), { recursive: true });
cpSync(join(repo, 'skills'), join(out, 'skills'), {
  recursive: true,
  filter: (src) => !src.includes('__pycache__') && !src.endsWith('.DS_Store'),
});

const catalog = JSON.parse(readFileSync(join(api, 'catalog.json'), 'utf8'));
for (const p of catalog.problems) {
  const dst = join(out, 'problems', p.slug);
  mkdirSync(dst, { recursive: true });
  cpSync(join(repo, p.path, 'tests.json'), join(dst, 'tests.json'));
  for (const file of Object.values(p.solutions)) {
    cpSync(join(repo, file), join(dst, file.split('/').pop()));
  }
}
const sql = join(repo, 'content', 'cs-fundamentals', 'dbms-and-sql', 'sql', 'practice');
mkdirSync(join(out, 'sql'), { recursive: true });
for (const f of ['schema.sql', 'seed.sql']) cpSync(join(sql, f), join(out, 'sql', f));

const skills = readdirSync(join(out, 'skills'), { withFileTypes: true }).filter((d) => d.isDirectory()).length;
writeFileSync(join(out, 'manifest.json'), JSON.stringify({ source_commit: catalog.source_commit, problems: catalog.problems.length, skills }, null, 2) + '\n');
console.log(`bundled ${catalog.problems.length} problems, ${skills} skills, ${catalog.sql_drills.length} SQL drills -> data/`);

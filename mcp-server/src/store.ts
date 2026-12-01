// Read-only data layer: loads the bundled JSON once and builds an in-memory SQLite FTS5
// index for free-text search.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { fileURLToPath } from 'node:url';

export interface Problem {
  slug: string; title: string; level: string; difficulty: string; topics: string[]; sheets: string[];
  companies: string[]; source: string; complexity: { time: string; space: string }; statement: string;
  io_format: string; hints: string[]; going_deeper: string; tests_count: number;
  example: { input: string; expected: string }; path: string; solutions: Record<string, string>;
}
export interface SqlDrill {
  id: string; number: number; title: string; question: string; level: string; reference_sql: string;
  expected_rows: string[][]; path: string;
}
export interface Milestone { title: string; done_when: string }
export interface Blueprint {
  id: string; title: string; domain: string; level: string; estimated_weeks?: number; summary: string;
  skills_practiced: string[]; scope: { in: string[]; out: string[] }; milestones: Milestone[];
  verification: string[]; interview_questions: string[]; reference_paths?: string[];
}
export interface RoadmapMilestone {
  id: string; title: string; weeks: [number, number]; outcomes: string[]; resources: string[];
  problems: string[]; projects: string[];
}
export interface RoadmapLevel {
  id: string; title: string; audience: string; weeks: number; hours_per_week: number; doc: string;
  milestones: RoadmapMilestone[]; exit_criteria: string[];
}
export interface Sheet { id: string; title: string; total: number | null; path: string; standardized: number; problem_slugs: string[] }

export interface Store {
  dataDir: string;
  catalog: { source_commit: string; problems: Problem[]; sheets: Sheet[]; patterns: { id: string; title: string; problem_slugs: string[] }[]; companies: string[]; companies_note: string; cs_notes: unknown[]; system_design: unknown[]; sql_drills: SqlDrill[]; behavioral: unknown[] };
  projects: { domains: { id: string; path: string; blueprint_ids: string[]; source_projects_with_readme: unknown[] }[]; blueprints: Blueprint[] };
  roadmap: { levels: RoadmapLevel[] };
  stats: Record<string, unknown>;
  raw: Record<'catalog' | 'projects' | 'roadmap' | 'stats', string>;
  fts: DatabaseSync;
}

export function defaultDataDir(): string {
  if (process.env.FAANG_MCP_DATA) return process.env.FAANG_MCP_DATA;
  // build/src/store.js -> package root is two levels up
  return join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'data');
}

let cached: Store | undefined;

export function loadStore(dataDir = defaultDataDir()): Store {
  if (cached && cached.dataDir === dataDir) return cached;
  const api = join(dataDir, 'api');
  if (!existsSync(join(api, 'catalog.json'))) {
    throw new Error(`Data bundle not found at ${dataDir}. Run "npm run build" in mcp-server/ (after "python scripts/export_prepverse_api.py").`);
  }
  const raw = {
    catalog: readFileSync(join(api, 'catalog.json'), 'utf8'),
    projects: readFileSync(join(api, 'projects.json'), 'utf8'),
    roadmap: readFileSync(join(api, 'roadmap.json'), 'utf8'),
    stats: readFileSync(join(api, 'stats.json'), 'utf8'),
  };
  const catalog = JSON.parse(raw.catalog);
  const projects = JSON.parse(raw.projects);

  const fts = new DatabaseSync(':memory:');
  fts.exec(`
    CREATE VIRTUAL TABLE problems_fts USING fts5(slug UNINDEXED, title, topics, sheets, statement, hints, tokenize='porter unicode61');
    CREATE VIRTUAL TABLE projects_fts USING fts5(id UNINDEXED, title, domain, summary, skills, body, tokenize='porter unicode61');
  `);
  const insP = fts.prepare('INSERT INTO problems_fts VALUES (?, ?, ?, ?, ?, ?)');
  for (const p of catalog.problems as Problem[]) {
    insP.run(p.slug, p.title, p.topics.join(' '), p.sheets.join(' '), p.statement, p.hints.join(' '));
  }
  const insB = fts.prepare('INSERT INTO projects_fts VALUES (?, ?, ?, ?, ?, ?)');
  for (const b of projects.blueprints as Blueprint[]) {
    const body = [...b.scope.in, ...b.milestones.map((m) => m.title), ...b.interview_questions].join(' ');
    insB.run(b.id, b.title, b.domain, b.summary, b.skills_practiced.join(' '), body);
  }
  cached = { dataDir, catalog, projects, roadmap: JSON.parse(raw.roadmap), stats: JSON.parse(raw.stats), raw, fts };
  return cached;
}

/** Turn free text into a safe FTS5 query: quoted prefix terms joined with OR. */
export function ftsQuery(text: string): string | null {
  const terms = text.toLowerCase().match(/[a-z0-9]+/g);
  if (!terms || terms.length === 0) return null;
  return terms.map((t) => `"${t}"*`).join(' OR ');
}

export function ftsRank(store: Store, table: 'problems_fts' | 'projects_fts', key: 'slug' | 'id', text: string): string[] | null {
  const q = ftsQuery(text);
  if (!q) return null;
  const rows = store.fts.prepare(`SELECT ${key} AS k FROM ${table} WHERE ${table} MATCH ? ORDER BY rank`).all(q) as { k: string }[];
  return rows.map((r) => r.k);
}

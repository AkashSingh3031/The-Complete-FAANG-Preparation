import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ftsRank, type Blueprint, type Problem, type Store } from './store.js';

export interface ProblemFilter {
  query?: string; topic?: string; pattern?: string; difficulty?: string; level?: string;
  company?: string; sheet?: string; limit?: number;
}

const norm = (s: string) => s.trim().toLowerCase().replace(/[\s_]+/g, '-');

export function searchProblems(store: Store, f: ProblemFilter) {
  let list: Problem[] = store.catalog.problems;
  const notes: string[] = [];
  if (f.query) {
    const ranked = ftsRank(store, 'problems_fts', 'slug', f.query) ?? [];
    const order = new Map(ranked.map((s, i) => [s, i]));
    list = list.filter((p) => order.has(p.slug)).sort((a, b) => order.get(a.slug)! - order.get(b.slug)!);
  }
  // `topic` and `pattern` both match the problem's topic tags (patterns are topic tags here).
  for (const tag of [f.topic, f.pattern]) {
    if (tag) list = list.filter((p) => p.topics.some((t) => t === norm(tag) || t.includes(norm(tag))));
  }
  if (f.difficulty) list = list.filter((p) => p.difficulty === norm(f.difficulty!));
  if (f.level) list = list.filter((p) => p.level === norm(f.level!));
  if (f.sheet) list = list.filter((p) => p.sheets.includes(norm(f.sheet!)));
  if (f.company) {
    notes.push(store.catalog.companies_note);
    list = list.filter((p) => p.companies.map(norm).includes(norm(f.company!)));
  }
  const limit = Math.min(Math.max(f.limit ?? 20, 1), 50);
  return {
    total: list.length,
    notes,
    problems: list.slice(0, limit).map((p) => ({
      slug: p.slug, title: p.title, level: p.level, difficulty: p.difficulty, topics: p.topics, sheets: p.sheets,
      complexity: p.complexity, tests_count: p.tests_count, languages: Object.keys(p.solutions),
    })),
  };
}

export function getProblemBundle(store: Store, slug: string, opts: { include_solutions?: boolean; hint_level?: number } = {}) {
  const p = store.catalog.problems.find((x) => x.slug === slug);
  if (!p) throw new Error(`Unknown problem "${slug}". Use search_problems to list the ${store.catalog.problems.length} available slugs.`);
  const hintLevel = Math.min(Math.max(opts.hint_level ?? 2, 0), 2);
  const bundle: Record<string, unknown> = {
    slug: p.slug, title: p.title, level: p.level, difficulty: p.difficulty, topics: p.topics, sheets: p.sheets,
    source: p.source, prompt: p.statement, io_format: p.io_format, example: p.example,
    hints: p.hints.slice(0, hintLevel), hints_available: p.hints.length,
    tests_count: p.tests_count,
  };
  if (opts.include_solutions) {
    bundle.complexity = p.complexity;
    bundle.going_deeper = p.going_deeper;
    const solutions: Record<string, string> = {};
    for (const [lang, file] of Object.entries(p.solutions)) {
      solutions[lang] = readFileSync(join(store.dataDir, 'problems', p.slug, file.split('/').pop()!), 'utf8');
    }
    bundle.solutions = solutions;
  } else {
    bundle.note = 'Solutions, complexity and follow-ups are withheld. Pass include_solutions=true once the learner has attempted the problem.';
  }
  return bundle;
}

export function searchProjects(store: Store, f: { query?: string; domain?: string; level?: string; skill?: string }) {
  let list: Blueprint[] = store.projects.blueprints;
  if (f.query) {
    const ranked = ftsRank(store, 'projects_fts', 'id', f.query) ?? [];
    const order = new Map(ranked.map((s, i) => [s, i]));
    list = list.filter((b) => order.has(b.id)).sort((a, b) => order.get(a.id)! - order.get(b.id)!);
  }
  if (f.domain) {
    const d = norm(f.domain);
    const alias: Record<string, string> = { iot: 'iot-and-desktop', desktop: 'iot-and-desktop', 'iot-desktop': 'iot-and-desktop', ai: 'ai-ml', ml: 'ai-ml', 'ai/ml': 'ai-ml' };
    list = list.filter((b) => b.domain === (alias[d] ?? d));
  }
  if (f.level) list = list.filter((b) => b.level === norm(f.level!));
  if (f.skill) list = list.filter((b) => b.skills_practiced.some((s) => s.includes(norm(f.skill!))));
  return {
    total: list.length,
    domains: store.projects.domains.map((d) => d.id),
    projects: list.map((b) => ({
      id: b.id, title: b.title, domain: b.domain, level: b.level, estimated_weeks: b.estimated_weeks ?? null,
      summary: b.summary, skills_practiced: b.skills_practiced, milestones: b.milestones.length,
    })),
  };
}

export function getProjectBlueprint(store: Store, id: string) {
  const b = store.projects.blueprints.find((x) => x.id === id);
  if (!b) throw new Error(`Unknown project "${id}". Use search_projects to list the ${store.projects.blueprints.length} blueprints.`);
  const domain = store.projects.domains.find((d) => d.id === b.domain);
  return { ...b, checklist_skill_resource: `skill://project-builder-coach/references/${b.domain === 'iot-and-desktop' ? 'iot-desktop' : b.domain}-checklist.md`, source_examples_in_repo: domain?.source_projects_with_readme ?? [] };
}

import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { InMemoryTransport } from '@modelcontextprotocol/sdk/inMemory.js';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { after, before, describe, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { z } from 'zod';
import { sm2 } from '../src/progress.js';
import { createServer } from '../src/server.js';
import { parseFrontmatter } from '../src/skills.js';

const here = dirname(fileURLToPath(import.meta.url)); // build/test
const pkgRoot = join(here, '..', '..');
const dataDir = join(pkgRoot, 'data');
const home = mkdtempSync(join(tmpdir(), 'faang-prep-test-'));
process.env.FAANG_PREP_HOME = home;

const has = (cmd: string) => spawnSync(cmd, ['--version'], { stdio: 'ignore' }).status === 0;
const PYTHON = has('python3');
const GXX = has('g++');
const JAVAC = has('javac');

let client: Client;
const Any = z.object({}).passthrough();

async function call(name: string, args: Record<string, unknown> = {}) {
  const res = (await client.callTool({ name, arguments: args })) as { content: { type: string; text: string }[]; isError?: boolean; structuredContent?: Record<string, any> };
  return { isError: res.isError === true, text: res.content[0].text, data: (res.structuredContent ?? {}) as Record<string, any> };
}
const solution = (slug: string, file: string) => readFileSync(join(dataDir, 'problems', slug, file), 'utf8');

before(async () => {
  const [clientTransport, serverTransport] = InMemoryTransport.createLinkedPair();
  const server = createServer(dataDir);
  client = new Client({ name: 'test-harness', version: '1.0.0' });
  await Promise.all([server.connect(serverTransport), client.connect(clientTransport)]);
});
after(async () => {
  await client.close();
  rmSync(home, { recursive: true, force: true });
});

describe('capabilities and listings', () => {
  test('declares resources and the skills extension', () => {
    const caps = client.getServerCapabilities() as Record<string, any>;
    assert.ok(caps.resources, 'resources capability');
    assert.ok(caps.tools && caps.prompts);
    assert.deepEqual(caps.extensions['io.modelcontextprotocol/skills'], {});
  });

  test('lists the ten tools', async () => {
    const { tools } = await client.listTools();
    assert.deepEqual(tools.map((t) => t.name).sort(), [
      'audit_project_readme', 'evaluate_solution', 'generate_study_plan', 'get_due_reviews', 'get_problem_bundle',
      'get_project_blueprint', 'run_sql_drill', 'search_problems', 'search_projects', 'track_progress',
    ]);
    for (const t of tools) assert.ok(t.description && t.description.length > 40, `${t.name} has a description`);
  });

  test('lists the four prompts and renders one', async () => {
    const { prompts } = await client.listPrompts();
    assert.deepEqual(prompts.map((p) => p.name).sort(), ['build-project', 'daily-challenge', 'mock-system-design', 'star-audit']);
    const p = await client.getPrompt({ name: 'star-audit', arguments: { story: 'I fixed a slow query.', level: 'mid' } });
    const text = (p.messages[0].content as { text: string }).text;
    assert.match(text, /I fixed a slow query\./);
    assert.match(text, /skill:\/\/behavioral-star-coach\/SKILL\.md/);
  });
});

describe('search_problems and get_problem_bundle', () => {
  test('filters by level, sheet, topic and free text', async () => {
    const all = await call('search_problems', { limit: 50 });
    assert.equal(all.data.total, 31);
    assert.equal((await call('search_problems', { level: 'beginner', limit: 50 })).data.total, 13);
    assert.equal((await call('search_problems', { sheet: 'blind-75', limit: 50 })).data.total, 27);
    assert.equal((await call('search_problems', { difficulty: 'hard' })).data.total, 2);
    const bs = await call('search_problems', { pattern: 'binary-search', limit: 50 });
    assert.ok(bs.data.problems.some((p: any) => p.slug === 'search-in-rotated-sorted-array'));
    const fts = await call('search_problems', { query: 'anagrams' });
    assert.ok(['group-anagrams', 'valid-anagram'].includes(fts.data.problems[0].slug), 'stemmed FTS match ranks an anagram problem first');
  });

  test('company filter is honest about missing data', async () => {
    const r = await call('search_problems', { company: 'Amazon' });
    assert.equal(r.data.total, 0);
    assert.match(r.data.notes[0], /No verified company tags/);
  });

  test('withholds solutions by default and returns three languages on request', async () => {
    const hidden = await call('get_problem_bundle', { slug: 'two-sum' });
    assert.equal(hidden.data.solutions, undefined);
    assert.equal(hidden.data.hints.length, 2);
    assert.equal((await call('get_problem_bundle', { slug: 'two-sum', hint_level: 0 })).data.hints.length, 0);
    const full = await call('get_problem_bundle', { slug: 'two-sum', include_solutions: true });
    assert.deepEqual(Object.keys(full.data.solutions).sort(), ['cpp', 'java', 'python']);
    assert.match(full.data.solutions.python, /def solve/);
    assert.equal(full.data.complexity.time, 'O(n)');
  });

  test('unknown slug is a tool error, not a crash', async () => {
    const r = await call('get_problem_bundle', { slug: 'does-not-exist' });
    assert.ok(r.isError);
    assert.match(r.text, /Unknown problem/);
  });
});

describe('evaluate_solution', () => {
  test('accepts the reference Python solution', { skip: !PYTHON }, async () => {
    const r = await call('evaluate_solution', { slug: 'two-sum', language: 'python', code: solution('two-sum', 'solution.py') });
    assert.equal(r.data.status, 'accepted');
    assert.equal(r.data.passed, r.data.total);
    assert.equal(r.data.total, 5);
  });

  test('reports a wrong answer with the failing input', { skip: !PYTHON }, async () => {
    const r = await call('evaluate_solution', { slug: 'two-sum', language: 'python', code: 'print("0 1")\n' });
    assert.equal(r.data.status, 'failed');
    assert.ok(r.data.passed >= 1 && r.data.passed < r.data.total, 'some tests pass, some fail');
    const bad = r.data.results.find((x: any) => x.status === 'wrong_answer');
    assert.ok(bad.input && bad.expected && bad.actual === '0 1');
  });

  test('reports runtime errors and timeouts', { skip: !PYTHON }, async () => {
    const err = await call('evaluate_solution', { slug: 'climbing-stairs', language: 'python', code: 'raise SystemExit(3)\n' });
    assert.equal(err.data.results[0].status, 'runtime_error');
    const slow = await call('evaluate_solution', { slug: 'climbing-stairs', language: 'python', code: 'while True:\n    pass\n', timeout_seconds: 1 });
    assert.ok(slow.data.results.every((x: any) => x.status === 'timeout'));
  });

  test('compiles and runs C++; reports compile errors', { skip: !GXX }, async () => {
    const ok = await call('evaluate_solution', { slug: 'binary-search', language: 'cpp', code: solution('binary-search', 'solution.cpp') });
    assert.equal(ok.data.status, 'accepted');
    const bad = await call('evaluate_solution', { slug: 'binary-search', language: 'cpp', code: 'int main() { return x; }' });
    assert.equal(bad.data.status, 'compile_error');
    assert.match(bad.data.message, /error/);
  });

  test('compiles and runs Java', { skip: !JAVAC }, async () => {
    const ok = await call('evaluate_solution', { slug: 'valid-parentheses', language: 'java', code: solution('valid-parentheses', 'Solution.java') });
    assert.equal(ok.data.status, 'accepted');
  });
});

describe('run_sql_drill', () => {
  test('lists drills and schema', async () => {
    const r = await call('run_sql_drill', { list: true });
    assert.equal(r.data.drills.length, 14);
    assert.match(r.data.schema, /CREATE TABLE employees/);
  });

  test('grades correct, wrong-order and wrong-result queries', async () => {
    const ok = await call('run_sql_drill', { drill_id: '05-second-highest-salary', sql: 'SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees);' });
    assert.equal(ok.data.status, 'correct');
    const order = await call('run_sql_drill', { drill_id: '1', sql: 'SELECT emp_name, salary FROM employees WHERE salary > 100000 ORDER BY emp_name' });
    assert.equal(order.data.status, 'incorrect');
    assert.match(order.data.difference, /order is wrong/);
    const wrong = await call('run_sql_drill', { drill_id: '03-left-join-missing', sql: 'SELECT dept_name FROM departments' });
    assert.equal(wrong.data.status, 'incorrect');
    assert.match(wrong.data.difference, /row count: expected 1, got 4/);
  });

  test('every reference query passes its own drill', async () => {
    const catalog = JSON.parse(readFileSync(join(dataDir, 'api', 'catalog.json'), 'utf8'));
    for (const d of catalog.sql_drills) {
      const r = await call('run_sql_drill', { drill_id: d.id, sql: d.reference_sql });
      assert.equal(r.data.status, 'correct', d.id);
    }
  });

  test('reports SQL errors and blocks statements that leave the sandbox', async () => {
    const err = await call('run_sql_drill', { sql: 'SELECT nope FROM employees' });
    assert.equal(err.data.status, 'sql_error');
    for (const sql of ["ATTACH DATABASE '/tmp/x.db' AS x", 'PRAGMA table_info(employees)', 'SELECT 1; SELECT 2']) {
      assert.ok((await call('run_sql_drill', { sql })).isError, sql);
    }
    const free = await call('run_sql_drill', { sql: "SELECT COUNT(*) AS n FROM employees WHERE emp_name <> 'a;b'" });
    assert.equal(free.data.rows[0][0], '10');
  });

  test('writes do not persist between calls', async () => {
    await call('run_sql_drill', { sql: 'DELETE FROM employees' });
    assert.equal((await call('run_sql_drill', { sql: 'SELECT COUNT(*) FROM employees' })).data.rows[0][0], '10');
  });
});

describe('projects', () => {
  test('every domain has at least one blueprint', async () => {
    for (const domain of ['web', 'mobile', 'ai-ml', 'blockchain', 'iot-and-desktop']) {
      const r = await call('search_projects', { domain });
      assert.ok(r.data.total >= 1, domain);
    }
    assert.equal((await call('search_projects', {})).data.total, 8);
    assert.equal((await call('search_projects', { domain: 'iot' })).data.total, 2, 'domain alias');
    assert.equal((await call('search_projects', { query: 'smart contract refunds' })).data.projects[0].id, 'crowdfunding-contract');
  });

  test('blueprint has milestones, verification and interview questions', async () => {
    const b = (await call('get_project_blueprint', { id: 'url-shortener' })).data;
    assert.equal(b.domain, 'web');
    assert.ok(b.milestones.length >= 4 && b.milestones.every((m: any) => m.title && m.done_when));
    assert.ok(b.verification.length >= 3 && b.interview_questions.length >= 3 && b.skills_practiced.length >= 3);
    assert.equal(b.checklist_skill_resource, 'skill://project-builder-coach/references/web-checklist.md');
  });

  test('README audit separates a thin README from a complete one', async () => {
    const thin = (await call('audit_project_readme', { readme: '# My App\n\nTBD' })).data;
    assert.ok(thin.score < 30, `thin score ${thin.score}`);
    assert.ok(thin.fix_next.length >= 5);
    const good = [
      '# Linkly', '', 'Linkly is a URL shortener with click analytics for small teams who need short links.', '', '![demo](docs/demo.gif)', '',
      '## Features', '- create links', '- analytics', '', '## Run it', '```bash', 'npm install && npm start', '```', '',
      '## How it works', 'An API service, a cache and a relational database. ' + 'The redirect path reads the cache first. '.repeat(20), '',
      '## Decisions and trade-offs', 'Chose 302 instead of 301 because analytics need every click; the cost is more requests.', '',
      '## Tests', 'Run `npm test`; CI runs on every push.', '', '## What I would improve', '- sharding',
    ].join('\n');
    const full = (await call('audit_project_readme', { readme: good })).data;
    assert.equal(full.score, 100, JSON.stringify(full.fix_next));
    const leaked = (await call('audit_project_readme', { readme: good + '\napi_key = "abcdefghijklmnopqrstuvwxyz123456"' })).data;
    assert.equal(leaked.criteria.find((c: any) => c.id === 'no_secrets').passed, false);
  });
});

describe('study plans and spaced repetition', () => {
  test('plan lengths, revision weeks and full milestone coverage', async () => {
    const expectWeeks: Record<string, [number, number]> = { '2-week': [2, 0], '4-week': [4, 1], '12-week': [12, 2], '6-month': [26, 4] };
    for (const level of ['beginner', 'intermediate', 'experienced']) {
      for (const [duration, [total, revision]] of Object.entries(expectWeeks)) {
        const plan = (await call('generate_study_plan', { level, duration })).data;
        assert.equal(plan.weeks.length, total, `${level} ${duration}`);
        assert.equal(plan.weeks.filter((w: any) => w.kind === 'revision').length, revision);
        const covered = new Set(plan.weeks.flatMap((w: any) => w.milestones.map((m: any) => m.id)));
        const roadmap = JSON.parse(readFileSync(join(dataDir, 'api', 'roadmap.json'), 'utf8')).levels.find((l: any) => l.id === level);
        assert.equal(covered.size, roadmap.milestones.length, `${level} ${duration} covers every milestone`);
        assert.ok(plan.weeks.filter((w: any) => w.kind === 'study').every((w: any) => w.milestones.length >= 1), 'no empty study week');
      }
    }
    assert.equal((await call('generate_study_plan', { level: 'beginner', duration: '2-week' })).data.compressed, true);
    assert.equal((await call('generate_study_plan', { level: 'experienced', duration: '6-month' })).data.compressed, false);
  });

  test('SM-2 intervals: 1, 6, then multiplied by ease; a lapse resets', () => {
    let s = sm2({ repetitions: 0, interval_days: 0, ease: 2.5 }, 5);
    assert.deepEqual([s.repetitions, s.interval_days, s.ease], [1, 1, 2.6]);
    s = sm2(s, 5);
    assert.deepEqual([s.repetitions, s.interval_days, s.ease], [2, 6, 2.7]);
    s = sm2(s, 4);
    assert.deepEqual([s.repetitions, s.interval_days, s.ease], [3, 16, 2.7]);
    s = sm2(s, 1);
    assert.deepEqual([s.repetitions, s.interval_days], [0, 1]);
    assert.ok(s.ease < 2.7 && s.ease >= 1.3);
    assert.equal(sm2({ repetitions: 5, interval_days: 30, ease: 1.3 }, 0).ease, 1.3, 'ease never drops below 1.3');
  });

  test('track_progress schedules reviews and get_due_reviews returns them when due', async () => {
    const first = (await call('track_progress', { item_id: 'two-sum', quality: 4, date: '2026-01-01' })).data;
    assert.equal(first.due_date, '2026-01-02');
    assert.ok(first.db_path.startsWith(home), 'uses FAANG_PREP_HOME');
    const second = (await call('track_progress', { item_id: 'two-sum', quality: 4, date: '2026-01-02' })).data;
    assert.equal(second.due_date, '2026-01-08');
    assert.equal(second.attempts, 2);
    await call('track_progress', { item_id: 'sql:08-window-rank', kind: 'sql', quality: 2, date: '2026-01-02' });

    assert.equal((await call('get_due_reviews', { date: '2026-01-02' })).data.due_count, 0);
    const day3 = (await call('get_due_reviews', { date: '2026-01-03' })).data;
    assert.deepEqual(day3.due.map((d: any) => d.item_id), ['sql:08-window-rank']);
    assert.equal(day3.upcoming[0].item_id, 'two-sum');
    const day8 = (await call('get_due_reviews', { date: '2026-01-08' })).data;
    assert.equal(day8.due_count, 2);
    assert.equal(day8.tracked_items, 2);
    assert.equal(day8.total_attempts, 3);
    assert.ok((await call('track_progress', { item_id: 'x', quality: 3, date: 'yesterday' })).isError);
  });
});

describe('resources', () => {
  test('prepverse resources are readable JSON', async () => {
    const { resources } = await client.listResources();
    const uris = resources.map((r) => r.uri);
    for (const uri of ['prepverse://catalog', 'prepverse://projects', 'prepverse://roadmap', 'prepverse://stats', 'prepverse://sheets/blind-75']) {
      assert.ok(uris.includes(uri), uri);
    }
    const catalog = JSON.parse(((await client.readResource({ uri: 'prepverse://catalog' })).contents[0] as { text: string }).text);
    assert.equal(catalog.problems.length, 31);
    const sheet = JSON.parse(((await client.readResource({ uri: 'prepverse://sheets/blind-75' })).contents[0] as { text: string }).text);
    assert.equal(sheet.problems.length, 27);
    assert.equal(sheet.total, 75);
    await assert.rejects(client.readResource({ uri: 'prepverse://sheets/nope' }));
  });
});

describe('skills over MCP', () => {
  const EXPECTED = ['behavioral-star-coach', 'cs-fundamentals-tutor', 'dsa-pattern-coach', 'project-builder-coach', 'sql-query-trainer', 'study-plan-generator', 'system-design-architect'];

  test('skills/list returns seven skills with complete manifests', async () => {
    const res = (await client.request({ method: 'skills/list', params: {} } as any, Any)) as any;
    assert.equal(res.resultType, 'complete');
    assert.equal(res.cacheScope, 'public');
    assert.ok(res.ttlMs > 0);
    assert.deepEqual(res.skills.map((s: any) => s.frontmatter.name), EXPECTED);
    for (const s of res.skills) {
      assert.equal(s.uri, `skill://${s.frontmatter.name}/SKILL.md`);
      assert.ok(s.frontmatter.description.length > 50);
      assert.equal(s.resources[0].uri, s.uri, 'SKILL.md is listed first');
      for (const r of s.resources) {
        assert.match(r.digest, /^sha256:[0-9a-f]{64}$/);
        assert.ok(r.size > 0 && r.uri.startsWith(`skill://${s.frontmatter.name}/`));
      }
    }
  });

  test('every listed file is readable and matches its digest and size', async () => {
    const res = (await client.request({ method: 'skills/list', params: {} } as any, Any)) as any;
    let checked = 0;
    for (const s of res.skills) {
      for (const r of s.resources) {
        const read = await client.readResource({ uri: r.uri });
        const bytes = Buffer.from((read.contents[0] as { text: string }).text, 'utf8');
        assert.equal(bytes.length, r.size, r.uri);
        assert.equal(`sha256:${createHash('sha256').update(bytes).digest('hex')}`, r.digest, r.uri);
        checked++;
      }
    }
    assert.ok(checked >= 40, `checked ${checked} files`);
  });

  test('skills/get returns one skill; SKILL.md frontmatter matches the entry', async () => {
    const res = (await client.request({ method: 'skills/get', params: { uri: 'skill://sql-query-trainer/SKILL.md' } } as any, Any)) as any;
    assert.equal(res.resultType, 'complete');
    assert.equal(res.skill.frontmatter.name, 'sql-query-trainer');
    assert.ok(res.skill.resources.some((r: any) => r.uri === 'skill://sql-query-trainer/assets/schema.sql'));
    const md = ((await client.readResource({ uri: res.skill.uri })).contents[0] as { text: string }).text;
    const fm = parseFrontmatter(md);
    assert.equal(fm.name, res.skill.frontmatter.name);
    assert.equal(fm.description, res.skill.frontmatter.description);
    assert.equal(fm.license, 'MIT');
    assert.equal((fm.metadata as Record<string, string>).version, '1.0.0');
  });

  test('unknown skill or file is an invalid-params error', async () => {
    await assert.rejects(client.request({ method: 'skills/get', params: { uri: 'skill://nope/SKILL.md' } } as any, Any), (e: any) => e.code === -32602);
    await assert.rejects(client.readResource({ uri: 'skill://dsa-pattern-coach/missing.md' }));
  });
});

describe('stdio transport', () => {
  test('the built binary starts, initializes and answers over stdio', async () => {
    const transport = new StdioClientTransport({
      command: process.execPath,
      args: [join(pkgRoot, 'build', 'src', 'index.js')],
      env: { ...process.env, FAANG_PREP_HOME: home } as Record<string, string>,
      stderr: 'pipe',
    });
    const c = new Client({ name: 'stdio-test', version: '1.0.0' });
    await c.connect(transport);
    try {
      assert.equal(c.getServerVersion()?.name, 'faang-prep');
      assert.ok((c.getServerCapabilities() as any).extensions['io.modelcontextprotocol/skills']);
      const r = (await c.callTool({ name: 'search_problems', arguments: { query: 'rotated' } })) as any;
      assert.ok(r.structuredContent.total >= 2);
      const skills = (await c.request({ method: 'skills/list', params: {} } as any, Any)) as any;
      assert.equal(skills.skills.length, 7);
    } finally {
      await c.close();
    }
  });
});

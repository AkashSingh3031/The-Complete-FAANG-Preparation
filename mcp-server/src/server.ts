import { McpServer, ResourceTemplate } from '@modelcontextprotocol/sdk/server/mcp.js';
import { ErrorCode, McpError } from '@modelcontextprotocol/sdk/types.js';
import { join } from 'node:path';
import { z } from 'zod';
import { getProblemBundle, getProjectBlueprint, searchProblems, searchProjects } from './catalog-tools.js';
import { evaluateSolution } from './evaluate.js';
import { getDueReviews, trackProgress } from './progress.js';
import { auditProjectReadme } from './readme-audit.js';
import { SKILLS_EXTENSION, SKILLS_TTL_MS, SkillIndex } from './skills.js';
import { runSqlDrill } from './sql-drill.js';
import { defaultDataDir, loadStore } from './store.js';
import { DURATIONS, generateStudyPlan } from './study-plan.js';

export const SERVER_NAME = 'faang-prep';
export const SERVER_VERSION = '0.1.0';

const LEVELS = ['beginner', 'intermediate', 'experienced'] as const;
const DOMAINS = ['web', 'mobile', 'ai-ml', 'blockchain', 'iot-and-desktop'] as const;

type ToolResult = { content: { type: 'text'; text: string }[]; structuredContent?: Record<string, unknown>; isError?: boolean };

/** Run a tool body; failures become a tool error the model can read, not a protocol error. */
async function reply(fn: () => unknown | Promise<unknown>): Promise<ToolResult> {
  try {
    const data = (await fn()) as Record<string, unknown>;
    return { content: [{ type: 'text', text: JSON.stringify(data, null, 2) }], structuredContent: data };
  } catch (err) {
    return { content: [{ type: 'text', text: `Error: ${(err as Error).message}` }], isError: true };
  }
}

export function createServer(dataDir = defaultDataDir()): McpServer {
  const store = loadStore(dataDir);
  const skills = new SkillIndex(join(dataDir, 'skills'));

  const server = new McpServer(
    { name: SERVER_NAME, version: SERVER_VERSION },
    {
      capabilities: {
        resources: {},
        tools: {},
        prompts: {},
        extensions: { [SKILLS_EXTENSION]: {} },
      },
      instructions:
        'Interview-preparation data and tools from The Complete FAANG Preparation. Use search_problems then get_problem_bundle to pick a problem; ' +
        'withhold solutions until the learner has tried (include_solutions=false by default). evaluate_solution runs code locally against verified tests. ' +
        'Coaching instructions are available as Agent Skills: call skills/list or read skill://<name>/SKILL.md.',
    },
  );

  // ------------------------------------------------------------------ tools

  server.registerTool('search_problems', {
    title: 'Search verified DSA problems',
    description: 'Find standardized, test-backed DSA problems by free text, topic, pattern, difficulty (easy|medium|hard), level, sheet (blind-75|neetcode-150|striver-sde|babbar-450) or company. Company tags are not available in this catalog, so a company filter returns no problems and a note.',
    inputSchema: {
      query: z.string().optional().describe('Free-text search over title, topics, statement and hints'),
      topic: z.string().optional().describe('Topic tag, e.g. array, graph, dynamic-programming'),
      pattern: z.string().optional().describe('Technique, e.g. two-pointers, sliding-window, binary-search'),
      difficulty: z.enum(['easy', 'medium', 'hard']).optional(),
      level: z.enum(LEVELS).optional(),
      company: z.string().optional(),
      sheet: z.string().optional(),
      limit: z.number().int().min(1).max(50).optional(),
    },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => searchProblems(store, args)));

  server.registerTool('get_problem_bundle', {
    title: 'Get a problem with hints and solutions',
    description: 'Return a problem prompt, input/output format, an example and up to two graded hints. Solutions (C++, Python, Java), complexity and follow-ups are included only when include_solutions is true: leave it false until the learner has attempted the problem.',
    inputSchema: {
      slug: z.string().describe('Problem slug from search_problems, e.g. two-sum'),
      hint_level: z.number().int().min(0).max(2).optional().describe('0 = no hints, 1 = intuition, 2 = intuition + optimal approach (default 2)'),
      include_solutions: z.boolean().optional().describe('Include verified solutions, complexity and follow-ups (default false)'),
    },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => getProblemBundle(store, args.slug, args)));

  server.registerTool('evaluate_solution', {
    title: 'Run a solution against the test cases',
    description: 'Compile (if needed) and run the given code locally against the problem\'s verified test cases, with a per-test timeout. The code must be a complete program reading stdin and writing stdout in the problem\'s io_format; Java code must declare `public class Solution`. Runs in a subprocess with the user\'s own privileges: this is not a security sandbox.',
    inputSchema: {
      slug: z.string(),
      language: z.enum(['python', 'cpp', 'java']),
      code: z.string().describe('Full source code of the program'),
      timeout_seconds: z.number().min(1).max(10).optional().describe('Per-test time limit (default 5)'),
    },
    annotations: { readOnlyHint: false, openWorldHint: false },
  }, (args) => reply(() => evaluateSolution(store, args)));

  server.registerTool('run_sql_drill', {
    title: 'Run SQL against the practice database',
    description: 'Execute one SQL statement on a fresh in-memory SQLite copy of the practice company database. With drill_id the result set is compared with the drill\'s expected rows (order checked only when the drill requires an order). Call with list=true (or no arguments) for the schema and the list of drills.',
    inputSchema: {
      drill_id: z.string().optional().describe('Drill id such as 05-second-highest-salary, or just its number'),
      sql: z.string().optional().describe('A single SQL statement'),
      list: z.boolean().optional(),
    },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => runSqlDrill(store, args)));

  server.registerTool('search_projects', {
    title: 'Search project blueprints',
    description: 'Find portfolio project blueprints by free text, domain (web, mobile, ai-ml, blockchain, iot-and-desktop), level or a skill practised.',
    inputSchema: {
      query: z.string().optional(),
      domain: z.string().optional().describe('web | mobile | ai-ml | blockchain | iot-and-desktop'),
      level: z.enum(LEVELS).optional(),
      skill: z.string().optional().describe('e.g. caching, testing, vector-search'),
    },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => searchProjects(store, args)));

  server.registerTool('get_project_blueprint', {
    title: 'Get a full project blueprint',
    description: 'Return a blueprint: scope (in and out), skills practised, milestones with a done-when test, verification checks, interview questions and example source folders in the repository.',
    inputSchema: { id: z.string().describe('Blueprint id from search_projects, e.g. url-shortener') },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => getProjectBlueprint(store, args.id)));

  server.registerTool('audit_project_readme', {
    title: 'Score a README against the portfolio rubric',
    description: 'Score README text out of 100 against the portfolio rubric and list what to fix first. Pattern-based: it detects whether sections exist, not whether the content is true.',
    inputSchema: { readme: z.string().min(1).describe('The full Markdown text of the README') },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => auditProjectReadme(store, args.readme)));

  server.registerTool('generate_study_plan', {
    title: 'Generate a week-by-week study plan',
    description: `Build a deterministic study plan from the roadmap for a level and a duration (${Object.keys(DURATIONS).join(', ')}). Plans shorter than the full roadmap are marked compressed.`,
    inputSchema: {
      level: z.enum(LEVELS),
      duration: z.enum(['2-week', '4-week', '12-week', '6-month']),
      hours_per_week: z.number().int().min(1).max(80).optional(),
    },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => generateStudyPlan(store, args)));

  server.registerTool('track_progress', {
    title: 'Record an attempt and schedule the next review',
    description: 'Record a practice attempt with a self-rating (0 = no recall ... 3 = correct with effort ... 5 = effortless) and schedule the next review with the SM-2 spaced-repetition algorithm. Stored locally in ~/.faang-prep/progress.db.',
    inputSchema: {
      item_id: z.string().min(1).describe('What was practised, e.g. a problem slug or sql:08-window-rank'),
      quality: z.number().int().min(0).max(5),
      kind: z.enum(['problem', 'sql', 'cs-question', 'system-design', 'behavioral', 'project']).optional(),
      note: z.string().optional(),
      date: z.string().optional().describe('YYYY-MM-DD; defaults to today'),
    },
    annotations: { readOnlyHint: false, idempotentHint: false },
  }, (args) => reply(() => trackProgress(args)));

  server.registerTool('get_due_reviews', {
    title: 'List reviews that are due',
    description: 'List items whose spaced-repetition review is due on or before the given date (default today), plus the next few upcoming.',
    inputSchema: {
      date: z.string().optional().describe('YYYY-MM-DD; defaults to today'),
      kind: z.string().optional(),
      limit: z.number().int().min(1).max(100).optional(),
    },
    annotations: { readOnlyHint: true },
  }, (args) => reply(() => getDueReviews(args)));

  // ------------------------------------------------------------------ resources

  const json = (uri: URL, text: string) => ({ contents: [{ uri: uri.href, mimeType: 'application/json', text }] });
  server.registerResource('catalog', 'prepverse://catalog', { title: 'Catalog', description: 'Verified problems, sheets, patterns, CS notes, system-design docs and SQL drills', mimeType: 'application/json' }, (uri) => json(uri, store.raw.catalog));
  server.registerResource('projects', 'prepverse://projects', { title: 'Project blueprints', description: 'Blueprints across web, mobile, AI/ML, blockchain and IoT/desktop', mimeType: 'application/json' }, (uri) => json(uri, store.raw.projects));
  server.registerResource('roadmap', 'prepverse://roadmap', { title: 'Roadmap', description: 'Beginner, intermediate and experienced milestones', mimeType: 'application/json' }, (uri) => json(uri, store.raw.roadmap));
  server.registerResource('stats', 'prepverse://stats', { title: 'Stats', description: 'Counts of problems, languages, subjects and projects', mimeType: 'application/json' }, (uri) => json(uri, store.raw.stats));

  server.registerResource(
    'sheet',
    new ResourceTemplate('prepverse://sheets/{id}', {
      list: () => ({ resources: store.catalog.sheets.map((s) => ({ uri: `prepverse://sheets/${s.id}`, name: s.title, mimeType: 'application/json' })) }),
    }),
    { title: 'Sheet', description: 'One problem sheet with its standardized problems', mimeType: 'application/json' },
    (uri, { id }) => {
      const sheet = store.catalog.sheets.find((s) => s.id === id);
      if (!sheet) throw new McpError(ErrorCode.InvalidParams, `Unknown sheet "${String(id)}". Known: ${store.catalog.sheets.map((s) => s.id).join(', ')}`);
      const problems = store.catalog.problems.filter((p) => sheet.problem_slugs.includes(p.slug))
        .map((p) => ({ slug: p.slug, title: p.title, level: p.level, difficulty: p.difficulty, topics: p.topics }));
      return json(uri, JSON.stringify({ ...sheet, problems }, null, 2));
    },
  );

  // Skill files: every file of every skill is a readable resource at its skill:// URI.
  for (const f of skills.files.values()) {
    server.registerResource(`skill:${f.skill}/${f.relPath}`, f.uri, { title: `${f.skill}/${f.relPath}`, mimeType: f.mimeType, _meta: { digest: f.digest, size: f.size } }, () => {
      const c = skills.read(f.uri)!;
      return { contents: [c], resultType: 'complete', ttlMs: SKILLS_TTL_MS, cacheScope: 'public' };
    });
  }

  // ------------------------------------------------------------------ skills extension

  server.server.setRequestHandler(
    z.object({ method: z.literal('skills/list'), params: z.object({ cursor: z.string().optional() }).passthrough().optional() }),
    () => skills.list(),
  );
  server.server.setRequestHandler(
    z.object({ method: z.literal('skills/get'), params: z.object({ uri: z.string() }).passthrough() }),
    (request) => {
      const skill = skills.get(request.params.uri);
      if (!skill) throw new McpError(ErrorCode.InvalidParams, `Unknown skill: ${request.params.uri}`);
      return { resultType: 'complete', skill, ttlMs: SKILLS_TTL_MS, cacheScope: 'public' };
    },
  );

  // ------------------------------------------------------------------ prompts

  const user = (text: string) => ({ messages: [{ role: 'user' as const, content: { type: 'text' as const, text } }] });

  server.registerPrompt('daily-challenge', {
    title: 'Daily challenge',
    description: 'One problem at your level, coached with hints instead of answers, plus any reviews due today.',
    argsSchema: { level: z.string().optional().describe('beginner | intermediate | experienced'), topic: z.string().optional() },
  }, ({ level, topic }) => user(
    `Run my daily coding challenge.\n\n1. Call get_due_reviews. If anything is due, list it and ask whether I want to review first.\n` +
    `2. Call search_problems${level ? ` with level="${level}"` : ''}${topic ? ` and topic="${topic}"` : ''} and pick one problem I have not been given in this conversation.\n` +
    `3. Call get_problem_bundle with hint_level=0 and include_solutions=false. Show me the prompt, the input/output format and the example.\n` +
    `4. Coach me using the skill at skill://dsa-pattern-coach/SKILL.md: ask before telling, and give the lowest hint that unblocks me.\n` +
    `5. When I share code, run it with evaluate_solution and report the result exactly.\n` +
    `6. When I pass, ask for the complexity, then call track_progress with a quality rating we agree on.`,
  ));

  server.registerPrompt('mock-system-design', {
    title: 'Mock system design interview',
    description: 'A timed 45-minute LLD, HLD or AI/LLM design session with scored feedback.',
    argsSchema: { track: z.string().optional().describe('lld | hld | ai-llm'), level: z.string().optional().describe('sde-2 | senior | staff'), problem: z.string().optional() },
  }, ({ track, level, problem }) => user(
    `Run a mock system design interview following the skill at skill://system-design-architect/SKILL.md.\n\n` +
    `Track: ${track ?? 'ask me'}. Level: ${level ?? 'ask me'}. Problem: ${problem ?? 'offer two from skill://system-design-architect/references/problem-bank.md'}.\n` +
    `Act as the interviewer for 45 minutes, announce each phase and the time remaining, and do not design it for me. ` +
    `Afterwards score me with skill://system-design-architect/references/rubrics.md and list the trade-offs I did not name. ` +
    `Treat every scale number as an assumption for the exercise.`,
  ));

  server.registerPrompt('star-audit', {
    title: 'Audit a behavioral story',
    description: 'Score a "tell me about a time" answer against STAR/CARL and map it to leadership principles.',
    argsSchema: { story: z.string().describe('The story as you would tell it'), level: z.string().optional().describe('junior | mid | senior-staff'), company: z.string().optional() },
  }, ({ story, level, company }) => user(
    `Audit this behavioral interview story following skill://behavioral-star-coach/SKILL.md and the rubric at skill://behavioral-star-coach/references/audit-rubric.md.\n\n` +
    `Target level: ${level ?? 'ask me'}. Target company: ${company ?? 'not specified'}.\n` +
    `Score each dimension 1-4 quoting my words, name the single biggest fix, and map the story using skill://behavioral-star-coach/references/principle-map.md. ` +
    `Do not invent any fact, number or outcome: mark gaps as [need: ...] and ask me for them.\n\nStory:\n${story}`,
  ));

  server.registerPrompt('build-project', {
    title: 'Build a portfolio project',
    description: 'Pick a blueprint for your domain and level, then build it milestone by milestone.',
    argsSchema: { domain: z.string().optional().describe(DOMAINS.join(' | ')), level: z.string().optional().describe('beginner | intermediate | experienced') },
  }, ({ domain, level }) => user(
    `Coach me through building a portfolio project following skill://project-builder-coach/SKILL.md.\n\n` +
    `1. Call search_projects${domain ? ` with domain="${domain}"` : ''}${level ? `${domain ? ' and' : ' with'} level="${level}"` : ''} and offer at most two blueprints, saying what each lets me talk about in an interview.\n` +
    `2. After I choose, call get_project_blueprint and take me through one milestone at a time: ask for my plan first, then check its done-when test with evidence.\n` +
    `3. Use the matching domain checklist under skill://project-builder-coach/references/ as items become relevant.\n` +
    `4. When I have a README, score it with audit_project_readme.\n` +
    `I write the code; you guide and review.`,
  ));

  return server;
}

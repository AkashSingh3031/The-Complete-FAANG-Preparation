// Run a learner's solution against a problem's tests.json in a child process.
//
// Isolation provided: a fresh temp directory as cwd, a minimal environment, a wall-clock
// timeout per test, an output cap, and no shell. This limits accidents (infinite loops,
// runaway output). It is NOT a security sandbox: the code runs with the user's own
// privileges and can read files and use the network. Only run code you trust.
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import type { Store } from './store.js';

const MAX_CODE_BYTES = 100_000;
const MAX_OUTPUT_BYTES = 1_000_000;
const COMPILE_TIMEOUT_MS = 60_000;

interface RunResult { code: number | null; stdout: string; stderr: string; timedOut: boolean; missing: boolean }

function run(cmd: string, args: string[], opts: { cwd: string; input?: string; timeoutMs: number }): Promise<RunResult> {
  return new Promise((resolve) => {
    let stdout = '';
    let stderr = '';
    let timedOut = false;
    let done = false;
    const env = { PATH: process.env.PATH ?? '', HOME: opts.cwd, TMPDIR: opts.cwd, LANG: 'C.UTF-8' };
    const child = spawn(cmd, args, { cwd: opts.cwd, env, stdio: ['pipe', 'pipe', 'pipe'] });
    const finish = (r: RunResult) => { if (!done) { done = true; clearTimeout(timer); resolve(r); } };
    const timer = setTimeout(() => { timedOut = true; child.kill('SIGKILL'); }, opts.timeoutMs);
    child.stdout.on('data', (d: Buffer) => { if (stdout.length < MAX_OUTPUT_BYTES) stdout += d.toString('utf8'); else child.kill('SIGKILL'); });
    child.stderr.on('data', (d: Buffer) => { if (stderr.length < MAX_OUTPUT_BYTES) stderr += d.toString('utf8'); });
    child.on('error', (err: NodeJS.ErrnoException) => finish({ code: null, stdout, stderr: String(err.message), timedOut, missing: err.code === 'ENOENT' }));
    child.on('close', (code) => finish({ code, stdout, stderr, timedOut, missing: false }));
    child.stdin.on('error', () => undefined); // the program may exit without reading its input
    child.stdin.end(opts.input ?? '');
  });
}

const normalize = (s: string) => s.trim().split('\n').map((l) => l.trimEnd()).join('\n');
const tail = (s: string, n = 600) => (s.length > n ? '...' + s.slice(-n) : s);

export type Language = 'python' | 'cpp' | 'java';

export async function evaluateSolution(store: Store, args: { slug: string; language: Language; code: string; timeout_seconds?: number }) {
  const problem = store.catalog.problems.find((p) => p.slug === args.slug);
  if (!problem) throw new Error(`Unknown problem "${args.slug}". Use search_problems to find a slug.`);
  if (Buffer.byteLength(args.code, 'utf8') > MAX_CODE_BYTES) throw new Error(`Code is larger than ${MAX_CODE_BYTES} bytes.`);
  const timeoutMs = Math.min(Math.max(args.timeout_seconds ?? 5, 1), 10) * 1000;
  const tests: { input: string; expected: string }[] = JSON.parse(readFileSync(join(store.dataDir, 'problems', problem.slug, 'tests.json'), 'utf8')).tests;
  const dir = mkdtempSync(join(tmpdir(), 'faang-mcp-'));
  try {
    let runCmd: [string, string[]];
    if (args.language === 'python') {
      writeFileSync(join(dir, 'solution.py'), args.code);
      runCmd = [process.env.FAANG_MCP_PYTHON ?? 'python3', ['solution.py']];
    } else if (args.language === 'cpp') {
      writeFileSync(join(dir, 'solution.cpp'), args.code);
      const c = await run(process.env.CXX ?? 'g++', ['-std=c++17', '-O1', '-o', 'solution', 'solution.cpp'], { cwd: dir, timeoutMs: COMPILE_TIMEOUT_MS });
      if (c.missing) return { slug: problem.slug, language: args.language, status: 'toolchain_missing', message: 'g++ was not found on PATH.' };
      if (c.code !== 0) return { slug: problem.slug, language: args.language, status: 'compile_error', message: tail(c.stderr, 2000) };
      runCmd = [join(dir, 'solution'), []];
    } else if (args.language === 'java') {
      writeFileSync(join(dir, 'Solution.java'), args.code);
      const c = await run('javac', ['-d', '.', 'Solution.java'], { cwd: dir, timeoutMs: COMPILE_TIMEOUT_MS });
      if (c.missing) return { slug: problem.slug, language: args.language, status: 'toolchain_missing', message: 'javac was not found on PATH.' };
      if (c.code !== 0) return { slug: problem.slug, language: args.language, status: 'compile_error', message: tail(c.stderr, 2000) + '\n(The public class must be named Solution.)' };
      runCmd = ['java', ['-cp', '.', 'Solution']];
    } else {
      throw new Error(`Unsupported language "${String(args.language)}". Use python, cpp or java.`);
    }

    const results = [];
    let passed = 0;
    for (let i = 0; i < tests.length; i++) {
      const t = tests[i];
      const r = await run(runCmd[0], runCmd[1], { cwd: dir, input: t.input, timeoutMs });
      if (r.missing) return { slug: problem.slug, language: args.language, status: 'toolchain_missing', message: `${runCmd[0]} was not found on PATH.` };
      let status: string;
      if (r.timedOut) status = 'timeout';
      else if (r.code !== 0) status = 'runtime_error';
      else status = normalize(r.stdout) === normalize(t.expected) ? 'passed' : 'wrong_answer';
      if (status === 'passed') passed++;
      results.push(status === 'passed'
        ? { test: i + 1, status }
        : { test: i + 1, status, input: t.input, expected: normalize(t.expected), actual: tail(normalize(r.stdout)), stderr: tail(r.stderr.trim()) || undefined });
    }
    return {
      slug: problem.slug, language: args.language,
      status: passed === tests.length ? 'accepted' : 'failed',
      passed, total: tests.length, io_format: problem.io_format, results,
      note: 'Executed locally in a subprocess with a timeout. This is not a security sandbox.',
    };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

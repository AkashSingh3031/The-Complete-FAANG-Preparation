// Agent Skills served over MCP (extension "io.modelcontextprotocol/skills").
// Each skill is a directory containing SKILL.md plus supporting files. The manifest lists
// every file with its skill:// URI, SHA-256 digest and byte size so a host can verify
// what it reads through resources/read.
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { extname, join, posix, relative, sep } from 'node:path';

export const SKILLS_EXTENSION = 'io.modelcontextprotocol/skills';
export const SKILLS_TTL_MS = 300_000;

export interface SkillResource { uri: string; digest: string; size: number }
export interface SkillEntry {
  uri: string;
  frontmatter: { name: string; description: string; [key: string]: unknown };
  resources: SkillResource[];
}
export interface SkillFile { uri: string; path: string; mimeType: string; size: number; digest: string; skill: string; relPath: string }

const MIME: Record<string, string> = {
  '.md': 'text/markdown', '.json': 'application/json', '.py': 'text/x-python', '.sql': 'application/sql',
  '.mmd': 'text/plain', '.txt': 'text/plain', '.yaml': 'application/yaml', '.yml': 'application/yaml',
};

/** Minimal parser for the flat frontmatter used by SKILL.md: `key: value` plus one nested string map. */
export function parseFrontmatter(text: string): Record<string, unknown> {
  if (!text.startsWith('---\n')) throw new Error('SKILL.md must start with YAML frontmatter');
  const end = text.indexOf('\n---', 4);
  if (end === -1) throw new Error('SKILL.md frontmatter is not closed');
  const out: Record<string, unknown> = {};
  let nested: Record<string, string> | null = null;
  const unquote = (v: string) => v.trim().replace(/^"(.*)"$/s, '$1').replace(/^'(.*)'$/s, '$1');
  for (const line of text.slice(4, end).split('\n')) {
    if (!line.trim() || line.trim().startsWith('#')) continue;
    const m = /^(\s*)([A-Za-z0-9_-]+):\s*(.*)$/.exec(line);
    if (!m) continue;
    const [, indent, key, value] = m;
    if (indent.length > 0 && nested) nested[key] = unquote(value);
    else if (value === '') { nested = {}; out[key] = nested; }
    else { nested = null; out[key] = unquote(value); }
  }
  return out;
}

function walk(dir: string): string[] {
  const out: string[] = [];
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (e.name === '__pycache__' || e.name.startsWith('.')) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p));
    else if (e.isFile()) out.push(p);
  }
  return out.sort();
}

export class SkillIndex {
  readonly skills: SkillEntry[] = [];
  readonly files = new Map<string, SkillFile>();

  constructor(skillsDir: string) {
    if (!existsSync(skillsDir)) return;
    for (const d of readdirSync(skillsDir, { withFileTypes: true }).filter((e) => e.isDirectory()).sort((a, b) => a.name.localeCompare(b.name))) {
      const root = join(skillsDir, d.name);
      const skillMd = join(root, 'SKILL.md');
      if (!existsSync(skillMd)) continue;
      const fm = parseFrontmatter(readFileSync(skillMd, 'utf8'));
      if (fm.name !== d.name) throw new Error(`Skill ${d.name}: frontmatter name must match the directory name`);
      if (typeof fm.description !== 'string' || !fm.description) throw new Error(`Skill ${d.name}: description is required`);
      const resources: SkillResource[] = [];
      const files = walk(root);
      // SKILL.md first, then supporting files in path order
      files.sort((a, b) => (a === skillMd ? -1 : b === skillMd ? 1 : a.localeCompare(b)));
      for (const path of files) {
        const relPath = relative(root, path).split(sep).join(posix.sep);
        const bytes = readFileSync(path);
        const file: SkillFile = {
          uri: `skill://${d.name}/${relPath}`, path, relPath, skill: d.name,
          mimeType: MIME[extname(path).toLowerCase()] ?? 'application/octet-stream',
          size: statSync(path).size,
          digest: `sha256:${createHash('sha256').update(bytes).digest('hex')}`,
        };
        this.files.set(file.uri, file);
        resources.push({ uri: file.uri, digest: file.digest, size: file.size });
      }
      this.skills.push({ uri: `skill://${d.name}/SKILL.md`, frontmatter: fm as SkillEntry['frontmatter'], resources });
    }
  }

  list() {
    return { resultType: 'complete' as const, skills: this.skills, ttlMs: SKILLS_TTL_MS, cacheScope: 'public' as const };
  }

  get(uri: string): SkillEntry | undefined {
    return this.skills.find((s) => s.uri === uri);
  }

  read(uri: string): { uri: string; mimeType: string; text: string } | undefined {
    const f = this.files.get(uri);
    return f ? { uri: f.uri, mimeType: f.mimeType, text: readFileSync(f.path, 'utf8') } : undefined;
  }
}

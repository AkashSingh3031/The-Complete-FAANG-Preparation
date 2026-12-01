// Score a README against the portfolio rubric shipped with the project-builder-coach skill.
// Mirrors skills/project-builder-coach/scripts/audit_readme.py: same rubric file, same rules.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Store } from './store.js';

interface Criterion {
  id: string; title: string; weight: number; advice: string; check?: 'intro' | 'length' | 'no_secrets';
  any?: string[]; heading?: string[]; none?: string[]; requires_code_block?: boolean; min_words?: number; max_words?: number;
}

export function auditProjectReadme(store: Store, readme: string) {
  const rubric: { criteria: Criterion[] } = JSON.parse(readFileSync(join(store.dataDir, 'skills', 'project-builder-coach', 'assets', 'readme-rubric.json'), 'utf8'));
  const lines = readme.split('\n');
  const headings = lines.filter((l) => /^#{1,6}\s/.test(l)).map((l) => l.replace(/^#+\s*/, '').trim().toLowerCase());
  const prose = readme.replace(/```[\s\S]*?```/g, ' ');
  const words = (prose.match(/\b\w+\b/g) ?? []).length;
  const hasCode = readme.includes('```') || /^( {4}|\t)\S/m.test(readme);
  const criteria = rubric.criteria.map((c) => {
    let passed: boolean;
    if (c.check === 'intro') {
      const body = lines.slice(0, 20).map((l) => l.trim()).filter((l) => l && !/^(#|!|<|\[!|\||-|```)/.test(l));
      passed = body.some((l) => l.split(/\s+/).length >= 6);
    } else if (c.check === 'length') {
      passed = words >= c.min_words! && words <= c.max_words!;
    } else if (c.check === 'no_secrets') {
      passed = !c.none!.some((p) => new RegExp(p).test(readme));
    } else if (c.heading) {
      passed = c.heading.some((p) => headings.some((h) => new RegExp(`\\b(?:${p})\\b`).test(h)));
      if (passed && c.requires_code_block) passed = hasCode;
    } else {
      passed = c.any!.some((p) => new RegExp(p, 'i').test(readme));
    }
    return { id: c.id, title: c.title, weight: c.weight, passed, advice: passed ? null : c.advice };
  });
  const score = criteria.filter((c) => c.passed).reduce((s, c) => s + c.weight, 0);
  const band = score >= 85 ? 'ready to show' : score >= 70 ? 'solid; fix the highest-weight gap' : score >= 50 ? 'a reviewer will leave with questions' : 'rewrite using the template';
  return {
    score, max_score: criteria.reduce((s, c) => s + c.weight, 0), band, words, criteria,
    fix_next: criteria.filter((c) => !c.passed).sort((a, b) => b.weight - a.weight).map((c) => `${c.title}: ${c.advice}`),
    limits: 'Pattern-based: it detects whether sections exist, not whether the instructions work or the claims are true.',
    rubric_resource: 'skill://project-builder-coach/references/portfolio-readme-rubric.md',
  };
}

// Deterministic week-by-week plan from roadmap.json.
// Mirrors skills/study-plan-generator/scripts/generate_plan.py.
import type { Store } from './store.js';

export const DURATIONS: Record<string, number> = { '2-week': 2, '4-week': 4, '12-week': 12, '6-month': 26 };

export function generateStudyPlan(store: Store, args: { level: string; duration: string; hours_per_week?: number }) {
  const level = store.roadmap.levels.find((l) => l.id === args.level);
  if (!level) throw new Error(`Unknown level "${args.level}". Use beginner, intermediate or experienced.`);
  const total = DURATIONS[args.duration];
  if (!total) throw new Error(`Unknown duration "${args.duration}". Use one of: ${Object.keys(DURATIONS).join(', ')}.`);
  const reserve = total >= 4 ? Math.round(total * 0.15) : 0;
  const study = total - reserve;
  const span = (m: { weeks: [number, number] }) => m.weeks[1] - m.weeks[0] + 1;
  const native = level.milestones.reduce((s, m) => s + span(m), 0);
  const weeks: Record<string, unknown>[] = [];
  const slots = Array.from({ length: study }, (_, i) => ({
    week: i + 1, kind: 'study', milestones: [] as { id: string; title: string; outcomes: string[] }[],
    problems: [] as string[], projects: [] as string[], resources: [] as string[], review: '',
  }));
  let done = 0;
  for (const m of level.milestones) {
    const start = Math.min(study, Math.floor((done / native) * study) + 1);
    const end = Math.max(start, Math.min(study, Math.ceil(((done + span(m)) / native) * study)));
    done += span(m);
    for (let w = start; w <= end; w++) {
      const slot = slots[w - 1];
      slot.milestones.push({ id: m.id, title: m.title, outcomes: m.outcomes });
      for (const key of ['problems', 'projects', 'resources'] as const) {
        for (const item of m[key] ?? []) if (!slot[key].includes(item)) slot[key].push(item);
      }
    }
  }
  slots.forEach((s, i) => {
    s.review = i ? 'Re-solve, from a blank file, the problems first solved one and two weeks ago.' : 'No review yet: start a log of every problem you attempt.';
    weeks.push(s);
  });
  for (let w = study + 1; w <= total; w++) {
    weeks.push({ week: w, kind: 'revision', milestones: [], problems: [], projects: [], resources: [level.doc], review: 'Timed mock sessions; re-solve every problem you needed help with; rehearse stories and project walkthrough aloud.' });
  }
  return {
    level: level.id, title: level.title, duration: args.duration, total_weeks: total,
    hours_per_week: args.hours_per_week ?? level.hours_per_week,
    compressed: study < native,
    coverage_note: study < native
      ? `The full ${level.id} roadmap is ${native} weeks. This plan compresses it into ${study} study week(s): treat it as triage and prioritise the first outcome of each milestone.`
      : `The full ${level.id} roadmap is ${native} weeks; this plan spreads it over ${study} study weeks plus ${reserve} for revision.`,
    weeks, exit_criteria: level.exit_criteria,
  };
}

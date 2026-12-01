// Spaced-repetition progress store (SM-2) in a local SQLite file:
// $FAANG_PREP_HOME/progress.db, default ~/.faang-prep/progress.db.
import { mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';

export function progressDbPath(): string {
  return join(process.env.FAANG_PREP_HOME ?? join(homedir(), '.faang-prep'), 'progress.db');
}

function open(): DatabaseSync {
  const path = progressDbPath();
  mkdirSync(join(path, '..'), { recursive: true });
  const db = new DatabaseSync(path);
  db.exec(`
    CREATE TABLE IF NOT EXISTS reviews (
      item_id TEXT PRIMARY KEY, kind TEXT NOT NULL, repetitions INTEGER NOT NULL, interval_days INTEGER NOT NULL,
      ease REAL NOT NULL, due_date TEXT NOT NULL, last_reviewed TEXT NOT NULL, last_quality INTEGER NOT NULL, attempts INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS attempts (
      id INTEGER PRIMARY KEY AUTOINCREMENT, item_id TEXT NOT NULL, kind TEXT NOT NULL, quality INTEGER NOT NULL,
      reviewed_on TEXT NOT NULL, note TEXT
    );
  `);
  return db;
}

const isoDate = (d: Date) => d.toISOString().slice(0, 10);
function parseDate(s?: string): string {
  if (!s) return isoDate(new Date());
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s) || Number.isNaN(Date.parse(s))) throw new Error(`Invalid date "${s}". Use YYYY-MM-DD.`);
  return s;
}
function addDays(date: string, days: number): string {
  const d = new Date(`${date}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return isoDate(d);
}

/** One SM-2 step. quality: 0 (blackout) .. 5 (perfect). */
export function sm2(prev: { repetitions: number; interval_days: number; ease: number }, quality: number) {
  let { repetitions, interval_days, ease } = prev;
  if (quality < 3) {
    repetitions = 0;
    interval_days = 1;
  } else {
    repetitions += 1;
    interval_days = repetitions === 1 ? 1 : repetitions === 2 ? 6 : Math.round(interval_days * ease);
  }
  ease = Math.max(1.3, ease + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02));
  return { repetitions, interval_days, ease: Math.round(ease * 1000) / 1000 };
}

export function trackProgress(args: { item_id: string; quality: number; kind?: string; note?: string; date?: string }) {
  if (!Number.isInteger(args.quality) || args.quality < 0 || args.quality > 5) throw new Error('quality must be an integer from 0 to 5.');
  const today = parseDate(args.date);
  const kind = args.kind ?? 'problem';
  const db = open();
  try {
    const row = db.prepare('SELECT repetitions, interval_days, ease, attempts FROM reviews WHERE item_id = ?').get(args.item_id) as
      | { repetitions: number; interval_days: number; ease: number; attempts: number } | undefined;
    const next = sm2(row ?? { repetitions: 0, interval_days: 0, ease: 2.5 }, args.quality);
    const due = addDays(today, next.interval_days);
    const attempts = (row?.attempts ?? 0) + 1;
    db.prepare(`INSERT INTO reviews (item_id, kind, repetitions, interval_days, ease, due_date, last_reviewed, last_quality, attempts)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(item_id) DO UPDATE SET kind = excluded.kind, repetitions = excluded.repetitions, interval_days = excluded.interval_days,
                  ease = excluded.ease, due_date = excluded.due_date, last_reviewed = excluded.last_reviewed, last_quality = excluded.last_quality, attempts = excluded.attempts`)
      .run(args.item_id, kind, next.repetitions, next.interval_days, next.ease, due, today, args.quality, attempts);
    db.prepare('INSERT INTO attempts (item_id, kind, quality, reviewed_on, note) VALUES (?, ?, ?, ?, ?)').run(args.item_id, kind, args.quality, today, args.note ?? null);
    return { item_id: args.item_id, kind, quality: args.quality, reviewed_on: today, attempts, ...next, due_date: due, db_path: progressDbPath() };
  } finally {
    db.close();
  }
}

export function getDueReviews(args: { date?: string; limit?: number; kind?: string } = {}) {
  const today = parseDate(args.date);
  const limit = Math.min(Math.max(args.limit ?? 20, 1), 100);
  const db = open();
  try {
    const where = args.kind ? 'AND kind = ?' : '';
    const params: (string | number)[] = args.kind ? [today, args.kind, limit] : [today, limit];
    const due = db.prepare(`SELECT item_id, kind, due_date, interval_days, ease, last_quality, attempts FROM reviews WHERE due_date <= ? ${where} ORDER BY due_date, ease LIMIT ?`).all(...params);
    const totals = db.prepare('SELECT COUNT(*) AS tracked, COALESCE(SUM(attempts), 0) AS attempts FROM reviews').get() as { tracked: number; attempts: number };
    const upcoming = db.prepare('SELECT item_id, kind, due_date FROM reviews WHERE due_date > ? ORDER BY due_date LIMIT 5').all(today);
    return { date: today, due_count: due.length, due, upcoming, tracked_items: totals.tracked, total_attempts: totals.attempts, db_path: progressDbPath() };
  } finally {
    db.close();
  }
}

// Execute learner SQL on a fresh in-memory SQLite database and compare with a drill's
// expected rows. A new database is created per call, so writes cannot persist.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import type { Store } from './store.js';

const MAX_ROWS = 200;
// Statements that could reach outside the in-memory database.
const FORBIDDEN = /\b(attach|detach|pragma|vacuum|load_extension)\b/i;

function stripLiterals(sql: string): string {
  return sql.replace(/'(?:[^']|'')*'/g, "''").replace(/"(?:[^"]|"")*"/g, '""').replace(/--[^\n]*/g, ' ').replace(/\/\*[\s\S]*?\*\//g, ' ');
}

export function runSqlDrill(store: Store, args: { sql?: string; drill_id?: string; list?: boolean }) {
  const drills = store.catalog.sql_drills;
  if (args.list || (!args.sql && !args.drill_id)) {
    return {
      schema: readFileSync(join(store.dataDir, 'sql', 'schema.sql'), 'utf8'),
      drills: drills.map((d) => ({ id: d.id, level: d.level, question: d.question })),
    };
  }
  const drill = args.drill_id ? drills.find((d) => d.id === args.drill_id || String(d.number) === args.drill_id || d.id.startsWith(`${args.drill_id}-`)) : undefined;
  if (args.drill_id && !drill) throw new Error(`Unknown drill "${args.drill_id}". Call run_sql_drill with list=true to see the ${drills.length} drills.`);
  if (!args.sql) return { drill: { id: drill!.id, level: drill!.level, question: drill!.question }, schema: readFileSync(join(store.dataDir, 'sql', 'schema.sql'), 'utf8') };

  const sql = args.sql.trim().replace(/;+\s*$/, '');
  const bare = stripLiterals(sql);
  if (bare.includes(';')) throw new Error('Submit a single SQL statement.');
  if (FORBIDDEN.test(bare)) throw new Error('ATTACH, DETACH, PRAGMA, VACUUM and load_extension are not allowed in drills.');

  const db = new DatabaseSync(':memory:');
  try {
    db.exec(readFileSync(join(store.dataDir, 'sql', 'schema.sql'), 'utf8'));
    db.exec(readFileSync(join(store.dataDir, 'sql', 'seed.sql'), 'utf8'));
    let columns: string[] = [];
    let rows: string[][];
    try {
      const stmt = db.prepare(sql);
      const out = stmt.all() as Record<string, unknown>[];
      columns = out.length ? Object.keys(out[0]) : [];
      rows = out.map((r) => Object.values(r).map((v) => (v === null || v === undefined ? '' : String(v))));
    } catch (err) {
      return { status: 'sql_error', message: (err as Error).message, drill_id: drill?.id };
    }
    const shown = { columns, rows: rows.slice(0, MAX_ROWS), row_count: rows.length, truncated: rows.length > MAX_ROWS };
    if (!drill) return { status: 'executed', ...shown };

    const expected = drill.expected_rows;
    const ordered = /\border\s+by\b(?![^()]*\))/i.test(drill.reference_sql);
    const key = (r: string[]) => r.join('\u0001');
    const sorted = (rs: string[][]) => rs.map(key).sort();
    const same = ordered
      ? rows.length === expected.length && rows.every((r, i) => key(r) === key(expected[i]))
      : JSON.stringify(sorted(rows)) === JSON.stringify(sorted(expected));
    if (same) return { status: 'correct', drill_id: drill.id, question: drill.question, order_checked: ordered, ...shown };

    let difference: string;
    if (rows.length !== expected.length) difference = `row count: expected ${expected.length}, got ${rows.length}`;
    else if (rows.length && rows[0].length !== expected[0].length) difference = `column count: expected ${expected[0].length}, got ${rows[0].length}`;
    else if (JSON.stringify(sorted(rows)) === JSON.stringify(sorted(expected))) difference = 'the rows are right but the order is wrong';
    else {
      const exp = new Set(expected.map(key));
      const got = new Set(rows.map(key));
      difference = `${[...exp].filter((k) => !got.has(k)).length} expected row(s) missing, ${[...got].filter((k) => !exp.has(k)).length} unexpected row(s)`;
    }
    return { status: 'incorrect', drill_id: drill.id, question: drill.question, difference, order_checked: ordered, ...shown };
  } finally {
    db.close();
  }
}

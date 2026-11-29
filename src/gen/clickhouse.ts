// The one place that talks to ClickHouse, over its plain HTTP interface. No library.
// Where it is and how to sign in come from the environment (CLICKHOUSE_URL, CLICKHOUSE_USER, CLICKHOUSE_PASSWORD,
// CLICKHOUSE_DATABASE) and are never printed or logged. Without CLICKHOUSE_URL every call does nothing, and the game is the same.
import { gzipSync } from 'node:zlib';
import type { Row } from '../data/telemetry.ts';

const env = () => ({
  url: (process.env.CLICKHOUSE_URL ?? '').replace(/\/+$/, ''),
  user: process.env.CLICKHOUSE_USER ?? 'default',
  password: process.env.CLICKHOUSE_PASSWORD ?? '',
  db: (process.env.CLICKHOUSE_DATABASE ?? 'feuria').replace(/[^A-Za-z0-9_]/g, ''),
});
export const hasClickHouse = (): boolean => !!process.env.CLICKHOUSE_URL;
export const database = (): string => env().db;

async function send(query: string, body?: string, params: Record<string, string> = {}, timeoutMs = 20000, zip = false): Promise<string> {
  const e = env();
  if (!e.url) throw new Error('CLICKHOUSE_URL is not set');
  const q = new URLSearchParams();
  if (body !== undefined) q.set('query', query);
  for (const [k, v] of Object.entries(params)) q.set(`param_${k}`, v); // values travel apart from the query text, so they cannot change it
  // large inserts travel compressed: rows of JSON shrink about tenfold, and the upload is the slow part
  const payload = zip ? gzipSync(body ?? query) : (body ?? query);
  const res = await fetch(`${e.url}/?${q}`, { method: 'POST', headers: { 'X-ClickHouse-User': e.user, 'X-ClickHouse-Key': e.password, ...(zip ? { 'Content-Encoding': 'gzip' } : {}) }, body: payload, signal: AbortSignal.timeout(timeoutMs) });
  const text = await res.text();
  if (!res.ok) throw new Error(`ClickHouse answered HTTP ${res.status}: ${text.slice(0, 300)}`);
  return text;
}

/** A statement that returns nothing (used by the loader to empty the tables). */
export async function command(sql: string): Promise<void> { await send(sql, undefined, {}, 60000); }

export interface Answer { rows: Record<string, unknown>[]; ms: number; read: number } // ms and rows read as ClickHouse itself reports them
export async function select(sql: string, params: Record<string, string> = {}): Promise<Answer> {
  const json = JSON.parse(await send(`${sql.trim().replace(/;$/, '')} FORMAT JSON`, undefined, params));
  return { rows: json.data ?? [], ms: Math.round((json.statistics?.elapsed ?? 0) * 1000 * 10) / 10, read: json.statistics?.rows_read ?? 0 };
}

let ready: Promise<void> | null = null;
/** Makes the data base and the table if they are not there. Run once, before the first write. */
export function ensureSchema(): Promise<void> {
  const db = env().db;
  ready ??= (async () => {
    await send(`CREATE DATABASE IF NOT EXISTS ${db}`);
    await send(`CREATE TABLE IF NOT EXISTS ${db}.events (
      game_id String, source LowCardinality(String), style LowCardinality(String), content LowCardinality(String),
      seq UInt32, year UInt8, quarter UInt8, kind LowCardinality(String), type LowCardinality(String),
      ref String, choice LowCardinality(String), label String, outcome LowCardinality(String),
      roots UInt8, orbs UInt8, aether UInt8, unity UInt8, people UInt8, independence UInt8, ambio UInt16, tide Int8, red UInt8,
      ts DateTime64(3) DEFAULT now64(3)
    ) ENGINE = MergeTree ORDER BY (type, ref, game_id, seq)`);
    // Counts that the game asks for while it is played are kept up to date as rows arrive (incremental materialized views),
    // so the answer is a handful of rows read, however many games are on record. They must exist before the first row is written.
    await send(`CREATE TABLE IF NOT EXISTS ${db}.answer_counts (ref String, choice LowCardinality(String), source LowCardinality(String), n UInt64) ENGINE = SummingMergeTree ORDER BY (ref, choice, source)`);
    await send(`CREATE MATERIALIZED VIEW IF NOT EXISTS ${db}.answer_counts_mv TO ${db}.answer_counts AS SELECT ref, choice, source, count() AS n FROM ${db}.events WHERE type = 'answer' GROUP BY ref, choice, source`);
    await send(`CREATE TABLE IF NOT EXISTS ${db}.ending_counts (outcome LowCardinality(String), style LowCardinality(String), source LowCardinality(String), n UInt64) ENGINE = SummingMergeTree ORDER BY (outcome, style, source)`);
    await send(`CREATE MATERIALIZED VIEW IF NOT EXISTS ${db}.ending_counts_mv TO ${db}.ending_counts AS SELECT outcome, style, source, count() AS n FROM ${db}.events WHERE type = 'ended' GROUP BY outcome, style, source`);
  })().catch((err) => { ready = null; throw err; });
  return ready;
}

export async function insert(rows: Row[]): Promise<number> {
  if (!rows.length) return 0;
  await ensureSchema();
  // A played game sends a few rows at a time: those are buffered by the server into larger parts (async inserts). A simulation sends big batches as they are.
  const small = rows.length < 1000 ? ' SETTINGS async_insert = 1, wait_for_async_insert = 1' : '';
  await send(`INSERT INTO ${env().db}.events${small} FORMAT JSONEachRow`, rows.map((r) => JSON.stringify(r)).join('\n'), {}, 120000, rows.length >= 1000);
  return rows.length;
}

// ---------- the questions the game and the logic page ask ----------
const T = () => `${env().db}.events`;
export const queries = {
  /** How earlier games answered one letter. */
  choice: (ref: string) => select(`SELECT choice, sum(n) AS total, sumIf(n, source = 'play') AS people FROM ${env().db}.answer_counts WHERE ref = {ref:String} GROUP BY choice ORDER BY choice`, { ref }),
  /** How all recorded games ended. */
  endings: () => select(`SELECT outcome, sum(n) AS total, sumIf(n, source = 'play') AS people FROM ${env().db}.ending_counts GROUP BY outcome ORDER BY total DESC`),
  /** How many recorded games took exactly this path, and how many ended at all. */
  rarity: (ref: string) => select(`SELECT countIf(ref = {ref:String}) AS same, count() AS total FROM ${T()} WHERE type = 'ended'`, { ref }),
  /** Where one game's final numbers stand among all recorded endings: the share of games that ended lower, per parameter. */
  standing: (v: Record<string, number>) => select(`SELECT ${['roots', 'orbs', 'aether', 'unity', 'people', 'independence', 'ambio'].map((p) => `round(100 * countIf(${p} < {${p}:UInt16}) / count()) AS below_${p}`).join(', ')}, count() AS total FROM ${T()} WHERE type = 'ended'`,
    Object.fromEntries(['roots', 'orbs', 'aether', 'unity', 'people', 'independence', 'ambio'].map((p) => [p, String(Math.max(0, Math.min(65000, Math.round(Number(v[p]) || 0))))]))),
  /** What is in the table. */
  overview: () => select(`SELECT count() AS total_rows, uniqExact(game_id) AS games, uniqExactIf(game_id, source = 'play') AS played, uniqExactIf(game_id, source = 'sim') AS simulated, countIf(type = 'answer') AS answers, min(ts) AS first_ts, max(ts) AS last_ts FROM ${T()}`),
  /** Endings by way of playing. */
  byStyle: () => select(`SELECT style, sum(n) AS games, round(100 * sumIf(n, outcome = 'balanceThroughAmbition') / sum(n), 1) AS good, round(100 * sumIf(n, outcome IN ('lost', 'collapse')) / sum(n), 1) AS lost, round(100 * sumIf(n, outcome = 'collapse') / sum(n), 1) AS collapse FROM ${env().db}.ending_counts GROUP BY style ORDER BY good DESC`),
  /** The answers after which most games were lost: each answer joined to how its game ended. */
  deadliest: () => select(`SELECT a.ref AS ref, a.choice AS choice, any(a.label) AS label, uniqExact(a.game_id) AS games, round(100 * uniqExactIf(a.game_id, e.outcome IN ('lost', 'collapse')) / uniqExact(a.game_id), 1) AS lost
    FROM ${T()} AS a INNER JOIN (SELECT game_id, outcome FROM ${T()} WHERE type = 'ended') AS e ON a.game_id = e.game_id
    WHERE a.type = 'answer' GROUP BY ref, choice HAVING games >= 40 ORDER BY lost DESC LIMIT 8`),
  /** The answers after which most games reached the good ending. */
  luckiest: () => select(`SELECT a.ref AS ref, a.choice AS choice, any(a.label) AS label, uniqExact(a.game_id) AS games, round(100 * uniqExactIf(a.game_id, e.outcome = 'balanceThroughAmbition') / uniqExact(a.game_id), 1) AS good
    FROM ${T()} AS a INNER JOIN (SELECT game_id, outcome FROM ${T()} WHERE type = 'ended') AS e ON a.game_id = e.game_id
    WHERE a.type = 'answer' GROUP BY ref, choice HAVING games >= 40 ORDER BY good DESC LIMIT 8`),
  /** The tide season by season, by way of playing: the curve the game is about. */
  tide: () => select(`SELECT style, (year - 1) * 4 + quarter AS season, round(avg(tide), 2) AS avg_tide, round(avg(ambio), 1) AS avg_ambio, count() AS games FROM ${T()} WHERE type = 'endQuarter' GROUP BY style, season ORDER BY style, season`),
  /** Asking around before backing an idea: does it pay? */
  asking: () => select(`SELECT choice, count() AS backed, round(100 * countIf(outcome = 'success') / count(), 1) AS worked, round(100 * countIf(outcome = 'reckless') / count(), 1) AS reckless FROM ${T()} WHERE type = 'back' GROUP BY choice ORDER BY choice`),
  /** Which crises start most, and in which year. */
  crises: () => select(`SELECT ref, year, count() AS n FROM ${T()} WHERE type = 'crisisStarted' GROUP BY ref, year ORDER BY n DESC LIMIT 12`),
};

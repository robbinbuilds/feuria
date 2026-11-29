// npm run sim:load -- [games per style]
// Plays automatic games and writes every step to ClickHouse, then asks it the questions the logic page shows.
import { defaultConfig } from '../config.ts';
import { yearContent } from '../content/index.ts';
import { rowsFor } from '../data/telemetry.ts';
import type { Row } from '../data/telemetry.ts';
import { apply, createGame, legalActions, scenarioContext } from '../engine/engine.ts';
import { loadEnv } from '../gen/env.ts';
import { bots } from './bots.ts';

loadEnv();
const ch = await import('../gen/clickhouse.ts');
if (!ch.hasClickHouse()) { console.error('CLICKHOUSE_URL is not set (environment or .env). Nothing was written.'); process.exit(2); }
const games = Number(process.argv.find((a) => /^\d+$/.test(a)) ?? 500);
const run = Date.now().toString(36);
const STYLES = ['balanced', 'neverAsks', 'alwaysBold', 'alwaysSafe', 'random'];

await ch.ensureSchema();
// --fresh: start from empty tables, so a load that was cut short is not counted twice
if (process.argv.includes('--fresh')) for (const t of ['events', 'answer_counts', 'ending_counts']) await ch.command(`TRUNCATE TABLE ${ch.database()}.${t}`);
let buffer: Row[] = [], written = 0;
const flush = async () => {
  // one retry: a slow upload should not lose a whole run
  try { written += await ch.insert(buffer); } catch { written += await ch.insert(buffer); }
  buffer = [];
};
const t0 = Date.now();
for (const style of STYLES) {
  for (let seed = 1; seed <= games; seed++) {
    const meta = { game_id: `sim-${run}-${style}-${seed}`, source: 'sim' as const, style, content: 'sample' as const };
    let s = createGame(defaultConfig, seed), seq = 0, r = (seed ^ 0x9e3779b9) | 0;
    const rnd = () => { r = (r + 0x6d2b79f5) | 0; let t = r; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    for (let steps = 0; s.phase !== 'ended' && steps < 2000; steps++) {
      const action = s.phase === 'awaitingYear' ? { type: 'beginYear' as const, content: yearContent(scenarioContext(s)) } : bots[style](s, legalActions(s), rnd);
      const res = apply(s, action);
      const rows = rowsFor(meta, seq, s, action, res.state, res.events);
      seq += rows.length; buffer.push(...rows);
      s = res.state;
    }
    if (buffer.length >= 50000) await flush();
  }
  await flush();
  console.log(`  ${style.padEnd(11)} ${games} games written`);
}
const secs = (Date.now() - t0) / 1000;
console.log(`\n${written.toLocaleString('en')} rows from ${STYLES.length * games} games written in ${secs.toFixed(1)} s (playing and writing).\n`);
for (const name of ['overview', 'byStyle', 'asking', 'deadliest', 'luckiest'] as const) {
  const a = await ch.queries[name]();
  console.log(`${name}: ${a.ms} ms, ${a.read.toLocaleString('en')} rows read`);
  console.table(a.rows.map((row) => Object.fromEntries(Object.entries(row).map(([k, v]) => [k, typeof v === 'string' && v.length > 46 ? `${v.slice(0, 45)}…` : v]))));
}

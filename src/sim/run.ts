// npm run sim -- [games] [--json]
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { defaultConfig } from '../config.ts';
import { validateYear } from '../engine/validate.ts';
import type { ScenarioContext, YearContent } from '../engine/types.ts';
import { yearContent } from '../content/index.ts';
import { bots } from './bots.ts';
import { simulate } from './simulate.ts';

const games = Number(process.argv.find((a) => /^\d+$/.test(a)) ?? 1000);

// --generated: play the years that "npm run gen:check" saved in generated/, where there are any for that year.
let provide = yearContent;
let contentNote = 'sample content';
if (process.argv.includes('--generated')) {
  const pool: YearContent[][] = [[], [], [], []];
  if (existsSync('generated'))
    for (const f of readdirSync('generated').filter((f) => f.endsWith('.json'))) {
      const c = JSON.parse(readFileSync(`generated/${f}`, 'utf8')) as YearContent;
      if (validateYear(c).length === 0) pool[c.year - 1].push(c);
    }
  let n = 0;
  provide = (ctx: ScenarioContext) => (pool[ctx.year - 1].length ? pool[ctx.year - 1][n++ % pool[ctx.year - 1].length] : yearContent(ctx));
  contentNote = `generated content (${pool.map((p, i) => `year ${i + 1}: ${p.length || 'sample'}`).join(', ')})`;
}
const reports = Object.entries(bots).map(([name, bot]) => simulate(defaultConfig, name, bot, games, provide));

if (process.argv.includes('--json')) console.log(JSON.stringify(reports, null, 2));
else {
  const pct = (n: number) => `${((100 * n) / games).toFixed(1)}%`.padStart(7);
  console.log(`\n${games} playthroughs per strategy, ${contentNote}, seeds 1 to ${games}\n`);
  console.log('strategy      lost  finished  (in balance)   stuck   bold/game  bold never unlocked  main tasks won  crises/game  Ambio left');
  for (const r of reports)
    console.log(
      `${r.strategy.padEnd(11)}${pct(r.lost)}   ${pct(r.finished)}     ${pct(r.finishedInBalance)}  ${pct(r.stuck)}   ${r.boldChoices.toFixed(2).padStart(9)}  ${pct(r.boldNeverUnlocked).padStart(19)}  ${(100 * r.mainSuccess).toFixed(0).padStart(13)}%  ${r.crisesPerGame.toFixed(2).padStart(11)}  ${r.avgAmbioAtEnd.toFixed(1).padStart(10)}`,
    );
  for (const r of reports) {
    console.log(`\n${r.strategy}`);
    console.log('  lost by:       ' + (Object.entries(r.lostBy).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${pct(v).trim()}`).join(', ') || 'never'));
    console.log('  lost in year:  ' + r.lostInYear.map((v, i) => `Y${i + 1} ${pct(v).trim()}`).join(', '));
    console.log('  endings:       ' + (Object.entries(r.endings).map(([k, v]) => `${k} ${pct(v).trim()}`).join(', ') || 'none'));
    console.log('  results:       ' + Object.entries(r.labels).map(([k, v]) => `${k} ${v}`).join(', '));
    console.log('  final values:  ' + Object.entries(r.avgFinalParams).map(([k, v]) => `${k} ${v}`).join(', '));
  }
  console.log('\n"stuck" means the engine had no legal action or never ended. "in balance" means no parameter was red at the end.\n');
}

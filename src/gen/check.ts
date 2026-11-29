// npm run gen:check -- [rounds]
// Generates years for different paths and reports how often the result passes every check.
// The accepted years are saved in generated/ so they can be read and compared.
import { mkdirSync, writeFileSync } from 'node:fs';
import { defaultConfig } from '../config.ts';
import type { ScenarioContext } from '../engine/types.ts';
import { loadEnv } from './env.ts';
loadEnv();
const { generateYear } = await import('./scenario.ts');

const rounds = Number(process.argv[2] ?? 1);
const mid = defaultConfig.paramStart;
const cases: ScenarioContext[] = [
  { year: 1, pathCode: '', facts: [], params: mid, redZones: [] },
  { year: 2, pathCode: 'B++', facts: [{ kind: 'ambition', year: 1, ambitionId: 'y1:ysolde', person: 'Ysolde of Hartmark', outcome: 'backed' }], params: { ...mid, ambio: 0, aether: 62 }, redZones: [] },
  { year: 2, pathCode: 'S--', facts: [{ kind: 'safeVariant', year: 1, turningPointId: 'tp1', variant: 's1', label: "Accept Corvin's offer" }, { kind: 'ambition', year: 1, ambitionId: 'y1:ysolde', person: 'Ysolde of Hartmark', outcome: 'turnedAway' }], params: { ...mid, orbs: 62, independence: 18, people: 30 }, redZones: [{ param: 'independence', side: 'low' }] },
  { year: 3, pathCode: 'B+- S-+', facts: [{ kind: 'safeVariant', year: 2, turningPointId: 'tp2', variant: 's2', label: 'Ration ember and wait' }], params: { ...mid, orbs: 17, people: 28 }, redZones: [{ param: 'orbs', side: 'low' }] },
  { year: 4, pathCode: 'S+- B++ B-+', facts: [], params: { ...mid, ambio: 2, unity: 70 }, redZones: [] },
];
mkdirSync('generated', { recursive: true });
let ok = 0, total = 0;
for (let r = 0; r < rounds; r++)
  for (const [i, ctx] of cases.entries()) {
    const g = await generateYear(ctx);
    total++;
    if (g.source === 'generated') ok++;
    console.log(`year ${ctx.year} after "${ctx.pathCode || 'arrival'}": ${g.source}${g.model ? ` by ${g.model} in ${(g.ms! / 1000).toFixed(1)}s` : ''}, ${g.attempts} attempt(s)${g.errors.length ? `\n   ${g.errors.slice(0, 6).join('\n   ')}` : ''}`);
    if (g.source === 'generated') writeFileSync(`generated/year${ctx.year}-case${i}-round${r}.json`, JSON.stringify(g.content, null, 2));
  }
console.log(`\n${ok} of ${total} generated years passed every check.`);

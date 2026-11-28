// Play Feuria in the terminal.
// Usage: node scripts/play.ts [--seed 42]

import { createInterface } from 'node:readline';
import { createGame, needsMet, PARAMS, PARAM_LABEL } from '../src/game/engine.ts';
import type { Delta, GameState, OfferedOption } from '../src/game/engine.ts';
import { content } from '../src/game/content.ts';
import { decoderText, deskText, editionText } from '../src/news/paper.ts';
import { worldCard } from '../src/news/world.ts';
import { TRUSTED_SOURCES } from '../src/game/desk.ts';
import { writeLead } from '../src/news/writer.ts';
import { secret } from './services.ts';

const seedArg = process.argv.indexOf('--seed');
const seed = seedArg > -1 ? Number(process.argv[seedArg + 1]) : Math.floor(Math.random() * 1e9);
const game = createGame(content);
const lines = createInterface({ input: process.stdin })[Symbol.asyncIterator]();

const ask = async (question: string): Promise<string | null> => {
  process.stdout.write(question);
  const r = await lines.next();
  return r.done ? null : String(r.value).trim();
};

const fmtDelta = (d: Delta | undefined) =>
  PARAMS.filter((p) => d?.[p]).map((p) => `${PARAM_LABEL[p]} ${(d![p] as number) > 0 ? '+' : '−'}${Math.abs(d![p] as number)}`).join(', ');

const bar = (v: number) => '█'.repeat(Math.round(v / 5)).padEnd(20, '░');
const meters = (s: GameState) => {
  for (const p of PARAMS) console.log(`  ${PARAM_LABEL[p].padEnd(17)}${bar(s.params[p])} ${String(s.params[p]).padStart(3)}`);
  const sc = s.score;
  console.log(`\n  ${"Feuria's Future".padEnd(17)}${bar(sc.future)} ${String(sc.future).padStart(3)}  ${sc.zone.toUpperCase()}`);
  console.log(`  ${''.padEnd(17)}Flourish ${sc.flourish} · Self-reliance ${sc.selfReliance} · Harmony ${sc.harmony}`);
  if (!s.over) {
    const e = game.endingById(s.forecast.ending);
    console.log(`  ${'Forecast'.padEnd(17)}${e?.title ?? '?'} (${e?.win ? 'a win' : 'a loss'}) · Future ${s.forecast.future}, ${s.forecast.zone}`);
  }
};

// The week's newspaper, printed before the choices. With a Gemini key the lead is written by Gemini (if it is
// quick enough and passes the checks); otherwise it is the template from the data file.
async function showEdition(s: GameState) {
  const key = secret('GEMINI_API_KEY');
  const lead = key ? await writeLead(s.edition, content, { apiKey: key, model: secret('GEMINI_MODEL') || undefined, timeoutMs: 4000 }) : undefined;
  console.log('\n' + editionText(s.edition, content, lead));
}

// The Inovta Desk explainer and its "In our world" card, under the edition. In the terminal the card is shown
// straight away, which counts as flipping it: the decoder line unlocks.
async function showDesk(state: GameState): Promise<GameState> {
  const topic = state.edition.desk && game.deskTopic(state.edition.desk.id);
  if (!topic) return state;
  const card = await worldCard(topic, { tavilyKey: secret('TAVILY_API_KEY'), geminiKey: secret('GEMINI_API_KEY'), geminiModel: secret('GEMINI_MODEL') || undefined, sources: TRUSTED_SOURCES });
  console.log(deskText(topic, card));
  return game.step(state, { type: 'flip', topic: topic.id });
}

function showStatus(s: GameState) {
  console.log(`\n━━━━━━━━ Week ${s.week} of ${game.rules.weeks} ━━━━━━━━`);
  meters(s);
  for (const b of s.backings) console.log(`  Backing ${b.who}: Ambio +${b.ambioPerWeek} a week, ${b.weeksLeft} week${b.weeksLeft > 1 ? 's' : ''} left`);
  const tasks = game.upcomingTasks(s), tps = game.upcomingTurningPoints(s);
  if (tasks.length) console.log('\n  Deadlines');
  for (const t of tasks) {
    const needs = PARAMS.filter((p) => t.needs[p] !== undefined)
      .map((p) => `${PARAM_LABEL[p]} ≥ ${t.needs[p]} (now ${s.params[p]} ${s.params[p] >= (t.needs[p] as number) ? '✓' : '✗'})`).join(', ');
    console.log(`    week ${String(t.deadline).padStart(2)}  ${t.title}: ${needs}${needsMet(t.needs, s.params) ? '  → on track' : ''}`);
  }
  if (tps.length) console.log('\n  Turning points');
  for (const t of tps) console.log(`    week ${String(t.week).padStart(2)}  ${t.title}: Ambio ≥ ${t.minAmbio} (now ${s.params.ambio} ${s.params.ambio >= t.minAmbio ? '✓' : '✗'})`);
}

function describe(o: OfferedOption): string {
  const parts = [o.option.style === 'bold' ? `BOLD, fails ${Math.round(o.failChance * 100)}%` : 'safe'];
  if (o.cost) parts.push(`costs ${o.cost} Orbs`);
  if (fmtDelta(o.effects)) parts.push(fmtDelta(o.effects));
  if (o.option.back) parts.push(`then Ambio +${o.option.back.ambioPerWeek} a week for ${o.option.back.weeks} weeks`);
  return parts.join(' · ') + (o.affordable ? '' : '  [not enough Orbs]');
}

function showEvent(s: GameState, id: string, n: number, of: number) {
  const e = game.getEvent(id);
  const age = s.open.find((o) => o.id === id)!.age;
  const late = age ? `  [open ${age} week${age > 1 ? 's' : ''}: costs +${Math.round(100 * game.rules.openCostGrowth * age)}%]` : '';
  console.log(`\n  Event ${n} of ${of} · ${e.from}: ${e.title}${late}`);
  if (e.text) console.log(`  ${e.text}`);
  game.offeredOptions(s, id).forEach((o, i) => console.log(`    ${i + 1}) ${o.option.label.padEnd(40)} ${describe(o)}`));
  console.log(`    0) Leave it open (People −${game.rules.openPeoplePenalty} and Ambio −${game.rules.openAmbioPenalty} a week, costs grow)`);
}

function showNews(s: GameState, from: number) {
  for (const l of s.log.slice(from)) {
    if (l.kind === 'event') continue;
    console.log(`  · ${l.text}${fmtDelta(l.delta) ? `  [${fmtDelta(l.delta)}]` : ''}`);
  }
}

const wrap = (text: string, width = 76) => text.split(' ').reduce((out, word) => {
  const last = out[out.length - 1];
  if ((last + ' ' + word).length > width) out.push(word); else out[out.length - 1] = last ? last + ' ' + word : word;
  return out;
}, ['']);

let s = game.newGame(seed);
if (content.briefing) {
  console.log(`\n━━━━━━━━ ${content.briefing.title} ━━━━━━━━`);
  for (const p of content.briefing.paragraphs) console.log('\n' + wrap(p).map((l) => '  ' + l).join('\n'));
  console.log('');
}
console.log(`Feuria · seed ${seed} · pick options by number, q to quit`);
showNews(s, 0);

play: while (!s.over) {
  await showEdition(s);
  s = await showDesk(s);
  showStatus(s);
  const openNow = [...s.open];
  for (let i = 0; i < openNow.length; i++) {
    showEvent(s, openNow[i].id, i + 1, openNow.length);
    for (;;) {
      const offered = game.offeredOptions(s, openNow[i].id);
      const answer = await ask('  > ');
      if (answer === null || answer.toLowerCase() === 'q') break play;
      const n = Number(answer);
      if (answer === '' || !Number.isInteger(n) || n < 0 || n > offered.length) { console.log(`  Type a number from 0 to ${offered.length}.`); continue; }
      if (n > 0 && !offered[n - 1].affordable) { console.log(`  Not enough Orbs: that costs ${offered[n - 1].cost}, you have ${s.params.orbs}.`); continue; }
      if (n > 0) {
        const before = s.log.length;
        s = game.step(s, { type: 'choose', event: openNow[i].id, option: offered[n - 1].index });
        showNews(s, before);
      }
      break;
    }
  }
  const before = s.log.length;
  console.log(`\n  ── end of week ${s.week} ──`);
  s = game.step(s, { type: 'endWeek' });
  showNews(s, before);
}

if (s.over) {
  await showEdition(s);
  const e = game.ending(s)!;
  console.log(`\n━━━━━━━━ ${e.win ? 'WON' : 'LOST'}: ${e.title} ━━━━━━━━`);
  meters(s);
  console.log(`  World state: ${s.flags.join(', ') || 'nothing changed'}`);
  console.log(decoderText(game.decoder(s), 'Feuria decoder: what it all stood for'));
}
process.exit(0);

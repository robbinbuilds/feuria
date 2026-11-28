// Balance simulation: plays many games per bot and prints a report.
// Usage: node scripts/simulate.ts [--games 1000] [--seed 1] [--bots ignore,random] [--rollouts 20] [--json]

import { createGame, PARAMS, PARAM_LABEL } from '../src/game/engine.ts';
import type { GameState } from '../src/game/engine.ts';
import { content } from '../src/game/content.ts';
import { bots, playOn } from '../src/game/bots.ts';

const arg = (name: string, fallback: string) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
};
const games = Number(arg('games', '1000'));
const firstSeed = Number(arg('seed', '1'));
const rollouts = Number(arg('rollouts', '20'));       // replays of the rest of the game from each week-4 state
const rolloutGames = Math.min(games, 250);            // games per bot that get rollouts
const names = arg('bots', Object.keys(bots).join(',')).split(',');
const game = createGame(content);
const DECIDED_WEEK = 4;
const FORECAST_WEEK = 6;
const tp = content.turningPoints;
const isWin = (s: GameState) => !!game.ending(s)?.win;
const zero = <K extends string>(keys: readonly K[]) => Object.fromEntries(keys.map((k) => [k, 0])) as Record<K, number>;

const report = names.map((name) => {
  const bot = bots[name];
  if (!bot) throw new Error(`unknown bot ${name}`);
  const r = {
    bot: name, games, wins: 0, bigWins: 0, crashes: 0, broke: 0,
    endings: zero(content.endings.map((e) => e.id)),
    finalParams: zero(PARAMS),
    turningPoints: zero(tp.map((t) => t.id)),
    tasksHappened: zero(content.tasks.map((t) => t.id)),
    tasksTriggered: zero(content.tasks.map((t) => t.id)),
    anyZero: 0, zero: zero(PARAMS),
    leftOpenPerGame: 0, boldPerGame: 0, failsPerGame: 0, backedPerGame: 0,
    future: 0, zones: { thriving: 0, holding: 0, fading: 0 }, forecastRight: 0, forecastWinRight: 0,
    // runaway checks
    rolloutGames: 0, decidedLost: 0, decidedWon: 0,
    behind: 0, behindWins: 0, ahead: 0, aheadWins: 0,
    missedFirst: 0, missedFirstThenSecond: 0, missedFirstThenWon: 0,
  };
  const week4: { ambio: number; win: boolean }[] = [];
  for (let i = 0; i < games; i++) {
    const seed = firstSeed + i;
    const mid = playOn(game, bot, game.newGame(seed), seed, DECIDED_WEEK + 1); // state after week 4 has ended
    let predicted = '';
    const s = playOn(game, bot, mid, seed + 7919, Infinity, (x) => { if (x.week === FORECAST_WEEK) predicted = x.forecast.ending; });
    const win = isWin(s);
    const both = tp.every((t) => s.turningPoints[t.id] === 'pursued');
    if (win) r.wins++;
    r.future += s.score.future / games;
    r.zones[s.score.zone]++;
    if (predicted === s.ending) r.forecastRight++;
    if (!!game.endingById(predicted)?.win === win) r.forecastWinRight++;
    if (win && both) r.bigWins++;
    if (!win && s.zeroHits.length) r.crashes++;
    if (s.zeroHits.includes('orbs')) r.broke++;
    r.endings[s.ending as string]++;
    for (const p of PARAMS) r.finalParams[p] += s.params[p] / games;
    for (const t of tp) if (s.turningPoints[t.id] === 'pursued') r.turningPoints[t.id]++;
    for (const t of content.tasks) {
      if (s.activeTasks.includes(t.id)) r.tasksTriggered[t.id]++;
      if (s.tasks[t.id] === 'happened') r.tasksHappened[t.id]++;
    }
    if (s.zeroHits.length) r.anyZero++;
    for (const p of s.zeroHits) r.zero[p]++;
    r.leftOpenPerGame += s.log.filter((l) => l.kind === 'open').reduce((a, l) => a - (l.delta?.people ?? 0), 0) / game.rules.openPeoplePenalty / games;
    r.failsPerGame += s.log.filter((l) => l.kind === 'fail').length / games;
    r.boldPerGame += s.log.filter((l) => (l.kind === 'fail') || (l.kind === 'choice' && (l.delta?.ambio ?? 0) >= game.rules.boldAmbioGain)).length / games;
    r.backedPerGame += s.log.filter((l) => l.kind === 'backing').length / 3 / games;
    week4.push({ ambio: mid.params.ambio, win });
    if (tp.length >= 2 && s.turningPoints[tp[0].id] === 'missed') {
      r.missedFirst++;
      if (s.turningPoints[tp[1].id] === 'pursued') r.missedFirstThenSecond++;
      if (win) r.missedFirstThenWon++;
    }
    // Is the game decided after week 4? Replay the rest many times with different luck.
    if (i < rolloutGames && rollouts > 0) {
      let w = 0;
      for (let k = 0; k < rollouts; k++) {
        if (isWin(playOn(game, bot, { ...mid, rng: (seed * 100003 + k * 7907 + 13) | 0 }, seed * 31 + k))) w++;
      }
      r.rolloutGames++;
      if (w / rollouts <= 0.1) r.decidedLost++;
      if (w / rollouts >= 0.9) r.decidedWon++;
    }
  }
  // Behind or ahead at week 4: below or at/above this bot's median Ambio.
  const median = week4.map((g) => g.ambio).sort((a, b) => a - b)[Math.floor(week4.length / 2)];
  for (const g of week4) {
    if (g.ambio < median) { r.behind++; if (g.win) r.behindWins++; } else { r.ahead++; if (g.win) r.aheadWins++; }
  }
  return r;
});

if (process.argv.includes('--json')) {
  console.log(JSON.stringify(report, null, 2));
} else {
  const pct = (n: number, of: number) => (of ? `${Math.round((100 * n) / of)}%` : '-');
  const col = (s: string | number, w = 11) => String(s).padStart(w);
  const head = (label: string) => console.log('\n' + label.padEnd(34) + names.map((n) => col(n)).join(''));
  const row = (label: string, cells: (string | number)[]) => console.log(('  ' + label).padEnd(34) + cells.map((c) => col(c)).join(''));
  console.log(`Feuria balance report: ${games} games per bot, seeds ${firstSeed}-${firstSeed + games - 1}`);
  head('RESULT');
  row('wins', report.map((r) => pct(r.wins, games)));
  row('big wins (both turning points)', report.map((r) => pct(r.bigWins, games)));
  row('crashes (lost, a meter hit 0)', report.map((r) => pct(r.crashes, games)));
  row('went broke (Orbs hit 0)', report.map((r) => pct(r.broke, games)));
  head('ENDINGS');
  for (const e of content.endings) row(e.title.slice(0, 30), report.map((r) => pct(r.endings[e.id], games)));
  head('AVERAGE FINAL VALUES');
  for (const p of PARAMS) row(PARAM_LABEL[p], report.map((r) => r.finalParams[p].toFixed(0)));
  head("FEURIA'S FUTURE AT THE END");
  row('average score', report.map((r) => r.future.toFixed(0)));
  row(`thriving (${game.rules.thrivingFrom}+)`, report.map((r) => pct(r.zones.thriving, games)));
  row(`holding (${game.rules.holdingFrom}-${game.rules.thrivingFrom - 1})`, report.map((r) => pct(r.zones.holding, games)));
  row(`fading (under ${game.rules.holdingFrom})`, report.map((r) => pct(r.zones.fading, games)));
  head(`FORECAST IN WEEK ${FORECAST_WEEK}`);
  row('matched the actual ending', report.map((r) => pct(r.forecastRight, games)));
  row('right about win or loss', report.map((r) => pct(r.forecastWinRight, games)));
  head('TURNING POINTS PURSUED');
  for (const t of tp) row(`wk ${t.week} ${t.title}`.slice(0, 30), report.map((r) => pct(r.turningPoints[t.id], games)));
  head('MAIN TASKS HAPPENED (of games)');
  for (const t of content.tasks) row(`wk ${t.deadline} ${t.title}`.slice(0, 30), report.map((r) => pct(r.tasksHappened[t.id], games)));
  head('  ...of games where triggered');
  for (const t of content.tasks.filter((x) => x.requires)) row(`wk ${t.deadline} ${t.title}`.slice(0, 30), report.map((r) => pct(r.tasksHappened[t.id], r.tasksTriggered[t.id])));
  head('A METER HIT 0');
  row('any meter', report.map((r) => pct(r.anyZero, games)));
  for (const p of PARAMS) if (report.some((r) => r.zero[p])) row(PARAM_LABEL[p], report.map((r) => pct(r.zero[p], games)));
  head('PER GAME');
  row('bold options taken', report.map((r) => r.boldPerGame.toFixed(1)));
  row('bold options failed', report.map((r) => r.failsPerGame.toFixed(1)));
  row('characters backed', report.map((r) => r.backedPerGame.toFixed(1)));
  row('event-weeks left open', report.map((r) => r.leftOpenPerGame.toFixed(1)));
  if (rollouts > 0) {
    head(`RUNAWAY CHECK AFTER WEEK ${DECIDED_WEEK}`);
    row('already lost (win chance <=10%)', report.map((r) => pct(r.decidedLost, r.rolloutGames)));
    row('already won (win chance >=90%)', report.map((r) => pct(r.decidedWon, r.rolloutGames)));
    row('still open', report.map((r) => pct(r.rolloutGames - r.decidedLost - r.decidedWon, r.rolloutGames)));
  }
  head('COMEBACK');
  row('wins when ahead on Ambio, wk 4', report.map((r) => pct(r.aheadWins, r.ahead)));
  row('wins when behind on Ambio, wk 4', report.map((r) => pct(r.behindWins, r.behind)));
  if (tp.length >= 2) {
    row(`missed ${tp[0].title}`.slice(0, 30), report.map((r) => pct(r.missedFirst, games)));
    row('  ...then pursued the next one', report.map((r) => pct(r.missedFirstThenSecond, r.missedFirst)));
    row('  ...and still won', report.map((r) => pct(r.missedFirstThenWon, r.missedFirst)));
  }
  const reached = content.endings.filter((e) => report.some((r) => r.endings[e.id] > 0)).length;
  console.log(`\nEndings reached by at least one bot: ${reached} of ${content.endings.length}`);
  if (rollouts > 0) console.log(`Runaway check: the first ${rolloutGames} games per bot, each replayed ${rollouts} times from the end of week ${DECIDED_WEEK} with different luck.`);
}

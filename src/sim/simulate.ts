// Runs many automatic playthroughs and counts how they end.
import { apply, boldLock, createGame, legalActions, redZones, scenarioContext } from '../engine/engine.ts';
import type { Config, GameState, ResultLabel, ScenarioContext, YearContent } from '../engine/types.ts';
import type { Bot } from './bots.ts';

export interface PlayResult {
  seed: number;
  state: GameState;
  stuck: string | null; // why the game could not go on, if it could not
  steps: number;
  crisesStarted: number;
  crisesCompleted: number;
  boldLockedAtTurningPoint: number; // turning points at which bold was locked
  refusedAnswers: number; // tasks that could not be answered at all because People was too high
  mainsWon: number;
  mainsTotal: number;
}

export function play(config: Config, seed: number, bot: Bot, provide: (ctx: ScenarioContext) => YearContent): PlayResult {
  let s = createGame(config, seed);
  let r = (seed ^ 0x9e3779b9) | 0; // the bot's own randomness, apart from the game's
  const rnd = () => {
    r = (r + 0x6d2b79f5) | 0;
    let t = r;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const out: PlayResult = { seed, state: s, stuck: null, steps: 0, crisesStarted: 0, crisesCompleted: 0, boldLockedAtTurningPoint: 0, refusedAnswers: 0, mainsWon: 0, mainsTotal: 0 };
  while (s.phase !== 'ended') {
    if (++out.steps > 2000) { out.stuck = 'too many steps'; break; }
    let res;
    if (s.phase === 'awaitingYear') res = apply(s, { type: 'beginYear', content: provide(scenarioContext(s)) });
    else {
      const legal = legalActions(s);
      if (legal.length === 0) { out.stuck = 'no legal action'; break; }
      const action = bot(s, legal, rnd);
      if (action.type === 'turningPoint' && boldLock(s).length) out.boldLockedAtTurningPoint++;
      res = apply(s, action);
    }
    for (const e of res.events) {
      if (e.type === 'crisisStarted') out.crisesStarted++;
      if (e.type === 'crisisCompleted') out.crisesCompleted++;
      if (e.type === 'mainResolved') { out.mainsTotal++; if (e.success) out.mainsWon++; }
    }
    s = res.state;
  }
  out.state = s;
  return out;
}

export interface Report {
  strategy: string;
  games: number;
  lost: number;
  lostBy: Record<string, number>;
  lostInYear: number[];
  finished: number;
  finishedInBalance: number; // reached the end with no parameter in a red zone
  stuck: number;
  boldChoices: number; // average per game
  boldNeverUnlocked: number; // games in which bold was locked at every turning point reached
  mainSuccess: number; // share of main tasks that succeeded
  crisesPerGame: number;
  avgAmbioAtEnd: number;
  labels: Record<ResultLabel, number>;
  endings: Record<string, number>; // final ending types reached
  avgFinalParams: Record<string, number>;
}

export function simulate(config: Config, strategy: string, bot: Bot, games: number, provide: (ctx: ScenarioContext) => YearContent, firstSeed = 1): Report {
  const rep: Report = {
    strategy, games, lost: 0, lostBy: {}, lostInYear: [0, 0, 0, 0], finished: 0, finishedInBalance: 0, stuck: 0, boldChoices: 0, boldNeverUnlocked: 0,
    mainSuccess: 0, crisesPerGame: 0, avgAmbioAtEnd: 0,
    labels: { groundReady: 0, boldHalf: 0, overreach: 0, soundConsolidation: 0, holdingOn: 0, decline: 0 }, avgFinalParams: {}, endings: {},
  };
  let mainsWon = 0, mainsTotal = 0;
  for (let i = 0; i < games; i++) {
    const g = play(config, firstSeed + i, bot, provide);
    const s = g.state;
    if (g.stuck) rep.stuck++;
    else if (s.ended?.kind === 'lost') {
      rep.lost++;
      const k = `${s.ended.param} too ${s.ended.side}`;
      rep.lostBy[k] = (rep.lostBy[k] ?? 0) + 1;
      rep.lostInYear[s.ended.year - 1]++;
    } else {
      rep.finished++;
      if (redZones(s).length === 0) rep.finishedInBalance++;
      if (s.ended?.kind === 'final') rep.endings[s.ended.type] = (rep.endings[s.ended.type] ?? 0) + 1;
    }
    rep.boldChoices += s.path.filter((p) => p.choice === 'B').length;
    if (s.path.length > 0 && g.boldLockedAtTurningPoint === s.path.length) rep.boldNeverUnlocked++;
    for (const p of s.path) rep.labels[p.label]++;
    mainsWon += g.mainsWon; mainsTotal += g.mainsTotal;
    rep.crisesPerGame += g.crisesStarted;
    rep.avgAmbioAtEnd += s.params.ambio;
    for (const [k, v] of Object.entries(s.params)) rep.avgFinalParams[k] = (rep.avgFinalParams[k] ?? 0) + v;
  }
  rep.boldChoices /= games; rep.crisesPerGame /= games; rep.avgAmbioAtEnd /= games;
  rep.mainSuccess = mainsTotal ? mainsWon / mainsTotal : 0;
  for (const k of Object.keys(rep.avgFinalParams)) rep.avgFinalParams[k] = Math.round(rep.avgFinalParams[k] / games);
  return rep;
}

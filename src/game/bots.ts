// Bots for the balance simulation. A bot looks at one open event and returns the index
// of the option it takes, or null to leave the event open. It only gets options it can afford.

import { PARAMS, nextRandom } from './engine.ts';
import type { Delta, Game, GameState, OfferedOption, Param, Params } from './engine.ts';

export type Bot = (game: Game, state: GameState, offered: OfferedOption[], random: () => number) => number | null;

const best = (offered: OfferedOption[], score: (o: OfferedOption) => number): OfferedOption =>
  offered.reduce((a, b) => (score(b) > score(a) ? b : a));

/** What an option changes if it works: effects, minus its Orb cost, plus all the Ambio a backed character will bring. */
export const net = (o: OfferedOption): Delta => {
  const d: Delta = { ...o.effects };
  if (o.cost) d.orbs = (d.orbs ?? 0) - o.cost;
  if (o.option.back) d.ambio = (d.ambio ?? 0) + o.option.back.weeks * o.option.back.ambioPerWeek;
  return d;
};

const add = (params: Params, d: Delta): Params => {
  const p = { ...params };
  for (const k of PARAMS) p[k] = Math.max(0, Math.min(100, p[k] + (d[k] ?? 0)));
  return p;
};

const prefer = (style: 'bold' | 'safe'): Bot => (_g, _s, offered, random) => {
  const mine = offered.filter((o) => o.option.style === style);
  const from = mine.length ? mine : offered;
  return from[Math.floor(random() * from.length)].index;
};

export const bots: Record<string, Bot> = {
  /** Leaves every event open. */
  ignore: () => null,

  /** Picks a random option. */
  random: (_g, _s, offered, random) => offered[Math.floor(random() * offered.length)].index,

  /** Always picks the first option. */
  first: (_g, _s, offered) => offered[0].index,

  /** Always picks whatever raises Orbs most (or lowers it least), after its cost. */
  'orb-greedy': (_g, _s, offered) => best(offered, (o) => net(o).orbs ?? 0).index,

  /** Picks the option that raises the lowest meter; if none does, the next lowest, and so on. */
  balance: (_g, s, offered) => {
    const order = [...PARAMS].sort((a, b) => s.params[a] - s.params[b]);
    for (const p of order) {
      const raising = offered.filter((o) => (net(o)[p] ?? 0) > 0);
      if (raising.length) return best(raising, (o) => net(o)[p] as number).index;
    }
    return offered[0].index;
  },

  /** Always picks a bold option when it can afford one (a random one if there are several); otherwise any option it can afford. */
  bold: prefer('bold'),

  /** Always picks a safe option (a random one if there are several). */
  safe: prefer('safe'),

  /**
   * Extra, not in the brief: a stand-in for a careful player. Never takes an option that sets a flag only bad endings count.
   * When Orbs run low it earns first. Otherwise it weighs each meter by how far it is below what the next deadline,
   * the next turning point and the winning ending need, and discounts bold options by their chance of failing.
   */
  planner: (g, s, offered) => {
    const badFlags = new Set(g.content.endings.filter((e) => !e.win).flatMap((e) => e.when?.count?.flags ?? []));
    const clean = offered.filter((o) => !(o.option.setFlags ?? []).some((f) => badFlags.has(f)));
    const pool = clean.length ? clean : offered;
    if (s.params.orbs < 20) return best(pool, (o) => (1 - o.failChance) * (net(o).orbs ?? 0) - o.failChance * o.cost).index;
    // What each meter should reach: the winning ending's minimums with a margin, the next task, the next turning point.
    const want: Partial<Record<Param, number>> = {};
    const raise = (k: Param, v: number) => { want[k] = Math.max(want[k] ?? 0, v); };
    for (const e of g.content.endings.filter((x) => x.win)) for (const k of PARAMS) if (e.when?.min?.[k] !== undefined) raise(k, (e.when.min[k] as number) + (k === 'inovta' ? 20 : 8));
    const task = g.upcomingTasks(s)[0];
    if (task) for (const k of PARAMS) if (task.needs[k] !== undefined) raise(k, (task.needs[k] as number) + 3);
    const turn = g.upcomingTurningPoints(s)[0];
    if (turn) raise('ambio', turn.minAmbio + 4);
    const weight = (k: Param) => (k === 'orbs' ? 0.6 : s.params[k] < (want[k] ?? 0) ? 2 : 0.4);
    const worth = (d: Delta) => PARAMS.reduce((a, k) => a + weight(k) * (d[k] ?? 0), 0);
    return best(pool, (o) => (1 - o.failChance) * worth(net(o)) + o.failChance * worth({ orbs: -o.cost, ambio: -g.rules.boldFailAmbioLoss })).index;
  },
};

/** Plays on from a state until the game is over or `untilWeek` begins. Deterministic for a given state and botSeed.
 *  `onWeekStart` sees the state at the start of every week, before the bot acts. */
export function playOn(game: Game, bot: Bot, from: GameState, botSeed: number, untilWeek = Infinity, onWeekStart?: (s: GameState) => void): GameState {
  let botRng = (botSeed ^ 0x5bd1e995) | 0;
  const random = () => { const [v, next] = nextRandom(botRng); botRng = next; return v; };
  let s = from;
  while (!s.over && s.week < untilWeek) {
    onWeekStart?.(s);
    for (const open of [...s.open]) {
      const offered = game.offeredOptions(s, open.id).filter((o) => o.affordable);
      if (!offered.length) continue;
      const choice = bot(game, s, offered, random);
      if (choice !== null) s = game.step(s, { type: 'choose', event: open.id, option: choice });
    }
    s = game.step(s, { type: 'endWeek' });
  }
  return s;
}

export interface GameResult { state: GameState; win: boolean }

/** Plays one whole game with a bot. Deterministic for a given seed. */
export function playGame(game: Game, bot: Bot, seed: number): GameResult {
  const state = playOn(game, bot, game.newGame(seed), seed);
  return { state, win: !!game.ending(state)?.win };
}

// Automatic players. Each one sees the state and the legal actions and picks one.
// They only use what a player could know: whether an idea is reckless is read only after asking around.
import { effectiveEffects, mainLine, offeredAmbitions, openTasks } from '../engine/engine.ts';
import type { Action, AnswerContent, GameState, TaskState } from '../engine/types.ts';

export type Bot = (s: GameState, legal: Action[], random: () => number) => Action;

const END: Action = { type: 'endQuarter' };
const has = (legal: Action[], a: Action) => legal.some((x) => JSON.stringify(x) === JSON.stringify(a));
const urgency = (t: TaskState) => (t.source.kind === 'crisis' ? 2 : t.source.kind === 'event' ? 1 : 0);
const crisisFirst = (tasks: TaskState[]) => [...tasks].sort((a, b) => urgency(b) - urgency(a));

/** How much closer to (or further from) the middle an answer leaves the world. Higher is better. */
function balanceScore(s: GameState, t: TaskState, a: AnswerContent): number {
  let score = 0;
  for (const e of effectiveEffects(t, a)) {
    const z = s.config.redZones[e.param];
    const mid = (z.low + z.high) / 2;
    const before = s.params[e.param];
    const after = before + (e.dir === 'up' ? 1 : -1) * s.config.effectSizes[e.size];
    score += Math.abs(before - mid) - Math.abs(after - mid);
  }
  return score;
}
function pickAnswer(s: GameState, legal: Action[], choose: (t: TaskState, options: AnswerContent[]) => AnswerContent): Action | null {
  for (const t of crisisFirst(openTasks(s))) {
    const options = t.content.answers.filter((a) => has(legal, { type: 'answer', taskId: t.id, answer: a.id }));
    if (options.length) return { type: 'answer', taskId: t.id, answer: choose(t, options).id };
  }
  return null;
}
const turning = (legal: Action[]) => legal.some((a) => a.type === 'turningPoint');
const fallback = (legal: Action[]) => (has(legal, END) ? END : legal[0]);

/** Never takes a risk: protects parameters, turns every ambitious Feurian away, always chooses safe. */
export const alwaysSafe: Bot = (s, legal) => {
  const ans = pickAnswer(s, legal, (t, o) => [...o].sort((x, y) => balanceScore(s, t, y) - balanceScore(s, t, x))[0]);
  if (ans) return ans;
  for (const a of offeredAmbitions(s)) if (has(legal, { type: 'turnAway', ambitionId: a.id })) return { type: 'turnAway', ambitionId: a.id };
  if (turning(legal)) return { type: 'turningPoint', choice: s.year % 2 ? 's1' : 's2' };
  return fallback(legal);
};

/** Always pushes: progress over parameters, backs everyone without asking, bold whenever it is unlocked. */
export const alwaysBold: Bot = (s, legal) => {
  for (const a of offeredAmbitions(s)) if (has(legal, { type: 'back', ambitionId: a.id })) return { type: 'back', ambitionId: a.id };
  const ans = pickAnswer(s, legal, (_t, o) => o.find((a) => a.progress === 'adds') ?? o[0]);
  if (ans) return ans;
  if (turning(legal)) return has(legal, { type: 'turningPoint', choice: 'bold' }) ? { type: 'turningPoint', choice: 'bold' } : { type: 'turningPoint', choice: 's1' };
  return fallback(legal);
};

/** Picks any legal action. Ends the quarter early one time in six, so some tasks are left open. */
export const random: Bot = (_s, legal, rnd) => {
  const rest = legal.filter((a) => a.type !== 'endQuarter');
  if (rest.length === 0 || (has(legal, END) && rnd() < 1 / 6)) return fallback(legal);
  return rest[Math.floor(rnd() * rest.length)];
};

/** Plays the way the document hopes: asks around, backs sound ideas, earns the line, then goes bold on ready ground. */
const careful = (asks: boolean): Bot => (s, legal) => {
  const crisis = openTasks(s).some((t) => t.source.kind === 'crisis');
  if (!crisis)
    for (const a of offeredAmbitions(s)) {
      if (!asks && has(legal, { type: 'back', ambitionId: a.id })) return { type: 'back', ambitionId: a.id };
      if (!a.known && has(legal, { type: 'askAround', ambitionId: a.id })) return { type: 'askAround', ambitionId: a.id };
      if (a.known) {
        const act: Action = a.reckless ? { type: 'turnAway', ambitionId: a.id } : { type: 'back', ambitionId: a.id };
        if (has(legal, act)) return act;
      }
    }
  const ans = pickAnswer(s, legal, (t, o) => {
    if (t.source.kind === 'main') {
      const m = s.mains[t.source.index];
      const adds = o.find((a) => a.progress === 'adds');
      if (adds && m.progress < mainLine(s, t.source.index) + 1) return adds;
    }
    return [...o].sort((x, y) => balanceScore(s, t, y) - balanceScore(s, t, x))[0];
  });
  if (ans) return ans;
  for (const a of offeredAmbitions(s)) if (has(legal, { type: 'back', ambitionId: a.id })) return { type: 'back', ambitionId: a.id };
  if (turning(legal)) {
    const ready = s.mains.some((m) => m.result === true);
    if (ready && has(legal, { type: 'turningPoint', choice: 'bold' })) return { type: 'turningPoint', choice: 'bold' };
    return { type: 'turningPoint', choice: s.params.orbs <= s.params.people ? 's1' : 's2' };
  }
  return fallback(legal);
};

export const balanced = careful(true);
/** The same player, but backing every ambitious Feurian without asking around. Shows what asking is worth. */
export const neverAsks = careful(false);

export const bots: Record<string, Bot> = { alwaysSafe, alwaysBold, random, balanced, neverAsks };

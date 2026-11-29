// Feuria rules engine: pure state and actions. apply(state, action) returns a new state and what happened.
// No interface, no display text, no names, no numbers of its own: every number comes from the config.
import { SIZES, TIDAL, WORLD_PARAMS } from './types.ts';
import type {
  Action, AmbitionContent, EventContent, OwnAnswer, AmbitionState, AnswerContent, Config, Effect, FinalType, GameEvent, GameState, Param,
  ResultLabel, Result, Tidal, ScenarioContext, Side, Size, TaskState, WorldParam, YearContent,
} from './types.ts';
import { validateEvent, validateYear } from './validate.ts';

export const YEARS = 4;
export const QUARTERS = 4;

// ---------- reading the state ----------

export function zoneOf(config: Config, param: WorldParam, value: number): Side | null {
  const z = config.redZones[param];
  return value < z.low ? 'low' : value > z.high ? 'high' : null;
}
export function zone(s: GameState, param: WorldParam): Side | null {
  return zoneOf(s.config, param, s.params[param]);
}
export function redZones(s: GameState): { param: WorldParam; side: Side }[] {
  const out: { param: WorldParam; side: Side }[] = [];
  for (const p of WORLD_PARAMS) {
    const side = zone(s, p);
    if (side) out.push({ param: p, side });
  }
  return out;
}
/** Parameters that are not red yet, but within the warning margin of a red zone. */
export function nearRed(s: GameState): { param: WorldParam; side: Side }[] {
  const out: { param: WorldParam; side: Side }[] = [];
  const m = s.config.warning.margin;
  for (const p of WORLD_PARAMS) {
    if (zone(s, p)) continue;
    const z = s.config.redZones[p];
    if (s.params[p] < z.low + m) out.push({ param: p, side: 'low' });
    else if (s.params[p] > z.high - m) out.push({ param: p, side: 'high' });
  }
  return out;
}
/** How much of each slip the Ambio that is held takes away. */
export function heldBack(s: GameState): number {
  const n = s.config.ambio.holdsBack;
  return n > 0 ? Math.floor(s.params.ambio / n) : 0;
}
/** The tide: what each slipping parameter loses at the end of this quarter. Below zero, the tide has turned and it rises. */
export function tide(s: GameState): Record<Tidal, number> {
  const held = heldBack(s);
  const out = {} as Record<Tidal, number>;
  for (const p of TIDAL) {
    const extra = p === 'independence' && zone(s, 'aether') === 'low' ? s.config.standing.aetherLowExtraSlip : 0;
    out[p] = Math.max(s.config.slip.floor, s.slip[p] + extra - held);
  }
  return out;
}
export function eventOdds(s: GameState): number {
  const e = s.config.events;
  if (s.year < e.fromYear) return 0;
  return Math.min(1, e.chance + e.nearRedBonus * (nearRed(s).length + redZones(s).length));
}
export function absQuarter(s: GameState): number {
  return (s.year - 1) * QUARTERS + s.quarter;
}
export function pathCode(s: GameState): string {
  return s.path.map((e) => e.choice + (e.main1 ? '+' : '-') + (e.main2 ? '+' : '-')).join(' ');
}
export function scenarioContext(s: GameState): ScenarioContext {
  return { year: s.year, pathCode: pathCode(s), facts: structuredClone(s.facts), params: { ...s.params }, redZones: redZones(s) };
}
/** The line main task `index` must reach on its deadline, as things stand now. */
export function mainLine(s: GameState, index: number): number {
  const n = s.mains[index].symptomCount;
  const raise = redZones(s).length > 0 ? s.config.progress.redRaisesLine : 0;
  return Math.min(n, Math.floor(n / 2) + 1 + raise);
}
/** Why the bold option is locked. Empty when it can be taken. */
export function boldLock(s: GameState): ('ambio' | 'unity')[] {
  const out: ('ambio' | 'unity')[] = [];
  if (s.params.ambio < s.config.ambio.boldCost) out.push('ambio');
  if (zone(s, 'unity') === 'low') out.push('unity');
  return out;
}
/** The effects an answer has right now: costs grow while a task is left open. */
export function effectiveEffects(task: TaskState, answer: AnswerContent): Effect[] {
  return answer.effects.map((e) => {
    if (e.dir !== 'down' || task.growth === 0) return e;
    const i = Math.min(SIZES.length - 1, SIZES.indexOf(e.size) + task.growth);
    return { ...e, size: SIZES[i] };
  });
}
/** An answer that turns out better or worse than expected: its costs (or, without costs, its gains) move one size step. */
export function twisted(effects: Effect[], kind: 'lucky' | 'setback' | null): Effect[] {
  if (!kind) return effects;
  const step = (e: Effect, by: number): Effect | null => {
    const i = SIZES.indexOf(e.size) + by;
    return i < 0 ? null : { ...e, size: SIZES[Math.min(SIZES.length - 1, i)] };
  };
  const costs = effects.some((e) => e.dir === 'down');
  const roomUp = effects.some((e) => e.dir === 'down' && e.size !== 'large');
  const out = effects.map((e) => {
    if (kind === 'lucky') return costs ? (e.dir === 'down' ? step(e, -1) : e) : step(e, 1);
    if (costs && roomUp) return e.dir === 'down' ? step(e, 1) : e;
    return e.dir === 'up' ? step(e, -1) : e;
  });
  return out.filter((e): e is Effect => e !== null);
}
const WEIGHT: Record<Size, number> = { small: 1, medium: 2, large: 3 };
/**
 * Why an answer in the player's own words cannot be accepted. Empty when it can.
 * The rule is the same one the written answers follow: nothing is free. What it gives may not outweigh what it costs.
 */
export function ownAnswerProblems(config: Config, own: OwnAnswer, forMainTask: boolean): string[] {
  const out: string[] = [];
  if (!own || typeof own.label !== 'string' || own.label.trim().length < 3) return ['the answer has no words'];
  if (!Array.isArray(own.effects) || own.effects.length < 1) return ['an answer must change something'];
  if (own.effects.length > config.ownAnswer.maxEffects) out.push(`an answer may touch at most ${config.ownAnswer.maxEffects} parameters`);
  for (const e of own.effects) {
    if (!(WORLD_PARAMS as readonly string[]).includes(e?.param)) out.push(`unknown or forbidden parameter "${e?.param}"`);
    if (e?.dir !== 'up' && e?.dir !== 'down') out.push('direction must be up or down');
    if (!(SIZES as readonly string[]).includes(e?.size)) out.push('size must be small, medium or large');
  }
  if (new Set(own.effects.map((e) => e.param)).size !== own.effects.length) out.push('each parameter may appear once');
  if (own.progress !== undefined && !['adds', 'leaves', 'takes'].includes(own.progress)) out.push('progress must be adds, leaves or takes');
  if (own.progress !== undefined && own.progress !== 'leaves' && !forMainTask) out.push('this letter belongs to no larger trouble');
  if (out.length) return out;
  const sum = (dir: string) => own.effects.filter((e) => e.dir === dir).reduce((n, e) => n + WEIGHT[e.size], 0);
  const gives = sum('up') + (own.progress === 'adds' ? 1 : 0), costs = sum('down') + (own.progress === 'takes' ? 1 : 0);
  if (costs === 0) out.push('nothing is free: the answer must cost something');
  else if (gives > costs) out.push('the answer gives more than it costs');
  return out;
}
/** An event by its id: one of the year's own, or a consequence that has arrived. */
export function eventById(s: GameState, id: string): EventContent | undefined {
  return s.content?.events?.find((e) => e.id === id) ?? s.seeds.find((x) => x.event.id === id)?.event;
}
/** People too high: costly answers are refused. */
export function answerRefused(s: GameState, task: TaskState, answer: AnswerContent): boolean {
  if (zone(s, 'people') !== 'high') return false;
  return effectiveEffects(task, answer).some((e) => e.dir === 'down' && e.size === 'large');
}
export function rollOdds(s: GameState, a: AmbitionState): number {
  return a.highRisk ? s.config.odds.highRiskRoll : s.config.odds.roll;
}
export function extraAmbitionOdds(s: GameState): number {
  const o = s.config.odds;
  let p = o.extraBase;
  if (s.params.unity >= o.attractThreshold) p += o.extraUnityBonus;
  if (s.params.aether >= o.attractThreshold) p += o.extraAetherBonus;
  p += o.extraPerAmbio * s.params.ambio; // Ambio opens doors
  if (zone(s, 'orbs') === 'high') p *= o.orbsHighFactor;
  return Math.min(1, p);
}
/** The type of final ending, from the path, the final parameters and the Ambio left. PROVISIONAL: see FinalType. */
export function finalType(s: GameState): FinalType {
  if (redZones(s).length > 0) return 'outOfBalance';
  if (!s.path.some((p) => p.choice === 'B')) return 'stoodStill';
  if (s.path.filter((p) => p.label === 'overreach').length >= 2) return 'overreached';
  if (s.params.ambio <= 0) return 'spent';
  const t = tide(s);
  if (t.orbs > 0 || t.independence > 0) return 'heldForNow';
  return 'balanceThroughAmbition';
}
export function openTasks(s: GameState): TaskState[] {
  return s.tasks.filter((t) => t.status === 'open');
}
export function offeredAmbitions(s: GameState): AmbitionState[] {
  return s.ambitions.filter((a) => a.status === 'offered');
}

export function legalActions(s: GameState): Action[] {
  if (s.phase !== 'quarter') return [];
  const out: Action[] = [];
  if (s.clock.used < s.clock.budget) {
    for (const t of openTasks(s))
      for (const a of t.content.answers) if (!answerRefused(s, t, a)) out.push({ type: 'answer', taskId: t.id, answer: a.id });
    for (const a of offeredAmbitions(s)) {
      if (!a.known) out.push({ type: 'askAround', ambitionId: a.id });
      out.push({ type: 'back', ambitionId: a.id });
      out.push({ type: 'turnAway', ambitionId: a.id });
    }
  }
  if (s.quarter === QUARTERS && !s.turningPointChosen) {
    if (boldLock(s).length === 0) out.push({ type: 'turningPoint', choice: 'bold' });
    out.push({ type: 'turningPoint', choice: 's1' }, { type: 'turningPoint', choice: 's2' });
  } else out.push({ type: 'endQuarter' });
  return out;
}

// ---------- creating and changing the state ----------

export function createGame(config: Config, seed: number): GameState {
  return {
    config,
    rng: seed | 0,
    year: 1,
    quarter: 1,
    phase: 'awaitingYear',
    params: { ...config.paramStart },
    slip: { orbs: config.slip.orbs, independence: config.slip.independence, aether: config.slip.aether },
    safeCount: 0,
    path: [],
    facts: [],
    content: null,
    tasks: [],
    mains: [],
    ambitions: [],
    ambitionPool: [],
    guaranteedQuarter: 0,
    crises: [],
    crisisCount: 0,
    eventsSeen: [],
    seeds: [],
    clock: { budget: 0, used: 0 },
    turningPointChosen: false,
    ended: null,
  };
}

function rand(d: GameState): number {
  d.rng = (d.rng + 0x6d2b79f5) | 0;
  let t = d.rng;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

type Ev = GameEvent[];

function move(d: GameState, ev: Ev, param: Param, delta: number, reason: string): void {
  if (delta === 0) return;
  if (param === 'aether' && delta > 0 && zone(d, 'roots') === 'high') {
    ev.push({ type: 'blocked', param, reason: 'roots:high' }); // an untouched reserve: Aether cannot rise
    return;
  }
  const before = d.params[param];
  const max = param === 'ambio' ? Infinity : d.config.paramMax;
  const after = Math.max(d.config.paramMin, Math.min(max, before + delta));
  d.params[param] = after;
  if (after !== before) ev.push({ type: 'param', param, delta: after - before, value: after, reason });
}
function size(d: GameState, s: Size): number {
  return d.config.effectSizes[s];
}
function applyEffects(d: GameState, ev: Ev, effects: Effect[], reason: string, worth = 1): void {
  for (const e of effects) move(d, ev, e.param, (e.dir === 'up' ? 1 : -1) * Math.round(size(d, e.size) * worth), reason);
}

function spawnAmbition(d: GameState, ev: Ev, content: AmbitionContent, highRisk: boolean): void {
  const o = d.config.odds;
  let share = highRisk ? o.highRiskRecklessShare : o.recklessShare;
  if (d.params.aether >= o.attractThreshold) share -= o.aetherBetterIdeas; // Aether makes ideas better
  share += Math.min(o.recklessAmbioMax, o.recklessPerAmbio * d.params.ambio); // a daring Feuria has wilder ideas
  const id = `y${d.year}:${content.id}`;
  d.ambitions.push({ id, content, highRisk, reckless: rand(d) < share, known: false, status: 'offered' });
  ev.push({ type: 'ambitionAppeared', ambitionId: id, highRisk });
}

function startQuarter(d: GameState, ev: Ev): void {
  const abs = absQuarter(d);
  for (const t of d.tasks) if (t.status === 'scheduled' && t.appears <= abs) t.status = 'open';
  if (d.quarter < QUARTERS && d.content) {
    if (d.quarter === 1 && d.year > 1 && d.content.highRisk) spawnAmbition(d, ev, d.content.highRisk, true);
    if (d.quarter === d.guaranteedQuarter) spawnAmbition(d, ev, d.ambitionPool.shift()!, false);
    else {
      const reserved = d.quarter < d.guaranteedQuarter ? 1 : 0; // the guaranteed one is kept for its quarter
      if (d.ambitionPool.length > reserved && rand(d) < extraAmbitionOdds(d)) spawnAmbition(d, ev, d.ambitionPool.pop()!, false);
    }
  }
  // A consequence that is due arrives first, and takes the place of this quarter's chance event. Not in the quarter of the decision.
  const due = d.quarter < QUARTERS ? d.seeds.find((x) => x.status === 'waiting' && x.due <= abs) : undefined;
  if (due) {
    due.status = 'arrived';
    const taskId = `y${d.year}q${d.quarter}:${due.event.id}`;
    d.tasks.push({ id: taskId, content: due.event.task, source: { kind: 'event', eventId: due.event.id }, appears: abs, status: 'open', growth: 0 });
    ev.push({ type: 'eventHappened', eventId: due.event.id, taskId });
  } else if (d.quarter < QUARTERS && d.content?.events?.length && d.year >= d.config.events.fromYear && rand(d) < eventOdds(d)) {
    const unseen = d.content.events.filter((e) => !d.eventsSeen.includes(e.id));
    const chances = unseen.filter((e) => e.opportunity);
    const lucky = chances.length > 0 && d.params.ambio >= d.config.events.opportunityAmbio && rand(d) < d.config.events.opportunityShare;
    const fresh = lucky ? chances : unseen.filter((e) => !e.opportunity);
    const weak = new Set([...nearRed(d), ...redZones(d)].map((x) => x.param));
    const fitting = fresh.filter((e) => e.weak && weak.has(e.weak)); // trouble finds the weak spot
    // Nobody writes twice in one season: an event whose writer already has a letter open is kept for later.
    const who = (x?: string) => (x ?? '').split(',')[0];
    const writing = new Set([...openTasks(d).map((t) => who(t.content.from)), ...offeredAmbitions(d).map((a) => who(a.content.person))]);
    const free = (list: EventContent[]) => list.filter((e) => !writing.has(who(e.task.from)));
    const pool: EventContent[] = free(fitting).length ? free(fitting) : free(fresh);
    if (pool.length) {
      const e = pool[Math.floor(rand(d) * pool.length)];
      const taskId = `y${d.year}q${d.quarter}:${e.id}`;
      d.eventsSeen.push(e.id);
      d.tasks.push({ id: taskId, content: e.task, source: { kind: 'event', eventId: e.id }, appears: abs, status: 'open', growth: 0 });
      ev.push({ type: 'eventHappened', eventId: e.id, taskId });
    }
  }
  const offered = openTasks(d).length + offeredAmbitions(d).length;
  const c = d.config.clock;
  let budget = offered === 0 ? 0 : c.base + Math.ceil(c.perConversation * offered);
  if (offered > 0 && zone(d, 'unity') === 'high') budget = Math.max(1, budget + d.config.standing.unityHighBudget); // rigid consensus
  d.clock = { budget, used: 0 };
  ev.push({ type: 'quarterStarted', year: d.year, quarter: d.quarter, budget });
}

function beginYear(d: GameState, ev: Ev, content: YearContent): void {
  if (d.phase !== 'awaitingYear') throw new Error('beginYear: a year is already running');
  if (content.year !== d.year) throw new Error(`beginYear: content is for year ${content.year}, the game is in year ${d.year}`);
  const errors = validateYear(content);
  if (errors.length) throw new Error('beginYear: invalid content\n' + errors.join('\n'));
  d.content = content;
  d.turningPointChosen = false;
  d.tasks = d.tasks.filter((t) => t.status === 'scheduled' || t.status === 'open'); // crisis tasks carry over
  d.ambitions = [];
  d.ambitionPool = [...content.ambitions];
  if (d.year > 1) for (const p of TIDAL) d.slip[p] += d.config.slip.perYear; // the world moves faster every year
  const base = (d.year - 1) * QUARTERS;
  d.mains = content.mainTasks.map((m, i) => ({
    id: m.id, symptomCount: m.symptoms.length, deadline: d.config.deadlines[i], progress: 0, conversations: 0, revealed: false, result: null,
  }));
  content.mainTasks.forEach((m, i) => {
    const deadline = d.config.deadlines[i];
    m.symptoms.forEach((s, j) => {
      const q = 1 + Math.floor((j * deadline) / m.symptoms.length); // spread over the quarters before the deadline
      d.tasks.push({ id: `y${d.year}:${s.id}`, content: s, source: { kind: 'main', index: i as 0 | 1 }, appears: base + q, status: 'scheduled', growth: 0 });
    });
  });
  for (const quest of content.sideQuests) {
    const q = 1 + Math.floor(rand(d) * (QUARTERS - 1));
    for (const t of quest.tasks)
      d.tasks.push({ id: `y${d.year}:${t.id}`, content: t, source: { kind: 'side', questId: quest.id }, appears: base + q, status: 'scheduled', growth: 0 });
  }
  d.guaranteedQuarter = 1 + Math.floor(rand(d) * (QUARTERS - 1));
  d.phase = 'quarter';
  startQuarter(d, ev);
}

function talk(d: GameState): void {
  if (d.clock.used >= d.clock.budget) throw new Error('the clock of this quarter has run out');
  d.clock.used++;
}

function answer(d: GameState, ev: Ev, taskId: string, answerId: string, own?: OwnAnswer): void {
  const t = d.tasks.find((x) => x.id === taskId && x.status === 'open');
  if (!t) throw new Error(`answer: no open task "${taskId}"`);
  let a: AnswerContent | undefined;
  if (own) {
    const problems = ownAnswerProblems(d.config, own, t.source.kind === 'main');
    if (problems.length) throw new Error(`ownAnswer: ${problems.join('; ')}`);
    a = { id: 'a', label: own.label, effects: own.effects, progress: t.source.kind === 'main' ? (own.progress ?? 'leaves') : undefined };
    t.own = { label: own.label, effects: own.effects, progress: a.progress };
  } else a = t.content.answers.find((x) => x.id === answerId);
  if (!a) throw new Error(`answer: task "${taskId}" has no answer "${answerId}"`);
  if (answerRefused(d, t, a)) throw new Error('answer: refused, People is too high for a costly answer');
  talk(d);
  const tw = d.config.twist;
  const kind = tw.chance > 0 && rand(d) < tw.chance ? (rand(d) < tw.luckyShare ? 'lucky' : 'setback') : null;
  applyEffects(d, ev, twisted(effectiveEffects(t, a), kind), 'answer');
  if (kind) ev.push({ type: 'twist', kind, taskId });
  move(d, ev, 'people', d.config.listening.peoplePerAnswer, 'listened'); // a Feurian was heard
  t.status = 'answered';
  t.answer = own ? 'own' : a.id;
  if (t.source.kind === 'main') {
    const m = d.mains[t.source.index];
    m.progress += d.config.progress[a.progress ?? 'leaves'];
    m.conversations++;
    if (!m.revealed && m.conversations >= d.config.reveal.conversations) {
      m.revealed = true;
      ev.push({ type: 'mainRevealed', index: t.source.index });
    }
  } else if (t.source.kind === 'crisis') {
    const crisisId = t.source.crisisId;
    const left = d.tasks.some((x) => x.source.kind === 'crisis' && x.source.crisisId === crisisId && x.status !== 'answered');
    const c = d.crises.find((x) => x.id === crisisId)!;
    if (!left && c.status === 'active') {
      c.status = 'completed';
      const z = d.config.redZones[c.param];
      const side = zone(d, c.param);
      const target = side === 'low' ? z.low + d.config.crisis.returnMargin : side === 'high' ? z.high - d.config.crisis.returnMargin : d.params[c.param];
      move(d, ev, c.param, target - d.params[c.param], 'crisisCompleted');
      ev.push({ type: 'crisisCompleted', crisisId, param: c.param });
    }
  }
}

function findAmbition(d: GameState, id: string): AmbitionState {
  const a = d.ambitions.find((x) => x.id === id && x.status === 'offered');
  if (!a) throw new Error(`no ambitious Feurian "${id}" on offer`);
  return a;
}
function turnAway(d: GameState, ev: Ev, a: AmbitionState, status: 'turnedAway' | 'lapsed'): void {
  a.status = status;
  const free = a.known && a.reckless; // shown to be reckless: turning it away costs nothing
  if (!free) move(d, ev, 'independence', -size(d, d.config.backing.turnedAway), 'turnedAway');
  d.facts.push({ kind: 'ambition', year: d.year, ambitionId: a.id, person: a.content.person, outcome: 'turnedAway' });
  ev.push({ type: 'turnedAway', ambitionId: a.id, cost: !free });
}
function back(d: GameState, ev: Ev, a: AmbitionState): void {
  const b = d.config.backing;
  a.status = 'backed';
  move(d, ev, 'orbs', -size(d, a.highRisk ? b.highRiskCost : b.cost), 'backing');
  d.facts.push({ kind: 'ambition', year: d.year, ambitionId: a.id, person: a.content.person, outcome: 'backed' });
  if (a.reckless) {
    move(d, ev, a.content.recklessDamage, -size(d, a.highRisk ? b.highRiskRecklessDamage : b.recklessDamage), 'recklessIdea');
    move(d, ev, 'ambio', -d.config.ambio.recklessLoss, 'recklessIdea'); // a reckless idea that blows up costs Feuria its nerve
    ev.push({ type: 'backed', ambitionId: a.id, outcome: 'reckless' });
  } else if (rand(d) < rollOdds(d, a)) {
    move(d, ev, 'ambio', a.highRisk ? d.config.ambio.highRiskSuccess : d.config.ambio.soundSuccess, 'ideaWorked');
    applyEffects(d, ev, a.content.successEffects, 'ideaWorked');
    ev.push({ type: 'backed', ambitionId: a.id, outcome: 'success' });
  } else {
    move(d, ev, 'ambio', d.config.ambio.soundFailed, 'ideaTried'); // a sound idea that failed still shows that Feuria dares
    ev.push({ type: 'backed', ambitionId: a.id, outcome: 'failed' });
  }
}

function turningPoint(d: GameState, ev: Ev, choice: 'bold' | 's1' | 's2'): void {
  if (d.quarter !== QUARTERS || d.turningPointChosen) throw new Error('turningPoint: not available now');
  const tp = d.content!.turningPoint;
  const main1 = d.mains[0].result === true;
  const main2 = d.mains[1].result === true;
  const won = Number(main1) + Number(main2);
  let label: ResultLabel;
  let worth = 1;
  const sl = d.config.slip;
  if (choice === 'bold') {
    if (boldLock(d).length) throw new Error('turningPoint: the bold option is locked');
    move(d, ev, 'ambio', -d.config.ambio.boldCost, 'boldOption');
    applyEffects(d, ev, tp.bold.effects, 'boldOption');
    for (const p of TIDAL) d.slip[p] = Math.max(sl.min, d.slip[p] - sl.afterBold);
    label = won === 2 ? 'groundReady' : won === 1 ? 'boldHalf' : 'overreach';
    d.path.push({ year: d.year, choice: 'B', main1, main2, label });
  } else {
    const v = tp.safe.find((x) => x.id === choice);
    if (!v) throw new Error(`turningPoint: unknown choice "${choice}"`);
    worth = d.config.safeWorth[Math.min(d.safeCount, d.config.safeWorth.length - 1)];
    applyEffects(d, ev, v.effects, 'safeOption', worth);
    d.safeCount++;
    for (const p of TIDAL) d.slip[p] += sl.afterSafe;
    d.facts.push({ kind: 'safeVariant', year: d.year, turningPointId: tp.id, variant: v.id, label: v.label });
    label = won === 2 ? 'soundConsolidation' : won === 1 ? 'holdingOn' : 'decline';
    d.path.push({ year: d.year, choice: 'S', variant: v.id, main1, main2, label });
  }
  // What a safe result gives wears out with the safe choices. What it takes away does not.
  for (const e of d.config.resultEffects[label]) applyEffects(d, ev, [e], `result:${label}`, e.dir === 'up' ? worth : 1);
  d.turningPointChosen = true;
  ev.push({ type: 'turningPoint', choice: choice === 'bold' ? 'B' : 'S', variant: choice === 'bold' ? undefined : choice, label, pathCode: pathCode(d) });
}

function endQuarter(d: GameState, ev: Ev): void {
  if (d.quarter === QUARTERS && !d.turningPointChosen) throw new Error('endQuarter: the turning point must be answered first');
  const cfg = d.config;
  const abs = absQuarter(d);

  // 1. Deadlines resolve in their own quarter, whether or not the player did anything.
  d.mains.forEach((m, i) => {
    if (m.result !== null || m.deadline !== d.quarter) return;
    const line = mainLine(d, i);
    m.result = m.progress >= line;
    m.revealed = true;
    for (const t of d.tasks) if (t.source.kind === 'main' && t.source.index === i && t.status !== 'answered') t.status = 'closed';
    ev.push({ type: 'mainResolved', index: i, success: m.result, progress: m.progress, line });
    if (m.result) move(d, ev, 'ambio', cfg.ambio.mainSolved, 'troubleSolved'); // a trouble solved at the root: Feuria believes it can
    applyEffects(d, ev, m.result ? cfg.mainResult.succeeded : cfg.mainResult.failed, m.result ? 'troubleSolved' : 'troubleFailed'); // what was spent on it comes back, or does not
  });

  // 2. Quarter 3 closes the year's tasks: the fourth quarter holds only the turning point and open crises.
  if (d.quarter === QUARTERS - 1) {
    for (const t of d.tasks) if (t.source.kind === 'side' && t.status !== 'answered') t.status = 'closed';
    for (const a of offeredAmbitions(d)) {
      if (cfg.rules.ambitionUnanswered === 'turnedAway') turnAway(d, ev, a, 'lapsed');
      else a.status = 'lapsed';
    }
  }

  // An event waits one quarter only. Unanswered, it takes its own toll.
  for (const t of openTasks(d)) {
    if (t.source.kind !== 'event') continue;
    const id = t.source.eventId;
    t.status = 'closed';
    applyEffects(d, ev, eventById(d, id)?.ignored ?? [], 'eventIgnored');
    ev.push({ type: 'eventIgnored', eventId: id });
  }

  // 3. Open choices grow and lower People.
  const growth = zone(d, 'people') === 'low' ? cfg.openTask.growthWhenPeopleLow : cfg.openTask.growthPerQuarter;
  for (const t of openTasks(d)) {
    move(d, ev, 'people', -size(d, cfg.openTask.peoplePerQuarter), 'openTask');
    t.growth += growth;
  }

  // 4. Standing effects of the red zones, then the slip.
  const z = Object.fromEntries(WORLD_PARAMS.map((p) => [p, zone(d, p)])) as Record<WorldParam, Side | null>;
  if (z.orbs === 'low') move(d, ev, 'people', -size(d, cfg.standing.orbsLowPeople), 'standing:orbs:low');
  if (z.roots === 'low') move(d, ev, 'people', -size(d, cfg.standing.rootsLowPeople), 'standing:roots:low');
  if (z.aether === 'high') move(d, ev, 'roots', -size(d, cfg.standing.aetherHighRoots), 'standing:aether:high');
  if (z.independence === 'high') move(d, ev, 'orbs', -size(d, cfg.standing.independenceHighOrbs), 'standing:independence:high');
  if (d.params.aether >= cfg.odds.attractThreshold) move(d, ev, 'orbs', cfg.aether.orbReturnPerQuarter, 'aetherReturn');
  const pull = tide(d);
  for (const p of TIDAL) move(d, ev, p, -pull[p], pull[p] > 0 ? 'slip' : 'tideTurned');

  // 5. The six world parameters are checked against their red zones.
  const late = d.crises.find((c) => c.status === 'active' && abs >= c.deadline);
  if (late) {
    d.phase = 'ended';
    d.ended = { kind: 'lost', param: late.param, side: late.side, year: d.year, quarter: d.quarter };
    ev.push({ type: 'ended', ending: d.ended });
    return;
  }
  const red = redZones(d);
  if (cfg.crisis.collapseAt > 0 && red.length >= cfg.crisis.collapseAt) {
    d.phase = 'ended';
    d.ended = { kind: 'lost', param: red[0].param, side: red[0].side, year: d.year, quarter: d.quarter, collapse: red };
    ev.push({ type: 'ended', ending: d.ended });
    return;
  }
  const last = abs === YEARS * QUARTERS;
  if (!last)
    for (const { param, side } of redZones(d)) {
      if (d.crises.some((c) => c.param === param && c.status === 'active')) continue;
      const id = `crisis${++d.crisisCount}`;
      const deadline = abs + cfg.crisis.quarters;
      d.crises.push({ id, param, side, started: abs, deadline, status: 'active' });
      const all = d.content!.crises[`${param}:${side}`].tasks;
      const earlier = d.crises.filter((c) => c.param === param && c.side === side).length - 1; // this kind of crisis, before this one
      const n = Math.max(1, Math.min(all.length, cfg.crisis.letters));
      const mine = Array.from({ length: n }, (_, k) => all[(earlier * n + k) % all.length]);
      for (const t of mine)
        d.tasks.push({ id: `${id}:${t.id}`, content: t, source: { kind: 'crisis', crisisId: id }, appears: abs + 1, status: 'scheduled', growth: 0 });
      ev.push({ type: 'crisisStarted', crisisId: id, param, side, deadline });
    }

  // 6. On to the next quarter, the next year, or the ending.
  if (d.quarter < QUARTERS) {
    d.quarter++;
    startQuarter(d, ev);
  } else {
    ev.push({ type: 'yearEnded', year: d.year });
    if (last) {
      d.phase = 'ended';
      d.ended = { kind: 'final', pathCode: pathCode(d), type: finalType(d), red: redZones(d) };
      ev.push({ type: 'ended', ending: d.ended });
    } else {
      d.year++;
      d.quarter = 1;
      d.phase = 'awaitingYear';
    }
  }
}

export function apply(state: GameState, action: Action): Result {
  if (state.phase === 'ended') throw new Error('the game has ended');
  const { config, content, ...rest } = state;
  const d = structuredClone(rest) as GameState; // config and content are never changed, so they are shared
  d.config = config;
  d.content = content;
  const ev: Ev = [];
  if (action.type === 'beginYear') beginYear(d, ev, action.content);
  else {
    if (d.phase !== 'quarter') throw new Error(`${action.type}: the year has not begun`);
    switch (action.type) {
      case 'answer': answer(d, ev, action.taskId, action.answer); break;
      case 'ownAnswer': answer(d, ev, action.taskId, 'own', action.own); break;
      case 'plant': {
        // A consequence costs no conversation: it is written down now and arrives by itself.
        const sd = d.config.seeds;
        if (d.seeds.filter((x) => x.status === 'waiting').length >= sd.maxWaiting) throw new Error('plant: too many consequences are already on their way');
        if (!Number.isInteger(action.after) || action.after < sd.minAfter || action.after > sd.maxAfter) throw new Error(`plant: a consequence arrives after ${sd.minAfter} to ${sd.maxAfter} quarters`);
        const id = `seed${d.seeds.length + 1}`;
        const event: EventContent = { ...structuredClone(action.event), id, task: { ...structuredClone(action.event.task), id: `${id}-letter` } };
        const errors = validateEvent(event);
        if (errors.length) throw new Error('plant: invalid consequence\n' + errors.join('\n'));
        const dueAt = absQuarter(d) + action.after;
        d.seeds.push({ event, due: dueAt, planted: absQuarter(d), status: 'waiting' });
        ev.push({ type: 'planted', eventId: id, due: dueAt });
        break;
      }
      case 'askAround': {
        const a = findAmbition(d, action.ambitionId);
        if (a.known) throw new Error('askAround: already asked');
        talk(d);
        a.known = true;
        ev.push({ type: 'asked', ambitionId: a.id, reckless: a.reckless });
        break;
      }
      case 'back': { const a = findAmbition(d, action.ambitionId); talk(d); back(d, ev, a); break; }
      case 'turnAway': { const a = findAmbition(d, action.ambitionId); talk(d); turnAway(d, ev, a, 'turnedAway'); break; }
      case 'turningPoint': turningPoint(d, ev, action.choice); break;
      case 'endQuarter': endQuarter(d, ev); break;
    }
  }
  return { state: d, events: ev };
}

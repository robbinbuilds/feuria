// Feuria game engine. Pure functions, no dependencies, no Node or browser APIs.
// All content and numbers come in through a Content object (see content.ts).
// Only erasable TypeScript syntax is used, so Node 22+ and any bundler can load this file directly.

export const PARAMS = ['roots', 'orbs', 'inovta', 'ambio', 'unity', 'people', 'independence'] as const;
export type Param = (typeof PARAMS)[number];
export type Params = Record<Param, number>;
export type Delta = Partial<Params>;

export const PARAM_LABEL: Record<Param, string> = {
  roots: 'Roots', orbs: 'Orbs', inovta: 'Inovta', ambio: 'Ambio', unity: 'Unity', people: 'People', independence: 'Independence',
};

// ---------- content types ----------

export interface Condition {
  flags?: string[];      // all of these are set
  notFlags?: string[];   // none of these is set
  anyFlags?: string[];   // at least one of these is set
  min?: Delta;           // meter >= value
  max?: Delta;           // meter <= value
  // at least `min` of `flags` are set, and at least as many as are set from `notFewerThan`
  count?: { flags: string[]; min: number; notFewerThan?: string[] };
}

/** A story for the newspaper: template text and the one thing the lead image shows. */
export interface NewsDef { headline: string; article: string; image: string }

export interface Outcome {
  news?: NewsDef;        // the story this outcome makes in next week's paper
  effects?: Delta;
  setFlags?: string[];
  clearFlags?: string[];
  text?: string;
}

/** Backing a character: their bold plan raises Ambio over the following weeks. */
export interface BackDef { who: string; weeks: number; ambioPerWeek: number }

export interface OptionDef extends Outcome {
  label: string;
  style: 'bold' | 'safe';  // bold: raises Ambio, can fail
  cost?: number;           // Orbs paid up front; lost if a bold option fails
  effects: Delta;
  risk?: number;           // chance a bold option fails; default is rules.boldFailChance
  back?: BackDef;
  requires?: Condition;    // option is only offered when this holds (unlocked by a turning point, for example)
  newsDelay?: number;      // weeks until this option's `news` story surfaces (default 1): choices can make headlines later
}

export interface EventDef {
  id: string;
  from: string;          // who brings it
  title: string;
  text?: string;
  options: OptionDef[];
  requires?: Condition;  // event only appears when this holds (symptoms of the world state)
  once?: boolean;        // never returns after it has been answered
  weight?: number;       // draw weight, default 1
  writer?: string;       // the named Feurian who writes about it in the paper
  letter?: string;       // their letter
}

export interface TaskDef {
  id: string;
  title: string;
  text?: string;
  deadline: number;      // checked when this week ends
  needs: Delta;          // minimum meter values
  requires?: Condition;  // world state that triggers this task; absent = active from week 1
  happens: Outcome;
  passes: Outcome;
}

export interface TurningPointDef {
  id: string;
  title: string;
  text?: string;
  week: number;
  minAmbio: number;
  pursued: Outcome;
  missed: Outcome;
}

export interface EndingDef {
  news?: NewsDef;        // the final edition's lead story
  id: string;
  title: string;
  text?: string;
  win: boolean;
  when?: Condition;      // endings are checked in order; the last one needs no condition
}

export interface Rules {
  weeks: number;
  start: Params;
  eventsPerWeek: number;      // new events the Feurians bring each week
  eventCooldown: number;      // weeks before an answered event may return
  openCostGrowth: number;     // each week an event stays open, its costs grow by this share (0.25 = +25%)
  openPeoplePenalty: number;  // People lost per open event, per week
  openAmbioPenalty: number;   // Ambio lost per open event, per week
  inovtaDriftBase: number;    // Inovta lost in week 1
  inovtaDriftGrowth: number;  // extra Inovta lost per later week
  boldAmbioGain: number;      // Ambio gained when a bold option succeeds
  boldFailChance: number;     // default chance that a bold option fails
  boldFailAmbioLoss: number;  // Ambio lost when a bold option fails
  inovtaGainBase: number;     // Inovta gains are multiplied by (base + perAmbio * Ambio)
  inovtaGainPerAmbio: number;
  inovtaAmbioPivot: number;   // each week Ambio changes by (Inovta - pivot) * rate
  inovtaAmbioRate: number;
  thrivingFrom: number;       // Future score from which Feuria is thriving
  holdingFrom: number;        // ...and from which it is holding; below that it is fading
  forecastWeeks: number;      // the forecast uses the average change over this many past weeks
}

/** Plain-language notes on a meter, for the UI: what it is and what moves it. */
export interface MeterInfo { what: string; up: string; down: string }

/** The newspaper: its name and the template stories that are not tied to one task or turning point. */
export interface PaperDef {
  name: string;
  motto: string;
  opening: NewsDef;      // week 1
  quiet: NewsDef;        // a week without news
  boldWon: NewsDef;      // a bold choice that worked; may use {option} and {subject}
  boldFailed: NewsDef;   // a bold choice that failed
  beyond: { empire: string; lines: string[] }[];  // "News from beyond the borders", one line per size of the weekly drift
}

/** One Inovta Desk explainer: the in-world article, and what it stands for in our world. See desk.ts. */
export interface DeskTopic {
  id: string;
  week: number;                  // the edition it runs in
  title: string;
  article: string;               // in-world, Feurian names only
  decoder: { term: string; meaning: string };  // the decoder line its card unlocks
  world: {
    mapping: string;             // fiction = reality, one line
    status: 'now' | 'scenario';  // happening today, or expected by the scenario
    proposal?: boolean;          // a proposal from the scenario
    scenario?: string;           // for scenario topics: what the scenario says
    query?: string;              // for 'now' topics: the news search
    mustMention?: string[][];    // every group needs one of its words in a search result
    fallback?: { summary: string; source: string; url: string; date: string };  // checked by hand
  };
}
export const DESK_WORDS = 90;
export const WORLD_WORDS = 40;

/** The opening text the player reads before week 1. */
export interface Briefing { title: string; paragraphs: string[]; accept: string }

export interface Content {
  rules: Rules;
  briefing?: Briefing;
  paper?: PaperDef;
  desk?: DeskTopic[];
  meterInfo?: Record<Param, MeterInfo>;
  events: EventDef[];
  tasks: TaskDef[];
  turningPoints: TurningPointDef[];
  endings: EndingDef[];
}

// ---------- state ----------

export interface OpenEvent { id: string; age: number } // age = weeks it has been left open
export interface Backing { who: string; weeksLeft: number; ambioPerWeek: number }

export type Zone = 'thriving' | 'holding' | 'fading';

/** The goal score, shown as "Feuria's Future". Pillars and Future are 0-100, rounded. */
export interface Score { flourish: number; selfReliance: number; harmony: number; future: number; zone: Zone }

/** Where the game is heading if the recent trend continues: the projected final meters and the ending they point to. */
export interface Forecast { ending: string; params: Params; future: number; zone: Zone }

/** Something newsworthy, waiting for the edition of week `due`. */
export interface Story {
  due: number; made: number;
  kind: 'task' | 'turning-point' | 'consequence' | 'bold';
  id: string; outcome: string; subject: string; option?: string;
  delta?: Delta; flags?: string[]; weight: number; news?: NewsDef;
}

/**
 * One edition of the newspaper: facts only, taken from what changed since last week.
 * `template` texts are the fallback wording from the data file; a writer (Gemini) may reword the lead story.
 */
export interface Edition {
  number: number;
  week: number;
  final: boolean;                       // the edition after the last week
  lead: {
    kind: Story['kind'] | 'opening' | 'quiet' | 'ending';
    id?: string; outcome?: string; subject?: string; option?: string;
    madeWeek?: number;                  // when the choice behind the story was made
    delta?: Delta; flags?: string[];
    image: string;                      // one thing to draw
    template: { headline: string; article: string };
  };
  alsoHappened: { kind: Story['kind']; subject: string; outcome: string; option?: string }[];
  flagsSet: string[];
  flagsCleared: string[];
  beyond: { empire: string; drift: number; template: string };
  council: { kind: 'task' | 'turning-point'; id: string; title: string; week: number; weeksLeft: number; needs: { param: Param; min: number; now: number; met: boolean }[] }[];
  letters: { event: string; writer: string; title: string; body: string; weeksOpen: number }[];
  exchange: { param: Param; from: number; to: number; change: number }[];
  seers: { future: number; zone: Zone; flourish: number; selfReliance: number; harmony: number; forecast: string; forecastFuture: number; forecastZone: Zone };
  desk?: { id: string; title: string; article: string };  // this week's Inovta Desk explainer
}

/** One line of the Feuria decoder. `revealed` is true once its card was flipped, or at the Reckoning. */
export interface DecoderLine { topic: string; week: number; term: string; meaning: string; unlocked: boolean; revealed: boolean }

export interface LogEntry {
  week: number;
  kind: 'event' | 'choice' | 'fail' | 'open' | 'backing' | 'loop' | 'drift' | 'task' | 'new-task' | 'turning-point' | 'ending';
  id?: string;
  text: string;
  delta?: Delta;
}

export interface GameState {
  seed: number;
  rng: number;
  week: number;
  over: boolean;
  ending: string | null;
  params: Params;
  flags: string[];
  open: OpenEvent[];
  backings: Backing[];                // characters whose plans are still raising Ambio
  lastSeen: Record<string, number>;   // week an event was last answered
  answered: string[];                 // every event answered at least once
  activeTasks: string[];              // triggered main tasks, in order of appearance
  tasks: Record<string, 'happened' | 'passed'>;
  turningPoints: Record<string, 'pursued' | 'missed'>;
  zeroHits: Param[];                  // meters that hit 0 at any time
  history: Params[];                  // meters at the start of each week (history[0] = week 1)
  score: Score;                       // kept up to date after every step
  forecast: Forecast;                 // kept up to date after every step
  edition: Edition;                   // this week's newspaper, made when the week begins
  stories: Story[];                   // news still to come
  prevFlags: string[];                // world state when the last edition was made
  decoded: string[];                  // Inovta Desk topics whose "In our world" card was flipped
  log: LogEntry[];
}

export type Action =
  | { type: 'choose'; event: string; option: number }  // option = index in the event's options
  | { type: 'endWeek' }                                // events not answered stay open
  | { type: 'flip'; topic: string };                   // turn over an Inovta Desk card: unlocks its decoder line

// ---------- the rules, each in one place ----------

/**
 * The goal score ("Feuria's Future"). Three pillars: Flourish = average of Roots, People and Orbs; Self-reliance =
 * average of Independence and Inovta; Harmony = Unity. Future is their geometric mean, so one weak pillar drags it
 * down hard. Ambio is not part of the score.
 */
export function scoreOf(params: Params, rules: Pick<Rules, 'thrivingFrom' | 'holdingFrom'>): Score {
  const flourish = (params.roots + params.people + params.orbs) / 3;
  const selfReliance = (params.independence + params.inovta) / 2;
  const harmony = params.unity;
  const future = Math.round(Math.cbrt(flourish * selfReliance * harmony));
  const zone: Zone = future >= rules.thrivingFrom ? 'thriving' : future >= rules.holdingFrom ? 'holding' : 'fading';
  return { flourish: Math.round(flourish), selfReliance: Math.round(selfReliance), harmony: Math.round(harmony), future, zone };
}

/** Cuts a text to at most `max` words. */
export function clipWords(text: string, max: number): string {
  const words = text.trim().split(/\s+/);
  return words.length <= max ? words.join(' ') : words.slice(0, max).join(' ').replace(/[,;:]$/, '') + '…';
}
export const HEADLINE_WORDS = 8;
export const ARTICLE_WORDS = 50;

/** The world doesn't wait: Inovta lost when `week` ends. Grows every week. */
export function inovtaDrift(week: number, rules: Pick<Rules, 'inovtaDriftBase' | 'inovtaDriftGrowth'>): number {
  return Math.round(rules.inovtaDriftBase + rules.inovtaDriftGrowth * (week - 1));
}

/** Inovta grows faster when Ambio is high: the multiplier on every Inovta gain from an option. */
export function inovtaGainFactor(ambio: number, rules: Pick<Rules, 'inovtaGainBase' | 'inovtaGainPerAmbio'>): number {
  return rules.inovtaGainBase + rules.inovtaGainPerAmbio * ambio;
}

/** Inovta feeds Ambio back: the weekly change in Ambio from the current Inovta level. */
export function inovtaFeedback(inovta: number, rules: Pick<Rules, 'inovtaAmbioPivot' | 'inovtaAmbioRate'>): number {
  return Math.round((inovta - rules.inovtaAmbioPivot) * rules.inovtaAmbioRate) || 0;
}

/** Orbs an option costs after the event was left open for `age` weeks. */
export function costAtAge(cost: number, age: number, costGrowth: number): number {
  return Math.round(cost * (1 + costGrowth * age));
}

/** An option's effects after the event was left open for `age` weeks: gains stay, losses grow. */
export function effectsAtAge(effects: Delta, age: number, costGrowth: number): Delta {
  const out: Delta = {};
  for (const p of PARAMS) {
    const v = effects[p];
    if (v === undefined) continue;
    out[p] = v < 0 ? -Math.round(-v * (1 + costGrowth * age)) : v;
  }
  return out;
}

export interface Terms { cost: number; effects: Delta; failChance: number }

/** What an option really does right now: age of the event, the Ambio multiplier on Inovta, the bold bonus and risk. */
export function optionTerms(option: OptionDef, age: number, ambio: number, rules: Rules): Terms {
  const effects = effectsAtAge(option.effects, age, rules.openCostGrowth);
  if ((effects.inovta ?? 0) > 0) effects.inovta = Math.max(1, Math.round((effects.inovta as number) * inovtaGainFactor(ambio, rules)));
  const bold = option.style === 'bold';
  if (bold) effects.ambio = (effects.ambio ?? 0) + rules.boldAmbioGain;
  return {
    cost: costAtAge(option.cost ?? 0, age, rules.openCostGrowth),
    effects,
    failChance: bold ? option.risk ?? rules.boldFailChance : 0,
  };
}

export function needsMet(needs: Delta, params: Params): boolean {
  return PARAMS.every((p) => needs[p] === undefined || params[p] >= (needs[p] as number));
}

export function meets(c: Condition | undefined, s: Pick<GameState, 'flags' | 'params'>): boolean {
  if (!c) return true;
  const has = (f: string) => s.flags.includes(f);
  if (c.flags && !c.flags.every(has)) return false;
  if (c.notFlags && c.notFlags.some(has)) return false;
  if (c.anyFlags && !c.anyFlags.some(has)) return false;
  if (c.min && !needsMet(c.min, s.params)) return false;
  if (c.max && !PARAMS.every((p) => c.max![p] === undefined || s.params[p] <= (c.max![p] as number))) return false;
  if (c.count) {
    const n = c.count.flags.filter(has).length;
    if (n < c.count.min) return false;
    if (c.count.notFewerThan && n < c.count.notFewerThan.filter(has).length) return false;
  }
  return true;
}

// ---------- seeded random (mulberry32), state kept in GameState ----------

export function nextRandom(state: number): [value: number, next: number] {
  const a = (state + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return [((t ^ (t >>> 14)) >>> 0) / 4294967296, a];
}

// ---------- content checks ----------

export function validateContent(c: Content): string[] {
  const errors: string[] = [];
  const ids = new Set<string>();
  const unique = (kind: string, id: string) => { if (ids.has(kind + id)) errors.push(`duplicate ${kind} id ${id}`); ids.add(kind + id); };
  const checkDelta = (where: string, d: Delta | undefined) => {
    for (const k of Object.keys(d ?? {})) if (!(PARAMS as readonly string[]).includes(k)) errors.push(`${where}: unknown meter ${k}`);
  };
  for (const e of c.events) {
    unique('event', e.id);
    const base = e.options.filter((o) => !o.requires);
    if (base.length < 2 || base.length > 3) errors.push(`event ${e.id}: needs 2-3 options that are always offered, has ${base.length}`);
    if (!base.some((o) => o.style === 'bold') || !base.some((o) => o.style === 'safe')) errors.push(`event ${e.id}: needs at least one bold and one safe option`);
    e.options.forEach((o, i) => {
      const where = `event ${e.id} option ${i + 1}`;
      checkDelta(where, o.effects);
      if (o.style !== 'bold' && o.style !== 'safe') errors.push(`${where}: must be tagged bold or safe`);
      if (o.risk !== undefined && o.style !== 'bold') errors.push(`${where}: only bold options can fail`);
      if ((o.cost ?? 0) < 0) errors.push(`${where}: cost cannot be negative`);
      if ((o.effects.inovta ?? 0) > 0 && !o.cost) errors.push(`${where}: Inovta costs Orbs to grow, so it needs a cost`);
      // Written effects stay at 3 meters at most; the Orb cost and the Ambio of a bold or backing option come on top.
      const moved = new Set(Object.keys(o.effects).filter((k) => o.effects[k as Param] !== 0));
      if (moved.size > 3) errors.push(`${where}: lists ${moved.size} effects, at most 3`);
      if (o.cost) moved.add('orbs');
      if (o.back || o.style === 'bold') moved.add('ambio');
      if (moved.size < 2) errors.push(`${where}: moves ${moved.size} meters, should be at least 2`);
    });
  }
  for (const t of c.tasks) {
    unique('task', t.id);
    checkDelta(`task ${t.id}`, t.needs); checkDelta(`task ${t.id}`, t.happens.effects); checkDelta(`task ${t.id}`, t.passes.effects);
    if (t.deadline < 1 || t.deadline > c.rules.weeks) errors.push(`task ${t.id}: deadline outside the game`);
  }
  for (const t of c.turningPoints) {
    unique('turning point', t.id);
    if (t.week < 1 || t.week > c.rules.weeks) errors.push(`turning point ${t.id}: week outside the game`);
  }
  for (const e of c.endings) unique('ending', e.id);
  const words = (t: string) => t.trim().split(/\s+/).length;
  const checkNews = (where: string, n: NewsDef | undefined) => {
    if (!n) return;
    if (words(n.headline) > HEADLINE_WORDS) errors.push(`${where}: headline has ${words(n.headline)} words, at most ${HEADLINE_WORDS}`);
    if (words(n.article) > ARTICLE_WORDS) errors.push(`${where}: article has ${words(n.article)} words, at most ${ARTICLE_WORDS}`);
    if (!n.image.trim()) errors.push(`${where}: the story needs one thing to draw`);
  };
  for (const e of c.events) e.options.forEach((o, i) => checkNews(`event ${e.id} option ${i + 1}`, o.news));
  for (const t of c.tasks) { checkNews(`task ${t.id} happens`, t.happens.news); checkNews(`task ${t.id} passes`, t.passes.news); }
  for (const t of c.turningPoints) { checkNews(`turning point ${t.id} pursued`, t.pursued.news); checkNews(`turning point ${t.id} missed`, t.missed.news); }
  for (const e of c.endings) checkNews(`ending ${e.id}`, e.news);
  if (c.paper) for (const k of ['opening', 'quiet', 'boldWon', 'boldFailed'] as const) checkNews(`paper ${k}`, c.paper[k]);
  for (const t of c.desk ?? []) {
    unique('desk topic', t.id);
    unique('desk week', String(t.week));
    if (words(t.article) > DESK_WORDS) errors.push(`desk ${t.id}: article has ${words(t.article)} words, at most ${DESK_WORDS}`);
    if (t.world.status === 'now') {
      if (!t.world.query || !t.world.fallback) errors.push(`desk ${t.id}: a 'now' topic needs a search query and a checked fallback card`);
      else if (words(t.world.fallback.summary) > WORLD_WORDS) errors.push(`desk ${t.id}: fallback summary has ${words(t.world.fallback.summary)} words, at most ${WORLD_WORDS}`);
      else if (!/^https:\/\//.test(t.world.fallback.url)) errors.push(`desk ${t.id}: the fallback needs a link`);
    } else if (!t.world.scenario) errors.push(`desk ${t.id}: a scenario topic needs its scenario line`);
  }
  if (!c.endings.length || c.endings[c.endings.length - 1].when) errors.push('the last ending must have no condition');
  return errors;
}

// ---------- the game ----------

export interface OfferedOption extends Terms { index: number; option: OptionDef; affordable: boolean }
export type Game = ReturnType<typeof createGame>;

const copy = (s: GameState): GameState => ({
  ...s,
  params: { ...s.params }, flags: [...s.flags], open: s.open.map((o) => ({ ...o })), backings: s.backings.map((b) => ({ ...b })),
  lastSeen: { ...s.lastSeen }, answered: [...s.answered], activeTasks: [...s.activeTasks],
  tasks: { ...s.tasks }, turningPoints: { ...s.turningPoints }, zeroHits: [...s.zeroHits], history: [...s.history], log: [...s.log],
  stories: [...s.stories], prevFlags: [...s.prevFlags], decoded: [...s.decoded],
});

export function createGame(content: Content) {
  const problems = validateContent(content);
  if (problems.length) throw new Error('Invalid content:\n' + problems.join('\n'));
  const { rules } = content;
  const eventById = new Map(content.events.map((e) => [e.id, e]));

  const getEvent = (id: string): EventDef => {
    const e = eventById.get(id);
    if (!e) throw new Error(`unknown event ${id}`);
    return e;
  };

  function applyDelta(s: GameState, delta: Delta | undefined) {
    if (!delta) return;
    for (const p of PARAMS) {
      const d = delta[p];
      if (!d) continue;
      s.params[p] = Math.max(0, Math.min(100, s.params[p] + d));
      if (s.params[p] === 0 && !s.zeroHits.includes(p)) s.zeroHits.push(p);
    }
  }

  function applyOutcome(s: GameState, o: Outcome) {
    applyDelta(s, o.effects);
    for (const f of o.setFlags ?? []) if (!s.flags.includes(f)) s.flags.push(f);
    if (o.clearFlags) s.flags = s.flags.filter((f) => !o.clearFlags!.includes(f));
  }

  /** Options currently offered for an open event, with what each really costs and does right now. */
  function offeredOptions(s: GameState, eventId: string): OfferedOption[] {
    const open = s.open.find((o) => o.id === eventId);
    if (!open) throw new Error(`event ${eventId} is not open`);
    return getEvent(eventId).options
      .map((option, index) => {
        const terms = optionTerms(option, open.age, s.params.ambio, rules);
        return { index, option, ...terms, affordable: s.params.orbs >= terms.cost };
      })
      .filter((o) => meets(o.option.requires, s));
  }

  /** Start of a week: the world state triggers main tasks, and Feurians bring new events. */
  function beginWeek(s: GameState) {
    s.history.push({ ...s.params });
    for (const t of content.tasks) {
      if (s.activeTasks.includes(t.id) || t.deadline < s.week || !meets(t.requires, s)) continue;
      s.activeTasks.push(t.id);
      s.log.push({ week: s.week, kind: 'new-task', id: t.id, text: `New main task: ${t.title} (deadline week ${t.deadline})` });
    }
    const pool = content.events.filter((e) =>
      !s.open.some((o) => o.id === e.id) &&
      !(e.once && s.answered.includes(e.id)) &&
      (s.lastSeen[e.id] === undefined || s.week - s.lastSeen[e.id] > rules.eventCooldown) &&
      meets(e.requires, s));
    for (let n = 0; n < rules.eventsPerWeek && pool.length; n++) {
      const total = pool.reduce((a, e) => a + (e.weight ?? 1), 0);
      const [r, next] = nextRandom(s.rng);
      s.rng = next;
      let pick = r * total, i = 0;
      while (i < pool.length - 1 && (pick -= pool[i].weight ?? 1) >= 0) i++;
      const [e] = pool.splice(i, 1);
      s.open.push({ id: e.id, age: 0 });
      s.log.push({ week: s.week, kind: 'event', id: e.id, text: `${e.from}: ${e.title}` });
    }
    refresh(s);
    s.edition = makeEdition(s);
  }

  const NO_NEWS: NewsDef = { headline: 'No news this week', article: 'Nothing of note was reported.', image: 'a rolled newspaper' };

  /** This week's newspaper, as facts. Called when a week begins, and once more after the last week. */
  function makeEdition(s: GameState): Edition {
    const final = s.over;
    const week = final ? rules.weeks + 1 : s.week;
    const paper = content.paper;
    // Lead: the biggest consequence that is due now. Turning points outrank main tasks, which outrank
    // consequences of earlier choices, which outrank last week's bold results.
    const due = s.stories.filter((x) => x.due === week).sort((a, b) => b.weight - a.weight);
    s.stories = s.stories.filter((x) => x.due > week);
    const top = due[0];
    const fill = (text: string, st?: Story) => text.replaceAll('{option}', st?.option ?? '').replaceAll('{subject}', st?.subject ?? '');
    const template = (n: NewsDef, st?: Story) => ({ headline: clipWords(fill(n.headline, st), HEADLINE_WORDS), article: clipWords(fill(n.article, st), ARTICLE_WORDS) });
    let lead: Edition['lead'];
    if (final) {
      const e = content.endings.find((x) => x.id === s.ending)!;
      const n = e.news ?? { headline: e.title, article: e.text ?? e.title, image: NO_NEWS.image };
      lead = { kind: 'ending', id: e.id, outcome: e.win ? 'won' : 'lost', subject: e.title, image: n.image, template: template(n) };
    } else if (top) {
      const n = top.news ?? (top.kind === 'bold' ? (top.outcome === 'failed' ? paper?.boldFailed : paper?.boldWon) : undefined)
        ?? { headline: `${top.subject}: ${top.outcome}`, article: `${top.subject}: ${top.outcome}.`, image: NO_NEWS.image };
      lead = { kind: top.kind, id: top.id, outcome: top.outcome, subject: top.subject, option: top.option, madeWeek: top.made, delta: top.delta, flags: top.flags, image: n.image, template: template(n, top) };
    } else {
      const n = (week === 1 ? paper?.opening : paper?.quiet) ?? NO_NEWS;
      lead = { kind: week === 1 ? 'opening' : 'quiet', image: n.image, template: template(n) };
    }
    // News from beyond the borders: the empires take turns; the line is picked by the size of last week's drift.
    const drift = inovtaDrift(Math.max(1, week - 1), rules);
    const empires = paper?.beyond ?? [];
    const emp = empires.length ? empires[week % empires.length] : { empire: 'The empires', lines: ['pull further ahead.'] };
    const beyond = { empire: emp.empire, drift, template: emp.lines[Math.min(emp.lines.length, Math.max(1, drift)) - 1] };
    // Council notes
    const council: Edition['council'] = final ? [] : [
      ...upcomingTasks(s).map((t) => ({ kind: 'task' as const, id: t.id, title: t.title, week: t.deadline, needs: t.needs as Delta })),
      ...upcomingTurningPoints(s).map((t) => ({ kind: 'turning-point' as const, id: t.id, title: t.title, week: t.week, needs: { ambio: t.minAmbio } as Delta })),
    ].sort((a, b) => a.week - b.week).map((c) => ({
      kind: c.kind, id: c.id, title: c.title, week: c.week, weeksLeft: c.week - s.week,
      needs: PARAMS.filter((p) => c.needs[p] !== undefined).map((p) => ({ param: p, min: c.needs[p] as number, now: s.params[p], met: s.params[p] >= (c.needs[p] as number) })),
    }));
    // Letters from Feurians: this week's small events
    const letters = s.open.map((o) => {
      const e = getEvent(o.id);
      return { event: e.id, writer: e.writer ?? e.from, title: e.title, body: e.letter ?? e.text ?? e.title, weeksOpen: o.age };
    });
    // The Exchange: every meter that moved since the last edition
    const before = final ? s.history[s.history.length - 1] : s.history[s.history.length - 2];
    const exchange = !before ? [] : PARAMS
      .map((p) => ({ param: p, from: before[p], to: s.params[p], change: s.params[p] - before[p] }))
      .filter((x) => x.change !== 0);
    const topic = final ? undefined : content.desk?.find((t) => t.week === week);
    const edition: Edition = {
      desk: topic && { id: topic.id, title: topic.title, article: topic.article },
      number: week, week, final, lead,
      // other things that happened, one line per subject (a bold result and its own consequence are one story)
      alsoHappened: due.slice(1).filter((x, i, rest) => x.id !== top.id && rest.findIndex((y) => y.id === x.id) === i)
        .map((x) => ({ kind: x.kind, subject: x.subject, outcome: x.outcome, option: x.option })),
      flagsSet: s.flags.filter((f) => !s.prevFlags.includes(f)),
      flagsCleared: s.prevFlags.filter((f) => !s.flags.includes(f)),
      beyond, council, letters, exchange,
      seers: {
        future: s.score.future, zone: s.score.zone, flourish: s.score.flourish, selfReliance: s.score.selfReliance, harmony: s.score.harmony,
        forecast: s.forecast.ending, forecastFuture: s.forecast.future, forecastZone: s.forecast.zone,
      },
    };
    s.prevFlags = [...s.flags];
    return JSON.parse(JSON.stringify(edition)) as Edition; // plain data: no undefined fields
  }

  const upcomingTasks = (s: GameState) => content.tasks.filter((t) => s.activeTasks.includes(t.id) && !s.tasks[t.id]).sort((a, b) => a.deadline - b.deadline);
  const upcomingTurningPoints = (s: GameState) => content.turningPoints.filter((t) => !s.turningPoints[t.id]).sort((a, b) => a.week - b.week);

  const clampAll = (p: Params): Params => {
    const out = { ...p };
    for (const k of PARAMS) out[k] = Math.max(0, Math.min(100, Math.round(out[k])));
    return out;
  };

  /**
   * Forecast: project every meter to the end of the final week from its average weekly change over the last
   * `forecastWeeks` weeks, run the ending rules on that state and return the ending it points to.
   * Inovta: past drift is taken out of its trend, and the known drift of every remaining week is subtracted,
   * because the drift grows. Main tasks and turning points still ahead are decided on the projected meters
   * at their week (as the engine does: before that week's drift and open-event losses), so their flags and
   * effects are part of the projected world state.
   */
  function forecast(s: GameState): Forecast {
    if (s.over) return { ending: s.ending as string, params: { ...s.params }, future: scoreOf(s.params, rules).future, zone: scoreOf(s.params, rules).zone };
    const w = s.week;
    const k = Math.min(rules.forecastWeeks, w - 1);
    const trend = {} as Params;
    for (const p of PARAMS) trend[p] = k ? (s.history[w - 1][p] - s.history[w - 1 - k][p]) / k : 0;
    for (let j = w - k; j < w; j++) trend.inovta += inovtaDrift(j, rules) / k;
    let driftAhead = 0;
    const bonus = {} as Params;
    for (const p of PARAMS) bonus[p] = 0;
    /** Projected meters at the end of week t. Call with rising t. */
    let driftedTo = w - 1;
    const at = (t: number): Params => {
      for (; driftedTo < t; driftedTo++) driftAhead += inovtaDrift(driftedTo + 1, rules);
      const out = {} as Params;
      for (const p of PARAMS) out[p] = s.params[p] + trend[p] * (t - w + 1) + bonus[p];
      out.inovta -= driftAhead;
      return clampAll(out);
    };
    const world = { flags: [...s.flags], params: s.params };
    const apply = (o: Outcome) => {
      for (const p of PARAMS) bonus[p] += o.effects?.[p] ?? 0;
      for (const f of o.setFlags ?? []) if (!world.flags.includes(f)) world.flags.push(f);
      if (o.clearFlags) world.flags = world.flags.filter((f) => !o.clearFlags!.includes(f));
    };
    for (let t = w; t <= rules.weeks; t++) {
      for (const task of content.tasks) {
        if (task.deadline !== t || s.tasks[task.id]) continue;
        if (!s.activeTasks.includes(task.id) && !meets(task.requires, world)) continue;
        apply(needsMet(task.needs, at(t - 1)) ? task.happens : task.passes);
      }
      for (const tp of content.turningPoints) {
        if (tp.week !== t || s.turningPoints[tp.id]) continue;
        apply(at(t - 1).ambio >= tp.minAmbio ? tp.pursued : tp.missed);
      }
    }
    const params = at(rules.weeks);
    const e = content.endings.find((x) => meets(x.when, { flags: world.flags, params })) ?? content.endings[content.endings.length - 1];
    const sc = scoreOf(params, rules);
    return { ending: e.id, params, future: sc.future, zone: sc.zone };
  }

  function refresh(s: GameState) {
    s.score = scoreOf(s.params, rules);
    s.forecast = forecast(s);
  }

  function newGame(seed: number): GameState {
    const s: GameState = {
      seed, rng: seed | 0, week: 1, over: false, ending: null,
      params: { ...rules.start }, flags: [], open: [], backings: [], lastSeen: {}, answered: [],
      activeTasks: [], tasks: {}, turningPoints: {}, zeroHits: [], history: [], log: [],
      stories: [], prevFlags: [], decoded: [], edition: undefined as unknown as Edition, // set by beginWeek below
      score: scoreOf(rules.start, rules),
      forecast: { ending: '', params: { ...rules.start }, future: 0, zone: 'fading' },
    };
    beginWeek(s);
    refresh(s);
    return s;
  }

  function choose(s: GameState, eventId: string, optionIndex: number) {
    const o = offeredOptions(s, eventId).find((x) => x.index === optionIndex);
    if (!o) throw new Error(`option ${optionIndex} is not offered for event ${eventId}`);
    if (!o.affordable) throw new Error(`not enough Orbs for option ${optionIndex} of event ${eventId}`);
    const e = getEvent(eventId);
    applyDelta(s, { orbs: -o.cost });
    let failed = false;
    if (o.failChance > 0) {
      const [r, next] = nextRandom(s.rng);
      s.rng = next;
      failed = r < o.failChance;
    }
    if (failed) {
      // A bold option that fails: the Orbs are gone and Ambio drops a little. Nothing else happens.
      applyDelta(s, { ambio: -rules.boldFailAmbioLoss });
      s.log.push({ week: s.week, kind: 'fail', id: e.id, text: `${e.title} -> ${o.option.label}: FAILED`, delta: { orbs: -o.cost, ambio: -rules.boldFailAmbioLoss } });
      s.stories.push({ due: s.week + 1, made: s.week, kind: 'bold', id: e.id, outcome: 'failed', subject: e.title, option: o.option.label, delta: { orbs: -o.cost, ambio: -rules.boldFailAmbioLoss }, weight: 2.5 });
    } else {
      applyOutcome(s, { ...o.option, effects: o.effects });
      if (o.option.back) s.backings.push({ who: o.option.back.who, weeksLeft: o.option.back.weeks, ambioPerWeek: o.option.back.ambioPerWeek });
      const delta = { ...o.effects, orbs: (o.effects.orbs ?? 0) - o.cost };
      s.log.push({ week: s.week, kind: 'choice', id: e.id, text: `${e.title} -> ${o.option.label}`, delta });
      const story = { made: s.week, id: e.id, subject: e.title, option: o.option.label, delta, flags: o.option.setFlags };
      const size = PARAMS.reduce((a, p) => a + Math.abs(delta[p] ?? 0), 0);
      if (o.option.style === 'bold') s.stories.push({ ...story, due: s.week + 1, kind: 'bold', outcome: 'succeeded', weight: 2 + Math.min(0.4, size / 100) });
      // A choice with a story of its own makes the paper later: consequences take time to show.
      if (o.option.news) s.stories.push({ ...story, due: s.week + (o.option.newsDelay ?? 1), kind: 'consequence', outcome: 'felt', weight: 3, news: o.option.news });
    }
    s.open = s.open.filter((x) => x.id !== e.id);
    s.lastSeen[e.id] = s.week;
    if (!s.answered.includes(e.id)) s.answered.push(e.id);
  }

  function endWeek(s: GameState) {
    const week = s.week;
    // 1. Deadlines: requirements met -> the main task happens; not met -> it passes.
    for (const t of content.tasks) {
      if (t.deadline !== week || !s.activeTasks.includes(t.id) || s.tasks[t.id]) continue;
      const ok = needsMet(t.needs, s.params);
      const o = ok ? t.happens : t.passes;
      s.tasks[t.id] = ok ? 'happened' : 'passed';
      applyOutcome(s, o);
      s.log.push({ week, kind: 'task', id: t.id, text: `${t.title}: ${ok ? 'HAPPENED' : 'PASSED'}. ${o.text ?? ''}`.trim(), delta: o.effects });
      s.stories.push({ due: week + 1, made: week, kind: 'task', id: t.id, outcome: ok ? 'happened' : 'passed', subject: t.title, delta: o.effects, flags: o.setFlags, weight: 4, news: o.news });
    }
    // 2. Turning points: gated by Ambio. Missed = lost for good.
    for (const t of content.turningPoints) {
      if (t.week !== week || s.turningPoints[t.id]) continue;
      const ok = s.params.ambio >= t.minAmbio;
      const o = ok ? t.pursued : t.missed;
      s.turningPoints[t.id] = ok ? 'pursued' : 'missed';
      applyOutcome(s, o);
      s.log.push({ week, kind: 'turning-point', id: t.id, text: `${t.title}: ${ok ? 'PURSUED' : 'MISSED'} (Ambio ${s.params.ambio}, needed ${t.minAmbio}). ${o.text ?? ''}`.trim(), delta: o.effects });
      s.stories.push({ due: week + 1, made: week, kind: 'turning-point', id: t.id, outcome: ok ? 'pursued' : 'missed', subject: t.title, delta: o.effects, flags: o.setFlags, weight: 5, news: o.news });
    }
    // 3. Open events return next week, cost more, and wear People and Ambio down.
    if (s.open.length) {
      for (const o of s.open) o.age += 1;
      const delta = { people: -rules.openPeoplePenalty * s.open.length, ambio: -rules.openAmbioPenalty * s.open.length };
      applyDelta(s, delta);
      s.log.push({ week, kind: 'open', text: `${s.open.length} event${s.open.length > 1 ? 's' : ''} left open`, delta });
    }
    // 4. Backed characters carry their bold plans forward.
    for (const b of s.backings) {
      applyDelta(s, { ambio: b.ambioPerWeek });
      b.weeksLeft -= 1;
      s.log.push({ week, kind: 'backing', text: `${b.who}'s plan inspires Feuria`, delta: { ambio: b.ambioPerWeek } });
    }
    s.backings = s.backings.filter((b) => b.weeksLeft > 0);
    // 5. Inovta feeds Ambio back.
    const loop = inovtaFeedback(s.params.inovta, rules);
    if (loop) {
      applyDelta(s, { ambio: loop });
      s.log.push({ week, kind: 'loop', text: loop > 0 ? 'Inovta lifts ambition' : 'Lagging Inovta saps ambition', delta: { ambio: loop } });
    }
    // 6. The world doesn't wait.
    const drift = inovtaDrift(week, rules);
    if (drift > 0) {
      applyDelta(s, { inovta: -drift });
      s.log.push({ week, kind: 'drift', text: 'Ameron and Qinara pull ahead', delta: { inovta: -drift } });
    }
    // 7. Next week, or the ending.
    if (week >= rules.weeks) {
      const e = content.endings.find((x) => meets(x.when, s)) ?? content.endings[content.endings.length - 1];
      s.over = true;
      s.ending = e.id;
      s.open = [];
      s.log.push({ week, kind: 'ending', id: e.id, text: `${e.title}. ${e.text ?? ''}`.trim() });
      refresh(s);
      s.edition = makeEdition(s);
    } else {
      s.week = week + 1;
      beginWeek(s);
    }
  }

  /** The one way the game moves. Never changes the state it is given. */
  function step(state: GameState, action: Action): GameState {
    const s = copy(state);
    if (action.type === 'flip') {
      // Turning over an "In our world" card. It changes nothing in the world; it unlocks a decoder line.
      const topic = content.desk?.find((t) => t.id === action.topic);
      if (!topic) throw new Error(`unknown desk topic ${action.topic}`);
      if (topic.week > s.week && !s.over) throw new Error(`desk topic ${action.topic} has not been printed yet`);
      if (!s.decoded.includes(topic.id)) s.decoded.push(topic.id);
      return s;
    }
    if (state.over) throw new Error('the game is over');
    if (action.type === 'endWeek') endWeek(s);
    else choose(s, action.event, action.option);
    refresh(s);
    return s;
  }

  return {
    content,
    rules,
    newGame,
    step,
    offeredOptions,
    getEvent,
    /** Main tasks that are triggered and not yet decided, soonest first. */
    upcomingTasks,
    upcomingTurningPoints,
    ending: (s: GameState) => content.endings.find((e) => e.id === s.ending) ?? null,
    endingById: (id: string) => content.endings.find((e) => e.id === id) ?? null,
    /** The Feuria decoder: one line per Inovta Desk topic. Everything is revealed at the Reckoning. */
    decoder: (s: GameState): DecoderLine[] => [...(content.desk ?? [])].sort((a, b) => a.week - b.week).map((t) => ({
      topic: t.id, week: t.week, term: t.decoder.term, meaning: t.decoder.meaning,
      unlocked: s.decoded.includes(t.id), revealed: s.over || s.decoded.includes(t.id),
    })),
    deskTopic: (id: string) => content.desk?.find((t) => t.id === id) ?? null,
    forecast,
  };
}

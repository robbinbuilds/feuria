// The game page, laid out like a strategy game: a resource bar on top, the world view in the middle,
// the Feurians who are waiting on the right, and a command panel along the bottom.
// It reads the engine state and sends actions. It never changes a parameter itself.
// Pictures come from src/ui/public/art by name (see src/art/manifest.ts). Where one is missing, a plain box stands in.
import { defaultConfig } from '../config.ts';
import { briefing, yearContent } from '../content/index.ts';
import { about } from '../content/about.ts';
import { lore } from '../content/lore.ts';
import { wiseFarewell, wiseNotes } from '../content/wise.ts';
import { database } from '../content/database.ts';
import * as E from '../engine/index.ts';
import type { Action, AmbitionState, FinalType, GameEvent, GameState, Param, ResultLabel, TaskState, WorldParam } from '../engine/index.ts';
import { LABELS, REGIONS, mapPos, sizeOf } from '../art/manifest.ts';
import { rowsFor } from '../data/telemetry.ts';
import { STATE_SPOT } from '../art/scene.ts';
import { drawMap } from './mapview.ts';
import { names } from '../names.ts';
import { isMuted, music, narrator, sfx, toggleMuted } from './sound.ts';

const YEARS_PLAYABLE = 4;

const query = new URLSearchParams(location.search);
const seed = Number(query.get('seed') ?? Math.floor(Math.random() * 1e9));
const realClock = query.has('clock'); // the real-time clock is off unless asked for: conversations are the limit
const config = defaultConfig;
const P = names.params;

type Screen = 'briefing' | 'loading' | 'scene' | 'play' | 'yearDone' | 'ended';
const useSamples = query.has('samples'); // ?samples plays the hand-written years, without generating anything
let source = ''; // where the content of the current year came from, shown in the testing panel
interface Paper { headline: string; subhead: string; lead: string[]; years: string[]; voices: { who: string; quote: string }[]; beyond: string; editorial: string[]; notice: string }
let paper: Paper | null = null; // the last edition, once it is written
let paperNote = '';
// What is written down about this game for ClickHouse: a random id, and a counter for its rows. Nothing about the player.
let gameId = '';
let rowSeq = 0;
let endingShare = '';
let endingCompare = '';
// An answer in the player's own words: what is being typed, whether the clerk is reading it, and what the clerk said if it was refused.
let hasGenerator = true; // whether the server has a key for the text generator: without one, nothing that needs it is offered
let ownDraft = '';
let ownBusy = false;
let ownRefusal = '';
let ownFocus = false;
// Consequences written by the generator that could not be planted yet (the year had ended): tried again at the next step.
let plantQueue: { event: E.EventContent; after: number }[] = [];
// What happened in each year, in words: the last edition of the paper is written from it.
let chronicle: { year: number; troubles: string[]; decision: string; result: string }[] = [];
const chapter = (year: number) => chronicle.find((c) => c.year === year) ?? chronicle[chronicle.push({ year, troubles: [], decision: '', result: '' }) - 1];
let state: GameState = E.createGame(config, seed);
let screen: Screen = 'briefing';
let log: string[] = [];
let last: { title: string; lines: string[]; story?: string | null; twist?: 'lucky' | 'setback'; others?: string; roll?: { pct: number; blind: boolean } } | null = null; // story: what followed, in words (null while it is being written)
let storyCount = 0; // what the last action did
let before: GameState['params'] | null = null; // parameters before the last action, to show the change
let selected: { kind: 'task' | 'amb'; id: string } | null = null; // who the player is talking to
let overlay: 'decision' | 'stakes' | 'report' | 'paper' | 'lore' | 'about' | 'wise' | null = null;
// The Wise: after a season in which something happened, he rises from the bottom once the paper is put down.
let seasonNotable: { text: string; problemId?: string; param?: string }[] = [];
let wiseCard: { year: number; quarter: number; text: string; fact: string; source: string; level: number; ready: boolean; final: boolean; settle?: (g?: { text: string; fact: string; source: string }) => void } | null = null;
let wisePending = false;
let wiseOpenedAt = 0;
let loreKey = ''; // the land the player asked about // the scroll laid over the map
let reportImages: string[] = []; // pictures that belong to what just happened
// The paper that appears when a season ends: facts from the game, wording from a template until the generator answers.
interface Edition { id: string; no: number; year: number; quarter: number; headline: string; kicker: string; article: string[]; briefs: { headline: string; text: string }[]; voice: { who: string; quote: string }; beyond: string; notice: string; exchange: [Param, number, number][]; council: string[]; images: string[]; written: string; printing: boolean; picture?: string; drawn?: string; drawing?: boolean }
// What each decision of the year left standing on the map: drawn while the game is played.
let monuments: { year: number; svg: string; name: string }[] = [];
const MONUMENT_SPOT: [number, number][] = [[214, 42], [116, 70], [220, 146], [134, 60]]; // free ground, outside the six stages
const asImage = (svg: string) => `data:image/svg+xml,${encodeURIComponent(svg)}`;
let edition: Edition | null = null;
let seasonStart: GameState['params'] | null = null; // the parameters when the season began
let seasonFacts: { rank: number; headline: string; text: string; long?: string }[] = []; // long: the fuller telling, for the story log only // what happened this season, most important first by rank
let unread = false; // an edition the player has not opened yet
let freshEdition = false; // the paper was laid down by the end of a season, not picked up by the player
let yearTurns = false; // the year is over: the next one begins when the paper is put down
const plain = (html: string) => html.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
const firstSentence = (t: string) => (t.match(/^[^.!?]+/)?.[0] ?? t).trim();
let secondsLeft = 0;
let timeUp = false;

const SEASON = ['', 'Winter', 'Spring', 'Summer', 'Autumn'];
const ABOUT: Record<Param, string> = {
  roots: 'The land, its resources and its nature.',
  orbs: 'Prosperity. The tide takes some every season.',
  aether: 'Innovation. Costly now, pays back later. The others move faster: the tide takes some every season.',
  unity: `How well the ${names.zones} hold together.`,
  people: `Wellbeing: do ${names.inhabitants} feel heard?`,
  independence: `How little ${names.world} relies on ${names.rivals.ameron} and ${names.rivals.qinara}. The tide takes some every season.`,
  ambio: `Collective ambition: what ${names.world} dares. It holds back the tide, draws ${names.inhabitants} with ideas and opens chances. It also makes the ideas wilder. Earned by backing ideas and by solving a trouble at its root.`,
};
const RESULT: Record<ResultLabel, [string, string]> = {
  groundReady: ['The ground is ready', 'Both of the year\'s great troubles were handled, so the bold step lands on solid ground.'],
  boldHalf: ['Bold on half the ground', 'One of the year\'s great troubles was left unsolved. The bold step holds, but not everyone can follow it.'],
  overreach: ['Overreach', 'Neither of the year\'s great troubles was solved. The ground was not ready, and the bold step costs dearly.'],
  soundConsolidation: ['Sound consolidation', 'Both of the year\'s great troubles were handled, and the careful choice keeps what was won.'],
  holdingOn: ['Holding on', `One of the year's great troubles was left unsolved. ${names.world} holds on, no more.`],
  decline: ['Decline', `Neither of the year's great troubles was solved, and nothing new was dared. ${names.world} slides.`],
};
const FINAL: Record<FinalType, [string, string]> = {
  balanceThroughAmbition: [`${names.world} in balance, on its own terms`, `The land is healthy, the homes are warm and the ${names.zones} hold together. None of it came from standing still: ${names.world} dared, and it had the ground to dare on.`],
  stoodStill: [`${names.world} stood still`, `Nothing is broken. But ${names.world} never once dared, and every year it was worth a little less to have been careful. ${names.rivals.ameron} and ${names.rivals.qinara} did not wait.`],
  spent: [`${names.world} dared, and has nothing left to dare with`, `${names.world} is in balance today. But its ${P.ambio.toLowerCase()} is spent, and nobody is left with a bold idea for tomorrow.`],
  overreached: [`${names.world} reached too far`, `${names.world} dared again and again before the ground was ready. It still stands, but it has paid for every step.`],
  heldForNow: [`${names.world} holds, for now`, `${names.world} is in balance today, and it dared to get there. But the tide still pulls, a little harder every year, and what was dared was not enough to turn it. ${names.world} has bought time. It has not bought a future.`],
  outOfBalance: [`${names.world} ends out of balance`, `The four years are over, and ${names.world} is not in balance.`],
};
const STANDING: Record<string, string> = {
  'orbs:low': `Homes go cold: ${P.people} falls every quarter.`,
  'orbs:high': `Comfort: fewer ambitious ${names.inhabitants} appear.`,
  'roots:low': `The land is exhausted: ${P.people} falls and ${names.inhabitants} leave.`,
  'roots:high': `An untouched reserve: nothing can be built, so ${P.aether} cannot rise.`,
  'aether:low': `Reliance on outside tools: ${P.independence} slips faster.`,
  'aether:high': `Change too fast: ${P.roots} erode.`,
  'unity:low': `The ${names.zones} act alone: the bold option at the turning point is locked.`,
  'unity:high': 'Rigid consensus: fewer conversations fit in a quarter.',
  'people:low': 'Protests: letters left unanswered get worse twice as fast.',
  'people:high': 'High expectations: the costliest answers are refused.',
  'independence:low': 'Outsiders set the terms.',
  'independence:high': `Isolation: ${P.orbs} fall.`,
};
const REASON: Record<string, string> = {
  listened: 'someone was heard',
  turnedAway: `they took the idea to ${names.rivals.ameron}`,
  slip: 'the tide', tideTurned: 'the tide has turned', ideaTried: 'an idea was tried', troubleSolved: 'a trouble solved at its root', troubleFailed: 'a trouble left to fester', openTask: 'a letter left unanswered', backing: 'backing the idea',
  recklessIdea: 'the idea was reckless', boldOption: 'the bold decision', ideaWorked: 'the idea worked',
  eventIgnored: 'an urgent letter went unanswered',
  crisisCompleted: 'the crisis is over', aetherReturn: `${P.aether} pays back`,
};

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
const num = (n: number) => (n > 0 ? `+${n}` : `−${Math.abs(n)}`);
const chip = (param: Param, delta: number) => `<i class="${delta > 0 ? 'up' : 'down'}">${P[param]} ${num(delta)}</i>`;
const when = (abs: number) => `${SEASON[((abs - 1) % 4) + 1].toLowerCase()} of year ${Math.ceil(abs / 4)}`;
const act = (a: Action) => `data-act='${esc(JSON.stringify(a))}'`;

// The content of a year is generated on the server from everything that happened before it.
// While it loads nothing runs. If generation is unavailable or fails its checks, the hand-written sample year is used.
const pending = new Map<string, Promise<{ content: E.YearContent; note: string }>>();
function requestYear(s: GameState): Promise<{ content: E.YearContent; note: string }> {
  const ctx = E.scenarioContext(s);
  const key = JSON.stringify(ctx);
  if (!pending.has(key)) pending.set(key, (async () => {
    // Year 1 has nothing before it: the hand-written year starts at once, and Gemini rewrites its letters from the story
    // as soon as there is one. Later years are written from the story, but never kept waiting for long.
    if (!useSamples && s.year > 1) try {
      const r = await fetch('/api/year', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...ctx, story: storyLines() }), signal: AbortSignal.timeout(30000) });
      const g = await r.json();
      if (g.content && E.validateYear(g.content).length === 0)
        return { content: g.content, note: g.source === 'generated' ? `generated by ${g.model} in ${(g.ms / 1000).toFixed(1)}s, attempt ${g.attempts}` : `hand-written sample (generation failed: ${(g.errors ?? []).slice(0, 3).join('; ')})` };
    } catch { /* no server: fall through to the sample */ }
    return { content: yearContent(ctx), note: s.year === 1 ? 'hand-written year 1' : 'hand-written sample (generation timed out or failed)' };
  })());
  return pending.get(key)!;
}
async function beginYear(): Promise<void> {
  screen = 'loading';
  render();
  const { content, note } = await requestYear(state);
  source = note;
  dispatch({ type: 'beginYear', content });
  if (state.year === 1 && editionCount === 0) makeOpening();
  screen = 'scene';
  render();
}
function worldInWords(): string[] {
  return E.WORLD_PARAMS.map((p) => { const side = E.zone(state, p); return side ? `${P[p]} is too ${side}. ${STANDING[`${p}:${side}`]}` : `${P[p]} is in balance.`; });
}
/** The last edition when nothing could be generated: plain, from what is known. */
function plainPaper(): Paper {
  const e = state.ended!;
  const lost = e.kind === 'lost';
  const cr = lost ? state.content!.crises[`${e.param}:${e.side}`] : null;
  const fell = e.kind === 'lost' && e.collapse ? e.collapse.map((x) => `${P[x.param]} too ${x.side}`).join(', ') : '';
  const [headline, text] = lost ? (fell ? [`${names.world} comes apart`, `Too much gave way at once: ${fell}. No Council can answer so much in one season. One by one the ${names.zones} look to themselves, and to whoever across the sea will have them.`] : [`${names.world} is lost`, `${cr!.title}. ${cr!.text} The crisis was not answered in time.`]) : FINAL[e.type];
  const list = (xs: string[]) => (xs.length > 1 ? `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}` : xs[0] ?? '');
  const named = (outcome: string) => state.facts.filter((f) => f.kind === 'ambition' && f.outcome === outcome).map((f) => (f.kind === 'ambition' ? f.person.split(',')[0] : ''));
  const stayed = named('backed'), left = named('turnedAway');
  const tideNow = E.tide(state);
  const people = [
    stayed.length ? `${list(stayed)} ${stayed.length === 1 ? 'was' : 'were'} backed, and built ${stayed.length === 1 ? 'an idea' : 'their ideas'} in ${names.world}.` : `Not one ${names.inhabitant} with an idea was backed.`,
    left.length ? `${list(left)} ${left.length === 1 ? 'was' : 'were'} turned away, and took ${left.length === 1 ? 'the idea' : 'their ideas'} across the sea.` : '',
    tideNow.orbs > 0 ? `By the end the tide took ${tideNow.orbs} from the chests every season${E.heldBack(state) ? '' : ', and nothing held it back'}.` : `By the end the tide had turned: the chests no longer emptied by themselves.`,
  ].filter(Boolean);
  return {
    headline, subhead: lost ? `The outsider's time in ${names.world} ends early.` : `Four years after the outsider arrived, ${names.world} takes stock.`,
    // the crisis that ended it is already told in the first paragraph: the second tells only what else is in the red
    lead: [text, E.redZones(state).filter((r) => !(lost && e.param === r.param && e.side === r.side)).map((r) => state.content!.crises[`${r.param}:${r.side}`]).map((c) => `${c.title}. ${c.text}`).join(' ') || (lost ? '' : `Every part of ${names.world} is in balance.`), people.join(' ')].filter(Boolean),
    years: chronicle.map((c) => `Year ${c.year}: ${[...c.troubles, c.decision && `In autumn: “${c.decision}”.`, c.result].filter(Boolean).join(' ')}`),
    voices: [], beyond: '', editorial: [], notice: '',
  };
}
function requestEnding(): void {
  const e = state.ended;
  if (!e) return;
  paper = null; paperNote = 'the presses are running';
  if (useSamples) { paper = plainPaper(); paperNote = 'plain edition, nothing generated'; return; }
  const type = e.kind === 'final' ? e.type : `${e.param} too ${e.side}`;
  const meaning = e.kind === 'final' ? FINAL[e.type].join('. ') : `${names.world} is lost in year ${e.year}: ${e.collapse ? `too much was in the red at once (${e.collapse.map((x) => `${P[x.param]} too ${x.side}`).join(', ')}).` : 'a crisis was not answered in time.'} ${state.content!.crises[`${e.param}:${e.side}`].title}. ${STANDING[`${e.param}:${e.side}`]}`;
  fetch('/api/ending', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind: e.kind, type, meaning, context: E.scenarioContext(state), state: worldInWords(), years: chronicle, story: storyLines() }) })
    .then((r) => r.json())
    .then((g) => { paper = g.paper ?? plainPaper(); paperNote = g.paper ? 'written by the generator' : `plain edition (generation failed: ${(g.errors ?? []).slice(0, 2).join('; ')})`; render(); })
    .catch(() => { paper = plainPaper(); paperNote = 'plain edition, no generator'; render(); });
}

function reason(r: string): string {
  if (r.startsWith('standing:')) return STANDING[r.slice(9)] ?? r;
  return REASON[r] ?? '';
}
function describe(e: GameEvent, s: GameState): string | null {
  const c = s.content!;
  switch (e.type) {
    case 'param': { const why = reason(e.reason); return `${chip(e.param, e.delta)}${why ? ` <span class="muted">${esc(why)}</span>` : ''}`; }
    case 'blocked': return `${P[e.param]} could not rise. ${esc(STANDING[e.reason] ?? '')}`;
    case 'quarterStarted': return null;
    case 'ambitionAppeared': return `<b>An ambitious ${names.inhabitant} has come to see you</b>${e.highRisk ? ', with a high-risk idea' : ''}.`;
    case 'asked': return null;
    case 'backed': {
      const a = s.ambitions.find((x) => x.id === e.ambitionId);
      const blind = a && !a.known ? ' <span class="muted">You backed it without asking around first.</span>' : '';
      if (e.outcome === 'success') return `<b>The idea was sound, and it worked.</b> ${esc(a?.content.worked ?? '')} ${names.world} dares a little more.`;
      if (e.outcome === 'failed') return `<b>The idea was sound, but it did not work out.</b> ${esc(a?.content.failed ?? '')} Even a good idea works only about ${a ? Math.round(E.rollOdds(s, a) * 100) : 65} times in 100. The orbs are spent.`;
      return `<b>The idea was reckless.</b> ${esc(a?.content.wentWrong ?? a?.content.ifReckless ?? '')}${blind}`;
    }
    case 'turnedAway': return e.cost ? `They pack their things and leave for ${names.rivals.ameron}.` : 'The idea was reckless. Nothing is lost by saying no.';
    case 'mainRevealed': return `<b>You now see the larger problem</b> behind these letters: ${esc(c.mainTasks[e.index].title)}.`;
    case 'mainResolved': { const m = c.mainTasks[e.index]; return `<b>${esc(m.title)}: ${e.success ? 'it turned out well' : 'it went wrong'}.</b> ${esc((e.success ? m.succeeded : m.failed) ?? '')} <span class="muted">(${e.progress} in its favour, ${e.line} needed)</span>`; }
    case 'eventHappened': { const x = E.eventById(s, e.eventId); return !x ? null : x.cause ? `<b class="warnc">What you decided comes back: ${esc(x.title)}.</b> ${esc(x.text)} <span class="muted">It follows from this: ${esc(x.cause)}</span>` : x.opportunity ? `<b class="up">A chance: ${esc(x.title)}.</b> ${esc(x.text)} It comes because ${names.world} dares. It will not be offered twice.` : `<b class="warnc">Word has come: ${esc(x.title)}.</b> ${esc(x.text)} An urgent letter is waiting. It will not wait beyond this season.`; }
    case 'eventIgnored': { const x = E.eventById(s, e.eventId); return !x ? null : `<b class="${x.opportunity ? 'muted' : 'down'}">${esc(x.title)}: nobody answered.</b> ${esc(x.ignoredText ?? '')}`; }
    case 'twist': return null; // told with the story of the answer
    case 'planted': return null; // not told: it arrives when it arrives
    case 'crisisStarted': { const cr = c.crises[`${e.param}:${e.side}`]; return `<b class="down">Crisis: ${esc(cr.title)}.</b> ${esc(cr.text)} Answer its letters before the end of ${when(e.deadline)}, or ${names.world} is lost.`; }
    case 'crisisCompleted': return `<b class="up">The crisis is over.</b> ${P[e.param]} is back in balance.`;
    case 'turningPoint': return `<b>${RESULT[e.label][0]}.</b> ${RESULT[e.label][1]} ${P.orbs} and ${P.independence} will slip ${e.choice === 'B' ? 'more slowly' : 'faster'} from now on.`;
    case 'yearEnded': return null;
    case 'ended': return e.ending.kind === 'lost' ? `<b class="down">${names.world} is lost.</b>` : '<b>The journey ends.</b>';
  }
}

function titleOf(s: GameState, a: Action): string {
  switch (a.type) {
    case 'answer': case 'ownAnswer': { const t = s.tasks.find((x) => x.id === a.taskId)!; return `You answered ${t.content.from?.split(',')[0] ?? 'them'}${a.type === 'ownAnswer' ? ' in your own words' : ''}`; }
    case 'plant': return '';
    case 'askAround': { const am = s.ambitions.find((x) => x.id === a.ambitionId)!; return `You asked around about ${am.content.person.split(',')[0]}`; }
    case 'back': return `You backed ${s.ambitions.find((x) => x.id === a.ambitionId)!.content.person.split(',')[0]}`;
    case 'turnAway': return `You turned ${s.ambitions.find((x) => x.id === a.ambitionId)!.content.person.split(',')[0]} away`;
    case 'turningPoint': { const tp = s.content!.turningPoint; return `You chose: “${a.choice === 'bold' ? tp.bold.label : tp.safe.find((v) => v.id === a.choice)!.label}”`; }
    case 'endQuarter': return `${SEASON[s.quarter]} is over`;
    case 'beginYear': return '';
  }
}

/** Plants the consequences that are waiting, on the state as it is now. One that does not fit (too many waiting, the game over) is dropped. */
function tryPlant(on: GameState): void {
  if (!plantQueue.length || on.phase !== 'quarter') return;
  const queue = plantQueue; plantQueue = [];
  let s = on;
  for (const p of queue) {
    try {
      const action: Action = { type: 'plant', event: p.event, after: p.after };
      const r = E.apply(s, action);
      const rows = rowsFor({ game_id: gameId, source: 'play', style: 'human', content: 'generated' }, rowSeq, s, action, r.state, r.events);
      rowSeq += rows.length;
      if (rows.length) fetch('/api/log', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rows }) }).catch(() => {});
      s = r.state;
    } catch { /* it did not fit: it is let go */ }
  }
  if (s !== on && on === state) state = s;
}
/** Sends the player's own words to the clerk; if they can be read as an order, the answer is given. */
function submitOwn(): void {
  const t = currentTask();
  const words = ownDraft.trim();
  if (!t || ownBusy || words.length < 4) return;
  ownBusy = true; ownRefusal = ''; render();
  const does = (a: E.AnswerContent) => E.effectiveEffects(t, a).map((e) => `${P[e.param]} ${e.dir === 'up' ? 'rises' : 'falls'} ${e.size === 'large' ? 'sharply' : e.size === 'medium' ? 'clearly' : 'a little'}`);
  fetch('/api/reading', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
    letter: { from: t.content.from ?? `a ${names.inhabitant}`, title: t.content.title, text: t.content.text }, given: t.content.answers.map((a) => ({ label: a.label, does: does(a) })),
    words, forTrouble: t.source.kind === 'main', state: worldInWords().filter((w) => !w.endsWith('in balance.')), story: storyLines(),
  }) }).then((r) => r.json()).then((g) => {
    ownBusy = false;
    const still = E.openTasks(state).find((x) => x.id === t.id);
    if (!still) return render();
    if (!g.own) { ownRefusal = g.refusal || 'The clerk could not read an order in this.'; return render(); }
    ownDraft = ''; ownFocus = false;
    dispatch({ type: 'ownAnswer', taskId: t.id, own: g.own });
  }).catch(() => { ownBusy = false; ownRefusal = 'The clerk did not answer. Choose one of the two answers, or try again.'; render(); });
}
function dispatch(action: Action): void {
  let res;
  try { res = E.apply(state, action); } catch (err) { last = { title: 'That is not possible', lines: [esc((err as Error).message)] }; return render(); }
  const title = titleOf(state, action);
  const lines: string[] = [];
  const factsBefore = seasonFacts.length;
  reportImages = [];
  selected = null;
  if (action.type === 'askAround') {
    const a = res.state.ambitions.find((x) => x.id === action.ambitionId)!;
    lines.push(esc((a.reckless ? a.content.ifReckless : a.content.ifSound) ?? (a.reckless ? 'They say the idea is reckless.' : 'They say the idea is sound.')));
  }
  const answered = action.type === 'answer' || action.type === 'ownAnswer' ? action : null;
  const answerOf = (t: TaskState) => (action.type === 'ownAnswer' ? { id: 'own', label: action.own.label, progress: action.own.progress } : t.content.answers.find((x) => action.type === 'answer' && x.id === action.answer)!);
  if (answered) {
    const t = state.tasks.find((x) => x.id === answered.taskId)!;
    const given = answerOf(t);
    lines.push(`<em>“${esc(given.label)}”</em>`);
    const note = progressNote(t, given.progress);
    if (note) lines.push(note);
  }
  const context = state.content ? state : res.state;
  if (answered) { const t = state.tasks.find((x) => x.id === answered.taskId)!; const chosen = answerOf(t).label, other = t.content.answers.filter((x) => !(action.type === 'answer' && x.id === action.answer)).map((x) => `"${x.label}"`).join(' or '), how = action.type === 'ownAnswer' ? ', in their own words' : '';
    seasonFacts.push({ rank: 1, headline: t.content.title, text: `The outsider told ${t.content.from ?? 'a Feurian'}, about "${t.content.title}"${how}: "${chosen}".`,
      long: `${t.content.from ?? 'A Feurian'} wrote to the outsider about "${t.content.title}": "${t.content.text}" The outsider answered${how}: "${chosen}" (and did not choose: ${other}).` }); }
  if (action.type === 'askAround') { const a = res.state.ambitions.find((x) => x.id === action.ambitionId)!; storyLog.push({ when: `Year ${state.year}, ${SEASON[state.quarter].toLowerCase()}`, fact: { text: `${a.content.person} came with a bold idea: "${a.content.idea}" The outsider asked around first, and heard it was ${a.reckless ? 'reckless' : 'sound'}.` } }); }
  for (const e of res.events) {
    const cc = context.content!;
    if (e.type === 'mainResolved') { const m = cc.mainTasks[e.index]; const told = (e.success ? m.succeeded : m.failed) ?? ''; seasonFacts.push({ rank: 5, headline: firstSentence(told) || m.title, text: `${m.title}: ${e.success ? 'it turned out well' : 'it went wrong'}. ${told}` }); }
    if (e.type === 'eventHappened') { const x = E.eventById(context, e.eventId); if (x) seasonFacts.push({ rank: 4, headline: x.title, text: `It happened this season: ${x.title}. ${x.text}` }); }
    if (e.type === 'eventIgnored') { const x = E.eventById(context, e.eventId); if (x) seasonFacts.push({ rank: 4, headline: x.title, text: `${x.title}. The Council gave no answer. ${x.ignoredText ?? ''}` }); }
    if (e.type === 'crisisStarted') { const cr = cc.crises[`${e.param}:${e.side}`]; seasonFacts.push({ rank: 4, headline: cr.title, text: `A crisis has begun: ${cr.title}. ${cr.text}` }); }
    if (e.type === 'crisisCompleted') seasonFacts.push({ rank: 3, headline: 'A crisis passes', text: `A crisis was answered in time. ${plain(describe(e, context) ?? '')}` });
    if (e.type === 'backed') { const who = state.ambitions.find((x) => x.id === e.ambitionId)!.content.person; seasonFacts.push({ rank: 3, headline: e.outcome === 'success' ? `${who.split(',')[0]}'s idea works` : e.outcome === 'failed' ? `${who.split(',')[0]}'s idea comes to nothing` : `${who.split(',')[0]}'s idea does damage`, text: `The outsider backed ${who}. ${plain(describe(e, context) ?? '')}` }); }
    if (e.type === 'turnedAway' && e.cost) { const who = state.ambitions.find((x) => x.id === e.ambitionId)!.content.person; seasonFacts.push({ rank: 2, headline: `${who.split(',')[0]} leaves ${names.world}`, text: `${who} was turned away and left ${names.world}.` }); }
    if (e.type === 'turningPoint') seasonFacts.push({ rank: 6, headline: title.replace(/^You chose: /, '').replace(/[“”]/g, ''), text: `The decision of the year: ${title.replace(/^You chose: /, '')}. ${RESULT[e.label].join('. ')}` });
    if (e.type === 'mainResolved') { const m = context.content!.mainTasks[e.index]; chapter(state.year).troubles.push(`${m.title}: ${e.success ? 'it turned out well' : 'it went wrong'}. ${(e.success ? m.succeeded : m.failed) ?? ''}`); }
    if (e.type === 'mainResolved') { const m = context.content!.mainTasks[e.index]; seasonNotable.push({ text: `${m.title}: ${e.success ? 'it turned out well' : 'it went wrong'}. ${(e.success ? m.succeeded : m.failed) ?? ''}`, problemId: m.problemId }); }
    if (e.type === 'crisisStarted') { const cr = context.content!.crises[`${e.param}:${e.side}`]; seasonNotable.push({ text: `A crisis began: ${cr.title}. ${cr.text}`, param: e.param }); }
    if (e.type === 'crisisCompleted') seasonNotable.push({ text: `A crisis was answered in time: ${P[e.param]} is back in balance.`, param: e.param });
    if (e.type === 'backed') { const who = state.ambitions.find((x) => x.id === e.ambitionId)!.content; seasonNotable.push({ text: `The outsider backed ${who.person}, who wanted to: ${who.idea} ${e.outcome === 'success' ? 'It worked.' : e.outcome === 'failed' ? 'It did not work out.' : 'The idea was reckless and did damage.'}`, param: 'aether' }); }
    if (e.type === 'turnedAway' && e.cost) { const who = state.ambitions.find((x) => x.id === e.ambitionId)!.content; seasonNotable.push({ text: `${who.person} was turned away and took the idea to ${names.rivals.ameron}: ${who.idea}`, param: 'independence' }); }
    if (e.type === 'turningPoint') seasonNotable.push({ text: `The decision of the year: ${title.replace(/^You chose: /, '')}. ${RESULT[e.label].join('. ')}` });
    if (e.type === 'mainResolved') reportImages.push(`trouble-${context.content!.mainTasks[e.index].problemId ?? ''}-${e.success ? 'good' : 'bad'}`);
    if (e.type === 'crisisStarted') reportImages.push(`crisis-${e.param}-${e.side}`);
    if (e.type === 'turningPoint') reportImages.push(`tp${state.year}-${action.type === 'turningPoint' ? action.choice : ''}`);
    if (e.type === 'backed') reportImages.push(e.outcome === 'success' ? 'ambition-worked' : e.outcome === 'failed' ? 'ambition-failed' : 'ambition-reckless');
    if (e.type === 'turnedAway' && e.cost) reportImages.push('ambition-left');
    if (e.type === 'turningPoint') { const c = chapter(state.year); c.decision = title.replace(/^You chose: /, '').replace(/[“”]/g, ''); c.result = RESULT[e.label].join('. '); }
    if (e.type === 'quarterStarted') {
      secondsLeft = e.budget * config.clock.secondsPerConversation;
      timeUp = false;
      continue;
    }
    const t = describe(e, context);
    if (t) lines.push(t);
  }
  {
    const tw = E.tide(state), tn = E.tide(res.state);
    if (res.state.phase !== 'ended' && tn.orbs !== tw.orbs) {
      const eased = tn.orbs < tw.orbs;
      const turned = tn.orbs <= 0 && tn.independence <= 0;
      const text = turned && eased ? `<b class="up">The tide has turned.</b> ${names.world} dares enough to hold its own: ${P.orbs} ${tn.orbs === 0 ? 'no longer fall' : `now rise by ${-tn.orbs} a season`}.`
        : eased ? `<b class="up">The tide eases.</b> ${names.world} dares more: ${P.orbs} now ${num(-tn.orbs)} a season, where it was ${num(-tw.orbs)}.`
        : `<b class="down">The tide pulls harder.</b> ${P.orbs} now ${num(-tn.orbs)} a season, where it was ${num(-tw.orbs)}.`;
      lines.push(text);
      reportImages.push(eased ? 'tide-turned' : 'tide-pulling');
      if (eased) seasonNotable.push({ text: plain(text), param: 'orbs' });
      if (eased && !turned) lines.push(`<span class="muted">Every ${config.ambio.holdsBack} ${P.ambio} ${names.world} holds takes one off what the tide takes each season.</span>`);
      seasonFacts.push({ rank: turned && eased ? 6 : 3, headline: turned && eased ? 'The tide turns' : eased ? 'The tide eases' : 'The tide pulls harder', text: plain(text) });
    }
  }
  if (action.type !== 'beginYear') {
    before = state.params;
    last = { title, lines };
    if (action.type === 'back') { const a = state.ambitions.find((x) => x.id === action.ambitionId)!; last.roll = { pct: Math.round(E.rollOdds(state, a) * 100), blind: !a.known }; }
    overlay = action.type === 'endQuarter' || action.type === 'turningPoint' || action.type === 'back' || (action.type === 'turnAway' && res.events.some((e) => e.type === 'turnedAway' && e.cost)) ? 'report' : null;
    log = [`<div class="head">Year ${state.year}, ${SEASON[state.quarter].toLowerCase()}: ${esc(title)}</div>`, ...lines.map((l) => `<div>${l}</div>`), ...log];
  }
  {
    // every step is written down; if there is no ClickHouse the server says so and nothing happens
    const rows = rowsFor({ game_id: gameId, source: 'play', style: 'human', content: useSamples ? 'sample' : 'generated' }, rowSeq, state, action, res.state, res.events);
    rowSeq += rows.length;
    if (rows.length) fetch('/api/log', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rows }) }).catch(() => {});
    if (res.state.ended) {
      const e = res.state.ended, mine = e.kind === 'final' ? e.type : e.collapse ? 'collapse' : 'lost';
      fetch('/api/stats', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind: 'endings' }) }).then((r) => r.json()).then((g) => {
        const all = (g.rows ?? []) as { outcome: string; total: string | number }[];
        const total = all.reduce((n, r) => n + Number(r.total), 0), same = Number(all.find((r) => r.outcome === mine)?.total ?? 0);
        if (total >= 20) { endingShare = `Of ${total.toLocaleString('en')} games on record, ${Math.round((100 * same) / total)} in 100 ended this way.`; render(); }
      }).catch(() => {});
      // how rare this path is, and where this Feuria stands among all the others
      const ref = e.kind === 'final' ? e.pathCode : `${e.param}:${e.side}`;
      fetch('/api/stats', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind: 'end', ref, values: res.state.params }) }).then((r) => r.json()).then((g) => {
        const rar = g.rarity?.rows?.[0], st = g.standing?.rows?.[0];
        const parts: string[] = [];
        if (rar && Number(rar.total) >= 20 && e.kind === 'final') { const n = Number(rar.same); parts.push(n === 0 ? `No game on record took your path (${ref}) before.` : `Your path (${ref}) was taken by ${n.toLocaleString('en')} of ${Number(rar.total).toLocaleString('en')} games: 1 in ${Math.max(1, Math.round(Number(rar.total) / n)).toLocaleString('en')}.`); }
        if (st && Number(st.total) >= 20) {
          const ranked = (['roots', 'orbs', 'aether', 'unity', 'people', 'independence', 'ambio'] as Param[]).map((p) => [p, Number(st[`below_${p}`])] as [Param, number]).sort((x, y) => Math.abs(y[1] - 50) - Math.abs(x[1] - 50)).slice(0, 2);
          parts.push(ranked.map(([p, below]) => (below >= 50 ? `more ${P[p]} than ${below} in 100 games` : `less ${P[p]} than ${100 - below} in 100 games`)).join(', and ').replace(/^/, `Your ${names.world} ended with `) + '.');
        }
        if (parts.length) { endingCompare = parts.join(' '); render(); }
      }).catch(() => {});
    }
  }
  const decided = res.events.find((e) => e.type === 'turningPoint');
  if (decided?.type === 'turningPoint' && action.type === 'turningPoint' && !useSamples) {
    const tp = state.content!.turningPoint, year = state.year;
    const opt = action.choice === 'bold' ? tp.bold : tp.safe.find((x) => x.id === action.choice)!;
    fetch('/api/monument', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ decision: tp.title, text: tp.text, chosen: opt.label, chosenText: opt.text, result: RESULT[decided.label].join('. ') }) })
      .then((r) => r.json()).then((g) => { if (g.svg && !monuments.some((m) => m.year === year)) { monuments.push({ year, svg: g.svg, name: g.name || 'A new landmark' }); chapter(year).result += ` It left ${names.world} with ${g.name || 'a new landmark'}.`; render(); } }).catch(() => {});
  }
  tryPlant(res.state);
  if (answered && !useSamples && hasGenerator) {
    // Every decision seems sensible on the day; the bill arrives later. Now and then an answer leaves something behind.
    const t = state.tasks.find((x) => x.id === answered.taskId)!;
    const waiting = res.state.seeds.filter((x) => x.status === 'waiting').length + plantQueue.length;
    const seasonsLeft = 16 - ((state.year - 1) * 4 + state.quarter);
    if (t.source.kind !== 'crisis' && waiting < config.seeds.maxWaiting && seasonsLeft > config.seeds.minAfter + 1 && Math.random() < (action.type === 'ownAnswer' ? 0.9 : 0.5)) {
      const ambitious = new Set([...state.ambitions.map((a) => a.content.person.split(',')[0])]);
      const writers = [...new Set(state.tasks.map((x) => x.content.from ?? '').filter((f) => f && !ambitious.has(f.split(',')[0])))].slice(0, 10);
      const game = gameId;
      fetch('/api/consequence', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
        letter: { from: t.content.from ?? `a ${names.inhabitant}`, title: t.content.title, text: t.content.text }, answer: answerOf(t).label,
        when: `Year ${state.year}, ${SEASON[state.quarter].toLowerCase()}`, writers, state: worldInWords().filter((w) => !w.endsWith('in balance.')), story: storyLines(),
      }) }).then((r) => r.json()).then((g) => { if (g.event && game === gameId) { plantQueue.push({ event: g.event, after: g.after }); tryPlant(state); } }).catch(() => {});
    }
  }
  if (answered && last) {
    const t = state.tasks.find((x) => x.id === answered.taskId)!;
    const tw = res.events.find((e) => e.type === 'twist');
    const twist = tw?.type === 'twist' ? tw.kind : null;
    const moved = res.events.filter((e) => e.type === 'param' && e.reason === 'answer') as Extract<GameEvent, { type: 'param' }>[];
    const amount = (d: number) => (Math.abs(d) >= config.effectSizes.large ? 'sharply' : Math.abs(d) >= config.effectSizes.medium ? 'clearly' : 'a little');
    const MEANS: Record<string, string> = { roots: 'the land and its nature', orbs: 'the orbs in the chests (prosperity)', aether: `${names.world}'s own aether craft`, unity: `how well the ${names.zones} hold together`, people: `how ${names.inhabitants} feel about their lives`, independence: `how little ${names.world} leans on ${names.rivals.ameron} and ${names.rivals.qinara}` };
    const chosen = answerOf(t);
    const other = { label: t.content.answers.filter((x) => !(action.type === 'answer' && x.id === action.answer)).map((x) => x.label).join(' / ') };
    const mine = action.type === 'answer' ? action.answer : 'own';
    const plainStory = twist === 'lucky' ? 'It went better than anyone had reckoned.' : twist === 'setback' ? 'It did not go as planned, and it cost more than anyone had reckoned.' : '';
    if (twist) last.twist = twist;
    {
      // what earlier games answered to this same letter
      const forLast = last, ref = `${t.source.kind}:${t.content.id}`;
      fetch('/api/stats', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind: 'choice', ref }) }).then((r) => r.json()).then((g) => {
        const all = (g.rows ?? []) as { choice: string; total: string | number }[];
        const total = all.reduce((n, r) => n + Number(r.total), 0), same = Number(all.find((r) => r.choice === mine)?.total ?? 0);
        if (total >= 10) { forLast.others = mine === 'own' ? `Of ${total.toLocaleString('en')} earlier answers to this letter, ${Math.round((100 * same) / total)} in 100 were written in the outsider's own words, like yours.` : `Of ${total.toLocaleString('en')} earlier answers to this letter, ${Math.round((100 * same) / total)} in 100 chose the same.`; if (last === forLast) render(); }
      }).catch(() => {});
    }
    const fact = seasonFacts[seasonFacts.length - 1];
    if (useSamples) last.story = plainStory;
    else {
      last.story = null;
      const mine = ++storyCount, forLast = last;
      const done = (text: string) => { forLast.story = text; if (text && fact) { fact.text += ` What followed: ${text}`; if (fact.long) fact.long += ` What followed: ${text}`; } if (mine === storyCount && last === forLast) render(); };
      const timer = setTimeout(() => { if (forLast.story === null) done(plainStory); }, 9000);
      fetch('/api/outcome', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
        letter: { from: t.content.from ?? `a ${names.inhabitant}`, title: t.content.title, text: t.content.text }, answer: chosen.label, other: other.label,
        changes: moved.map((m) => `${MEANS[m.param] ?? m.param} ${m.delta > 0 ? 'rose' : 'fell'} ${amount(m.delta)}`), twist, state: worldInWords().filter((w) => !w.endsWith('in balance.')), story: storyLines(),
      }) }).then((r) => r.json()).then((g) => { clearTimeout(timer); if (forLast.story === null) done(g.text ?? plainStory); }).catch(() => { clearTimeout(timer); if (forLast.story === null) done(plainStory); });
    }
  }
  playFor(action, res.events, state, res.state);
  // The season's edition is printed and laid by the map: the player first sees what changed, and reads the paper when they like.
  // Only the end of a year still opens the paper by itself.
  if (action.type === 'endQuarter' && res.state.phase !== 'ended') { makeEdition(state, res.state); overlay = 'paper'; unread = false; freshEdition = true; }
  { const when = `Year ${state.year}, ${SEASON[state.quarter].toLowerCase()}`; for (const f of seasonFacts.slice(factsBefore)) storyLog.push({ when, fact: f }); }
  if (action.type === 'endQuarter' && res.state.phase !== 'ended' && seasonNotable.length) askWise(state.year, state.quarter, seasonNotable);
  if (action.type === 'beginYear' || action.type === 'endQuarter') { seasonStart = { ...res.state.params }; seasonFacts = []; seasonNotable = []; }
  state = res.state;
  if (action.type === 'turningPoint' && state.year < YEARS_PLAYABLE) {
    // The path is known now: start writing next year while the player finishes this one.
    try { const next = E.apply(state, { type: 'endQuarter' }).state; if (next.phase === 'awaitingYear') void requestYear(next); } catch { /* not yet */ }
  }
  if (res.events.some((e) => e.type === 'quarterStarted' || e.type === 'eventHappened')) rewriteLetters();
  if (state.phase === 'ended') { screen = 'ended'; requestEnding(); }
  else if (state.phase === 'awaitingYear' && action.type !== 'beginYear') {
    if (state.year > YEARS_PLAYABLE) screen = 'yearDone';
    else yearTurns = true; // the paper first; the new year begins when it is put down
  }
  render();
}

/** The sound of what just happened. */
function playFor(action: Action, events: GameEvent[], was: GameState, now: GameState): void {
  const has = <T extends GameEvent['type']>(type: T) => events.find((e) => e.type === type) as Extract<GameEvent, { type: T }> | undefined;
  const ended = has('ended');
  if (ended) return ended.ending.kind === 'lost' ? sfx.lost() : sfx.ending();
  const twisted = has('twist');
  if (twisted) setTimeout(() => (twisted.kind === 'lucky' ? sfx.good() : sfx.missed()), 150);
  if (action.type === 'answer' || action.type === 'ownAnswer') { sfx.stamp(); if (events.some((e) => e.type === 'param' && e.param === 'orbs')) sfx.coin(0.12); }
  if (action.type === 'askAround') sfx.ask();
  const backed = has('backed');
  if (backed) { sfx.coin(0); setTimeout(() => (backed.outcome === 'success' ? sfx.success() : backed.outcome === 'failed' ? sfx.fail() : sfx.reckless()), 260); }
  if (action.type === 'turnAway') sfx.leave();
  if (action.type === 'turningPoint') sfx.decision();
  if (action.type === 'endQuarter') { sfx.bell(); const m = has('mainResolved'); if (m) (m.success ? sfx.good() : sfx.bad()); setTimeout(() => sfx.paper(), 700); }
  if (has('crisisCompleted')) sfx.relief();
  if (has('crisisStarted')) { sfx.alarm(); shake(); }
  else if (action.type === 'endQuarter' && now.crises.some((c) => c.status === 'active')) sfx.dread();
  const happened = has('eventHappened');
  if (happened) (E.eventById(now, happened.eventId)?.opportunity ? sfx.chance() : sfx.knock());
  const tw = E.tide(was), tn = E.tide(now);
  if (was.year === now.year && tn.orbs < tw.orbs) setTimeout(() => sfx.tide(), 500);
  if (has('eventIgnored')) sfx.missed();
  if (action.type === 'endQuarter' && !has('crisisStarted') && E.nearRed(now).length > E.nearRed(was).length) sfx.warn();
}

/** What the Council faces next, told the way a paper would. */
/** What a parameter close to the red looks like, in a few words: shown on the map and whispered in the paper. */
const NEAR: Record<string, string> = {
  'roots:low': 'The land is tiring', 'roots:high': 'Nothing may be built',
  'orbs:low': 'The chests are running low', 'orbs:high': 'Comfort is setting in',
  'aether:low': `${P.aether} craft is fading`, 'aether:high': `${P.aether} works everywhere`,
  'unity:low': `The ${names.zones} are drifting apart`, 'unity:high': 'Nobody dares disagree',
  'people:low': 'Tempers are rising', 'people:high': 'Nobody accepts a hard choice',
  'independence:low': 'Outsiders gain a hold', 'independence:high': `${names.world} is closing itself off`,
};
const TIDAL: Param[] = ['orbs', 'independence', 'aether'];
/** The tide in one line: what each season takes, and what Ambio holds back. */
function tideLine(s: GameState): string {
  const t = E.tide(s) as Record<string, number>;
  const parts = TIDAL.map((p) => `<span class="${t[p] > 0 ? 'down' : t[p] < 0 ? 'up' : 'muted'}">${P[p]} ${t[p] === 0 ? '±0' : num(-t[p])}</span>`).join(' · ');
  const held = E.heldBack(s);
  const turned = t.orbs <= 0 && t.independence <= 0;
  const next = config.ambio.holdsBack - (s.params.ambio % config.ambio.holdsBack);
  return `<b>${turned ? 'The tide has turned.' : 'The tide, every season:'}</b> ${parts}. <span class="muted">${held ? `${P.ambio} holds back ${held} of each. ` : ''}${turned ? '' : `${next} more ${P.ambio} ${held ? 'eases it further' : 'would ease it'}.`}</span>`;
}
/** How many seasons until the tide alone carries a parameter into the red. Null when it does not. */
function seasonsLeft(s: GameState, p: Param): number | null {
  const t = (E.tide(s) as Record<string, number>)[p];
  if (!t || t <= 0 || p === 'ambio') return null;
  const room = s.params[p] - config.redZones[p as WorldParam].low;
  return room < 0 ? null : Math.floor(room / t) + 1;
}
function shake(): void {
  if (typeof document === 'undefined' || !document.body?.classList) return;
  setTimeout(() => { document.body.classList.add('shake'); setTimeout(() => document.body.classList.remove('shake'), 900); }, 500);
}
function councilNotes(now: GameState): string[] {
  if (now.phase !== 'quarter' || !now.content) return ['The year is over. The Council meets again with the first frost.'];
  const c = now.content;
  const out: string[] = [];
  for (const x of now.crises.filter((k) => k.status === 'active')) out.push(`${c.crises[`${x.param}:${x.side}`].title}. The Council must answer before the end of ${when(x.deadline)}.`);
  for (const n of E.nearRed(now)) out.push(`Rumour: ${NEAR[`${n.param}:${n.side}`].toLowerCase()}. If nothing changes, it becomes a crisis.`);
  now.mains.forEach((m, i) => {
    if (m.result !== null) return;
    const mt = c.mainTasks[i];
    const by = `by the end of ${SEASON[m.deadline].toLowerCase()}`;
    out.push(m.revealed ? `${mt.title}. The matter will be settled ${by}.` : `Troubling word reaches the Council from ${mt.terrazones.join(' and ')}. More is expected ${by}.`);
  });
  if (!now.turningPointChosen) out.push(now.quarter === 4 ? `The decision of the year is before the Council: ${c.turningPoint.title.toLowerCase()}.` : `In autumn the Council must decide for all of ${names.world}.`);
  return out;
}
/** Asks Gemini what the Wise says about the season. Until it answers (or if it cannot), a written fallback is ready. */
function askWise(year: number, quarter: number, notable: { text: string; problemId?: string; param?: string }[]): void {
  const level = Math.max(1, Math.min(4, year));
  const fromData = notable.map((n) => n.problemId).filter(Boolean).map((id) => database.find((p) => p.id === id)).find(Boolean) ?? database.find((p) => p.year === year);
  const fact = fromData?.dataPoints[0]?.fact ?? '';
  // years 1 and 2 stay veiled: the hand-written note; years 3 and 4 may say the real fact plainly
  const fallback = level <= 2 ? (wiseNotes[year] ?? []).join(' ') : `In your world, it is no different. ${fact}`;
  const card: NonNullable<typeof wiseCard> = { year, quarter, text: fallback, fact, source: fromData?.sources[0] ?? '', level, ready: useSamples, final: useSamples };
  wiseCard = card;
  wisePending = true;
  if (useSamples) return;
  // Gemini has all the time the player spends with the paper; the wait only starts once the Wise is on screen (see wiseOpened).
  const settle = (g?: { text: string; fact: string; source: string }) => {
    if (card.final) return;
    if (g) { card.text = g.text; card.fact = g.fact; card.source = g.source; }
    card.ready = card.final = true;
    if (overlay === 'wise' && wiseCard === card) render();
  };
  card.settle = settle;
  fetch('/api/wise', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ year, season: SEASON[quarter], happened: notable.map((n) => n.text), problemIds: notable.map((n) => n.problemId).filter(Boolean), params: [...new Set(notable.map((n) => n.param).filter(Boolean))] }) })
    .then((r) => r.json()).then((g) => settle(g.wise ?? undefined))
    .catch(() => settle());
}
/** The Wise, risen from the bottom of the screen: his picture on the left, his words on the papyrus beside him. */
function wisePanel(): string {
  const c = wiseCard!;
  const figure = hasArt('wise-man') ? (hasArt('wise-man-frame2') ? `<img class="px f1" src="/art/wise-man.svg" alt=""><img class="px f2" src="/art/wise-man-frame2.svg" alt="">` : img('wise-man')) : `<span class="wisestand">${img('thing-wise-note')}</span>`;
  const host = (() => { try { return new URL(c.source).hostname.replace(/^www\./, ''); } catch { return ''; } })();
  const proof = c.level >= 3 && c.fact ? `<p class="proof"><b>In your world:</b> ${esc(c.fact)}${host ? ` <a href="${esc(c.source)}" target="_blank" rel="noopener">${esc(host)}</a>` : ''}</p>` : `<p class="proof">${c.level === 1 ? 'Something like this is happening where you come from.' : 'This is happening where you come from, right now.'}</p>`;
  const age = Date.now() - wiseOpenedAt;
  return `<div class="wiseveil"></div><div class="wisepanel" style="${at(0, 112, 480, 158)};animation-delay:-${Math.min(age, 600)}ms">
    <div class="wiseart">${figure}</div>
    <div class="papyrus"><div class="kicker">${names.wise} · ${SEASON[c.quarter]} of year ${c.year}</div>
      ${c.ready ? `<p class="saying">${esc(c.text)}</p>${proof}` : '<p class="saying muted">…</p>'}
      <div class="actions"><button class="primary" data-overlay="">${yearTurns ? 'On to the next year →' : 'Continue →'}</button></div></div></div>`;
}

let editionCount = 0;
/** Everything that happened, in order and in words. Every request to the generator carries it, so the story holds together. */
let storyLog: { when: string; fact: { text: string; long?: string } }[] = [];
const storyLines = () => storyLog.slice(-60).map((e) => `${e.when}: ${e.fact.long ?? e.fact.text}`.slice(0, 600));
/** The letters already rewritten from the story, and those being rewritten now. */
const rewritten = new Set<string>(), rewriting = new Set<string>();
/** At the start of a season, Gemini rewrites its letters from the story: same writer, same trouble, same answers, new words. */
function rewriteLetters(): void {
  if (useSamples || state.phase !== 'quarter' || !state.content || storyLog.length === 0) return;
  const c = state.content;
  const due = E.openTasks(state).filter((t) => !rewritten.has(t.id) && !rewriting.has(t.id));
  if (!due.length) return;
  for (const t of due) rewriting.add(t.id);
  const about = (t: TaskState) => t.source.kind === 'main' ? c.mainTasks[t.source.index].title
    : t.source.kind === 'crisis' ? (() => { const id = (t.source as { crisisId: string }).crisisId; const x = state.crises.find((k) => k.id === id); return x ? `a crisis: ${c.crises[`${x.param}:${x.side}`].title}` : 'a crisis'; })()
    : t.source.kind === 'event' ? `something that just happened: ${E.eventById(state, t.source.eventId)?.title ?? ''}`
    : c.sideQuests.find((q) => t.source.kind === 'side' && q.id === t.source.questId)?.title ?? '';
  const does = (t: TaskState, i: number) => {
    const ans = t.content.answers[i];
    const fx = E.effectiveEffects(t, ans).map((e) => `${P[e.param]} ${e.dir === 'up' ? 'rises' : 'falls'} (${e.size})`);
    if (t.source.kind === 'main' && ans.progress === 'adds') fx.push('helps with the larger trouble');
    if (t.source.kind === 'main' && ans.progress === 'takes') fx.push('sets the larger trouble back');
    return fx;
  };
  const body = {
    year: state.year, season: SEASON[state.quarter], story: storyLines(), state: worldInWords().filter((w) => !w.endsWith('in balance.')),
    letters: due.map((t) => ({ id: t.id, from: t.content.from ?? `a ${names.inhabitant}`, kind: t.source.kind, about: about(t), title: t.content.title, text: t.content.text, answers: t.content.answers.map((a, i) => ({ label: a.label, does: does(t, i) })) })),
  };
  fetch('/api/letters', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
    .then((r) => r.json())
    .then((g) => {
      for (const l of g.letters ?? []) {
        const t = state.tasks.find((x) => x.id === l.id);
        rewritten.add(l.id);
        if (!t || t.status !== 'open' || selected?.id === t.id) continue; // never change a letter under the reader's eyes
        t.content = { ...t.content, title: l.title, text: l.text, answers: [{ ...t.content.answers[0], label: l.a }, { ...t.content.answers[1], label: l.b }] };
      }
      render();
    })
    .catch(() => {})
    .finally(() => { for (const t of due) rewriting.delete(t.id); });
}
/** Builds the edition for the season that just ended, and asks the generator to write its front page. */
function makeEdition(was: GameState, now: GameState): void {
  const season = SEASON[was.quarter];
  const facts = [...seasonFacts].sort((a, b) => b.rank - a.rank);
  const top = facts[0];
  const from = seasonStart ?? was.params;
  const exchange = ([...E.WORLD_PARAMS, 'ambio'] as Param[]).map((p) => [p, now.params[p], now.params[p] - from[p]] as [Param, number, number]);
  const dependent = now.params.independence < 35;
  const id = `${was.year}-${was.quarter}-${Date.now()}`;
  const quiet = `No great decisions fell this ${season.toLowerCase()}. The fields were worked, the ferries ran, and across the sea ${names.rivals.ameron} and ${names.rivals.qinara} kept building.`;
  edition = {
    id, no: ++editionCount, year: was.year, quarter: was.quarter, images: [...reportImages], written: 'template', printing: !useSamples, exchange, council: councilNotes(now),
    headline: top?.headline ?? `A quiet ${season.toLowerCase()} in the ${names.zones}`,
    kicker: facts[1]?.headline ? `Also this ${season.toLowerCase()}: ${facts[1].headline.replace(/\.$/, '')}.` : '',
    article: top ? [top.text, ...facts.slice(1, 3).map((f) => f.text)] : [quiet],
    briefs: facts.slice(3, 5).map((f) => ({ headline: f.headline, text: f.text })),
    voice: { who: '', quote: '' },
    beyond: dependent ? `${names.rivals.ameron}'s envoys and ${names.rivals.qinara}'s traders are seen in every harbour of ${names.world} this ${season.toLowerCase()}.` : `${names.rivals.ameron} and ${names.rivals.qinara} press on with their ${P.aether.toLowerCase()} works. ${names.world} watches from across the water.`,
    notice: '',
  };
  writeEdition(id, now, { year: was.year, season, lead: top?.text ?? quiet, facts: facts.map((f) => f.text), changes: exchange.filter(([, , d]) => d !== 0).map(([p, , d]) => `${P[p]} ${d > 0 ? 'rose' : 'fell'}`) });
}
/** Asks the generator to write the edition. The facts stay as they are; only the wording is replaced when it arrives. */
function writeEdition(id: string, now: GameState, body: { year: number; season: string; lead: string; facts: string[]; changes: string[] }): void {
  if (useSamples) return;
  const inWords = E.WORLD_PARAMS.map((p) => { const side = E.zoneOf(config, p, now.params[p]); return side ? `${P[p]} is too ${side}. ${STANDING[`${p}:${side}`]}` : `${P[p]} is in balance.`; });
  // The paper is shown once, finished: the written edition when it arrives, or the plain one if it does not come in time.
  let settled = false; // the text is settled once: by the generator, or by the clock
  const done = (text?: object) => {
    if (settled || edition?.id !== id || !edition.printing) return;
    settled = true;
    // The paper is held on the press a moment longer, until the narrator has its headline ready (five seconds at most),
    // so the voice starts as the paper opens and not halfway through reading it.
    const told = { ...edition, ...(text ?? {}), written: text ? 'generator' : 'template' };
    edition = { ...told, printing: true };
    const open = () => { if (edition?.id !== id || !edition.printing) return; edition = { ...edition, printing: false }; if (overlay === 'paper') render(); };
    void Promise.race([narrator.prepare(told.headline, 'headline'), new Promise((r) => setTimeout(r, 5000))]).then(open);
    // No picture of Teo's fits this edition: the engraver draws one for the lead story. It is added to the page when it is done.
    const what = (text as { picture?: string } | undefined)?.picture;
    if (what && !edition.images.some((n) => hasArt(n))) {
      edition.drawing = true;
      const finish = (svg?: string) => { if (edition?.id !== id) return; edition = { ...edition, drawing: false, drawn: svg }; if (overlay === 'paper') render(); };
      fetch('/api/draw', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ prompt: what, w: 96, h: 64, ink: true }) })
        .then((r) => r.json()).then((g) => finish(g.svg || undefined)).catch(() => finish());
    }
    if (overlay === 'paper') render();
  };
  setTimeout(() => done(), 7000);
  fetch('/api/edition', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...body, state: inWords, story: storyLines() }) })
    .then((r) => r.json()).then((g) => done(g.text || undefined)).catch(() => done());
}
/** The first edition: the paper on the day the outsider arrives. It lies folded by the map until the player picks it up. */
function makeOpening(): void {
  const id = `opening-${Date.now()}`;
  const a = P.aether.toLowerCase();
  const arrival = `A stranger came ashore this week, sent for by ${names.wise}. The Council has asked the outsider to hear the ${names.zones} for four years, and to decide where the Council cannot.`;
  const season = `The outsider arrives in a hard season. ${P.orbs} are running low, ${names.terrazones.franiona} is already short of them, and ${names.rivals.ameron} and ${names.rivals.qinara} pull further ahead in ${a} craft with every season that passes.`;
  const hope = `What the Council hopes for is balance: land that stays healthy, homes that stay warm, ${names.zones} that hold together, and a ${names.world} that does not lean on others. Whether a stranger can bring it is the talk of every market.`;
  edition = {
    id, no: ++editionCount, year: 1, quarter: 1, images: [], written: 'template', printing: !useSamples, council: councilNotes(state),
    exchange: ([...E.WORLD_PARAMS, 'ambio'] as Param[]).map((p) => [p, state.params[p], 0] as [Param, number, number]),
    headline: `An outsider arrives in ${names.world}`, kicker: `Sent by ${names.wise}, and asked by the Council to stay four years.`,
    article: [arrival, season, hope], briefs: [], voice: { who: '', quote: '' },
    beyond: `${names.rivals.ameron} and ${names.rivals.qinara} press on with their ${a} works. Neither has said a word about the outsider.`,
    notice: `Letters for the outsider may be handed in at any hall of the ${names.zones}.`,
  };
  unread = true;
  const intro = state.content?.intro?.paragraphs ?? [];
  writeEdition(id, state, { year: 1, season: 'Winter', lead: arrival, facts: [arrival, season, hope, ...intro.map((t) => `What the outsider finds on arrival (told to the outsider as "you"; write it about "the outsider"): ${t}`)], changes: [] });
}

function start(): void {
  state = E.createGame(config, seed);
  gameId = `play-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`; rowSeq = 0; endingShare = ''; endingCompare = ''; ownDraft = ''; ownBusy = false; ownRefusal = ''; plantQueue = [];
  editionCount = 0;
  monuments = [];
  storyLog = []; rewritten.clear(); seasonNotable = []; wiseCard = null; wisePending = false; lastStage = null; pendingGlow.clear(); activeGlow.clear();
  log = []; last = null; before = null; paper = null; chronicle = []; selected = null; overlay = null; edition = null; unread = false; freshEdition = false; seasonFacts = []; seasonStart = null; yearTurns = false;
  void beginYear();
}

// ---------- drawing ----------

function meters(): string {
  const row = (p: Param, inner: string, cls = '') => {
    const d = before ? state.params[p] - before[p] : 0;
    return `<div class="param ${cls}"><div class="row"><span>${P[p]}</span><span>${d ? `<span class="chg ${d > 0 ? 'up' : 'down'}">${num(d)}</span> ` : ''}${state.params[p]}</span></div>${inner}</div>`;
  };
  const rows = E.WORLD_PARAMS.map((p: WorldParam) => {
    const z = config.redZones[p];
    const side = E.zone(state, p);
    return row(p, `<div class="bar"><span class="zone" style="left:0;width:${z.low}%"></span><span class="zone" style="left:${z.high}%;right:0"></span><span class="fill" style="width:${state.params[p]}%"></span></div>
      <div class="small ${side ? 'down' : 'muted'}">${side ? `Too ${side}. ${esc(STANDING[`${p}:${side}`])}` : esc(ABOUT[p])}</div>`, side ? 'red' : '');
  }).join('');
  return `<div class="panel"><h2>The state of ${names.world}</h2>
    <p class="small muted">Balance is the goal. Keep each of the six out of the red, at both ends: a red one starts a crisis.</p>${rows}
    <hr>${row('ambio', `<div class="small muted">${esc(ABOUT.ambio)} One option in the decision of the year takes ${config.ambio.boldCost}.</div>`)}</div>`;
}

function yearPanel(short = false): string {
  const c = state.content!;
  const mains = state.mains.map((m, i) => {
    const mt = c.mainTasks[i];
    const where = mt.terrazones.join(' and ');
    const due = m.result === null ? `Decided at the end of ${SEASON[m.deadline].toLowerCase()}${m.deadline === state.quarter ? ' <b>(this quarter)</b>' : ''}.` : '';
    if (m.result !== null) return `<li class="${m.result ? 'up' : 'down'}"><b>${esc(mt.title)}</b>: ${m.result ? 'turned out well' : 'went wrong'}.</li>`;
    if (!m.revealed) return `<li title="Answer letters from there to understand it"><b>Something is wrong in ${esc(where)}.</b> ${due}</li>`;
    const line = E.mainLine(state, i);
    const standing = m.progress >= line ? `Enough of your answers went its way: ${m.progress}, and it needs ${line}.` : m.progress > 0 ? `${m.progress} of your answers went its way; it needs ${line} of ${m.symptomCount}.` : m.progress === 0 ? `None of your answers went its way yet; it needs ${line} of ${m.symptomCount}.` : `Your answers have set it back; it needs ${line} of ${m.symptomCount} in its favour.`;
    if (short) return `<li><b>${esc(mt.title)}.</b> ${due} <span class="${m.progress >= line ? 'up' : 'down'}">${standing}</span></li>`;
    return `<li><b>${esc(mt.title)}.</b> ${esc(mt.text)} ${due}<br><span class="${m.progress >= line ? 'up' : 'down'}">${standing}</span> <span class="muted">${esc(mt.ifItSucceeds)}</span></li>`;
  }).join('');
  const crises = state.crises.filter((x) => x.status === 'active').map((x) =>
    `<li class="down"><b>Crisis: ${esc(c.crises[`${x.param}:${x.side}`].title)}.</b> Answer its letters before the end of ${when(x.deadline)}, or ${names.world} is lost.</li>`).join('');
  const lock = E.boldLock(state);
  const tp = state.turningPointChosen ? '' : `<li><b>${state.quarter === 4 ? 'The decision of the year is here.' : `In autumn, a decision for all of ${names.world}.`}</b>
    <span class="muted">One option takes ${config.ambio.boldCost} ${P.ambio}${lock.includes('ambio') ? `; you have ${state.params.ambio}` : ''}${lock.includes('unity') ? `, and needs the ${names.zones} to hold together` : ''}.</span></li>`;
  const seasons = [1, 2, 3, 4].map((q) => `<span class="season ${q === state.quarter ? 'now' : q < state.quarter ? 'past' : ''}">${SEASON[q]}</span>`).join('');
  return `<div class="panel anchor"><div class="seasons">${seasons}</div><h3 class="sub">At stake in year ${state.year}</h3><p class="tide">${tideLine(state)}</p><ul>${doom()}${crises}${mains}${tp}</ul></div>`;
}

function doom(): string {
  const red = E.redZones(state).length, at = config.crisis.collapseAt;
  if (!at || red === 0) return '';
  const left = at - red;
  return `<li class="down"><b>${red} of the six ${red === 1 ? 'is' : 'are'} in the red.</b> ${left <= 1 ? `One more at the end of a season, and ${names.world} comes apart.` : `With ${at} at the end of a season, ${names.world} comes apart.`}</li>`;
}
/** The stakes of the year as a short list, shown while nobody is speaking. */
function stakesList(): string {
  // Plain words and no numbers: the numbers are in the bar, and everything else is behind a click on it.
  const c = state.content!;
  const t = E.tide(state);
  const out: string[] = [];
  out.push(t.orbs <= 0 && t.independence <= 0 ? `<li class="up"><b>The tide has turned.</b> ${names.world} holds its own.</li>`
    : E.heldBack(state) ? `<li><b>${names.world} still slips every season</b>, but its ${P.ambio} is holding some of it back.</li>`
    : `<li><b>${names.world} slips a little every season.</b> Only ${P.ambio} holds that back.</li>`);
  const red = E.redZones(state);
  if (red.length) {
    const namesOf = red.map((r) => P[r.param]);
    const list = namesOf.length > 1 ? `${namesOf.slice(0, -1).join(', ')} and ${namesOf[namesOf.length - 1]}` : namesOf[0];
    const at = config.crisis.collapseAt;
    out.push(`<li class="down"><b>${list} ${red.length === 1 ? 'is' : 'are'} in the red.</b> ${state.crises.some((x) => x.status === 'active') ? 'Answer the crisis letter this season.' : ''} ${at ? (red.length >= at - 1 ? `One more, and ${names.world} comes apart.` : `Three at once, and ${names.world} comes apart.`) : ''}</li>`);
  }
  const next = state.mains.map((m, i) => ({ m, i })).filter((x) => x.m.result === null).sort((a, b) => a.m.deadline - b.m.deadline)[0];
  if (next) {
    const mt = c.mainTasks[next.i];
    const when = next.m.deadline === state.quarter ? 'at the end of this season' : `at the end of ${SEASON[next.m.deadline].toLowerCase()}`;
    out.push(next.m.revealed
      ? `<li><b>${esc(mt.title)}.</b> Decided ${when}. <span class="${next.m.progress >= E.mainLine(state, next.i) ? 'up' : 'down'}">${next.m.progress >= E.mainLine(state, next.i) ? 'It is going well.' : 'It is not going well yet.'}</span></li>`
      : `<li><b>Something is wrong in ${esc(mt.terrazones.join(' and '))}.</b> Decided ${when}. Their letters tell you more.</li>`);
  }
  if (!state.turningPointChosen && state.quarter >= 3) out.push(state.quarter === 4 ? `<li><b>The decision of the year is here.</b></li>` : `<li><b>In autumn: a decision for all of ${names.world}.</b></li>`);
  return `<div class="panel anchor"><h3 class="sub">This year</h3><ul>${out.join('')}</ul><p class="small muted more">Click the bar above for the full picture.</p></div>`;
}

/** What the last action did: the changes on one row, added up per parameter, then what followed in short lines. */
function happenedBody(): string {
  if (!last) return '';
  const isChange = (l: string) => l.startsWith('<i class="');
  const sums = new Map<string, number>();
  for (const l of last.lines.filter(isChange)) { const m = l.match(/<i class="(?:up|down)">([^<]+?) ([+−])(\d+)<\/i>/); if (m) sums.set(m[1], (sums.get(m[1]) ?? 0) + (m[2] === '+' ? 1 : -1) * Number(m[3])); }
  const twistLine = last.twist ? `<p class="story twist ${last.twist === 'lucky' ? 'up' : 'down'}"><b>${last.twist === 'lucky' ? 'A turn for the better.' : 'A setback.'}</b></p>` : '';
  const story = last.story === null ? '<p class="story muted"><i>Word of what followed is on its way…</i></p>' : last.story ? `<p class="story">${esc(last.story)}</p>` : '';
  const changes = [...sums].filter(([, d]) => d !== 0).map(([name, d]) => `<i class="${d > 0 ? 'up' : 'down'}">${name} ${num(d)}</i>`).join('');
  const rest = last.lines.filter((l) => !isChange(l)).map((l) => `<div class="line">${l}</div>`).join('');
  const others = last.others ? `<p class="small muted others">${esc(last.others)}</p>` : '';
  return `${changes ? `<div class="chips">${changes}</div>` : ''}${twistLine}${story}${rest}${others}` || '<div class="muted">Nothing else changed.</div>';
}
const isChance = (t: TaskState) => t.source.kind === 'event' && !!E.eventById(state, t.source.eventId)?.opportunity;
function belongs(t: TaskState): string {
  if (t.source.kind === 'main') return state.content!.mainTasks[t.source.index].terrazones.join(', ');
  if (t.source.kind === 'crisis') return 'Crisis';
  if (t.source.kind === 'event') return isChance(t) ? 'A chance' : 'Urgent';
  return '';
}
function progressNote(t: TaskState, move?: string): string {
  if (t.source.kind !== 'main' || !move || move === 'leaves') return '';
  const m = state.mains[t.source.index];
  const mt = state.content!.mainTasks[t.source.index];
  const what = m.revealed ? `“${esc(mt.title)}”` : `the trouble in ${esc(mt.terrazones.join(', '))}`;
  return move === 'adds' ? `<span class="up">This helps with ${what}.</span>` : `<span class="down">This makes ${what} worse.</span>`;
}


// ---------- pictures ----------
let artNames = new Set<string>();
const slug = (s: string) => s.toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '');
const hasArt = (name: string) => artNames.has(name);
const img = (name: string, cls = '') => (hasArt(name) ? `<img class="px ${cls}" src="/art/${name}.svg" alt="">` : '');
const PEOPLE = Object.values(names.people).sort((a, b) => b.length - a.length);
function portrait(who: string): string {
  const known = PEOPLE.find((p) => who.includes(p));
  const name = `portrait-${slug(known ?? who.split(',')[0])}`;
  const initials = who.replace(/^Captain /, '').split(/[ ,]+/).slice(0, 2).map((w) => w[0]).join('');
  return img(name) || `<span class="face">${esc(initials)}</span>`;
}
/** A position on the 480 x 270 screen of the art brief, scaled with the page. */
const at = (x: number, y: number, w: number, h: number) => `left:calc(var(--s)*${x}px);top:calc(var(--s)*${y}px);width:calc(var(--s)*${w}px);height:calc(var(--s)*${h}px)`;

// ---------- the parts of the screen ----------
// The positions below are those of Teo's frame (ui-frame.svg): seven sockets and plates along the top,
// five slots in the hall, a portrait window, a letter, and a command panel with two wells, four season sockets and one small well.
function resourceBar(): string {
  const unit = (p: Param, i: number) => {
    const side = p === 'ambio' ? null : E.zone(state, p as WorldParam);
    const d = before ? state.params[p] - before[p] : 0;
    const near = E.nearRed(state).find((x) => x.param === p)?.side;
    const pull = TIDAL.includes(p) ? (E.tide(state) as Record<string, number>)[p] : 0;
    const trend = pull ? `<span class="chg trend ${pull > 0 ? 'down' : 'up'}">${pull > 0 ? '▼' : '▲'}${Math.abs(pull)}</span>` : '';
    const left = seasonsLeft(state, p);
    const tip = `${P[p]}: ${state.params[p]}. ${side ? `Too ${side}. ${STANDING[`${p}:${side}`]}` : near ? `Close to the red: almost too ${near}. A crisis is near. ` + ABOUT[p] : ABOUT[p]}${pull > 0 ? ` The tide takes ${pull} every season${left ? `: in the red in ${left} season${left === 1 ? '' : 's'} if nothing changes` : ''}.` : pull < 0 ? ` The tide has turned: it rises by ${-pull} every season.` : ''}${p === 'ambio' ? ` One option in the decision of the year takes ${config.ambio.boldCost}.` : ''}`;
    let gauge: string;
    if (p === 'ambio') {
      const need = config.ambio.boldCost;
      gauge = `<span class="pips">${Array.from({ length: need }, (_, k) => `<span class="pip ${k < state.params.ambio ? 'on' : ''}"></span>`).join('')}</span>`;
    } else {
      const z = config.redZones[p as WorldParam];
      gauge = `<span class="gauge"><span class="zone" style="left:0;width:${z.low}%"></span><span class="zone" style="left:${z.high}%;right:0"></span><span class="mark" style="left:${state.params[p]}%"></span></span>`;
    }
    return `<button class="rsock" style="${at(2 + 52 * i, 0, 16, 16)}" title="${esc(tip)}" data-overlay="stakes">${img(`icon-${p}`) || `<span class="ico">${P[p][0]}</span>`}</button>
      <button class="res ${side ? 'red' : near ? 'warn' : ''} ${p === 'ambio' ? 'ambio' : ''}" style="${at(20 + 52 * i, 1, 30, 14)}" title="${esc(tip)}" data-overlay="stakes">
        <span class="rrow"><span class="rname">${P[p]}</span>${d ? `<span class="chg ${d > 0 ? 'up' : 'down'}">${num(d)}</span>` : trend}<b>${state.params[p]}</b></span>${gauge}</button>`;
  };
  const all: Param[] = [...E.WORLD_PARAMS, 'ambio'];
  return `${all.map(unit).join('')}<button class="res date" style="${at(366, 1, 112, 14)}" data-overlay="stakes" title="What is at stake this year">${img(`icon-${SEASON[state.quarter].toLowerCase()}`, 'dateicon')}<b>Year ${state.year} of 4 · ${SEASON[state.quarter]}</b></button>`;
}

/** A plain map of Feuria seen from above, until the real one is drawn: an island, three terrazones, the sea. */
const ISLAND = 'M60,40 C90,14 150,10 190,24 C232,16 272,40 282,76 C294,112 268,152 224,161 C190,173 140,169 104,158 C64,151 38,125 36,95 C34,70 42,52 60,40 Z';
function plainMap(season: string): string {
  const tint = ({ winter: '#e8eef0', spring: '#d9ecc4', summer: '#ffffff', autumn: '#f0d9b0' } as Record<string, string>)[season];
  const dots = (list: [number, number][], fill: string, r: number) => list.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`).join('');
  return `<svg class="plainmap" viewBox="0 0 320 180" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <defs><clipPath id="isle"><path d="${ISLAND}"/></clipPath>
      <pattern id="waves" width="24" height="12" patternUnits="userSpaceOnUse"><path d="M0,6 q6,-4 12,0 t12,0" fill="none" stroke="#7fd0e6" stroke-width="1" opacity=".55"/></pattern></defs>
    <rect width="320" height="180" fill="#35a3c7"/><rect width="320" height="180" fill="url(#waves)"/>
    <path d="${ISLAND}" fill="none" stroke="#8fd9ea" stroke-width="12" opacity=".5"/><path d="${ISLAND}" fill="#c9a36a" stroke="#a9834f" stroke-width="6"/>
    <g clip-path="url(#isle)">
      <polygon points="0,0 176,0 166,72 120,106 0,122" fill="#79ad56"/>
      <polygon points="176,0 320,0 320,180 202,180 186,122 166,72" fill="#62b3a0"/>
      <polygon points="0,122 120,106 166,72 186,122 202,180 0,180" fill="#cfc76a"/>
      <path d="M176,0 L166,72 L120,106 L0,122 M166,72 L186,122 L202,180" fill="none" stroke="#f6f0d8" stroke-width="1.5" stroke-dasharray="4 3" opacity=".8"/>
      ${dots([[70, 50], [80, 44], [92, 48], [76, 60], [90, 62], [100, 54], [66, 64], [104, 66], [58, 56], [112, 58]], '#3f7a3a', 5)}
      ${dots([[72, 48], [86, 42], [96, 58], [80, 64]], '#58954a', 3.5)}
      <path d="M70,138 h34 M66,144 h40 M70,150 h34 M150,140 h30 M146,146 h36" stroke="#b3a94a" stroke-width="2"/>
      ${dots([[214, 60], [222, 56], [230, 62], [218, 68]], '#e9e2cf', 3)}
      <path d="M96,70 C120,84 140,96 168,116 S214,130 262,104" fill="none" stroke="#e7d7a8" stroke-width="2.5"/>
      <path d="M92,58 C110,80 150,100 176,122 S190,150 196,170" fill="none" stroke="#4fb6d6" stroke-width="3"/>
      <rect width="320" height="180" fill="${tint}" opacity=".22"/>
    </g>
    <text x="78" y="96" class="zname">${names.terrazones.hartmark}</text><text x="118" y="150" class="zname">${names.terrazones.franiona}</text><text x="226" y="112" class="zname">${names.terrazones.lowmere}</text>
  </svg>`;
}

/** Which terrazone someone speaks from: named in their letter, or else spread evenly. */
function regionOf(text: string, id: string): string {
  const keys = Object.keys(REGIONS);
  const named = keys.find((k) => text.includes(names.terrazones[k as keyof typeof names.terrazones]));
  if (named) return named;
  let h = 0;
  for (const ch of id) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return keys[h % keys.length];
}

/**
 * A quiet cue when a place on the map changes: a soft halo behind it pulses twice and fades. Warm when things get worse,
 * green when they recover. It starts only once the map can be seen, so a change made behind the paper is not missed.
 */
let lastStage: Partial<Record<WorldParam, string>> | null = null;
const pendingGlow = new Map<WorldParam, 'worse' | 'better'>();
const activeGlow = new Map<WorldParam, { kind: 'worse' | 'better'; at: number }>();
const GLOW_MS = 2600;
function stageGlows(mapVisible: boolean): string {
  const level = (p: WorldParam) => (E.zone(state, p) ? 2 : E.nearRed(state).some((n) => n.param === p) ? 1 : 0);
  const now: Partial<Record<WorldParam, string>> = {};
  for (const p of E.WORLD_PARAMS) now[p] = `${level(p)}:${E.zone(state, p) ?? E.nearRed(state).find((n) => n.param === p)?.side ?? ''}`;
  if (lastStage) for (const p of E.WORLD_PARAMS) if (now[p] !== lastStage[p]) pendingGlow.set(p, Number(now[p]!.split(':')[0]) >= Number(lastStage[p]!.split(':')[0]) ? 'worse' : 'better');
  lastStage = now;
  const t = Date.now();
  if (mapVisible) for (const [p, kind] of pendingGlow) { activeGlow.set(p, { kind, at: t }); pendingGlow.delete(p); }
  const out: string[] = [];
  for (const [p, g] of activeGlow) {
    const age = t - g.at;
    if (age > GLOW_MS) { activeGlow.delete(p); continue; }
    const m = STATE_SPOT[p];
    // negative delay: a redraw in the middle of the pulse carries on from where it was, instead of starting over
    out.push(`<span class="stageglow ${g.kind}" style="${mapPos(m.x, m.y - 17)};animation-delay:-${age}ms"></span>`);
  }
  if (activeGlow.size) setTimeout(() => { if (activeGlow.size && [...activeGlow.values()].every((g) => Date.now() - g.at > GLOW_MS)) render(); }, GLOW_MS + 50);
  return out.join('');
}

function worldView(): string {
  const season = SEASON[state.quarter].toLowerCase();
  const pos = mapPos;
  const drawn = hasArt('world-base');
  const label = (key: string, text: string, cls = '') => `<button class="mapname ${cls}" style="${pos(...LABELS[key])}" data-lore="${key}" title="What is told about ${esc(text)}">${esc(text)}</button>`;
  const red: Partial<Record<WorldParam, 'low' | 'high'>> = {};
  for (const p of E.WORLD_PARAMS) { const side = E.zone(state, p); if (side) red[p] = side; }
  const level = state.params.ambio >= config.ambio.boldCost ? 'ready' : state.params.ambio > 0 ? 'some' : 'none';
  // The picture of the world: Teo's map, its places, the season, and whatever is in the red.
  const built = monuments.map((m) => { const [x, y] = MONUMENT_SPOT[(m.year - 1) % MONUMENT_SPOT.length]; return { src: asImage(m.svg), x, y, w: 24, h: 20, title: `${m.name}: what the decision of year ${m.year} left standing` }; });
  const near: Partial<Record<WorldParam, 'low' | 'high'>> = {};
  for (const n of E.nearRed(state)) near[n.param] = n.side;
  const layers = [drawn ? drawMap({ season, red, near, ambio: level, presence: state.params.independence < config.redZones.independence.low + config.warning.margin }, hasArt, built) : plainMap(season)];
  if (drawn) layers.push(...Object.keys(REGIONS).map((k) => label(k, names.terrazones[k as keyof typeof names.terrazones])), label('ameron', names.rivals.ameron, 'far'), label('qinara', names.rivals.qinara, 'far'));
  // A parameter in the red is named on the map, at the place where it shows.
  for (const p of E.WORLD_PARAMS) {
    const side = red[p];
    if (!side) continue;
    const m = STATE_SPOT[p];
    layers.push(`<div class="place red ${hasArt(`state-${p}-${side}`) ? 'under' : ''}" style="${pos(m.x, m.y + (hasArt(`state-${p}-${side}`) ? 5 : -8))}" title="${esc(STANDING[`${p}:${side}`])}"><b>${P[p]} too ${side}</b></div>`);
  }

  for (const { param, side } of E.nearRed(state)) {
    const m = STATE_SPOT[param];
    const drawnHere = hasArt(`state-${param}-${side}-near`);
    layers.push(`<div class="place warn ${drawnHere ? 'under' : ''}" style="${pos(m.x, m.y + (drawnHere ? 5 : -8))}" title="Close to the red. If it gets worse, a crisis begins."><b>${NEAR[`${param}:${side}`]}${side === 'low' && seasonsLeft(state, param) ? `: ${seasonsLeft(state, param) === 1 ? 'one season left' : `${seasonsLeft(state, param)} seasons left`}` : ''}</b></div>`);
  }

  // The Feurians who want to talk stand on the map, in their own terrazone.
  // Each Feurian stands on a free spot of their own terrazone; when those are taken, on a free spot elsewhere;
  // only when every spot is taken do two stand side by side.
  const taken = new Set<string>();
  const allSpots = Object.values(REGIONS).flat();
  const spotFor = (region: string): [number, number] => {
    const free = (list: [number, number][]) => list.find(([x, y]) => !taken.has(`${x},${y}`));
    const s = free(REGIONS[region]) ?? free(allSpots);
    if (s) { taken.add(`${s[0]},${s[1]}`); return s; }
    const [x, y] = REGIONS[region][taken.size % REGIONS[region].length];
    taken.add(`${x},${y},${taken.size}`);
    return [x + 9 * ((taken.size % 3) - 1), y + 2];
  };
  const pin = (cls: string, attr: string, face: string, label: string, text: string, id: string, who = '') => {
    const region = regionOf(text, id);
    const [x, y] = spotFor(region);
    const figure = body(who);
    return figure ? `<button class="pin walker ${cls}" style="${pos(x, y)};--d:-${((x * 7 + y * 3) % 10) / 10}s" ${attr} title="${esc(label)}"><span class="pinbody">${figure}</span><span class="pinname">${esc(label.split(' ')[0])}</span></button>`
      : `<button class="pin ${cls}" style="${pos(x, y)}" ${attr} title="${esc(label)}"><span class="pinface">${face}</span><span class="pinname">${esc(label.split(' ')[0])}</span></button>`;
  };
  const c = state.content!;
  const pins = [
    ...E.offeredAmbitions(state).map((a) => pin(`ambitious ${selected?.id === a.id ? 'selected' : ''}`, `data-select="amb:${a.id}"`, portrait(a.content.person), a.content.person.split(',')[0], a.content.person + a.content.idea, a.id, a.content.person)),
    // Everyone who is waiting stands on the map; crisis and urgent letters choose their spot first.
    ...E.openTasks(state).sort((a, b) => Number(b.source.kind === 'crisis' || b.source.kind === 'event') - Number(a.source.kind === 'crisis' || a.source.kind === 'event')).map((t) => pin(`${t.source.kind === 'crisis' ? 'crisis' : t.source.kind === 'event' ? (isChance(t) ? 'chance' : 'event') : ''} ${selected?.id === t.id ? 'selected' : ''}`, `data-select="task:${t.id}"`, portrait(t.content.from ?? ''), (t.content.from ?? names.inhabitant).split(',')[0].replace(/^Captain /, ''),
      (t.source.kind === 'main' ? c.mainTasks[t.source.index].terrazones.join(' ') : '') + (t.content.from ?? '') + t.content.title, t.id, t.content.from ?? '')),
  ].join('');
  const decision = state.quarter === 4 && !state.turningPointChosen ? `<button class="pin decision" style="${pos(226, 58)}" data-overlay="decision"><span class="pinface">!</span><span class="pinname">The decision</span></button>` : '';
  const active = state.crises.filter((x) => x.status === 'active');
  const glow = active.length ? '<div class="crisisglow"></div>' : '';
  const banner = active.length ? `<div class="banner" title="Answer the crisis letters in time, or ${names.world} is lost">${img('ui-crisis-banner')}${img('icon-crisis', 'bell')}<span>Crisis: ${active.map((x) => esc(c.crises[`${x.param}:${x.side}`].title)).join(' · ')}. Answer before the end of ${when(Math.min(...active.map((x) => x.deadline)))}.</span></div>` : '';
  const folded = edition ? `<button class="paperbtn ${unread ? 'unread' : ''} ${banner ? 'lower' : ''}" data-overlay="paper" title="${esc(`${names.paper}: ${edition.headline}`)}">${img('icon-paper') || '<span class="sheet"><i></i><i></i><i></i></span>'}<span class="paperlabel">${unread ? 'New edition' : esc(names.paper)}</span></button>` : '';
  const info = `<button class="mutebtn aboutbtn ${banner ? 'lower' : ''}" data-overlay="about" title="Why we made this, and what ${esc(names.world)} really is">About</button>`;
  const mute = `<button class="mutebtn ${banner ? 'lower' : ''}" data-mute title="${isMuted() ? 'Sound is off: turn it on' : 'Sound is on: turn it off'}">${isMuted() ? 'Sound off' : 'Sound on'}</button>`;
  return `${layers.join('')}${stageGlows(!overlay && screen === 'play')}${glow}<div class="pins ${selected ? 'focus' : ''}">${pins}${decision}</div>${banner}${folded}${mute}${info}${conversations()}`;
}

function clockText(): string {
  const left = Math.max(0, state.clock.budget - state.clock.used);
  const time = realClock ? ` · ${Math.floor(Math.max(0, secondsLeft) / 60)}:${String(Math.max(0, Math.ceil(secondsLeft)) % 60).padStart(2, '0')}` : '';
  return `Time for <b>${left}</b> more conversation${left === 1 ? '' : 's'}${time}`;
}

function waitingHall(): string {
  const urgency = (t: TaskState) => (t.source.kind === 'crisis' ? 2 : t.source.kind === 'event' ? 1 : 0);
  const tasks = E.openTasks(state).sort((a, b) => urgency(b) - urgency(a));
  const amb = E.offeredAmbitions(state);
  const tp = state.quarter === 4 && !state.turningPointChosen;
  const slot = (kind: string, on: boolean, attr: string, face: string, name: string, line: string) => {
    const art = on ? 'ui-slot-selected' : kind === 'crisis' ? 'ui-slot-crisis' : kind === 'ambitious' ? 'ui-slot-ambitious' : 'ui-slot';
    return `<button class="slot ${kind} ${on ? 'selected' : ''}" ${attr} title="${esc(`${name}: ${line}`)}">${img(art, 'slotbg')}<span class="thumb">${face}</span><span class="who"><b>${esc(name)}</b><span>${esc(line)}</span></span></button>`;
  };
  const slots = [
    tp ? slot('decision', overlay === 'decision', 'data-overlay="decision"', '<span class="face">!</span>', 'The decision of the year', state.content!.turningPoint.title) : '',
    ...amb.map((a) => slot('ambitious', selected?.id === a.id, `data-select="amb:${a.id}"`, portrait(a.content.person), a.content.person.split(',')[0], a.known ? (a.reckless ? 'You heard: reckless' : 'You heard: sound') : 'Has a bold idea')),
    ...tasks.map((t) => slot(t.source.kind === 'crisis' ? 'crisis' : t.source.kind === 'event' ? (isChance(t) ? 'chance' : 'event') : '', selected?.id === t.id, `data-select="task:${t.id}"`, portrait(t.content.from ?? ''), (t.content.from ?? `A ${names.inhabitant}`).split(',')[0], (t.source.kind === 'event' ? (isChance(t) ? 'A chance: ' : 'Urgent: ') : '') + t.content.title)),
  ].filter(Boolean);
  return `<div class="slots ${slots.length > 5 ? 'more' : ''}">${slots.join('')}</div>${slots.length > 5 ? `<div class="moreslots">${slots.length - 5} more ↓</div>` : ''}`;
}

/** The limit of every season, shown on the map: how many conversations are left, and how many people are waiting. */
function conversations(): string {
  const waiting = E.openTasks(state).length + E.offeredAmbitions(state).length;
  const left = Math.max(0, state.clock.budget - state.clock.used);
  if (!waiting && !state.clock.budget) return '';
  const tokens = Array.from({ length: state.clock.budget }, (_, i) => `<span class="token ${i < left ? 'on' : ''}">${img('icon-conversation')}</span>`).join('');
  return `<div class="talks quiet" id="clock" data-left="${left}" title="${left} conversation${left === 1 ? '' : 's'} left this ${SEASON[state.quarter].toLowerCase()}. ${waiting} waiting."><div class="tokens">${tokens}</div></div>`;
}

function currentTask(): TaskState | undefined { return selected?.kind === 'task' ? E.openTasks(state).find((t) => t.id === selected!.id) : undefined; }
function currentAmbition(): AmbitionState | undefined { return selected?.kind === 'amb' ? E.offeredAmbitions(state).find((a) => a.id === selected!.id) : undefined; }

/** The walking figure of a character, for the map. Empty when there is none, so the round portrait is used. */
function body(who: string): string {
  const known = PEOPLE.find((p) => who.includes(p));
  const name = `body-${slug(known ?? who.split(',')[0])}`;
  if (!hasArt(name)) return '';
  return hasArt(`${name}-frame2`) ? `<img class="px f1" src="/art/${name}.svg" alt=""><img class="px f2" src="/art/${name}-frame2.svg" alt="">` : img(name);
}
/** What stands behind each ambitious Feurian until their own scene is drawn: their place, and the thing of their idea. */
const IDEA_SET: Record<string, string[]> = {
  ysolde: ['thing-drake', 'place-stables'], maud: ['place-harbour', 'unit-ship-feuria'], 'sela-brightwater': ['place-mine', 'thing-crystal'],
  'ansel-brook': ['place-windmills', 'thing-leyline'], 'tamsin-reed': ['place-harbour', 'thing-ember'], 'keth-arden': ['place-mine', 'thing-ember'],
  'petra-lind': ['place-harbour', 'unit-ship-feuria'], 'joss-marrow': ['place-watchtower', 'place-beacons'], 'idony-vale': ['place-academy-of-lutes', 'thing-crystal'],
  'berrin-holt': ['place-town-lowmere', 'banner-feuria'], 'lysa-thorne': ['place-academy-of-lutes', 'unit-wagon'], 'corin-ash': ['place-bridge', 'terrain-river'],
};
/**
 * While someone with a moment of their own is speaking, the map window shows it full size: an idea, a crisis, something that
 * just happened. Teo's scene when it exists; until then a stage built from pieces that do: the speaker large, in front of
 * their place (or of the state of the world they warn about), and the thing it is about.
 */
function sceneCard(): string {
  const t = currentTask(), a = currentAmbition();
  let art = '', cap = '', kind = '', who = '', back: string[] = [];
  if (a) {
    const key = slug(PEOPLE.find((p) => a.content.person.includes(p)) ?? a.content.person.split(',')[0]);
    art = `idea-${key}`; cap = `${a.content.person.split(',')[0]} has a bold idea`; kind = 'idea'; who = a.content.person; back = IDEA_SET[key] ?? ['place-square'];
  } else if (t?.source.kind === 'crisis') {
    const id = t.source.crisisId; const x = state.crises.find((k) => k.id === id);
    if (x) { art = `crisis-${x.param}-${x.side}`; cap = `Crisis: ${state.content!.crises[`${x.param}:${x.side}`].title}`; kind = 'crisis'; who = t.content.from ?? ''; back = [`state-${x.param}-${x.side}`]; }
  } else if (t?.source.kind === 'event') {
    const id = t.source.eventId; const ev = E.eventById(state, id);
    art = `event-${id}`; cap = ev?.title ?? ''; kind = ev?.opportunity ? 'chance' : 'event'; who = t.content.from ?? '';
    back = ev?.weak ? [`state-${ev.weak}-low`] : ['place-square'];
  }
  if (!kind) return '';
  const caption = `<span class="scenecap ${kind}">${esc(cap)}</span>`;
  if (hasArt(art)) return `<div class="scenecard">${img(art)}${caption}</div>`;
  // No scene drawn yet: a card over the dimmed map. Pictures are only ever scaled by whole numbers, so their pixels stay square.
  const sized = (name: string, maxW: number, maxH: number) => {
    const [w, h] = sizeOf(name);
    if (!w || !hasArt(name)) return '';
    const k = Math.max(1, Math.floor(Math.min(maxW / w, maxH / h)));
    return `<img class="px" src="/art/${name}.svg" alt="" style="width:calc(var(--s)*${w * k}px);height:calc(var(--s)*${h * k}px)">`;
  };
  const known = PEOPLE.find((p) => who.includes(p));
  const face = sized(`portrait-${slug(known ?? who.split(',')[0])}`, 128, 128) || `<span class="face">${esc(who.slice(0, 1))}</span>`;
  const label = { idea: 'A bold idea', crisis: 'Crisis', event: 'Word has come', chance: 'A chance' }[kind] ?? '';
  const props = back.map((n) => sized(n, 96, 56)).filter(Boolean).slice(0, 2).join('');
  return `<div class="scenecard stage ${kind}"><div class="stagecard"><div class="stageface">${face}</div>
    <div class="stagetext"><div class="kicker">${label}</div><h2>${esc(kind === 'idea' ? who.split(',')[0] : cap)}</h2><div class="sig">${esc(kind === 'idea' ? (who.split(',')[1] ?? '').trim() || 'with a bold idea' : `brought by ${who}`)}</div>${props ? `<div class="props">${props}</div>` : ''}</div></div></div>`;
}
function portraitWindow(): string {
  const t = currentTask(), a = currentAmbition();
  return t ? portrait(t.content.from ?? '') : a ? portrait(a.content.person) : '';
}

function letterPanel(): string {
  const t = currentTask(), a = currentAmbition();
  if (t) {
    const tag = belongs(t);
    const own = useSamples ? '' : ownRefusal ? `<p class="small down">${esc(ownRefusal)}</p>` : ownBusy ? `<p class="small muted ownnote">The Council's clerk is reading your order…</p>` : '';
    const noTime = state.clock.used >= state.clock.budget || timeUp ? `<p class="small warnc"><b>No time left this ${SEASON[state.quarter].toLowerCase()}.</b> End it to hear more.</p>` : '';
    return `<button class="later" data-select="" title="Leave this for later">Later ✕</button><h3>${esc(t.content.title)}</h3>${noTime}${own}<blockquote>${esc(t.content.text)}</blockquote><div class="sig">— ${esc(t.content.from ?? `a ${names.inhabitant}`)}</div>
      ${t.source.kind === 'crisis' ? `<p class="small down">A crisis letter: answer it in time.</p>` : ''}${isChance(t) ? `<p class="small up">A chance: it will not be offered twice.</p>` : t.source.kind === 'event' ? `<p class="small warnc">Urgent: unanswered, it costs more than either answer.</p>` : ''}${t.growth ? '<p class="small down">Left unanswered before: its price has gone up.</p>' : ''}`;
  }
  if (a) {
    const canTalk = state.clock.used < state.clock.budget && !timeUp;
    const left = state.clock.budget - state.clock.used;
    const needed = E.openTasks(state).length + E.offeredAmbitions(state).length;
    const heard = a.known ? `<p class="heard ${a.reckless ? 'down' : 'up'}"><b>What you heard:</b> ${esc((a.reckless ? a.content.ifReckless : a.content.ifSound) ?? (a.reckless ? 'The idea is reckless.' : 'The idea is sound.'))}</p>`
      : `<p class="small muted">You do not know yet whether the idea is sound or reckless. Asking around tells you. ${left > needed ? 'It uses a conversation; you have one to spare.' : 'It uses a conversation: one more letter goes unanswered.'}</p>`;
    return `<button class="later" data-select="" title="Leave this for later">Later ✕</button><h3>${esc(a.content.person)} has a bold${a.highRisk ? ', high-risk' : ''} idea</h3><blockquote>${esc(a.content.idea.replace(/^[^:“"]{0,45} says:\s*/i, '').replace(/^[“"]|[”"]$/g, ''))}</blockquote>${heard}
      <p class="small muted">If it works, ${P.ambio} rises, and ${P.ambio} holds back the tide.</p>`;
  }
  // Nobody is speaking: what just happened on the left, what is at stake this year on the right.
  const happened = last ? `<div class="happened"><h3>${esc(last.title)}</h3>${happenedBody()}</div>`
    : `<div class="happened"><p class="call">Who will you hear first?</p><p class="callsub">Choose someone on the map or in the hall.</p></div>`;
  return `${happened}<div class="stakes">${stakesList()}</div>`;
}

function commandPanel(): string {
  const canTalk = state.clock.used < state.clock.budget && !timeUp;
  const t = currentTask(), a = currentAmbition();
  const tp = state.quarter === 4 && !state.turningPointChosen;
  const well = (y: number, action: Action | null, label: string, off = false, note = '', h = 18, cls = '', sub = '') =>
    `<button class="cmd ${cls} ${off && action ? 'locked' : ''}" style="${inside(2, y, 112, h)}" ${action ? act(action) : ''} ${off || !action ? 'disabled' : ''} title="${esc(note || label)}"><span>${esc(label)}</span>${sub}</button>`;
  let wells = '';
  const arrows = (d: 'up' | 'down', size: string) => (d === 'up' ? '▲' : '▼').repeat(size === 'large' ? 3 : size === 'medium' ? 2 : 1);
  // With live generation there is a third way to answer: in the player's own words, in a row of its own under the two answers.
  const write = !!t && canTalk && !useSamples && hasGenerator;
  const tall = write ? 24 : 30;
  if (t && canTalk) wells = t.content.answers.map((ans, i) => {
    const refused = E.answerRefused(state, t, ans);
    const fx = E.effectiveEffects(t, ans).map((e) => `<i class="${e.dir}">${arrows(e.dir, e.size)}${P[e.param]}</i>`).join('');
    const prog = t.source.kind === 'main' && ans.progress === 'adds' ? '<i class="up">helps the trouble</i>' : t.source.kind === 'main' && ans.progress === 'takes' ? '<i class="down">trouble worse</i>' : '';
    return well(2 + i * (tall + 1), { type: 'answer', taskId: t.id, answer: ans.id }, ans.label, !canTalk || refused, refused ? `Refused: ${names.inhabitants} expect better than this` : !canTalk ? 'No time left this season' : '', tall, write ? 'tall three' : 'tall', `<span class="fx">${fx || '<i>no change</i>'}${prog}</span>`);
  }).join('') + (write ? `<div class="own" style="${inside(2, 52, 112, 12)}"><input data-own type="text" maxlength="240" placeholder="Or answer in your own words…" title="The Council's clerk reads what your order would cost. Nothing is free." value="${esc(ownDraft)}" ${ownBusy ? 'disabled' : ''}><button class="ownsend" data-ownsend ${ownBusy ? 'disabled' : ''} title="Send your own answer">${ownBusy ? '…' : '→'}</button></div>` : '');
  else if (a && canTalk) {
    const backNote = `Costs ${P.orbs.toLowerCase()}. If it works, ${names.world} gains ${P.ambio}, and ${P.ambio} holds back the tide.`;
    const awayNote = a.known && a.reckless ? 'You know the idea is reckless' : 'They may take the idea elsewhere';
    // Until the player has asked around, asking is a choice of its own, beside backing and turning away.
    const pct = Math.round(E.rollOdds(state, a) * 100);
    const sub = (t: string, cls = '') => `<span class="fx"><i class="${cls}">${t}</i></span>`;
    wells = a.known
      ? well(2, { type: 'back', ambitionId: a.id }, a.reckless ? 'Back it anyway' : 'Back the idea', !canTalk, backNote, 30, 'tall', sub(a.reckless ? 'it will do damage' : `works ${pct} in 100 · ▼${P.orbs}`, a.reckless ? 'down' : 'up'))
        + well(33, { type: 'turnAway', ambitionId: a.id }, 'Turn them away', !canTalk, awayNote, 30, 'tall', sub(a.reckless ? 'costs nothing' : `they leave · ▼${P.independence}`, a.reckless ? 'up' : 'down'))
      : well(2, { type: 'askAround', ambitionId: a.id }, 'Ask around first', !canTalk, 'You hear whether the idea is sound or reckless. Uses a conversation.', 20, 'tall', sub('uses a conversation'))
        + well(23, { type: 'back', ambitionId: a.id }, 'Back it blind', !canTalk, backNote, 20, 'tall', sub(`about ${Math.round(pct * (1 - config.odds.recklessShare))} in 100 · ▼${P.orbs}`))
        + well(44, { type: 'turnAway', ambitionId: a.id }, 'Turn them away', !canTalk, awayNote, 20, 'tall', sub(`they leave · ▼${P.independence}`, 'down'));
    return wells;
  }
  else wells = '';
  const sockets = [1, 2, 3, 4].map((q, i) => `<span class="socket ${q === state.quarter ? 'now' : q < state.quarter ? 'past' : ''}" style="${inside(2 + 16 * i, 45, 16, 16)}" title="${SEASON[q]}${q === state.quarter ? ' (now)' : ''}">${img(q === state.quarter ? 'ui-season-now' : 'ui-season-socket') || SEASON[q][0]}</span>`).join('');
  const open = E.openTasks(state).length;
  const left = state.clock.budget - state.clock.used;
  const note = tp ? 'Answer the decision of the year first' : open ? `${open} will go unanswered: ${P.people} ${num(-config.effectSizes[config.openTask.peoplePerQuarter])} each, and their price goes up` : 'Everyone has been heard';
  const ready = !tp && (left <= 0 || open + E.offeredAmbitions(state).length === 0);
  if (t && canTalk) return wells; // reading a letter: the answers take the whole panel; "Later" in the letter goes back
  return `${wells}${sockets}<button class="cmd end ${ready ? 'ready' : ''}" style="${inside(68, 44, 46, 18)}" ${act({ type: 'endQuarter' })} ${tp ? 'disabled' : ''} title="${esc(note)}"><span>End ${SEASON[state.quarter].toLowerCase()} →</span></button>`;
}
/** A position inside a panel, in the pixels of the frame. */
const inside = (x: number, y: number, w: number, h: number) => `position:absolute;${at(x, y, w, h)}`;

// ---------- the scroll laid over the map ----------
function decisionScroll(): string {
  const tp = state.content!.turningPoint;
  const lock = E.boldLock(state);
  const why = lock.map((l) => (l === 'ambio' ? `${names.world} lacks the ${P.ambio.toLowerCase()} for it: it needs ${config.ambio.boldCost} ${P.ambio}, and has ${state.params.ambio}` : `the ${names.zones} do not hold together: ${P.unity} is too low`)).join(', and ');
  const won = state.mains.filter((m) => m.result).length;
  const ground = won === 2 ? 'Both of this year\'s great troubles turned out well.' : won === 1 ? 'One of this year\'s great troubles turned out well, the other went wrong.' : 'Both of this year\'s great troubles went wrong.';
  const option = (action: Action, label: string, text: string, note: string, off: boolean) => `<button class="opt" ${act(action)} ${off ? 'disabled' : ''}><b>${esc(label)}</b><span class="fx">${esc(text)}</span>${note ? `<span class="fx">${note}</span>` : ''}</button>`;
  return `${img(`tp${state.year}-scene`, 'card')}<h1>${esc(tp.title)}</h1><p>${esc(tp.text)}</p><p class="small muted">${ground} This is the decision of the year: it must be answered before autumn ends.</p>
    ${option({ type: 'turningPoint', choice: 'bold' }, tp.bold.label, tp.bold.text ?? '', lock.length ? `<i class="down">Not possible: ${why}.</i>` : `<i>takes ${config.ambio.boldCost} ${P.ambio}</i>`, lock.length > 0)}
    ${tp.safe.map((v) => option({ type: 'turningPoint', choice: v.id }, v.label, v.text ?? '', '', false)).join('')}
    <p><button class="link" data-overlay="">Not yet: back to the map</button></p>`;
}
function stakesScroll(): string {
  const rows = ([...E.WORLD_PARAMS, 'ambio'] as Param[]).map((p) => {
    const side = p === 'ambio' ? null : E.zone(state, p as WorldParam);
    const z = p === 'ambio' ? null : config.redZones[p as WorldParam];
    return `<div class="param ${side ? 'red' : ''}"><div class="row"><span class="pname">${img(`icon-${p}`)}${P[p]}</span><span>${state.params[p]}</span></div>
      ${z ? (hasArt('ui-meter') ? `<div class="meter">${img('ui-meter')}<span class="mk" style="left:${1.8 + state.params[p] * 0.964}%">${img('ui-meter-marker')}</span></div>` : `<div class="bar"><span class="zone" style="left:0;width:${z.low}%"></span><span class="zone" style="left:${z.high}%;right:0"></span><span class="fill" style="width:${state.params[p]}%"></span></div>`) : ''}
      <div class="small ${side ? 'down' : 'muted'}">${side ? `Too ${side}. ${esc(STANDING[`${p}:${side}`])}` : esc(ABOUT[p])}</div></div>`;
  }).join('');
  return `${yearPanel()}<h3 class="sub">The state of ${names.world}</h3><p class="small muted">Balance is the goal. Keep each of the six out of the red, at both ends: a red one starts a crisis.</p><div class="params">${rows}</div>
    <details><summary>Everything that happened so far</summary><div class="log">${log.join('')}</div></details>
    <details><summary>For testing: what the story generator would receive</summary><p class="small">Content of this year: ${esc(source)}</p><pre>${esc(JSON.stringify({ seed, ...E.scenarioContext(state) }, null, 2))}</pre></details>
    <div class="actions"><button class="primary" data-overlay="">Back to the map</button></div>`;
}
function editionScroll(): string {
  const e = edition!;
  const ps = (list: string[]) => list.filter(Boolean).map((t) => `<p>${esc(t)}</p>`).join('');
  const rows = e.exchange.map(([p, v, d]) => `<tr><td>${P[p]}</td><td class="n">${v}</td><td class="n ${d > 0 ? 'rise' : d < 0 ? 'fall' : ''}">${d > 0 ? `▲ ${d}` : d < 0 ? `▼ ${-d}` : '–'}</td></tr>`).join('');
  // Until pictures can be made for each edition, the front page carries the map of Feuria, printed in ink.
  const own = e.images.map((n) => img(n)).find(Boolean);
  const picture = own || (e.drawn ? `<img class="px drawn" src="${asImage(e.drawn)}" alt="">` : e.drawing ? '<span class="atwork"></span>' : img('world-base'));
  const caption = own || e.drawn ? 'From our engraver' : e.drawing ? 'Our engraver is still at work' : `${names.world} this ${SEASON[e.quarter].toLowerCase()}, from the Council's own chart`;
  const figure = picture ? `<figure class="engraving">${picture}<figcaption>${caption}</figcaption></figure>` : '';
  const [first, ...rest] = names.paper.split(' ');
  const lastWord = rest.pop() ?? '';
  if (e.printing) return `<article class="paper edition">
    <header class="mast"><div class="ears"><span>No. ${e.no}</span><span>Price: one orb</span></div>
      <h1><span>${esc([first, ...rest].join(' '))}</span>${img('paper-emblem', 'emblem')}<span>${esc(lastWord)}</span></h1>
      <div class="dateline"><span>${SEASON[e.quarter]} edition</span><span class="motto">${esc(names.paperMotto)}</span><span>Year ${e.year} of the outsider</span></div></header>
    <div class="printing"><p class="presses">The presses are running…</p><p>This season's edition is being set. It will be with you in a moment.</p></div></article>`;
  return `<article class="paper edition">
    <header class="mast"><div class="ears"><span>No. ${e.no}</span><span>Price: one orb</span></div>
      <h1><span>${esc([first, ...rest].join(' '))}</span>${img('paper-emblem', 'emblem')}<span>${esc(lastWord)}</span></h1>
      <div class="dateline"><span>${SEASON[e.quarter]} edition</span><span class="motto">${esc(names.paperMotto)}</span><span>Year ${e.year} of the outsider</span></div></header>
    <div class="front">
      <section class="story"><h2 class="headline">${esc(e.headline)}</h2>${e.kicker ? `<p class="subhead">${esc(e.kicker)}</p>` : ''}
        <div class="byline">From our Council correspondent</div>
        <div class="article">${figure}${ps(e.article)}</div></section>
      <aside class="side">
        <section><h3>The Exchange</h3><table class="prices">${rows}</table></section>
        <section><h3>Beyond the borders</h3><p>${esc(e.beyond)}</p></section>
        ${e.voice.quote ? `<section><h3>Overheard</h3><blockquote>${esc(e.voice.quote)}</blockquote><div class="sig">— ${esc(e.voice.who)}</div></section>` : ''}
      </aside>
      <section class="briefs"><h3>In brief</h3><div class="briefcols">
        ${e.briefs.filter((b) => b.text).map((b) => `<div><h4>${esc(b.headline)}</h4><p>${esc(b.text)}</p></div>`).join('')}
        <div><h4>Before the Council</h4>${ps(e.council)}</div>
        ${e.notice ? `<div><h4>Notices</h4><p class="notice">${esc(e.notice)}</p></div>` : ''}</div></section>
    </div>
    <footer class="fold"><button class="primary" data-overlay="">${yearTurns ? 'Put the paper down: on to the next year →' : freshEdition ? `Put the paper down: on to ${SEASON[state.quarter].toLowerCase()} →` : 'Put the paper down'}</button></footer></article>`;
}
function reportScroll(): string {
  if (!last) return '';
  const body = `${reportImages.map((n) => img(n, 'card')).join('')}<h1>${esc(last.title)}</h1>${happenedBody()}
    <div class="actions"><button class="primary" data-overlay="">Continue →</button></div>`;
  // Backing an idea is the one roll of the game: the orb turns for a moment before the answer is shown.
  if (!last.roll) return body;
  const r = last.roll;
  return `<div class="roll">${img('thing-orb', 'spin') || '<span class="spin dot"></span>'}<p>${r.blind ? `Backed blind: it may be reckless. If it is sound, it works ${r.pct} times in 100.` : `A sound idea works ${r.pct} times in 100.`}</p></div><div class="rolled">${body}</div>`;
}

/** The pictures shown with what is told about a land: its banner and what it is known for. */
const LORE_ART: Record<string, string[]> = {
  hartmark: ['banner-hartmark', 'place-town-hartmark', 'thing-drake', 'place-stables'],
  franiona: ['banner-franiona', 'place-town-franiona', 'place-windmills'],
  lowmere: ['banner-lowmere', 'place-town-lowmere', 'place-academy-of-lutes', 'place-watchtower'],
  ameron: ['thing-banner-ameron', 'place-port-ameron', 'unit-ship-ameron'],
  qinara: ['thing-banner-qinara', 'place-port-qinara', 'unit-ship-qinara'],
};
/**
 * The whole screen is 480 x 270 frame pixels, scaled by --s. It always fits the window: in quarter steps while there is
 * room (pixels stay even), and below 1.5 exactly as much as fits, so the frame is never cut off at any window shape.
 */
function fit(): void {
  const w = document.documentElement.clientWidth || window.innerWidth, h = document.documentElement.clientHeight || window.innerHeight;
  if (!w || !h) return; // a hidden page: keep the last scale
  const exact = Math.min(w / 480, h / 270);
  const s = exact >= 1.5 ? Math.floor(exact * 4) / 4 : Math.max(0.6, Math.floor(exact * 100) / 100);
  if (getComputedStyle(document.documentElement).getPropertyValue('--s').trim() !== String(s)) document.documentElement.style.setProperty('--s', String(s));
}

/** Which music fits what is on screen: tense while something is in the red or a crisis runs, and when Feuria is lost. */
function moodNow(): 'calm' | 'tense' {
  if (state.ended) return state.ended.kind === 'lost' || state.ended.type === 'outOfBalance' ? 'tense' : 'calm';
  if (screen !== 'play' && screen !== 'scene') return 'calm';
  return state.crises.some((c) => c.status === 'active') || E.redZones(state).length > 0 || E.nearRed(state).length >= 3 ? 'tense' : 'calm';
}
// The narrator speaks twice: the briefing, and the headline of each newspaper as it is opened. Nothing else, to keep the cost down.
const BRIEFING_WORDS = briefing.paragraphs.join('\n\n'); // a blank line between paragraphs: the narrator pauses there
let briefingTold: 'no' | 'trying' | 'yes' = 'no';
// A browser only lets sound start after a click. So the game opens on its title with one button: that click lets the narrator begin.
let entered = false;
let headlineSaid = '';
function tellBriefing(): void {
  if (briefingTold !== 'no' || screen !== 'briefing') return;
  briefingTold = 'trying';
  void narrator.say(BRIEFING_WORDS, 'briefing').then((ok) => { briefingTold = ok ? 'yes' : 'no'; if (ok) entered = true; if (screen === 'briefing') render(); else if (!headlineSaid) narrator.stop(); }); // the player has moved on: the telling stops
}
function narrate(): void {
  if (screen !== 'briefing' && briefingTold !== 'no' && !headlineSaid && narrator.speaking()) { narrator.stop(); } // the story goes on: the briefing stops
  // a newspaper that is open and finished: its headline is read out, once
  const open = overlay === 'paper' && edition && !edition.printing ? `e:${edition.id}:${edition.headline}` : screen === 'ended' && paper ? `p:${paper.headline}` : '';
  if (open && open !== headlineSaid) { headlineSaid = open; void narrator.say(open.startsWith('e:') ? edition!.headline : paper!.headline, 'headline'); }
}
/** The logo on the start screen: Teo's eight frames stacked, each shown for 110 ms in turn (CSS only, see .logo). */
const LOGO_FRAMES = ['ui-title-orbs', ...[2, 3, 4, 5, 6, 7, 8].map((f) => `ui-title-orbs-frame${f}`)];
function logo(): string {
  if (!hasArt(LOGO_FRAMES[0])) return '';
  const frames = LOGO_FRAMES.filter(hasArt);
  return `<div class="logo" role="img" aria-label="${esc(names.world)}" style="--n:${frames.length}">${frames.map((f, k) => `<img class="px" src="/art/${f}.svg" alt="" style="--k:${k}">`).join('')}</div>`;
}

let drawn = false; // false while the loading screen is up
// All pictures arrive in one download while the loading screen is up, and are kept in memory. What is drawn points at those copies,
// so no picture is fetched one by one afterwards. If the pack could not be had, the addresses are left as they are and the browser fetches each.
const inMemory = new Map<string, string>();
const withArt = (html: string) => (inMemory.size ? html.replace(/\/art\/([A-Za-z0-9-]+)\.svg/g, (whole, name) => inMemory.get(name) ?? whole) : html);
function render(): void {
  if (!drawn) return; // still loading: nothing of the game is drawn yet
  music.set(moodNow());
  narrate();
  fit();
  const page = document.getElementById('app')!;
  const app = { set innerHTML(html: string) { page.innerHTML = withArt(html); } }; // pictures come from the pack that was loaded at the start
  if (screen === 'ended' || screen === 'yearDone') {
    const e = state.ended;
    const lost = e?.kind === 'lost';
    const ps = (list: string[]) => list.map((t) => `<p>${esc(t)}</p>`).join('');
    const [first, ...rest] = names.paper.split(' ');
    const lastWord = rest.pop() ?? '';
    const emblem = img('paper-emblem', 'emblem');
    const mast = `<header class="mast"><h1><span>${esc([first, ...rest].join(' '))}</span>${emblem}<span>${esc(lastWord)}</span></h1>
      <div class="dateline"><span>${lost ? 'Special edition' : 'Final edition'}</span><span class="motto">${esc(names.paperMotto)}</span><span>${lost ? `Year ${e.year}, ${SEASON[e.quarter].toLowerCase()}` : 'After the fourth year'} · One orb</span></div></header>`;
    const picture = e?.kind === 'final' ? img(`paper-${({ balanceThroughAmbition: 'balance', stoodStill: 'stood-still', spent: 'spent', overreached: 'overreached', heldForNow: 'spent', outOfBalance: 'out-of-balance' })[e.type]}`, 'frontpage')
      : lost ? img(`crisis-${e.param}-${e.side}`, 'frontpage ink') : '';
    const body = !paper
      ? `<section class="lead"><h2 class="headline">The presses are running…</h2><p class="article">The last edition is being written from everything that happened.</p></section>`
      : `<section class="lead"><h2 class="headline">${esc(paper.headline)}</h2><p class="subhead">${esc(paper.subhead)}</p>${picture}<div class="article">${ps(paper.lead)}</div></section>
        <div class="cols">
          ${paper.years.length ? `<section><h3>The years in brief</h3>${ps(paper.years)}</section>` : ''}
          ${paper.voices.length ? `<section><h3>Voices from the ${names.zones}</h3>${paper.voices.map((v) => `<blockquote>${esc(v.quote)}</blockquote><div class="sig">— ${esc(v.who)}</div>`).join('')}</section>` : ''}
          ${paper.beyond ? `<section><h3>News from beyond the borders</h3><p>${esc(paper.beyond)}</p></section>` : ''}
          ${paper.notice ? `<section><h3>Notices</h3><p>${esc(paper.notice)}</p></section>` : ''}
        </div>
        ${paper.editorial.length ? `<section class="editorial"><h3>The verdict of this paper</h3>${ps(paper.editorial)}</section>` : ''}
        <section class="editorial wisefarewell"><h3>${esc(wiseFarewell.title)}</h3>${img('paper-reveal', 'reveal')}${ps(wiseFarewell.paragraphs)}</section>`;
    const type = e?.kind === 'final' ? e.type : lost ? `lost, ${e.param} too ${e.side}` : '';
    app.innerHTML = `<div class="page"><article class="paper">${mast}${body}</article>
      <div class="after"><button class="primary" data-start>Play again</button>${endingShare || endingCompare ? `<span class="small record">${esc([endingShare, endingCompare].filter(Boolean).join(' '))}</span> ` : ''}<span class="muted small">For testing: ending type “${type}”, path ${E.pathCode(state) || 'none'}, paper: ${esc(paperNote)}.</span></div>
      <details class="after"><summary>Everything that happened</summary><div class="log">${log.join('')}</div></details></div>`;
    return;
  }
  let scroll = '';
  const mast = `${logo() || img('ui-title', 'title')}${hasArt('ui-title-orbs') || hasArt('ui-title') ? '' : `<h1>${esc(briefing.title)}</h1>`}`;
  const aboutScroll = () => `<h1>${esc(about.title)}</h1><p class="spoiler">${esc(about.spoiler)}</p>${about.sections.map((sec, k) => `<h3 class="sub">${esc(sec.head)}</h3>${k === 0 ? `<figure class="makers"><span class="pxframe"><img src="${about.photo.src}" alt="${esc(about.photo.caption)}"></span><figcaption>${esc(about.photo.caption)}</figcaption></figure>` : ''}${sec.paragraphs.map((p) => `<p>${esc(p)}</p>`).join('')}`).join('')}<p class="logiclink"><a href="${about.logic.href}" target="_blank" rel="noopener">${esc(about.logic.text)} →</a></p>
      <div class="actions"><button class="primary" data-overlay="">${screen === 'briefing' ? 'Back' : 'Back to the map'}</button></div>`;
  if (overlay === 'about' && (screen === 'briefing' || screen === 'play')) scroll = aboutScroll();
  else if (screen === 'briefing' && !entered) scroll = `${mast}<p class="enterline">A story of four years, told with sound.</p>
      <div class="actions"><button class="link" data-overlay="about" title="Why we made this, and what it really is">About</button> <button class="primary" data-enter>Enter ${esc(names.world)} →</button></div>`;
  else if (screen === 'briefing') scroll = `${mast}${briefing.paragraphs.map((p) => `<p>${esc(p)}</p>`).join('')}
      <div class="actions">${briefingTold !== 'no' || isMuted() ? '' : `<button class="link" data-tell title="Hear the briefing told">▶ Hear it told</button> `}<button class="primary" data-start>${esc(briefing.accept)} →</button></div>`;
  else if (screen === 'loading') scroll = `<h1>The year turns…</h1><p class="muted">The story of this year is being written from everything that happened before it. Time stands still while you wait.</p>`;
  else if (screen === 'scene') {
    const intro = state.content!.intro ?? { title: `Year ${state.year}`, paragraphs: ['A new year begins.'] };
    const prev = state.path[state.path.length - 1];
    const recap = prev && last ? `<div class="recap"><b>How year ${prev.year} ended.</b> ${last.lines.map((l) => `<div>${l}</div>`).join('')}</div>` : '';
    scroll = `${recap}${img(`year-${state.year}`, 'card')}<h1>${esc(intro.title)}</h1>${intro.paragraphs.map((p) => `<p>${esc(p)}</p>`).join('')}<div class="actions"><button class="primary" data-go>Begin the year →</button></div>`;
  } else if (overlay === 'decision' && state.quarter === 4 && !state.turningPointChosen) scroll = decisionScroll();
  else if (overlay === 'stakes') scroll = stakesScroll();
  else if (overlay === 'lore' && lore[loreKey]) scroll = `<div class="loreart">${(LORE_ART[loreKey] ?? []).filter(hasArt).map((n) => { const [w, h] = sizeOf(n); const k = h > 30 ? 0.7 : 1.4; return `<img class="px" src="/art/${n}.svg" alt="" style="width:calc(var(--s)*${(w * k).toFixed(1)}px);height:calc(var(--s)*${(h * k).toFixed(1)}px)">`; }).join('')}</div><h1>${esc(lore[loreKey].title)}</h1><p class="small muted">What is told about it. Little of it is certain.</p>${lore[loreKey].paragraphs.map((t) => `<p>${esc(t)}</p>`).join('')}<div class="actions"><button class="primary" data-overlay="">Back to the map</button></div>`;
  else if (overlay === 'paper' && edition) scroll = editionScroll();
  else if (overlay === 'report') scroll = reportScroll();
  const playing = state.phase === 'quarter';
  const speaking = playing && (currentTask() || currentAmbition());
  const framed = hasArt('ui-frame');
  const skin = ['ui-button', 'ui-button-hover', 'ui-button-pressed', 'ui-button-locked'].filter(hasArt).map((n) => `--${n}:url(/art/${n}.svg)`).join(';');
  redrawing = true;
  app.innerHTML = `<div id="stage" class="${framed ? 'framed' : 'plain'}" style="${skin}">
    <div class="map" style="${at(4, 20, 320, 180)}">${playing ? worldView() : img('world-base')}${playing && speaking ? sceneCard() : ''}</div>
    <div class="portrait ${speaking ? '' : 'empty'}" style="${at(4, 205, 64, 64)}">${speaking ? portraitWindow() : img('thing-letter', 'waiting') || '<span class="face">…</span>'}</div>
    ${img('ui-frame', 'frame')}
    <div class="bar" style="${at(0, 0, 480, 16)}">${playing ? resourceBar() : `<div class="res date" style="${at(366, 1, 112, 14)}"><b>${names.world}</b></div>`}</div>
    <div class="hall" style="${at(332, 22, 146, 176)}">${playing ? waitingHall() : ''}</div>
    <div class="letterpanel ${speaking ? '' : 'idle'}" style="${at(77, 209, 274, 56)}">${playing ? letterPanel() : ''}</div>
    <div class="command" style="${at(360, 204, 116, 66)}">${playing ? commandPanel() : ''}</div>
    ${overlay === 'wise' && wiseCard ? wisePanel() : ''}
    ${scroll ? (scroll.includes('class="paper edition"')
      ? `<div class="scroll newsstand" style="${at(40, 4, 400, 262)}">${scroll}</div>`
      : `<div class="scroll ${hasArt('ui-scroll') ? 'drawn' : ''}" style="${at(40, 15, 400, 240)}">${img('ui-scroll', 'scrollbg')}<div class="scrolltext">${scroll}</div></div>`) : ''}</div>`;
  redrawing = false;
  keepTyping();
}

// Typing an answer: the page is redrawn often, so what is typed is kept here and put back, with the cursor, after each redraw.
document.addEventListener('input', (ev) => { const el = ev.target as HTMLInputElement; if (el?.dataset?.own !== undefined) { ownDraft = el.value; if (ownRefusal) ownRefusal = ''; } });
document.addEventListener('keydown', (ev) => { const el = ev.target as HTMLInputElement; if (el?.dataset?.own !== undefined && (ev as KeyboardEvent).key === 'Enter') { ev.preventDefault(); submitOwn(); } });
document.addEventListener('focusin', (ev) => { if ((ev.target as HTMLElement)?.dataset?.own !== undefined) ownFocus = true; });
document.addEventListener('focusout', (ev) => { if ((ev.target as HTMLElement)?.dataset?.own !== undefined && !redrawing) ownFocus = false; });
let redrawing = false;
function keepTyping(): void {
  if (!ownFocus || typeof document.querySelector !== 'function') return;
  const el = document.querySelector('[data-own]') as HTMLInputElement | null;
  if (el && !el.disabled) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
}
document.addEventListener('click', (ev) => {
  const el = (ev.target as HTMLElement).closest('[data-lore],[data-mute],[data-start],[data-go],[data-act],[data-select],[data-overlay],[data-tell],[data-enter],[data-ownsend],[data-bootgo]') as HTMLButtonElement | null;
  if (!el || el.disabled) return;
  if (el.hasAttribute('data-mute')) { toggleMuted(); return render(); }
  if (el.hasAttribute('data-bootgo')) return first();
  if (el.hasAttribute('data-ownsend')) return submitOwn();
  if (el.hasAttribute('data-tell')) { briefingTold = 'no'; tellBriefing(); return; }
  if (el.hasAttribute('data-enter')) { entered = true; sfx.click(); tellBriefing(); return render(); }
  if (el.dataset.lore) { loreKey = el.dataset.lore; overlay = 'lore'; sfx.paper(); return render(); }
  if (el.hasAttribute('data-start')) { sfx.click(); start(); }
  else if (el.hasAttribute('data-go')) { sfx.click(); screen = 'play'; render(); }
  else if (el.dataset.act) dispatch(JSON.parse(el.dataset.act));
  else if (el.dataset.select !== undefined) { const [kind, ...id] = el.dataset.select.split(':'); selected = kind && selected?.id !== id.join(':') ? { kind: kind as 'task' | 'amb', id: id.join(':') } : null; overlay = null; (selected ? sfx.select : sfx.back)(); render(); }
  else if (el.dataset.overlay !== undefined) {
    const wasPaper = overlay === 'paper';
    overlay = (el.dataset.overlay || null) as typeof overlay;
    (overlay === 'paper' || wasPaper ? sfx.paper : sfx.click)();
    if (overlay === 'paper') { unread = false; }
    if (!overlay) freshEdition = false;
    if (!overlay && wasPaper && wisePending && wiseCard) {
      wisePending = false; overlay = 'wise'; wiseOpenedAt = Date.now();
      const card = wiseCard;
      if (!card.final) setTimeout(() => card.settle?.(), 6000); // at most six seconds on screen before the written words take its place
      return render();
    }
    if (!overlay && yearTurns) { yearTurns = false; return void beginYear(); }
    render();
  }
});
window.addEventListener?.('resize', fit);
// Escape closes a letter, or the scroll laid over the map.
window.addEventListener?.('keydown', (ev) => { if (ev.key !== 'Escape') return; if (overlay && overlay !== 'paper') { overlay = null; render(); } else if (selected) { selected = null; render(); } });
// The window event does not fire for every change of size (a side pane opening, a zoom): watch the page itself too.
if (typeof ResizeObserver !== 'undefined') new ResizeObserver(fit).observe(document.documentElement);
window.visualViewport?.addEventListener('resize', fit);

// Optional real-time clock (?clock). When it runs out, the season ends by itself.
setInterval(() => {
  if (!realClock || screen !== 'play' || timeUp || overlay) return;
  secondsLeft -= 0.25;
  if (secondsLeft <= 0) {
    timeUp = true;
    if (state.quarter < 4 || state.turningPointChosen) return dispatch({ type: 'endQuarter' });
    return render();
  }
  const c = document.getElementById('clock');
  if (c) c.innerHTML = clockText();
}, 250);

fit();
void requestYear(state); // start writing year 1 while the player reads the briefing
narrator.prepare(BRIEFING_WORDS, 'briefing'); // and have the narrator's recording ready
// A browser lets sound start only after a click: the first click anywhere on the briefing starts the telling.
document.addEventListener('pointerdown', () => { if (screen === 'briefing' && entered) tellBriefing(); }, { once: false });
tellBriefing(); // some browsers allow it straight away; then the title is skipped
// ---------- loading: nothing of the game is drawn until its pictures are there ----------
// On a slow connection the page used to draw itself before its art arrived. Now a loading screen stays up while the list of
// pictures is fetched and the ones the first screens need are loaded: first the logo, which then plays on the loading screen itself.
const first = () => { if (!drawn) { drawn = true; render(); } };
// The loading screen is empty until the logo's own frames are there. Then the logo fades in, and after it the bar.
// A fast load is held back on purpose: the logo is on screen for at least BOOT.least, and the bar fills over that time.
const BOOT = { logoFade: 900, barAfter: 1000, barFade: 600, least: 4500, wayOut: 7000 }; // milliseconds
const bootSince = Date.now();
let bootShown = '', bootBuilt = '';
let logoAt = 0; // when the logo appeared; 0 while it is not there yet
let bootReal = 0; // how much has really arrived, 0 to 1
const boot = (done: number, total: number, logoReady: boolean) => {
  bootReal = total ? Math.min(1, done / total) : 0;
  if (logoReady && !logoAt) logoAt = Date.now();
  paintBoot();
};
function paintBoot(): void {
  if (drawn) return;
  const now = Date.now();
  const frames = logoAt ? LOGO_FRAMES.filter(hasArt) : [];
  const age = now - logoAt;
  // the bar shows what has arrived, but never runs ahead of the time the logo is given
  const pct = frames.length ? Math.round(100 * Math.max(0, Math.min(bootReal, (age - BOOT.barAfter) / (BOOT.least - BOOT.barAfter - 500)))) : 0;
  const impatient = now - bootSince > BOOT.wayOut;
  const built = `${frames.length}${impatient}`;
  if (`${built}${pct}` === bootShown) return;
  bootShown = `${built}${pct}`;
  const app = document.getElementById('app')!;
  const fill = built === bootBuilt ? (app as any).querySelector?.('.bootbar i') : null;
  if (fill) { fill.style.width = `${pct}%`; return; } // only the bar moves: the logo keeps playing undisturbed
  bootBuilt = built;
  const go = impatient ? '<button class="bootgo" data-bootgo>Start now</button>' : '';
  app.innerHTML = frames.length
    ? `<div class="boot"><div class="logo" style="--n:${frames.length};animation-delay:-${age}ms">${frames.map((f, k) => `<img class="px" src="/art/${f}.svg" alt="" style="--k:${k}">`).join('')}</div><div class="bootbar" style="animation-delay:${BOOT.barAfter - age}ms"><i style="width:${pct}%"></i></div><p style="animation-delay:${BOOT.barAfter - age}ms">Unrolling the map…</p>${go}</div>`
    : `<div class="boot">${go}</div>`;
}
/** Loading is over. If the logo has not had its time yet, the game waits for it. */
const finish = () => {
  if (drawn) return;
  if (!logoAt && LOGO_FRAMES.some(hasArt)) logoAt = Date.now(); // it all came at once: the logo still gets its moment
  bootReal = 1;
  paintBoot();
  setTimeout(first, logoAt ? Math.max(0, logoAt + BOOT.least - Date.now()) : 0);
};
// what the title, the briefing and the first season show; everything else (scenes of later years, crises, troubles) loads when it is needed
const NEEDED = /^(ui-|icon-|world-base|terrain-|place-|unit-|banner-|ambio-|season-|state-|presence-|portrait-|body-|thing-|paper-emblem|year-1$)/;
function preload(list: string[]): Promise<void> {
  if (typeof Image === 'undefined') return Promise.resolve(); // no browser: nothing to load
  const wanted = list.filter((n) => NEEDED.test(n));
  const logo = LOGO_FRAMES.filter((n) => list.includes(n));
  const rest = wanted.filter((n) => !logo.includes(n));
  const load = (n: string) => new Promise<void>((ok) => { const im = new Image(); im.onload = im.onerror = () => ok(); im.src = `/art/${n}.svg`; });
  let done = 0, logoReady = false;
  const total = wanted.length;
  boot(0, total, false);
  return Promise.all(logo.map(load)).then(() => { logoReady = true; done += logo.length; boot(done, total, true); })
    .then(() => Promise.race([
      Promise.all(rest.map((n) => load(n).then(() => { done++; if (done % 8 === 0 || done === total) boot(done, total, logoReady); }))).then(() => undefined),
      new Promise<void>((r) => setTimeout(r, 25000)), // a very slow line: start anyway, the rest keeps arriving
    ]));
}
/** Fetches every picture in one download, showing how far along it is, and keeps each as a copy in memory. False if that did not work. */
async function loadPack(list: string[]): Promise<boolean> {
  if (typeof Blob === 'undefined' || typeof URL === 'undefined' || !URL.createObjectURL || typeof Image === 'undefined') return false;
  try {
    const stop = new AbortController();
    let alive = Date.now();
    const watch = setInterval(() => { if (Date.now() - alive > 8000) stop.abort(); }, 1000); // no byte for eight seconds: give up on the pack
    try {
    const res = await fetch('/api/artpack', { signal: stop.signal });
    if (!res.ok || !res.body) return false;
    const full = Number(res.headers.get('X-Full-Size')) || 12_000_000;
    // the logo's own frames are small: fetched beside the pack, so the logo can already play while the rest comes in
    let logoReady = false;
    void Promise.all(LOGO_FRAMES.filter((n) => list.includes(n)).map((n) => new Promise<void>((ok) => { const im = new Image(); im.onload = im.onerror = () => ok(); im.src = `/art/${n}.svg`; }))).then(() => { logoReady = true; });
    const reader = res.body.getReader();
    const parts: Uint8Array[] = [];
    let got = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      parts.push(value); got += value.length; alive = Date.now();
      boot(Math.min(got, full * 0.98), full, logoReady);
    }
    const all = JSON.parse(await new Blob(parts as BlobPart[]).text()) as Record<string, string>;
    for (const [name, svg] of Object.entries(all)) inMemory.set(name, URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' })));
    return inMemory.size > 0;
    } finally { clearInterval(watch); }
  } catch { return false; }
}
boot(0, 0, false);
setTimeout(first, 30000); // a firm limit: after half a minute the game starts with whatever has arrived
setInterval(paintBoot, 100); // keeps the bar moving with the clock, and lets the way out appear even when nothing arrives
fetch('/api/art', { signal: AbortSignal.timeout(15000) }).then((r) => r.json()).then(async (r) => {
  if (r.on) hasGenerator = !!r.on.generator;
  const list = (r.checked ?? []).map((c: { name: string }) => c.name) as string[];
  artNames = new Set(list);
  if (!(await loadPack(list))) await preload(list); // one download; if that fails, the pictures one by one
}).then(finish).catch(finish);

// The prototype interface. It reads the engine state and sends actions. It never changes a parameter itself.
// Screens: briefing, the scene of the year, the quarter (letters from Feurians), the end of the year.
import { defaultConfig } from '../config.ts';
import { briefing, yearContent } from '../content/index.ts';
import * as E from '../engine/index.ts';
import type { Action, AmbitionState, FinalType, GameEvent, GameState, Param, ResultLabel, TaskState, WorldParam } from '../engine/index.ts';
import { names } from '../names.ts';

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
// What happened in each year, in words: the last edition of the paper is written from it.
let chronicle: { year: number; troubles: string[]; decision: string; result: string }[] = [];
const chapter = (year: number) => chronicle.find((c) => c.year === year) ?? chronicle[chronicle.push({ year, troubles: [], decision: '', result: '' }) - 1];
let state: GameState = E.createGame(config, seed);
let screen: Screen = 'briefing';
let log: string[] = [];
let last: { title: string; lines: string[] } | null = null; // what the last action did
let before: GameState['params'] | null = null; // parameters before the last action, to show the change
let secondsLeft = 0;
let timeUp = false;

const SEASON = ['', 'Winter', 'Spring', 'Summer', 'Autumn'];
const ABOUT: Record<Param, string> = {
  roots: 'The land, its resources and its nature.',
  orbs: 'Prosperity. Slips a little every quarter.',
  aether: 'Innovation. Costly now, pays back later.',
  unity: `How well the ${names.zones} hold together.`,
  people: `Wellbeing: do ${names.inhabitants} feel heard?`,
  independence: `How little ${names.world} relies on ${names.rivals.ameron} and ${names.rivals.qinara}. Slips every quarter.`,
  ambio: `Collective ambition. Earned only by backing an ambitious ${names.inhabitant} whose idea works.`,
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
  heldForNow: [`${names.world} holds, for now`, 'In balance today, but the tide still pulls.'],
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
  slip: 'the world moves on', openTask: 'a letter left unanswered', backing: 'backing the idea',
  recklessIdea: 'the idea was reckless', ideaWorked: 'the idea worked',
  crisisCompleted: 'the crisis is over', aetherReturn: `${P.aether} pays back`,
};

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
const num = (n: number) => (n > 0 ? `+${n}` : `−${Math.abs(n)}`);
const chip = (param: Param, delta: number) => `<i class="${delta > 0 ? 'up' : 'down'}">${P[param]} ${num(delta)}</i>`;
const when = (abs: number) => `quarter ${((abs - 1) % 4) + 1} of year ${Math.ceil(abs / 4)}`;
const act = (a: Action) => `data-act='${esc(JSON.stringify(a))}'`;

// The content of a year is generated on the server from everything that happened before it.
// While it loads nothing runs. If generation is unavailable or fails its checks, the hand-written sample year is used.
const pending = new Map<string, Promise<{ content: E.YearContent; note: string }>>();
function requestYear(s: GameState): Promise<{ content: E.YearContent; note: string }> {
  const ctx = E.scenarioContext(s);
  const key = JSON.stringify(ctx);
  if (!pending.has(key)) pending.set(key, (async () => {
    if (!useSamples) try {
      const r = await fetch('/api/year', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: key });
      const g = await r.json();
      if (g.content && E.validateYear(g.content).length === 0)
        return { content: g.content, note: g.source === 'generated' ? `generated by ${g.model} in ${(g.ms / 1000).toFixed(1)}s, attempt ${g.attempts}` : `hand-written sample (generation failed: ${(g.errors ?? []).slice(0, 3).join('; ')})` };
    } catch { /* no server: fall through to the sample */ }
    return { content: yearContent(ctx), note: 'hand-written sample' };
  })());
  return pending.get(key)!;
}
async function beginYear(): Promise<void> {
  screen = 'loading';
  render();
  const { content, note } = await requestYear(state);
  source = note;
  dispatch({ type: 'beginYear', content });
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
  const [headline, text] = lost ? [`${names.world} is lost`, `${cr!.title}. ${cr!.text} The crisis was not answered in time.`] : FINAL[e.type];
  const people = state.facts.filter((f) => f.kind === 'ambition').map((f) => `${f.person.split(',')[0]} ${f.outcome === 'backed' ? `was backed, and stayed in ${names.world}` : `was turned away, and left ${names.world}`}.`);
  return {
    headline, subhead: lost ? `The outsider's time in ${names.world} ends early.` : `Four years after the outsider arrived, ${names.world} takes stock.`,
    lead: [text, worldInWords().filter((w) => !w.endsWith('in balance.')).join(' ') || `Every part of ${names.world} is in balance.`, people.join(' ')].filter(Boolean),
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
  const meaning = e.kind === 'final' ? FINAL[e.type].join('. ') : `${names.world} is lost in year ${e.year}: a crisis was not answered in time. ${state.content!.crises[`${e.param}:${e.side}`].title}. ${STANDING[`${e.param}:${e.side}`]}`;
  fetch('/api/ending', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind: e.kind, type, meaning, context: E.scenarioContext(state), state: worldInWords(), years: chronicle }) })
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
    case 'backed': return e.outcome === 'success' ? `<b>The idea worked.</b> ${names.world} dares a little more.` : e.outcome === 'failed' ? '<b>The idea did not work out.</b> The orbs are spent.' : '<b>The idea was reckless,</b> and it did damage.';
    case 'turnedAway': return e.cost ? `They pack their things and leave for ${names.rivals.ameron}.` : 'The idea was reckless. Nothing is lost by saying no.';
    case 'mainRevealed': return `<b>You now see the larger problem</b> behind these letters: ${esc(c.mainTasks[e.index].title)}.`;
    case 'mainResolved': { const m = c.mainTasks[e.index]; return `<b>${esc(m.title)}: ${e.success ? 'it turned out well' : 'it went wrong'}.</b> ${esc((e.success ? m.succeeded : m.failed) ?? '')} <span class="muted">(${e.progress} in its favour, ${e.line} needed)</span>`; }
    case 'eventHappened': case 'eventIgnored': case 'twist': case 'planted': return null;
    case 'crisisStarted': { const cr = c.crises[`${e.param}:${e.side}`]; return `<b class="down">Crisis: ${esc(cr.title)}.</b> ${esc(cr.text)} Answer its letters before the end of ${when(e.deadline)}, or ${names.world} is lost.`; }
    case 'crisisCompleted': return `<b class="up">The crisis is over.</b> ${P[e.param]} is back in balance.`;
    case 'turningPoint': return `<b>${RESULT[e.label][0]}.</b> ${RESULT[e.label][1]} ${P.orbs} and ${P.independence} will slip ${e.choice === 'B' ? 'more slowly' : 'faster'} from now on.`;
    case 'yearEnded': return null;
    case 'ended': return e.ending.kind === 'lost' ? `<b class="down">${names.world} is lost.</b>` : '<b>The journey ends.</b>';
  }
}

function titleOf(s: GameState, a: Action): string {
  switch (a.type) {
    case 'answer': { const t = s.tasks.find((x) => x.id === a.taskId)!; const ans = t.content.answers.find((x) => x.id === a.answer)!; return `You told ${t.content.from?.split(',')[0] ?? 'them'}: “${ans.label}”`; }
    case 'askAround': { const am = s.ambitions.find((x) => x.id === a.ambitionId)!; return `You asked around about ${am.content.person.split(',')[0]}`; }
    case 'back': return `You backed ${s.ambitions.find((x) => x.id === a.ambitionId)!.content.person.split(',')[0]}`;
    case 'turnAway': return `You turned ${s.ambitions.find((x) => x.id === a.ambitionId)!.content.person.split(',')[0]} away`;
    case 'turningPoint': { const tp = s.content!.turningPoint; return `You chose: “${a.choice === 'bold' ? tp.bold.label : tp.safe.find((v) => v.id === a.choice)!.label}”`; }
    case 'ownAnswer': case 'plant': return '';
    case 'endQuarter': return `${SEASON[s.quarter]} is over`;
    case 'beginYear': return '';
  }
}

function dispatch(action: Action): void {
  let res;
  try { res = E.apply(state, action); } catch (err) { last = { title: 'That is not possible', lines: [esc((err as Error).message)] }; return render(); }
  const title = titleOf(state, action);
  const lines: string[] = [];
  if (action.type === 'askAround') {
    const a = res.state.ambitions.find((x) => x.id === action.ambitionId)!;
    lines.push(esc((a.reckless ? a.content.ifReckless : a.content.ifSound) ?? (a.reckless ? 'They say the idea is reckless.' : 'They say the idea is sound.')));
  }
  if (action.type === 'answer') {
    const t = state.tasks.find((x) => x.id === action.taskId)!;
    const note = progressNote(t, t.content.answers.find((x) => x.id === action.answer)!.progress);
    if (note) lines.push(note);
  }
  const context = state.content ? state : res.state;
  for (const e of res.events) {
    if (e.type === 'mainResolved') { const m = context.content!.mainTasks[e.index]; chapter(state.year).troubles.push(`${m.title}: ${e.success ? 'it turned out well' : 'it went wrong'}. ${(e.success ? m.succeeded : m.failed) ?? ''}`); }
    if (e.type === 'turningPoint') { const c = chapter(state.year); c.decision = title.replace(/^You chose: /, '').replace(/[“”]/g, ''); c.result = RESULT[e.label].join('. '); }
    if (e.type === 'quarterStarted') {
      secondsLeft = e.budget * config.clock.secondsPerConversation;
      timeUp = false;
      continue;
    }
    const t = describe(e, context);
    if (t) lines.push(t);
  }
  if (action.type !== 'beginYear') {
    before = state.params;
    last = { title, lines };
    log = [`<div class="head">Year ${state.year}, ${SEASON[state.quarter].toLowerCase()}: ${esc(title)}</div>`, ...lines.map((l) => `<div>${l}</div>`), ...log];
  }
  state = res.state;
  if (action.type === 'turningPoint' && state.year < YEARS_PLAYABLE) {
    // The path is known now: start writing next year while the player finishes this one.
    try { const next = E.apply(state, { type: 'endQuarter' }).state; if (next.phase === 'awaitingYear') void requestYear(next); } catch { /* not yet */ }
  }
  if (state.phase === 'ended') { screen = 'ended'; requestEnding(); }
  else if (state.phase === 'awaitingYear' && action.type !== 'beginYear') {
    if (state.year > YEARS_PLAYABLE) screen = 'yearDone';
    else return void beginYear();
  }
  render();
}

function start(): void {
  state = E.createGame(config, seed);
  log = []; last = null; before = null; paper = null; chronicle = [];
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

function yearPanel(): string {
  const c = state.content!;
  const mains = state.mains.map((m, i) => {
    const mt = c.mainTasks[i];
    const where = mt.terrazones.join(' and ');
    const due = m.result === null ? `Decided at the end of ${SEASON[m.deadline].toLowerCase()}${m.deadline === state.quarter ? ' <b>(this quarter)</b>' : ''}.` : '';
    if (m.result !== null) return `<li class="${m.result ? 'up' : 'down'}"><b>${esc(mt.title)}</b>: ${m.result ? 'turned out well' : 'went wrong'}.</li>`;
    if (!m.revealed) return `<li><b>Something is wrong in ${esc(where)}.</b> ${due} <span class="muted">Answer letters from there to understand it.</span></li>`;
    const line = E.mainLine(state, i);
    return `<li><b>${esc(mt.title)}.</b> ${esc(mt.text)} ${due}<br><span class="${m.progress >= line ? 'up' : 'down'}">${m.progress} of your answers went in its favour; it needs ${line} of ${m.symptomCount}.</span> <span class="muted">${esc(mt.ifItSucceeds)}</span></li>`;
  }).join('');
  const crises = state.crises.filter((x) => x.status === 'active').map((x) =>
    `<li class="down"><b>Crisis: ${esc(c.crises[`${x.param}:${x.side}`].title)}.</b> Answer its letters before the end of ${when(x.deadline)}, or ${names.world} is lost.</li>`).join('');
  const lock = E.boldLock(state);
  const tp = state.turningPointChosen ? '' : `<li><b>${state.quarter === 4 ? 'The decision of the year is here.' : `In autumn, a decision for all of ${names.world}.`}</b>
    <span class="muted">One of its options will take ${config.ambio.boldCost} ${P.ambio}${lock.includes('ambio') ? ` (you have ${state.params.ambio})` : ''}${lock.includes('unity') ? `, and needs the ${names.zones} to hold together` : ''}.</span></li>`;
  const seasons = [1, 2, 3, 4].map((q) => `<span class="season ${q === state.quarter ? 'now' : q < state.quarter ? 'past' : ''}">${SEASON[q]}</span>`).join('');
  return `<div class="panel anchor"><div class="seasons">${seasons}</div><h2>Year ${state.year}: what is at stake</h2><ul>${crises}${mains}${tp}</ul></div>`;
}

function belongs(t: TaskState): string {
  if (t.source.kind === 'main') return state.content!.mainTasks[t.source.index].terrazones.join(', ');
  if (t.source.kind === 'crisis') return 'Crisis';
  return '';
}
function progressNote(t: TaskState, move?: string): string {
  if (t.source.kind !== 'main' || !move || move === 'leaves') return '';
  const m = state.mains[t.source.index];
  const mt = state.content!.mainTasks[t.source.index];
  const what = m.revealed ? `“${esc(mt.title)}”` : `the trouble in ${esc(mt.terrazones.join(', '))}`;
  return move === 'adds' ? `<span class="up">This helps with ${what}.</span>` : `<span class="down">This makes ${what} worse.</span>`;
}

function letter(t: TaskState, canTalk: boolean): string {
  const buttons = t.content.answers.map((a) => {
    const refused = E.answerRefused(state, t, a);
    return `<button class="opt" ${act({ type: 'answer', taskId: t.id, answer: a.id })} ${!canTalk || refused ? 'disabled' : ''}><b>${esc(a.label)}</b>
      ${refused ? `<span class="fx"><i class="down">refused: ${names.inhabitants} expect better than this</i></span>` : ''}</button>`;
  }).join('');
  const tag = belongs(t);
  return `<div class="letter ${t.source.kind}"><div class="from">${tag ? `<span class="tag">${esc(tag)}</span>` : ''}${t.growth ? '<span class="tag late">left unanswered: the price has gone up</span>' : ''}</div>
    <h3>${esc(t.content.title)}</h3><blockquote>${esc(t.content.text)}</blockquote><div class="sig">— ${esc(t.content.from ?? `a ${names.inhabitant}`)}</div>${buttons}</div>`;
}

function ambition(a: AmbitionState, canTalk: boolean): string {
  const dis = canTalk ? '' : 'disabled';
  // Asking is a real choice only because time is short: say what it will cost this season.
  const left = state.clock.budget - state.clock.used;
  const needed = E.openTasks(state).length + E.offeredAmbitions(state).length;
  const askPrice = left > needed
    ? `you hear whether the idea is sound or reckless · takes one of your ${left} conversations, and you have time to spare this season`
    : `you hear whether the idea is sound or reckless · takes one of your ${left} conversations: one more letter will go unanswered this season`;
  const heard = a.known ? `<p class="heard ${a.reckless ? 'down' : 'up'}"><b>What you heard:</b> ${esc((a.reckless ? a.content.ifReckless : a.content.ifSound) ?? (a.reckless ? 'The idea is reckless.' : 'The idea is sound.'))}</p>` : '';
  const turn = a.known && a.reckless ? '<i>you know the idea is reckless</i>' : `<i>they may take the idea elsewhere</i>`;
  return `<div class="letter amb"><div class="from"><span class="tag bold">An ambitious ${names.inhabitant}${a.highRisk ? ' · high risk' : ''}</span></div>
    <h3>${esc(a.content.person)} has a bold idea</h3><blockquote>${esc(a.content.idea)}</blockquote>${heard}
    <p class="small muted">The idea may be sound or reckless. A sound idea works about ${Math.round(E.rollOdds(state, a) * 100)} times in 100. A reckless one does damage.</p>
    <button class="opt" ${act({ type: 'askAround', ambitionId: a.id })} ${dis} ${a.known ? 'disabled' : ''}><b>Ask around first</b><span class="fx"><i>${askPrice}</i></span></button>
    <button class="opt" ${act({ type: 'back', ambitionId: a.id })} ${dis}><b>Back the idea</b><span class="fx"><i>costs ${P.orbs.toLowerCase()} · if the idea works, ${names.world} gains ${P.ambio}</i></span></button>
    <button class="opt" ${act({ type: 'turnAway', ambitionId: a.id })} ${dis}><b>Turn them away</b><span class="fx">${turn}</span></button></div>`;
}

function turningPoint(): string {
  const tp = state.content!.turningPoint;
  const lock = E.boldLock(state);
  const why = lock.map((l) => (l === 'ambio' ? `${names.world} lacks the ${P.ambio.toLowerCase()} for it: it needs ${config.ambio.boldCost} ${P.ambio}, and has ${state.params.ambio}` : `the ${names.zones} do not hold together: ${P.unity} is too low`)).join(', and ');
  const won = state.mains.filter((m) => m.result).length;
  const ground = won === 2 ? 'Both of this year\'s great troubles turned out well.' : won === 1 ? 'One of this year\'s great troubles turned out well, the other went wrong.' : 'Both of this year\'s great troubles went wrong.';
  return `<div class="letter tp"><div class="from"><span class="tag bold">The decision of the year · it must be answered</span></div>
    <h3>${esc(tp.title)}</h3><p class="scene">${esc(tp.text)}</p><p class="small">${ground}</p>
    <button class="opt" ${act({ type: 'turningPoint', choice: 'bold' })} ${lock.length ? 'disabled' : ''}><b>${esc(tp.bold.label)}</b>
      <span class="fx">${esc(tp.bold.text ?? '')}</span><span class="fx">${lock.length ? `<i class="down">Not possible: ${why}.</i>` : `<i>takes ${config.ambio.boldCost} ${P.ambio}</i>`}</span></button>
    ${tp.safe.map((v) => `<button class="opt" ${act({ type: 'turningPoint', choice: v.id })}><b>${esc(v.label)}</b>
      <span class="fx">${esc(v.text ?? '')}</span></button>`).join('')}
    </div>`;
}

function lastPanel(): string {
  if (!last) return '';
  return `<div class="panel last"><h2>${esc(last.title)}</h2>${last.lines.map((l) => `<div>${l}</div>`).join('') || '<div class="muted">Nothing else changed.</div>'}</div>`;
}
function debugPanel(): string {
  return `<details class="panel"><summary>For testing: what the story generator would receive (the player never sees this)</summary>
    <p class="small">Content of this year: ${esc(source)}</p><pre>${esc(JSON.stringify({ seed, ...E.scenarioContext(state) }, null, 2))}</pre></details>`;
}
function logPanel(): string {
  return `<details class="panel"><summary>Everything that happened so far</summary><div class="log">${log.join('')}</div></details>`;
}
function clockText(): string {
  const left = state.clock.budget - state.clock.used;
  const time = realClock ? ` · ${Math.floor(Math.max(0, secondsLeft) / 60)}:${String(Math.max(0, Math.ceil(secondsLeft)) % 60).padStart(2, '0')}` : '';
  return `Time for <b>${Math.max(0, left)}</b> more conversation${left === 1 ? '' : 's'}${time}`;
}

function render(): void {
  const app = document.getElementById('app')!;
  if (screen === 'briefing') {
    app.innerHTML = `<div class="panel story"><h2>Briefing</h2><h1>${esc(briefing.title)}</h1>${briefing.paragraphs.map((p) => `<p>${esc(p)}</p>`).join('')}
      <button class="primary" data-start>${esc(briefing.accept)} →</button><p class="small muted" style="margin-top:14px">Prototype of the structure. Seed ${seed}.</p></div>`;
    return;
  }
  if (screen === 'loading') {
    app.innerHTML = `<div class="panel story"><h2>Year ${state.year} of 4</h2><h1>The year turns…</h1><p class="muted">The story of this year is being written from everything that happened before it. Time stands still while you wait.</p></div>`;
    return;
  }
  if (screen === 'scene') {
    const intro = state.content!.intro ?? { title: `Year ${state.year}`, paragraphs: ['A new year begins.'] };
    const prev = state.path[state.path.length - 1];
    const recap = prev && last ? `<div class="recap"><h2>How year ${prev.year} ended</h2>${last.lines.map((l) => `<div>${l}</div>`).join('')}</div>` : '';
    app.innerHTML = `<div class="panel story">${recap}<h2>Year ${state.year} of 4</h2><h1>${esc(intro.title)}</h1>${intro.paragraphs.map((p) => `<p>${esc(p)}</p>`).join('')}
      <button class="primary" data-go>Begin the year →</button></div>`;
    return;
  }
  if (screen === 'ended' || screen === 'yearDone') {
    const e = state.ended;
    const lost = e?.kind === 'lost';
    const ps = (list: string[]) => list.map((t) => `<p>${esc(t)}</p>`).join('');
    const mast = `<header class="mast"><h1>${esc(names.paper)}</h1>
      <div class="dateline"><span>${lost ? 'Special edition' : 'Final edition'}</span><span class="motto">${esc(names.paperMotto)}</span><span>${lost ? `Year ${e.year}, ${SEASON[e.quarter].toLowerCase()}` : 'After the fourth year'} · One orb</span></div></header>`;
    const body = !paper
      ? `<section class="lead"><h2 class="headline">The presses are running…</h2><p class="article">The last edition is being written from everything that happened.</p></section>`
      : `<section class="lead"><h2 class="headline">${esc(paper.headline)}</h2><p class="subhead">${esc(paper.subhead)}</p><div class="article">${ps(paper.lead)}</div></section>
        <div class="cols">
          ${paper.years.length ? `<section><h3>The years in brief</h3>${ps(paper.years)}</section>` : ''}
          ${paper.voices.length ? `<section><h3>Voices from the ${names.zones}</h3>${paper.voices.map((v) => `<blockquote>${esc(v.quote)}</blockquote><div class="sig">— ${esc(v.who)}</div>`).join('')}</section>` : ''}
          ${paper.beyond ? `<section><h3>News from beyond the borders</h3><p>${esc(paper.beyond)}</p></section>` : ''}
          ${paper.notice ? `<section><h3>Notices</h3><p>${esc(paper.notice)}</p></section>` : ''}
        </div>
        ${paper.editorial.length ? `<section class="editorial"><h3>The verdict of this paper</h3>${ps(paper.editorial)}</section>` : ''}`;
    const type = e?.kind === 'final' ? e.type : lost ? `lost, ${e.param} too ${e.side}` : '';
    app.innerHTML = `<article class="paper">${mast}${body}</article>
      <div class="panel end"><button class="primary" data-start>Play again</button><span class="muted small">For testing: ending type “${type}”, path ${E.pathCode(state) || 'none'}, paper: ${esc(paperNote)}.</span></div>
      <div class="grid"><div>${meters()}</div><div>${lastPanel()}${logPanel()}${debugPanel()}</div></div>`;
    return;
  }
  const canTalk = state.clock.used < state.clock.budget && !timeUp;
  const tasks = E.openTasks(state).sort((a, b) => Number(b.source.kind === 'crisis') - Number(a.source.kind === 'crisis'));
  const amb = E.offeredAmbitions(state);
  const tp = state.quarter === 4 && !state.turningPointChosen;
  const waiting = tasks.length + amb.length;
  const cards = [...amb.map((a) => ambition(a, canTalk)), ...tasks.map((t) => letter(t, canTalk))].join('');
  const openNote = tp ? 'Answer the decision of the year first.' : tasks.length ? `${tasks.length} letter${tasks.length > 1 ? 's' : ''} will stay unanswered: ${P.people} ${num(-config.effectSizes[config.openTask.peoplePerQuarter])} for each, and their price goes up.` : 'Every letter is answered.';
  app.innerHTML = `<header><h1>${names.world}</h1><span class="muted">Year ${state.year} of 4 · ${SEASON[state.quarter]}</span></header>
    ${yearPanel()}
    <div class="grid"><div>${meters()}</div>
    <div>${lastPanel()}${tp ? turningPoint() : ''}
      <div class="panel"><h2>${names.inhabitants} who want to talk to you</h2>
        ${waiting ? `<p class="clock" id="clock">${clockText()} <span class="muted">· ${waiting} waiting. You cannot hear everyone.</span></p>` : ''}
        ${cards || '<p class="muted">Nobody is waiting.</p>'}</div>
      <div class="panel end"><button class="primary" ${act({ type: 'endQuarter' })} ${tp ? 'disabled' : ''}>End ${SEASON[state.quarter].toLowerCase()} →</button><span class="muted">${openNote}</span></div>
      ${logPanel()}${debugPanel()}</div></div>`;
}

document.addEventListener('click', (ev) => {
  const el = (ev.target as HTMLElement).closest('button');
  if (!el || el.disabled) return;
  if (el.hasAttribute('data-start')) start();
  else if (el.hasAttribute('data-go')) { screen = 'play'; render(); }
  else if (el.dataset.act) { dispatch(JSON.parse(el.dataset.act)); window.scrollTo?.({ top: 0, behavior: 'smooth' }); }
});

// Optional real-time clock (?clock). When it runs out, the quarter ends by itself.
setInterval(() => {
  if (!realClock || screen !== 'play' || timeUp) return;
  secondsLeft -= 0.25;
  if (secondsLeft <= 0) {
    timeUp = true;
    if (state.quarter < 4 || state.turningPointChosen) return dispatch({ type: 'endQuarter' });
    return render();
  }
  const c = document.getElementById('clock');
  if (c) c.innerHTML = clockText();
}, 250);

render();
void requestYear(state); // start writing year 1 while the player reads the briefing

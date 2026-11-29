// A plain page that shows how Feuria works underneath: the loop, the numbers, the scenarios, and what Gemini and F13 do.
// It is not linked from the game. Everything with a number in it is read from the game's own config, content and engine,
// and the scenario map is filled by playing real games in this page, so the page cannot drift away from the game.
import { defaultConfig as c } from '../config.ts';
import { yearContent } from '../content/index.ts';
import { database } from '../content/database.ts';
import { WORLD_PARAMS, TIDAL } from '../engine/types.ts';
import type { FinalType, ResultLabel, WorldParam } from '../engine/types.ts';
import { tide } from '../engine/engine.ts';
import { names } from '../names.ts';
import { bots } from '../sim/bots.ts';
import { play } from '../sim/simulate.ts';
import { assets, SECOND_FRAME, BODIES } from '../art/manifest.ts';
import { PALETTE } from '../art/palette.ts';

const P = names.params;
const S = c.effectSizes;
const sz = (s: 'small' | 'medium' | 'large') => S[s];
const sign = (n: number) => (n > 0 ? `+${n}` : n < 0 ? `−${-n}` : '0');
const pct = (n: number, of: number) => (of ? Math.round((100 * n) / of) : 0);
const esc = (s: string) => s.replace(/[&<>]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[ch]!);

// ---------- small building blocks ----------
const box = (title: string, sub = '', cls = '') => `<div class="box ${cls}"><b>${title}</b>${sub ? `<span>${sub}</span>` : ''}</div>`;
const arrow = (label = '') => `<div class="arrow"><div>${label ? `<small>${label}</small>` : ''}→</div></div>`;
const flow = (...parts: string[]) => `<div class="flow">${parts.join('')}</div>`;
const table = (head: string[], rows: (string | number)[][], numeric: number[] = []) =>
  `<table><tr>${head.map((h, i) => `<th class="${numeric.includes(i) ? 'n' : ''}">${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((v, i) => `<td class="${numeric.includes(i) ? 'n' : ''}">${v}</td>`).join('')}</tr>`).join('')}</table>`;
const effects = (list: { param: string; dir: string; size: 'small' | 'medium' | 'large' }[], worth = 1) =>
  list.map((e) => `<span class="${e.dir === 'up' ? 'up' : 'down'}">${P[e.param as WorldParam]} ${sign((e.dir === 'up' ? 1 : -1) * Math.round(sz(e.size) * (e.dir === 'up' ? worth : 1)))}</span>`).join(', ') || '–';

// ---------- facts read from the game ----------
const years = [1, 2, 3, 4].map((year) => yearContent({ year, pathCode: '', facts: [], params: { ...c.paramStart }, redZones: [] }));
const y1 = years[0];
const lettersPerYear = years.map((y) => y.mainTasks.reduce((n, m) => n + m.symptoms.length, 0) + y.sideQuests.reduce((n, q) => n + q.tasks.length, 0));
const ideasPerYear = years.map((y) => y.ambitions.length + (y.highRisk ? 1 : 0));
const eventsAll = y1.events ?? [];
const troubles = eventsAll.filter((e) => !e.opportunity).length, chances = eventsAll.filter((e) => e.opportunity).length;
const crisisKinds = Object.keys(y1.crises).length;
const dataPoints = database.reduce((n, p) => n + p.dataPoints.length, 0);

const LABELS: ResultLabel[] = ['groundReady', 'boldHalf', 'overreach', 'soundConsolidation', 'holdingOn', 'decline'];
const LABEL_NAME: Record<ResultLabel, string> = {
  groundReady: 'Bold, both solved', boldHalf: 'Bold, one solved', overreach: 'Bold, none solved',
  soundConsolidation: 'Safe, both solved', holdingOn: 'Safe, one solved', decline: 'Safe, none solved',
};
const LABEL_GAME: Record<ResultLabel, string> = {
  groundReady: 'The ground is ready', boldHalf: 'Bold on half the ground', overreach: 'Overreach',
  soundConsolidation: 'Sound consolidation', holdingOn: 'Holding on', decline: 'Decline',
};
const ENDINGS: FinalType[] = ['balanceThroughAmbition', 'heldForNow', 'spent', 'overreached', 'stoodStill', 'outOfBalance'];
const ENDING_NAME: Record<FinalType, string> = {
  balanceThroughAmbition: 'In balance, tide turned (the good ending)', heldForNow: 'In balance, tide still pulls', spent: 'In balance, no Ambio left',
  overreached: 'Reached too far', stoodStill: 'Never dared', outOfBalance: 'Out of balance',
};

// ---------- the frames ----------
interface Frame { id: string; title: string; sub: string; wide?: boolean; html: string }
const frames: Frame[] = [];

frames.push({ id: 'loop', title: '1 · One step of the game', sub: 'who decides what', html: `
  <p>The game is three parts that do not trust each other. Text never carries a number. The engine never sees text. Pictures are placed by name.</p>
  ${flow(box('Content', 'letters, answers, ideas, decisions.<br>Each effect is a label: parameter, up or down, small / medium / large', 'dash'), arrow('checked'), box('Validator', 'rejects any number, unknown parameter, missing answer'), arrow(), box('Rules engine', '<code>apply(state, action)</code><br>pure function, seeded dice, all numbers from one config file', 'key'), arrow('events'), box('Page', 'map, bar, letters, newspaper, sound'))}
  ${flow(box('Player', 'answers a letter, backs an idea, takes the decision'), arrow('action'), box('Rules engine', 'returns a new state and a list of events: what changed and why', 'key'), arrow('events + state in words'), box('Gemini', 'writes what happened, in the voice of the world', 'grey'), arrow(), box('F13 Espresso', 'draws one object for it', 'grey'))}
  <h3>What each part is allowed to do</h3>
  ${table(['Part', 'Decides', 'May never'], [
    ['Rules engine', 'every number, every outcome, every dice roll', 'contain a name, a sentence or a number of its own'],
    ['Config file', `all ${Object.keys(c).length} groups of numbers (start values, red zones, sizes, odds)`, 'contain a rule'],
    ['Content (written or generated)', 'the story, who writes, which parameters an answer touches and how strongly (small / medium / large)', 'set a number or move Ambio'],
    ['Gemini', 'wording only: letters, outcomes, newspaper, what a monument is', 'decide an effect: the direction of an effect is fixed by where it is written in the answer'],
    ['F13 Espresso', 'the shapes of one object', 'decide colours or size: both are redone by the game'],
  ])}
  <h3>Sizes are the only link between text and numbers</h3>
  ${table(['Label in content', 'Number in the engine'], [['small', S.small], ['medium', S.medium], ['large', S.large]], [1])}
  <p class="note">All parameters run from ${c.paramMin} to ${c.paramMax}. The same seed and the same choices always give the same game.</p>
  <h3>What the player is shown, and when</h3>
  ${table(['Moment', 'Shown', 'Not shown'], [
    ['Before answering a letter', 'which parameters each answer moves, as arrows: ▲ ▲▲ ▲▲▲ for small, medium, large; whether it helps the larger trouble', 'the numbers, and whether the answer will take a turn'],
    ['Before backing an idea', 'its odds, and after asking around whether it is sound or reckless', 'the roll'],
    ['After any step', 'the exact changes, the roll, the twist, a story of what followed, and what earlier games chose', ''],
    ['At all times', 'the seven numbers, the tide per season as ▼ on the bar, amber and red on the map', ''],
  ])}
  <h3>Memory</h3>
  ${flow(box('Story log', 'every answer, outcome, idea, crisis, decision and edition, as one dated sentence each; the last 60 are kept'), arrow('sent with'), box('Every Gemini request', 'year, letters, outcome, newspaper, ending', 'grey'), arrow(), box('Text that remembers', 'a writer can name what the outsider did to their trade or their terrazone'))}` });

const tide0 = { orbs: c.slip.orbs, independence: c.slip.independence, aether: c.slip.aether } as Record<string, number>;
const MOVES: Record<string, string> = {
  roots: 'answers; a reckless idea; Aether too high',
  orbs: 'the tide; answers; backing an idea; a trouble solved at its root; the decision of the year; Independence too high',
  aether: 'the tide; answers; ideas that work',
  unity: 'answers; the decision of the year; events left unanswered',
  people: `answers; every answered letter +${c.listening.peoplePerAnswer}; every letter left open −${sz(c.openTask.peoplePerQuarter)}; a trouble solved or failed; Orbs or Roots too low`,
  independence: 'the tide; answers; every ambitious Feurian turned away',
};
const STANDING_TEXT: Record<string, [string, string]> = {
  roots: [`${P.people} −${sz(c.standing.rootsLowPeople)} every season`, `${P.aether} cannot rise`],
  orbs: [`${P.people} −${sz(c.standing.orbsLowPeople)} every season`, `chance of an ambitious Feurian × ${c.odds.orbsHighFactor}`],
  aether: [`${P.independence} slips ${c.standing.aetherLowExtraSlip} more every season`, `${P.roots} −${sz(c.standing.aetherHighRoots)} every season`],
  unity: ['the bold option is locked', `${-c.standing.unityHighBudget} conversation fewer every season`],
  people: [`open letters get dearer ${c.openTask.growthWhenPeopleLow} steps a season, not ${c.openTask.growthPerQuarter}`, 'answers with a large cost are refused'],
  independence: ['(no extra effect)', `${P.orbs} −${sz(c.standing.independenceHighOrbs)} every season`],
};
const scale = (p: WorldParam) => {
  const z = c.redZones[p], m = c.warning.margin;
  return `<div class="scale"><i style="left:0;width:${z.low}%"></i><u style="left:${z.low}%;width:${m}%"></u><u style="left:${z.high - m}%;width:${m}%"></u><i style="left:${z.high}%;right:0"></i><b style="left:${c.paramStart[p]}%"></b></div>`;
};
frames.push({ id: 'metrics', title: '2 · The six parameters and Ambio', sub: 'start, red zones, what moves them', html: `
  <p>Balance is the goal: each of the six must stay out of the red at <b>both</b> ends. Red = crisis. Amber = within ${c.warning.margin} of red: shown as a warning, and it draws events.</p>
  ${table(['Parameter', 'Start', 'Red below', 'Red above', 'Scale (black = start)', 'Tide / season', 'Moved by'], WORLD_PARAMS.map((p) => [
    `<b>${P[p]}</b>`, c.paramStart[p], c.redZones[p].low, c.redZones[p].high, scale(p), tide0[p] ? `<span class="down">−${tide0[p]}</span>` : '–', MOVES[p]]), [1, 2, 3, 5])}
  <h3>What a parameter in the red does while it stays there</h3>
  ${table(['Parameter', 'Too low', 'Too high'], WORLD_PARAMS.map((p) => [`<b>${P[p]}</b>`, STANDING_TEXT[p][0], STANDING_TEXT[p][1]]))}
  <h3>${P.ambio}: the seventh number, with no red zone</h3>
  ${table(['Ambio changes when', 'By'], [
    ['a sound idea is backed and works', sign(c.ambio.soundSuccess)], ['a high-risk idea is backed and works', sign(c.ambio.highRiskSuccess)],
    ['a sound idea is backed and fails anyway', sign(c.ambio.soundFailed)], ['a trouble of the year is solved at its root', sign(c.ambio.mainSolved)],
    ['a reckless idea is backed', sign(-c.ambio.recklessLoss)], ['the bold decision of the year is taken', sign(-c.ambio.boldCost)]], [1])}
  ${table(['Ambio does', 'How'], [
    ['holds back the tide', `every ${c.ambio.holdsBack} Ambio held takes 1 off each of the three slips, down to ${sign(-c.slip.floor)} a season (the tide turned)`],
    ['opens doors', `chance of an ambitious Feurian +${pct(c.odds.extraPerAmbio, 1)} points per Ambio; from ${c.events.opportunityAmbio} Ambio, ${pct(c.events.opportunityShare, 1)}% of events are chances`],
    ['raises risk', `share of reckless ideas +${pct(c.odds.recklessPerAmbio, 1)} points per Ambio, at most +${pct(c.odds.recklessAmbioMax, 1)}`],
    ['unlocks the bold decision', `needs ${c.ambio.boldCost} Ambio and Unity not too low; it spends them`]])}` });

const plainFx = (list: { param: string; dir: string; size: 'small' | 'medium' | 'large' }[]) => list.map((e) => `${P[e.param as WorldParam]} ${sign((e.dir === 'up' ? 1 : -1) * sz(e.size))}`).join(', ') || 'nothing';
const budget = (n: number) => c.clock.base + Math.ceil(c.clock.perConversation * n);
frames.push({ id: 'math', title: '3 · How each number is calculated', sub: 'every formula in the engine', html: `
  <h3>An answer to a letter</h3>
  <pre>for each effect of the answer:   parameter += direction × size
size      = small ${S.small} | medium ${S.medium} | large ${S.large}
left open = each season a cost grows one size step (two if People is too low)
twist     = ${pct(c.twist.chance, 1)}% of answers: costs one step smaller (${pct(c.twist.luckyShare, 1)}%) or one step larger (${100 - pct(c.twist.luckyShare, 1)}%)
always    = People +${c.listening.peoplePerAnswer} (someone was heard)</pre>
  <h3>The tide, at the end of every season</h3>
  <pre>slip(p)  = base(p) + ${c.slip.perYear} × (year − 1) + ${c.slip.afterSafe} × safe decisions − ${c.slip.afterBold} × bold decisions      (never below ${c.slip.min})
held     = floor(Ambio / ${c.ambio.holdsBack})
loss(p)  = max(${c.slip.floor}, slip(p) − held)        p = Orbs (base ${c.slip.orbs}), Independence (${c.slip.independence}), Aether (${c.slip.aether})
loss ≤ 0 for Orbs and Independence  =  the tide has turned</pre>
  <div class="cols"><div>
  <h3>An ambitious Feurian</h3>
  <pre>reckless share = ${pct(c.odds.recklessShare, 1)}% (high-risk ${pct(c.odds.highRiskRecklessShare, 1)}%)
               − ${pct(c.odds.aetherBetterIdeas, 1)} if Aether ≥ ${c.odds.attractThreshold}
               + ${pct(c.odds.recklessPerAmbio, 1)} × Ambio (max +${pct(c.odds.recklessAmbioMax, 1)})
back it        = Orbs −${sz(c.backing.cost)}
 reckless      → its parameter −${sz(c.backing.recklessDamage)}, Ambio −${c.ambio.recklessLoss}
 sound, ${pct(c.odds.roll, 1)}%    → Ambio +${c.ambio.soundSuccess} (high-risk: ${pct(c.odds.highRiskRoll, 1)}%, +${c.ambio.highRiskSuccess})
 sound, fails  → Ambio +${c.ambio.soundFailed}
turn away      = Independence −${sz(c.backing.turnedAway)}
                 (free if known to be reckless)
ask around     = 1 conversation, tells sound or reckless</pre>
  </div><div>
  <h3>A trouble of the year</h3>
  <pre>progress  += ${c.progress.adds} (answer at the root) | ${c.progress.leaves} | ${c.progress.takes} (comfortable answer)
line       = floor(letters / 2) + 1
             + ${c.progress.redRaisesLine} while any parameter is red
solved     = progress ≥ line at its deadline
             (end of season ${c.deadlines[0]} and ${c.deadlines[1]})
solved     → Ambio +${c.ambio.mainSolved}, ${plainFx(c.mainResult.succeeded)}\nfailed     → ${plainFx(c.mainResult.failed)}</pre>
  <h3>Time</h3>
  <pre>conversations = ${c.clock.base} + ceil(${c.clock.perConversation} × waiting)
 5 waiting → ${budget(5)}    8 waiting → ${budget(8)}    12 waiting → ${budget(12)}
letter left open = People −${sz(c.openTask.peoplePerQuarter)} at season's end</pre>
  </div></div>
  <div class="cols"><div>
  <h3>Crisis and collapse</h3>
  <pre>red at season's end   → crisis: ${c.crisis.letters} letter
not answered within
 ${c.crisis.quarters} season${c.crisis.quarters === 1 ? '' : 's'} after that    → Feuria is lost
answered              → parameter set to red edge ± ${c.crisis.returnMargin}
${c.crisis.collapseAt} or more red at once   → Feuria comes apart (lost)</pre>
  </div><div>
  <h3>Events</h3>
  <pre>seasons 1 to 3, chance = ${pct(c.events.chance, 1)}%
        + ${pct(c.events.nearRedBonus, 1)} per parameter in amber or red
drawn first from events that fit a weak parameter
one urgent letter, this season only
unanswered → its own cost, larger than either answer
Ambio ≥ ${c.events.opportunityAmbio} → ${pct(c.events.opportunityShare, 1)}% are chances (gains, no cost if missed)</pre>
  </div></div>
  <div class="cols"><div>
  <h3>An answer in the player's own words</h3>
  <pre>the player writes anything; a referee reads it as
  up to ${c.ownAnswer.maxEffects} effects: parameter, up or down, small / medium / large
the engine then checks it, and refuses it if:
  it costs nothing            (nothing is free)
  gives &gt; costs               small 1, medium 2, large 3
  it touches Ambio, or a parameter twice
accepted = applied like a written answer:
  same sizes, same twist, one conversation</pre>
  </div><div>
  <h3>A consequence that arrives later</h3>
  <pre>written when an answer is given, with its own letter,
  two answers and a cost if ignored
planted   = arrives ${c.seeds.minAfter} to ${c.seeds.maxAfter} seasons later, no conversation spent
at most   = ${c.seeds.maxWaiting} on their way at once
arrives   = before any chance event of that season,
            as an urgent letter that names the old decision
checked   = by the same validator as every event: no numbers</pre>
  </div></div>
  <h3>Order at the end of a season</h3>
  ${flow(box('1', 'troubles at their deadline are decided'), arrow(), box('2', 'after season 3: open letters close, unanswered ideas leave'), arrow(), box('3', 'unanswered events take their cost'), arrow(), box('4', 'open letters: People down, costs grow'), arrow(), box('5', 'effects of red zones, then the tide'), arrow(), box('6', `${c.crisis.collapseAt} red → lost; late crisis → lost; new red → crisis`), arrow(), box('7', 'next season: new letters, maybe an event, maybe an idea'))}` });

const infl = (() => {
  // the main loop as a small diagram: what the player is meant to discover
  const n = (x: number, y: number, w: number, t: string, s = '', fill = '#fff') => `<rect x="${x}" y="${y}" width="${w}" height="${s ? 44 : 30}" fill="${fill}" stroke="#222"/><text x="${x + w / 2}" y="${y + 19}" text-anchor="middle" font-weight="700">${t}</text>${s ? `<text x="${x + w / 2}" y="${y + 35}" text-anchor="middle" fill="#444">${s}</text>` : ''}`;
  const a = (x1: number, y1: number, x2: number, y2: number, t = '', col = '#222', dx = 0, dy = -5) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="1.5" marker-end="url(#h${col === '#222' ? '' : col === '#a3221a' ? 'r' : 'g'})"/>${t ? `<text x="${(x1 + x2) / 2 + dx}" y="${(y1 + y2) / 2 + dy}" text-anchor="middle" fill="${col}">${t}</text>` : ''}`;
  return `<svg viewBox="0 0 920 340" width="920" height="340"><defs>
    <marker id="h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#222"/></marker>
    <marker id="hr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#a3221a"/></marker>
    <marker id="hg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#17692d"/></marker></defs>
    <text x="20" y="14" fill="#a3221a" font-weight="700">THE WAY DOWN</text>
    ${n(20, 24, 170, 'The tide', 'grows every year', '#eee')}
    ${n(260, 24, 200, 'Orbs, Independence, Aether', 'fall every season')}
    ${n(530, 24, 150, 'Red zone', 'a crisis letter')}
    ${n(750, 24, 150, `${c.crisis.collapseAt} red at once`, 'Feuria comes apart', '#eee')}
    ${a(190, 46, 258, 46, 'pulls down', '#a3221a')}${a(460, 46, 528, 46, 'in time', '#a3221a')}${a(680, 46, 748, 46, 'piles up', '#a3221a')}
    <text x="260" y="150" fill="#17692d" font-weight="700">THE WAY BACK (read from right to left)</text>
    ${n(20, 160, 170, 'Ambio', 'held', '#eee')}
    ${n(260, 160, 200, 'The idea works', `Ambio +${c.ambio.soundSuccess} (a try that fails: +${c.ambio.soundFailed})`)}
    ${n(530, 160, 150, 'Back the idea', `costs Orbs −${sz(c.backing.cost)} now`)}
    ${n(750, 160, 150, 'Ambitious Feurian', 'sound or reckless?')}
    ${a(750, 182, 682, 182, 'player backs')}${a(530, 182, 462, 182, `sound: ${pct(c.odds.roll, 1)}%`, '#17692d')}${a(260, 182, 192, 182, '', '#17692d')}
    ${a(105, 160, 105, 70, `holds back 1 per ${c.ambio.holdsBack}`, '#17692d', 62, 4)}
    ${n(20, 280, 170, 'Bold decision', `spends ${c.ambio.boldCost}: tide −${c.slip.afterBold} for good`)}
    ${n(260, 280, 200, 'More Ambio', 'more ideas, chances, wilder ideas')}
    ${n(530, 280, 150, 'Reckless idea', `damage, Ambio −${c.ambio.recklessLoss}`)}
    ${n(750, 280, 150, 'Ask around first', 'costs a conversation')}
    ${a(105, 204, 105, 278, 'enough of it', '#222', 42, 4)}${a(190, 200, 258, 286, '', '#17692d')}${a(605, 204, 605, 278, 'reckless', '#a3221a', 30, 4)}${a(825, 278, 825, 206, 'tells which', '#222', 36, 4)}
  </svg>`;
})();
frames.push({ id: 'influence', title: '4 · What drives what', sub: 'the loop the player has to find', html: `
  <p>Red arrows push Feuria down, green arrows push it up. The only green arrows start at Ambio, and getting Ambio costs Orbs now and can go wrong.</p>
  ${infl}
  <h3>Every cross-effect in the engine</h3>
  ${table(['When', 'Then', 'Size'], [
    [`${P.orbs} too low`, `${P.people} falls every season`, `−${sz(c.standing.orbsLowPeople)}`],
    [`${P.roots} too low`, `${P.people} falls every season`, `−${sz(c.standing.rootsLowPeople)}`],
    [`${P.aether} too low`, `${P.independence} slips faster`, `−${c.standing.aetherLowExtraSlip} extra`],
    [`${P.aether} too high`, `${P.roots} erodes every season`, `−${sz(c.standing.aetherHighRoots)}`],
    [`${P.independence} too high`, `${P.orbs} falls every season`, `−${sz(c.standing.independenceHighOrbs)}`],
    [`${P.roots} too high`, `${P.aether} cannot rise`, 'blocked'],
    [`${P.unity} too low`, 'the bold decision is locked', 'locked'],
    [`${P.unity} too high`, 'fewer conversations fit in a season', `${c.standing.unityHighBudget}`],
    [`${P.people} too low`, 'letters left open get dearer faster', `${c.openTask.growthWhenPeopleLow} steps`],
    [`${P.people} too high`, 'answers with a large cost are refused', 'refused'],
    [`${P.aether} ≥ ${c.odds.attractThreshold}`, `${P.orbs} +${c.aether.orbReturnPerQuarter} every season; more ideas (+${pct(c.odds.extraAetherBonus, 1)}); fewer reckless (−${pct(c.odds.aetherBetterIdeas, 1)})`, 'pays back'],
    [`${P.unity} ≥ ${c.odds.attractThreshold}`, 'more ambitious Feurians appear', `+${pct(c.odds.extraUnityBonus, 1)}`],
    [`${P.orbs} too high`, 'fewer ambitious Feurians appear (comfort)', `× ${c.odds.orbsHighFactor}`],
    ['any parameter red', 'troubles of the year need one more answer in their favour', `+${c.progress.redRaisesLine}`],
    ['a parameter in amber or red', 'events are more likely, and aim at it', `+${pct(c.events.nearRedBonus, 1)} each`],
  ])}` });

frames.push({ id: 'year', title: '5 · The shape of a year', sub: 'four seasons, one decision', html: `
  ${table(['', 'Winter', 'Spring', 'Summer', 'Autumn'], [
    ['Letters', 'first letters of both troubles', `trouble 1 decided at season's end`, `trouble 2 decided at season's end; all open letters close`, 'none'],
    ['Ambitious Feurians', 'one guaranteed in a random season 1 to 3; others by chance; from year 2 a high-risk one in winter', '', 'unanswered ones leave at season\'s end', 'none'],
    ['Events', `${pct(c.events.chance, 1)}% or more`, `${pct(c.events.chance, 1)}% or more`, `${pct(c.events.chance, 1)}% or more`, 'none'],
    ['Crisis letters', 'whenever a parameter was red at the end of the season before', '', '', 'yes'],
    ['Decision of the year', '', '', '', '<b>bold</b> (needs Ambio) or one of two <b>safe</b> variants'],
  ])}
  <h3>What one year of content holds</h3>
  ${table(['Year', 'Letters (two troubles + side story)', 'Ambitious Feurians', 'Decision', 'Sample content'], years.map((y, i) => [y.year, lettersPerYear[i], ideasPerYear[i], esc(y.turningPoint.title), y.mainTasks.map((m) => esc(m.title)).join(' · ')]), [0, 1, 2])}
  ${table(['Shared across all years', 'Count'], [
    ['Kinds of crisis (six parameters × too low / too high), each with its own letters', crisisKinds],
    ['Events that are troubles', troubles], ['Events that are chances (need Ambio)', chances],
    ['Events built from the player\'s own earlier choices (someone backed, someone turned away)', 2],
    ['Real-world problems in the data base that generated letters retell', database.length],
    ...(dataPoints ? [['Data points with sources behind those problems', dataPoints] as (string | number)[]] : []),
  ], [1])}
  <p class="note">${names.wise} speaks after a season in which something happened, each year a little plainer about which world this is: years 1 and 2 stay veiled and a check refuses any real-world name; year 3 may name real countries and the two powers; year 4 names Europe. From year 3 the real fact and its source are shown under his words. His farewell is printed in the final newspaper. Nobody else in the game ever uses a real-world name.</p>
  <p class="note">The player cannot hear everyone: a season fits about ${budget(7)} conversations when 7 are waiting. Which letters go unanswered is itself a choice.</p>` });

const resultRow = (choice: 'Bold' | 'Safe', labels: ResultLabel[]) => [`<b>${choice}</b>`, ...labels.map((l) => `<b>${LABEL_GAME[l]}</b><br>${effects(c.resultEffects[l])}`), choice === 'Bold' ? `tide −${c.slip.afterBold} for good, Ambio −${c.ambio.boldCost}` : `tide +${c.slip.afterSafe} for good; what it gives shrinks: ${c.safeWorth.map((w) => `${pct(w, 1)}%`).join(' → ')}`];
frames.push({ id: 'scenarios', title: '6 · Map of all possible scenarios', sub: 'every path through four years, and how often each is walked', wide: true, html: `
  <div class="cols"><div>
  <h3>One year can end in six ways</h3>
  ${table(['Decision', 'Both troubles solved', 'One solved', 'None solved', 'Lasting effect'], [resultRow('Bold', ['groundReady', 'boldHalf', 'overreach']), resultRow('Safe', ['soundConsolidation', 'holdingOn', 'decline'])])}
  <h3>How many paths there are</h3>
  ${table(['Counted as', 'Per year', 'Over four years'], [
    ['Result of the year (the six boxes above)', 6, (6 ** 4).toLocaleString('en')],
    ['Path code, as the generator receives it: decision × trouble 1 × trouble 2', '2 × 2 × 2 = 8', (8 ** 4).toLocaleString('en')],
    ['With the two safe variants told apart (they become world facts)', '3 × 2 × 2 = 12', (12 ** 4).toLocaleString('en')],
    ['With every ambitious Feurian backed or turned away as a world fact', '× 2 per idea', 'more than 80 million'],
  ], [1, 2])}
  <p class="note">The path code and the world facts are what the generator gets when it writes the next year, so year 2 of one game is not year 2 of another.</p>
  </div><div>
  <h3>How the ending is chosen: first match wins</h3>
  ${table(['#', 'Check', 'Ending'], [
    ['at any season', `a crisis letter not answered within ${c.crisis.quarters} season${c.crisis.quarters === 1 ? '' : 's'}`, '<span class="down">Feuria is lost</span>'],
    ['at any season', `${c.crisis.collapseAt} or more parameters red at once`, '<span class="down">Feuria comes apart</span>'],
    [1, 'after year 4: any parameter red', ENDING_NAME.outOfBalance], [2, 'no bold decision was ever taken', ENDING_NAME.stoodStill],
    [3, 'two or more bold decisions with no trouble solved', ENDING_NAME.overreached], [4, 'Ambio is 0', ENDING_NAME.spent],
    [5, 'the tide still takes Orbs or Independence', ENDING_NAME.heldForNow], [6, 'none of the above', `<span class="up">${ENDING_NAME.balanceThroughAmbition}</span>`]])}
  </div></div>
  <h3>The map, with real games played on it <span class="note" id="simnote" style="text-transform:none;letter-spacing:0;font-weight:400">: playing…</span></h3>
  <p class="note">Each box is a way a year can end. Line thickness is how many of the simulated games went that way. Hairlines are paths that exist but that no simulated game took. Red goes to a lost game.</p>
  <div id="map"></div>
  <h3>Endings by way of playing</h3>
  <div id="endings"><p class="note">playing…</p></div>` });

frames.push({ id: 'gemini', title: '7 · Gemini: what it writes, and how it is kept in line', sub: 'text only, never a number', html: `
  <h3>Writing a year</h3>
  ${flow(box('Engine state', 'year, path code, world facts, red zones'), arrow(), box('Data base', `${database.length} real problems with data points, retold in Feurian words`, 'dash'), arrow(), box('Gemini', 'JSON only, to a fixed schema', 'grey'), arrow(), box('Assemble', 'ids, writers, the hand-written decision, crises and events are added by code'), arrow(), box('Checks', 'validator + four word and data checks'), arrow('pass'), box('Engine', 'the year begins', 'key'))}
  ${flow(box('Checks fail', 'which sentence, which word', 'dash'), arrow(), box('Repair', 'only the failing sentences are rewritten'), arrow(), box('Up to 3 attempts', 'each with the errors of the last'), arrow('still failing'), box('Fallback', 'the hand-written sample year: the game never waits on a failure', 'grey'))}
  <h3>Rewriting each season's letters from the story</h3>
  ${flow(box('Engine', 'has already fixed who writes, about what, and what each answer does', 'key'), arrow('first drafts + what each answer does'), box('Story log', 'what the outsider did so far', 'dash'), arrow(), box('Gemini', 'rewrites the words only: same writer, same trouble, same two answers', 'grey'), arrow('checked one by one'), box('Letters that remember', 'a letter that fails its checks keeps its first draft'))}
  <p class="note">This is the second place where the split pays off: because effects are fixed before any text exists, the words of a letter can be rewritten mid-game without the rules noticing.</p>
  <h3>The referee: free text in, fixed table out</h3>
  ${flow(box('Player', 'types any answer to a letter', 'dash'), arrow(), box('Gemini as clerk', 'says what the order would raise and lower, measured against the two written answers. Told: nothing is free', 'grey'), arrow('labels only'), box('Engine rule', 'costs at least what it gives? at most three parameters? no Ambio?', 'key'), arrow('fails: once more, with the reason'), box('Accepted or refused', 'accepted: applied like any answer. Refused: one sentence from the clerk, no conversation spent'))}
  <p class="note">Tried live: "make everyone rich and happy for free" was read as Orbs down a little, People up a little. The model cannot hand out a free win, because the rule that judges its reading is in the engine and not in the prompt.</p>
  <h3>Consequences: written now, arriving later</h3>
  ${flow(box('An answer is given', 'written or the player\'s own'), arrow('about half the time'), box('Gemini', 'writes what this decision brings back in 2 to 4 seasons: a letter, two answers, a cost if ignored', 'grey'), arrow('validated'), box('Engine', 'plants it; nothing is shown', 'key'), arrow('seasons later'), box('Urgent letter', '"What you decided comes back", naming the old decision'))}
  <p class="note">This is the game's message as a mechanism: each decision seems sensible on the day, and the bill arrives later. No two games get the same bills.</p>
  <h3>The schema is the safeguard</h3>
  <p>An answer in the schema has two lists, <code>costs</code> and <code>helps</code>. Gemini can only name a parameter and a size in each. Direction comes from which list it is in, the number comes from the engine. The model has no field in which it could write a number.</p>
  <pre>"answers": [ { "label": "Build one leyline through all terrazones",
               "costs": [ { "param": "orbs",  "size": "medium" } ],
               "helps": [ { "param": "unity", "size": "small"  } ],
               "progress": "adds" } , … ]</pre>
  <h3>Checks on every generated text</h3>
  ${table(['Check', 'Catches', 'Why'], [
    ['Engine validator', 'a number anywhere, an unknown parameter, a letter without two answers, a trouble with fewer than three letters', 'content may never set a number'],
    ['Real-world names', 'countries, peoples, currencies, companies, institutions', 'the player must only half recognise the world'],
    ['Modern words', 'company, budget, subsidy, industry, programme …', 'the voice stays inside the world'],
    ['Loaded words (answers only)', 'ignore, abandon, look away …', 'neither answer may be framed as the wrong one'],
    ['Data rules', 'a letter that retells no data point, a trouble without its problem', 'every letter stands on a real fact'],
    ['Spread of costs', 'a year where more than 40% of the answers cost Orbs, or fewer than two bring Orbs in', 'otherwise Orbs only ever falls and every season ends in the same crisis'],
    ['Writers (by construction, not a check)', 'whoever writes crisis or urgent letters, and every ambitious Feurian, is left out of the list Gemini may pick letter writers from', 'nobody is a complainer in one year and a visionary in the next'],
  ])}
  <h3>Every call to Gemini in one game</h3>
  ${table(['Call', 'When', 'Input', 'Output', 'Measured', 'If it fails'], [
    ['Year', 'years 2 to 4, while the player reads the scene before it. Year 1 starts at once from the hand-written year', 'path code, world facts, red zones, problems of that year, the story log', 'scene, 2 troubles with letters, side story, ideas', 'about 8 to 10 s; 30 s limit', 'sample year'],
    ['Letters', 'at the start of each season', 'the first drafts, what each answer does, the story log', 'the same letters, reworded to continue the story', '25 s limit', 'the first drafts'],
    ['Outcome', 'after every answer', 'the letter, the answer, what the engine changed, the twist', '2 or 3 sentences that make the changes make sense', '1.1 to 2.6 s (3 calls)', 'a plain sentence'],
    ['Reading', 'when the player sends an answer of their own', 'the letter, the two written answers and what they do, the player\'s words', 'a short restatement, what it costs, what it helps', '1.1 to 9.4 s (5 calls)', 'a refusal from the clerk'],
    ['Consequence', 'after about half of the answers, while fewer than ' + c.seeds.maxWaiting + ' are waiting', 'the letter, the answer, who may write later, the story log', 'a later event with its letter and answers', '2.6 s (1 call)', 'no consequence'],
    ['${names.wise}', 'end of a season in which something happened: a trouble decided, a crisis begun or answered, an idea backed or lost, the decision of the year. Asked while the player reads the newspaper', 'what happened that season, up to 4 real problems from the data base with their facts', 'one or two sentences tying the season to one real fact, which keeps its numbers and its source', '15 s limit; at most 6 s on screen', 'the hand-written note of that year, or the bare fact'],
    ['Newspaper', 'end of every season', 'what happened, state in words', 'front page: headline, article, briefs, a voice, a notice, what to draw', 'shown when done, 12 s limit', 'template edition'],
    ['Monument', 'after the decision of the year', 'the decision, the choice, the result', 'one object to draw and its name', 'under 12 s limit', 'no monument'],
    ['Final edition', 'the end', 'the whole chronicle, the ending', 'the last newspaper', 'not timed here', 'plain edition'],
  ])}
  <p class="note">Model: gemini-flash-lite-latest, with gemini-flash-latest as second choice. The key stays on the server; the page only ever sees text.</p>` });

const count = (re: RegExp) => assets.filter((a) => re.test(a.name)).length;
frames.push({ id: 'f13', title: '8 · F13 Espresso: from one sentence to pixels on the map', sub: 'drawn during play', html: `
  <h3>During play</h3>
  ${flow(box('Engine event', 'a decision of the year, or a season without a fitting picture'), arrow(), box('Gemini', 'names ONE object and what it shows', 'grey'), arrow('word check'), box('F13 Espresso', 'draws it as flat vector shapes<br>35 to 60 s today, one at a time, retries', 'grey'), arrow('SVG, 70 to 200 paths'), box('Pixel converter', 'our code, in the game', 'key'), arrow(), box('Map or newspaper', 'appears when ready; the game never waits for it'))}
  <h3>What the converter does</h3>
  ${flow(box('1 · Read', 'every path: lines kept, curves cut into 6 straight pieces'), arrow(), box('2 · Fit', 'scaled into the target grid, standing on its bottom edge'), arrow(), box('3 · Sample', '9 points per pixel; the shape on top at most points wins; under half covered = empty'), arrow(), box('4 · Palette', `each colour snapped to the nearest of Teo\'s ${PALETTE.length}`), arrow(), box('5 · Calm', 'map: 6 colours at most, lone pixels removed. Paper: one ink, mid tones as dots'), arrow(), box('6 · Outline', 'dark line around the shape; saved as whole-pixel rectangles'))}
  ${table(['', 'What Espresso returned', 'On the map (24 × 20 pixels)', 'In the newspaper (ink, 96 pixels wide)'], [['stable', 'a heavy stone stable with double timber doors'], ['barge', 'a river barge loaded with sacks of grain'], ['wagon', 'a covered wagon']].map(([n, t]) => [
    `<span class="small">“${t}”</span>`, `<img class="pix white" src="/logic/${n}-espresso.svg" width="200" alt="">`, `<img class="pix" src="/logic/${n}-map.svg" width="144" height="120" alt="">`, `<img class="pix paper" src="/logic/${n}-ink.svg" width="288" alt="">`]))}
  <h3>Why it is built this way</h3>
  ${table(['What we found', 'What we did'], [
    ['Espresso draws one object well and a whole scene badly', 'it is only ever asked for one thing; scenes are composed by the game from pieces'],
    ['Its drawings are flat shapes in its own colours, each drawing a different size', 'the converter redoes size, palette and outline, so a drawing made mid-game matches art made by hand'],
    ['A drawing takes 35 to 60 seconds', 'nothing waits for it: the monument appears a season later, the engraving when it is done'],
    ['The same description gives a different drawing each time, and the key expires', 'every drawing is kept by its description; nothing is drawn twice'],
    ['A language model could ask for anything', 'the description passes the same word checks as all other text before it is drawn'],
    ['Espresso reads words literally and ignores style instructions (Teo\'s tests)', 'Gemini is told to describe how the thing looks, not what it is called, and the style is applied by our code'],
  ])}
  <h3>Before play: the art set (how it is made: frame 9)</h3>
  ${table(['Group', 'Pictures'], [
    ['Map: base in four seasons, terrain, places, units, banners, beacons, season sprites', count(/^(world-base|terrain-|place-|unit-|banner-|ambio-|season-)/)],
    ['Map: what a parameter in the red looks like, and the fleets of the two powers', count(/^(state-|presence-)/)],
    ['Characters: portraits and walking figures', count(/^(portrait-|body-)/)],
    ['Scenes: years, troubles (good and bad), decisions, crises', count(/^(year-|trouble-|tp\d|crisis-)/)],
    ['Newspaper, interface, icons, things', count(/^(paper-|ui-|icon-|thing-)/)],
    ['<b>All</b>', assets.length],
  ], [1])}
  <p class="note">${SECOND_FRAME.length} map pieces and ${BODIES.length} figures have a second frame, shown in turn, so the map moves. The map itself is not one picture: the game places each piece by name, hides a town when its crisis picture takes its place, and lays the season over it.</p>` });

frames.push({ id: 'art', title: '9 · The art pipeline: F13 to editable pixel art', sub: 'Teo\'s work, before play', html: `
  <p class="note">From Teo's write-up of 28 November. The numbers in this frame are his measurements; they were not measured again here.</p>
  <h3>One model call, then our own code</h3>
  ${flow(box('Character brief', 'short, how it looks; one character per request; "entire body, head to boots"'), arrow(), box('F13 Espresso', 'text to SVG: 40 to 100 shapes, each with a plain label (cloak, beard, staff crystal)', 'grey'), arrow(), box('1 · Chibi (optional)', 'head parts scaled up around the chin, at most 2.2 times: possible only because parts are named'), arrow(), box('2 · Draw into the grid', '64 samples per pixel, no blended colours'), arrow(), box('3 · Pixel → part', 'the part covering most of it, from 40%; eye and pupil win at 12%, orb and staff crystal at 15%'))}
  ${flow(box('4 · Repair labels', 'unnamed parts join a neighbour; stray colours move to their layer; skin layers keep only skin colour'), arrow(), box('5 · Style', 'one shared palette, shadow tone on each part\'s lower-right edge, 2-pixel eye, 1-pixel outline'), arrow(), box('Layered pixel SVG', 'character → part → tone, as merged rectangles. Corvin: 22 layers, from cloak to a one-pixel eye', 'key'), arrow(), box('The game', 'places it by name; a second frame with the same layers makes it move'))}
  <div class="cols"><div>
  <h3>Why Espresso, and what it cannot do</h3>
  ${table(['Finding', 'Consequence'], [
    ['It returns vectors with every part named', 'each pixel can remember its part: a cloak, a crystal or an eye can be recoloured or moved alone. A pixel-art image model returns one flat picture'],
    ['It ignores style instructions: no grid, no palette, no proportions', 'the style is enforced by code, the same way every time'],
    ['It reads words literally: "drake breeder" came back as a drake in an apron', 'briefs describe the look, not the lore, and say "human"'],
    ['A request for four characters drew only the first', 'one character per request'],
    ['It crops figures at the legs', 'briefs ask for the entire body'],
    ['Some labels are missing or wrong (a mustache labelled "face")', 'three repair rules move pixels to the right layer'],
    ['About one request a second; parallel requests failed; the key expires', 'one at a time with retries; every drawing is kept'],
  ])}
  </div><div>
  <h3>Measured</h3>
  ${table(['What', 'Number'], [
    ['Colours across the first four characters, before → after merging', '219 → 57'],
    ['Master palette for the whole art set', `${PALETTE.length} colours`],
    ['Pixels moved by the label repair, per character (first cast)', '9 to 39'],
    ['Ten-character test: 20 Espresso drawings', 'about 4 minutes'],
    ['Pixelizing those 20', 'about 2 seconds'],
    ['Asked for head and shoulders, drew the full body', '7 of 10'],
    ['Agents that each made one group of files', '37'],
    ['Groups passed by the art-director agent first time', '32 of 37'],
    ['Files in the art set, all passing the file-rule check', `${assets.length - 1}`],
  ], [1])}
  <h3>Three ways an element is made</h3>
  ${table(['Way', 'Used for'], [['Espresso → pixel converter', 'characters, objects, buildings, ships, creatures'], ['Drawn in code with the shared palette', 'terrain, season overlays, icons, interface'], ['Scene: code-drawn setting + Espresso figures placed on it', 'crises, years, troubles, decisions']])}
  </div></div>
  <h3>Two converters, one idea</h3>
  ${table(['', 'Teo\'s converter (before play, Python)', 'The game\'s converter (during play, in the game\'s code)'], [
    ['Keeps Espresso\'s part names as layers', 'yes: every pixel filed under its part', 'no: one flat drawing'],
    ['Samples per pixel', '64', '9'],
    ['Palette', 'the shared master palette', 'the same palette, then at most 6 colours on the map'],
    ['Tiny parts that matter', 'win at 12 to 15% coverage', 'can vanish at map size'],
    ['Checked by', 'an art-director agent and a file-rule check', 'word check on the description only'],
    ['Made for', 'art a designer can keep editing', 'a monument or an engraving that must simply appear'],
  ])}
  <p class="note">Still open in Teo's notes: a true 16 to 24 colour palette, inner outlines, animation-ready body regions, and talking and blinking portraits that sit on a separate branch and are not in the game yet.</p>` });

frames.push({ id: 'clickhouse', title: '10 · ClickHouse: every game written down, then asked questions', sub: 'one table, one row per step', wide: true, html: `
  <div class="cols"><div>
  <h3>What is written</h3>
  ${flow(box('Engine step', '<code>apply(state, action)</code> returns the new state and its events'), arrow(), box('Row builder', 'one row per action and per event, with the state after it. Pure code, shared by page and simulator'), arrow(), box('ClickHouse', 'table <code>events</code>, MergeTree, ordered by (type, ref, game, seq)', 'key'), arrow('as rows arrive'), box('Two materialized views', 'answers per letter and endings per way of playing, counted on insert: what the game asks during play reads a handful of rows'))}
  ${table(['Column', 'Holds'], [
    ['game_id, source, style, content', 'a random id; played or simulated; human or which automatic player; sample or generated content'],
    ['seq, year, quarter, ts', 'where in the game, and when it was written'],
    ['kind, type', 'action: answer, askAround, back, turnAway, turningPoint, endQuarter. event: crisisStarted, crisisCompleted, mainResolved, eventHappened, eventIgnored, ended'],
    ['ref, choice, label', 'which letter, idea, event or parameter; a or b, bold or safe, asked or blind; the words of the answer'],
    ['outcome', 'lucky or setback; success, failed or reckless; the result of the year; the ending'],
    ['roots … ambio, tide, red', 'the seven numbers after the step, what Orbs lose this season, how many are red'],
  ])}
  <p class="note">No personal data is written: a game is a random id. The page only ever talks to our own server; the address and password of the data base stay there.</p>
  </div><div>
  <h3>What it is used for</h3>
  ${table(['Use', 'Question asked', 'Where it shows'], [
    ['Other players', 'how did earlier games answer this same letter?', 'under the outcome of an answer: "Of N earlier answers, P in 100 chose the same"'],
    ['The ending in context', 'how did all recorded games end? how many took exactly this path? where do this game\'s seven numbers stand among all others?', 'under the final newspaper: "Your path was taken by 1 in N games", "more Orbs than 87 in 100 games"'],
    ['Balance', 'endings, losses and the tide by way of playing, over every game ever simulated', 'this frame, and the tuning of the config'],
    ['Which choices matter', 'each answer joined to how its game ended: after which answers are most games lost, or won?', 'this frame'],
    ['Does asking pay', 'ideas backed after asking around against ideas backed blind', 'this frame'],
  ])}
  <p class="note">Filling it: <code>npm run sim:load -- 2000</code> plays 2,000 games for each of five automatic players and writes every step. Played games are added as they are played.</p>
  </div></div>
  <h3>Live from the data base <span class="note" id="chnote" style="text-transform:none;letter-spacing:0;font-weight:400">: asking…</span></h3>
  <div id="chlive"><p class="note">asking…</p></div>` });

frames.push({ id: 'sound', title: '11 · Sound: a narrator, two tracks, and effects made in the browser', sub: 'Gradium for the voice', html: `
  ${flow(box('Briefing text', 'fixed, about 1,160 characters'), arrow('once'), box('Gradium', 'text to speech, one voice for the whole game', 'grey'), arrow('samples at 24 kHz'), box('Cache', 'kept by its text: the same words are paid for once'), arrow(), box('Page', 'plays after the first click; the music steps back while it speaks'))}
  ${table(['Sound', 'Made by', 'When', 'Cost'], [
    ['Narrator: the briefing', 'Gradium, recorded once', 'when the player enters', 'about 1,160 credits, once'],
    ['Narrator: the headline of each newspaper', 'Gradium, from the headline Gemini wrote that season', 'as the paper opens; the paper is held up to 5 s for it', 'one credit per character, about 50 a headline'],
    ['Music: "optimistic times" and "tense times"', 'two recorded tracks', 'tense while a crisis runs or something is red; one fades into the other', 'none'],
    ['Effects: seal, coin, bell, alarm, knock, tide…', 'waves and noise built in the browser, no files', 'on each action and event', 'none'],
  ])}
  <p class="note">Nothing else is spoken, on purpose: a voice for every letter would cost a few hundred credits a season.</p>` });

frames.push({ id: 'proof', title: '12 · How we know it holds', sub: 'tests, automatic players, real play', wide: true, html: `
  <div class="cols3"><div>
  <h3>Engine tests</h3>
  <p>26 tests on the rules alone, from a neutral world, so they hold whatever the numbers in the config are: the tide, Ambio, twists, events, crises, collapse, the decision, the path code.</p>
  </div><div>
  <h3>Automatic players</h3>
  <p>Five ways of playing run thousands of games against the engine. They only use what a player could know: whether an idea is reckless is read only after asking around. The table under the map in frame 6 is made by them, in this page, now; frame 10 shows the same question asked of 10,000 games in ClickHouse.</p>
  </div><div>
  <h3>The real page, played by a script</h3>
  <p>A driver clicks through the actual page in three styles and saves screens along the way, with sample content and with live Gemini and Espresso. That is how the first crisis was timed at 4 to 6 choices.</p>
  </div></div>
  <h3>What the numbers were tuned for</h3>
  <div id="targets"><p class="note">playing…</p></div>` });

// ---------- drawing the page ----------
const world = document.getElementById('world')!;
const view = document.getElementById('view')!;
const hud = document.getElementById('hud')!;
world.innerHTML = frames.map((f) => `<section class="frame ${f.wide ? 'wide' : ''}" id="${f.id}"><h2>${f.title} <i>${f.sub}</i></h2><div class="body">${f.html}</div></section>`).join('');

const GAP = 40, COL = 1000;
function layout(): void {
  let y = 0, col = 0, rowH = 0;
  for (const f of frames) {
    const el = document.getElementById(f.id)!;
    if (f.wide) { if (col) { y += rowH + GAP; col = 0; rowH = 0; } el.style.left = '0px'; el.style.top = `${y}px`; y += el.offsetHeight + GAP; continue; }
    el.style.left = `${col * COL}px`; el.style.top = `${y}px`;
    rowH = Math.max(rowH, el.offsetHeight);
    if (++col === 2) { y += rowH + GAP; col = 0; rowH = 0; }
  }
}

const cam = { x: 0, y: 0, k: 1 };
const HUD_W = 260;
function apply(): void {
  world.style.transform = `translate(${cam.x}px,${cam.y}px) scale(${cam.k})`;
  view.style.backgroundSize = `${24 * cam.k}px ${24 * cam.k}px`;
  view.style.backgroundPosition = `${cam.x}px ${cam.y}px`;
}
function zoomAt(px: number, py: number, k: number): void {
  const nk = Math.max(0.08, Math.min(3, k));
  cam.x = px - ((px - cam.x) / cam.k) * nk; cam.y = py - ((py - cam.y) / cam.k) * nk; cam.k = nk;
  apply();
}
let current = '';
function go(id: string): void {
  current = id;
  const vw = innerWidth - HUD_W, vh = innerHeight;
  if (id === 'all') {
    const w = 1960, h = Math.max(...frames.map((f) => { const el = document.getElementById(f.id)!; return el.offsetTop + el.offsetHeight; }));
    cam.k = Math.min((vw - 40) / w, (vh - 40) / h); cam.x = HUD_W + (vw - w * cam.k) / 2; cam.y = 20;
  } else {
    const el = document.getElementById(id)!;
    // a frame is shown at reading width, from its top; a frame that fits is shown whole
    cam.k = Math.min((vw - 40) / el.offsetWidth, 1.25);
    cam.x = HUD_W + (vw - el.offsetWidth * cam.k) / 2 - el.offsetLeft * cam.k; cam.y = 20 - el.offsetTop * cam.k;
  }
  apply(); drawHud();
  history.replaceState(null, '', `#${id}`);
}
function drawHud(): void {
  hud.innerHTML = `<b>Feuria: how it works</b><a data-go="all" class="${current === 'all' ? 'on' : ''}">0 · Everything</a>${frames.map((f) => `<a data-go="${f.id}" class="${current === f.id ? 'on' : ''}">${f.title}</a>`).join('')}
    <div class="tools"><button data-zoom="-1">−</button><button data-zoom="1">+</button></div>
    <div class="hint">Drag to move. Pinch, or hold Ctrl or ⌘ and scroll, to zoom. Keys 0 to 9 jump to a frame. All numbers are read from the game's config; the scenario map is played in this page.</div>`;
}
hud.addEventListener('click', (e) => {
  const t = e.target as HTMLElement;
  if (t.dataset.go) go(t.dataset.go);
  if (t.dataset.zoom) zoomAt(HUD_W + (innerWidth - HUD_W) / 2, innerHeight / 2, cam.k * (t.dataset.zoom === '1' ? 1.25 : 0.8));
});
let drag: { x: number; y: number } | null = null;
view.addEventListener('pointerdown', (e) => { drag = { x: e.clientX - cam.x, y: e.clientY - cam.y }; view.classList.add('drag'); view.setPointerCapture(e.pointerId); });
view.addEventListener('pointermove', (e) => { if (!drag) return; cam.x = e.clientX - drag.x; cam.y = e.clientY - drag.y; apply(); });
const drop = () => { drag = null; view.classList.remove('drag'); };
view.addEventListener('pointerup', drop); view.addEventListener('pointercancel', drop);
view.addEventListener('wheel', (e) => {
  e.preventDefault();
  if (e.ctrlKey || e.metaKey) zoomAt(e.clientX, e.clientY, cam.k * Math.exp(-e.deltaY * 0.01));
  else { cam.x -= e.deltaX; cam.y -= e.deltaY; apply(); }
}, { passive: false });
addEventListener('keydown', (e) => {
  if (e.key >= '0' && e.key <= '9') { const n = Number(e.key); go(n === 0 ? 'all' : frames[n - 1]?.id ?? 'all'); }
  const step = 120;
  if (e.key === 'ArrowLeft') { cam.x += step; apply(); } if (e.key === 'ArrowRight') { cam.x -= step; apply(); }
  if (e.key === 'ArrowUp') { cam.y += step; apply(); } if (e.key === 'ArrowDown') { cam.y -= step; apply(); }
  if (e.key === '+' || e.key === '=') zoomAt(innerWidth / 2, innerHeight / 2, cam.k * 1.25);
  if (e.key === '-') zoomAt(innerWidth / 2, innerHeight / 2, cam.k * 0.8);
});
const start = () => { layout(); const want = location.hash.slice(1); go(frames.some((f) => f.id === want) ? want : 'all'); };
start();

// ---------- real games, played here, to fill the scenario map ----------
const STYLES: [string, string][] = [
  ['balanced', 'Careful: asks around, solves troubles at the root, bold when the ground is ready'],
  ['neverAsks', 'Backs every idea without asking around'],
  ['alwaysBold', 'Pushes everything: every idea, every hard answer, bold whenever possible'],
  ['alwaysSafe', 'Never takes a risk: turns ideas away, always safe'],
];
const GAMES = 250;
interface Tally { games: number; node: number[][]; edge: number[][][]; lostAt: number[]; lostFrom: number[][]; start: number[]; ending: Record<string, number>; endEdge: number[][]; firstCrisis: number[]; turned: number; collapse: number }
const empty = (): Tally => ({ games: 0, node: [0, 1, 2, 3].map(() => LABELS.map(() => 0)), edge: [0, 1, 2].map(() => LABELS.map(() => LABELS.map(() => 0))), lostAt: [0, 0, 0, 0],
  lostFrom: [0, 1, 2, 3].map(() => LABELS.map(() => 0)), start: LABELS.map(() => 0), ending: {}, endEdge: LABELS.map(() => ENDINGS.map(() => 0)), firstCrisis: [], turned: 0, collapse: 0 });
function tally(t: Tally, style: string, seed: number): void {
  const s = play(c, seed, bots[style], yearContent).state;
  t.games++;
  const path = s.path.map((p) => LABELS.indexOf(p.label));
  path.forEach((l, y) => { t.node[y][l]++; if (y === 0) t.start[l]++; else t.edge[y - 1][path[y - 1]][l]++; });
  if (s.crises.length) t.firstCrisis.push(s.crises[0].started);
  if (s.ended?.kind === 'lost') {
    const y = s.ended.year - 1;
    t.lostAt[y]++; if (y > 0 && path[y - 1] !== undefined) t.lostFrom[y][path[y - 1]]++;
    if (s.ended.collapse) t.collapse++;
  } else if (s.ended?.kind === 'final') {
    t.ending[s.ended.type] = (t.ending[s.ended.type] ?? 0) + 1;
    t.endEdge[path[3]][ENDINGS.indexOf(s.ended.type)]++;
    const td = tide(s); if (td.orbs <= 0 && td.independence <= 0) t.turned++;
  }
}
function drawMap(t: Tally): string {
  const X = [210, 560, 910, 1260], EX = 1640, W = 190, H = 40, Y0 = 30, DY = 62, LY = Y0 + 6 * DY + 34;
  const ny = (i: number) => Y0 + i * DY;
  const wd = (n: number) => (n ? Math.max(1.2, (26 * n) / t.games) : 0.4);
  const line = (x1: number, y1: number, x2: number, y2: number, n: number, col: string) =>
    `<path d="M${x1} ${y1}C${(x1 + x2) / 2} ${y1},${(x1 + x2) / 2} ${y2},${x2} ${y2}" fill="none" stroke="${n ? col : '#bbb'}" stroke-width="${wd(n)}" opacity="${n ? 0.55 : 0.5}"/>`;
  let out = '';
  // from the start to year 1, between the years, and to "lost"
  LABELS.forEach((_, j) => { out += line(120, ny(2) + H / 2 + 31, X[0], ny(j) + H / 2, t.start[j], '#333'); });
  out += line(120, ny(2) + H / 2 + 31, X[0], LY + 18, t.lostAt[0], '#a3221a');
  for (let y = 0; y < 3; y++) LABELS.forEach((_, i) => { LABELS.forEach((__, j) => { out += line(X[y] + W, ny(i) + H / 2, X[y + 1], ny(j) + H / 2, t.edge[y][i][j], '#333'); }); out += line(X[y] + W, ny(i) + H / 2, X[y + 1], LY + 18, t.lostFrom[y + 1][i], '#a3221a'); });
  LABELS.forEach((_, i) => ENDINGS.forEach((__, j) => { out += line(X[3] + W, ny(i) + H / 2, EX, ny(j) + H / 2, t.endEdge[i][j], j === 0 ? '#17692d' : '#333'); }));
  // the boxes
  out += `<rect x="20" y="${ny(2) + 31}" width="100" height="${H}" fill="#111"/><text x="70" y="${ny(2) + 56}" text-anchor="middle" fill="#fff" font-weight="700">Start</text>`;
  X.forEach((x, y) => {
    out += `<text x="${x + W / 2}" y="16" text-anchor="middle" font-weight="700">Year ${y + 1}</text>`;
    LABELS.forEach((l, i) => { const n = t.node[y][i]; out += `<rect x="${x}" y="${ny(i)}" width="${W}" height="${H}" fill="${i < 3 ? '#fff' : '#eee'}" stroke="#222"/><text x="${x + 8}" y="${ny(i) + 17}" font-weight="700">${LABEL_NAME[l]}</text><text x="${x + 8}" y="${ny(i) + 33}" fill="#444">${LABEL_GAME[l]}</text><text x="${x + W - 8}" y="${ny(i) + 17}" text-anchor="end">${pct(n, t.games)}%</text>`; });
    out += `<rect x="${x}" y="${LY}" width="${W}" height="36" fill="#fbe9e7" stroke="#a3221a"/><text x="${x + 8}" y="${LY + 22}" fill="#a3221a" font-weight="700">Lost in year ${y + 1}</text><text x="${x + W - 8}" y="${LY + 22}" text-anchor="end" fill="#a3221a">${pct(t.lostAt[y], t.games)}%</text>`;
  });
  out += `<text x="${EX + 130}" y="16" text-anchor="middle" font-weight="700">Ending</text>`;
  ENDINGS.forEach((e, j) => { const n = t.ending[e] ?? 0; out += `<rect x="${EX}" y="${ny(j)}" width="270" height="${H}" fill="${j === 0 ? '#e6f2e8' : '#fff'}" stroke="${j === 0 ? '#17692d' : '#222'}"/><text x="${EX + 8}" y="${ny(j) + 25}" font-weight="${j === 0 ? 700 : 400}">${ENDING_NAME[e]}</text><text x="${EX + 262}" y="${ny(j) + 25}" text-anchor="end">${pct(n, t.games)}%</text>`; });
  return `<svg viewBox="0 0 1930 ${LY + 50}" width="1930" height="${LY + 50}">${out}</svg>`;
}
async function simulate(): Promise<void> {
  const per: Record<string, Tally> = {}, all = empty();
  const note = document.getElementById('simnote')!;
  for (const [style] of STYLES) {
    per[style] = empty();
    for (let seed = 1; seed <= GAMES; seed++) {
      tally(per[style], style, seed); tally(all, style, seed);
      if (seed % 25 === 0) { note.textContent = `: playing… ${all.games} of ${STYLES.length * GAMES} games`; await new Promise((r) => setTimeout(r)); }
    }
  }
  note.textContent = `: ${all.games} games, ${GAMES} for each of ${STYLES.length} ways of playing, seeds 1 to ${GAMES}`;
  document.getElementById('map')!.innerHTML = drawMap(all);
  const lost = (t: Tally) => t.lostAt.reduce((a, b) => a + b, 0);
  const cell = (n: number, of: number, cls = 'mid') => `<span class="bar ${cls}" style="width:${pct(n, of) * 0.9}px"></span> ${pct(n, of)}%`;
  document.getElementById('endings')!.innerHTML = table(['Way of playing', 'Lost', ...ENDINGS.map((e) => ENDING_NAME[e]), 'Tide turned', 'First crisis (season)'],
    STYLES.map(([style, text]) => { const t = per[style]; const fc = t.firstCrisis.length ? (t.firstCrisis.reduce((a, b) => a + b, 0) / t.firstCrisis.length).toFixed(1) : '–';
      return [text, cell(lost(t), t.games, 'bad'), ...ENDINGS.map((e, j) => cell(t.ending[e] ?? 0, t.games, j === 0 ? 'good' : 'mid')), `${pct(t.turned, t.games)}%`, fc]; }), [10]);
  const b = per.balanced, safe = per.alwaysSafe, blind = per.neverAsks;
  const yes = (ok: boolean) => (ok ? '<span class="up">holds</span>' : '<span class="down">does not hold</span>');
  document.getElementById('targets')!.innerHTML = table(['The game should', 'Measured in this page', ''], [
    ['put the player in a crisis early', `careful play: first crisis in season ${(b.firstCrisis.reduce((a, x) => a + x, 0) / Math.max(1, b.firstCrisis.length)).toFixed(1)} on average`, yes(b.firstCrisis.reduce((a, x) => a + x, 0) / Math.max(1, b.firstCrisis.length) <= 2)],
    ['never end a game in year 1', `lost in year 1: ${pct(all.lostAt[0], all.games)}% of all games`, yes(all.lostAt[0] === 0)],
    ['make standing still a losing way to play', `always safe: ${pct(safe.ending.balanceThroughAmbition ?? 0, safe.games)}% good ending, ${pct(lost(safe), safe.games)}% lost`, yes((safe.ending.balanceThroughAmbition ?? 0) === 0)],
    ['make the good ending hard but reachable', `careful play: ${pct(b.ending.balanceThroughAmbition ?? 0, b.games)}% good ending`, yes(pct(b.ending.balanceThroughAmbition ?? 0, b.games) >= 8 && pct(b.ending.balanceThroughAmbition ?? 0, b.games) <= 40)],
    ['reward asking around before backing an idea', `good ending: careful ${pct(b.ending.balanceThroughAmbition ?? 0, b.games)}%, without asking ${pct(blind.ending.balanceThroughAmbition ?? 0, blind.games)}%; lost: ${pct(lost(b), b.games)}% against ${pct(lost(blind), blind.games)}%`, yes((b.ending.balanceThroughAmbition ?? 0) > (blind.ending.balanceThroughAmbition ?? 0) && lost(b) < lost(blind))],
    ['tie the good ending to Ambio', `tide turned in ${pct(b.turned, b.games)}% of careful games and ${pct(safe.turned, safe.games)}% of always-safe games`, yes(safe.turned === 0 && b.turned > 0)],
  ]) + `<p class="note">The careful automatic player sees the effects of each answer, which a person does not. People will reach the good ending less often than it does.</p>`;
  const keep = current; layout(); go(keep || 'all');
}
void simulate();

// ---------- ClickHouse: asked live, through our own server ----------
interface ChAnswer { rows: Record<string, string | number>[]; ms: number; read: number; error: string }
async function clickhouse(): Promise<void> {
  const note = document.getElementById('chnote')!, live = document.getElementById('chlive')!;
  const done = () => { const keep = current; layout(); go(keep || 'all'); };
  try {
    const g = await (await fetch('/api/stats', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ kind: 'dashboard' }) })).json();
    if (g.off) { note.textContent = ': not connected'; live.innerHTML = '<p class="down">No data base is connected. Set CLICKHOUSE_URL, CLICKHOUSE_USER and CLICKHOUSE_PASSWORD in .env, restart the server, and run <code>npm run sim:load</code>.</p>'; return done(); }
    if (g.error) { note.textContent = ': error'; live.innerHTML = `<p class="down">${esc(String(g.error))}</p>`; return done(); }
    const A = g.answers as Record<string, ChAnswer>;
    const o = A.overview.rows[0] ?? {};
    note.textContent = `: data base "${g.database}", ${Number(o.total_rows ?? 0).toLocaleString('en')} rows from ${Number(o.games ?? 0).toLocaleString('en')} games (${Number(o.played ?? 0).toLocaleString('en')} played, ${Number(o.simulated ?? 0).toLocaleString('en')} simulated)`;
    const block = (title: string, a: ChAnswer, head: string[], cols: string[], numeric: number[]) => `<div><h3>${title}</h3>${a.error ? `<p class="down">${esc(a.error)}</p>` : table(head, a.rows.map((r) => cols.map((k) => (typeof r[k] === 'string' ? esc(String(r[k])) : String(r[k])))), numeric)}<p class="note small">${a.ms} ms, ${a.read.toLocaleString('en')} rows read, as ClickHouse reports it</p></div>`;
    // the tide as one row per way of playing, one column per season
    const seasons = [...new Set(A.tide.rows.map((r) => Number(r.season)))].sort((x, y) => x - y);
    const styles = [...new Set(A.tide.rows.map((r) => String(r.style)))];
    const tideTable = table(['Way of playing', ...seasons.map((s) => `Y${Math.ceil(s / 4)} S${((s - 1) % 4) + 1}`)], styles.map((st) => [st, ...seasons.map((s) => { const r = A.tide.rows.find((x) => String(x.style) === st && Number(x.season) === s); return r ? String(r.avg_tide) : ''; })]), seasons.map((_, i) => i + 1));
    live.innerHTML = `<div class="cols">
      ${block('Endings by way of playing (%)', A.byStyle, ['Style', 'Games', 'Good ending', 'Lost', 'of which collapse'], ['style', 'games', 'good', 'lost', 'collapse'], [1, 2, 3, 4])}
      ${block('Backing an idea: after asking around, or blind (%)', A.asking, ['Backed', 'Ideas', 'Worked', 'Reckless'], ['choice', 'backed', 'worked', 'reckless'], [1, 2, 3])}
      ${block('Answers after which most games were lost', A.deadliest, ['Letter', 'Answer', 'Words', 'Games', 'Lost %'], ['ref', 'choice', 'label', 'games', 'lost'], [3, 4])}
      ${block('Answers after which most games reached the good ending', A.luckiest, ['Letter', 'Answer', 'Words', 'Games', 'Good %'], ['ref', 'choice', 'label', 'games', 'good'], [3, 4])}
      </div>
      <h3>What Orbs lose per season, averaged over every recorded game: the tide, by way of playing</h3>${A.tide.error ? `<p class="down">${esc(A.tide.error)}</p>` : tideTable}<p class="note small">${A.tide.ms} ms, ${A.tide.read.toLocaleString('en')} rows read. A number at or below 0 means the tide has turned.</p>
      ${block('Which crises start most', A.crises, ['Crisis', 'Year', 'Times'], ['ref', 'year', 'n'], [1, 2])}`;
  } catch { note.textContent = ': not reachable'; live.innerHTML = '<p class="down">The server did not answer.</p>'; }
  done();
}
void clickhouse();

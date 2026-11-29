import assert from 'node:assert/strict';
import { test } from 'node:test';
import { defaultConfig } from '../config.ts';
import { placeholderYear } from '../content/placeholder.ts';
import { apply, boldLock, eventById, nearRed, ownAnswerProblems, tide, twisted, createGame, legalActions, mainLine, openTasks, pathCode, scenarioContext, validateYear } from './index.ts';
import type { Action, Config, GameEvent, GameState } from './index.ts';

// The rules are tested from a world that starts in the middle with wide safe bands, whatever the real numbers are.
const LEVEL = { roots: 50, orbs: 50, aether: 50, unity: 50, people: 50, independence: 50, ambio: 0 };
const WIDE = () => Object.fromEntries(['roots', 'orbs', 'aether', 'unity', 'people', 'independence'].map((p) => [p, { low: 20, high: 80 }])) as Config['redZones'];
const cfg = (patch: Partial<Config> = {}): Config => ({ ...structuredClone(defaultConfig), paramStart: { ...LEVEL }, redZones: WIDE(), crisis: { ...defaultConfig.crisis, letters: 2, collapseAt: 0 }, twist: { chance: 0, luckyShare: 0.5 }, ...patch });
function start(config = cfg(), seed = 1): GameState {
  const s = createGame(config, seed);
  return apply(s, { type: 'beginYear', content: placeholderYear(scenarioContext(s)) }).state;
}
function run(s: GameState, ...actions: Action[]): { state: GameState; events: GameEvent[] } {
  const events: GameEvent[] = [];
  for (const a of actions) {
    const r = apply(s, a);
    s = r.state;
    events.push(...r.events);
  }
  return { state: s, events };
}
const END: Action = { type: 'endQuarter' };
const set = (s: GameState, params: Partial<GameState['params']>): GameState => ({ ...s, params: { ...s.params, ...params } });
/** Ends quarters, answering the turning point safely and beginning new years, until `stop` or the end. */
function idle(s: GameState, quarters: number): { state: GameState; events: GameEvent[] } {
  const events: GameEvent[] = [];
  for (let i = 0; i < quarters && s.phase !== 'ended'; i++) {
    const actions: Action[] = [];
    if (s.phase === 'awaitingYear') actions.push({ type: 'beginYear', content: placeholderYear(scenarioContext(s)) });
    const r1 = run(s, ...actions);
    s = r1.state;
    const r2 = run(s, ...(s.quarter === 4 && !s.turningPointChosen ? [{ type: 'turningPoint', choice: 's1' } as Action] : []), END);
    s = r2.state;
    events.push(...r1.events, ...r2.events);
  }
  return { state: s, events };
}

test('placeholder content passes the validator for all four years', () => {
  for (let year = 1; year <= 4; year++)
    assert.deepEqual(validateYear(placeholderYear({ year, pathCode: '', facts: [], params: defaultConfig.paramStart, redZones: [] })), []);
});

test('content may not hold a number or move Ambio', () => {
  const c = placeholderYear({ year: 1, pathCode: '', facts: [], params: defaultConfig.paramStart, redZones: [] });
  const withNumber = structuredClone(c) as any;
  withNumber.mainTasks[0].symptoms[0].answers[0].effects[0].amount = 40;
  assert.match(validateYear(withNumber).join('\n'), /may not contain a number/);
  const withAmbio = structuredClone(c) as any;
  withAmbio.sideQuests[0].tasks[0].answers[0].effects[0].param = 'ambio';
  assert.match(validateYear(withAmbio).join('\n'), /forbidden parameter/);
  assert.throws(() => apply(createGame(cfg(), 1), { type: 'beginYear', content: withAmbio }), /invalid content/);
});

test('Orbs and Independence slip every quarter, even when the player does nothing', () => {
  const s = start();
  const after = apply(s, END).state;
  assert.equal(after.params.orbs, s.params.orbs - defaultConfig.slip.orbs);
  assert.equal(after.params.independence, s.params.independence - defaultConfig.slip.independence);
  assert.equal(after.quarter, 2);
});

test('an answer moves parameters by the fixed table and the progress of its main task', () => {
  const s = start();
  const t = openTasks(s).find((x) => x.source.kind === 'main')!;
  const e = t.content.answers[0].effects[0];
  const r = apply(s, { type: 'answer', taskId: t.id, answer: 'a' });
  assert.equal(r.state.params[e.param], s.params[e.param] - defaultConfig.effectSizes[e.size]);
  assert.equal(r.state.mains[(t.source as any).index].progress, 1);
  assert.equal(r.state.params.ambio, 0);
});

test('the clock limits the conversations in a quarter', () => {
  let s = start(cfg({ clock: { base: 0, perConversation: 0.3, secondsPerConversation: 20 } }));
  const budget = s.clock.budget;
  assert.ok(budget < openTasks(s).length + 1);
  for (let i = 0; i < budget; i++) s = apply(s, legalActions(s).find((a) => a.type === 'answer')!).state;
  assert.deepEqual(legalActions(s), [END]);
});

test('a task left open lowers People each quarter and its costs grow', () => {
  const s = start();
  const open = openTasks(s).length;
  const after = apply(s, END).state;
  assert.equal(after.params.people, s.params.people - open * defaultConfig.effectSizes.small);
  assert.ok(openTasks(after).filter((t) => t.growth === 1).length >= 1);
});

test('a main task resolves on its deadline: failed when ignored, succeeded when past the line', () => {
  const ignored = idle(start(), 3);
  const resolved = ignored.events.filter((e) => e.type === 'mainResolved');
  assert.deepEqual(resolved.map((e: any) => e.success), [false, false]);

  let s = start();
  for (let q = 0; q < 3; q++) {
    for (const t of openTasks(s)) if (t.source.kind === 'main' && s.clock.used < s.clock.budget) s = apply(s, { type: 'answer', taskId: t.id, answer: 'a' }).state;
    s = apply(s, END).state;
  }
  assert.deepEqual(s.mains.map((m) => m.result), [true, true]);
});

test('a red parameter raises the line, capped at the number of symptoms', () => {
  const s = start();
  assert.equal(mainLine(s, 0), 2); // three symptoms: more than half
  assert.equal(mainLine(set(s, { roots: 5 }), 0), 3);
  const high = cfg();
  high.progress.redRaisesLine = 9;
  assert.equal(mainLine(set(start(high), { roots: 5 }), 0), 3);
});

test('entering a red zone starts a crisis; not completing it in time loses the game', () => {
  const s = set(start(), { roots: 10 });
  const r = idle(s, 3);
  const started = r.events.find((e) => e.type === 'crisisStarted') as any;
  assert.equal(started.param, 'roots');
  assert.equal(started.side, 'low');
  assert.equal(r.state.phase, 'ended');
  assert.deepEqual(r.state.ended, { kind: 'lost', param: 'roots', side: 'low', year: 1, quarter: 1 + defaultConfig.crisis.quarters });
});

test('a crisis completed in time returns the parameter to the safe zone', () => {
  let s = apply(set(start(), { roots: 10 }), END).state;
  const tasks = openTasks(s).filter((t) => t.source.kind === 'crisis');
  assert.equal(tasks.length, 2);
  s = { ...s, clock: { budget: 99, used: 0 } };
  const r = run(s, ...tasks.map((t) => ({ type: 'answer', taskId: t.id, answer: 'a' }) as Action));
  assert.ok(r.events.some((e) => e.type === 'crisisCompleted'));
  assert.equal(r.state.params.roots, cfg().redZones.roots.low + defaultConfig.crisis.returnMargin);
  const after = idle(r.state, 3).state.ended;
  assert.ok(after?.kind !== "lost" || after.param !== "roots", JSON.stringify(after)); // the roots crisis itself is never what loses it
});

test('the turning point must be answered, and bold is locked without Ambio or with Unity too low', () => {
  const s = idle(start(), 3).state;
  assert.equal(s.quarter, 4);
  assert.throws(() => apply(s, END), /turning point must be answered/);
  assert.deepEqual(boldLock(s), ['ambio']);
  assert.throws(() => apply(s, { type: 'turningPoint', choice: 'bold' }), /locked/);
  assert.deepEqual(boldLock(set(s, { ambio: 5, unity: 10 })), ['unity']);
  const rich = set(s, { ambio: 5 });
  const r = apply(rich, { type: 'turningPoint', choice: 'bold' });
  assert.equal(r.state.params.ambio, 5 - defaultConfig.ambio.boldCost);
  assert.equal(r.state.slip.orbs, defaultConfig.slip.orbs - defaultConfig.slip.afterBold);
  assert.equal(r.state.path[0].label, 'overreach'); // both main tasks failed
  assert.equal(pathCode(r.state), 'B--');
});

test('each safe choice is worth less, speeds up the slip and is recorded as a world fact', () => {
  const patient = cfg();
  patient.crisis.quarters = 99; // this test is about safe choices, not about crises
  let s = idle(start(patient), 3).state;
  const gains: number[] = [];
  for (let year = 1; year <= 3; year++) {
    const before = s.params.orbs;
    const r = apply(s, { type: 'turningPoint', choice: 's1' });
    gains.push((r.events.find((e) => e.type === 'param' && e.param === 'orbs' && e.reason === 'safeOption') as any).delta);
    assert.equal(r.state.slip.orbs, defaultConfig.slip.orbs + year * defaultConfig.slip.afterSafe + (year - 1) * defaultConfig.slip.perYear);
    assert.ok(before <= 100);
    s = r.state;
    for (let q = 0; q < 4; q++) s = set(idle(s, 1).state, { orbs: 50, independence: 50, people: 50, aether: 50 }); // keep the world out of the red for this test
  }
  assert.ok(gains[0] > gains[1] && gains[1] > gains[2], `gains should shrink: ${gains}`);
  assert.equal(s.facts.filter((f) => f.kind === 'safeVariant').length, 3);
});

test('ambitious Feurians: at least one a year, asking reveals, reckless shown costs nothing to turn away', () => {
  for (let seed = 1; seed <= 20; seed++) {
    const r = idle(start(cfg({ rules: { ambitionUnanswered: 'lapses' } }), seed), 3);
    assert.ok(r.events.some((e) => e.type === 'ambitionAppeared') || start(cfg(), seed).ambitions.length > 0, `seed ${seed}`);
  }
  let s = start();
  while (s.ambitions.length === 0) s = apply(s, END).state;
  const a = s.ambitions[0];
  s = { ...s, ambitions: [{ ...a, reckless: true }], clock: { budget: 99, used: 0 } };
  const unknown = apply(s, { type: 'turnAway', ambitionId: a.id });
  assert.equal(unknown.state.params.independence, s.params.independence - defaultConfig.effectSizes.medium);
  const asked = apply(s, { type: 'askAround', ambitionId: a.id });
  assert.equal(asked.state.clock.used, 1);
  const known = apply(asked.state, { type: 'turnAway', ambitionId: a.id });
  assert.equal(known.state.params.independence, s.params.independence);
  const backed = apply(s, { type: 'back', ambitionId: a.id });
  assert.equal(backed.state.params.ambio, 0);
  assert.ok(backed.events.some((e) => e.type === 'backed' && e.outcome === 'reckless'));
});

test('backing a sound idea costs orbs and gains Ambio only when the roll succeeds', () => {
  const outcomes = new Set<string>();
  for (let seed = 1; seed <= 40; seed++) {
    let s = start(cfg(), seed);
    while (s.ambitions.length === 0) s = apply(s, END).state;
    const a = s.ambitions[0];
    s = { ...s, ambitions: [{ ...a, reckless: false }], clock: { budget: 99, used: 0 } };
    const r = apply(s, { type: 'back', ambitionId: a.id });
    const outcome = (r.events.find((e) => e.type === 'backed') as any).outcome;
    outcomes.add(outcome);
    assert.equal(r.state.params.ambio, outcome === 'success' ? defaultConfig.ambio.soundSuccess : defaultConfig.ambio.soundFailed); // trying counts too
    assert.ok(r.state.params.orbs < s.params.orbs);
  }
  assert.deepEqual([...outcomes].sort(), ['failed', 'success']);
});

test('four years give a path code of four parts and a final ending', () => {
  const patient = cfg();
  patient.crisis.quarters = 99; // an idle player lets everyone leave: this test is about the path, not about crises
  let s = start(patient);
  for (let i = 0; i < 16 && s.phase !== 'ended'; i++) s = set(idle(s, 1).state, { orbs: 50, independence: 50, people: 50, unity: 50, roots: 50, aether: 50 });
  assert.equal(s.ended?.kind, 'final');
  assert.match(pathCode(s), /^[BS][+-][+-]( [BS][+-][+-]){3}$/);
  assert.equal(scenarioContext(s).pathCode, pathCode(s));
});

test('the same seed and the same actions give the same game', () => {
  const play = () => JSON.stringify(idle(start(cfg(), 7), 16).state.params);
  assert.equal(play(), play());
});

test('the guaranteed ambitious Feurian still appears when extra ones came first', () => {
  const eager = cfg();
  eager.odds.extraBase = 1;
  for (let seed = 1; seed <= 30; seed++) {
    let s = createGame(eager, seed);
    const c = placeholderYear(scenarioContext(s));
    c.ambitions = c.ambitions.slice(0, 2);
    s = apply(s, { type: 'beginYear', content: c }).state;
    const r = idle(s, 3);
    assert.equal([...s.ambitions, ...r.events.filter((e) => e.type === 'ambitionAppeared')].length, 2, `seed ${seed}`);
  }
});

const withEvent = (weak?: 'orbs') => {
  const c = cfg({ events: { fromYear: 1, chance: 1, nearRedBonus: 0, opportunityAmbio: 99, opportunityShare: 0 } });
  const s0 = createGame(c, 3);
  const content = placeholderYear(scenarioContext(s0));
  const mk = (id: string, w?: 'orbs') => ({ id, title: id, text: id, weak: w, ignored: [{ param: 'unity' as const, dir: 'down' as const, size: 'large' as const }],
    task: { id: `${id}-letter`, title: id, text: id, from: id, answers: [{ id: 'a' as const, label: 'a', effects: [{ param: 'orbs' as const, dir: 'down' as const, size: 'small' as const }] }, { id: 'b' as const, label: 'b', effects: [] }] as any } });
  content.events = [mk('plain'), mk('fits', weak)];
  return { c, s0, content };
};

test('an event arrives as one urgent letter, and costs its own price when the season ends unanswered', () => {
  const { s0, content } = withEvent();
  const r = apply(s0, { type: 'beginYear', content });
  const happened = r.events.find((e) => e.type === 'eventHappened') as any;
  assert.ok(happened);
  assert.ok(openTasks(r.state).some((t) => t.id === happened.taskId && t.source.kind === 'event'));
  const ended = apply(r.state, END);
  assert.ok(ended.events.some((e) => e.type === 'eventIgnored' && e.eventId === happened.eventId));
  assert.ok(ended.events.some((e) => e.type === 'param' && e.param === 'unity' && e.reason === 'eventIgnored' && e.delta === -defaultConfig.effectSizes.large));
  assert.ok(!ended.state.tasks.some((t) => t.id === happened.taskId && t.status === 'open'));
});

test('an answered event costs only its answer, and no event happens twice', () => {
  const { s0, content } = withEvent();
  let r = apply(s0, { type: 'beginYear', content });
  const first = (r.events.find((e) => e.type === 'eventHappened') as any);
  r = apply(r.state, { type: 'answer', taskId: first.taskId, answer: 'a' });
  const next = apply(r.state, END);
  assert.ok(!next.events.some((e) => e.type === 'eventIgnored'));
  const second = next.events.find((e) => e.type === 'eventHappened') as any;
  assert.ok(second && second.eventId !== first.eventId);
  assert.ok(!apply(next.state, END).events.some((e) => e.type === 'eventHappened')); // the pool is used up
});

test('a parameter close to the red is reported, and draws the event that fits it', () => {
  const { c, s0, content } = withEvent('orbs');
  const near = { ...s0, params: { ...s0.params, orbs: c.redZones.orbs.low + 2 } };
  assert.deepEqual(nearRed(near), [{ param: 'orbs', side: 'low' }]);
  assert.deepEqual(nearRed(s0), []);
  for (let seed = 1; seed <= 10; seed++) {
    const r = apply({ ...near, rng: seed }, { type: 'beginYear', content });
    assert.equal((r.events.find((e) => e.type === 'eventHappened') as any).eventId, 'fits', `seed ${seed}`);
  }
});

test('Ambio that is held pushes back against the tide, and enough of it turns the tide', () => {
  const c = cfg();
  const s = start(c);
  const per = c.ambio.holdsBack;
  assert.equal(tide(s).orbs, c.slip.orbs);
  assert.equal(tide(set(s, { ambio: per })).orbs, c.slip.orbs - 1);
  const high = set(s, { ambio: per * (c.slip.orbs + 5) });
  assert.equal(tide(high).orbs, c.slip.floor); // it turns, but only so far
  const after = apply(high, END);
  assert.equal(after.state.params.orbs, high.params.orbs - c.slip.floor);
  assert.ok(after.events.some((e) => e.type === 'param' && e.param === 'orbs' && e.reason === 'tideTurned'));
});

test('a reckless idea costs Ambio, a solved trouble gains it, and Ambio makes ideas wilder', () => {
  const c = cfg();
  let s = start(c, 5);
  while (s.ambitions.length === 0) s = apply(s, END).state;
  const a = s.ambitions[0];
  s = { ...set(s, { ambio: 5 }), ambitions: [{ ...a, reckless: true }], clock: { budget: 99, used: 0 } };
  assert.equal(apply(s, { type: 'back', ambitionId: a.id }).state.params.ambio, 5 - c.ambio.recklessLoss);
  // more Ambio, more reckless ideas: counted over many fresh years
  const reckless = (ambio: number) => {
    let n = 0, all = 0;
    for (let seed = 1; seed <= 300; seed++) {
      const g = set(createGame(c, seed), { ambio });
      const y = apply(g, { type: 'beginYear', content: placeholderYear(scenarioContext(g)) }).state;
      for (const x of y.ambitions) { all++; if (x.reckless) n++; }
    }
    return n / Math.max(1, all);
  };
  assert.ok(reckless(8) > reckless(0) + 0.1, `${reckless(8)} vs ${reckless(0)}`);
});

test('too many parameters in the red at once, and Feuria is lost', () => {
  const c = cfg(); c.crisis.collapseAt = 3;
  const two = apply(set(start(c), { roots: 5, unity: 5 }), END);
  assert.notEqual(two.state.phase, 'ended');
  const three = apply(set(start(c), { roots: 5, unity: 5, people: 5 }), END);
  assert.equal(three.state.ended?.kind, 'lost');
  assert.equal((three.state.ended as any).collapse.length, 3);
});

test('a twist moves an answer one size step, in a direction that fits it', () => {
  const cost = [{ param: 'orbs', dir: 'down', size: 'medium' }, { param: 'unity', dir: 'up', size: 'small' }] as any;
  assert.deepEqual(twisted(cost, 'lucky'), [{ param: 'orbs', dir: 'down', size: 'small' }, { param: 'unity', dir: 'up', size: 'small' }]);
  assert.deepEqual(twisted(cost, 'setback'), [{ param: 'orbs', dir: 'down', size: 'large' }, { param: 'unity', dir: 'up', size: 'small' }]);
  assert.deepEqual(twisted([{ param: 'orbs', dir: 'down', size: 'small' }] as any, 'lucky'), []); // a small cost can vanish
  assert.deepEqual(twisted([{ param: 'orbs', dir: 'up', size: 'small' }] as any, 'setback'), []); // and a small gain too
  assert.deepEqual(twisted(cost, null), cost);
  const c = cfg({ twist: { chance: 1, luckyShare: 1 } });
  const s = start(c);
  const t = openTasks(s)[0];
  const r = apply(s, { type: 'answer', taskId: t.id, answer: 'a' });
  assert.ok(r.events.some((e) => e.type === 'twist' && e.kind === 'lucky'));
});

test('an answer in the own words of the player must cost at least what it gives, and is then applied like any other', () => {
  const c = cfg();
  const s = start(c);
  const t = openTasks(s)[0];
  const fx = (param: string, dir: string, size: string) => ({ param, dir, size }) as any;
  assert.deepEqual(ownAnswerProblems(c, { label: 'Pay for it from the chests', effects: [fx('orbs', 'down', 'medium'), fx('unity', 'up', 'small')] }, false), []);
  assert.ok(ownAnswerProblems(c, { label: 'Make everyone happy', effects: [fx('people', 'up', 'large')] }, false).some((p) => /free/.test(p)));
  assert.ok(ownAnswerProblems(c, { label: 'A bargain', effects: [fx('orbs', 'down', 'small'), fx('people', 'up', 'large')] }, false).some((p) => /more than it costs/.test(p)));
  assert.ok(ownAnswerProblems(c, { label: 'Dare more', effects: [fx('ambio', 'up', 'small'), fx('orbs', 'down', 'small')] }, false).some((p) => /forbidden/.test(p)));
  assert.ok(ownAnswerProblems(c, { label: 'x', effects: [] }, false).length > 0);
  assert.throws(() => apply(s, { type: 'ownAnswer', taskId: t.id, own: { label: 'Make everyone happy', effects: [fx('people', 'up', 'large')] } }), /ownAnswer/);
  const r = apply(s, { type: 'ownAnswer', taskId: t.id, own: { label: 'Pay for it from the chests', effects: [fx('orbs', 'down', 'medium'), fx('unity', 'up', 'small')], progress: 'adds' } });
  assert.equal(r.state.params.orbs, s.params.orbs - c.effectSizes.medium);
  assert.equal(r.state.params.unity, s.params.unity + c.effectSizes.small);
  const done = r.state.tasks.find((x) => x.id === t.id)!;
  assert.equal(done.answer, 'own');
  assert.equal(r.state.clock.used, s.clock.used + 1);
});

test('a consequence is planted now, arrives as an urgent letter when it is due, and takes its toll if ignored', () => {
  const c = cfg({ events: { fromYear: 1, chance: 0, nearRedBonus: 0, opportunityAmbio: 99, opportunityShare: 0 } });
  c.crisis.quarters = 99;
  const s = start(c);
  const event: any = { id: 'x', title: 'The gate comes back', text: 'It follows from the gate.', cause: 'Year 1, winter', ignored: [{ param: 'unity', dir: 'down', size: 'large' }],
    task: { id: 'x-letter', title: 'About the gate', text: 'You remember the gate.', from: 'Someone', answers: [{ id: 'a', label: 'a', effects: [{ param: 'orbs', dir: 'down', size: 'small' }] }, { id: 'b', label: 'b', effects: [{ param: 'people', dir: 'down', size: 'small' }] }] } };
  assert.throws(() => apply(s, { type: 'plant', event, after: 9 }), /arrives after/);
  assert.throws(() => apply(s, { type: 'plant', event: { ...event, ignored: [{ param: 'ambio', dir: 'down', size: 'large' }] }, after: 2 }), /invalid consequence/);
  const p = apply(s, { type: 'plant', event, after: 2 });
  assert.ok(p.events.some((e) => e.type === 'planted'));
  assert.equal(p.state.clock.used, s.clock.used); // it costs no conversation
  const q2 = apply(p.state, END);
  assert.ok(!q2.events.some((e) => e.type === 'eventHappened')); // not yet
  const q3 = apply(q2.state, END);
  const arrived = q3.events.find((e) => e.type === 'eventHappened') as any;
  assert.ok(arrived && eventById(q3.state, arrived.eventId)?.cause === 'Year 1, winter');
  assert.ok(openTasks(q3.state).some((t) => t.id === arrived.taskId));
  const ignored = apply(q3.state, END);
  assert.ok(ignored.events.some((e) => e.type === 'eventIgnored'));
  assert.ok(ignored.events.some((e) => e.type === 'param' && e.param === 'unity' && e.reason === 'eventIgnored'));
});

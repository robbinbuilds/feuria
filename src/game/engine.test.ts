// Unit tests for the core rules. Run: npm test
// The rule tests use a small fixture, so retuning content.ts does not break them.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { inovtaDrift, inovtaFeedback, inovtaGainFactor, costAtAge, createGame, effectsAtAge, optionTerms, scoreOf, validateContent } from './engine.ts';
import type { Content, EventDef, GameState, Params, Rules } from './engine.ts';
import { content as realContent } from './content.ts';
import { bots, playGame } from './bots.ts';

const even: Params = { roots: 50, orbs: 50, inovta: 50, ambio: 50, unity: 50, people: 50, independence: 50 };

// Quiet defaults: no drift, no Inovta-Ambio loop, bold never fails. Each test switches on what it tests.
const quiet: Rules = {
  weeks: 6, start: { ...even }, eventsPerWeek: 1, eventCooldown: 0,
  openCostGrowth: 0.25, openPeoplePenalty: 1, openAmbioPenalty: 1,
  inovtaDriftBase: 0, inovtaDriftGrowth: 0,
  boldAmbioGain: 4, boldFailChance: 0, boldFailAmbioLoss: 3,
  inovtaGainBase: 1, inovtaGainPerAmbio: 0, inovtaAmbioPivot: 0, inovtaAmbioRate: 0,
  thrivingFrom: 70, holdingFrom: 40, forecastWeeks: 3,
};

const loan: EventDef = {
  id: 'loan', from: 'Franiona', title: 'A loan',
  options: [
    { label: 'Lend', style: 'safe', cost: 8, effects: { unity: 8, people: -4 } },
    { label: 'Found a fund', style: 'bold', cost: 10, effects: { unity: 10 }, setFlags: ['fund'] },
    { label: 'Crystal coin', style: 'safe', effects: { unity: 5, orbs: 5 }, requires: { flags: ['field'] } },
  ],
};

function fixture(rules: Partial<Rules> = {}, extra: Partial<Content> = {}): Content {
  return {
    rules: { ...quiet, start: { ...even }, ...rules },
    events: [structuredClone(loan)],
    tasks: [],
    turningPoints: [],
    endings: [{ id: 'won', win: true, title: 'Won', when: { flags: ['saved'] } }, { id: 'lost', win: false, title: 'Lost' }],
    ...extra,
  };
}

const oneEvent = (options: EventDef['options'], rules: Partial<Rules> = {}) =>
  createGame(fixture(rules, { events: [{ id: 'e', from: 'x', title: 'E', options }] }));

const endWeek = (g: ReturnType<typeof createGame>, s: GameState, times = 1) => {
  for (let i = 0; i < times; i++) s = g.step(s, { type: 'endWeek' });
  return s;
};

// ---- open events ----

test('an event left open returns next week and lowers People and Ambio every week', () => {
  const g = createGame(fixture());
  let s = g.newGame(1);
  assert.deepEqual(s.open, [{ id: 'loan', age: 0 }]);
  s = endWeek(g, s);
  assert.deepEqual(s.open, [{ id: 'loan', age: 1 }]);
  assert.equal(s.params.people, 49);
  assert.equal(s.params.ambio, 49);
  s = endWeek(g, s);
  assert.equal(s.open[0].age, 2);
  assert.equal(s.params.people, 48);
  assert.equal(s.params.ambio, 48);
});

test('People and Ambio drop once per open event', () => {
  const c = fixture({ eventsPerWeek: 2 });
  c.events.push({ ...structuredClone(loan), id: 'other' });
  const g = createGame(c);
  const s = endWeek(g, g.newGame(1));
  assert.equal(s.open.length, 2);
  assert.equal(s.params.people, 48);
  assert.equal(s.params.ambio, 48);
});

test('an open event costs more each week; its gains do not grow', () => {
  assert.deepEqual(effectsAtAge({ unity: 8, people: -4 }, 0, 0.25), { unity: 8, people: -4 });
  assert.deepEqual(effectsAtAge({ unity: 8, people: -4 }, 2, 0.25), { unity: 8, people: -6 });
  assert.deepEqual([0, 1, 2].map((age) => costAtAge(8, age, 0.25)), [8, 10, 12]);

  const g = createGame(fixture({ openPeoplePenalty: 0 }));
  const fresh = g.step(g.newGame(1), { type: 'choose', event: 'loan', option: 0 });
  assert.deepEqual([fresh.params.orbs, fresh.params.people, fresh.params.unity], [42, 46, 58]);
  const late = g.step(endWeek(g, g.newGame(1), 2), { type: 'choose', event: 'loan', option: 0 });
  assert.deepEqual([late.params.orbs, late.params.people, late.params.unity], [38, 44, 58]);
});

test('answering an event closes it and stops the losses', () => {
  const g = createGame(fixture({ eventCooldown: 9 }));
  let s = g.step(g.newGame(1), { type: 'choose', event: 'loan', option: 0 });
  assert.equal(s.open.length, 0);
  s = endWeek(g, s);
  assert.equal(s.params.people, 46);
  assert.equal(s.params.ambio, 50);
});

// ---- Orbs as currency ----

test('options cost Orbs, and an option you cannot afford cannot be taken', () => {
  const g = createGame(fixture({ start: { ...even, orbs: 9 } }));
  const s = g.newGame(1);
  assert.deepEqual(g.offeredOptions(s, 'loan').map((o) => [o.cost, o.affordable]), [[8, true], [10, false]]);
  assert.throws(() => g.step(s, { type: 'choose', event: 'loan', option: 1 }), /not enough Orbs/);
  assert.equal(g.step(s, { type: 'choose', event: 'loan', option: 0 }).params.orbs, 1);
});

// ---- bold and safe ----

test('a bold option that succeeds raises Ambio; a safe option does not', () => {
  const g = createGame(fixture());
  const bold = g.step(g.newGame(1), { type: 'choose', event: 'loan', option: 1 });
  assert.deepEqual([bold.params.ambio, bold.params.unity, bold.params.orbs], [54, 60, 40]);
  assert.ok(bold.flags.includes('fund'));
  const safe = g.step(g.newGame(1), { type: 'choose', event: 'loan', option: 0 });
  assert.equal(safe.params.ambio, 50);
});

test('a bold option that fails: the Orbs are lost, Ambio drops a little, nothing else happens', () => {
  const g = createGame(fixture({ boldFailChance: 1 }));
  const s = g.step(g.newGame(1), { type: 'choose', event: 'loan', option: 1 });
  assert.deepEqual([s.params.orbs, s.params.ambio, s.params.unity], [40, 47, 50]);
  assert.ok(!s.flags.includes('fund'));
  assert.equal(s.open.length, 0, 'the event is closed either way');
  assert.equal(s.log.at(-1)!.kind, 'fail');
});

test('safe options never fail, and an option can set its own risk', () => {
  const g = oneEvent([
    { label: 'safe', style: 'safe', cost: 1, effects: { unity: 5 } },
    { label: 'sure bold', style: 'bold', cost: 1, effects: { unity: 5 }, risk: 0 },
  ], { boldFailChance: 1 });
  const offered = g.offeredOptions(g.newGame(1), 'e');
  assert.deepEqual(offered.map((o) => o.failChance), [0, 0]);
  assert.equal(g.step(g.newGame(1), { type: 'choose', event: 'e', option: 0 }).params.unity, 55);
  assert.equal(g.step(g.newGame(1), { type: 'choose', event: 'e', option: 1 }).params.unity, 55);
});

test('bold failure is a seeded chance: same seed same result, and about the stated share fails', () => {
  const g = createGame(fixture({ boldFailChance: 0.5 }));
  const failed = (seed: number) => g.step(g.newGame(seed), { type: 'choose', event: 'loan', option: 1 }).log.at(-1)!.kind === 'fail';
  let fails = 0;
  for (let seed = 1; seed <= 400; seed++) {
    assert.equal(failed(seed), failed(seed));
    if (failed(seed)) fails++;
  }
  assert.ok(fails > 160 && fails < 240, `${fails} of 400 failed`);
});

// ---- backing a character ----

test('backing a character costs Orbs now and raises Ambio over the following weeks', () => {
  const g = oneEvent([
    { label: 'Back Ysolde', style: 'safe', cost: 8, effects: {}, back: { who: 'Ysolde', weeks: 3, ambioPerWeek: 3 } },
    { label: 'Crown project', style: 'bold', cost: 10, effects: { roots: 2 } },
  ], { openAmbioPenalty: 0, eventCooldown: 9 });
  let s = g.step(g.newGame(1), { type: 'choose', event: 'e', option: 0 });
  assert.deepEqual([s.params.orbs, s.params.ambio], [42, 50], 'nothing but the cost on the day itself');
  const seen: number[] = [];
  for (let i = 0; i < 5; i++) { s = endWeek(g, s); seen.push(s.params.ambio); }
  assert.deepEqual(seen, [53, 56, 59, 59, 59]);
  assert.equal(s.backings.length, 0);
});

// ---- the Inovta-Ambio loop ----

test('Inovta grows faster when Ambio is high', () => {
  const rules = { ...quiet, inovtaGainBase: 0.5, inovtaGainPerAmbio: 0.01 };
  assert.deepEqual([0, 50, 100].map((a) => inovtaGainFactor(a, rules)), [0.5, 1, 1.5]);
  const forge = { label: 'Forge', style: 'safe' as const, cost: 5, effects: { inovta: 10, roots: -2 } };
  assert.equal(optionTerms(forge, 0, 20, rules).effects.inovta, 7);
  assert.equal(optionTerms(forge, 0, 80, rules).effects.inovta, 13);
  assert.equal(optionTerms(forge, 0, 80, rules).effects.roots, -2, 'only Inovta gains are multiplied');

  const play = (ambio: number) => {
    const g = oneEvent([forge, { label: 'b', style: 'bold', cost: 1, effects: { roots: 1 } }], { ...rules, start: { ...even, ambio } });
    return g.step(g.newGame(1), { type: 'choose', event: 'e', option: 0 }).params.inovta;
  };
  assert.equal(play(20), 57);
  assert.equal(play(80), 63);
});

test('Inovta feeds Ambio back every week, up or down', () => {
  const rules = { inovtaAmbioPivot: 35, inovtaAmbioRate: 0.1 };
  assert.deepEqual([20, 35, 65, 95].map((a) => inovtaFeedback(a, rules)), [-1, 0, 3, 6]);
  const run = (inovta: number) => {
    const g = createGame(fixture({ ...rules, openAmbioPenalty: 0, start: { ...even, inovta } }));
    return endWeek(g, g.newGame(1), 2).params.ambio;
  };
  assert.equal(run(65), 56);
  assert.equal(run(15), 46);
});

test('the loop reinforces itself: more Ambio -> more Inovta -> more Ambio', () => {
  const play = (ambio: number) => {
    const g = oneEvent([
      { label: 'Forge', style: 'safe', cost: 2, effects: { inovta: 10 } },
      { label: 'b', style: 'bold', cost: 1, effects: { roots: 1 } },
    ], { inovtaGainBase: 0.5, inovtaGainPerAmbio: 0.01, inovtaAmbioPivot: 35, inovtaAmbioRate: 0.1, start: { ...even, inovta: 35, ambio } });
    let s = g.newGame(1);
    for (let i = 0; i < 5; i++) s = endWeek(g, g.step(s, { type: 'choose', event: 'e', option: 0 }));
    return s.params;
  };
  const low = play(30), high = play(60);
  assert.ok(high.inovta > low.inovta);
  assert.ok(high.ambio - 60 > low.ambio - 30, 'the gap in Ambio widens');
});

// ---- deadlines ----

const withTask = () => fixture({}, {
  tasks: [
    { id: 'stables', title: 'Save the stables', deadline: 2, needs: { inovta: 55, unity: 50 },
      happens: { setFlags: ['saved'], effects: { roots: 6 } }, passes: { setFlags: ['sold'], effects: { roots: -10 } } },
    { id: 'buy_back', title: 'Buy back', deadline: 4, requires: { flags: ['sold'] }, needs: { orbs: 40 },
      happens: { clearFlags: ['sold'], setFlags: ['reclaimed'] }, passes: { setFlags: ['foothold'] } },
  ],
});

test('deadline: requirements met -> the task happens and changes the world', () => {
  const c = withTask();
  c.rules.start.inovta = 55; // exactly at the requirement counts as met
  const g = createGame(c);
  let s = endWeek(g, g.newGame(1));
  assert.equal(s.tasks.stables, undefined, 'not checked before the deadline week ends');
  s = endWeek(g, s);
  assert.equal(s.tasks.stables, 'happened');
  assert.ok(s.flags.includes('saved'));
  assert.equal(s.params.roots, 56);
});

test('deadline: requirements not met -> the task passes and changes the world', () => {
  const c = withTask();
  c.rules.start.inovta = 54;
  const g = createGame(c);
  const s = endWeek(g, g.newGame(1), 2);
  assert.equal(s.tasks.stables, 'passed');
  assert.ok(s.flags.includes('sold'));
  assert.equal(s.params.roots, 40);
});

test('the world state triggers a new main task', () => {
  const lost = withTask(); lost.rules.start.inovta = 0;
  const g = createGame(lost);
  let s = g.newGame(1);
  assert.deepEqual(g.upcomingTasks(s).map((t) => t.id), ['stables']);
  s = endWeek(g, s, 2);
  assert.deepEqual(g.upcomingTasks(s).map((t) => t.id), ['buy_back']);
  s = endWeek(g, s, 2);
  assert.equal(s.tasks.buy_back, 'happened');
  assert.deepEqual(s.flags.sort(), ['reclaimed']);

  const won = withTask(); won.rules.start.inovta = 80;
  const g2 = createGame(won);
  const s2 = endWeek(g2, g2.newGame(1), 6);
  assert.equal(s2.tasks.buy_back, undefined, 'never triggered when the stables were saved');
  assert.equal(s2.ending, 'won');
});

// ---- turning points ----

const withTurningPoint = (ambio: number) => fixture({ openAmbioPenalty: 0, start: { ...even, ambio } }, {
  turningPoints: [{ id: 'forge', title: 'Forge', week: 2, minAmbio: 55, pursued: { setFlags: ['field'], effects: { inovta: 8 } }, missed: { setFlags: ['field_lost'] } }],
});

test('turning point: enough Ambio -> pursued, and a new option unlocks', () => {
  const g = createGame(withTurningPoint(55));
  let s = g.newGame(1);
  assert.equal(g.offeredOptions(s, 'loan').length, 2);
  s = endWeek(g, s, 2);
  assert.equal(s.turningPoints.forge, 'pursued');
  assert.equal(s.params.inovta, 58);
  assert.deepEqual(g.offeredOptions(s, 'loan').map((o) => o.index), [0, 1, 2]);
});

test('turning point: not enough Ambio -> missed for good, even if Ambio rises later', () => {
  const g = createGame(withTurningPoint(54));
  let s = endWeek(g, g.newGame(1), 2);
  assert.equal(s.turningPoints.forge, 'missed');
  assert.ok(s.flags.includes('field_lost'));
  assert.equal(g.upcomingTurningPoints(s).length, 0);
  s = g.step(s, { type: 'choose', event: 'loan', option: 1 });
  assert.ok(s.params.ambio >= 55);
  s = endWeek(g, s, 4);
  assert.equal(s.turningPoints.forge, 'missed');
  assert.ok(!s.flags.includes('field'));
});

test('Ambio is a meter of its own, not derived from the others', () => {
  const g = createGame(withTurningPoint(80));
  const s = endWeek(g, { ...g.newGame(1), params: { ...even, ambio: 80, roots: 100, people: 5 } }, 2);
  assert.equal(s.params.ambio, 80);
  assert.equal(s.turningPoints.forge, 'pursued');
});

// ---- Inovta drift ----

test('Inovta drifts down every week, and the drift grows', () => {
  const rules = { inovtaDriftBase: 1, inovtaDriftGrowth: 0.5 };
  assert.deepEqual([1, 2, 3, 4, 5].map((w) => inovtaDrift(w, rules)), [1, 2, 2, 3, 3]);
  const g = createGame(fixture(rules));
  let s = g.newGame(1);
  const seen: number[] = [];
  for (let i = 0; i < 5; i++) { s = endWeek(g, s); seen.push(s.params.inovta); }
  assert.deepEqual(seen, [49, 47, 45, 42, 39]);
});

test('Inovta stops at 0 and the hit is recorded', () => {
  const g = createGame(fixture({ inovtaDriftBase: 30 }));
  const s = endWeek(g, g.newGame(1), 2);
  assert.equal(s.params.inovta, 0);
  assert.ok(s.zeroHits.includes('inovta'));
});

// ---- Feuria's Future (the goal score) ----

const zones = { thrivingFrom: 70, holdingFrom: 40 };

test('pillars: Flourish = Roots, People, Orbs; Self-reliance = Independence, Inovta; Harmony = Unity', () => {
  const s = scoreOf({ roots: 90, people: 60, orbs: 30, independence: 80, inovta: 40, unity: 55, ambio: 0 }, zones);
  assert.deepEqual([s.flourish, s.selfReliance, s.harmony], [60, 60, 55]);
});

test('Future is the geometric mean of the pillars, so one weak pillar drags it down hard', () => {
  assert.equal(scoreOf({ ...even, roots: 60, people: 60, orbs: 60, independence: 60, inovta: 60, unity: 60 }, zones).future, 60);
  const lopsided = scoreOf({ ...even, roots: 90, people: 90, orbs: 90, independence: 80, inovta: 80, unity: 10 }, zones);
  assert.equal(lopsided.future, Math.round(Math.cbrt(90 * 80 * 10)));
  assert.ok(lopsided.future < (90 + 80 + 10) / 3 - 15, 'far below the plain average');
  assert.equal(scoreOf({ ...even, unity: 0 }, zones).future, 0);
});

test('Ambio is not part of the score', () => {
  assert.deepEqual(scoreOf({ ...even, ambio: 0 }, zones), scoreOf({ ...even, ambio: 100 }, zones));
});

test('zones: 70+ thriving, 40-69 holding, under 40 fading', () => {
  const all = (v: number) => scoreOf({ roots: v, people: v, orbs: v, independence: v, inovta: v, unity: v, ambio: 50 }, zones);
  assert.deepEqual([70, 69, 40, 39].map((v) => all(v).zone), ['thriving', 'holding', 'holding', 'fading']);
});

test('the game state carries the score and keeps it up to date', () => {
  const g = createGame(fixture());
  let s = g.newGame(1);
  assert.deepEqual(s.score, { flourish: 50, selfReliance: 50, harmony: 50, future: 50, zone: 'holding' });
  s = g.step(s, { type: 'choose', event: 'loan', option: 1 });
  assert.equal(s.score.harmony, 60);
  assert.deepEqual(s.score, scoreOf(s.params, zones));
});

// ---- forecast ----

const forecastGame = (rules: Partial<Rules> = {}, start: Partial<Params> = {}) => createGame(fixture(
  { weeks: 10, openAmbioPenalty: 0, start: { ...even, ...start }, ...rules },
  { endings: [{ id: 'good', win: true, title: 'Good', when: { min: { people: 45 } } }, { id: 'bad', win: false, title: 'Bad' }] },
));

test('forecast: with no history yet, the meters are projected flat', () => {
  const s = forecastGame().newGame(1);
  assert.deepEqual(s.forecast.params, even);
  assert.equal(s.forecast.ending, 'good');
});

test('forecast: projects the average change of the last 3 weeks to the final week and runs the ending rules', () => {
  const g = forecastGame();
  // one event stays open: People -1 a week
  let s = endWeek(g, g.newGame(1), 2);
  assert.equal(s.week, 3);
  assert.equal(s.params.people, 48);
  assert.equal(s.forecast.params.people, 40, '48 now, -1 a week for the 8 weeks still to end');
  assert.equal(s.forecast.ending, 'bad');
  assert.equal(s.forecast.params.roots, 50);
  s = endWeek(g, s, 8);
  assert.equal(s.ending, 'bad');
  assert.equal(s.forecast.ending, 'bad', 'once the game is over the forecast is the ending');
});

test('forecast: only the last 3 weeks count', () => {
  const g = forecastGame({ eventCooldown: 9 });
  let s = endWeek(g, g.newGame(1), 2);                              // People 48
  s = g.step(s, { type: 'choose', event: 'loan', option: 1 });      // event closed, the losses stop
  s = endWeek(g, s, 3);                                             // three flat weeks
  assert.equal(s.week, 6);
  assert.equal(s.forecast.params.people, 48);
  assert.equal(s.forecast.ending, 'good');
});

test('forecast: a choice moves the forecast at once', () => {
  const g = forecastGame();
  const s = g.newGame(1);
  const after = g.step(s, { type: 'choose', event: 'loan', option: 0 });
  assert.equal(after.forecast.params.unity, s.forecast.params.unity + 8);
});

test('forecast: the known Inovta drift of every remaining week is subtracted, and it grows', () => {
  const g = forecastGame({ weeks: 5, openPeoplePenalty: 0, inovtaDriftBase: 1, inovtaDriftGrowth: 1 });
  let s = g.newGame(1);
  assert.equal(s.forecast.params.inovta, 50 - (1 + 2 + 3 + 4 + 5));
  s = endWeek(g, s, 2);
  assert.equal(s.params.inovta, 47);
  assert.equal(s.forecast.params.inovta, 47 - (3 + 4 + 5), 'past drift is not counted twice through the trend');
});

test('forecast: main tasks and turning points still ahead are decided on the projected meters', () => {
  const c = fixture({ weeks: 6, start: { ...even, ambio: 50 } }, {
    turningPoints: [{ id: 'forge', title: 'Forge', week: 5, minAmbio: 47, pursued: { setFlags: ['field'] }, missed: { setFlags: ['field_lost'] } }],
    endings: [{ id: 'good', win: true, title: 'Good', when: { flags: ['field'] } }, { id: 'bad', win: false, title: 'Bad' }],
  });
  const g = createGame(c);
  let s = g.newGame(1);
  assert.equal(s.forecast.ending, 'good', 'flat Ambio 50 clears 47');
  s = endWeek(g, s, 2); // the open event costs Ambio 1 a week: 48 now, 46 when week 5 is checked
  assert.equal(s.forecast.ending, 'bad');
  s = endWeek(g, s, 4);
  assert.equal(s.ending, 'bad');
});

// ---- content rules and engine guarantees ----

test('content must tag options, offer a bold and a safe choice, and charge Orbs for Inovta', () => {
  const bad = fixture({}, { events: [{ id: 'e', from: 'x', title: 'E', options: [
    { label: 'a', style: 'safe', effects: { inovta: 5, roots: -1 } },
    { label: 'b', style: 'safe', cost: 2, effects: { unity: 1 } },
  ] }] });
  const errors = validateContent(bad).join('\n');
  assert.match(errors, /at least one bold and one safe/);
  assert.match(errors, /Inovta costs Orbs/);
  assert.throws(() => createGame(bad), /Invalid content/);
});

test('step never changes the state it is given, and a seed always gives the same game', () => {
  const g = createGame(realContent);
  const s = g.newGame(7);
  const snapshot = JSON.stringify(s);
  g.step(s, { type: 'endWeek' });
  for (const o of g.offeredOptions(s, s.open[0].id)) if (o.affordable) g.step(s, { type: 'choose', event: s.open[0].id, option: o.index });
  assert.equal(JSON.stringify(s), snapshot);
  for (const name of ['random', 'bold']) assert.equal(JSON.stringify(playGame(g, bots[name], 7).state), JSON.stringify(playGame(g, bots[name], 7).state));
});

test('the real content is valid and every bot reaches an ending', () => {
  assert.deepEqual(validateContent(realContent), []);
  const g = createGame(realContent);
  for (const [name, bot] of Object.entries(bots)) {
    for (const seed of [3, 4, 5]) {
      const { state } = playGame(g, bot, seed);
      assert.ok(state.over && state.ending, name);
      assert.equal(state.week, realContent.rules.weeks);
      for (const v of Object.values(state.params)) assert.ok(v >= 0 && v <= 100 && Number.isInteger(v));
    }
  }
});

test('the bold bot only takes bold options when it can pay, the safe bot never takes one', () => {
  const g = createGame(realContent);
  for (const seed of [1, 2, 3, 4, 5]) {
    const safe = playGame(g, bots.safe, seed).state;
    assert.equal(safe.log.filter((l) => l.kind === 'fail').length, 0);
    const bold = playGame(g, bots.bold, seed).state;
    assert.ok(bold.log.some((l) => l.kind === 'fail' || (l.kind === 'choice' && (l.delta?.ambio ?? 0) > 0)));
  }
});

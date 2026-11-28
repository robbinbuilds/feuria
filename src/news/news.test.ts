// Tests for The Weekly Orb: the edition facts from the engine, the ink recolouring, and the writer's fallback.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ARTICLE_WORDS, HEADLINE_WORDS, clipWords, createGame } from '../game/engine.ts';
import type { Content, GameState, NewsDef, Params, Rules } from '../game/engine.ts';
import { content as realContent } from '../game/content.ts';
import { bots, playOn } from '../game/bots.ts';
import { inkDensity, inkify, lightness } from './ink.ts';
import { allNews, editionText, imagePrompts, tick } from './paper.ts';
import { feurianNames, rejectLead, sentenceCase, writeLead } from './writer.ts';

const even: Params = { roots: 50, orbs: 50, inovta: 50, ambio: 50, unity: 50, people: 50, independence: 50 };
const rules: Rules = {
  weeks: 6, start: { ...even }, eventsPerWeek: 1, eventCooldown: 0,
  openCostGrowth: 0.25, openPeoplePenalty: 1, openAmbioPenalty: 0,
  inovtaDriftBase: 2, inovtaDriftGrowth: 0,
  boldAmbioGain: 4, boldFailChance: 0, boldFailAmbioLoss: 3,
  inovtaGainBase: 1, inovtaGainPerAmbio: 0, inovtaAmbioPivot: 0, inovtaAmbioRate: 0,
  thrivingFrom: 70, holdingFrom: 40, forecastWeeks: 3,
};
const story = (headline: string, image = 'a thing'): NewsDef => ({ headline, article: `${headline}. More below.`, image });

function fixture(over: Partial<Rules> = {}): Content {
  return {
    rules: { ...rules, start: { ...even }, ...over },
    paper: {
      name: 'The Weekly Orb', motto: 'Light',
      opening: story('It begins', 'an hourglass'), quiet: story('A quiet week', 'a weathervane'),
      boldWon: { headline: 'A bold move pays off', article: 'It worked: {option}.', image: 'a banner' },
      boldFailed: { headline: 'A bold plan fails', article: 'It failed: {option}.', image: 'a broken wheel' },
      beyond: [{ empire: 'Ameron', lines: ['Ameron one', 'Ameron two'] }, { empire: 'Qinara', lines: ['Qinara one', 'Qinara two'] }],
    },
    events: [{
      id: 'road', from: 'Lowmere', title: 'A road', writer: 'Wenna Loom, weaver', letter: 'Give us a road.',
      options: [
        { label: 'Build the road', style: 'bold', cost: 5, effects: { orbs: 9, unity: 2 }, setFlags: ['road_built'], news: story('Wagons roll', 'a wagon'), newsDelay: 2 },
        { label: 'Wait', style: 'safe', effects: { roots: 1, people: -1 } },
      ],
    }],
    tasks: [{ id: 'stables', title: 'Save the stables', deadline: 3, needs: { inovta: 60 },
      happens: { news: story('Stables saved'), setFlags: ['saved'] }, passes: { news: story('Stables sold', 'a padlock'), setFlags: ['sold'], effects: { roots: -10 } } }],
    turningPoints: [{ id: 'forge', title: 'The Forge', week: 3, minAmbio: 50, pursued: { news: story('Forge lit', 'a crystal'), setFlags: ['field'] }, missed: { news: story('Forge lost'), setFlags: ['field_lost'] } }],
    endings: [{ id: 'good', win: true, title: 'Good', when: { flags: ['field'] }, news: story('The Reckoning: a path of our own', 'a hearth') }, { id: 'bad', win: false, title: 'Bad' }],
  };
}
const endWeek = (g: ReturnType<typeof createGame>, s: GameState, times = 1) => { for (let i = 0; i < times; i++) s = g.step(s, { type: 'endWeek' }); return s; };
const build = (g: ReturnType<typeof createGame>, s: GameState) => g.step(s, { type: 'choose', event: 'road', option: 0 });

// ---- the edition: facts from the game state ----

test('every week opens with a new edition; the first one is the opening', () => {
  const g = createGame(fixture());
  let s = g.newGame(1);
  assert.equal(s.edition.number, 1);
  assert.equal(s.edition.lead.kind, 'opening');
  assert.deepEqual(s.edition.lead.template, { headline: 'It begins', article: 'It begins. More below.' });
  assert.equal(s.edition.lead.image, 'an hourglass');
  assert.deepEqual(s.edition.exchange, []);
  const first = s.edition;
  s = g.step(s, { type: 'choose', event: 'road', option: 1 });
  assert.deepEqual(s.edition, first, 'the edition does not change during the week');
  s = endWeek(g, s);
  assert.equal(s.edition.number, 2);
  assert.equal(s.edition.week, 2);
});

test('lead: the result of a bold choice, and a quiet week when nothing happened', () => {
  const g = createGame(fixture());
  let s = endWeek(g, build(g, g.newGame(1)));
  assert.deepEqual([s.edition.lead.kind, s.edition.lead.outcome, s.edition.lead.option, s.edition.lead.madeWeek], ['bold', 'succeeded', 'Build the road', 1]);
  assert.equal(s.edition.lead.template.article, 'It worked: Build the road.');
  assert.deepEqual(s.edition.lead.delta, { orbs: 4, unity: 2, ambio: 4 });
  assert.deepEqual(s.edition.flagsSet, ['road_built']);

  const failing = createGame(fixture({ boldFailChance: 1 }));
  s = endWeek(failing, build(failing, failing.newGame(1)));
  assert.deepEqual([s.edition.lead.kind, s.edition.lead.outcome], ['bold', 'failed']);
  assert.equal(s.edition.lead.template.headline, 'A bold plan fails');
  assert.deepEqual(s.edition.flagsSet, []);

  s = endWeek(g, g.newGame(1));
  assert.equal(s.edition.lead.kind, 'quiet');
});

test('a choice can surface as a headline weeks later', () => {
  const g = createGame(fixture({ eventCooldown: 9, weeks: 6 }));
  let s = endWeek(g, build(g, g.newGame(1)));        // week 2: the bold result
  assert.equal(s.edition.lead.kind, 'bold');
  s = endWeek(g, s);                                  // week 3: the consequence, made in week 1
  assert.deepEqual([s.edition.lead.kind, s.edition.lead.madeWeek, s.edition.lead.template.headline, s.edition.lead.image], ['consequence', 1, 'Wagons roll', 'a wagon']);
  s = endWeek(g, s);
  assert.notEqual(s.edition.lead.kind, 'consequence', 'a story runs once');
});

test('lead: a turning point outranks a main task, which outranks a bold result', () => {
  const g = createGame(fixture());
  let s = endWeek(g, g.newGame(1), 2);
  s = endWeek(g, build(g, s));                        // week 3 ends: task passes, turning point pursued, bold result
  assert.equal(s.week, 4);
  assert.deepEqual([s.edition.lead.kind, s.edition.lead.outcome, s.edition.lead.subject], ['turning-point', 'pursued', 'The Forge']);
  assert.equal(s.edition.lead.template.headline, 'Forge lit');
  assert.deepEqual(s.edition.alsoHappened.map((a) => `${a.kind}:${a.outcome}`), ['task:passed', 'bold:succeeded']);
  assert.deepEqual(s.edition.flagsSet.sort(), ['field', 'road_built', 'sold']);
});

test('lead: a main task that passed', () => {
  const c = fixture(); c.turningPoints = [];
  const g = createGame(c);
  const s = endWeek(g, g.newGame(1), 3);
  assert.deepEqual([s.edition.lead.kind, s.edition.lead.outcome, s.edition.lead.image], ['task', 'passed', 'a padlock']);
  assert.deepEqual(s.edition.lead.delta, { roots: -10 });
});

test('News from beyond the borders follows the weekly Inovta drift, and the empires take turns', () => {
  const g = createGame(fixture({ inovtaDriftBase: 1, inovtaDriftGrowth: 1 }));
  let s = g.newGame(1);
  const seen = [s.edition.beyond];
  for (let i = 0; i < 2; i++) { s = endWeek(g, s); seen.push(s.edition.beyond); }
  assert.deepEqual(seen.map((b) => [b.empire, b.drift, b.template]), [['Qinara', 1, 'Qinara one'], ['Ameron', 1, 'Ameron one'], ['Qinara', 2, 'Qinara two']]);
});

test('Council notes list deadlines and turning points with weeks left', () => {
  const g = createGame(fixture());
  let s = g.newGame(1);
  assert.deepEqual(s.edition.council.map((c) => [c.kind, c.title, c.weeksLeft]), [['task', 'Save the stables', 2], ['turning-point', 'The Forge', 2]]);
  assert.deepEqual(s.edition.council[0].needs, [{ param: 'inovta', min: 60, now: 50, met: false }]);
  assert.deepEqual(s.edition.council[1].needs, [{ param: 'ambio', min: 50, now: 50, met: true }]);
  s = endWeek(g, s, 2);
  assert.deepEqual(s.edition.council.map((c) => c.weeksLeft), [0, 0]);
  s = endWeek(g, s);
  assert.deepEqual(s.edition.council, []);
});

test("Letters from Feurians are this week's open events, signed by a named Feurian", () => {
  const g = createGame(fixture());
  let s = g.newGame(1);
  assert.deepEqual(s.edition.letters, [{ event: 'road', writer: 'Wenna Loom, weaver', title: 'A road', body: 'Give us a road.', weeksOpen: 0 }]);
  s = endWeek(g, s, 2);
  assert.equal(s.edition.letters[0].weeksOpen, 2);
});

test('The Exchange lists every meter that moved since the last edition, and only those', () => {
  const g = createGame(fixture());
  const s = endWeek(g, build(g, g.newGame(1)));
  assert.deepEqual(s.edition.exchange.map(tick), ['Orbs ▲4', 'Inovta ▼2', 'Ambio ▲4', 'Unity ▲2']);
  assert.deepEqual(s.edition.exchange[0], { param: 'orbs', from: 50, to: 54, change: 4 });
});

test("The seers say: Feuria's Future and the forecast ending", () => {
  const g = createGame(fixture());
  const s = endWeek(g, g.newGame(1));
  assert.deepEqual(s.edition.seers, {
    future: s.score.future, zone: s.score.zone, flourish: s.score.flourish, selfReliance: s.score.selfReliance, harmony: s.score.harmony,
    forecast: s.forecast.ending, forecastFuture: s.forecast.future, forecastZone: s.forecast.zone,
  });
});

test('after the last week there is a final edition with the ending as its lead', () => {
  const g = createGame(fixture());
  const s = endWeek(g, g.newGame(1), 6);
  assert.ok(s.over && s.edition.final);
  assert.deepEqual([s.edition.lead.kind, s.edition.lead.id, s.edition.lead.outcome], ['ending', 'good', 'won']);
  assert.equal(s.edition.lead.template.headline, 'The Reckoning: a path of our own');
  assert.deepEqual(s.edition.letters, []);
});

test('the edition is facts only: plain data that survives JSON, the same for the same seed', () => {
  const g = createGame(realContent);
  const a = playOn(g, bots.bold, g.newGame(11), 11, 7), b = playOn(g, bots.bold, g.newGame(11), 11, 7);
  assert.deepEqual(JSON.parse(JSON.stringify(a.edition)), a.edition);
  assert.deepEqual(a.edition, b.edition);
});

// ---- the real paper ----

test('every story in the data file fits: headline 8 words, article 50 words, one thing to draw', () => {
  const words = (t: string) => t.trim().split(/\s+/).length;
  const stories = allNews(realContent);
  assert.ok(stories.length >= 20);
  for (const n of stories) {
    assert.ok(words(n.headline) <= HEADLINE_WORDS, n.headline);
    assert.ok(words(n.article) <= ARTICLE_WORDS, n.headline);
    assert.ok(n.image.length > 3 && !/ and | with .* and /.test(n.image.replace(/with a .*/, '')), `one thing: ${n.image}`);
  }
  assert.equal(new Set(imagePrompts(realContent)).size, imagePrompts(realContent).length);
});

test('every event in the data file has a letter from a named Feurian', () => {
  for (const e of realContent.events) {
    assert.ok(e.writer && /^[A-Z]/.test(e.writer), e.id);
    assert.ok(e.letter && e.letter.length > 20, e.id);
    assert.ok(!/ameron envoy|qinaran banker/i.test(e.writer), `${e.id}: the letter must come from a Feurian`);
  }
});

test('whole games: every edition has a lead within the limits, and all kinds of lead story occur', () => {
  const g = createGame(realContent);
  const kinds = new Set<string>();
  const words = (t: string) => t.trim().split(/\s+/).length;
  for (const name of ['bold', 'planner', 'random', 'ignore']) {
    for (let seed = 1; seed <= 25; seed++) {
      const check = (s: GameState) => {
        const { lead } = s.edition;
        kinds.add(lead.kind);
        assert.ok(words(lead.template.headline) <= HEADLINE_WORDS && words(lead.template.article) <= ARTICLE_WORDS, lead.template.headline);
        assert.ok(lead.image && lead.template.headline && !/[{}]/.test(lead.template.article));
        assert.equal(s.edition.letters.length, s.open.length);
      };
      const end = playOn(g, bots[name], g.newGame(seed), seed, Infinity, check);
      check(end);
      assert.ok(end.edition.final);
    }
  }
  assert.deepEqual([...kinds].sort(), ['bold', 'consequence', 'ending', 'opening', 'quiet', 'task', 'turning-point']);
});

test('clipWords keeps short text and cuts long text', () => {
  assert.equal(clipWords('one two three', 8), 'one two three');
  assert.equal(clipWords('a b c d e f g h i j', 8), 'a b c d e f g h…');
});

test('the edition prints as plain text with every section', () => {
  const g = createGame(realContent);
  const s = playOn(g, bots.bold, g.newGame(5), 5, 5);
  const text = editionText(s.edition, realContent);
  for (const part of ['THE WEEKLY ORB', 'No. 5 · Week 5 of 12', s.edition.lead.template.headline.toUpperCase(), `[Image: ${s.edition.lead.image}]`,
    'News from beyond the borders', 'Council notes', 'Letters from Feurians', 'The Exchange', 'The seers say', "Feuria's Future stands at"]) {
    assert.ok(text.includes(part), part);
  }
  assert.ok(text.split('\n').every((l) => l.length <= 100));
  const override = editionText(s.edition, realContent, { headline: 'Other words', article: 'By the writer.', source: 'gemini' });
  assert.ok(override.includes('OTHER WORDS') && override.includes('By the writer.'));
});

// ---- ink ----

test('ink: every shape fill becomes one ink colour; darker originals print denser', () => {
  const svg = '<svg viewBox="0 0 10 10"><g fill="#000000" stroke="none"><path d="M0 0" fill="#c7302e" /></g><g fill="#000000"><path d="M1 1" fill="#fefbf6"/></g><rect fill="#111"/></svg>';
  const out = inkify(svg, '#2b2118');
  assert.equal((out.match(/fill="#2b2118"/g) ?? []).length, 3);
  assert.ok(!/#c7302e|#fefbf6|fill="#111"/.test(out));
  assert.equal((out.match(/<g fill="#000000"/g) ?? []).length, 2, 'group wrappers are left alone');
  const densities = [...out.matchAll(/fill-opacity="([\d.]+)"/g)].map((m) => Number(m[1]));
  assert.ok(densities[0] > densities[1] && densities[2] > densities[0], String(densities));
  assert.ok(lightness('#ffffff') > 0.99 && lightness('#000') < 0.01);
  assert.ok(inkDensity('#ffffff') <= 0.1 && inkDensity('#000000') === 1);
  assert.equal(inkify('<svg><script>x()</script><path fill="#fff"/></svg>').includes('script'), false);
});

// ---- the writer (Gemini) and its fallback ----

const edition = () => { const g = createGame(realContent); return playOn(g, bots.bold, g.newGame(5), 5, 5).edition; };
const gemini = (text: unknown, init: { status?: number; delay?: number } = {}) => (async (_url: unknown, req?: { signal?: AbortSignal }) => {
  if (init.delay) await new Promise((resolve, reject) => {
    const t = setTimeout(resolve, init.delay);
    req?.signal?.addEventListener('abort', () => { clearTimeout(t); reject(Object.assign(new Error('timeout'), { name: 'TimeoutError' })); });
  });
  const body = { candidates: [{ content: { parts: [{ text: typeof text === 'string' ? text : JSON.stringify(text) }] } }] };
  return new Response(JSON.stringify(body), { status: init.status ?? 200 });
}) as unknown as typeof fetch;

test('writer: without a key the template is used, and Gemini is not called', async () => {
  const e = edition();
  let called = false;
  const lead = await writeLead(e, realContent, { fetch: (async () => { called = true; return new Response('{}'); }) as unknown as typeof fetch });
  assert.deepEqual([lead.source, lead.headline, lead.article], ['template', e.lead.template.headline, e.lead.template.article]);
  assert.equal(called, false);
});

test('writer: good Gemini text is used', async () => {
  const lead = await writeLead(edition(), realContent, { apiKey: 'k', fetch: gemini({ headline: 'Hartmark cheers as the gates open.', article: 'The breeders of Hartmark led their drakes out at dawn. Ameron said nothing.' }) });
  assert.deepEqual([lead.source, lead.headline], ['gemini', 'Hartmark cheers as the gates open']);
});

test('writer: the facts sent to Gemini carry no key in the body and only game facts', async () => {
  let sent: { url: string; headers: Record<string, string>; body: string } | undefined;
  const spy = (async (url: string, req: { headers: Record<string, string>; body: string }) => { sent = { url, headers: req.headers, body: req.body }; return new Response('{}'); }) as unknown as typeof fetch;
  await writeLead(edition(), realContent, { apiKey: 'secret-key', fetch: spy });
  assert.ok(sent && !sent.url.includes('secret-key') && !sent.body.includes('secret-key'));
  assert.equal(sent.headers['x-goog-api-key'], 'secret-key');
  assert.match(sent.body, /background/);
});

test('writer: falls back to the template when Gemini is slow, fails or answers badly', async () => {
  const e = edition();
  const cases: [string, typeof fetch, RegExp][] = [
    ['slow', gemini({ headline: 'Late', article: 'Too late.' }, { delay: 300 }), /too slow/],
    ['error', gemini({}, { status: 500 }), /HTTP 500/],
    ['not JSON', gemini('Here is your headline!'), /did not return JSON/],
    ['empty', gemini({ headline: '', article: '' }), /missing/],
    ['long headline', gemini({ headline: 'One two three four five six seven eight nine', article: 'Short.' }), /headline has 9 words/],
    ['long article', gemini({ headline: 'Fine', article: Array(51).fill('word').join(' ') }), /article has 51 words/],
    ['real-world name', gemini({ headline: 'Feuria looks to Europe', article: 'A fine week.' }), /real-world name: europe/i],
    ['real-world tech', gemini({ headline: 'Forge lit', article: 'The smiths now use AI in the forge.' }), /real-world name: AI/],
    ['invented name', gemini({ headline: 'Forge lit', article: 'The smith Zorblax lit the forge in Hartmark.' }), /unknown name: Zorblax/],
    ['network', (async () => { throw new Error('offline'); }) as unknown as typeof fetch, /could not be reached/],
  ];
  for (const [name, fake, why] of cases) {
    const lead = await writeLead(e, realContent, { apiKey: 'k', fetch: fake, timeoutMs: 50 });
    assert.equal(lead.source, 'template', name);
    assert.equal(lead.headline, e.lead.template.headline, name);
    assert.match(lead.reason ?? '', why, name);
  }
});

test('writer: a Title Case headline is put in sentence case, names keep their capital', async () => {
  const names = feurianNames(realContent);
  assert.equal(sentenceCase("Ameron's Guild Buys The Drake Stables Today", names), "Ameron's Guild buys the Drake Stables today"); // Guild, Drake and Stables are names in the data file
  assert.equal(sentenceCase('The Reckoning Comes In Twelve Weeks', names), 'The Reckoning comes in twelve weeks');
  const lead = await writeLead(edition(), realContent, { apiKey: 'k', fetch: gemini({ headline: 'Hartmark Cheers As The Gates Open', article: 'A fine week.' }) });
  assert.deepEqual([lead.source, lead.headline], ['gemini', 'Hartmark cheers as the gates open']);
});

test('writer: only names from the data file are allowed', () => {
  const names = feurianNames(realContent);
  for (const n of ['Feuria', 'Ameron', 'Qinara', 'Hartmark', 'Ysolde', 'Hollows', 'Council', 'Greywood', 'Reckoning', 'Stables', 'Orb']) assert.ok(names.has(n), n);
  for (const n of ['The', 'Buy', 'Take', 'Nobody']) assert.ok(!names.has(n), `${n} only opens a sentence, it is not a name`);
  assert.equal(rejectLead({ headline: 'Ysolde backs the Crystal Forge', article: 'In Hartmark, Ysolde spoke for the Council.' }, names), null);
  assert.match(rejectLead({ headline: 'Paris falls silent', article: 'Nothing.' }, names) ?? '', /unknown name|real-world/);
});

// ---- The Inovta Desk, the "In our world" card and the decoder ----

import { DESK, TRUSTED_SOURCES } from '../game/desk.ts';
import { DESK_WORDS, WORLD_WORDS } from '../game/engine.ts';
import { decoderText, deskText } from './paper.ts';
import { realWorldName } from './writer.ts';
import { extract, isRelevant, sourceOf, ungrounded, worldCard } from './world.ts';

const wc = (t: string) => t.trim().split(/\s+/).length;

test('Inovta Desk: ten topics in the fixed order, one per week, each at most 90 words and in-world', () => {
  assert.deepEqual(DESK.map((t) => t.week), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
  assert.deepEqual(DESK.map((t) => t.id), ['what-is-inovta', 'inovta-makes-inovta', 'crystal-count', 'hollows', 'feurian-only', 'crystal-forge', 'inovta-by-rank', 'open-purse', 'slow-council', 'middle-realms']);
  for (const t of DESK) {
    assert.ok(wc(t.article) <= DESK_WORDS, `${t.id}: ${wc(t.article)} words`);
    assert.equal(realWorldName(`${t.title}. ${t.article}`), null, `${t.id} must stay in-world`);
    assert.ok(!/\b(robot|chip|computer|software|data cent)/i.test(t.article), `${t.id} must stay in-world`);
  }
});

test('Inovta Desk: topics 7 and 8 are Scenario, 10 is a proposal from the scenario, the rest are Now with a query and a checked fallback', () => {
  for (const t of DESK) {
    const w = t.world;
    assert.ok(w.mapping.includes('='), t.id);
    if ([7, 8, 10].includes(t.week)) {
      assert.equal(w.status, 'scenario', t.id);
      assert.equal(!!w.proposal, t.week === 10, t.id);
      assert.ok(w.scenario && !w.query && !w.fallback, t.id);
    } else {
      assert.equal(w.status, 'now', t.id);
      assert.ok(w.query && w.mustMention?.length, t.id);
      assert.ok(w.fallback && wc(w.fallback.summary) <= WORLD_WORDS && /^https:\/\//.test(w.fallback.url) && w.fallback.source && w.fallback.date, t.id);
    }
  }
  assert.equal(new Set(DESK.map((t) => t.decoder.term)).size, 10);
  for (const [term, meaning] of [['inovta', /AI/], ['crystals', /chips/], ['the Crystal Forge', /ASML/], ['Ameron', /United States/], ['Qinara', /China/], ['terrazones', /EU member states/], ['the Council', /EU Council/]] as const) {
    assert.match(DESK.find((t) => t.decoder.term === term)?.decoder.meaning ?? '', meaning, term);
  }
});

test('each edition carries that week\'s explainer; weeks 11, 12 and the final edition have none', () => {
  const g = createGame(realContent);
  const seen: (string | undefined)[] = [];
  const end = playOn(g, bots.first, g.newGame(2), 2, Infinity, (s) => seen.push(s.edition.desk?.id));
  assert.deepEqual(seen, [...DESK.map((t) => t.id), undefined, undefined]);
  assert.equal(end.edition.desk, undefined);
  assert.equal(g.newGame(2).edition.desk?.article, DESK[0].article);
});

test('flipping a card unlocks its decoder line in the game state, and changes nothing else', () => {
  const g = createGame(realContent);
  const s = g.newGame(4);
  assert.deepEqual(g.decoder(s).map((l) => l.revealed), Array(10).fill(false));
  const t = g.step(s, { type: 'flip', topic: 'what-is-inovta' });
  assert.deepEqual(t.decoded, ['what-is-inovta']);
  assert.deepEqual(s.decoded, [], 'the earlier state is untouched');
  assert.deepEqual(g.decoder(t)[0], { topic: 'what-is-inovta', week: 1, term: 'inovta', meaning: 'AI (artificial intelligence)', unlocked: true, revealed: true });
  assert.deepEqual({ ...t, decoded: [] }, s, 'meters, events and edition are the same');
  assert.deepEqual(g.step(t, { type: 'flip', topic: 'what-is-inovta' }).decoded, ['what-is-inovta'], 'flipping twice counts once');
  assert.throws(() => g.step(s, { type: 'flip', topic: 'crystal-count' }), /not been printed yet/);
  assert.throws(() => g.step(s, { type: 'flip', topic: 'nope' }), /unknown desk topic/);
});

test('at the Reckoning the full decoder is shown, with what the player found marked', () => {
  const g = createGame(realContent);
  let s = g.step(g.newGame(4), { type: 'flip', topic: 'what-is-inovta' });
  s = playOn(g, bots.first, s, 4);
  assert.ok(s.over);
  const lines = g.decoder(s);
  assert.ok(lines.every((l) => l.revealed));
  assert.deepEqual(lines.map((l) => l.unlocked), [true, ...Array(9).fill(false)]);
  assert.deepEqual(g.step(s, { type: 'flip', topic: 'middle-realms' }).decoded.sort(), ['middle-realms', 'what-is-inovta'], 'old cards can still be turned after the end');
  const text = decoderText(lines);
  assert.ok(text.includes('✓ inovta = AI') && text.includes('Qinara = China') && !text.includes('locked'));
  assert.ok(decoderText(g.decoder(g.newGame(4))).includes('? locked (the Inovta Desk of week 3)'));
});

// A fake internet: Tavily and Gemini answer what the test tells them to.
const net = (tavily: unknown, opts: { status?: number; delay?: number; gemini?: string; calls?: { url: string; body: string; headers: Record<string, string> }[] } = {}) =>
  (async (url: string, req: { body: string; headers: Record<string, string>; signal?: AbortSignal }) => {
    opts.calls?.push({ url, body: req.body, headers: req.headers });
    if (url.includes('tavily')) {
      if (opts.delay) await new Promise((resolve, reject) => { const t = setTimeout(resolve, opts.delay); req.signal?.addEventListener('abort', () => { clearTimeout(t); reject(Object.assign(new Error('t'), { name: 'TimeoutError' })); }); });
      return new Response(JSON.stringify(tavily), { status: opts.status ?? 200 });
    }
    return new Response(JSON.stringify({ candidates: [{ content: { parts: [{ text: opts.gemini ?? '' }] } }] }));
  }) as unknown as typeof fetch;

const asml = DESK[5];
const hit = { title: 'ASML orders beat forecasts', url: 'https://www.reuters.com/technology/asml-orders-2026', score: 0.9, published_date: '2026-11-20',
  content: 'ASML booked 7.2 billion euros of orders in the third quarter, more than analysts expected. The Dutch company is the only maker of the most advanced chip machines. Its shares rose 4 percent in Amsterdam.' };
const use = { sources: TRUSTED_SOURCES, timeoutMs: 60 };

test('world card: a scenario topic shows the scenario line and never searches', async () => {
  const calls: { url: string; body: string; headers: Record<string, string> }[] = [];
  const card = await worldCard(DESK[6], { ...use, tavilyKey: 'k', fetch: net({}, { calls }) });
  assert.deepEqual([card.status, card.label, card.news, calls.length], ['scenario', 'Scenario', undefined, 0]);
  assert.match(card.scenario ?? '', /Europe 2031 scenario expects/);
  assert.equal((await worldCard(DESK[9], use)).label, 'Scenario: a proposal');
  assert.equal((await worldCard(DESK[0], use)).label, 'Now');
});

test('world card: without a Tavily key the checked fallback card is shown', async () => {
  const card = await worldCard(asml, use);
  assert.deepEqual([card.news?.via, card.news?.source, card.reason], ['fallback', 'NL Times', 'no Tavily key']);
  assert.equal(card.news?.summary, asml.world.fallback!.summary);
  assert.equal(card.mapping, asml.world.mapping);
});

test('world card: a relevant Tavily result from a trusted source is shown, in its own words, with source and link', async () => {
  const calls: { url: string; body: string; headers: Record<string, string> }[] = [];
  const card = await worldCard(asml, { ...use, tavilyKey: 'tvly-secret', fetch: net({ results: [{ ...hit, score: 0.4, url: 'https://www.bbc.com/news/x', title: 'ASML again' }, hit] }, { calls }) });
  assert.deepEqual([card.news?.via, card.news?.source, card.news?.url, card.news?.date], ['tavily', 'Reuters', hit.url, '20 November 2026']);
  assert.ok(wc(card.news!.summary) <= WORLD_WORDS && hit.content.startsWith(card.news!.summary.slice(0, 40)));
  assert.equal(calls.length, 1, 'no Gemini key, so no Gemini call');
  assert.ok(!calls[0].url.includes('tvly-secret') && !calls[0].body.includes('tvly-secret') && calls[0].headers.Authorization === 'Bearer tvly-secret');
  assert.equal(JSON.parse(calls[0].body).query, asml.world.query);
});

test('world card: falls back when Tavily fails, is slow, or returns nothing relevant from a trusted source', async () => {
  const cases: [string, typeof fetch, RegExp][] = [
    ['HTTP error', net({}, { status: 401 }), /HTTP 401/],
    ['slow', net({ results: [hit] }, { delay: 300 }), /too slow/],
    ['empty', net({ results: [] }), /returned nothing/],
    ['untrusted source', net({ results: [{ ...hit, url: 'https://some-blog.example.com/asml' }] }), /nothing relevant/],
    ['plain http', net({ results: [{ ...hit, url: 'http://www.reuters.com/x' }] }), /nothing relevant/],
    ['off topic', net({ results: [{ ...hit, title: 'Chip stocks rally', content: hit.content.replaceAll('ASML', 'A chip firm') }] }), /nothing relevant/],
    ['no text', net({ results: [{ ...hit, content: 'ASML.' }] }), /nothing relevant/],
    ['network', (async () => { throw new Error('offline'); }) as unknown as typeof fetch, /could not be reached/],
  ];
  for (const [name, fake, why] of cases) {
    const card = await worldCard(asml, { ...use, tavilyKey: 'k', fetch: fake });
    assert.equal(card.news?.via, 'fallback', name);
    assert.equal(card.news?.url, asml.world.fallback!.url, name);
    assert.match(card.reason ?? '', why, name);
  }
});

test('world card: Gemini may shorten the Tavily text, but may not add a fact that is not in it', async () => {
  const grounded = 'ASML booked 7.2 billion euros of orders in the third quarter, more than analysts expected.';
  const ok = await worldCard(asml, { ...use, tavilyKey: 'k', geminiKey: 'g', fetch: net({ results: [hit] }, { gemini: grounded }) });
  assert.deepEqual([ok.news?.via, ok.news?.summary], ['tavily', grounded]);
  for (const invented of [
    'ASML booked 7.2 billion euros of orders, up from 2.6 billion a year earlier.',          // a number from memory
    'ASML, led by Christophe Fouquet, booked 7.2 billion euros of orders.',                  // a name from memory
    Array(45).fill('ASML').join(' '),                                                         // too long
    '',
  ]) {
    const card = await worldCard(asml, { ...use, tavilyKey: 'k', geminiKey: 'g', fetch: net({ results: [hit] }, { gemini: invented }) });
    assert.equal(card.news?.via, 'tavily');
    assert.notEqual(card.news?.summary, invented);
    assert.equal(ungrounded(card.news!.summary, `${hit.title}. ${hit.content}`), null, 'what is shown comes from the result');
  }
});

test('world card helpers: grounding, extract, trusted sources, relevance', () => {
  const src = 'The EU agreed a 20 billion euro fund on Tuesday. France and Germany backed it.';
  assert.equal(ungrounded('The EU agreed a 20 billion euro fund, backed by France and Germany.', src), null);
  assert.match(ungrounded('The EU agreed a 25 billion euro fund.', src) ?? '', /number not in the source: 25/);
  assert.match(ungrounded('The fund was backed by France and Italy.', src) ?? '', /name not in the source: Italy/);
  assert.ok(wc(extract(Array(30).fill('One two three four five.').join(' '))) <= WORLD_WORDS);
  assert.equal(extract('Short text. Second sentence.'), 'Short text. Second sentence.');
  assert.equal(sourceOf('https://www.reuters.com/a', TRUSTED_SOURCES), 'Reuters');
  assert.equal(sourceOf('https://digital-strategy.ec.europa.eu/en/news/x', TRUSTED_SOURCES), 'European Union');
  assert.equal(sourceOf('https://reuters.com.evil.example/a', TRUSTED_SOURCES), null);
  assert.equal(sourceOf('not a url', TRUSTED_SOURCES), null);
  const long = ' and more text to make this long enough to count as a real snippet for the test.';
  assert.ok(isRelevant({ title: 'AI lifts productivity', content: 'A study finds gains.' + long }, [['AI'], ['productivity']]));
  assert.ok(!isRelevant({ title: 'Rain in Spain', content: 'It is said that it stays mainly on the plain.' + long }, [['AI'], ['productivity']]), '"AI" must be a word, not part of "rain"');
});

test('fallback cards point to trusted, named sources', () => {
  for (const t of DESK.filter((x) => x.world.fallback)) {
    const f = t.world.fallback!;
    assert.ok(!/\b(reportedly|rumou?r|may have)\b/i.test(f.summary), t.id);
    assert.ok(new URL(f.url).protocol === 'https:' && f.source.length > 2, t.id);
  }
});

test('the Inovta Desk prints as plain text with its "In our world" card', async () => {
  const card = await worldCard(DESK[2], use);
  const text = deskText(DESK[2], card);
  for (const part of ['The Inovta Desk', 'THE CRYSTAL COUNT', 'In our world · Now', 'inovta crystals = AI computing power', 'Source: Epoch AI', 'https://epoch.ai/', 'Decoder: crystals = chips']) assert.ok(text.includes(part), part);
  const scenario = deskText(DESK[7], await worldCard(DESK[7], use));
  assert.ok(scenario.includes('In our world · Scenario') && scenario.includes('Chinese credit') && !scenario.includes('Source:'));
});

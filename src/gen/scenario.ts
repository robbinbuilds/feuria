// Generates the content of one year, following "What we write and what is generated":
//   written by hand: the rules, the turning point, the crises, the data base, the names
//   generated here:  the scene of the year, two main tasks with one symptom per data point, a side quest,
//                    and the ideas of the ambitious Feurians
// The generator receives what the document lists: the path code, the world facts, the parameters and red zones,
// the data of the year's domain, and the rules. It picks effects from the fixed table; it never sets a number.
// Whatever comes back is checked. If it does not pass, the hand-written sample year is used.
import { ownAnswerProblems } from '../engine/engine.ts';
import { defaultConfig } from '../config.ts';
import type { Effect, EventContent, OwnAnswer } from '../engine/types.ts';
import { DOMAINS, database } from '../content/database.ts';
import { yearContent as sampleYear } from '../content/index.ts';
import { validateEvent, validateYear } from '../engine/validate.ts';
import { SIZES, WORLD_PARAMS } from '../engine/types.ts';
import type { AnswerContent, ScenarioContext, TaskContent, YearContent } from '../engine/types.ts';
import { names as N } from '../names.ts';
import { askJson } from './gemini.ts';

export const MAX_SYMPTOMS = 4; // a main task shows at most this many symptoms, however rich its data

// ---------- real-world names that may never reach the player ----------
const REAL = /\b(Europe\w*|EU|E\.U\.|Germany|German\w*|France|French|Ital\w+|Spain|Spanish|Portug\w+|Netherlands|Dutch|Greece|Greek|Ireland|Irish|Belgi\w+|Czech\w*|Serbia\w*|Hungar\w+|China|Chinese|America\w*|United States|USA?|U\.S\.|Russia\w*|Brussels|Berlin|Paris|Madrid|Lisbon|Athens|Draghi|Volkswagen|Mercedes|Schaeffler|Nasdaq|NATO|euros?|dollars?|GDP|AI|artificial intelligence|venture capital|populis\w+|far right|member states?|unicorns?|megawatt\w*|Hormuz|Middle East|rare earths?|cloud|chips?|drones?|cars?)\b|[€$]/;

function strings(v: unknown, out: string[] = []): string[] {
  if (typeof v === 'string') out.push(v);
  else if (Array.isArray(v)) v.forEach((x) => strings(x, out));
  else if (v && typeof v === 'object') Object.values(v).forEach((x) => strings(x, out));
  return out;
}
export function realNames(v: unknown): string[] {
  const found = new Set<string>();
  for (const s of strings(v)) { const m = s.match(REAL); if (m) found.add(m[0]); }
  return [...found];
}

// ---------- words of our own time that break the fable ----------
const MODERN = /\b(corporat\w*|compan(?:y|ies)|layoffs?|laid off|retrain\w*|programs?|programmes?|subsid\w+|budgets?|invest\w*|econom\w+|industr\w+|sectors?|infrastructure|polic(?:y|ies)|regulat\w+|startups?|technolog\w+|digital|percent\w*|manufactur\w+|employ\w+|unemploy\w+|workforce|funding|governments?|strateg\w+|innovat\w+|billions?|millions?|massive|displaced|stakeholders?|initiative|incentiv\w+|deficits?|inflation|recession|exports?|imports?|supply chain|consumers?|taxpayers?|officials?|bureaucra\w+)\b|%/i;
// ---------- wording that takes sides between the two answers ----------
const LOADED = /\b(turn (?:our|a|your) (?:eyes?|backs?|blind eye)|look(?:ing)? away|close (?:our|your) eyes|ignor\w+|abandon\w*|neglect\w*|fend for (?:them|it)sel\w+|regardless|let (?:\w+ ){1,4}(?:starve|wither|rot|die|perish|suffer|drift away)|beg(?:ging)? for|turn a deaf ear)\b/i;
export function loadedWords(c: YearContent): string[] {
  const found = new Set<string>();
  const tasks = [...(c.mainTasks ?? []).flatMap((m) => m.symptoms), ...(c.sideQuests ?? []).flatMap((q) => q.tasks)];
  for (const t of tasks) for (const a of t.answers) { const m = a.label.match(LOADED); if (m) found.add(m[0].toLowerCase()); }
  return [...found];
}
export function modernWords(v: unknown): string[] {
  const found = new Set<string>();
  for (const s of strings(v)) { const m = s.match(MODERN); if (m) found.add(m[0].toLowerCase()); }
  return [...found];
}

// ---------- what the model must return ----------
const str = { type: 'STRING' };
const effect = {
  type: 'OBJECT', required: ['param', 'size'],
  properties: { param: { type: 'STRING', enum: [...WORLD_PARAMS] }, size: { type: 'STRING', enum: [...SIZES] } },
};
// The direction of an effect follows from where it stands, so the model cannot get the trade-off wrong:
// in a main task letter, answer a "costs" a parameter and answer b "helps" one. In a side quest letter each answer does both.
const costing = { type: 'OBJECT', required: ['label', 'costs'], properties: { label: str, costs: effect } };
const helping = { type: 'OBJECT', required: ['label', 'helps'], properties: { label: str, helps: effect } };
const both = { type: 'OBJECT', required: ['label', 'helps', 'costs'], properties: { label: str, helps: effect, costs: effect } };
const head = { dataId: str, from: str, title: str, text: str };
const letter = { type: 'OBJECT', required: ['dataId', 'from', 'title', 'text', 'a', 'b'], properties: { ...head, a: costing, b: helping } };
const sideLetter = { type: 'OBJECT', required: ['dataId', 'from', 'title', 'text', 'a', 'b'], properties: { ...head, a: both, b: both } };
const mainTask = {
  type: 'OBJECT', required: ['problemId', 'title', 'text', 'terrazone', 'ifItSucceeds', 'succeeded', 'failed', 'symptoms'],
  properties: { problemId: str, title: str, text: str, terrazone: str, ifItSucceeds: str, succeeded: str, failed: str, symptoms: { type: 'ARRAY', items: letter } },
};
const idea = { type: 'OBJECT', required: ['idea', 'ifSound', 'ifReckless', 'worked', 'failed', 'wentWrong', 'raisesAether', 'recklessDamage'], properties: { idea: str, ifSound: str, ifReckless: str, worked: str, failed: str, wentWrong: str, raisesAether: { type: 'BOOLEAN' }, recklessDamage: { type: 'STRING', enum: [...WORLD_PARAMS] } } };
const SCHEMA = {
  type: 'OBJECT', required: ['introTitle', 'introParagraphs', 'mainTasks', 'sideQuest', 'ideas'],
  properties: {
    introTitle: str, introParagraphs: { type: 'ARRAY', items: str },
    mainTasks: { type: 'ARRAY', items: mainTask },
    sideQuest: { type: 'OBJECT', required: ['problemId', 'title', 'tasks'], properties: { problemId: str, title: str, tasks: { type: 'ARRAY', items: sideLetter } } },
    ideas: { type: 'ARRAY', items: idea },
  },
};

// ---------- the prompt ----------
const P = N.params;
const SYSTEM = `You write one year of a decision game called ${N.world}. ${N.world} is a fantasy world that stands for Europe, but the player must only half realise it: you never use a real-world name.

THE WORLD
- ${N.world} is made of ${N.zones}: ${Object.values(N.terrazones).join(', ')}. ${N.terrazones.franiona} stands for France, ${N.terrazones.hartmark} for Germany. Facts about other countries or about the whole of Europe are placed in ${N.terrazones.lowmere} or told as being about all of ${N.world}.
- ${N.rivals.ameron} stands for the United States and ${N.rivals.qinara} for China. They are the two great powers beyond the borders.
- ${P.orbs} are money and prosperity: they keep the fields green and the homes warm. ${P.aether} is the new craft others have mastered (innovation, above all AI). ${P.ambio} is collective ambition.
- ${N.things.drakes} are the old industry of ${N.terrazones.hartmark} (cars). ${N.things.hollows} are the cheaper, faster-made rivals, made with ${P.aether.toLowerCase()}. ${N.things.ember} is fuel and energy, ${N.things.leylines} carry power, ${N.things.crystal} is the raw material every ${P.aether.toLowerCase()} tool needs.
- The six parameters you may move: roots (land, resources, nature), orbs (prosperity), aether (innovation), unity (how well the ${N.zones} hold together: raised by sharing costs and gains, lowered when one zone suffers or outgrows the others), people (wellbeing, being listened to), independence (how little ${N.world} relies on ${N.rivals.ameron} and ${N.rivals.qinara}).

HOW A YEAR IS BUILT
- You get real problems with their data points. Choose TWO problems that have three or more data points: each becomes a main task. Choose ONE problem with one or two data points: it becomes the side quest.
- Each data point you use becomes exactly one letter: a ${N.inhabitant} tells the player about it in their own voice, as something that happened to them. The player meets a breeder, not a statistic. Use between 3 and ${MAX_SYMPTOMS} data points for a main task, and all data points of the side quest problem. Never use a data point twice.
- Retell every fact in Feurian terms. Keep its proportion ("twice the price", "one stable in three", "a thousand hands") but never its real names, currencies, units or modern words. No company names, no country names, no "AI", no "cars".
- A letter has a short title, the letter itself (two to four sentences, first person, concrete, no jargon) and two answers. The answers are things the player decides, written as short actions ("Pay the breeders to keep their stables open").
- Answers are trade-offs. Every answer helps one thing and costs another, and the answer text must make both the gain and the price understandable, because the player does not see the effects before choosing. There is no obviously right answer and no bold or heroic answer.
- For a letter of a main task: answer "a" works on the larger problem and pays for it: "costs" names the one parameter that goes down. Answer "b" does the opposite: "helps" names the one parameter that goes up, and the larger problem slides. The answer texts must fit: a reader of answer a must see what it spends or risks, and a reader of answer b must see what it saves or protects.
- For a side quest letter: each answer "helps" one parameter and "costs" a different one.
- "helps" and "costs" must be what that choice really does. Buying, renting or borrowing from ${N.rivals.ameron} or ${N.rivals.qinara} saves orbs or brings aether, and it never raises independence. Doing something together across ${N.zones} raises unity. Sparing the land raises roots. Listening to people raises people.
- Titles are in sentence case ("The blind watchtowers"), never Title Case. The scene title starts with "Year one:", "Year two:", "Year three:" or "Year four:".
- "from" is always a name and a role, separated by a comma: "${N.people.brenna}, drake breeder of ${N.terrazones.hartmark}".
- For every "helps" and "costs" you choose the parameter and a size from the fixed table (small, medium, large). Use mostly small and medium, rarely large. Spread the costs over different parameters across the year: orbs may be the cost of at most one answer in three, and at least two answers of the year must bring orbs in (selling, trading, a toll, a saving). You never write a number for an effect.
- Each main task also needs: a title naming the larger problem in Feurian terms, one sentence describing it, the ${N.zone} it is in, one sentence starting "If enough goes its way," and one sentence each for how it turned out when it succeeded and when it failed.
- The ambitious ${N.inhabitants}: you are given their names. For each, write a bold idea in their own voice (two or three sentences) that fits this year's troubles, what others say about it if it is sound ("The ... you ask say ..."), what others say if it is reckless, whether a success would raise aether, and which parameter a reckless version would damage. The idea itself must not reveal whether it is sound or reckless. Then tell how it ends, in one or two concrete sentences each, as something that happened: "worked" (the idea was sound and it worked: what can be seen of it now), "failed" (the idea was sound but did not work out: what bad luck stopped it, so the reader sees it was not a foolish idea), and "wentWrong" (the idea was reckless and was backed anyway: what it damaged, which must fit the parameter you chose for recklessDamage and what the others warned of).

VOICE
- This is a fable, told in the words of its own world. A reader should never hear a newspaper, a ministry or a boardroom. If a word would sound odd in an old folk tale, do not use it.
- Never use: company, corporate, firm, layoffs, retraining, program, subsidy, budget, invest, economy, industry, sector, infrastructure, policy, regulation, technology, government, strategy, innovation, employment, funding, deficit, exports, imports, percent, million, billion.
- Say instead: guild, workshop, stable, forge, mill, loom (not company or industry). Hands, stablehands, smiths, apprentices (not workers or workforce). Sent home, turned out, let go (not laid off). Learn a new trade, apprentice them to the smiths (not retraining). Orbs, the common chest, the orb stores (not money, budget, funding). The Council, the moot, the reeve (not government). Craft, aether craft (not technology or innovation). Half, one in three, twice as many, a thousand (not percent or millions).
- Answers are things a person would say out loud in that world, short and concrete, naming who and what. Bad: "Fund a massive retraining program for all displaced guild workers". Good: "Send the stablehands to the smiths to learn a new trade". Bad: "Approve the mass layoffs to protect corporate ledgers". Good: "Let the guild send its hands home and keep its chests full". Bad: "Subsidize bread and fuel for all households". Good: "Hand out bread and ember from the common chest".

FAIRNESS
- Both answers are choices a wise and decent person could make. Neither is the kind one or the cruel one. A player must not be able to tell from the wording which answer the writer prefers.
- Write each answer as what it does and what it is for, in the same plain, active voice. Answer b is not "doing nothing" or "looking away": it is choosing something else, and the text names that something else. It keeps the orbs for a harder winter, spares the forest, leaves the choice to the guilds, holds the terrazones to their word.
- Never use words that judge the choice: turn our eyes away, look away, close our eyes, ignore, abandon, neglect, let them starve, let it wither, let it rot, fend for themselves, regardless, despite, beg, merely, simply, at least. Do not make one answer warm and specific and the other cold and vague.
- Bad pair: "Draw from the common store to keep every stablehand fed and housed" / "Turn our eyes away and let the hands seek their own bread". Good pair: "Feed and house the stablehands from the common store" / "Keep the common store for winter, and let the hands find work in the fields".
- Bad: "Let the hamlets wither and concentrate all hands in the capital". Good: "Gather the hands in the capital, where there is work for them".

CONSISTENCY
- You are told what happened before: the path code (per year: B = a bold choice, S = a safe one, then + or - for each of that year's two main tasks, succeeded or failed), the world facts, and which parameters are in a red zone. The scene of the year (a title and two or three short paragraphs, told to the player as "you") must follow from them: mention what was chosen and who was backed or turned away where it fits, and let a red parameter be felt in the scene. Never contradict them.
- The year ends in a turning point that is already written. You are given it. The whole year leads toward it: choose the main tasks that prepare it best, and let the scene and the letters make the reader feel it coming. Do not write the turning point and do not resolve it.
- Letters are written by the people you are given, each with a fitting role ("Name, role"). Use each letter writer at most twice.
- Plain English, short sentences, no lists, no exclamation marks. The tone is a quiet fable, not a report.`;

function describePath(ctx: ScenarioContext): string {
  if (!ctx.pathCode) return 'This is the first year. Nothing has happened yet: the player has just arrived.';
  return `Path so far: ${ctx.pathCode}`;
}

function userPrompt(ctx: ScenarioContext, base: YearContent, writers: string[], extra: string): string {
  const problems = database.filter((p) => p.year === ctx.year).map((p) => ({
    problemId: p.id, problem: p.title, canBe: p.dataPoints.length >= 3 ? 'main task' : 'side quest', couldAppearAs: p.inFeuria, usuallyMoves: p.moves,
    dataPoints: p.dataPoints.map((d) => ({ dataId: d.id, fact: d.fact, country: d.country })),
  }));
  const ideas = [...base.ambitions, ...(base.highRisk ? [base.highRisk] : [])].map((a, i) => ({ index: i, person: a.person, highRisk: !!base.highRisk && a === base.highRisk, knownFor: a.idea }));
  return JSON.stringify({
    year: ctx.year,
    domainOfTheYear: DOMAINS[ctx.year - 1],
    whatHappenedBefore: describePath(ctx),
    storySoFar: (ctx as ScenarioContext & { story?: string[] }).story ?? [],
    worldFacts: ctx.facts,
    parameters: ctx.params,
    parametersInARedZone: ctx.redZones,
    turningPointOfThisYear: { title: base.turningPoint.title, text: base.turningPoint.text },
    problemsOfThisDomain: problems,
    letterWriters: writers,
    ambitiousFeurians: ideas,
    instructions: `Return the scene, two main tasks, one side quest and exactly ${ideas.length} ideas, in the order of ambitiousFeurians. Every year opens in winter: the scene is set in winter, and the letters run from winter to summer. Each ambitious Feurian keeps the core of the idea they are knownFor (their picture shows it): retell it for this story, do not swap it for another. storySoFar tells, in order, everything the outsider did and what followed. Continue that story: the scene opens on its consequences, and letter writers who appear in it remember what the outsider told them and what came of it.${extra}`,
  }, null, 1);
}

// ---------- from the model's answer to content, and the checks ----------
function toAnswer(id: 'a' | 'b', a: any, main: boolean): AnswerContent {
  const effects: AnswerContent['effects'] = [];
  if (a?.helps && !(main && id === 'a')) effects.push({ param: a.helps.param, dir: 'up', size: a.helps.size });
  if (a?.costs && !(main && id === 'b')) effects.push({ param: a.costs.param, dir: 'down', size: a.costs.size });
  return { id, label: String(a?.label ?? ''), effects, progress: !main ? undefined : id === 'a' ? 'adds' : 'takes' };
}
function toTask(id: string, t: any, main: boolean): TaskContent {
  return { id, dataId: String(t?.dataId ?? ''), from: String(t?.from ?? ''), title: String(t?.title ?? ''), text: String(t?.text ?? ''), answers: [toAnswer('a', t?.a, main), toAnswer('b', t?.b, main)] };
}

export function assemble(ctx: ScenarioContext, base: YearContent, raw: any): YearContent {
  const persons = [...base.ambitions, ...(base.highRisk ? [base.highRisk] : [])];
  const ideas = persons.map((p, i) => {
    const r = raw?.ideas?.[i] ?? {};
    return { id: p.id, person: p.person, idea: String(r.idea ?? ''), ifSound: String(r.ifSound ?? ''), ifReckless: String(r.ifReckless ?? ''), worked: String(r.worked ?? ''), failed: String(r.failed ?? ''), wentWrong: String(r.wentWrong ?? ''), successEffects: r.raisesAether ? [{ param: 'aether' as const, dir: 'up' as const, size: 'small' as const }] : [], recklessDamage: r.recklessDamage };
  });
  return {
    year: ctx.year,
    intro: { title: String(raw?.introTitle ?? ''), paragraphs: (raw?.introParagraphs ?? []).map(String) },
    mainTasks: (raw?.mainTasks ?? []).map((m: any, i: number) => ({
      id: `m${i + 1}`, problemId: String(m?.problemId ?? ''), title: String(m?.title ?? ''), text: String(m?.text ?? ''), terrazones: [String(m?.terrazone ?? '')],
      ifItSucceeds: String(m?.ifItSucceeds ?? ''), succeeded: String(m?.succeeded ?? ''), failed: String(m?.failed ?? ''),
      symptoms: (m?.symptoms ?? []).slice(0, MAX_SYMPTOMS).map((s: any, j: number) => toTask(`m${i + 1}s${j + 1}`, s, true)),
    })) as YearContent['mainTasks'],
    sideQuests: [{ id: 'side', title: String(raw?.sideQuest?.title ?? ''), tasks: (raw?.sideQuest?.tasks ?? []).map((t: any, j: number) => toTask(`side${j + 1}`, t, false)) }],
    ambitions: ideas.slice(0, base.ambitions.length),
    highRisk: base.highRisk ? ideas[ideas.length - 1] : undefined,
    turningPoint: base.turningPoint, // written by hand
    crises: base.crises, // written by hand
    events: base.events, // written by hand
  };
}

/** Everything the engine's own validator does not know: the data base, the names, the trade-offs. */
export function checkGenerated(c: YearContent, raw: any, writers: string[]): string[] {
  const out = validateYear(c);
  const problems = database.filter((p) => p.year === c.year);
  const used = new Set<string>();
  const zones: string[] = Object.values(N.terrazones);
  const checkTask = (t: TaskContent, where: string, problemId: string, main: boolean) => {
    const problem = problems.find((p) => p.id === problemId);
    if (!problem?.dataPoints.some((d) => d.id === t.dataId)) out.push(`${where}: dataId "${t.dataId}" is not a data point of problem "${problemId}"`);
    else if (used.has(t.dataId!)) out.push(`${where}: data point "${t.dataId}" is used twice`);
    used.add(t.dataId!);
    if (!writers.some((w) => t.from?.startsWith(w))) out.push(`${where}: "${t.from}" is not one of the given letter writers`);
    if (t.title.length < 3 || t.title.length > 70) out.push(`${where}: the title must be short`);
    if (t.text.length < 40 || t.text.length > 520) out.push(`${where}: the letter must be two to four sentences`);
    for (const a of t.answers) {
      const w = `${where}, answer ${a.id}`;
      if (a.label.length < 5 || a.label.length > 110) out.push(`${w}: the answer must be one short action`);
      if (a.effects.length < 1 || a.effects.length > 2) out.push(`${w}: one or two effects`);
      const gain = a.effects.some((e) => e.dir === 'up') || a.progress === 'adds';
      const cost = a.effects.some((e) => e.dir === 'down') || a.progress === 'takes';
      if (!gain || !cost) out.push(`${w}: every answer must help one thing and cost another`);
      if (new Set(a.effects.map((e) => e.param)).size !== a.effects.length) out.push(`${w}: the same parameter twice`);
    }
    if (main && t.answers[0].progress !== 'adds') out.push(`${where}: answer a of a main task letter must have progress "adds"`);
    if (main && t.answers[1].progress === 'adds') out.push(`${where}: answer b must not add progress`);
  };
  c.mainTasks?.forEach((m, i) => {
    const problem = problems.find((p) => p.id === m.problemId);
    if (!problem) out.push(`mainTasks[${i}]: unknown problem "${m.problemId}"`);
    else if (problem.dataPoints.length < 3) out.push(`mainTasks[${i}]: problem "${m.problemId}" has too few data points for a main task`);
    if (m.symptoms.length > MAX_SYMPTOMS) out.push(`mainTasks[${i}]: at most ${MAX_SYMPTOMS} letters`);
    if (!zones.includes(m.terrazones[0])) out.push(`mainTasks[${i}]: terrazone must be one of ${zones.join(', ')}`);
    for (const k of ['title', 'text', 'ifItSucceeds', 'succeeded', 'failed'] as const) if (!m[k] || m[k]!.length < 8) out.push(`mainTasks[${i}].${k} is missing`);
    m.symptoms.forEach((s, j) => checkTask(s, `main task ${i + 1}, letter ${j + 1}`, m.problemId ?? '', true));
  });
  if (c.mainTasks?.length === 2 && c.mainTasks[0].problemId === c.mainTasks[1].problemId) out.push('the two main tasks must come from different problems');
  const sideId = String(raw?.sideQuest?.problemId ?? '');
  const sideProblem = problems.find((p) => p.id === sideId);
  if (!sideProblem) out.push(`side quest: unknown problem "${sideId}"`);
  else if (sideProblem.dataPoints.length > 2) out.push('side quest: its problem must have one or two data points');
  c.sideQuests?.[0]?.tasks.forEach((t, j) => checkTask(t, `side quest, letter ${j + 1}`, sideId, false));
  if (!c.intro?.title || (c.intro?.paragraphs.length ?? 0) < 2) out.push('the scene needs a title and two or three paragraphs');
  [...(c.ambitions ?? []), ...(c.highRisk ? [c.highRisk] : [])].forEach((a, i) => {
    if (a.idea.length < 30 || !a.ifSound || !a.ifReckless) out.push(`ideas[${i}]: idea, ifSound and ifReckless are all needed`);
  });
  const noIds = (t: TaskContent) => ({ ...t, dataId: undefined });
  const generated = { intro: c.intro, ideas: [c.ambitions, c.highRisk], side: c.sideQuests?.map((q) => ({ title: q.title, tasks: q.tasks.map(noIds) })),
    mains: c.mainTasks?.map((m) => ({ ...m, problemId: undefined, symptoms: m.symptoms.map(noIds) })) };
  const real = realNames(generated);
  if (real.length) out.push(`real-world or modern words are not allowed: ${real.join(', ')}`);
  const modern = modernWords(generated);
  const loaded = loadedWords(c);
  if (loaded.length) out.push(`these words judge the choice, say what the answer protects in neutral words: ${loaded.join(', ')}`);
  if (modern.length) out.push(`these words do not belong in a fable, say it the way the VOICE rules show: ${modern.join(', ')}`);
  // Costs spread over the parameters: when most answers cost orbs, Orbs becomes a one-way drain and every season ends in the same crisis.
  const answers = [...c.mainTasks.flatMap((m) => m.symptoms), ...c.sideQuests.flatMap((q) => q.tasks)].flatMap((t) => t.answers);
  const orbCosts = answers.filter((a) => a.effects.some((e) => e.param === 'orbs' && e.dir === 'down')).length;
  const orbGains = answers.filter((a) => a.effects.some((e) => e.param === 'orbs' && e.dir === 'up')).length;
  if (orbCosts > Math.ceil(answers.length * 0.4)) out.push(`${orbCosts} of ${answers.length} answers cost orbs: at most one in three may, spread the costs over other parameters`);
  if (orbGains < 2) out.push('at least two answers of the year must bring orbs in');
  return out;
}

/** Rewords only the sentences that use a real-world or modern word, and leaves the rest of the year as it is. */
async function repairWords(c: YearContent): Promise<void> {
  const spots: { holder: any; key: string | number }[] = [];
  const walk = (v: any, skip: boolean) => {
    if (!v || typeof v !== 'object') return;
    for (const [k, x] of Object.entries(v)) {
      if (k === 'turningPoint' || k === 'crises' || k === 'dataId' || k === 'problemId' || k === 'id' || k === 'person' || k === 'from') continue;
      if (typeof x === 'string') { if (!skip && (REAL.test(x) || MODERN.test(x) || (k === 'label' && LOADED.test(x)))) spots.push({ holder: v, key: Array.isArray(v) ? Number(k) : k }); }
      else walk(x, skip);
    }
  };
  walk(c, false);
  if (spots.length === 0) return;
  const texts = spots.map((sp) => sp.holder[sp.key] as string);
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
${SYSTEM.slice(SYSTEM.indexOf('VOICE'), SYSTEM.indexOf('CONSISTENCY'))}
YOUR TASK NOW
You get a list of sentences from the game. Each uses a word that does not belong: a real-world name, a word of our own time, or wording that judges a choice. Rewrite each one so it says the same thing in the words of the fable. If the words to avoid judge the choice, rewrite the answer so it plainly names what that choice saves or protects, with no blame in it. Keep the meaning, the length and the speaker. Return exactly as many rewrites as you were given, in the same order.`;
  const { json } = await askJson(system, JSON.stringify({ sentences: texts.map((t) => ({ text: t, wordsToAvoid: [...realNames(t), ...modernWords(t), ...(t.match(LOADED) ?? []).slice(0, 1)] })) }, null, 1),
    { type: 'OBJECT', required: ['rewrites'], properties: { rewrites: { type: 'ARRAY', items: str } } }, 30000);
  const out: string[] = (json?.rewrites ?? []).map(String);
  if (out.length !== spots.length) return;
  spots.forEach((sp, i) => { if (out[i].length > 3) sp.holder[sp.key] = out[i]; });
}

export interface Generated {
  content: YearContent;
  source: 'generated' | 'sample';
  model?: string;
  ms?: number;
  attempts: number;
  errors: string[]; // why it fell back, or what the first attempt got wrong
}

export async function generateYear(ctx: ScenarioContext): Promise<Generated> {
  const base = sampleYear(ctx);
  const taken = [...base.ambitions, ...(base.highRisk ? [base.highRisk] : [])].map((a) => a.person);
  // Whoever already writes an urgent letter or a crisis letter does not also write an ordinary one, as long as enough others are left.
  const busy = [...(base.events ?? []).map((e) => e.task.from ?? ''), ...Object.values(base.crises).flatMap((c) => c.tasks.map((t) => t.from ?? ''))];
  // The ambitious Feurians of every year only ever come with their own idea: they never write an ordinary letter,
  // so a player does not meet them as a complainer in year 1 and as a visionary in year 3.
  const P2 = N.people;
  const ambitious: string[] = [P2.ysolde, P2.maud, P2.sela, P2.ansel, P2.tamsin, P2.keth, P2.petra, P2.joss, P2.idony, P2.berrin, P2.lysa, P2.corin];
  const all = Object.values(N.people).filter((n) => n !== N.people.corvin && !ambitious.includes(n) && !taken.some((t) => t.startsWith(n)));
  const quiet = all.filter((n) => !busy.some((b) => b.includes(n)));
  const writers = quiet.length >= 6 ? quiet : all;
  if (process.env.FEURIA_DEBUG) console.log('writers', writers.length, 'of', all.length);
  let errors: string[] = [];
  let extra = '';
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const { json, model, ms } = await askJson(SYSTEM, userPrompt(ctx, base, writers, extra), SCHEMA);
      const content = assemble(ctx, base, json);
      let found = checkGenerated(content, json, writers);
      // Only the wording is wrong: reword those sentences, up to twice, and check again.
      for (let round = 0; round < 2 && found.length > 0 && found.every((f) => /words/.test(f)); round++) {
        try { await repairWords(content); } catch { break; }
        found = checkGenerated(content, json, writers);
      }
      if (found.length === 0) return { content, source: 'generated', model, ms, attempts: attempt, errors };
      errors = found;
      extra = ` Your previous answer was rejected for these reasons. Fix every one of them: ${found.slice(0, 12).join('; ')}`;
    } catch (err) {
      errors = [(err as Error).message];
      if (/GEMINI_API_KEY/.test(errors[0])) break;
    }
  }
  return { content: base, source: 'sample', attempts: 3, errors };
}

// ---------- the ending: the last edition of the newspaper ----------
// The type of ending comes from the skeleton. The paper that reports it is written here, from what happened.
const quote = { type: 'OBJECT', required: ['who', 'quote'], properties: { who: str, quote: str } };
const PAPER_SCHEMA = {
  type: 'OBJECT', required: ['headline', 'subhead', 'lead', 'years', 'voices', 'beyond', 'editorial', 'notice'],
  properties: {
    headline: str, subhead: str, lead: { type: 'ARRAY', items: str }, years: { type: 'ARRAY', items: str },
    voices: { type: 'ARRAY', items: quote }, beyond: str, editorial: { type: 'ARRAY', items: str }, notice: str,
  },
};
export interface Paper {
  headline: string;
  subhead: string;
  lead: string[];
  years: string[]; // one line per year played
  voices: { who: string; quote: string }[];
  beyond: string; // how Ameron and Qinara take the news
  editorial: string[]; // the verdict
  notice: string; // one small notice from daily life
}
export interface EndingRequest {
  kind: 'lost' | 'final';
  type: string; // the type from the skeleton
  meaning: string; // one line saying what this type of ending is
  context: ScenarioContext;
  state: string[]; // the state of Feuria at the end, in plain sentences
  years: { year: number; troubles: string[]; decision: string; result: string }[];
  story?: string[]; // everything that happened, in order
}
export async function generateEnding(req: EndingRequest): Promise<{ paper: Paper | null; source: 'generated' | 'sample'; errors: string[] }> {
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
YOUR TASK NOW
You write the last edition of ${N.paper}, the newspaper of ${N.world}. It appears on the day the story ends: ${'after the four years the outsider spent in ' + N.world}, or on the day ${N.world} fell if the ending is a lost one. The outsider is the player: a stranger sent by ${N.wise} from another world, who was asked to help and made the decisions. The paper writes about them in the third person, as "the outsider".

The verdict is already decided and given to you as the type of ending and its meaning. You do not change it. You report it, the way a newspaper would: concretely, with places, people and consequences.

Write:
- headline: at most nine words, sentence case.
- subhead: one sentence under it.
- lead: four paragraphs. First what ${N.world} looks like today, in images a reader could see from a window. Then how it came to this: go through the years, name the troubles of each year and how they ended, and the decision taken each autumn. Then the people: who was backed and stayed, who was turned away and left. Then what it means for the years to come.
- years: one line for each year that was played, in order, each starting with "Year one:", "Year two:" and so on.
- voices: three or four short quotes from named ${N.inhabitants} who lived through it. Use people from the world facts and from the troubles. Each has "who" (name and role) and a quote of one or two sentences in their own voice. They do not all agree.
- beyond: two or three sentences on how ${N.rivals.ameron} and ${N.rivals.qinara} take the news.
- editorial: the paper's own verdict on the outsider, in three short paragraphs. Fair, specific, not flattering and not cruel. It names what was done well and what was not, and ends on one plain sentence.
- picture: what the paper's engraver should draw for the lead story: ONE thing that can stand alone, an object, a building, a beast or a vehicle from the story, with two or three plain details, in at most twelve words. No people's names, no writing on it, no scene with several things. Espresso, which draws it, reads words literally and ignores style: describe how the thing LOOKS (shape, material, colour), never what it is called in the story ("a drake stable" may come back as a drake); no glow, light or smoke effects; if it is a person, say "human". For example: "a stone toll gate with a heavy chain across the road".
- notice: one small notice from daily life (a market, a lost drake, a festival) that quietly shows the state ${N.world} is in.

Stay inside the world, in the words of its own time: guild not company, hands not workers, the common chest not budget, the Council not government, craft not technology, half or one in three not percent. No real-world names, no modern words, no numbers for parameters, and none of these game words: parameter, path, turning point, main task, side quest, crisis letter, red zone, bold option, safe option. Plain English, short sentences. A newspaper, not a fable: dry where a paper would be dry.`;
  try {
    const { json } = await askJson(system, JSON.stringify(req, null, 1), PAPER_SCHEMA, 60000);
    const paper: Paper = {
      headline: String(json?.headline ?? ''), subhead: String(json?.subhead ?? ''),
      lead: (json?.lead ?? []).map(String), years: (json?.years ?? []).map(String),
      voices: (json?.voices ?? []).map((v: any) => ({ who: String(v?.who ?? ''), quote: String(v?.quote ?? '') })).filter((v: any) => v.who && v.quote),
      beyond: String(json?.beyond ?? ''), editorial: (json?.editorial ?? []).map(String), notice: String(json?.notice ?? ''),
    };
    const errors = [
      ...(paper.headline.length < 8 || paper.lead.length < 3 || paper.editorial.length < 2 ? ['too short'] : []),
      ...realNames(paper).map((r) => `real-world word: ${r}`),
      ...modernWords(paper).map((r) => `modern word: ${r}`),
      ...(/\b(parameters?|path code|turning points?|main tasks?|side quests?|red zones?|bold option|safe option)\b/i.test(strings(paper).join(' ')) ? ['game words'] : []),
    ];
    if (errors.length === 0) return { paper, source: 'generated', errors };
    return { paper: null, source: 'sample', errors };
  } catch (err) {
    return { paper: null, source: 'sample', errors: [(err as Error).message] };
  }
}

// ---------- the paper between seasons ----------
// Each season ends with an edition of the paper. Its facts come from the game; only the wording is written here.
export interface EditionRequest {
  year: number;
  season: string;
  lead: string; // the most important thing that happened
  facts: string[]; // everything that happened this season
  state: string[]; // the state of Feuria, in plain sentences
  changes: string[]; // what rose and fell
  story?: string[]; // what happened in earlier seasons
}
export interface EditionText { headline: string; kicker: string; article: string[]; briefs: { headline: string; text: string }[]; voice: { who: string; quote: string }; beyond: string; notice: string; picture?: string }
export async function generateEdition(req: EditionRequest): Promise<{ text: EditionText | null; source: 'generated' | 'sample'; errors: string[] }> {
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
${SYSTEM.slice(SYSTEM.indexOf('VOICE'), SYSTEM.indexOf('FAIRNESS'))}
YOUR TASK NOW
You write this season's edition of ${N.paper}, the newspaper of ${N.world}. You are given what happened this season and how ${N.world} stands. The decisions were taken by the outsider: a stranger sent by ${N.wise}, whom the paper calls "the outsider". Report only what you are given. Do not invent decisions, outcomes or people. "story" tells what happened in earlier seasons: refer back to it where it explains this season, and never contradict it.

Write a front page:
- headline: at most eight words, sentence case, about the lead. A real headline: a subject and a verb.
- kicker: one sentence under the headline that adds the second most important thing.
- article: the lead story in three paragraphs, about 120 words in all. First what happened, concretely. Then what led to it or who decided it. Then what people in ${N.world} can see of it: let the state of ${N.world} show in details a person could see from a window. Dry and plain, as a paper writes.
- briefs: exactly two short items for the column "In brief", each with a headline of at most six words and a text of one or two sentences, about other facts of the season. If nothing else happened, write about daily life in a terrazone in a way that fits the state of ${N.world}.
- voice: one named ${N.inhabitant} from the facts (name and role in "who") and what they say about the season, in one or two sentences.
- beyond: two sentences of news from ${N.rivals.ameron} or ${N.rivals.qinara}, fitting how much ${N.world} depends on them now.
- notice: one small notice from daily life (a market, a lost drake, a festival, a price) that quietly shows the state of ${N.world}.

No real-world names, no modern words, no numbers for the state of ${N.world}, and none of these game words: parameter, path, turning point, main task, side quest, crisis letter, red zone, option, conversation.`;
  try {
    const { json } = await askJson(system, JSON.stringify(req, null, 1),
      { type: 'OBJECT', required: ['headline', 'kicker', 'article', 'briefs', 'voice', 'beyond', 'notice'],
        properties: { headline: str, kicker: str, article: { type: 'ARRAY', items: str }, beyond: str, notice: str, picture: str,
          briefs: { type: 'ARRAY', items: { type: 'OBJECT', required: ['headline', 'text'], properties: { headline: str, text: str } } }, voice: quote } }, 30000);
    const text: EditionText = {
      headline: String(json?.headline ?? ''), kicker: String(json?.kicker ?? ''), article: (json?.article ?? []).map(String),
      briefs: (json?.briefs ?? []).slice(0, 2).map((b: any) => ({ headline: String(b?.headline ?? ''), text: String(b?.text ?? '') })),
      voice: { who: String(json?.voice?.who ?? ''), quote: String(json?.voice?.quote ?? '') }, beyond: String(json?.beyond ?? ''), notice: String(json?.notice ?? ''), picture: String(json?.picture ?? '').trim() || undefined,
    };
    const errors = [
      ...(text.headline.length < 6 || text.article.join(' ').length < 200 ? ['too short'] : []),
      ...realNames(text).map((r) => `real-world word: ${r}`), ...modernWords(text).map((r) => `modern word: ${r}`),
      ...(/\b(parameters?|path code|turning points?|main tasks?|side quests?|red zones?)\b/i.test(strings(text).join(' ')) ? ['game words'] : []),
    ];
    return errors.length ? { text: null, source: 'sample', errors } : { text, source: 'generated', errors };
  } catch (err) {
    return { text: null, source: 'sample', errors: [(err as Error).message] };
  }
}

// ---------- the letters of a season, written from the story ----------
// The engine has already fixed who writes, about what, and what each answer does. This only writes the words,
// from everything the outsider did so far, so that the people of Feuria remember and the story holds together.
export interface LettersRequest {
  year: number;
  season: string;
  story: string[]; // everything that happened so far, in order
  state: string[]; // the state of Feuria, in plain sentences
  letters: { id: string; from: string; kind: string; about: string; title: string; text: string; answers: { label: string; does: string[] }[] }[];
}
export interface LetterText { id: string; title: string; text: string; a: string; b: string }
export async function generateLetters(req: LettersRequest): Promise<{ letters: LetterText[]; source: 'generated' | 'sample'; errors: string[] }> {
  if (!req.letters.length) return { letters: [], source: 'generated', errors: [] };
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
${SYSTEM.slice(SYSTEM.indexOf('VOICE'), SYSTEM.indexOf('CONSISTENCY'))}
YOUR TASK NOW
It is ${req.season.toLowerCase()} of year ${req.year}. ${N.inhabitants} are about to bring these letters to the outsider. Each letter has a first draft. Rewrite each one so it continues the story the outsider has lived so far ("story", in order, oldest first).
- Keep the same writer ("from"), the same trouble ("about") and the same two answers. Each answer must still plainly do what its "does" says (what rises, what falls, whether the larger trouble is helped or set back): only the wording may change.
- The writer remembers. When something in the story really touched them, their place, their trade or their ${N.zone}, they say so in one concrete clause, anywhere in the letter. Do this in about half of the letters, the ones with a real link; the others stay with their own trouble. If the outsider backed or turned away someone they know, they may mention it. Let what is going badly in ${N.world} ("state") be felt in the details.
- Vary how letters begin: no two letters start the same way, and none starts with "Since".
- Keep the two answers as close to the draft as you can: same action, same people, same scale. Change their wording only where the story makes the draft wrong. Both stay choices a wise person could make.
- Never repeat a letter of the story. Never contradict the story. Never invent an outcome the story does not contain.
- title: at most seven words, sentence case. text: two to four sentences, first person, at most 70 words. Each answer: at most fourteen words, a short action said out loud.
Return one entry per letter, with its id.`;
  const schema = { type: 'OBJECT', required: ['letters'], properties: { letters: { type: 'ARRAY', items: { type: 'OBJECT', required: ['id', 'title', 'text', 'a', 'b'], properties: { id: str, title: str, text: str, a: str, b: str } } } } };
  try {
    const { json } = await askJson(system, JSON.stringify(req, null, 1), schema, 25000);
    const errors: string[] = [];
    const letters: LetterText[] = [];
    for (const l of json?.letters ?? []) {
      const t: LetterText = { id: String(l?.id ?? ''), title: String(l?.title ?? '').trim(), text: String(l?.text ?? '').trim(), a: String(l?.a ?? '').trim(), b: String(l?.b ?? '').trim() };
      const bad = [
        ...(!req.letters.some((x) => x.id === t.id) ? ['unknown id'] : []),
        ...(t.text.length < 40 || t.text.length > 600 || !t.title || !t.a || !t.b || t.a.length > 140 || t.b.length > 140 ? ['wrong length'] : []),
        ...realNames(t).map((r) => `real-world word: ${r}`), ...modernWords(t).map((r) => `modern word: ${r}`),
        ...(/\b(parameters?|path code|turning points?|main tasks?|side quests?|red zones?|the player)\b/i.test(strings(t).join(' ')) ? ['game words'] : []),
      ];
      if (bad.length) errors.push(`${t.id}: ${bad.join(', ')}`); else letters.push(t);
    }
    return { letters, source: letters.length ? 'generated' : 'sample', errors };
  } catch (err) {
    return { letters: [], source: 'sample', errors: [(err as Error).message] };
  }
}

// ---------- the Wise: after a season where something happened ----------
// The Wise ties what the outsider just did to something true in the outsider's own world, from the data base only.
// The reveal is gradual: year 1 veiled, year 2 closer, year 3 names the countries and the powers, year 4 names Europe.
export interface WiseRequest {
  year: number;
  season: string;
  happened: string[]; // what happened this season, in words
  problemIds: string[]; // the real problems behind the troubles decided this season
  params: string[]; // the parameters that moved into or out of the red this season
}
export interface WiseText { text: string; fact: string; source: string; level: number }
const LEVEL: Record<number, string> = {
  1: `Speak veiled. Never use a real-world name (no country, city, continent, company, currency), and no modern words (no "AI", "cars", "startups"). Say "in your world" or "where you come from", and keep the real numbers and proportions of the fact, retold in the outsider's own world as things: "the wheeled carts of a land of makers", "thinking machines".`,
  2: `Speak closer, but still no real-world names (no country, city, continent or company). You may use modern words for things (cars, gas, factories, thinking machines). Keep the real numbers of the fact.`,
  3: `You may now name the real countries and the two great powers (for example Germany, France, the United States, China), but not the continent itself. Use the real numbers of the fact.`,
  4: `Say it plainly: name Europe, the countries and the powers. Use the real numbers of the fact. This is the year the outsider must understand where they have been.`,
};
export async function generateWise(req: WiseRequest): Promise<{ wise: WiseText | null; source: 'generated' | 'sample'; errors: string[] }> {
  const level = Math.max(1, Math.min(4, req.year));
  // the real problems that fit the season: the troubles decided, then those of this year that move what went into or out of the red
  const byId = req.problemIds.map((id) => database.find((p) => p.id === id)).filter((p): p is (typeof database)[number] => !!p);
  const byParam = database.filter((p) => p.year === req.year && p.moves.some((m) => req.params.includes(m)) && !byId.includes(p));
  const pool = [...byId, ...byParam, ...database.filter((p) => p.year === req.year && !byId.includes(p) && !byParam.includes(p))].slice(0, 4);
  const facts = pool.flatMap((p) => p.dataPoints.slice(0, 3).map((d) => ({ problem: p.title, fact: d.fact, source: p.sources[0] ?? '' })));
  if (!facts.length) return { wise: null, source: 'sample', errors: ['no facts'] };
  const system = `You are ${N.wise}: the voice that sent the outsider to ${N.world} from another world, the outsider's own. ${N.world} is that world (Europe) under other names: ${N.terrazones.hartmark} is Germany, ${N.terrazones.franiona} is France, ${N.rivals.ameron} is the United States, ${N.rivals.qinara} is China; orbs are money and prosperity, aether is new technology and above all AI, ember is energy, the drakes are the car industry, the Hollows the cheaper rivals.
A season has just ended. You are told what happened in it and given real facts from the outsider's world. Write what you say to the outsider now: one or two sentences, at most 45 words, in the second person, quiet and grave, not a lecture.
- Tie one thing that happened this season to ONE of the given facts. The fact must keep its numbers and must not be changed or extended. Never invent a number or a fact.
- ${LEVEL[level]}
- No advice about what to do next. No judgement of the outsider.
Return "text" and "fact": the index of the fact you used.`;
  // Two tries: when the first breaks a rule (a real name too early), the second is told exactly why.
  let errors: string[] = [];
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      const user = JSON.stringify({ season: `${req.season} of year ${req.year}`, happened: req.happened, facts: facts.map((f, i) => ({ index: i, fact: f.fact, about: f.problem })),
        ...(errors.length ? { yourPreviousAnswerWasRejected: errors.join('; ') + '. Write it again and keep to the rules.' } : {}) }, null, 1);
      const { json } = await askJson(system, user, { type: 'OBJECT', required: ['text', 'fact'], properties: { text: str, fact: { type: 'INTEGER' } } }, 15000);
      const text = String(json?.text ?? '').trim();
      const i = Number(json?.fact);
      const f = facts[Number.isInteger(i) && i >= 0 && i < facts.length ? i : 0];
      errors = [
        ...(text.length < 30 || text.length > 360 ? ['wrong length'] : []),
        ...(level <= 2 ? realNames(text).map((r) => `it used the real-world name "${r}", which is not allowed before year 3`) : []),
        ...(level === 3 && /\bEurope\w*/i.test(text) ? ['it named Europe, which is only allowed in year 4'] : []),
      ];
      if (!errors.length) return { wise: { text, fact: f.fact, source: f.source, level }, source: 'generated', errors };
    } catch (err) {
      errors = [(err as Error).message];
    }
  }
  return { wise: null, source: 'sample', errors };
}

export interface OutcomeRequest {
  letter: { from: string; title: string; text: string };
  answer: string; // what the outsider chose
  other: string; // what the outsider did not choose
  changes: string[]; // what changed in Feuria, in words: decided by the rules, never by the writer
  twist: 'lucky' | 'setback' | null;
  state: string[];
  story?: string[]; // what happened before this letter
}
/** Two or three sentences on what followed from an answer. The rules decided what changed; this only tells it. */
export async function generateOutcome(req: OutcomeRequest): Promise<{ text: string | null; source: 'generated' | 'sample'; errors: string[] }> {
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
${SYSTEM.slice(SYSTEM.indexOf('VOICE'), SYSTEM.indexOf('FAIRNESS'))}
YOUR TASK NOW
A ${N.inhabitant} wrote to the outsider, and the outsider answered. You are told the letter, the answer, and what then changed in ${N.world}. The changes are fixed: they were decided by the rules of the world. You tell what happened, so that every change makes sense.

Write "text": two or three short sentences, at most 55 words.
- Say concretely what followed from the answer: who did what, what was built, paid, closed, lost or won. Stay with the people and places of the letter.
- Every change you are given must be understandable from what you tell, as cause and effect. Do not mention any change you were not given, and do not contradict one.
- If twist is "lucky": something nobody foresaw made it turn out better or cheaper than expected. If twist is "setback": something nobody foresaw went wrong and it cost more than expected. The surprise must grow out of the situation in the letter: a person, the weather, a rival, a detail already there. Never a miracle, never a disaster from nowhere. If twist is null, it went as could be expected.
- "story", when given, is what happened earlier in the game: let what follows fit it, and name an earlier event or person when it is the cause.
- Do not judge the outsider or the answer. No advice. No numbers. Do not use the words ${P.roots}, ${P.unity}, ${P.people}, ${P.independence} or ${P.ambio} as names of scores: show them in what happens.
No real-world names and no modern words.`;
  try {
    const { json } = await askJson(system, JSON.stringify(req, null, 1), { type: 'OBJECT', required: ['text'], properties: { text: str } }, 12000);
    const text = String(json?.text ?? '').trim();
    const errors = [
      ...(text.length < 30 || text.length > 520 ? ['wrong length'] : []),
      ...realNames(text).map((r) => `real-world word: ${r}`), ...modernWords(text).map((r) => `modern word: ${r}`),
      ...(/\b(parameters?|path code|turning points?|main tasks?|side quests?|red zones?|the player)\b/i.test(text) ? ['game words'] : []),
    ];
    return errors.length ? { text: null, source: 'sample', errors } : { text, source: 'generated', errors };
  } catch (err) {
    return { text: null, source: 'sample', errors: [(err as Error).message] };
  }
}

export interface MonumentRequest { decision: string; text: string; chosen: string; chosenText?: string; result: string }
/** What a decision of the year leaves standing in Feuria: one thing to draw on the map, and its name. */
export async function generateMonument(req: MonumentRequest): Promise<{ prompt: string | null; name: string; errors: string[] }> {
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
YOUR TASK NOW
The outsider has taken the decision of the year for ${N.world}. You are told the decision, what was chosen and how it turned out. Name the ONE thing this decision leaves standing in ${N.world}, to be drawn small on the map: a building, a monument, a machine, a ship or a beast. It must follow from what was chosen, and show how it turned out (proud and whole if it went well, half built, shuttered or under a foreign flag if it did not).
- "object": what to draw, in at most fourteen words, plain and concrete, with two or three visible details. One thing only. No people's names, no writing on it. Espresso, which draws it, reads words literally and ignores style: describe how the thing LOOKS (shape, material, colour), never what it is called in the story ("a drake stable" may come back as a drake); no glow, light or smoke effects; if it is a person, say "human".
- "name": what ${N.inhabitants} call it, at most four words.
No real-world names and no modern words.`;
  try {
    const { json } = await askJson(system, JSON.stringify(req, null, 1), { type: 'OBJECT', required: ['object', 'name'], properties: { object: str, name: str } }, 12000);
    const prompt = String(json?.object ?? '').trim(), name = String(json?.name ?? '').trim();
    const errors = [...realNames({ prompt, name }).map((r) => `real-world word: ${r}`), ...modernWords({ prompt, name }).map((r) => `modern word: ${r}`), ...(prompt.length < 8 ? ['no object'] : [])];
    return { prompt: errors.length ? null : prompt, name, errors };
  } catch (err) {
    return { prompt: null, name: '', errors: [(err as Error).message] };
  }
}

// ---------- the referee: an answer in the player's own words, read into the fixed table ----------
// The player may write anything. The model's only job is to say which parameters that answer would move, in which direction
// and how strongly, in labels. It has no field for a number, and what it returns is checked by the engine's own rule
// (nothing is free: an answer may not give more than it costs) before the game accepts it.

const effects = { type: 'ARRAY', items: effect };
const fx = (list: unknown, dir: 'up' | 'down'): Effect[] => (Array.isArray(list) ? list : []).map((e: any) => ({ param: e?.param, dir, size: e?.size }));
/**
 * Makes a reading fair without asking again: the clerk may be generous, the rule is not.
 * What the answer helps is shrunk, largest first, until it no longer outweighs what it costs. An answer with no cost
 * at all gets the plainest one, a little of the orbs it takes to carry anything out. What the player asked for stays; only its size gives way.
 */
function makeFair(own: OwnAnswer): OwnAnswer {
  const W = { small: 1, medium: 2, large: 3 } as const, DOWN = { large: 'medium', medium: 'small' } as const;
  const seen = new Set<string>();
  let effects = own.effects.filter((e) => (WORLD_PARAMS as readonly string[]).includes(e.param) && (SIZES as readonly string[]).includes(e.size) && !seen.has(e.param) && !!seen.add(e.param)).slice(0, defaultConfig.ownAnswer.maxEffects);
  if (!effects.some((e) => e.dir === 'down')) effects = [{ param: effects.some((e) => e.param === 'orbs') ? 'people' : 'orbs', dir: 'down', size: 'small' } as Effect, ...effects].slice(0, defaultConfig.ownAnswer.maxEffects);
  const sum = (dir: string) => effects.filter((e) => e.dir === dir).reduce((n, e) => n + W[e.size], 0);
  const extra = () => (own.progress === 'adds' ? 1 : 0) - (own.progress === 'takes' ? 1 : 0);
  for (let guard = 0; guard < 12 && sum('up') + extra() > sum('down'); guard++) {
    const big = effects.filter((e) => e.dir === 'up').sort((a, b) => W[b.size] - W[a.size])[0];
    if (!big) break; // only the progress is left: it stands, the cost carries it
    if (big.size === 'small') effects = effects.filter((e) => e !== big);
    else big.size = DOWN[big.size];
  }
  // a lone "adds" against a small cost is even (1 against 1); against no room at all the cost grows one step
  if (sum('up') + extra() > sum('down')) { const c = effects.find((e) => e.dir === 'down' && e.size !== 'large'); if (c) c.size = c.size === 'small' ? 'medium' : 'large'; }
  return { ...own, effects };
}
export interface ReadingRequest {
  letter: { from: string; title: string; text: string };
  given: { label: string; does: string[] }[]; // the two written answers and what each does, as a measure
  words: string; // what the player wrote
  forTrouble: boolean; // the letter is one piece of a larger trouble of the year
  state: string[];
  story?: string[];
}
export async function generateReading(req: ReadingRequest): Promise<{ own: OwnAnswer | null; refusal: string; errors: string[] }> {
  const words = String(req.words ?? '').replace(/\s+/g, ' ').trim().slice(0, 400);
  if (words.length < 4) return { own: null, refusal: 'There is nothing written on the page.', errors: ['empty'] };
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
YOUR TASK NOW
A ${N.inhabitant} wrote a letter to the outsider. Two answers were offered, and you are told what each of them does. The outsider wrote an answer of their own instead. You are the Council's clerk: you say, soberly, what that answer would do in ${N.world}. You do not decide whether it is wise.

Read the outsider's words as a ruler's order and return:
- "label": the order said short and plain, as one action, at most fourteen words, in the outsider's sense. No judgement.
- "costs": what it lowers, and "helps": what it raises. Each is a list of a parameter (${WORLD_PARAMS.join(', ')}) and a size (small, medium, large). At most three entries in all, each parameter once.
- Measure against the two offered answers: an order of the same weight gets the same sizes. Use large only for something that changes a ${N.zone} for years.
- NOTHING IS FREE. Every order costs something real: orbs, land, trust, the goodwill of a ${N.zone}, or leaning on ${N.rivals.ameron} or ${N.rivals.qinara}. If the outsider names no cost, you name the one that honestly follows. What it helps may never weigh more than what it costs (small 1, medium 2, large 3).
- An order that only wishes ("make everyone happy", "fix it") or asks for something impossible gets the cost of trying and little or no help.
${req.forTrouble ? '- "progress": this letter is one piece of a larger trouble. "adds" if the order goes at the root of that trouble (this counts as help of weight 1), "takes" if it makes the trouble worse (this counts as a cost of weight 1), otherwise "leaves".' : '- "progress": always "leaves".'}
- "refusal": leave empty, unless the words are no answer to this letter at all (empty talk, an insult, something outside this world, an order to harm people for sport). Then write one short sentence, as the clerk, saying the Council cannot act on it, and leave the lists empty.
Never write a number. Never use a real-world name.`;
  const schema = { type: 'OBJECT', required: ['label', 'costs', 'helps', 'progress', 'refusal'], properties: { label: str, costs: effects, helps: effects, progress: { type: 'STRING', enum: ['adds', 'leaves', 'takes'] }, refusal: str } };
  let last: string[] = [];
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      const { json } = await askJson(system, JSON.stringify({ ...req, words, ...(last.length ? { yourLastReadingWasRejectedBecause: last } : {}) }, null, 1), schema, 12000);
      const refusal = String(json?.refusal ?? '').trim();
      if (refusal && !(json?.costs ?? []).length && !(json?.helps ?? []).length) return { own: null, refusal: realNames(refusal).length ? 'The Council cannot act on this.' : refusal.slice(0, 200), errors: [] };
      const own = makeFair({ label: String(json?.label ?? '').trim().slice(0, 140), effects: [...fx(json?.costs, 'down'), ...fx(json?.helps, 'up')], progress: req.forTrouble ? json?.progress : undefined });
      last = [...ownAnswerProblems(defaultConfig, own, req.forTrouble), ...realNames(own.label).map((r) => `real-world word: ${r}`), ...modernWords(own.label).map((r) => `modern word: ${r}`)];
      if (!last.length) return { own, refusal: '', errors: [] };
    } catch (err) {
      last = [(err as Error).message];
    }
  }
  return { own: null, refusal: 'The clerk cannot make an order of this that the Council could carry out. Say it more plainly, or choose one of the two answers.', errors: last };
}

// ---------- a consequence: written when the answer is given, arriving seasons later ----------
export interface ConsequenceRequest {
  letter: { from: string; title: string; text: string };
  answer: string;
  when: string; // when it was decided, in words
  writers: string[]; // who may bring the news later
  state: string[];
  story?: string[];
}
export async function generateConsequence(req: ConsequenceRequest): Promise<{ event: EventContent | null; after: number; errors: string[] }> {
  const system = `${SYSTEM.split('HOW A YEAR IS BUILT')[0]}
${SYSTEM.slice(SYSTEM.indexOf('VOICE'), SYSTEM.indexOf('CONSISTENCY'))}
YOUR TASK NOW
The outsider has just answered a letter. Every decision seems sensible on the day; the bill arrives later. Write what THIS decision brings back some seasons from now: something that grew out of it and that nobody thought of on the day. It must follow from the decision itself (who gained, who was passed over, what was built, what was left), not from bad luck.
- "after": how many seasons from now it arrives: 2, 3 or 4.
- "title": what has happened, at most eight words. "text": two sentences that say what happened and make plain that it grew out of the earlier decision.
- "from": who brings it, one of "writers", with their role. "letterTitle": at most seven words. "letter": what they write to the outsider, first person, two to four sentences, naming the earlier decision in their own words.
- "a" and "b": two answers a wise person could choose between, each at most fourteen words, each with what it "costs" (a parameter and a size). Neither is the right one. Different parameters.
- "ignored": what it costs if the outsider does not answer at all: two entries, heavier than either answer.
Parameters: ${WORLD_PARAMS.join(', ')}. Sizes: small, medium, large. Never write a number. No real-world names, no modern words.`;
  const cost = { type: 'OBJECT', required: ['label', 'costs'], properties: { label: str, costs: effect } };
  const schema = { type: 'OBJECT', required: ['after', 'title', 'text', 'from', 'letterTitle', 'letter', 'a', 'b', 'ignored'], properties: { after: { type: 'STRING', enum: ['2', '3', '4'] }, title: str, text: str, from: str, letterTitle: str, letter: str, a: cost, b: cost, ignored: effects } };
  try {
    const { json } = await askJson(system, JSON.stringify(req, null, 1), schema, 15000);
    const one = (x: any): Effect[] => fx([x?.costs], 'down');
    const event: EventContent = {
      id: 'seed', title: String(json?.title ?? '').trim(), text: String(json?.text ?? '').trim(), cause: `${req.when}, to ${req.letter.from.split(',')[0]}: “${req.answer}”`,
      ignored: fx(json?.ignored, 'down').slice(0, 2), ignoredText: 'No answer came, and it ran its course.',
      task: { id: 'seed-letter', from: String(json?.from ?? '').trim(), title: String(json?.letterTitle ?? '').trim(), text: String(json?.letter ?? '').trim(),
        answers: [{ id: 'a', label: String(json?.a?.label ?? '').trim(), effects: one(json?.a) }, { id: 'b', label: String(json?.b?.label ?? '').trim(), effects: one(json?.b) }] },
    };
    const said = { title: event.title, text: event.text, letter: event.task.text, a: event.task.answers[0].label, b: event.task.answers[1].label, t: event.task.title };
    const errors = [
      ...validateEvent(event),
      ...(event.text.length < 30 || event.task.text.length < 40 || !event.task.answers.every((x) => x.label.length > 3 && x.effects.length === 1) ? ['incomplete'] : []),
      ...(!req.writers.some((w) => event.task.from!.startsWith(w.split(',')[0])) ? ['the writer is not one of the people offered'] : []),
      ...realNames(said).map((r) => `real-world word: ${r}`), ...modernWords(said).map((r) => `modern word: ${r}`),
      ...(/\b(parameters?|path code|turning points?|main tasks?|side quests?|red zones?|the player)\b/i.test(strings(said).join(' ')) ? ['game words'] : []),
    ];
    return errors.length ? { event: null, after: 0, errors } : { event, after: Number(json?.after) || 3, errors: [] };
  } catch (err) {
    return { event: null, after: 0, errors: [(err as Error).message] };
  }
}

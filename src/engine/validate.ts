// Checks content before the engine accepts it. Content picks labels; it never sets a number.
import { SIZES, WORLD_PARAMS } from './types.ts';
import type { YearContent } from './types.ts';

const isStr = (v: unknown): v is string => typeof v === 'string' && v.length > 0;

function findNumbers(v: unknown, path: string, out: string[]): void {
  if (typeof v === 'number') out.push(`${path}: content may not contain a number`);
  else if (Array.isArray(v)) v.forEach((x, i) => findNumbers(x, `${path}[${i}]`, out));
  else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) findNumbers(x, `${path}.${k}`, out);
}

function effects(v: unknown, path: string, out: string[]): void {
  if (!Array.isArray(v)) return void out.push(`${path}: effects must be a list`);
  v.forEach((e, i) => {
    const p = `${path}[${i}]`;
    if (!e || typeof e !== 'object') return void out.push(`${p}: not an effect`);
    if (!(WORLD_PARAMS as readonly string[]).includes(e.param)) out.push(`${p}: unknown or forbidden parameter "${e.param}"`);
    if (e.dir !== 'up' && e.dir !== 'down') out.push(`${p}: dir must be up or down`);
    if (!(SIZES as readonly string[]).includes(e.size)) out.push(`${p}: size must be small, medium or large`);
  });
}

function task(t: any, path: string, out: string[], ids: Set<string>): void {
  if (!t || typeof t !== 'object') return void out.push(`${path}: not a task`);
  if (!isStr(t.id)) out.push(`${path}: missing id`);
  else if (ids.has(t.id)) out.push(`${path}: duplicate id "${t.id}"`);
  else ids.add(t.id);
  if (!isStr(t.title)) out.push(`${path}: missing title`);
  if (!Array.isArray(t.answers) || t.answers.length !== 2) return void out.push(`${path}: needs exactly two answers`);
  t.answers.forEach((a: any, i: number) => {
    const p = `${path}.answers[${i}]`;
    if (a?.id !== (i === 0 ? 'a' : 'b')) out.push(`${p}: id must be "${i === 0 ? 'a' : 'b'}"`);
    if (!isStr(a?.label)) out.push(`${p}: missing label`);
    effects(a?.effects, `${p}.effects`, out);
    if (a?.progress !== undefined && !['adds', 'leaves', 'takes'].includes(a.progress)) out.push(`${p}: progress must be adds, leaves or takes`);
  });
}

function ambition(a: any, path: string, out: string[], ids: Set<string>): void {
  if (!a || typeof a !== 'object') return void out.push(`${path}: not an ambition task`);
  if (!isStr(a.id)) out.push(`${path}: missing id`);
  else if (ids.has(a.id)) out.push(`${path}: duplicate id "${a.id}"`);
  else ids.add(a.id);
  if (!isStr(a.person)) out.push(`${path}: missing person`);
  effects(a.successEffects, `${path}.successEffects`, out);
  if (!(WORLD_PARAMS as readonly string[]).includes(a.recklessDamage)) out.push(`${path}: recklessDamage must be a world parameter`);
}

/** One event, checked the way the events of a year are. Used for consequences that are written while the game is played. */
export function validateEvent(e: any, p = 'event', ids = new Set<string>()): string[] {
  const out: string[] = [];
  if (!e || typeof e !== 'object') return [`${p}: not an event`];
  findNumbers(e, p, out);
  if (!isStr(e.id)) out.push(`${p}: missing id`);
  if (!isStr(e.title) || !isStr(e.text)) out.push(`${p}: missing title or text`);
  if (e.weak !== undefined && !(WORLD_PARAMS as readonly string[]).includes(e.weak)) out.push(`${p}: weak must be a world parameter`);
  effects(e.ignored, `${p}.ignored`, out);
  task(e.task, `${p}.task`, out, ids);
  return out;
}
export function validateYear(c: YearContent): string[] {
  const out: string[] = [];
  const ids = new Set<string>();
  if (!c || typeof c !== 'object') return ['content is not an object'];
  const { year, ...rest } = c as any;
  if (!Number.isInteger(year) || year < 1 || year > 4) out.push('year must be 1 to 4');
  findNumbers(rest, 'content', out);

  if (!Array.isArray(c.mainTasks) || c.mainTasks.length !== 2) out.push('a year holds exactly two main tasks');
  else
    c.mainTasks.forEach((m, i) => {
      const p = `mainTasks[${i}]`;
      if (!isStr(m?.id)) out.push(`${p}: missing id`);
      if (!Array.isArray(m?.terrazones)) out.push(`${p}: missing terrazones`);
      if (!Array.isArray(m?.symptoms) || m.symptoms.length < 3) out.push(`${p}: a main task needs three or more symptoms`);
      else
        m.symptoms.forEach((s, j) => {
          task(s, `${p}.symptoms[${j}]`, out, ids);
          s?.answers?.forEach?.((a: any, k: number) => {
            if (a?.progress === undefined) out.push(`${p}.symptoms[${j}].answers[${k}]: a symptom answer must say what it does to progress`);
          });
        });
    });

  if (!Array.isArray(c.sideQuests)) out.push('sideQuests must be a list');
  else
    c.sideQuests.forEach((q, i) => {
      const p = `sideQuests[${i}]`;
      if (!isStr(q?.id)) out.push(`${p}: missing id`);
      if (!Array.isArray(q?.tasks) || q.tasks.length < 1 || q.tasks.length > 2) out.push(`${p}: a side quest has one or two tasks`);
      else q.tasks.forEach((t, j) => task(t, `${p}.tasks[${j}]`, out, ids));
    });

  if (!Array.isArray(c.ambitions) || c.ambitions.length < 1) out.push('a year needs at least one ambitious Feurian');
  else c.ambitions.forEach((a, i) => ambition(a, `ambitions[${i}]`, out, ids));
  if (c.highRisk) ambition(c.highRisk, 'highRisk', out, ids);
  else if (year > 1) out.push('years 2 to 4 need a high-risk ambition task');

  const tp = c.turningPoint as any;
  if (!tp || typeof tp !== 'object') out.push('missing turning point');
  else {
    if (!isStr(tp.id)) out.push('turningPoint: missing id');
    effects(tp.bold?.effects, 'turningPoint.bold.effects', out);
    if (!Array.isArray(tp.safe) || tp.safe.length !== 2) out.push('turningPoint: the safe option has exactly two variants');
    else
      tp.safe.forEach((s: any, i: number) => {
        if (s?.id !== `s${i + 1}`) out.push(`turningPoint.safe[${i}]: id must be "s${i + 1}"`);
        effects(s?.effects, `turningPoint.safe[${i}].effects`, out);
      });
  }

  for (const p of WORLD_PARAMS)
    for (const side of ['low', 'high'] as const) {
      const cr = c.crises?.[`${p}:${side}`];
      if (!cr) { out.push(`crises: missing ${p}:${side}`); continue; }
      if (!Array.isArray(cr.tasks) || cr.tasks.length < 1) out.push(`crises.${p}:${side}: needs at least one task`);
      else cr.tasks.forEach((t, j) => task(t, `crises.${p}:${side}.tasks[${j}]`, out, ids));
    }
  if (c.events !== undefined) {
    if (!Array.isArray(c.events)) out.push('events must be a list');
    else
      c.events.forEach((e, i) => {
        const p = `events[${i}]`;
        if (!isStr(e?.id)) out.push(`${p}: missing id`);
        if (!isStr(e?.title) || !isStr(e?.text)) out.push(`${p}: missing title or text`);
        if (e?.weak !== undefined && !(WORLD_PARAMS as readonly string[]).includes(e.weak)) out.push(`${p}: weak must be a world parameter`);
        effects(e?.ignored, `${p}.ignored`, out);
        task(e?.task, `${p}.task`, out, ids);
      });
  }
  return out;
}

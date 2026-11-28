// The Weekly Orb's writer: Gemini turns the facts of an edition into a headline and a short article.
// It gets facts only, and its text is checked before use. If Gemini is missing, slow, wrong or off-world,
// the template text from the data file is used instead. Server side only: the key must never reach a browser.

import { ARTICLE_WORDS, HEADLINE_WORDS } from '../game/engine.ts';
import type { Content, Edition } from '../game/engine.ts';
import { templateLead } from './paper.ts';
import type { LeadText } from './paper.ts';

export interface WriterOptions {
  apiKey?: string;
  model?: string;
  timeoutMs?: number;          // "slow" = no answer within this time
  fetch?: typeof fetch;        // injectable for tests
}

// Tested live: answers in under a second. The larger flash models took 7-17 s, past the time limit.
export const DEFAULT_MODEL = 'gemini-flash-lite-latest';
const DEFAULT_TIMEOUT = 6000;

// Real-world words that must never appear in Feuria's paper.
const REAL_WORLD = /\b(europe(an)?|eu|america(n)?|usa|united states|china|chinese|russia(n)?|germany|german|france|french|netherlands|dutch|britain|british|england|english|italy|italian|spain|spanish|india(n)?|japan(ese)?|asia(n)?|africa(n)?|brussels|berlin|paris|london|rome|amsterdam|moscow|tokyo|washington|beijing|new york|silicon valley|ai|a\.i\.|artificial intelligence|chatgpt|openai|google|gemini|anthropic|claude|microsoft|nvidia|meta|amazon|apple|tesla|internet|euro(s)?|dollar(s)?|yuan)\b/i;

/** The first real-world name in a text, or null. In-world text must never contain one. */
export const realWorldName = (text: string): string | null => text.match(REAL_WORLD)?.[0] ?? null;

/**
 * The names the writer is allowed to use: every word the data file writes with a capital in the middle of a
 * sentence (Hartmark, Drake Stables, Council), plus the people and places in writer, from, who and empire fields.
 * Words that are only capitalised because they open a sentence or a label (The, Buy, Take) are not names.
 */
export function feurianNames(content: Content): Set<string> {
  const names = new Set<string>();
  const walk = (value: unknown, key = '') => {
    if (typeof value === 'string') {
      const whole = ['writer', 'from', 'who', 'empire'].includes(key);
      for (const m of value.matchAll(/\b[A-Z][a-z]+\b/g)) {
        const before = value.slice(0, m.index).trimEnd();
        if (whole || (before !== '' && !/[.!?:"“(]$/.test(before))) names.add(m[0]);
      }
    } else if (Array.isArray(value)) value.forEach((v) => walk(v, key));
    else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) walk(v, k);
  };
  walk(content);
  return names;
}

const words = (t: string) => t.trim().split(/\s+/).filter(Boolean).length;

/** A Headline In Title Case becomes sentence case; names from the data file keep their capital. */
export function sentenceCase(headline: string, names: Set<string>): string {
  return headline.trim().split(/\s+/).map((w, i) => {
    const core = w.replace(/[^A-Za-z]/g, '').replace(/s$/, '');
    const bare = w.replace(/[^A-Za-z]/g, '');
    if (i === 0 || !/^[A-Z][a-z]/.test(w) || names.has(bare) || names.has(core) || names.has(w.split(/['’]/)[0])) return w;
    return w.charAt(0).toLowerCase() + w.slice(1);
  }).join(' ');
}

/** Returns why a text cannot be printed, or null if it can. */
export function rejectLead(text: { headline?: unknown; article?: unknown }, names: Set<string>): string | null {
  const { headline, article } = text;
  if (typeof headline !== 'string' || typeof article !== 'string' || !headline.trim() || !article.trim()) return 'missing headline or article';
  if (words(headline) > HEADLINE_WORDS) return `headline has ${words(headline)} words`;
  if (words(article) > ARTICLE_WORDS) return `article has ${words(article)} words`;
  const all = `${headline}. ${article}`;
  const real = all.match(REAL_WORLD);
  if (real) return `real-world name: ${real[0]}`;
  // A capitalised word in the middle of a sentence is a name. It must be a name the data file knows.
  // (A name that opens a sentence cannot be told apart from an ordinary word; the list above catches the usual ones.)
  for (const m of all.matchAll(/(?<![.!?:"“]\s)(?<!^)\b([A-Z][a-z]+)\b/g)) {
    if (!names.has(m[1])) return `unknown name: ${m[1]}`;
  }
  return null;
}

function prompt(e: Edition, content: Content) {
  const facts = {
    week: e.week, finalEdition: e.final,
    lead: { kind: e.lead.kind, outcome: e.lead.outcome, subject: e.lead.subject, choice: e.lead.option, choiceMadeInWeek: e.lead.madeWeek, meterChanges: e.lead.delta },
    metersThatMoved: e.exchange.map((x) => ({ meter: x.param, change: x.change })),
    mood: e.seers.zone,
    // what happened, in the paper's own template wording: the source for the story, not text to copy
    background: e.lead.template,
  };
  const system = [
    `You write for "${content.paper?.name ?? 'the paper'}", the weekly newspaper of Feuria, a fantasy land of terrazones that run on orbs.`,
    'Feuria lies between two empires, Ameron and Qinara. Inovta is a new kind of magic; ambio is ambition; Hollows are constructs that do work.',
    'Write the lead story from the facts you are given, and nothing else: do not invent events, numbers, people or places.',
    'The "background" field tells you what happened. Tell the same story in your own fresh words: a different headline and different sentences, not a copy.',
    'Write the headline in sentence case: capitals only for the first word and for names.',
    'Use only names that appear in the facts. Never use a real-world name: no real countries, cities, companies, people, currencies or technologies.',
    `Return JSON with "headline" (at most ${HEADLINE_WORDS} words, no full stop) and "article" (at most ${ARTICLE_WORDS} words, plain newspaper prose).`,
  ].join(' ');
  return { system, facts };
}

/** Headline and article for an edition's lead story. Never throws: any problem falls back to the template. */
export async function writeLead(e: Edition, content: Content, opts: WriterOptions = {}): Promise<LeadText> {
  const fallback = (reason: string): LeadText => ({ ...templateLead(e), reason });
  if (!opts.apiKey) return fallback('no Gemini key');
  const doFetch = opts.fetch ?? fetch;
  const { system, facts } = prompt(e, content);
  try {
    const res = await doFetch(`https://generativelanguage.googleapis.com/v1beta/models/${opts.model ?? DEFAULT_MODEL}:generateContent`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-goog-api-key': opts.apiKey },
      signal: AbortSignal.timeout(opts.timeoutMs ?? DEFAULT_TIMEOUT),
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: system }] },
        contents: [{ role: 'user', parts: [{ text: JSON.stringify(facts) }] }],
        generationConfig: {
          temperature: 0.8,
          responseMimeType: 'application/json',
          responseSchema: { type: 'OBJECT', properties: { headline: { type: 'STRING' }, article: { type: 'STRING' } }, required: ['headline', 'article'] },
        },
      }),
    });
    if (!res.ok) return fallback(`Gemini answered HTTP ${res.status}`);
    const body = await res.json() as { candidates?: { content?: { parts?: { text?: string }[] } }[] };
    const raw = body.candidates?.[0]?.content?.parts?.map((p) => p.text ?? '').join('') ?? '';
    let text: { headline?: unknown; article?: unknown };
    try { text = JSON.parse(raw); } catch { return fallback('Gemini did not return JSON'); }
    const names = feurianNames(content);
    if (typeof text.headline === 'string') text.headline = sentenceCase(text.headline, names);
    const why = rejectLead(text, names);
    if (why) return fallback(`Gemini text rejected: ${why}`);
    return { headline: (text.headline as string).trim().replace(/\.$/, ''), article: (text.article as string).trim(), source: 'gemini' };
  } catch (err) {
    const name = (err as Error)?.name;
    return fallback(name === 'TimeoutError' || name === 'AbortError' ? 'Gemini was too slow' : 'Gemini could not be reached');
  }
}

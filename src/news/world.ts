// The "In our world" card on the back of an Inovta Desk article.
//
// Where real-world facts may come from, and nowhere else:
//   1. a Tavily search result from a trusted news source that mentions the topic's key words, or
//   2. the checked fallback card in the content file (desk.ts).
// Gemini may shorten a Tavily result to 40 words, but only from the text of that result: every number and every
// name in its summary must appear in the result, or the summary is dropped and the result's own words are used.
// Server side only: the keys must never reach a browser.

import { WORLD_WORDS, clipWords } from '../game/engine.ts';
import type { DeskTopic } from '../game/engine.ts';

export interface WorldNews { summary: string; source: string; url: string; date?: string; via: 'tavily' | 'fallback' }
export interface WorldCard {
  topic: string;
  mapping: string;
  status: 'now' | 'scenario';
  label: string;            // "Now", "Scenario" or "Scenario: a proposal"
  scenario?: string;
  news?: WorldNews;
  reason?: string;          // why the fallback card is shown
}

export interface WorldOptions {
  tavilyKey?: string;
  geminiKey?: string;
  geminiModel?: string;
  sources: Record<string, string>;   // trusted domains and their names
  timeoutMs?: number;
  fetch?: typeof fetch;              // injectable for tests
}

interface TavilyResult { title?: string; url?: string; content?: string; score?: number; published_date?: string }

const words = (t: string) => t.trim().split(/\s+/).filter(Boolean).length;

export function sourceOf(url: string, sources: Record<string, string>): string | null {
  let host: string;
  try { host = new URL(url).hostname.toLowerCase().replace(/^www\./, ''); } catch { return null; }
  if (!/^https:/.test(url)) return null;
  for (const [domain, name] of Object.entries(sources)) if (host === domain || host.endsWith('.' + domain)) return name;
  return null;
}

/** Does the result talk about the topic? Every group needs one of its words in the title or text. */
export function isRelevant(r: TavilyResult, mustMention: string[][] = []): boolean {
  const text = `${r.title ?? ''} ${r.content ?? ''}`;
  if ((r.content ?? '').trim().length < 60) return false;
  return mustMention.every((group) => group.some((w) => new RegExp(/^[A-Z]{2,}$/.test(w) ? `\\b${w}\\b` : w, /^[A-Z]{2,}$/.test(w) ? '' : 'i').test(text)));
}

/** Why a summary is not grounded in its source text, or null if it is. */
export function ungrounded(summary: string, source: string): string | null {
  if (!summary.trim()) return 'empty';
  if (words(summary) > WORLD_WORDS) return `${words(summary)} words`;
  const hay = source.toLowerCase().replace(/[,\s]+/g, ' ');
  for (const n of summary.match(/\d[\d.,]*\d|\d/g) ?? []) if (!hay.includes(n.toLowerCase())) return `number not in the source: ${n}`;
  for (const m of summary.matchAll(/(?<![.!?:"“]\s)(?<!^)\b([A-Z][A-Za-z]{2,})\b/g)) if (!hay.includes(m[1].toLowerCase())) return `name not in the source: ${m[1]}`;
  return null;
}

/** The result's own words, cut to the limit: the first sentences that fit. */
export function extract(content: string): string {
  const clean = content.replace(/\s+/g, ' ').trim();
  const sentences = clean.split(/(?<=[.!?])\s+(?=[A-Z"“])/); // a full stop inside a number (7.2) does not end a sentence
  let out = '';
  for (const sentence of sentences) {
    const next = (out + ' ' + sentence.trim()).trim();
    if (words(next) > WORLD_WORDS) break;
    out = next;
  }
  return out || clipWords(clean, WORLD_WORDS);
}

async function summarise(r: TavilyResult, o: WorldOptions): Promise<string> {
  const text = `${r.title ?? ''}. ${r.content ?? ''}`;
  if (!o.geminiKey) return extract(r.content ?? '');
  try {
    const res = await (o.fetch ?? fetch)(`https://generativelanguage.googleapis.com/v1beta/models/${o.geminiModel ?? 'gemini-flash-lite-latest'}:generateContent`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'x-goog-api-key': o.geminiKey },
      signal: AbortSignal.timeout(o.timeoutMs ?? 6000),
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: `Summarise the news text you are given in at most ${WORLD_WORDS} words, in plain English. Use only facts that are in the text. Do not add background, dates, numbers, names or opinions that are not in the text. Return only the summary.` }] },
        contents: [{ role: 'user', parts: [{ text }] }],
        generationConfig: { temperature: 0.2 },
      }),
    });
    if (!res.ok) return extract(r.content ?? '');
    const body = await res.json() as { candidates?: { content?: { parts?: { text?: string }[] } }[] };
    const summary = (body.candidates?.[0]?.content?.parts?.map((p) => p.text ?? '').join('') ?? '').replace(/\s+/g, ' ').trim();
    return ungrounded(summary, text) ? extract(r.content ?? '') : summary;
  } catch {
    return extract(r.content ?? '');
  }
}

const label = (t: DeskTopic) => (t.world.status === 'now' ? 'Now' : t.world.proposal ? 'Scenario: a proposal' : 'Scenario');

/** The card for a topic. Never throws: any problem with the search shows the checked fallback card. */
export async function worldCard(topic: DeskTopic, o: WorldOptions): Promise<WorldCard> {
  const w = topic.world;
  const card: WorldCard = { topic: topic.id, mapping: w.mapping, status: w.status, label: label(topic) };
  if (w.status !== 'now') return { ...card, scenario: w.scenario };
  const fallback = (reason: string): WorldCard => ({ ...card, news: w.fallback ? { ...w.fallback, via: 'fallback' } : undefined, reason });
  if (!o.tavilyKey) return fallback('no Tavily key');
  try {
    const res = await (o.fetch ?? fetch)('https://api.tavily.com/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${o.tavilyKey}` },
      signal: AbortSignal.timeout(o.timeoutMs ?? 8000),
      body: JSON.stringify({ query: w.query, topic: 'news', time_range: 'month', max_results: 8, search_depth: 'basic', include_domains: Object.keys(o.sources).slice(0, 20) }),
    });
    if (!res.ok) return fallback(`Tavily answered HTTP ${res.status}`);
    const body = await res.json() as { results?: TavilyResult[] };
    const good = (body.results ?? [])
      .filter((r) => r.url && sourceOf(r.url, o.sources) && isRelevant(r, w.mustMention))
      .sort((a, b) => (b.score ?? 0) - (a.score ?? 0));
    if (!good.length) return fallback((body.results ?? []).length ? 'Tavily found nothing relevant from a trusted source' : 'Tavily returned nothing');
    const pick = good[0];
    const summary = await summarise(pick, o);
    if (!summary) return fallback('the Tavily result had no usable text');
    const date = pick.published_date ? new Date(pick.published_date) : null;
    return { ...card, news: {
      summary, source: sourceOf(pick.url!, o.sources)!, url: pick.url!, via: 'tavily',
      date: date && !isNaN(+date) ? date.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : undefined,
    } };
  } catch (err) {
    const name = (err as Error)?.name;
    return fallback(name === 'TimeoutError' || name === 'AbortError' ? 'Tavily was too slow' : 'Tavily could not be reached');
  }
}

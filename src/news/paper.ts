// The Weekly Orb: helpers that turn an edition (facts from the engine) into things to show.
// Pure functions, no dependencies, usable in Node and in the browser.

import { PARAM_LABEL } from '../game/engine.ts';
import type { Content, DecoderLine, DeskTopic, Edition, NewsDef } from '../game/engine.ts';
import type { WorldCard } from './world.ts';

export interface LeadText { headline: string; article: string; source: 'gemini' | 'template'; reason?: string }

export const templateLead = (e: Edition): LeadText => ({ ...e.lead.template, source: 'template' });

/** Every story in the data file. */
export function allNews(content: Content): NewsDef[] {
  const out: (NewsDef | undefined)[] = [];
  for (const e of content.events) for (const o of e.options) out.push(o.news);
  for (const t of content.tasks) out.push(t.happens.news, t.passes.news);
  for (const t of content.turningPoints) out.push(t.pursued.news, t.missed.news);
  for (const e of content.endings) out.push(e.news);
  if (content.paper) out.push(content.paper.opening, content.paper.quiet, content.paper.boldWon, content.paper.boldFailed);
  return out.filter((n): n is NewsDef => !!n);
}

/** Every lead image the game can ask F13 for: one thing per drawing. */
export function imagePrompts(content: Content): string[] {
  return [...new Set(allNews(content).map((n) => n.image))];
}

/** The ticker text for one meter: "Orbs ▼4", "Inovta ▲6". */
export const tick = (x: Edition['exchange'][number]) => `${PARAM_LABEL[x.param]} ${x.change > 0 ? '▲' : '▼'}${Math.abs(x.change)}`;

export const weeksLeft = (n: number) => (n === 0 ? 'decided this week' : n === 1 ? '1 week left' : `${n} weeks left`);

const wrap = (text: string, width: number, indent = '  ') => {
  const lines: string[] = [''];
  for (const word of text.split(/\s+/)) {
    const last = lines[lines.length - 1];
    if (last && (last + ' ' + word).length > width) lines.push(word); else lines[lines.length - 1] = last ? last + ' ' + word : word;
  }
  return lines.map((l) => indent + l).join('\n');
};

/** The Inovta Desk article and its "In our world" card as plain text. */
export function deskText(topic: DeskTopic, card: WorldCard | undefined, width = 76): string {
  const out = ['', '  ── The Inovta Desk ──', '  ' + topic.title.toUpperCase(), '', wrap(topic.article, width - 2)];
  if (card) {
    out.push('', `  ┌─ In our world · ${card.label} ─`, wrap(card.mapping, width - 4, '  │ '));
    if (card.scenario) out.push(wrap(card.scenario, width - 4, '  │ '));
    if (card.news) {
      out.push('  │', wrap(card.news.summary, width - 4, '  │ '), `  │ Source: ${card.news.source}${card.news.date ? ', ' + card.news.date : ''}`, `  │ ${card.news.url}`);
      if (card.news.via === 'fallback') out.push(`  │ (stored card${card.reason ? ': ' + card.reason : ''})`);
    }
    out.push(`  └─ Decoder: ${topic.decoder.term} = ${topic.decoder.meaning}`);
  }
  return out.join('\n');
}

/** The Feuria decoder as plain text. Lines not yet revealed stay locked. */
export function decoderText(lines: DecoderLine[], title = 'Feuria decoder'): string {
  return ['', `  ── ${title} ──`, ...lines.map((l) => l.revealed
    ? `  ${l.unlocked ? '✓' : '·'} ${l.term} = ${l.meaning}`
    : `  ? locked (the Inovta Desk of week ${l.week})`)].join('\n');
}

/** The edition as plain text, for the terminal. */
export function editionText(e: Edition, content: Content, lead: LeadText = templateLead(e), width = 76): string {
  const name = content.paper?.name ?? 'The Paper';
  const endingTitle = (id: string) => content.endings.find((x) => x.id === id)?.title ?? id;
  const rule = '═'.repeat(width);
  const out: string[] = [];
  const section = (title: string) => out.push('', `  ── ${title} ──`);
  const banner = `${name.toUpperCase()}`;
  const issue = e.final ? `Final edition · after week ${content.rules.weeks}` : `No. ${e.number} · Week ${e.week} of ${content.rules.weeks}`;
  out.push(rule, '  ' + banner.padEnd(width - 2 - issue.length) + issue, content.paper?.motto ? '  ' + content.paper.motto : '', rule);
  out.push('', '  ' + lead.headline.toUpperCase(), `  [Image: ${e.lead.image}]`, '', wrap(lead.article, width - 2));
  for (const a of e.alsoHappened) out.push(`  Also: ${a.subject}${a.option ? ' (' + a.option + ')' : ''}: ${a.outcome}.`);

  section('News from beyond the borders');
  out.push(wrap(e.beyond.template, width - 2));

  if (e.council.length) {
    section('Council notes');
    for (const c of e.council) {
      const needs = c.needs.map((n) => `${PARAM_LABEL[n.param]} ${n.min} (now ${n.now} ${n.met ? '✓' : '✗'})`).join(', ');
      out.push(wrap(`${c.title}, ${weeksLeft(c.weeksLeft)} (week ${c.week}): needs ${needs}`, width - 2));
    }
  }
  if (e.letters.length) {
    section('Letters from Feurians');
    for (const l of e.letters) {
      out.push(wrap(`"${l.body}"`, width - 4, '    '), `      — ${l.writer}${l.weeksOpen ? ` (unanswered for ${l.weeksOpen} week${l.weeksOpen > 1 ? 's' : ''})` : ''}`, '');
    }
    out.pop();
  }
  section('The Exchange');
  out.push('  ' + (e.exchange.length ? e.exchange.map(tick).join('   ') : 'No movement.'));

  section('The seers say');
  out.push(`  Feuria's Future stands at ${e.seers.future}: ${e.seers.zone}. Flourish ${e.seers.flourish} · Self-reliance ${e.seers.selfReliance} · Harmony ${e.seers.harmony}`);
  if (!e.final) out.push(`  They foresee: ${endingTitle(e.seers.forecast)} (Future ${e.seers.forecastFuture}, ${e.seers.forecastZone}).`);
  out.push(rule);
  return out.filter((l, i) => !(l === '' && out[i - 1] === '')).join('\n');
}

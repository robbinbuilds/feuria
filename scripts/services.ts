// Server-side access to the outside services: F13's Espresso (lead images) and the keys in .env.
// Keys are read from the environment or .env and are never printed, logged or sent to the browser.

import { existsSync, readFileSync } from 'node:fs';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
export const ART_DIR = join(ROOT, 'art-cache');   // drawings are kept, so the game works without the key later

export function secret(name: string): string {
  if (process.env[name]) return process.env[name]!.trim();
  const file = join(ROOT, '.env');
  if (!existsSync(file)) return '';
  for (const line of readFileSync(file, 'utf8').split(/\r?\n/)) {
    const m = line.match(new RegExp(`^\\s*(?:export\\s+)?${name}\\s*=\\s*(.*)\\s*$`));
    if (m) return m[1].replace(/^["']|["']$/g, '').trim();
  }
  return '';
}

const ESPRESSO = 'https://ls-espresso-openai-yezmxbhcwq-ew.a.run.app/v1/chat/completions';
const MAX_IN_FLIGHT = 2;
const MIN_GAP_MS = 600;
const TIMEOUT_MS = 300_000;

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
let inFlight = 0;
let nextStart = 0;
const waiting: (() => void)[] = [];

// At most 2 requests in flight, at least 600 ms between request starts.
async function slot<T>(work: () => Promise<T>): Promise<T> {
  if (inFlight >= MAX_IN_FLIGHT) await new Promise<void>((r) => waiting.push(r));
  inFlight++;
  try {
    const at = Math.max(Date.now(), nextStart);
    nextStart = at + MIN_GAP_MS;
    if (at > Date.now()) await sleep(at - Date.now());
    return await work();
  } finally {
    inFlight--;
    waiting.shift()?.();
  }
}

export const artFile = (prompt: string) =>
  join(ART_DIR, `${prompt.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 48)}-${createHash('sha1').update(prompt).digest('hex').slice(0, 8)}.svg`);

async function draw(prompt: string, key: string): Promise<string> {
  // One resend on 429 (after Retry-After) or 502/504, as F13's docs say. Nothing else is retried.
  for (let attempt = 1; ; attempt++) {
    const res = await slot(() => fetch(ESPRESSO, {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: 'espresso', messages: [{ role: 'user', content: prompt }] }),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    }));
    if (res.ok) {
      const json = await res.json() as { choices?: { message?: { content?: string } }[] };
      const svg = (json.choices?.[0]?.message?.content ?? '').match(/<svg[\s\S]*<\/svg>/i)?.[0];
      if (!svg) throw new Error('Espresso returned no SVG');
      return svg;
    }
    await res.arrayBuffer();
    if (attempt === 2 || ![429, 502, 504].includes(res.status)) throw new Error(`Espresso answered HTTP ${res.status}`);
    const retryAfter = Number(res.headers.get('retry-after'));
    await sleep(res.status === 429 ? Math.min((retryAfter > 0 ? retryAfter : 2) * 1000, 60_000) : 1000);
  }
}

const pending = new Map<string, Promise<string>>();

/** The original (coloured) drawing for a prompt: from the cache, or drawn by Espresso once and then kept. */
export async function getArt(prompt: string): Promise<{ svg: string; cached: boolean }> {
  const file = artFile(prompt);
  if (existsSync(file)) return { svg: await readFile(file, 'utf8'), cached: true };
  const key = secret('ESPRESSO_API_KEY');
  if (!key) throw new Error('not in the cache, and no ESPRESSO_API_KEY to draw it');
  let job = pending.get(prompt);
  if (!job) {
    job = draw(prompt, key).then(async (svg) => { await mkdir(ART_DIR, { recursive: true }); await writeFile(file, svg); return svg; });
    pending.set(prompt, job);
    job.finally(() => pending.delete(prompt)).catch(() => {});
  }
  return { svg: await job, cached: false };
}

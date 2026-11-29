// The one place that talks to F13's Espresso, which draws one object as flat vector shapes.
// The key is read from the environment and is never printed or logged. Drawings are kept in art-cache/ by prompt,
// so the same prompt is never drawn twice and the game still has them when the key has run out.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const URL_ = 'https://ls-espresso-openai-yezmxbhcwq-ew.a.run.app/v1/chat/completions';
const DIR = join(import.meta.dirname, '../../art-cache');
const MAX_IN_FLIGHT = 1; // one at a time: Teo's tests found that parallel requests fail
const MIN_GAP_MS = 1000; // and that about one request a second is the limit

export function hasEspressoKey(): boolean {
  return !!process.env.ESPRESSO_API_KEY;
}
const fileOf = (prompt: string) =>
  join(DIR, `${prompt.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 48)}-${createHash('sha1').update(prompt).digest('hex').slice(0, 8)}.svg`);

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
let inFlight = 0, nextStart = 0;
const waiting: (() => void)[] = [];
async function slot<T>(work: () => Promise<T>): Promise<T> {
  if (inFlight >= MAX_IN_FLIGHT) await new Promise<void>((r) => waiting.push(r));
  inFlight++;
  try {
    const at = Math.max(Date.now(), nextStart);
    nextStart = at + MIN_GAP_MS;
    if (at > Date.now()) await sleep(at - Date.now());
    return await work();
  } finally { inFlight--; waiting.shift()?.(); }
}

async function ask(prompt: string, key: string, timeoutMs: number): Promise<string> {
  for (let attempt = 1; ; attempt++) {
    const res = await slot(() => fetch(URL_, {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: 'espresso', messages: [{ role: 'user', content: prompt }] }),
      signal: AbortSignal.timeout(timeoutMs),
    }));
    if (res.ok) {
      const json = (await res.json()) as { choices?: { message?: { content?: string } }[] };
      const svg = (json.choices?.[0]?.message?.content ?? '').match(/<svg[\s\S]*<\/svg>/i)?.[0];
      if (!svg) throw new Error('Espresso returned no drawing');
      return svg;
    }
    await res.arrayBuffer();
    // resends on "too many requests" or a gateway error; nothing else is retried
    const limit = res.status === 429 ? 5 : 3; // "too many requests" is waited out up to five times, a gateway error twice
    if (attempt >= limit || ![429, 500, 502, 503, 504].includes(res.status)) throw new Error(`Espresso answered HTTP ${res.status}`);
    const after = Number(res.headers.get('retry-after'));
    await sleep(res.status === 429 ? Math.min((after > 0 ? after : 2) * 1000, 30_000) : 1500 * attempt);
  }
}

const pending = new Map<string, Promise<string>>();
/** The drawing for a prompt: from the cache, or drawn once and then kept. */
export async function drawObject(prompt: string, timeoutMs = 120_000): Promise<{ svg: string; cached: boolean; ms: number }> {
  const started = Date.now();
  const file = fileOf(prompt);
  if (existsSync(file)) return { svg: readFileSync(file, 'utf8'), cached: true, ms: 0 };
  const key = process.env.ESPRESSO_API_KEY;
  if (!key) throw new Error('ESPRESSO_API_KEY is not set');
  let job = pending.get(prompt);
  if (!job) {
    job = ask(prompt, key, timeoutMs).then((svg) => { mkdirSync(DIR, { recursive: true }); writeFileSync(file, svg); return svg; });
    pending.set(prompt, job);
    job.finally(() => pending.delete(prompt)).catch(() => {});
  }
  return { svg: await job, cached: false, ms: Date.now() - started };
}

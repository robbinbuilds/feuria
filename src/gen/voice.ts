// The one place that talks to Gradium, which turns text into a spoken voice.
// Used for two things only, to keep the cost down: the briefing at the start, and the headline of each newspaper.
// The key is read from the environment and never printed. Every recording is kept in voice-cache/ by its text,
// so the same words are paid for once (Gradium counts one credit per character).
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const URL_ = 'https://api.gradium.ai/api/speech/tts';
const DIR = join(import.meta.dirname, '../../voice-cache');
// One narrator for the whole game: the voice Robbin chose. Another can be tried with GRADIUM_VOICE in the environment.
const VOICE = process.env.GRADIUM_VOICE ?? 'WZnkNRg670mFcD18';
const LIMIT = { briefing: 2600, headline: 180 } as const;
export type VoiceKind = keyof typeof LIMIT;

// How the narrator is told to say things. What is shown on screen never changes: only what is sent to be spoken.
//  - Names the voice gets wrong are spelled the way they sound. "Feuria" is sent as "Furrya", the spelling Robbin found the voice says right.
//  - A pause where a storyteller would take one: between paragraphs, after a turn in the story, before the last question.
const SAY: [RegExp, string][] = [[/\bFeurians\b/g, 'Furryans'], [/\bFeurian\b/g, 'Furryan'], [/\bFeuria\b/g, 'Furrya'], [/\bterrazones\b/g, 'terra-zones'], [/\bterrazone\b/g, 'terra-zone']];
const pause = (s: number) => ` <break time="${s.toFixed(1)}s" /> `;
const SCRIPT = 'v4'; // raise this when the way of telling changes, so old recordings are not reused
function script(text: string, kind: VoiceKind): string {
  let t = text;
  for (const [from, to] of SAY) t = t.replace(from, to);
  if (kind === 'briefing') {
    t = t.replace(/\n\s*\n/g, pause(1.1)) // between paragraphs
      .replace(/\. (But |We did not\.|For centuries)/g, `.${pause(0.6)}$1`) // a turn in the story
      .replace(/: /g, `:${pause(0.4)}`)
      .replace(/(Will you help us\?)/, `${pause(0.9)}$1`);
  }
  return t.replace(/[ \t]+/g, ' ').replace(/\n/g, ' ').trim();
}
export const hasVoiceKey = (): boolean => !!process.env.GRADIUM_API_KEY;
const fileOf = (text: string, kind: VoiceKind) => join(DIR, `${kind}-${createHash('sha1').update(`${VOICE}|${SCRIPT}|${kind}|${text}`).digest('hex').slice(0, 16)}.wav`);

/** 16-bit mono samples with the 44-byte header that makes them a WAV file any browser plays. */
function wav(pcm: Buffer, rate: number): Buffer {
  const h = Buffer.alloc(44);
  h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22);
  h.writeUInt32LE(rate, 24); h.writeUInt32LE(rate * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
  return Buffer.concat([h, pcm]);
}
const pending = new Map<string, Promise<Buffer>>();
/** The words as a WAV recording: from the cache, or spoken once and then kept. */
export async function speak(text: string, kind: VoiceKind): Promise<{ audio: Buffer; cached: boolean }> {
  const words = text.replace(/[ \t]+/g, ' ').trim(); // line breaks are kept: a blank line is a pause
  if (!words) throw new Error('nothing to say');
  if (words.length > LIMIT[kind]) throw new Error(`too long for a ${kind}: ${words.length} characters`);
  const file = fileOf(words, kind);
  if (existsSync(file)) return { audio: readFileSync(file), cached: true };
  const key = process.env.GRADIUM_API_KEY;
  if (!key) throw new Error('GRADIUM_API_KEY is not set');
  let job = pending.get(file);
  if (!job) {
    job = (async () => {
      const res = await fetch(URL_, {
        method: 'POST',
        headers: { 'x-api-key': key, 'Content-Type': 'application/json' },
        // a storyteller: unhurried, and with more life in the voice than the default (a higher temperature lets the delivery vary).
        // A headline is called out like a crier would.
        body: JSON.stringify({ text: script(words, kind), voice_id: VOICE, output_format: 'pcm_24000', only_audio: true, json_config: { temp: kind === 'briefing' ? 1.05 : 0.95, padding_bonus: kind === 'briefing' ? 1.0 : 0.4 } }),
        signal: AbortSignal.timeout(90_000),
      });
      if (!res.ok) throw new Error(`Gradium answered HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`);
      // asked for as plain samples at 24 kHz (half the size of Gradium's own WAV, and plenty for a voice), and wrapped as a WAV here
      const pcm = Buffer.from(await res.arrayBuffer());
      if (pcm.length < 2000) throw new Error('Gradium did not return a recording');
      const audio = wav(pcm, 24000);
      mkdirSync(DIR, { recursive: true });
      writeFileSync(file, audio);
      return audio;
    })();
    pending.set(file, job);
    job.finally(() => pending.delete(file)).catch(() => {});
  }
  return { audio: await job, cached: false };
}

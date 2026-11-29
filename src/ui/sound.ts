// Sound effects, made in the browser as they are needed: square and triangle waves and bursts of noise,
// the way small games of the 8-bit and 16-bit years did it. The effects use no sound files; the music at the end of this file has two.
// Nothing here knows about the game: the page decides which sound fits what happened.

let ctx: AudioContext | null = null;
let master: GainNode | null = null;
let muted = false;
try { muted = localStorage.getItem('feuria-muted') === '1'; } catch { /* no storage */ }

function audio(): AudioContext | null {
  if (typeof AudioContext === 'undefined') return null;
  if (!ctx) {
    ctx = new AudioContext();
    master = ctx.createGain();
    master.gain.value = 0.5;
    master.connect(ctx.destination);
  }
  if (ctx.state === 'suspended') void ctx.resume();
  return ctx;
}

/** One note: a wave that starts at `freq`, may slide to `to`, and fades out. Times are in seconds from now. */
function note(freq: number, at: number, dur: number, type: OscillatorType = 'square', vol = 0.12, to?: number): void {
  const c = audio();
  if (!c || !master || muted) return;
  const t = c.currentTime + at;
  const osc = c.createOscillator();
  const gain = c.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t);
  if (to) osc.frequency.exponentialRampToValueAtTime(to, t + dur);
  gain.gain.setValueAtTime(0.0001, t);
  gain.gain.exponentialRampToValueAtTime(vol, t + 0.008);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  osc.connect(gain).connect(master);
  osc.start(t);
  osc.stop(t + dur + 0.02);
}

/** A burst of filtered noise: paper, a thud, a stamp. */
function hiss(at: number, dur: number, vol: number, freq: number, kind: BiquadFilterType = 'bandpass', sweepTo?: number): void {
  const c = audio();
  if (!c || !master || muted) return;
  const t = c.currentTime + at;
  const buffer = c.createBuffer(1, Math.ceil(c.sampleRate * dur), c.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  const src = c.createBufferSource();
  src.buffer = buffer;
  const filter = c.createBiquadFilter();
  filter.type = kind;
  filter.frequency.setValueAtTime(freq, t);
  if (sweepTo) filter.frequency.exponentialRampToValueAtTime(sweepTo, t + dur);
  const gain = c.createGain();
  gain.gain.setValueAtTime(vol, t);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  src.connect(filter).connect(gain).connect(master);
  src.start(t);
}

const N = { c4: 261.6, d4: 293.7, e4: 329.6, f4: 349.2, g4: 392, a4: 440, b4: 493.9, c5: 523.3, d5: 587.3, e5: 659.3, g5: 784, a5: 880, c6: 1046.5, e6: 1318.5, g3: 196, a3: 220, e3: 164.8, c3: 130.8 };
const run = (notes: number[], step: number, dur: number, type: OscillatorType = 'square', vol = 0.1, at = 0) => notes.forEach((f, i) => note(f, at + i * step, dur, type, vol));

export const sfx = {
  /** any plain button */
  click: () => note(N.a4, 0, 0.05, 'square', 0.06, N.e5),
  /** choosing someone on the map or in the hall */
  select: () => { note(N.e5, 0, 0.06, 'triangle', 0.14); note(N.a5, 0.05, 0.09, 'triangle', 0.12); },
  /** putting someone back for later */
  back: () => note(N.e5, 0, 0.08, 'triangle', 0.1, N.a4),
  /** the newspaper is opened or put down */
  paper: () => { hiss(0, 0.16, 0.2, 1800, 'bandpass', 5200); hiss(0.11, 0.12, 0.12, 3000, 'highpass'); },
  /** an answer is given: a seal pressed on a letter */
  stamp: () => { hiss(0, 0.07, 0.35, 220, 'lowpass'); note(N.c3, 0, 0.11, 'triangle', 0.3, 70); },
  /** orbs paid or gained */
  coin: (at = 0.08) => { note(N.e6, at, 0.05, 'square', 0.07); note(N.c6 * 1.5, at + 0.05, 0.16, 'square', 0.07); },
  /** asking around: a murmur of two voices */
  ask: () => { note(N.a3, 0, 0.09, 'triangle', 0.16, N.c4); note(N.e3, 0.11, 0.1, 'triangle', 0.16, N.g3); note(N.g3, 0.24, 0.12, 'triangle', 0.14, N.d4); },
  /** a bold idea worked */
  success: () => { run([N.c5, N.e5, N.g5, N.c6], 0.085, 0.12, 'square', 0.1); note(N.e6, 0.36, 0.34, 'triangle', 0.14); note(N.c6, 0.36, 0.34, 'square', 0.06); },
  /** a sound idea that did not work out */
  fail: () => { run([N.g4, N.e4, N.c4], 0.13, 0.16, 'triangle', 0.16); note(N.a3, 0.42, 0.4, 'triangle', 0.16, N.e3); },
  /** a reckless idea did damage */
  reckless: () => { note(N.c4, 0, 0.3, 'sawtooth', 0.09, 90); note(N.c4 * 1.06, 0, 0.3, 'sawtooth', 0.09, 95); hiss(0.05, 0.3, 0.18, 400, 'lowpass', 120); },
  /** someone is turned away: a door closes */
  leave: () => { hiss(0, 0.05, 0.3, 500, 'lowpass'); note(N.e3, 0.02, 0.14, 'triangle', 0.22, 60); },
  /** a season ends: a bell */
  bell: () => { note(N.e5, 0, 0.9, 'sine', 0.2); note(N.e5 * 2.01, 0, 0.5, 'sine', 0.06); note(N.b4, 0.02, 0.8, 'sine', 0.08); },
  /** a great trouble turned out well, or went wrong */
  good: () => run([N.g4, N.c5, N.e5], 0.1, 0.18, 'triangle', 0.14, 0.3),
  bad: () => run([N.e4, N.d4, N.a3], 0.14, 0.22, 'triangle', 0.14, 0.3),
  /** a crisis breaks out: a deep drum, then a horn call three times over a low drone */
  alarm: () => {
    hiss(0.5, 0.25, 0.45, 110, 'lowpass'); note(70, 0.5, 0.45, 'sine', 0.45, 38);
    note(N.c3 / 2, 0.6, 1.5, 'sawtooth', 0.07);
    for (let i = 0; i < 3; i++) { note(N.a4, 0.68 + i * 0.36, 0.15, 'square', 0.1); note(N.e4, 0.68 + i * 0.36 + 0.17, 0.15, 'square', 0.1); }
    hiss(1.75, 0.3, 0.3, 110, 'lowpass'); note(60, 1.75, 0.5, 'sine', 0.4, 34);
  },
  /** a crisis is still open at the start of a season: a slow heartbeat */
  dread: () => { for (let i = 0; i < 2; i++) { note(62, 0.9 + i * 0.8, 0.16, 'sine', 0.4, 44); note(56, 1.08 + i * 0.8, 0.2, 'sine', 0.32, 40); } },
  /** something happens: a rider knocks, urgently */
  knock: () => { for (const at of [1.0, 1.13, 1.26]) { hiss(at, 0.05, 0.4, 320, 'lowpass'); note(120, at, 0.07, 'triangle', 0.3, 80); } note(N.e4, 1.42, 0.22, 'triangle', 0.13, N.a4); },
  /** a chance arrives: a bright rising call */
  chance: () => { run([N.g4, N.c5, N.e5, N.g5], 0.09, 0.14, 'triangle', 0.13, 1.0); note(N.c6, 1.38, 0.4, 'sine', 0.12); },
  /** the tide eases: a soft rising swell */
  tide: () => { hiss(0, 0.9, 0.12, 500, 'bandpass', 2400); note(N.c4, 0.1, 0.7, 'sine', 0.12, N.g4); note(N.e4, 0.3, 0.7, 'sine', 0.1, N.c5); },
  /** an urgent letter went unanswered */
  missed: () => { note(N.e4, 0.35, 0.25, 'triangle', 0.14, N.c4); note(N.c4, 0.6, 0.5, 'triangle', 0.14, N.g3); },
  /** a parameter comes close to the red: one low warning note */
  warn: () => { note(N.a3, 1.0, 0.5, 'triangle', 0.14); note(N.a3 * 1.06, 1.0, 0.5, 'triangle', 0.08); },
  /** a crisis is over */
  relief: () => { note(N.c5, 0.1, 0.5, 'triangle', 0.12); note(N.e5, 0.1, 0.5, 'triangle', 0.1); note(N.g5, 0.22, 0.5, 'triangle', 0.1); },
  /** the decision of the year is taken: a drum and a held chord */
  decision: () => { hiss(0, 0.2, 0.4, 120, 'lowpass'); note(80, 0, 0.3, 'sine', 0.4, 40); [N.c4, N.g4, N.c5].forEach((f) => note(f, 0.15, 1.1, 'triangle', 0.09)); },
  /** Feuria is lost */
  lost: () => { run([N.e4, N.d4, N.c4, N.a3], 0.28, 0.4, 'triangle', 0.16); note(N.e3, 1.15, 1.2, 'triangle', 0.18, 55); },
  /** the four years are over */
  ending: () => { run([N.c4, N.e4, N.g4, N.c5, N.g4, N.c5, N.e5], 0.14, 0.24, 'triangle', 0.13); [N.c4, N.e4, N.g4, N.c5].forEach((f) => note(f, 1.05, 1.4, 'triangle', 0.08)); },
};

// ---------- music: two tracks, and the state of Feuria decides which one is heard ----------
// "optimistic times" while Feuria holds, "tense times" while something is in the red. One fades into the other.
export type Mood = 'calm' | 'tense';
const TRACK: Record<Mood, string> = { calm: '/audio/optimistic-times.mp3', tense: '/audio/tense-times.mp3' };
const MUSIC_VOLUME = 0.22; // under the sound effects
const FADE_MS = 2600;
const players: Partial<Record<Mood, HTMLAudioElement>> = {};
let mood: Mood | null = null;
let fading: ReturnType<typeof setInterval> | null = null;
function player(m: Mood): HTMLAudioElement | null {
  if (typeof Audio === 'undefined') return null;
  if (!players[m]) { const a = new Audio(TRACK[m]); a.loop = true; a.volume = 0; a.preload = 'auto'; players[m] = a; }
  return players[m]!;
}
function fade(): void {
  if (fading) clearInterval(fading);
  const step = 50 / FADE_MS;
  fading = setInterval(() => {
    let moving = false;
    for (const m of ['calm', 'tense'] as Mood[]) {
      const a = players[m];
      if (!a) continue;
      const target = !muted && m === mood ? (ducked ? DUCKED : MUSIC_VOLUME) : 0;
      const next = a.volume + Math.sign(target - a.volume) * Math.min(Math.abs(target - a.volume), MUSIC_VOLUME * step);
      a.volume = Math.max(0, Math.min(1, next));
      if (Math.abs(a.volume - target) > 0.001) moving = true;
      else if (target === 0 && !a.paused) a.pause(); // the track that faded out stops, and picks up where it was next time
    }
    if (!moving && fading) { clearInterval(fading); fading = null; }
  }, 50);
}
export const music = {
  /** Asks for the track that fits. Safe to call on every redraw: nothing happens when the mood is the same. */
  set(next: Mood): void {
    if (next === mood && (muted || (players[next] && !players[next]!.paused))) return;
    mood = next;
    const a = player(next);
    if (!a) return;
    // a browser only lets sound start after the player has clicked something; until then this quietly fails and is tried again
    if (!muted && a.paused) void a.play().catch(() => {});
    fade();
  },
  mood: () => mood,
};

// ---------- the narrator: one voice, used for the briefing and for the headline of each newspaper ----------
const VOICE_VOLUME = 0.95;
const DUCKED = 0.07; // the music steps back while the narrator speaks
const recordings = new Map<string, Promise<string | null>>(); // text -> a link to its recording, asked for once
let speaking: HTMLAudioElement | null = null;
let ducked = false;
function recording(text: string, kind: 'briefing' | 'headline'): Promise<string | null> {
  if (typeof Audio === 'undefined' || typeof fetch === 'undefined' || typeof URL === 'undefined' || !URL.createObjectURL) return Promise.resolve(null); // nothing to play it with: nothing is asked for
  if (!recordings.has(text)) recordings.set(text, fetch('/api/voice', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text, kind }) })
    .then((r) => (r.ok ? r.blob() : null)).then((b) => (b ? URL.createObjectURL(b) : null)).catch(() => null));
  return recordings.get(text)!;
}
function duck(on: boolean): void {
  ducked = on;
  for (const m of ['calm', 'tense'] as Mood[]) { const a = players[m]; if (a && !a.paused && m === mood && !muted) a.volume = on ? DUCKED : MUSIC_VOLUME; }
}
export const narrator = {
  /** Asks for a recording ahead of time, so it is there when it is wanted. */
  prepare(text: string, kind: 'briefing' | 'headline'): Promise<unknown> { return text && !muted ? recording(text, kind) : Promise.resolve(null); },
  /** Speaks the words, in place of whatever the narrator was saying. Returns whether sound actually started. */
  async say(text: string, kind: 'briefing' | 'headline'): Promise<boolean> {
    const link = await recording(text, kind);
    if (!link || muted || typeof Audio === 'undefined') return false;
    narrator.stop();
    const a = new Audio(link);
    a.volume = VOICE_VOLUME;
    speaking = a;
    a.onended = () => { if (speaking === a) { speaking = null; duck(false); } };
    try { await a.play(); duck(true); return true; } catch { if (speaking === a) speaking = null; return false; } // not allowed before the first click
  },
  stop(): void { if (speaking) { speaking.pause(); speaking = null; } duck(false); },
  speaking: () => !!speaking,
};

export const isMuted = () => muted;
export function toggleMuted(): boolean {
  muted = !muted;
  try { localStorage.setItem('feuria-muted', muted ? '1' : '0'); } catch { /* no storage */ }
  if (!muted) sfx.click();
  if (muted) narrator.stop();
  if (mood) { const a = player(mood); if (a && !muted && a.paused) void a.play().catch(() => {}); fade(); } // the music follows the same switch
  return muted;
}

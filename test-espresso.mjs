#!/usr/bin/env node
// Espresso API test for Feuria. Node 18+, no dependencies.
// Usage: node test-espresso.mjs            run all requests, build espresso-test/index.html
//        node test-espresso.mjs --html     rebuild the gallery from espresso-test/results.json
// The key is read from ESPRESSO_API_KEY (environment, or a local .env). It is never printed or saved.

import { mkdir, writeFile, readFile } from 'node:fs/promises';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = dirname(fileURLToPath(import.meta.url));
const OUT = join(ROOT, 'espresso-test');
const BASE = 'https://ls-espresso-openai-yezmxbhcwq-ew.a.run.app/v1';
const MAX_IN_FLIGHT = 2;
const MIN_GAP_MS = 600;
const TIMEOUT_MS = 300_000;

const REQUESTS = [
  { name: 'drake', prompt: 'a green riding dragon with a leather saddle, standing' },
  { name: 'golem', prompt: 'a stone golem walking' },
  { name: 'stable', prompt: 'a wooden stable with a red roof' },
  { name: 'forge', prompt: 'a blacksmith forge with an anvil and fire' },
  { name: 'crystal', prompt: 'a large glowing blue crystal' },
  { name: 'orb', prompt: 'a glass orb glowing with golden light' },
  { name: 'scene', prompt: 'a fantasy valley with wooden stables, three green dragons and rolling hills' },
  { name: 'chart', prompt: 'line chart of orbs per season: Spring 100, Summer 92, Autumn 81, Winter 64, Next spring 50' },
  { name: 'map', prompt: 'map of Europe with France, Germany and the Netherlands highlighted' },
  { name: 'stable-photo', prompt: 'a wooden stable with a red roof', photo: true },
];

function loadKey() {
  if (process.env.ESPRESSO_API_KEY) return process.env.ESPRESSO_API_KEY.trim();
  const envFile = join(ROOT, '.env');
  if (existsSync(envFile)) {
    for (const line of readFileSync(envFile, 'utf8').split(/\r?\n/)) {
      const m = line.match(/^\s*(?:export\s+)?ESPRESSO_API_KEY\s*=\s*(.*)\s*$/);
      if (m) return m[1].replace(/^["']|["']$/g, '').trim();
    }
  }
  return '';
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---- rate limiting: at most 2 in flight, at least 600 ms between request starts ----
let nextStart = 0;
async function waitForSlot() {
  const now = Date.now();
  const at = Math.max(now, nextStart);
  nextStart = at + MIN_GAP_MS;
  if (at > now) await sleep(at - now);
}

async function callOnce(key, req) {
  await waitForSlot();
  const body = { model: 'espresso', messages: [{ role: 'user', content: req.prompt }] };
  if (req.photo) body.photo = true;
  const t0 = performance.now();
  const res = await fetch(`${BASE}/chat/completions`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  const text = await res.text();
  return { res, text, ms: Math.round(performance.now() - t0) };
}

async function runRequest(key, req) {
  const out = { name: req.name, prompt: req.prompt, photo: !!req.photo, attempts: [] };
  // One resend on 429 (after Retry-After) or 502/504, as the docs say. Nothing else is retried.
  for (let attempt = 1; attempt <= 2; attempt++) {
    let r;
    try {
      r = await callOnce(key, req);
    } catch (e) {
      out.attempts.push({ error: String(e?.name || e) + ': ' + String(e?.message || '') });
      out.error = `network/timeout: ${e?.name || e}`;
      break;
    }
    out.attempts.push({ status: r.res.status, ms: r.ms });
    out.status = r.res.status;
    out.ms = r.ms;
    if (r.res.ok) {
      let json;
      try { json = JSON.parse(r.text); } catch { out.error = 'response is not JSON'; out.bodySample = r.text.slice(0, 300); break; }
      out.responseKeys = Object.keys(json);
      const msg = json.choices?.[0]?.message ?? {};
      out.messageKeys = Object.keys(msg);
      out.finishReason = json.choices?.[0]?.finish_reason;
      out.usage = json.usage;
      const raw = typeof msg.content === 'string' ? msg.content : '';
      const m = raw.match(/<svg[\s\S]*<\/svg>/i);
      out.wrapped = !!m && m[0].length !== raw.trim().length; // extra text or code fences around the SVG
      const svg = m ? m[0] : raw;
      if (svg) {
        out.svgFile = `${req.name}.svg`;
        await writeFile(join(OUT, out.svgFile), svg);
        out.stats = analyse(svg);
      } else {
        out.error = 'empty content';
      }
      const b64 = json.generated_image?.image?.b64_json ?? msg.generated_image?.image?.b64_json;
      if (b64) {
        const buf = Buffer.from(b64, 'base64');
        out.pngFile = `${req.name}.png`;
        out.pngKB = +(buf.length / 1024).toFixed(1);
        out.pngSize = pngSize(buf);
        await writeFile(join(OUT, out.pngFile), buf);
      } else if (req.photo) {
        out.error = 'photo requested but no generated_image in response';
      }
      delete out.error_retry;
      break;
    }
    out.error = `HTTP ${r.res.status}`;
    out.bodySample = r.text.slice(0, 400);
    const retryable = [429, 502, 504].includes(r.res.status);
    if (!retryable || attempt === 2) break;
    const ra = Number(r.res.headers.get('retry-after'));
    await sleep(r.res.status === 429 ? Math.min((ra > 0 ? ra : 2) * 1000, 60_000) : 1000);
    delete out.error; delete out.bodySample;
  }
  const tag = out.error ? `FAILED (${out.error})` : `ok ${out.stats?.kb} KB`;
  console.log(`${req.name.padEnd(13)} ${String(out.ms ?? '-').padStart(7)} ms  ${tag}`);
  return out;
}

function pngSize(buf) {
  if (buf.length > 24 && buf.toString('ascii', 1, 4) === 'PNG') return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  return null;
}

// ---- SVG analysis ----
function wellFormed(svg) {
  const s = svg
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<!\[CDATA\[[\s\S]*?\]\]>/g, '')
    .replace(/<\?[\s\S]*?\?>/g, '')
    .replace(/<!DOCTYPE[^>]*>/gi, '');
  const stack = [];
  const re = /<(\/?)([A-Za-z_][\w:.-]*)((?:"[^"]*"|'[^']*'|[^<>"'])*?)(\/?)>/g;
  let m, count = 0;
  while ((m = re.exec(s))) {
    count++;
    const [, close, tag, , selfClose] = m;
    if (close) {
      if (stack.pop() !== tag) return { ok: false, why: `mismatched </${tag}>` };
    } else if (!selfClose) stack.push(tag);
  }
  if (stack.length) return { ok: false, why: `unclosed <${stack.at(-1)}>` };
  if (!count) return { ok: false, why: 'no tags' };
  return { ok: true };
}

function attr(tagSrc, name) {
  const m = tagSrc.match(new RegExp(`(?:^|\\s)${name}\\s*=\\s*(?:"([^"]*)"|'([^']*)')`));
  return m ? (m[1] ?? m[2]) : null;
}

function analyse(svg) {
  const count = (re) => (svg.match(re) || []).length;
  const wf = wellFormed(svg);
  const rootTag = (svg.match(/<svg\b[^>]*>/i) || [''])[0];
  const viewBox = attr(rootTag, 'viewBox');
  const shapes = {};
  for (const t of ['path', 'rect', 'circle', 'ellipse', 'polygon', 'polyline', 'line', 'use', 'image']) {
    const n = count(new RegExp(`<${t}\\b`, 'g'));
    if (n) shapes[t] = n;
  }
  const shapeCount = Object.entries(shapes).filter(([t]) => t !== 'image').reduce((a, [, n]) => a + n, 0);

  const ids = [...svg.matchAll(/\sid\s*=\s*["']([^"']+)["']/g)].map((m) => m[1]);
  const groupTags = [...svg.matchAll(/<g\b[^>]*>/g)].map((m) => m[0]);
  const groupIds = groupTags.map((t) => attr(t, 'id')).filter(Boolean);
  const classes = new Set();
  for (const m of svg.matchAll(/\sclass\s*=\s*["']([^"']+)["']/g)) m[1].split(/\s+/).forEach((c) => c && classes.add(c));
  const dataAttrs = new Set([...svg.matchAll(/\s(data-[\w-]+)\s*=/g)].map((m) => m[1]));
  const otherNaming = new Set([...svg.matchAll(/\s(inkscape:label|aria-label|serif:id)\s*=/g)].map((m) => m[1]));

  const fills = new Set();
  let gradientFills = 0;
  const addFill = (v) => {
    v = v.trim().toLowerCase();
    if (!v || v === 'none' || v === 'inherit' || v === 'currentcolor' || v === 'transparent') return;
    if (v.startsWith('url(')) { gradientFills++; return; }
    fills.add(v);
  };
  for (const m of svg.matchAll(/\sfill\s*=\s*["']([^"']+)["']/g)) addFill(m[1]);
  for (const m of svg.matchAll(/(?:^|[;{"'\s])fill\s*:\s*([^;}"']+)/g)) addFill(m[1]);
  const strokes = new Set();
  for (const m of svg.matchAll(/\sstroke\s*=\s*["']([^"']+)["']/g)) { const v = m[1].trim().toLowerCase(); if (v !== 'none') strokes.add(v); }

  // Background: is the first drawn element a rect that covers the whole viewBox?
  let background = null;
  const vb = viewBox ? viewBox.trim().split(/[\s,]+/).map(Number) : null;
  const body = svg.replace(/<defs\b[\s\S]*?<\/defs>/g, '').replace(/<style\b[\s\S]*?<\/style>/g, '');
  const first = body.match(/<(path|rect|circle|ellipse|polygon|polyline|line|use|image)\b[^>]*>/);
  if (first && first[1] === 'rect') {
    const w = attr(first[0], 'width'), h = attr(first[0], 'height');
    const full = (v, size) => v === '100%' || (size != null && Math.abs(parseFloat(v) - size) <= size * 0.02);
    if (w && h && full(w, vb?.[2]) && full(h, vb?.[3])) background = { fill: attr(first[0], 'fill') ?? attr(first[0], 'style'), id: attr(first[0], 'id') };
  }

  return {
    valid: wf.ok && /^<svg\b/i.test(svg.trim()) && /<\/svg>\s*$/i.test(svg),
    invalidWhy: wf.ok ? undefined : wf.why,
    kb: +(Buffer.byteLength(svg) / 1024).toFixed(1),
    viewBox, width: attr(rootTag, 'width'), height: attr(rootTag, 'height'),
    shapeCount, shapes,
    groups: groupTags.length, groupsWithId: groupIds.length,
    ids: ids.length, idSample: ids.slice(0, 14), groupIdSample: groupIds.slice(0, 14),
    classes: [...classes].slice(0, 14), dataAttrs: [...dataAttrs], otherNaming: [...otherNaming],
    fills: fills.size, fillSample: [...fills].slice(0, 16), gradientFills,
    gradients: count(/<(linearGradient|radialGradient)\b/g),
    strokes: strokes.size,
    texts: count(/<text\b/g),
    textSample: [...svg.matchAll(/<text\b[^>]*>([\s\S]*?)<\/text>/g)].map((m) => m[1].replace(/<[^>]+>/g, '').trim()).filter(Boolean).slice(0, 10),
    hasStyleTag: /<style\b/.test(svg), hasScript: /<script\b/.test(svg),
    filters: count(/<filter\b/g), clipPaths: count(/<clipPath\b/g), masks: count(/<mask\b/g),
    transforms: count(/\stransform\s*=/g), embeddedImages: shapes.image || 0,
    background,
  };
}

// ---- gallery ----
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function buildHtml(data) {
  const ok = data.results.filter((r) => r.svgFile);
  const times = ok.map((r) => r.ms).sort((a, b) => a - b);
  const median = times.length ? (times.length % 2 ? times[(times.length - 1) / 2] : Math.round((times[times.length / 2 - 1] + times[times.length / 2]) / 2)) : null;
  const sec = (ms) => (ms == null ? '–' : (ms / 1000).toFixed(1) + ' s');
  const cards = data.results.map((r) => {
    const s = r.stats;
    const pic = r.svgFile
      ? `<div class="pic">${r.pngFile ? `<img class="under" src="${esc(r.pngFile)}" alt="">` : ''}<img class="svg" src="${esc(r.svgFile)}" alt="${esc(r.name)}"></div>${r.pngFile ? `<label class="slide">Drawing opacity <input type="range" min="0" max="100" value="100" oninput="this.closest('article').querySelector('.svg').style.opacity=this.value/100"></label>` : ''}`
      : `<div class="pic fail">No picture<br><small>${esc(r.error)}</small></div>`;
    const rows = s ? [
      ['Valid SVG', s.valid ? 'yes' : `no (${s.invalidWhy || 'bad root'})`],
      ['Size', `${s.kb} KB`],
      ['viewBox', s.viewBox || 'none'],
      ['Shapes', `${s.shapeCount} (${Object.entries(s.shapes).map(([k, v]) => `${v} ${k}`).join(', ')})`],
      ['Groups', `${s.groups} (${s.groupsWithId} with an id)`],
      ['Ids', `${s.ids}${s.idSample.length ? ': ' + s.idSample.join(', ') : ''}`],
      ['Fill colours', `${s.fills}${s.gradients ? ` + ${s.gradients} gradients` : ''}`],
      ['Text elements', `${s.texts}${s.textSample.length ? ': ' + s.textSample.join(' · ') : ''}`],
      ['Background rect', s.background ? `yes (${s.background.fill || 'no fill'})` : 'no'],
      ...(r.pngFile ? [['Photo PNG', `${r.pngKB} KB${r.pngSize ? `, ${r.pngSize.w}×${r.pngSize.h}` : ''}`]] : []),
    ] : [];
    const sw = s ? `<div class="sw">${s.fillSample.map((f) => `<i style="background:${esc(f)}" title="${esc(f)}"></i>`).join('')}</div>` : '';
    return `<article>
  <header><h2>${esc(r.name)}</h2><span class="t ${r.error ? 'bad' : ''}">${r.error ? esc(r.error) : sec(r.ms)}</span></header>
  <p class="prompt">“${esc(r.prompt)}”${r.photo ? ' <b>photo: true</b>' : ''}</p>
  ${pic}
  ${sw}
  <table>${rows.map(([k, v]) => `<tr><th>${k}</th><td>${esc(v)}</td></tr>`).join('')}</table>
  ${r.bodySample ? `<pre>${esc(r.bodySample)}</pre>` : ''}
</article>`;
  }).join('\n');
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Espresso test</title>
<style>
:root{--bg:#f4f1ea;--card:#fffdf8;--ink:#23201b;--mute:#6f685c;--line:#ded7c8;--acc:#2f6b4f;--bad:#a8321f;--chk:#e9e4d8}
@media (prefers-color-scheme:dark){:root{--bg:#191713;--card:#221f1a;--ink:#ece6d8;--mute:#a09784;--line:#3a352c;--acc:#7fc4a0;--bad:#ef8a73;--chk:#2b2721}}
*{box-sizing:border-box}body{margin:0;padding:24px 16px 48px;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,sans-serif}
h1{font:600 26px/1.2 Georgia,serif;margin:0 0 4px}.sum{color:var(--mute);margin:0 0 24px}
.sum b{color:var(--ink)}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px;max-width:1500px;margin:0 auto}
.top{max-width:1500px;margin:0 auto}
article{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;min-width:0}
header{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
h2{font:600 17px Georgia,serif;margin:0}.t{font-variant-numeric:tabular-nums;color:var(--acc);font-weight:600}.t.bad{color:var(--bad)}
.prompt{color:var(--mute);margin:4px 0 10px;font-size:13.5px}.prompt b{color:var(--acc);font-weight:600}
.pic{position:relative;aspect-ratio:4/3;border-radius:6px;overflow:hidden;border:1px solid var(--line);
 background:repeating-conic-gradient(var(--chk) 0 25%,transparent 0 50%) 0 0/20px 20px}
.pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.pic.fail{display:grid;place-content:center;text-align:center;color:var(--bad);background:none}
.slide{display:flex;gap:8px;align-items:center;font-size:13px;color:var(--mute);margin-top:8px}.slide input{flex:1}
.sw{display:flex;flex-wrap:wrap;gap:3px;margin:10px 0 4px}.sw i{width:18px;height:18px;border-radius:3px;border:1px solid var(--line)}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:6px}
th{text-align:left;font-weight:500;color:var(--mute);white-space:nowrap;padding:3px 10px 3px 0;vertical-align:top}
td{padding:3px 0;overflow-wrap:anywhere}tr+tr th,tr+tr td{border-top:1px solid var(--line)}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;color:var(--bad);margin:8px 0 0}
</style></head><body>
<div class="top"><h1>Espresso API test</h1>
<p class="sum">Run ${esc(data.ranAt)} · <b>${ok.length}/${data.results.length}</b> pictures returned · median <b>${sec(median)}</b> · slowest <b>${sec(times.at(-1))}</b> · key check: ${esc(data.models)}. The checkered pattern shows where a drawing is transparent.</p></div>
<main>
${cards}
</main></body></html>`;
}

// ---- main ----
async function main() {
  await mkdir(OUT, { recursive: true });
  const resultsFile = join(OUT, 'results.json');
  if (process.argv.includes('--html')) {
    await writeFile(join(OUT, 'index.html'), buildHtml(JSON.parse(await readFile(resultsFile, 'utf8'))));
    console.log('gallery rebuilt');
    return;
  }
  const key = loadKey();
  if (!key) { console.error('ESPRESSO_API_KEY is not set (environment or .env).'); process.exit(2); }

  let models;
  try {
    await waitForSlot();
    const res = await fetch(`${BASE}/models`, { headers: { Authorization: `Bearer ${key}` }, signal: AbortSignal.timeout(30_000) });
    const text = await res.text();
    let ids = '';
    try { ids = (JSON.parse(text).data || []).map((m) => m.id).join(', '); } catch {}
    models = res.ok ? `ok (${ids || 'no model list'})` : `HTTP ${res.status}`;
    console.log(`GET /models: ${models}`);
    if (!res.ok) { console.error(text.slice(0, 300)); process.exit(1); }
  } catch (e) { console.error(`GET /models failed: ${e?.name}: ${e?.message}`); process.exit(1); }

  const only = process.argv.slice(2).filter((a) => !a.startsWith('--'));
  const queue = REQUESTS.filter((r) => !only.length || only.includes(r.name));
  const results = new Array(queue.length);
  let next = 0;
  const worker = async () => { while (next < queue.length) { const i = next++; results[i] = await runRequest(key, queue[i]); } };
  const t0 = Date.now();
  await Promise.all(Array.from({ length: MAX_IN_FLIGHT }, worker));

  const data = { ranAt: new Date().toISOString().slice(0, 16).replace('T', ' ') + ' UTC', models, totalMs: Date.now() - t0, results };
  await writeFile(resultsFile, JSON.stringify(data, null, 2));
  await writeFile(join(OUT, 'index.html'), buildHtml(data));
  console.log(`done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> espresso-test/index.html`);
}

main();

// The dev server also answers two requests of the page: the content of a year, and the text of an ending.
// Generation runs here, on the server, so the Gemini key never reaches the browser.
import { defineConfig } from 'vite';
import type { Plugin } from 'vite';
import { loadEnv } from '../gen/env.ts';
import { existsSync, readFileSync } from 'node:fs';
import { join, normalize } from 'node:path';
import { gzipSync } from 'node:zlib';

// ---------- for a hosted copy: a password on the door, and a limit on what the paid services may be asked ----------
// SITE_PASSWORD: when set, the whole site asks for it (any user name). Give it to the people who should play.
// Limits per hour for everyone together, so a shared link cannot run up a bill: LIMIT_TEXT (Gemini), LIMIT_DRAW (Espresso), LIMIT_VOICE (Gradium).
const PAID: Record<string, 'text' | 'draw' | 'voice'> = {
  '/api/year': 'text', '/api/letters': 'text', '/api/outcome': 'text', '/api/edition': 'text', '/api/ending': 'text', '/api/reading': 'text', '/api/consequence': 'text', '/api/wise': 'text',
  '/api/draw': 'draw', '/api/monument': 'draw', '/api/voice': 'voice',
};
const used: Record<string, number[]> = { text: [], draw: [], voice: [] };
function allowed(kind: 'text' | 'draw' | 'voice'): boolean {
  const limit = Number(process.env[`LIMIT_${kind.toUpperCase()}`] ?? { text: 1500, draw: 60, voice: 200 }[kind]);
  const hourAgo = Date.now() - 3_600_000;
  used[kind] = used[kind].filter((t) => t > hourAgo);
  if (used[kind].length >= limit) return false;
  used[kind].push(Date.now());
  return true;
}
function passwordOk(header: string | undefined): boolean {
  const want = process.env.SITE_PASSWORD;
  if (!want) return true;
  const given = Buffer.from((header ?? '').replace(/^Basic /, ''), 'base64').toString();
  return given.slice(given.indexOf(':') + 1) === want;
}

function generator(): Plugin {
  type Use = (fn: (req: any, res: any, next: () => void) => unknown) => void;
  // A hosted copy serves several hundred small pictures. Sent as they are, on a slow line, they arrive one by one for a long time.
  // So the built pictures, scripts and styles are sent compressed (an SVG shrinks about tenfold) and may be kept by the browser.
  const DIST = join(import.meta.dirname, '../../dist');
  const TYPES: Record<string, string> = { svg: 'image/svg+xml', js: 'text/javascript', css: 'text/css' };
  const packed = new Map<string, Buffer>();
  const quick = (req: any, res: any): boolean => {
    const path = String(req.url ?? '').split('?')[0];
    const m = path.match(/^\/(art|assets|logic)\/[A-Za-z0-9._\/-]+\.(svg|js|css)$/);
    if (req.method !== 'GET' || !m || !/\bgzip\b/.test(String(req.headers['accept-encoding'] ?? ''))) return false;
    const file = normalize(join(DIST, path));
    if (!file.startsWith(DIST) || !existsSync(file)) return false;
    if (!packed.has(file)) packed.set(file, gzipSync(readFileSync(file)));
    res.setHeader('Content-Type', TYPES[m[2]]);
    res.setHeader('Content-Encoding', 'gzip');
    res.setHeader('Vary', 'Accept-Encoding');
    res.setHeader('Cache-Control', m[1] === 'assets' ? 'public, max-age=31536000, immutable' : 'public, max-age=3600');
    res.end(packed.get(file));
    return true;
  };
  const install = (use: Use, built = false) => {
      loadEnv();
      const cache = new Map<string, unknown>();
      use(async (req, res, next) => {
        if (!passwordOk(req.headers.authorization)) { res.statusCode = 401; res.setHeader('WWW-Authenticate', 'Basic realm="Feuria"'); return res.end('Feuria asks for a password.'); }
        if (built && quick(req, res)) return;
        const paid = req.method === 'POST' ? PAID[req.url ?? ''] : undefined;
        if (paid && !allowed(paid)) { res.statusCode = 429; res.setHeader('Content-Type', 'application/json'); return res.end(JSON.stringify({ error: 'the hourly limit of this copy is reached', source: 'sample', errors: ['limit'] })); }
        if (req.method === 'GET' && req.url === '/api/artpack') {
          // Every picture in one compressed answer: one request where there were several hundred. Built once, then kept.
          if (!packed.has('artpack')) {
            const { readdirSync } = await import('node:fs');
            const dir = join(import.meta.dirname, 'public/art');
            const all: Record<string, string> = {};
            for (const f of readdirSync(dir)) if (f.endsWith('.svg')) all[f.slice(0, -4)] = readFileSync(join(dir, f), 'utf8');
            const json = Buffer.from(JSON.stringify(all));
            packed.set('artpack', gzipSync(json));
            packed.set('artpack-size', Buffer.from(String(json.length)));
          }
          res.setHeader('Content-Type', 'application/json');
          res.setHeader('Content-Encoding', 'gzip');
          res.setHeader('Cache-Control', 'public, max-age=3600');
          res.setHeader('X-Full-Size', packed.get('artpack-size')!.toString()); // so the page can show how far along it is
          return res.end(packed.get('artpack'));
        }
        if (req.method === 'GET' && req.url === '/api/art') {
          const { checkAll } = await import('../art/check.ts');
          res.setHeader('Content-Type', 'application/json');
          // also: which outside services have a key here, so the page only offers what can work (a yes or no each, never the key)
          const on = { generator: !!process.env.GEMINI_API_KEY, drawing: !!process.env.ESPRESSO_API_KEY, voice: !!process.env.GRADIUM_API_KEY, record: !!process.env.CLICKHOUSE_URL };
          return res.end(JSON.stringify({ ...checkAll(), on }));
        }
        if (req.method === 'POST' && req.url === '/api/voice') {
          // Gradium: the briefing and the headlines, spoken. The recording is sent as sound; an error as a short text with status 503.
          let raw = '';
          for await (const chunk of req) raw += chunk;
          try {
            const input = JSON.parse(raw || '{}');
            const { speak } = await import('../gen/voice.ts');
            const { realNames } = await import('../gen/scenario.ts');
            const text = String(input.text ?? '');
            if (realNames(text).length) throw new Error('not spoken: a real-world name');
            const { audio } = await speak(text, input.kind === 'briefing' ? 'briefing' : 'headline');
            res.setHeader('Content-Type', 'audio/wav');
            return res.end(audio);
          } catch (err) {
            res.statusCode = 503;
            return res.end((err as Error).message.slice(0, 200));
          }
        }
        if (req.method === 'POST' && (req.url === '/api/log' || req.url === '/api/stats')) {
          // ClickHouse: every step of a game is written down, and the page asks it what earlier games did.
          let raw = '';
          for await (const chunk of req) raw += chunk;
          res.setHeader('Content-Type', 'application/json');
          try {
            const ch = await import('../gen/clickhouse.ts');
            if (!ch.hasClickHouse()) return res.end(JSON.stringify({ off: true }));
            const input = JSON.parse(raw || '{}');
            if (req.url === '/api/log') {
              // rows come from the page: only the columns we know, and always marked as a played game
              const rows = (Array.isArray(input.rows) ? input.rows : []).slice(0, 200).map((r: Record<string, unknown>) => ({ ...r, source: 'play', style: 'human', game_id: String(r.game_id ?? '').slice(0, 60), label: String(r.label ?? '').slice(0, 300), ref: String(r.ref ?? '').slice(0, 120) }));
              return res.end(JSON.stringify({ written: await ch.insert(rows) }));
            }
            if (input.kind === 'choice') return res.end(JSON.stringify(await ch.queries.choice(String(input.ref ?? ''))));
            if (input.kind === 'endings') return res.end(JSON.stringify(await ch.queries.endings()));
            if (input.kind === 'end') { const [rarity, standing] = await Promise.all([ch.queries.rarity(String(input.ref ?? '')), ch.queries.standing(input.values ?? {})]); return res.end(JSON.stringify({ rarity, standing })); }
            const names = ['overview', 'byStyle', 'asking', 'tide', 'deadliest', 'luckiest', 'crises'] as const;
            const answers = await Promise.all(names.map((n) => ch.queries[n]().then((a) => ({ ...a, error: '' })).catch((err) => ({ rows: [], ms: 0, read: 0, error: (err as Error).message }))));
            return res.end(JSON.stringify({ database: ch.database(), answers: Object.fromEntries(names.map((n, i) => [n, answers[i]])) }));
          } catch (err) {
            return res.end(JSON.stringify({ error: (err as Error).message }));
          }
        }
        if (req.method === 'POST' && (req.url === '/api/draw' || req.url === '/api/monument')) {
          // Drawings: the text generator says what to draw, Espresso draws it, and it is turned into pixel art here.
          let raw = '';
          for await (const chunk of req) raw += chunk;
          res.setHeader('Content-Type', 'application/json');
          try {
            const input = JSON.parse(raw);
            const { drawPixel } = await import('../gen/draw.ts');
            if (req.url === '/api/draw') return res.end(JSON.stringify(await drawPixel(input)));
            const key = 'monument' + raw;
            if (!cache.has(key)) {
              const { generateMonument } = await import('../gen/scenario.ts');
              const m = await generateMonument(input);
              if (!m.prompt) return res.end(JSON.stringify({ svg: null, name: '', errors: m.errors }));
              const d = await drawPixel({ prompt: m.prompt, w: 24, h: 20, colours: 6 });
              if (!d.svg) return res.end(JSON.stringify({ svg: null, name: m.name, errors: d.errors }));
              cache.set(key, { svg: d.svg, name: m.name, prompt: m.prompt });
            }
            return res.end(JSON.stringify(cache.get(key)));
          } catch (err) {
            return res.end(JSON.stringify({ svg: null, errors: [(err as Error).message] }));
          }
        }
        if (req.method !== 'POST' || !['/api/year', '/api/ending', '/api/edition', '/api/outcome', '/api/letters', '/api/reading', '/api/consequence', '/api/wise'].includes(req.url ?? '')) return next();
        let body = '';
        for await (const chunk of req) body += chunk;
        const key = req.url + body;
        try {
          if (!cache.has(key)) {
            const gen = await import('../gen/scenario.ts');
            const input = JSON.parse(body);
            const out = req.url === '/api/wise' ? await gen.generateWise(input) : req.url === '/api/reading' ? await gen.generateReading(input) : req.url === '/api/consequence' ? await gen.generateConsequence(input) : req.url === '/api/letters' ? await gen.generateLetters(input) : req.url === '/api/year' ? await gen.generateYear(input) : req.url === '/api/ending' ? await gen.generateEnding(input) : req.url === '/api/outcome' ? await gen.generateOutcome(input) : await gen.generateEdition(input);
            if ((out as { source: string }).source === 'generated') cache.set(key, out);
            else { res.setHeader('Content-Type', 'application/json'); return res.end(JSON.stringify(out)); }
          }
          res.setHeader('Content-Type', 'application/json');
          res.end(JSON.stringify(cache.get(key)));
        } catch (err) {
          res.statusCode = 500;
          res.end(JSON.stringify({ error: (err as Error).message }));
        }
      });
  };
  return {
    name: 'feuria-generator',
    configureServer(server) { install((fn) => server.middlewares.use(fn)); }, // npm run dev
    configurePreviewServer(server) { install((fn) => server.middlewares.use(fn), true); }, // npm start: the built page, with the same endpoints
  };
}

export default defineConfig({
  plugins: [generator()],
  // all three pages are built: the game, the logic canvas and the art check
  build: { outDir: '../../dist', emptyOutDir: true, rollupOptions: { input: { index: new URL('./index.html', import.meta.url).pathname, logic: new URL('./logic.html', import.meta.url).pathname, art: new URL('./art.html', import.meta.url).pathname } } },
  // a hosted copy is reached by the host's own name
  preview: { host: true, port: Number(process.env.PORT) || 4173, allowedHosts: true },
  server: { allowedHosts: true },
});

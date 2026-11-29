// The dev server also answers two requests of the page: the content of a year, and the text of an ending.
// Generation runs here, on the server, so the Gemini key never reaches the browser.
import { defineConfig } from 'vite';
import type { Plugin } from 'vite';
import { loadEnv } from '../gen/env.ts';

function generator(): Plugin {
  return {
    name: 'feuria-generator',
    configureServer(server) {
      loadEnv();
      const cache = new Map<string, unknown>();
      server.middlewares.use(async (req, res, next) => {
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
        if (req.method !== 'POST' || !['/api/year', '/api/ending', '/api/edition', '/api/outcome', '/api/letters', '/api/reading', '/api/consequence'].includes(req.url ?? '')) return next();
        let body = '';
        for await (const chunk of req) body += chunk;
        const key = req.url + body;
        try {
          if (!cache.has(key)) {
            const gen = await import('../gen/scenario.ts');
            const input = JSON.parse(body);
            const out = req.url === '/api/reading' ? await gen.generateReading(input) : req.url === '/api/consequence' ? await gen.generateConsequence(input) : req.url === '/api/letters' ? await gen.generateLetters(input) : req.url === '/api/year' ? await gen.generateYear(input) : req.url === '/api/ending' ? await gen.generateEnding(input) : req.url === '/api/outcome' ? await gen.generateOutcome(input) : await gen.generateEdition(input);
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
    },
  };
}

export default defineConfig({ plugins: [generator()] });

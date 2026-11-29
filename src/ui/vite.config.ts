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
          return res.end(JSON.stringify(checkAll()));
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
        if (req.method !== 'POST' || !['/api/year', '/api/ending', '/api/edition', '/api/outcome', '/api/letters'].includes(req.url ?? '')) return next();
        let body = '';
        for await (const chunk of req) body += chunk;
        const key = req.url + body;
        try {
          if (!cache.has(key)) {
            const gen = await import('../gen/scenario.ts');
            const input = JSON.parse(body);
            const out = req.url === '/api/letters' ? await gen.generateLetters(input) : req.url === '/api/year' ? await gen.generateYear(input) : req.url === '/api/ending' ? await gen.generateEnding(input) : req.url === '/api/outcome' ? await gen.generateOutcome(input) : await gen.generateEdition(input);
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

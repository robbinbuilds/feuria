// Tiny local server for the test UI. No dependencies.
// Serves web/ as is, and src/**/*.ts with the types stripped, so the browser runs the real engine and data file.
// Also the two things a browser must not do itself, because they need keys:
//   GET  /api/image?prompt=...  a lead image from F13's Espresso (cached in art-cache/), recoloured to ink
//   POST /api/lead              headline and article for an edition, written by Gemini, or the template
//   GET  /api/world?topic=...   the "In our world" card: a news item found by Tavily, or the checked fallback card
// Usage: npm run web   (then open http://localhost:5173)

import { createServer } from 'node:http';
import type { IncomingMessage } from 'node:http';
import { readFile } from 'node:fs/promises';
import { stripTypeScriptTypes } from 'node:module';
import { extname, join, normalize, sep } from 'node:path';
import { content } from '../src/game/content.ts';
import type { Edition } from '../src/game/engine.ts';
import { inkify } from '../src/news/ink.ts';
import { imagePrompts } from '../src/news/paper.ts';
import { writeLead } from '../src/news/writer.ts';
import { worldCard } from '../src/news/world.ts';
import type { WorldCard } from '../src/news/world.ts';
import { TRUSTED_SOURCES } from '../src/game/desk.ts';
import { getArt, ROOT as root, secret } from './services.ts';

const port = Number(process.env.PORT ?? 5173);
const allowed = [join(root, 'web') + sep, join(root, 'src') + sep];
const types: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.ts': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.json': 'application/json',
};
const knownPrompts = new Set(imagePrompts(content)); // only images the data file asks for are ever drawn

// One search per topic, then remembered: three hours for a found news item, five minutes for a fallback.
const worldCards = new Map<string, { card: WorldCard; until: number }>();

const readBody = async (req: IncomingMessage) => {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const c of req) { size += c.length; if (size > 200_000) throw new Error('too large'); chunks.push(c as Buffer); }
  return Buffer.concat(chunks).toString('utf8');
};

createServer(async (req, res) => {
  const send = (status: number, type: string, body: string | Buffer, cache = 'no-store') => {
    res.writeHead(status, { 'Content-Type': type, 'Cache-Control': cache });
    res.end(body);
  };
  try {
    const url = new URL(req.url ?? '/', 'http://localhost');
    const path = decodeURIComponent(url.pathname);

    if (path === '/api/image') {
      const prompt = url.searchParams.get('prompt') ?? '';
      if (!knownPrompts.has(prompt)) return send(404, 'text/plain', 'Unknown image');
      try {
        const { svg } = await getArt(prompt);
        return send(200, 'image/svg+xml', inkify(svg), 'max-age=3600');
      } catch (e) {
        return send(503, 'text/plain', `No image: ${(e as Error).message}`);
      }
    }
    if (path === '/api/world') {
      const topic = content.desk?.find((t) => t.id === url.searchParams.get('topic'));
      if (!topic) return send(404, 'text/plain', 'Unknown topic');
      const known = worldCards.get(topic.id);
      if (known && known.until > Date.now()) return send(200, 'application/json', JSON.stringify(known.card));
      const card = await worldCard(topic, { tavilyKey: secret('TAVILY_API_KEY'), geminiKey: secret('GEMINI_API_KEY'), geminiModel: secret('GEMINI_MODEL') || undefined, sources: TRUSTED_SOURCES });
      worldCards.set(topic.id, { card, until: Date.now() + (card.news?.via === 'tavily' ? 3 * 3600_000 : 5 * 60_000) });
      return send(200, 'application/json', JSON.stringify(card));
    }
    if (path === '/api/lead' && req.method === 'POST') {
      const edition = JSON.parse(await readBody(req)) as Edition;
      const lead = await writeLead(edition, content, { apiKey: secret('GEMINI_API_KEY'), model: secret('GEMINI_MODEL') || undefined });
      return send(200, 'application/json', JSON.stringify(lead));
    }

    const file = normalize(join(root, path === '/' ? 'web/index.html' : path.slice(1)));
    if (!allowed.some((dir) => file.startsWith(dir))) throw new Error('outside web/ and src/');
    const ext = extname(file);
    let body: string | Buffer = await readFile(file);
    if (ext === '.ts') body = stripTypeScriptTypes(body.toString('utf8'));
    send(200, types[ext] ?? 'application/octet-stream', body);
  } catch {
    send(404, 'text/plain', 'Not found');
  }
}).listen(port, '127.0.0.1', () => console.log(`Feuria test UI: http://localhost:${port}`));

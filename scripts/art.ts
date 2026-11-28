// Draws every lead image the newspaper can need, once, and keeps them in art-cache/.
// Run this while the Espresso key is valid; afterwards the game needs no key for images.
// Usage: npm run art

import { existsSync } from 'node:fs';
import { content } from '../src/game/content.ts';
import { imagePrompts } from '../src/news/paper.ts';
import { artFile, getArt, secret } from './services.ts';

const prompts = imagePrompts(content);
const missing = prompts.filter((p) => !existsSync(artFile(p)));
console.log(`${prompts.length} lead images in the data file, ${prompts.length - missing.length} already drawn.`);
if (missing.length && !secret('ESPRESSO_API_KEY')) { console.error('ESPRESSO_API_KEY is not set (environment or .env).'); process.exit(2); }

let failed = 0;
await Promise.all(missing.map(async (prompt) => {
  const t0 = Date.now();
  try {
    await getArt(prompt);
    console.log(`  drawn in ${((Date.now() - t0) / 1000).toFixed(0).padStart(3)} s  ${prompt}`);
  } catch (e) {
    failed++;
    console.log(`  FAILED            ${prompt}: ${(e as Error).message}`);
  }
}));
console.log(failed ? `${failed} failed.` : 'All lead images are in art-cache/.');
process.exit(failed ? 1 : 0);

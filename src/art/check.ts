// npm run art:check
// Compares the files in src/ui/public/art with the long list of the art brief.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { assets, checkSvg } from './manifest.ts';

export const ART_DIR = new URL('../ui/public/art/', import.meta.url).pathname;

export function checkAll() {
  const files = existsSync(ART_DIR) ? readdirSync(ART_DIR).filter((f) => f.toLowerCase().endsWith('.svg')) : [];
  const checked = files.map((f) => checkSvg(f.replace(/\.svg$/i, ''), readFileSync(ART_DIR + f, 'utf8')));
  const have = new Set(checked.map((c) => c.name));
  return { checked, missing: assets.filter((a) => !have.has(a.name)).map((a) => a.name), expected: assets.length };
}

if (process.argv[1]?.endsWith('check.ts')) {
  const r = checkAll();
  const bad = r.checked.filter((c) => c.problems.length);
  console.log(`\n${r.checked.filter((c) => c.known).length} of ${r.expected} pictures are there. ${bad.length} with remarks.\n`);
  for (const c of bad) console.log(`${c.name}.svg\n   ${c.problems.join('\n   ')}`);
  if (process.argv.includes('--missing')) console.log('\nStill missing:\n   ' + r.missing.join('\n   '));
  else console.log(`\n${r.missing.length} still missing (add --missing to list them).`);
}

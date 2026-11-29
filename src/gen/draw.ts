// A drawing made while the game is played: Espresso draws one object, and it is turned into Feuria pixel art.
// What is drawn is decided by a short description that the text generator wrote; the description is checked like any other text.
import { drawObject, hasEspressoKey } from './espresso.ts';
import { pixelize } from './pixelize.ts';
import { modernWords, realNames } from './scenario.ts';

export interface DrawRequest { prompt: string; w: number; h: number; ink?: boolean; colours?: number }
export async function drawPixel(req: DrawRequest): Promise<{ svg: string | null; source: 'generated' | 'sample'; errors: string[]; ms?: number }> {
  const prompt = String(req.prompt ?? '').replace(/\s+/g, ' ').trim().replace(/\.$/, '');
  const w = Math.max(8, Math.min(160, Math.round(Number(req.w) || 32))), h = Math.max(8, Math.min(120, Math.round(Number(req.h) || 32)));
  const errors = [
    ...(prompt.length < 8 || prompt.length > 160 ? ['the description is too short or too long'] : []),
    ...realNames(prompt).map((r) => `real-world word: ${r}`), ...modernWords(prompt).map((r) => `modern word: ${r}`),
    ...(hasEspressoKey() ? [] : ['ESPRESSO_API_KEY is not set']),
  ];
  if (errors.length) return { svg: null, source: 'sample', errors };
  try {
    // Espresso draws one subject well and a whole scene badly, so it is always asked for one thing, plainly drawn.
    // Kept short: Teo's tests show that long style instructions do not make it through, and that the style belongs to our own code.
    const { svg, ms } = await drawObject(`${prompt}. One single subject, shown whole, with few large flat shapes. No background, no text.`);
    return { svg: pixelize(svg, { w, h, ink: !!req.ink, colours: req.colours, trim: !!req.ink }), source: 'generated', errors: [], ms };
  } catch (err) {
    return { svg: null, source: 'sample', errors: [(err as Error).message] };
  }
}

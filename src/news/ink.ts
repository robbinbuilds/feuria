// Recolours an F13 Espresso drawing to ink: every fill becomes the same ink colour, and how dark the
// original colour was becomes how dense the ink is. Pure string work, no dependencies.

const SHAPE = /<(path|rect|circle|ellipse|polygon|polyline)\b[^>]*>/g;
const FILL = /\sfill\s*=\s*"(#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?)"/;

/** Perceived lightness of a hex colour, 0 (black) to 1 (white). */
export function lightness(hex: string): number {
  let h = hex.replace('#', '');
  if (h.length === 3) h = h.split('').map((c) => c + c).join('');
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

/** Ink density for an original colour: dark colours print solid, light colours print as a faint wash. */
export function inkDensity(hex: string): number {
  const d = 0.08 + 0.92 * Math.pow(1 - lightness(hex), 0.85);
  return Math.round(Math.min(1, Math.max(0.05, d)) * 100) / 100;
}

export function inkify(svg: string, ink = '#2b2118'): string {
  return svg
    .replace(/<script\b[\s\S]*?<\/script>/gi, '')
    .replace(SHAPE, (tag) => tag.replace(FILL, (_m, hex: string) => ` fill="${ink}" fill-opacity="${inkDensity(hex)}"`));
}

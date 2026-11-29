// The art check page: which pictures of the long list are there, what is wrong with them,
// and whether the layers of the world view line up. Put the SVG files in src/ui/public/art and reload.
import { SEASONS, assets } from '../art/manifest.ts';
import { drawMap } from './mapview.ts';
import type { Side, WorldParam } from '../engine/types.ts';
import type { Checked } from '../art/manifest.ts';
import { WORLD_PARAMS } from '../engine/types.ts';
import { names } from '../names.ts';

const app = document.getElementById('app')!;
const report: { checked: Checked[]; missing: string[]; expected: number } = await fetch('/api/art').then((r) => r.json()).catch(() => ({ checked: [], missing: assets.map((a) => a.name), expected: assets.length }));
const have = new Map(report.checked.map((c) => [c.name, c]));
const url = (name: string) => `/art/${name}.svg`;

const view: Record<string, string> = { season: 'summer', ambio: 'none', ameron: 'no', qinara: 'no' };
for (const p of WORLD_PARAMS) view[p] = 'balance';

function world(): string {
  const red: Partial<Record<WorldParam, Side>> = {};
  for (const p of WORLD_PARAMS) if (view[p] !== 'balance') red[p] = view[p] as Side;
  return `<div class="world">${drawMap({ season: view.season, red, ambio: view.ambio as 'none' | 'some' | 'ready', presence: view.ameron === 'yes' || view.qinara === 'yes' }, (n) => have.has(n))}</div>`;
}
const select = (key: string, label: string, options: string[]) =>
  `<label>${label}<select data-key="${key}">${options.map((o) => `<option ${view[key] === o ? 'selected' : ''}>${o}</option>`).join('')}</select></label>`;

function render(): void {
  const present = report.checked.filter((c) => c.known).length;
  const remarks = report.checked.filter((c) => c.problems.length);
  const groups = [...new Set(assets.map((a) => a.group))];
  app.innerHTML = `<h1>Feuria art check</h1>
    <p class="muted">Put the SVG files in <code>src/ui/public/art</code> and reload. Names and sizes come from the long list in the art brief.</p>
    <div class="panel"><b class="${present === report.expected ? 'good' : ''}">${present} of ${report.expected} pictures are there.</b>
      ${remarks.length ? `<span class="bad">${remarks.length} with remarks:</span><ul>${remarks.map((c) => `<li><b>${c.name}.svg</b>: ${c.problems.join('; ')}</li>`).join('')}</ul>` : ' No remarks.'}</div>
    <h2>The map, put together</h2>
    <div class="panel"><div class="controls">${select('season', 'Season', [...SEASONS])}
      ${WORLD_PARAMS.map((p) => select(p, names.params[p], ['balance', 'low', 'high'])).join('')}
      ${select('ambio', names.params.ambio, ['none', 'some', 'ready'])}${select('ameron', `${names.rivals.ameron} and ${names.rivals.qinara} closing in`, ['no', 'yes'])}</div>
      ${world()}<p class="muted" style="margin:8px 0 0">The map is built from the pieces below, placed by src/art/scene.ts. A parameter in the red puts its picture on its own spot and takes the place of what stood there.</p></div>
    ${groups.map((g) => {
      const list = assets.filter((a) => a.group === g);
      return `<h2>${g} (${list.filter((a) => have.has(a.name)).length} of ${list.length})</h2><div class="grid">${list.map((a) => {
        const scale = Math.max(1, Math.min(4, Math.floor(240 / a.w)));
        const c = have.get(a.name);
        return `<figure><div class="cell ${c ? '' : 'missing'}" style="width:${a.w * scale}px;height:${a.h * scale}px">${c ? `<img src="${url(a.name)}" alt="">` : ''}</div>
          <figcaption class="${c?.problems.length ? 'bad' : c ? '' : 'muted'}">${a.name} · ${a.w}×${a.h}${c ? '' : ' · missing'}</figcaption></figure>`;
      }).join('')}</div>`;
    }).join('')}`;
}
app.addEventListener('change', (ev) => {
  const el = ev.target as HTMLSelectElement;
  if (el.dataset.key) { view[el.dataset.key] = el.value; render(); }
});
render();

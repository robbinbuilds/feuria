// Placeholder content for all four years. It has the shape of real content and none of its meaning:
// it exists so the structure can be played and simulated before anything is generated.
// It goes through the same validator as generated content will.
import { WORLD_PARAMS } from '../engine/types.ts';
import type {
  AmbitionContent, CrisisContent, CrisisKey, Effect, ScenarioContext, Size, TaskContent, TurningPointContent, WorldParam, YearContent,
} from '../engine/types.ts';
import { names } from '../names.ts';

const P = names.params;
const zonesList = Object.values(names.terrazones);

// Symptoms per main task and tasks per side quest, as drawn on the decision map.
const SHAPE = [
  { symptoms: [3, 4], side: 2 },
  { symptoms: [5, 3], side: 1 },
  { symptoms: [3, 3], side: 2 },
  { symptoms: [4, 3], side: 1 },
];
// Placeholder domains. The fourth is still open in the document.
const DOMAINS: { domain: string; develops: WorldParam }[] = [
  { domain: 'innovation', develops: 'aether' },
  { domain: 'energy and competitiveness', develops: 'orbs' },
  { domain: 'security and fewer dependencies', develops: 'independence' },
  { domain: 'fourth domain (still open)', develops: 'unity' },
];

const eff = (param: WorldParam, dir: 'up' | 'down', size: Size): Effect => ({ param, dir, size });

export function placeholderYear(ctx: ScenarioContext): YearContent {
  const y = ctx.year;
  const shape = SHAPE[y - 1];
  let n = y * 5; // rotates through the parameters so that no single one carries every cost
  const next = (): WorldParam => WORLD_PARAMS[n++ % WORLD_PARAMS.length];
  const sizes: Size[] = ['small', 'medium', 'medium', 'small', 'large'];
  const nextSize = (): Size => sizes[n % sizes.length];

  const symptom = (id: string, title: string): TaskContent => {
    const cost = eff(next(), 'down', nextSize());
    const gain = eff(next(), 'up', 'small');
    return {
      id, title, text: 'A Feurian brings a problem (placeholder).',
      answers: [
        { id: 'a', label: 'Help the main task', effects: [cost], progress: 'adds' },
        { id: 'b', label: 'Protect a parameter', effects: [gain], progress: 'takes' },
      ],
    };
  };
  const tradeOff = (id: string, title: string, helps?: WorldParam): TaskContent => {
    const a = [eff(helps ?? next(), 'up', 'medium'), eff(next(), 'down', 'small')];
    const b = [eff(next(), 'up', 'small'), eff(next(), 'down', 'small')];
    return {
      id, title, text: 'A Feurian brings a problem (placeholder).',
      answers: [
        { id: 'a', label: 'Answer one', effects: a },
        { id: 'b', label: 'Answer two', effects: b },
      ],
    };
  };
  const ambition = (id: string, label: string): AmbitionContent => ({
    id, person: `An ambitious ${names.inhabitant} (${label})`, idea: 'A bold idea (placeholder).',
    successEffects: n++ % 2 === 0 ? [eff('aether', 'up', 'small')] : [], recklessDamage: next(),
  });

  const mainTasks = [0, 1].map((i) => ({
    id: `m${i + 1}`,
    title: `Main task ${i + 1} of year ${y} (placeholder)`,
    text: `A problem in the domain of ${DOMAINS[y - 1].domain}.`,
    terrazones: [zonesList[(y + i) % zonesList.length]],
    ifItSucceeds: 'The problem is contained (placeholder).',
    symptoms: Array.from({ length: shape.symptoms[i] }, (_, j) => symptom(`m${i + 1}s${j + 1}`, `Symptom ${j + 1} of main task ${i + 1}`)),
  })) as YearContent['mainTasks'];

  const d = DOMAINS[y - 1];
  const turningPoint: TurningPointContent = {
    id: `tp${y}`, domain: d.domain, title: `Turning point ${y} (placeholder)`,
    text: `A moment for all of ${names.world}, in the domain of ${d.domain}.`,
    bold: { label: `Bold: develop ${P[d.develops]} strongly`, effects: [eff(d.develops, 'up', 'large')] },
    safe: [
      { id: 's1', label: 'Safe, variant 1', effects: [eff('orbs', 'up', 'medium'), eff('independence', 'down', 'small')] },
      { id: 's2', label: 'Safe, variant 2', effects: [eff('people', 'up', 'medium'), eff('aether', 'down', 'small')] },
    ],
  };

  const crises = {} as Record<CrisisKey, CrisisContent>;
  for (const p of WORLD_PARAMS)
    for (const side of ['low', 'high'] as const)
      crises[`${p}:${side}`] = {
        title: `Crisis: ${P[p]} is too ${side} (placeholder)`,
        text: `${P[p]} has entered its red zone.`,
        tasks: [1, 2].map((k) => tradeOff(`${p}-${side}-${k}`, `Crisis task ${k}: ${P[p]} too ${side}`)),
      };

  return {
    year: y,
    mainTasks,
    sideQuests: [{ id: 'side1', title: `Side quest of year ${y} (placeholder)`, tasks: Array.from({ length: shape.side }, (_, j) => tradeOff(`side1t${j + 1}`, `Side quest task ${j + 1}`)) }],
    ambitions: [1, 2, 3].map((k) => ambition(`amb${k}`, `placeholder ${k}`)),
    highRisk: y > 1 ? ambition('high', 'high-risk placeholder') : undefined,
    turningPoint,
    crises,
  };
}

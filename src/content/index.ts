// Which content a year is played with. Step 4 replaces this with generated scenarios.
import type { ScenarioContext, YearContent } from '../engine/types.ts';
import { placeholderYear } from './placeholder.ts';
import { names } from '../names.ts';
import { year1 } from './year1.ts';
import { laterYears } from './years.ts';

export function yearContent(ctx: ScenarioContext): YearContent {
  if (ctx.year === 1) return year1();
  return laterYears[ctx.year - 2]?.(ctx) ?? placeholderYear(ctx);
}

// The opening, shown before the first year. Who the player is, is still open in the document: this is provisional.
const P = names.params;
export const briefing = {
  title: `Welcome to ${names.world}`,
  paragraphs: [
    `Welcome to ${names.world}. Our people live in ${names.zones}, and every ${names.zone} runs on ${P.orbs.toLowerCase()}. They keep the fields green, the homes warm and the people safe. For centuries we made our own. But the world changed.`,
    `A new craft arrived: ${P.aether.toLowerCase()}. Those who master it make ${P.orbs.toLowerCase()} faster than ever before. The great powers beyond our borders, ${names.rivals.ameron} and ${names.rivals.qinara}, had the ${P.ambio.toLowerCase()} to chase it. We did not. ${names.terrazones.franiona} is already low on ${P.orbs.toLowerCase()}. Others will follow.`,
    `We do not ask you to make us rich, or to win a race. We ask for balance: land that stays healthy, homes that stay warm, ${names.zones} that hold together, and a ${names.world} that does not depend on others. But standing still will not keep it. Every season we wait, we fall a little further behind.`,
    `You have four years. Each season, ${names.inhabitants} will bring you their troubles, and you will not have time for all of them. Once a year comes a decision for all of ${names.world}.`,
    `Why you? Because the Wise sent for you. They say there is another world beside ours, close as a reflection, whose lands face troubles much like our own. You come from there. You have seen these troubles before, and you see in ours what we no longer can.`,
    'Will you help us?',
  ],
  accept: 'I will help',
};


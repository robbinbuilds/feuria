// What is told about each land when the player asks. Written by hand, and vague on purpose:
// half-remembered, second-hand, and never naming anything from our world. The player is meant to wonder.
import { names as N } from '../names.ts';

const Z = N.terrazones;
const a = N.params.aether.toLowerCase();

export const lore: Record<string, { title: string; paragraphs: string[] }> = {
  hartmark: {
    title: Z.hartmark,
    paragraphs: [
      `The old songs say ${Z.hartmark} was many small holds before it was one, and that it has been broken and mended more than once. Nobody agrees on how.`,
      `What is certain is the stables. For as long as anyone can remember its ${N.things.drakes} have pulled the wagons of half the known world, and people set their clocks by ${Z.hartmark}'s makers.`,
      `It is said that ${Z.hartmark} does not like to owe, and does not like to be the first to speak. The elders say there are reasons. They do not say what they are.`,
    ],
  },
  franiona: {
    title: Z.franiona,
    paragraphs: [
      `${Z.franiona} remembers being great, though the stories differ on when. Its people will tell you it once lit the lamps of the world, and that others have been reading by that light ever since.`,
      `It is a land of fields, long tables and longer arguments. They say a ${Z.franiona} farmer will stand in the road for an idea, and has.`,
      `The chests of ${Z.franiona} were deep once. Its stewards do not like to be asked how deep they are now.`,
    ],
  },
  lowmere: {
    title: Z.lowmere,
    paragraphs: [
      `${Z.lowmere} is less one land than many: the cold north with its long coast, the islands in the west that have always kept a little apart, the warm south where the oldest stones stand, and the marches in the east.`,
      `Each part tells the history differently, and each is sure the others have it wrong. The weavers say that is what holds the cloth together.`,
      `The oldest academy stands here. Nobody remembers who founded it, or what it was for.`,
    ],
  },
  ameron: {
    title: N.rivals.ameron,
    paragraphs: [
      `Across the western water. Some say the first people of ${N.rivals.ameron} were ${N.inhabitants} who sailed away long ago and did not look back. ${N.rivals.ameron} tells it differently.`,
      `Young, loud and sure of itself, say the old. Generous, say those it has helped. Both agree that nothing from ${N.rivals.ameron} is free.`,
      `It learned ${a} first, or took it furthest. The accounts differ.`,
    ],
  },
  qinara: {
    title: N.rivals.qinara,
    paragraphs: [
      `Beyond the eastern water, and older than anyone's records. Travellers say it slept for a long age and woke hungry.`,
      `It makes more of everything than anyone else, faster and for less. Nobody is quite sure how.`,
      `${N.rivals.qinara} does not explain itself. It counts.`,
    ],
  },
};

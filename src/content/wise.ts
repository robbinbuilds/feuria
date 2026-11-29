// Notes from the Wise: the only voice in Feuria that knows where the outsider comes from.
// One note opens each year, each a little plainer than the last, so the player half realises, then realises, that Feuria
// is their own world under other names. The last note is printed in the final edition of the paper.
// Written by hand. No real-world name is ever used, not even here: the player makes the last step alone.
import { names as N } from '../names.ts';

const Z = N.terrazones, R = N.rivals, T = N.things;
const a = N.params.aether.toLowerCase();

export const wiseNotes: Record<number, string[]> = {
  1: [
    `Outsider, a word before you begin. We sent for you because the troubles here will not be new to you.`,
    `Where you come from, the ${T.drakes} have wheels, and the cheap tireless ${T.hollows} are built far to the east. Watch which of them wins in ${Z.hartmark}. You have seen this race before.`,
  ],
  2: [
    `In your world too, the ${T.ember} that warms the hearths comes from far away, through narrow waters held by others. One winter it nearly stopped coming, and the price of warmth tripled.`,
    `When the cold comes to ${N.world}, ask yourself what your own people did. Then ask whether it was enough.`,
  ],
  3: [
    `You have met ${R.ameron} and ${R.qinara} by now. Do they remind you of anyone?`,
    `One across the western ocean that offers its soldiers and rents out its tools. One in the east that holds the stones every new tool needs, and makes everything cheaper than anyone else. In your world they have other names. You know them.`,
  ],
  4: [
    `Look at the map once more. A land of makers that does not like to owe. A land that once lit the lamps of the world and now cannot fill its chests. And many smaller lands, holding everything else together.`,
    `At home there are twenty-seven of them. They argue, they share one purse badly, and every few years one of them asks whether it would be better off alone. Now you know where you are.`,
  ],
};

export const wiseFarewell: { title: string; paragraphs: string[] } = {
  title: 'A last note from the Wise',
  paragraphs: [
    `You may go home now. You will find it is the same place.`,
    `We gave it other names so that you would look at it without the old quarrels. ${N.world} is the land you live in, and its ${N.zones} are its countries. Its orbs are your money, its ${a} the new thinking machines everyone is racing to build, its ${T.ember} your gas and oil. ${R.ameron} and ${R.qinara} are the two great powers you already know.`,
    `Ambio is the one thing we did not have to rename: a people's will to dare together. What you did here, you can do there.`,
  ],
};

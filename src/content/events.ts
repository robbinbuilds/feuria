// Events: things that happen in Feuria whether or not the player was looking. Written by hand, like the crises.
// Each one arrives as a single urgent letter that waits one season. Chance decides what happens; the player decides what it costs.
// Some are plain bad luck, some are the player's own earlier choices coming back. Effects are labels from the fixed table.
import type { Effect, EventContent, ScenarioContext, TaskContent, WorldParam } from '../engine/types.ts';
import { names as N } from '../names.ts';
import { down, task, up } from './year1.ts';
import type { Ans } from './year1.ts';

const P = N.people;
const Z = N.terrazones;
const T = N.things;
const AM = N.rivals.ameron;
const QI = N.rivals.qinara;

const event = (id: string, weak: WorldParam | undefined, title: string, text: string, ignoredText: string, ignored: Effect[], letter: TaskContent): EventContent =>
  ({ id, weak, title, text, ignoredText, ignored, task: letter });
const letter = (id: string, from: string, title: string, text: string, a: Ans, b: Ans) => task(`${id}-letter`, from, title, text, a, b);

export function events(ctx?: ScenarioContext): EventContent[] {
  const out: EventContent[] = [
    event('tolls', 'independence', `${AM} doubles its harbour tolls`, `Every cart of Feurian goods that lands in ${AM} now pays twice what it did last season.`,
      `Nobody answered ${AM}'s tolls. The traders paid, and learned who sets the price.`, [down('independence', 'm'), down('orbs', 's')],
      letter('tolls', `${P.rurik}, toll keeper`, `${AM} has doubled its tolls`,
        `${AM} doubled its tolls overnight. No warning, no reason given. Our traders are standing on the quay asking me what ${N.world} will do.`,
        [`Raise our own tolls on ${AM}'s goods`, [down('orbs', 'm')]], ['Pay, and ask them kindly to reconsider', [down('independence', 'm')]])),
    event('cheap-hollows', 'orbs', `${QI} sells ${T.hollows} for less than they cost to make`, `Shiploads of ${T.hollows} from ${QI} are landing at a price no Feurian workshop can meet.`,
      'The cheap Hollows kept landing. Three workshops closed before the season was out.', [down('orbs', 'm'), down('aether', 's')],
      letter('cheap-hollows', `${P.garrick}, master of the Guild of smiths`, `Nobody can match ${QI}'s price`,
        `${QI} sells its ${T.hollows} for less than I pay for the iron. They can lose orbs for years. My smiths cannot.`,
        ['Put a toll on them at the harbour', [down('people', 'm')]], [`Let them in: cheap ${T.hollows} for everyone`, [down('independence', 'm')]])),
    event('dry-summer', 'roots', 'The rains have failed', `The fields of ${Z.franiona} are cracked, and the granaries are half full at best.`,
      'No word came from the Council. The villages shared what they had, and it was not enough.', [down('people', 'm'), down('roots', 's')],
      letter('dry-summer', `${P.nan}, village elder`, 'The granaries are half empty',
        'No rain since the thaw. We have grain until midwinter, not a day longer. What do I tell the valley?',
        [`Buy grain from ${AM}, at ${AM}'s price`, [down('independence', 'm')]], ['Open the common stores and ration', [down('orbs', 's'), down('people', 's')]])),
    event('drake-sickness', 'roots', `A sickness among the ${T.drakes}`, `A coughing sickness is passing from stable to stable in ${Z.hartmark}.`,
      'The sickness ran its course unchecked. One stable in four stands empty.', [down('orbs', 'm'), down('people', 's')],
      letter('drake-sickness', `${P.brenna}, breeder`, 'The cough is in my stable',
        `It started with one ${T.drake}. Now it is nine. If the sick herds are not put down this week, it will be every stable in ${Z.hartmark}.`,
        ['Put the sick herds down, and pay the breeders', [down('orbs', 'm')]], ['Let each stable decide for itself', [down('roots', 'm')]])),
    event('ember-road', 'independence', `The eastern ${T.ember} road is closed`, `The seller beyond the eastern marches has shut the road that brought half of ${N.world}'s ${T.ember}.`,
      'The road stayed closed and nothing was decided. The hearths burned low all season.', [down('people', 'm'), down('orbs', 's')],
      letter('ember-road', `${P.tamsin}, ${T.ember} trader`, `Half our ${T.ember} came by that road`,
        `The eastern road is shut, and with it half our ${T.ember}. ${AM} will sell us theirs by ship, at three times the price.`,
        [`Buy ${AM}'s ${T.ember}, whatever it costs`, [down('orbs', 'm')]], ['Ask every home to burn less this season', [down('people', 'm')]])),
    event('dark-leyline', 'aether', `A ${T.leyline} goes dark`, `The oldest ${T.leyline} failed in the night. Two towns woke without light.`,
      'The line stayed dark. People made do with candles, and remembered who left them to it.', [down('aether', 'm'), down('people', 's')],
      letter('dark-leyline', `${P.keth}, tinkerer`, 'The old line has failed',
        `The line was built by our grandmothers and never renewed. I can mend it with parts from ${QI} by next week, or with our own by spring.`,
        [`Mend it now, with ${QI}'s parts`, [down('independence', 'm')]], ['Mend it ourselves, however long it takes', [down('orbs', 's'), down('people', 's')]])),
    event('closed-road', 'unity', `${Z.hartmark} closes its road`, `${Z.hartmark} has put a gate across the high road and turns back carts from ${Z.franiona}.`,
      `The gate stayed. ${Z.franiona} has put up one of its own.`, [down('unity', 'm')],
      letter('closed-road', `${P.ilse}, steward of ${Z.franiona}`, 'Our carts are turned back',
        `${Z.hartmark} says our grain is too cheap and has shut the high road to it. We are one ${N.world}, or we are not.`,
        [`Order ${Z.hartmark} to open the road`, [down('people', 's'), down('orbs', 's')]], [`Let each ${N.zone} guard its own gate`, [down('unity', 'm')]])),
    event('march', 'people', 'Stablehands march on the Council', `A long line of stablehands is walking to the Council, and it grows in every village.`,
      'The marchers found the doors shut. They went home angrier than they came.', [down('people', 'm'), down('unity', 's')],
      letter('march', `${P.dunmar}, stablehand`, 'We are at your door',
        'We are two thousand, and we have walked four days. We want to hear from you what becomes of us. Not from a clerk.',
        ['Meet them, and promise orbs for the lean months', [down('orbs', 'm')]], ['Keep the road clear and the doors shut', [down('people', 'm')]])),
    event('fleet-price', 'independence', `${AM} names a price for its ships`, `For a lifetime ${AM}'s ships have watched the Feurian coast. Now ${AM} wants paying for it.`,
      `No answer was sent. ${AM}'s ships stayed, and ${AM} now decides what they are there for.`, [down('independence', 'm')],
      letter('fleet-price', `Captain ${P.aldric}`, `${AM} wants paying for its watch`,
        `${AM}'s admiral says it plainly: pay for the watch, or the ships sail home. We have eleven ships of our own. Four can leave harbour.`,
        [`Pay ${AM} what it asks`, [down('orbs', 'm')]], ['Start building a watch of our own', [down('orbs', 's'), down('people', 's')]])),
    event('flood', 'roots', `The river has broken its banks in ${Z.lowmere}`, `Three villages in ${Z.lowmere} stand under water, and the looms with them.`,
      `${Z.lowmere} dug itself out alone. It has not forgotten who watched.`, [down('people', 'm'), down('unity', 's')],
      letter('flood', `${P.wenna}, weaver of ${Z.lowmere}`, 'The looms are under water',
        `The water came in the night. We need hands and orbs now. ${Z.hartmark} says floods are ${Z.lowmere}'s own business.`,
        [`Every ${N.zone} pays to rebuild`, [down('orbs', 'm')]], [`${Z.lowmere} mends what is ${Z.lowmere}'s`, [down('unity', 'm')]])),
    event('old-debt', 'orbs', `${QI}'s lenders call in an old debt`, `A loan taken a generation ago has fallen due, and ${QI}'s lenders will not wait.`,
      `The debt went unanswered. ${QI}'s lenders took what the old contract allowed them.`, [down('orbs', 'm'), down('independence', 's')],
      letter('old-debt', `${P.edda}, keeper of the treasury`, 'A debt older than both of us',
        `The contract is sixty years old and perfectly clear. ${QI} wants its orbs this season, or a share in the south harbour.`,
        ['Pay it from the chests', [down('orbs', 'm')]], ['Give them the share in the harbour', [down('independence', 'm')]])),
    event('masters-leave', 'aether', `${AM} courts the masters of the ${N.places.academy}`, `${AM} has offered the best masters of the ${N.places.academy} three times their pay.`,
      'Nobody made the masters an offer. Four of them sailed with the spring tide.', [down('aether', 'm')],
      letter('masters-leave', `${P.odalys}, master at the ${N.places.academy}`, 'They offer three times my pay',
        `${AM} offers three times my pay, a workshop and twenty apprentices. I would rather stay. Give me a reason I can tell the others.`,
        ['Match what they offer', [down('orbs', 'm')]], ['Let them go, and train new masters', [down('aether', 'm')]])),
    event('pamphlets', 'unity', 'Pamphlets nobody signed', `Pamphlets are passing from hand to hand, telling each ${N.zone} that the others are robbing it.`,
      'The pamphlets went unanswered, and a good many came to believe them.', [down('unity', 's'), down('people', 's')],
      letter('pamphlets', `${P.mirel}, market keeper`, 'Nobody knows who prints them',
        'They are on every stall. Good paper, no name. The ink is not Feurian. People read them, and they look at their neighbours differently.',
        ['Forbid them and search the carts', [down('people', 'm')]], ['Answer every one of them in print', [down('orbs', 's'), down('unity', 's')]])),
  ];

  // Opportunities: they only come to a Feuria that dares. Nothing is lost by letting one pass, except the chance.
  const chance = (id: string, title: string, text: string, ignoredText: string, l: TaskContent): EventContent => ({ ...event(id, undefined, title, text, ignoredText, [], l), opportunity: true });
  out.push(
    chance('crystal-buyers', `${QI}'s buyers ask for Feurian ${T.crystal}`, `Word of Feurian work has crossed the sea: ${QI}'s buyers have come to buy, not to sell.`,
      `${QI}'s buyers waited a season for an answer, and sailed home.`,
      letter('crystal-buyers', `${P.tobren}, harbour master`, `They want our ${T.crystal}`,
        `Three ships from ${QI}, empty holds, full purses. They want Feurian ${T.crystal}, and they ask whether we would sell the cutting craft with it.`,
        ['Sell the finished work, under our own seal', [up('orbs', 'm')]], ['Sell the craft as well', [up('orbs', 'l'), down('independence', 'm')]])),
    chance('makers-return', `Feurian makers want to come home from ${AM}`, `Makers who left for ${AM} years ago write that ${N.world} is worth building in again.`,
      'The makers who wanted to come home heard nothing, and stayed where they were.',
      letter('makers-return', `${P.odalys}, master at the ${N.places.academy}`, 'My old pupils want to come home',
        `Eleven of my old pupils wrote this month. They hear ${N.world} dares again. They would come home tomorrow, if there were benches for them.`,
        ['Build them workshops', [down('orbs', 's'), up('aether', 'm')]], ['Welcome them home, and no more', [up('people', 's')]])),
    chance('common-chest', `The ${N.zones} propose a common chest`, `For the first time the stewards of all three ${N.zones} ask for the same thing.`,
      'The stewards waited for an answer. By the next season they no longer agreed.',
      letter('common-chest', `${P.halvard}, steward of ${Z.hartmark}`, 'One chest for the great works',
        `I never thought I would write this. ${Z.franiona}, ${Z.lowmere} and we have agreed: one chest, filled by all, for the works no ${N.zone} can pay for alone.`,
        ['One chest, for all three', [up('unity', 'm'), down('people', 's')]], [`Begin with two ${N.zones}, and see`, [up('unity', 's')]])),
    chance('new-leyline', `A Feurian design for a better ${T.leyline}`, `A workshop in ${Z.lowmere} has drawn a ${T.leyline} that loses half as much on the way.`,
      `The drawing lay unanswered. ${AM} has since bought it.`,
      letter('new-leyline', `${P.oswin}, line-wright`, 'It loses half as much',
        `It works on my bench. Built across ${N.world} it would carry twice the power for the same wind. I need orbs and a season, or I sell the drawing.`,
        ['Build it across all of Feuria', [down('orbs', 'm'), up('aether', 'm'), up('independence', 's')]], ['Build one line first, as a trial', [up('aether', 's')]])),
    chance('learn-from-us', `${AM} sends pupils, not buyers`, `${AM} asks to send its young smiths to learn in Feurian workshops.`,
      `${AM}'s request went unanswered, and was not repeated.`,
      letter('learn-from-us', `${P.hobb}, forester of the ${N.places.greywood}`, `${AM} wants to learn how we do it`,
        `${AM}'s envoy stood in my forest for a day. He says they cut theirs bare long ago, and asks whether we will teach them how we kept ours.`,
        ['Teach them, as equals', [up('independence', 'm')]], ['Teach them, and charge for it', [up('orbs', 'm')]])),
  );

  // The player's own earlier choices, coming back.
  const earlier = (ctx?.facts ?? []).filter((f) => f.year < (ctx?.year ?? 0));
  const backed = earlier.filter((f) => f.kind === 'ambition' && f.outcome === 'backed').at(-1);
  const sent = earlier.filter((f) => f.kind === 'ambition' && f.outcome === 'turnedAway').at(-1);
  if (backed?.kind === 'ambition') {
    const who = backed.person.split(',')[0];
    out.push(event('backed-returns', undefined, `${AM} wants to buy what ${who} built`, `What ${who} began with the Council's orbs has caught ${AM}'s eye.`,
      `No answer came. ${who} took ${AM}'s offer.`, [down('independence', 'm')],
      letter('backed-returns', backed.person, `${AM} has made me an offer`,
        `You backed me when nobody would. Now ${AM}'s buyers want all of it, and they offer more than I will earn in ten years. I need orbs to grow, or I must sell.`,
        [`Lend more, and keep it Feurian`, [down('orbs', 'm')]], [`Let ${AM} buy it`, [down('independence', 'm')]])));
  }
  if (sent?.kind === 'ambition') {
    const who = sent.person.split(',')[0];
    out.push(event('sent-returns', undefined, `${who} sells from ${AM} now`, `${who}, turned away by the Council, built the idea in ${AM}. It works.`,
      `Nobody decided anything. Feurians bought it anyway, one by one, at ${AM}'s price.`, [down('orbs', 's'), down('independence', 's')],
      letter('sent-returns', `${P.mirel}, market keeper`, `${who}'s work is on my stalls`,
        `Remember ${who}? You sent them away. The idea was built in ${AM}, and now it is sold back to us with ${AM}'s seal on it.`,
        [`Buy it, at ${AM}'s price`, [down('orbs', 'm')]], ['Do without it', [down('aether', 's'), down('people', 's')]])));
  }
  return out;
}

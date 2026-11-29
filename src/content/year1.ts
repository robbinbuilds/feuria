// Year 1, written by hand as a SAMPLE so the structure can be played and judged.
// It follows the Hartmark example from the document. It is not final content: step 4 replaces it with generated content.
// Every effect is a label from the fixed table. Every name comes from the names file.
import type { AmbitionContent, CrisisContent, CrisisKey, Effect, ProgressMove, Size, TaskContent, WorldParam, YearContent } from '../engine/types.ts';
import { names as N } from '../names.ts';
import { events } from './events.ts';

const P = N.people;
const Z = N.terrazones;
const A = N.params.aether.toLowerCase();
const SIZE = { s: 'small', m: 'medium', l: 'large' } as const;
export const up = (param: WorldParam, s: keyof typeof SIZE): Effect => ({ param, dir: 'up', size: SIZE[s] as Size });
export const down = (param: WorldParam, s: keyof typeof SIZE): Effect => ({ param, dir: 'down', size: SIZE[s] as Size });

export type Ans = [label: string, effects: Effect[], progress?: ProgressMove];
export const task = (id: string, from: string, title: string, text: string, a: Ans, b: Ans): TaskContent => ({
  id, from, title, text,
  answers: [
    { id: 'a', label: a[0], effects: a[1], progress: a[2] },
    { id: 'b', label: b[0], effects: b[1], progress: b[2] },
  ],
});
const crisis = (title: string, text: string, tasks: TaskContent[]): CrisisContent => ({ title, text, tasks });

export const crises: Record<CrisisKey, CrisisContent> = {
  'orbs:low': crisis('The orb stores are nearly empty', `Homes are going cold across the ${N.zones}.`, [
    task('orbs-low-1', `${P.edda}, keeper of the treasury`, 'The chests will not last the winter',
      `The chests will not last the winter. ${N.rivals.qinara}'s bankers offer orbs today, against our harbour tolls tomorrow. I need your word.`,
      [`Take ${N.rivals.qinara}'s loan`, [down('independence', 'm')]], ['Sell timber from the common forests', [down('roots', 'm')]]),
    task('orbs-low-2', `${P.rurik}, toll keeper`, 'People are burning their fences',
      'People are burning their fences for warmth. Someone has to decide who gets the orbs that are left.',
      [`Ration them equally in every ${N.zone}`, [down('people', 's')]], [`Let the richer ${N.zones} buy first`, [down('unity', 'm')]]),
  ]),
  'orbs:high': crisis(`${N.world} has grown comfortable`, 'The chests are full, and nobody sees a reason to try anything new.', [
    task('orbs-high-1', `${P.garrick}, master of the Guild of smiths`, 'Nobody wants to invent any more',
      'My apprentices no longer want to invent. Why risk it, they say, when the orbs come anyway?',
      ['Tax orbs that lie idle', [down('people', 's')]], ['Pay the guilds to send their best abroad to learn', [down('independence', 's')]]),
    task('orbs-high-2', `${P.ilse}, steward of ${Z.franiona}`, `${Z.franiona} saw none of this wealth`,
      `The chests of ${Z.hartmark} overflow. ${Z.franiona} saw none of it, and we notice.`,
      [`Share the surplus across the ${N.zones}`, [down('people', 's')]], [`Put it all into new ${A} works`, [down('roots', 's')]]),
  ]),
  'roots:low': crisis('The land is exhausted', `Fields give less every season, and ${N.inhabitants} are starting to leave.`, [
    task('roots-low-1', `${P.hobb}, forester of the ${N.places.greywood}`, 'The streams run grey',
      'The streams below the mines run grey and the birds are gone. If you want a forest next year, act now.',
      ['Close the mines for a season', [down('orbs', 'm')]], ['Move the villages off the worst land', [down('people', 'm')]]),
    task('roots-low-2', `${P.nan}, village elder`, 'Families are leaving the valleys',
      'Three families left our valley this month. The soil is tired and so are we.',
      ['Pay farmers to rest their fields', [down('orbs', 's')]], [`Bring in grain from ${N.rivals.ameron} while the land heals`, [down('independence', 'm')]]),
  ]),
  'roots:high': crisis('An untouched reserve', 'So much land is protected that nothing can be built.', [
    task('roots-high-1', `${P.garrick}, master of the Guild of smiths`, 'Not one acre to build on',
      'I have the smiths and the orbs for a new forge, and not one acre I am allowed to build on.',
      ['Open the old pastures to building', [down('people', 's')]], [`Let him build across the border, in ${N.rivals.qinara}`, [down('independence', 'm')]]),
    task('roots-high-2', `${P.hobb}, forester of the ${N.places.greywood}`, 'Even the road-menders are turned away',
      'The keepers of the reserve now turn away even the road-menders. The villages behind it are cut off.',
      [`Let roads through, against the wishes of ${Z.lowmere}`, [down('unity', 's')]], ['Keep the roads out and pay for the long way round', [down('orbs', 's')]]),
  ]),
  'aether:low': crisis(`${N.world} runs on outside tools`, `There is hardly a workshop left that makes its own ${A}.`, [
    task('aether-low-1', `${P.mirel}, market keeper`, 'No workshop can mend its own tools',
      `There is not a workshop left that can mend its own tools. Everything is sent across the sea to ${N.rivals.ameron}.`,
      ['Pay Feurian smiths to learn the craft from the start', [down('orbs', 'm')]], [`Hire masters from ${N.rivals.qinara} to teach it`, [down('independence', 'm')]]),
    task('aether-low-2', `${P.odalys}, rector of the ${N.places.academy}`, `The last ${A} teacher has gone`,
      `The Academy has no ${A} teacher left. The last one sailed on Tuesday.`,
      ['Close two old faculties to pay for a new one', [down('people', 's')]], [`Let ${N.rivals.ameron}'s guild run the faculty`, [down('independence', 's')]]),
  ]),
  'aether:high': crisis('Change is coming too fast', 'New works go up faster than anyone can ask what they do to the land.', [
    task('aether-high-1', `${P.hobb}, forester of the ${N.places.greywood}`, 'Nobody asked where the smoke goes',
      'The new forges went up before anyone asked where the smoke goes. The grass downwind has gone grey.',
      ['Halt new forges for a season', [down('orbs', 'm')]], ['Let them run, and move the herders away', [down('people', 'm')]]),
    task('aether-high-2', `${P.brenna}, drake breeder of ${Z.hartmark}`, 'A craft gone in one season',
      'My craft was gone in a single season. Nobody asked me. Nobody asked any of us.',
      ['Slow the new works so people can retrain', [down('independence', 's')]], ['Keep the pace and pay those left behind', [down('orbs', 's')]]),
  ]),
  'unity:low': crisis(`The ${N.zones} act alone`, `Each ${N.zone} looks after itself, and no bold decision can be carried together.`, [
    task('unity-low-1', `${P.halvard}, reeve of ${Z.hartmark}`, `${Z.hartmark} talks of going its own way`,
      `${Z.hartmark}'s moot talks of going its own way. I would rather it did not come to a vote.`,
      ['Buy their loyalty with orbs', [down('orbs', 'm')]], [`Give ${Z.hartmark} a louder voice than the others`, [down('people', 's')]]),
    task('unity-low-2', `${P.rurik}, toll keeper`, 'Wagons stand at the bridge',
      `${Z.hartmark} and ${Z.lowmere} are charging each other at the bridge again. Wagons have stood there for two days.`,
      [`Abolish the tolls, and the ${N.zones} lose the income`, [down('orbs', 's')]], ['Send guards to hold the bridge open', [down('people', 's')]]),
  ]),
  'unity:high': crisis('Rigid consensus', `Nothing is decided until every ${N.zone} agrees, so nothing is decided.`, [
    task('unity-high-1', `${P.tobren}, harbour master`, 'Six moots for one crane',
      'I asked for a new harbour crane in spring. Six moots must agree. Four have met.',
      ['Let a majority decide from now on', [down('people', 's')]], [`Let each ${N.zone} opt out of what it dislikes`, [down('independence', 's')]]),
    task('unity-high-2', `${P.wenna}, weaver of ${Z.lowmere}`, 'A year of waiting for one loom',
      'I waited a year for all the moots to approve one new loom. My buyers did not wait.',
      [`Pay for trials in one ${N.zone} at a time`, [down('orbs', 's')]], ['Shorten the moots by decree', [down('people', 's')]]),
  ]),
  'people:low': crisis(`Protests in every ${N.zone}`, `${N.inhabitants} no longer believe anyone is listening.`, [
    task('people-low-1', `Captain ${P.aldric}`, 'The squares are full',
      'Crowds fill the squares every evening. They are peaceful, for now. Tell me what to tell them.',
      ['Meet their leaders and pay what they ask', [down('orbs', 'm')]], [`Promise each ${N.zone} its own remedy`, [down('unity', 'm')]]),
    task('people-low-2', `${P.dunmar}, stablehand`, 'We want to be heard',
      'We do not want your orbs. We want to be asked before our lives are changed.',
      ['Give the villages a say over every new forge', [down('aether', 'm')]], ['Hold open moots in every village, and pay for them', [down('orbs', 's')]]),
  ]),
  'people:high': crisis('High expectations', `${N.inhabitants} now expect a yes to everything.`, [
    task('people-high-1', `${P.edda}, keeper of the treasury`, 'Everyone expects the Council to pay',
      'Everyone now expects the Council to pay for everything. I cannot keep saying yes.',
      [`Say no, plainly, and let the ${N.zones} argue`, [down('unity', 's')]], [`Borrow from ${N.rivals.qinara} to keep saying yes`, [down('independence', 'm')]]),
    task('people-high-2', `${P.nan}, village elder`, 'A festival every month',
      'They ask for a festival every month now. Last year one was enough.',
      ['Pay for them with timber from the forests', [down('roots', 's')]], ['Pay for them from the treasury', [down('orbs', 'm')]]),
  ]),
  'independence:low': crisis('Outsiders set the terms', `${N.rivals.ameron} and ${N.rivals.qinara} decide more of ${N.world}'s business than ${N.world} does.`, [
    task('independence-low-1', `${P.tobren}, harbour master`, `${N.rivals.ameron} decides which ships may dock`,
      `${N.rivals.ameron}'s envoy now tells me which ships may dock in my own harbour.`,
      ['Build a harbour guard of our own', [down('orbs', 'm')]], [`Ask ${N.rivals.qinara} to balance ${N.rivals.ameron}, though ${Z.hartmark} objects`, [down('unity', 's')]]),
    task('independence-low-2', `${P.mirel}, market keeper`, 'The rent doubled overnight',
      `${N.rivals.ameron} doubled the rent on its tools overnight. Every workshop pays, because there is nothing else.`,
      ['Pay, and start making our own', [down('orbs', 'm')]], ['Ration the tools between workshops', [down('people', 's')]]),
  ]),
  'independence:high': crisis(`${N.world} stands isolated`, 'No ships come, and nothing is sold abroad.', [
    task('independence-high-1', `${P.wenna}, weaver of ${Z.lowmere}`, 'Cloth rots in the storehouse',
      'Our cloth is the best there is, and it rots in the storehouse. No ships come any more.',
      ['Reopen trade on the terms of the middle realms', [down('people', 's')]], ['Buy the cloth with common orbs', [down('orbs', 's')]]),
    task('independence-high-2', `${P.oswin}, envoy`, 'Nobody answers our letters',
      'Nobody abroad answers my letters. We are not hated. We are forgotten.',
      [`Send gifts to ${N.rivals.ameron}'s court`, [down('orbs', 's')]], [`Open our markets to ${N.rivals.qinara}'s ${N.things.hollows}`, [down('people', 'm')]]),
  ]),
};

const ambitions: AmbitionContent[] = [
  {
    id: 'ysolde', person: `${P.ysolde} of ${Z.hartmark}`,
    idea: `I want to cross the old ${N.things.drake} stock with ${A} craft: a ${N.things.drake} that outworks any ${N.things.hollow}. Half of ${Z.hartmark} calls me mad. I need orbs and one season.`,
    ifSound: 'The breeders you ask say her first crossbreeds already pull twice the load. They think she is onto something.',
    ifReckless: 'The breeders you ask say her crossbreeds are sick, and that the sickness is spreading to the pastures.',
    worked: 'Her first crossbred drakes pull twice the load of a Hollow, and three stables have already asked for foals.',
        failed: 'The crossbreeds were strong, but the first winter was too hard for them and most of the foals were lost. The breeders say it was bad luck, not a bad idea.',
        wentWrong: 'Her crossbreeds fell sick, and the sickness spread from her paddock into the pastures and the streams around them.',
        successEffects: [up('aether', 's')], recklessDamage: 'roots',
  },
  {
    id: 'maud', person: `${P.maud} the ferrywoman`,
    idea: `Every ${N.zone} taxes my ferry differently. Let me bring the river towns into one league, and goods will move like water.`,
    ifSound: 'The river towns you ask have already agreed among themselves. They are only waiting for a sign.',
    ifReckless: `The upland ${N.zones} say her league would cut them out. They would not forgive it.`,
    worked: 'The river towns signed in a single afternoon. Goods now move from one end of the river to the other under one toll.',
        failed: "The towns were willing, but a spring flood took two ferries and the league's first season with them.",
        wentWrong: 'Her league left the upland terrazones outside it. They have closed their roads to the river towns in answer.',
        successEffects: [], recklessDamage: 'unity',
  },
  {
    id: 'sela', person: `${P.sela}, crystal cutter`,
    idea: `I can cut crystal fine enough for ${A} work. Nobody in ${N.world} has done it. Give me a furnace and I will be the first.`,
    ifSound: 'The smiths you ask say her cuts are the finest they have ever seen.',
    ifReckless: 'The smiths you ask say her furnace would swallow orbs without end, and she has never finished a cut.',
    worked: 'Her first cut crystal is as fine as anything from Qinara, and smiths are queuing at her door.',
        failed: 'Her cuts were true, but the furnace cracked in its third firing and there were no orbs left to build another.',
        wentWrong: 'Her furnace swallowed orbs without end. Three chests went into it before anyone saw she had never finished a cut.',
        successEffects: [up('aether', 's')], recklessDamage: 'orbs',
  },
];

export function year1(): YearContent {
  return {
    year: 1,
    intro: {
      title: `Year one: the stables of ${Z.hartmark}`,
      paragraphs: [
        `You arrive in ${Z.hartmark} with the first frost. For three hundred years its villages have lived from breeding ${N.things.drakes}. Now the ${N.things.hollows} have come, shipped in from ${N.rivals.qinara}: made fast and cheap in its workshops, they never tire and cost almost nothing. Stable after stable stands empty.`,
        `Further south, in the ${N.places.academy}, the young who could build something new are packing for ${N.rivals.ameron}.`,
        `${N.inhabitants} will come to you with what troubles them. Each of them is one piece of something larger. You cannot hear everyone: a quarter is short. And before the year ends, a decision waits that all of ${N.world} will have to live with.`,
      ],
    },
    mainTasks: [
      {
        id: 'stables', problemId: 'cars', title: `${Z.hartmark}'s stables are emptying`,
        text: `Whole villages live from breeding ${N.things.drakes}, and the ${N.things.hollows} never tire and cost almost nothing.`,
        terrazones: [Z.hartmark],
        ifItSucceeds: `If enough goes its way, the stables survive and ${Z.hartmark} has ground to stand on.`,
        succeeded: `The stables hold. There are fewer than before, but the breeders still have work and ${Z.hartmark} has ground to stand on.`,
        failed: `Most of ${Z.hartmark}'s stables have closed. The villages around them are emptying too.`,
        symptoms: [
          task('stables-1', `${P.brenna}, drake breeder of ${Z.hartmark}`, 'The breeders block the high road',
            `Three generations of my family bred the ${N.things.drake}s that hauled your grain. Now ${N.things.hollows} do it for nothing. We are standing on the high road until someone tells us what we are for.`,
            ['Pay the breeders to keep their stables open', [down('orbs', 'm')], 'adds'],
            ['Clear the road and let the market decide', [up('orbs', 's'), down('people', 's')], 'takes']),
          task('stables-2', `${P.dunmar}, stablehand`, 'A thousand stablehands without work',
            `The big stable down the valley sent a thousand of us home this winter. I can shoe a ${N.things.drake} blind. Nobody needs that any more.`,
            ['Guarantee their wages for a year', [down('orbs', 'm'), up('people', 's')], 'adds'],
            [`Retrain them for the ${N.things.hollow} forges`, [up('aether', 's'), down('roots', 's')], 'takes']),
          task('stables-3', `${P.halvard}, reeve of ${Z.hartmark}`, 'The largest stable plans to close',
            `The ${N.places.stonefield} stable, the largest we have, will send away a third of its hands before the year ends. Unless something changes.`,
            [`Keep it open with timber from ${Z.hartmark}'s forests`, [down('roots', 'm')], 'adds'],
            ['Let it shrink, and turn its pastures back into forest', [up('roots', 'm')], 'takes']),
        ],
      },
      {
        id: 'scholars', problemId: 'startups', title: `The young are leaving for ${N.rivals.ameron}`,
        text: `${N.world}'s best young builders see nothing here to build, and ${N.rivals.ameron} welcomes them.`,
        terrazones: [Z.lowmere],
        ifItSucceeds: `If enough goes its way, the young stay and ${N.world} keeps ideas of its own.`,
        succeeded: `The young are staying. The workshops around the ${N.places.academy} are full, and they are building here.`,
        failed: `The ${N.places.academy} is half empty. Those who could have built something new are building it in ${N.rivals.ameron}.`,
        symptoms: [
          task('scholars-1', `${P.odalys}, rector of the ${N.places.academy}`, 'Four of the best have left',
            `Four of my best ${A}-scholars left for ${N.rivals.ameron} this month. They are not disloyal. There is simply nothing here for them to build.`,
            ['Pay for workshops where they can build', [down('orbs', 'm')], 'adds'],
            [`Invite ${N.rivals.ameron}'s guild to open a school here`, [up('aether', 'm'), down('independence', 'm')], 'takes']),
          task('scholars-2', `${P.garrick}, master of the Guild of smiths`, 'No orbs for young ideas',
            `A young smith came to me with a good design. No lender in ${N.world} will give her orbs before she has sold a thousand. In ${N.rivals.ameron} they lend first.`,
            [`Open one lending chest for all ${N.zones}`, [down('orbs', 's'), up('unity', 's')], 'adds'], // a chest that lends, not one that spends
            ['Keep lending careful', [up('orbs', 's')], 'takes']),
          task('scholars-3', `${P.tobren}, harbour master`, `Every ${N.zone} has its own seals`,
            `A maker who sells in ${Z.hartmark} needs new seals, new papers and new fees to sell in ${Z.franiona}. In ${N.rivals.ameron} one seal covers the whole empire.`,
            [`One seal for all of ${N.world}`, [down('people', 's')], 'adds'],
            [`Let each ${N.zone} keep its own rules`, [up('people', 's')], 'takes']),
          task('scholars-4', `${P.mirel}, market keeper`, `Our makers rent their tools from ${N.rivals.ameron}`,
            `Every workshop here now runs on ${N.rivals.ameron}'s ${A} tools. When ${N.rivals.ameron} raises the rent, we pay.`,
            ['Build Feurian tools, slower and dearer at first', [down('orbs', 'm'), up('independence', 's')], 'adds'],
            ['Keep renting: it is cheap today', [up('orbs', 's'), down('independence', 'm')], 'leaves']),
        ],
      },
    ],
    sideQuests: [
      {
        id: 'franiona', title: `${Z.franiona} is low on orbs`,
        tasks: [
          task('franiona-1', `${P.ilse}, steward of ${Z.franiona}`, `${Z.franiona} asks for a loan`,
            `Our harvest failed and the orb stores are empty. We ask the other ${N.zones} for a loan. They are all watching what you do.`,
            ['Lend from the common chest', [down('orbs', 'm'), up('unity', 'm')]],
            [`Tell ${Z.franiona} to tighten its own belt`, [up('orbs', 's'), down('unity', 'm')]]),
          task('franiona-2', `${P.nan}, village elder`, `Fields or the ${N.places.greywood}`,
            `The young say: cut the ${N.places.greywood} and plant it, and we will never go hungry again. The old say the ${N.places.greywood} is why the rain still falls.`,
            [`Clear part of the ${N.places.greywood} for fields`, [up('orbs', 'm'), down('roots', 'm')]],
            [`Leave the ${N.places.greywood} standing`, [up('roots', 's'), down('people', 's')]]),
        ],
      },
    ],
    ambitions,
    turningPoint: {
      id: 'tp1', domain: 'innovation', title: 'The offer for the stables',
      text: `${P.corvin} was born in ${Z.hartmark}. Years ago he asked for backing to build his first ${N.things.hollow}, was turned away, and left. Now his guild offers 500 orbs for every stable in ${Z.hartmark}, to turn them into ${N.things.hollow} forges. He wants an answer before the year ends.`,
      bold: {
        label: `Build Feurian ${N.things.hollows}`,
        text: `Refuse the offer and put ${N.world}'s ${N.params.ambio.toLowerCase()} behind ${N.things.hollows} of its own, made in ${Z.hartmark}.`,
        effects: [up('aether', 'l')],
      },
      safe: [
        { id: 's1', label: `Accept ${P.corvin.split(' ')[0]}'s offer`, text: 'Take the orbs. The stables become his forges.', effects: [up('orbs', 'l'), down('independence', 'm')] },
        { id: 's2', label: 'Refuse and protect the stables', text: 'Send him away and keep the stables as they are.', effects: [up('people', 'm'), down('orbs', 's')] },
      ],
    },
    crises,
    events: events(),
  };
}

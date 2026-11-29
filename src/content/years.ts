// Years 2 to 4, written by hand as SAMPLES so all four years can be played.
// The domains of years 2 and 3 follow the Draghi report. Year 4 is a stand-in: its domain is still open in the document.
// The three turning points here are stand-ins too. The real ones will be written by the team.
// Step 4 replaces the main tasks, side quests and ambitious Feurians with generated content.
import type { ScenarioContext, YearContent } from '../engine/types.ts';
import { names as N } from '../names.ts';
import { crises, down, task, up } from './year1.ts';
import { events } from './events.ts';

const P = N.people;
const Z = N.terrazones;
const T = N.things;
const AM = N.rivals.ameron;
const QI = N.rivals.qinara;
const A = N.params.aether.toLowerCase();

/** One sentence that ties the new year to what was chosen before it. */
function lookBack(ctx: ScenarioContext): string {
  const last = ctx.pathCode.split(' ').pop() ?? '';
  const dared = last.startsWith('B') ? `Last year ${N.world} dared something new` : `Last year ${N.world} chose the careful path`;
  const wins = (last.match(/\+/g) ?? []).length;
  const ground = wins === 2 ? 'and its troubles were met.' : wins === 1 ? 'with one of its troubles left unsolved.' : 'with its troubles left unsolved.';
  return `${dared}, ${ground}`;
}

function year2(ctx: ScenarioContext): YearContent {
  return {
    year: 2,
    intro: {
      title: `Year two: the price of ${T.ember}`,
      paragraphs: [
        lookBack(ctx),
        `Now winter comes early. Every forge and every hearth in ${N.world} burns ${T.ember}, and ${T.ember} costs twice here what it costs in ${AM}. ${Z.franiona} has wind to spare, but the ${T.leylines} that could carry its power stop at every border.`,
        `The smiths say they can match anyone's craft. They cannot match anyone's price.`,
      ],
    },
    mainTasks: [
      {
        id: 'ember', problemId: 'energy-shock', title: `${T.ember[0].toUpperCase()}${T.ember.slice(1)} costs twice what it costs in ${AM}`,
        text: `${Z.hartmark}'s forges pay double for every fire they light, and the first are going dark.`,
        terrazones: [Z.hartmark],
        ifItSucceeds: `If enough goes its way, the forges keep burning at a price they can bear.`,
        succeeded: `The forges of ${Z.hartmark} are still lit. ${T.ember[0].toUpperCase()}${T.ember.slice(1)} is not cheap, but it is bearable.`,
        failed: `Half the forges of ${Z.hartmark} have gone dark. Their smiths are looking across the sea.`,
        symptoms: [
          task('ember-1', `${P.garrick}, master of the Guild of smiths`, 'Twice the price for every fire',
            `My forges pay twice for ${T.ember} what ${AM}'s pay. I can match their craft. I cannot match their price.`,
            [`Pay part of the forges' ${T.ember} bill from the common chest`, [down('orbs', 'm')], 'adds'],
            ['Let the dearest forges close', [up('orbs', 's'), down('people', 's')], 'takes']),
          task('ember-2', `${P.hobb}, forester of the ${N.places.greywood}`, `${T.ember[0].toUpperCase()}${T.ember.slice(1)} under the ${N.places.greywood}`,
            `There is ${T.ember} under the ${N.places.greywood}, enough for twenty winters. To reach it you would have to fell the oldest oaks we have.`,
            [`Dig for ${T.ember} under the ${N.places.greywood}`, [down('roots', 'm')], 'adds'],
            ['Leave it in the ground', [up('roots', 's')], 'takes']),
          task('ember-3', `${P.tobren}, harbour master`, `${QI} offers ${T.ember} by the shipload`,
            `${QI} offers ${T.ember} by the shipload, cheap, if we sign for ten years. Their envoy is waiting on my quay.`,
            ['Sign the ten-year contract', [down('independence', 'm')], 'adds'],
            ['Refuse, and stay free to choose', [up('independence', 's')], 'takes']),
        ],
      },
      {
        id: 'leylines', title: `The ${T.leylines} stop at every border`,
        text: `${Z.franiona}'s wind could warm half of ${N.world}, but no line carries it past its own border.`,
        terrazones: [Z.franiona],
        ifItSucceeds: `If enough goes its way, power flows from one ${N.zone} to the next.`,
        succeeded: `A ${T.leyline} now runs from ${Z.franiona} to ${Z.hartmark}. When the wind blows in the south, the north is warm.`,
        failed: `The ${T.leylines} still stop at every border. ${Z.franiona}'s mills turn for nobody.`,
        symptoms: [
          task('leylines-1', `${P.ilse}, steward of ${Z.franiona}`, 'Wind to spare, and no line north',
            `${Z.franiona} has wind to spare and no line to send its power north. ${Z.hartmark} burns ${T.ember} while our mills stand still.`,
            [`Build one ${T.leyline} through all ${N.zones}`, [down('orbs', 'm'), up('unity', 's')], 'adds'],
            [`Let each ${N.zone} keep to its own lines`, [up('orbs', 's')], 'takes']),
          task('leylines-2', `${P.rurik}, toll keeper`, `${Z.lowmere} wants a toll on every spark`,
            `${Z.lowmere} wants a toll on every spark that crosses its land. They say: our land, our price.`,
            [`Overrule ${Z.lowmere}: no tolls on ${T.leylines}`, [down('unity', 'm')], 'adds'],
            [`Let ${Z.lowmere} charge its toll`, [up('unity', 's')], 'takes']),
          task('leylines-3', `${P.nan}, village elder`, 'Nobody asked the valley',
            'The new line would run straight across our valley. Nobody asked the valley.',
            ['Build it through the valley now', [down('people', 'm')], 'adds'],
            ['Take the long way round, years later', [up('people', 's')], 'takes']),
        ],
      },
    ],
    sideQuests: [{
      id: 'weavers', title: `The weavers of ${Z.lowmere}`,
      tasks: [task('weavers-1', `${P.wenna}, weaver of ${Z.lowmere}`, 'The weavers want a road',
        `Our cloth is the best there is, and it rots in the storehouse. Give us a road to the ${T.middleRealms} and we will fill it.`,
        [`Build the road to the ${T.middleRealms}`, [down('orbs', 'm'), up('people', 'm')]],
        [`Sell the cloth to ${QI}'s buyers instead`, [up('orbs', 'm'), down('independence', 'm')]])],
    }],
    ambitions: [
      { id: 'ansel', person: `${P.ansel}, miller of ${Z.franiona}`,
        idea: `Give me orbs for windmills on every ridge of ${Z.franiona}. I will feed the ${T.leylines} for free, for ever.`,
        ifSound: 'The millwrights you ask say his first mills already light two villages.',
        ifReckless: 'The herders you ask say his ridges are the last nesting grounds, and his mills would empty them.',
        worked: 'His mills turn on every ridge, and two villages are lit without a single cart of ember.',
        failed: 'The mills were sound, but the wind failed for a whole season and the lenders lost patience.',
        wentWrong: 'His mills went up on the last nesting ridges. The birds are gone, and the hillsides are washing into the valleys.',
        successEffects: [up('aether', 's')], recklessDamage: 'roots' },
      { id: 'tamsin', person: `${P.tamsin}, ${T.ember} trader`,
        idea: `Let me buy ${T.ember} for all ${N.zones} at once. Together we would pay ${AM}'s price, not our own.`,
        ifSound: `The stewards you ask say three ${N.zones} have already signed with her, and she has kept her word.`,
        ifReckless: `The stewards you ask say she would hold every ${N.zone}'s ${T.ember} in one hand: hers.`,
        worked: 'Buying as one, the terrazones pay a third less for their ember. Tamsin kept her word to all of them.',
        failed: 'The terrazones agreed to buy as one, but the sellers across the sea refused to deal with her and the season was lost.',
        wentWrong: "Tamsin now holds every terrazone's ember in one hand, and she favours those who pay her best. The others will not forget it.",
        successEffects: [], recklessDamage: 'unity' },
    ],
    highRisk: { id: 'keth', person: `${P.keth}, tinkerer`,
      idea: `I can draw warmth from the deep rock. No ${T.ember}, no smoke. Nobody has ever drilled that deep.`,
      ifSound: 'The miners you ask say the deep rock is hot, and that his drill holds.',
      ifReckless: 'The miners you ask say his last drill cracked a hillside in two.',
      worked: 'His drill reached warm rock on the ninth day. A whole street is heated without ember or smoke.',
        failed: 'The rock was hot, as he said, but the drill head broke far below and could not be drawn up again.',
        wentWrong: 'His drill cracked the hillside in two. A spring has gone dry and a wood has slid into the valley.',
        successEffects: [up('aether', 's')], recklessDamage: 'roots' },
    turningPoint: {
      id: 'tp2', domain: 'energy and competitiveness', title: `${T.ember[0].toUpperCase()}${T.ember.slice(1)} for twenty years`,
      text: `The ${T.ember} stores are thin and the cold is not over. ${QI} offers to supply all of ${N.world} for twenty years, at a price nobody else can match. The ${N.zones} want an answer.`,
      bold: { label: `Build ${N.world}'s own power`, text: `Wind, water and deep rock, joined by one ${T.leyline} through every ${N.zone}.`, effects: [up('independence', 'l')] },
      safe: [
        { id: 's1', label: `Sign with ${QI}`, text: `Warm homes now, and ${QI}'s hand on the valve.`, effects: [up('orbs', 'l'), down('independence', 'm')] },
        { id: 's2', label: `Ration ${T.ember} and wait`, text: 'Burn less, build nothing, and hope for a mild winter.', effects: [up('roots', 'm'), down('people', 's')] },
      ],
    },
    crises,
    events: events(ctx),
  };
}

function year3(ctx: ScenarioContext): YearContent {
  return {
    year: 3,
    intro: {
      title: 'Year three: who guards the gates',
      paragraphs: [
        lookBack(ctx),
        `This year the trouble comes from outside. Raiders test the eastern marches, and the ${N.zones} argue over whose border it is. And every ${A} tool in ${N.world} needs cut ${T.crystal}, which comes from ${QI} alone.`,
        `${AM} is generous with offers of protection. ${QI} is generous with ${T.crystal}. Neither gives anything away.`,
      ],
    },
    mainTasks: [
      {
        id: 'marches', problemId: 'defence', title: 'The eastern marches are unguarded',
        text: `Raiders cross where they please, and no ${N.zone} wants to pay for another's border.`,
        terrazones: [Z.lowmere],
        ifItSucceeds: `If enough goes its way, ${N.world} guards its own borders.`,
        succeeded: `A Feurian watch now rides the eastern marches. The farms there sleep again.`,
        failed: `The marches are guarded by whoever offers. This season, that is ${AM}.`,
        symptoms: [
          task('marches-1', `Captain ${P.aldric}`, 'Two farms burned last night',
            `Raiders burned two farms last night. ${AM} offers its soldiers, free of charge. Free things from ${AM} are never free.`,
            ['Raise a joint Feurian watch', [down('orbs', 'm')], 'adds'],
            [`Accept ${AM}'s soldiers`, [up('orbs', 's'), down('independence', 'm')], 'takes']),
          task('marches-2', `${P.halvard}, reeve of ${Z.hartmark}`, `${Z.hartmark} will guard ${Z.hartmark}`,
            `${Z.hartmark} will guard ${Z.hartmark}. Why should my people pay for ${Z.lowmere}'s border?`,
            [`One watch, paid for by all, over ${Z.hartmark}'s objection`, [down('people', 's')], 'adds'],
            [`Let each ${N.zone} guard its own`, [up('orbs', 's')], 'takes']),
          task('marches-3', `${P.garrick}, master of the Guild of smiths`, `Every blade is forged in ${AM}`,
            `Every blade our watch carries is forged in ${AM}. If they stop selling, we fight with pitchforks.`,
            ['Forge our own, dearer and slower', [down('orbs', 'm')], 'adds'],
            ['Keep buying: theirs are better', [up('orbs', 's'), down('independence', 's')], 'takes']),
        ],
      },
      {
        id: 'crystal', problemId: 'raw-materials', title: `${N.world} cannot make its own ${T.crystal}`,
        text: `Every ${A} tool needs cut ${T.crystal}, and all of it comes from ${QI}.`,
        terrazones: [Z.franiona],
        ifItSucceeds: `If enough goes its way, ${N.world} has ${T.crystal} of its own.`,
        succeeded: `${N.world} now mines and cuts enough ${T.crystal} to keep its workshops running, whatever ${QI} decides.`,
        failed: `Not one ${T.crystal} is cut in ${N.world}. When ${QI} holds a shipment back, every workshop waits.`,
        symptoms: [
          task('crystal-1', `${P.mirel}, market keeper`, 'A shipment held back',
            `Every ${A} tool needs cut ${T.crystal}, and every cut ${T.crystal} comes from ${QI}. Last month they held a shipment back, only to show that they could.`,
            [`Open a ${T.crystal} mine in the hills of ${Z.franiona}`, [down('roots', 'm')], 'adds'],
            ['Keep the hills whole, and keep buying', [up('roots', 's')], 'takes']),
          task('crystal-2', `${P.sela}, crystal cutter`, 'Six apprentices against six thousand',
            `I can cut ${T.crystal} as fine as anyone. But I have six apprentices, and ${QI} has six thousand.`,
            ['Pay for a cutting school', [down('orbs', 'm')], 'adds'],
            [`Hire masters from ${QI} instead`, [up('aether', 's'), down('independence', 'm')], 'takes']),
          task('crystal-3', `${P.oswin}, envoy`, `The ${T.middleRealms} have ${T.crystal}`,
            `The ${T.middleRealms} have ${T.crystal} and want friends. They ask for a treaty that binds us to them as much as them to us.`,
            [`Sign the treaty, though ${Z.hartmark} objects`, [down('unity', 's')], 'adds'],
            ['Stay unbound', [up('unity', 's')], 'leaves']),
        ],
      },
    ],
    sideQuests: [{
      id: 'harbours', title: 'The treasury is short',
      tasks: [task('harbours-1', `${P.edda}, keeper of the treasury`, `${QI} offers orbs against the harbours`,
        `${QI}'s bankers offer us orbs today, against the tolls of our harbours tomorrow. The chests are not full. I need your word.`,
        ['Take the loan', [up('orbs', 'm'), down('independence', 'm')]],
        [`Borrow from the ${N.zones} instead`, [up('orbs', 's'), down('unity', 's')]])],
    }],
    ambitions: [
      { id: 'petra', person: `${P.petra}, shipwright`,
        idea: 'Let me build fast ships to guard our own coast, in our own yards. I have the plans. I need the timber and the orbs.',
        ifSound: 'The harbour masters you ask say her first hull outran everything on the water.',
        ifReckless: 'The harbour masters you ask say her yard would strip the coast forests bare within a year.',
        worked: 'Her first ship outran everything in the harbour. Two more are on the slips, built by Feurian hands.',
        failed: 'The hull was fast, but a storm took it on its first voyage before anyone could see what it was worth.',
        wentWrong: 'Her yard stripped the coast forests bare for its timber. The dunes are moving inland.',
        successEffects: [up('aether', 's')], recklessDamage: 'roots' },
      { id: 'joss', person: `${P.joss}, signaller`,
        idea: `A chain of signal towers that links every ${N.zone}, so that none of us faces trouble alone.`,
        ifSound: 'The watch captains you ask already use his first three towers, and swear by them.',
        ifReckless: `The reeves you ask say his towers would let one ${N.zone} listen in on all the others.`,
        worked: 'The towers carry a warning from the marches to the harbour before a rider has saddled his horse.',
        failed: 'The towers work, but a winter of fog kept them blind, and the watch went back to riders.',
        wentWrong: "One terrazone learned to read the others' signals. Now none of them trusts what the towers say.",
        successEffects: [], recklessDamage: 'unity' },
    ],
    highRisk: { id: 'idony', person: `${P.idony}, alchemist`,
      idea: `I can grow ${T.crystal} in a vat. No mine, no ${QI}. Nobody believes me yet.`,
      ifSound: 'The cutters you ask say her small crystals are flawless.',
      ifReckless: 'The cutters you ask say her vats poison the river they drain into.',
      worked: "Her vats grow crystal as clear as any that is mined. Qinara's traders have stopped smiling.",
        failed: 'Her small crystals were flawless, but the large ones clouded in the vat, and the orbs ran out before she found out why.',
        wentWrong: "Her vats drained into the river. For a day's walk downstream nothing grows on the banks.",
        successEffects: [up('aether', 's')], recklessDamage: 'roots' },
    turningPoint: {
      id: 'tp3', domain: 'security and fewer dependencies', title: `The soldiers' pact`,
      text: `${AM} offers a pact. Its soldiers will guard every border of ${N.world}, for as long as ${N.world} buys its blades and its tools from ${AM} alone.`,
      bold: { label: 'Raise a Feurian guard', text: `One guard for all ${N.zones}, armed and supplied from within.`, effects: [up('independence', 'l')] },
      safe: [
        { id: 's1', label: 'Sign the pact', text: `Safe borders, under ${AM}'s banner.`, effects: [up('people', 'm'), down('independence', 'm')] },
        { id: 's2', label: `Refuse, and let each ${N.zone} guard itself`, text: 'No pact, no common guard.', effects: [up('orbs', 'm'), down('unity', 's')] },
      ],
    },
    crises,
    events: events(ctx),
  };
}

function year4(ctx: ScenarioContext): YearContent {
  return {
    year: 4,
    intro: {
      title: `Year four: one ${N.world}, or many`,
      paragraphs: [
        lookBack(ctx),
        `In your last year the question is ${N.world} itself. One ${N.zone} can block what five want. The villages are growing old. And in ${Z.hartmark} more and more people say out loud that they would be better off alone.`,
        'What you decide this year is what you leave behind.',
      ],
    },
    mainTasks: [
      {
        id: 'voice', problemId: 'turning-inward', title: `The ${N.zones} cannot decide together`,
        text: `One no outweighs five yes, so the things all of ${N.world} needs are not done.`,
        terrazones: [Z.franiona],
        ifItSucceeds: `If enough goes its way, the ${N.zones} learn to decide as one.`,
        succeeded: `The ${N.zones} have found a way to decide together. It is slow, but it is theirs.`,
        failed: `Every ${N.zone} still holds its veto. Nothing that matters to all of them gets done.`,
        symptoms: [
          task('voice-1', `${P.ilse}, steward of ${Z.franiona}`, 'One no outweighs five yes',
            `${Z.franiona} voted against the common chest, and so nobody gets one. I will be honest: I would do it again.`,
            ['Let a majority decide from now on', [down('people', 's')], 'adds'],
            [`Keep every ${N.zone}'s veto`, [up('people', 's')], 'takes']),
          task('voice-2', `${P.rurik}, toll keeper`, 'Wagons wait at every border',
            `A wagon from ${Z.hartmark} to ${Z.lowmere} pays three tolls and waits two days. Goods from ${QI} sail straight in.`,
            [`One toll-free market for all ${N.zones}`, [down('orbs', 'm')], 'adds'],
            [`Side with the ${N.zone} that pays the most`, [up('orbs', 's'), down('unity', 's')], 'takes']),
          task('voice-3', `${P.edda}, keeper of the treasury`, `Each ${N.zone} borrows alone`,
            `Each ${N.zone} borrows alone and pays dearly for it. Together we would borrow at half the price. ${Z.hartmark}'s savers will not like it.`,
            [`Borrow together, over the objection of ${Z.hartmark}'s savers`, [down('people', 's')], 'adds'],
            [`Let each ${N.zone} keep its own debts`, [up('orbs', 's')], 'takes']),
        ],
      },
      {
        id: 'villages', problemId: 'ageing', title: 'The villages are growing old',
        text: `The young leave or are never born, and the crafts of ${Z.hartmark} are dying with their masters.`,
        terrazones: [Z.hartmark],
        ifItSucceeds: 'If enough goes its way, the villages have a next generation.',
        succeeded: `There are children in the valley schools again, and apprentices at the old benches.`,
        failed: `The valley schools are closing one by one. In a generation, the villages will be names on a map.`,
        symptoms: [
          task('villages-1', `${P.nan}, village elder`, 'Nine children in the school',
            'There were forty children in our school when I was young. Now there are nine.',
            ['Pay young families to settle in the valleys', [down('orbs', 'm')], 'adds'],
            ['Close the small schools and save the orbs', [up('orbs', 's'), down('people', 's')], 'takes']),
          task('villages-2', `${P.dunmar}, stablehand`, 'Newcomers would come',
            `Workers from the ${T.middleRealms} would come, if we let them. Half the village wants them. Half does not.`,
            ['Open the gates to newcomers', [down('unity', 's')], 'adds'],
            ['Keep the gates as they are', [up('unity', 's')], 'takes']),
          task('villages-3', `${P.odalys}, rector of the ${N.places.academy}`, 'Crafts that die with their masters',
            'The old could teach the young their crafts before they are lost. They ask only for a little pay and someone to teach.',
            ['Pay the elders to teach', [down('orbs', 's')], 'adds'],
            [`Let ${T.hollows} take over the old crafts`, [up('aether', 's'), down('people', 's')], 'takes']),
        ],
      },
    ],
    sideQuests: [{
      id: 'festival', title: 'The harvest festival',
      tasks: [task('festival-1', `${P.brenna}, drake breeder of ${Z.hartmark}`, 'The festival chest is short',
        `The harvest festival is in three weeks and the chest is short. It is the one night all of ${N.world} sits at the same table.`,
        ['Pay for it in full', [down('orbs', 's'), up('people', 'm')]],
        [`Let a guild from ${AM} sponsor it`, [up('orbs', 's'), down('independence', 's')]])],
    }],
    ambitions: [
      { id: 'berrin', person: `${P.berrin}, clerk`,
        idea: `I have written one book of law for all ${N.zones}. One seal, one court, one set of rules. Let me put it to the moots.`,
        ifSound: 'The reeves you ask say half of his book is already how they rule.',
        ifReckless: `The reeves you ask say his book would erase every ${N.zone}'s own customs overnight.`,
        worked: 'The moots adopted his book almost as he wrote it. A maker now needs one seal, not six.',
        failed: 'The reeves liked the book, but the moots argued over one chapter until the season was gone.',
        wentWrong: 'His book swept away customs that villages had kept for generations. People feel they were never asked.',
        successEffects: [], recklessDamage: 'people' },
      { id: 'lysa', person: `${P.lysa}, teacher`,
        idea: `A school on wheels, bringing ${A} craft to every village that has lost its own.`,
        ifSound: 'The elders you ask say the children walk for miles when her wagon comes.',
        ifReckless: 'The elders you ask say she would pull the last teachers out of the village schools to fill her wagons.',
        worked: 'Her wagon school has reached villages that had not seen a teacher in years. Children walk for miles to meet it.',
        failed: 'The children came, but the roads were too bad for the wagons and half the villages were never reached.',
        wentWrong: 'She filled her wagons with the last teachers of the village schools. Those schools are now shut.',
        successEffects: [up('aether', 's')], recklessDamage: 'people' },
    ],
    highRisk: { id: 'corin', person: `${P.corin}, surveyor`,
      idea: `A canal from the northern lakes to the southern harbours, through every ${N.zone}. One water, one ${N.world}.`,
      ifSound: 'The engineers you ask say the route is good and the ground will hold.',
      ifReckless: 'The engineers you ask say it would drain the northern lakes within ten years.',
      worked: 'The first stretch of the canal is open, and barges carry in a day what wagons carried in a week.',
        failed: 'The route was good, but the digging met hard rock and the orbs ran out with a third of it done.',
        wentWrong: 'The canal began to drain the northern lakes. The fishing villages there are looking at mud.',
        successEffects: [], recklessDamage: 'roots' },
    turningPoint: {
      id: 'tp4', domain: 'holding together (PROVISIONAL: the fourth domain is still open)', title: `${Z.hartmark} wants to leave`,
      text: `After a year of full squares, ${Z.hartmark}'s moot has called a vote: leave ${N.world}, close its borders, and keep its orbs, its forges and its rules to itself. "We have carried the others long enough," its reeve says. If ${Z.hartmark} goes, others will ask why they should stay.`,
      bold: { label: `Found one ${N.world}`, text: `Answer the vote with a real union: one chest, one voice, and a say in it for every ${N.zone}.`, effects: [up('unity', 'l')] },
      safe: [
        { id: 's1', label: `Let ${Z.hartmark} go`, text: `Part as neighbours. ${N.world} goes on, smaller.`, effects: [up('people', 'm'), down('unity', 'm')] },
        { id: 's2', label: `Keep ${Z.hartmark} with terms of its own`, text: 'It stays, and pays less into the common chest than the others.', effects: [up('orbs', 'm'), down('unity', 's')] },
      ],
    },
    crises,
    events: events(ctx),
  };
}

export const laterYears = [year2, year3, year4];

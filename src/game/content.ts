// All Feuria content and numbers. The engine (engine.ts) has no numbers of its own.
// Every number here is a tuning value; change it, then run `npm run sim` to see the effect.
//
// The seven meters (0-100):
//   Roots         health of the land and way of life
//   Orbs          prosperity, and the currency: options can cost Orbs
//   Inovta        innovation; costs Orbs to grow, grows faster when Ambio is high, feeds Ambio back
//   Ambio         collective ambition; up with bold decisions and backed characters, down when events stay open
//   Unity         how well the terrazones hold together
//   People        wellbeing of individuals: freedom and work
//   Independence  how little Feuria relies on Ameron and Qinara
//
// Options: `style` is bold or safe. Bold options get +boldAmbioGain Ambio and can fail (boldFailChance, or `risk`).
// `cost` is paid in Orbs up front. `back` supports a Feurian's bold plan: Ambio rises over the following weeks.

import type { Content } from './engine.ts';
import { DESK } from './desk.ts';

// Flags that mean an empire has a hold on Feuria. The endings count them.
const AMERON = ['ameron_aether', 'ameron_school', 'ameron_wardens', 'stables_sold', 'ameron_foothold', 'aether_dependent'];
const QINARA = ['qinara_constructs', 'qinara_loan', 'qinara_masters'];


// ---------- The Weekly Orb: template stories ----------
// headline: at most 8 words. article: at most 50 words. image: one thing for F13 to draw.
// A writer (Gemini) may reword headline and article from the same facts; these are the fallback.
const NEWS = {
  stablesSaved: { headline: 'Drake Stables stay in Feurian hands', image: 'an open wooden stable door with a horseshoe above it',
    article: "Ameron's guild withdrew its bid last night. Hartmark's breeders opened the gates at dawn and led the drakes out to pasture, to cheers along the high road. The Council found the inovta and the unity to keep them." },
  stablesSold: { headline: "Ameron's guild buys the Drake Stables", image: 'a closed wooden stable door with a padlock',
    article: "The stables that bred Feuria's drakes for three centuries were sold at noon. Ameron's guild will turn the stalls into Hollow forges. The breeders were given a week to clear out." },
  compactSigned: { headline: 'Terrazones sign the Orb Compact', image: 'a wooden treasure chest full of glass orbs',
    article: "For the first time every terrazone pays into one treasury. Franiona's steward signed first, Hartmark's reeve last. What one zone cannot carry, all will carry together." },
  compactFailed: { headline: 'Orb Compact talks collapse', image: 'a torn parchment scroll',
    article: 'The envoys left the hall by separate doors. With no common treasury, each terrazone will now look after its own orbs, and its own troubles.' },
  forgesReclaimed: { headline: 'Hollow forges bought back from Ameron', image: 'an old iron key',
    article: "The Council paid Ameron's guild in full and took the keys. The forges on the old stable grounds are Feurian again, and so are the jobs in them." },
  ameronFoothold: { headline: "Ameron's guild fortifies its quarter", image: 'a stone watchtower with a flag',
    article: "The offer to buy back the forges came too late or too light. Ameron's guild has walled its quarter and posted its own wardens at the gate." },
  charterWritten: { headline: 'Feuria writes its own Inovta Charter', image: 'a parchment charter with a wax seal',
    article: 'Feuria will set its own rules for inovta: who may forge it, who may sell it, and who answers when it goes wrong. The empires were not asked.' },
  charterAdopted: { headline: "Council adopts Ameron's inovta rules", image: 'a thick leather-bound law book',
    article: "Lacking the craft and the support to write its own, the Council adopted Ameron's rules for inovta wholesale. Disputes will be settled in Ameron's courts." },
  crystalForge: { headline: 'The Crystal Forge is lit', image: 'a large glowing blue crystal',
    article: "A seam of blue crystal under the hills now feeds Feuria's first crystal furnace. Smiths say it burns hotter and cleaner than anything Ameron sells. A new craft begins here." },
  crystalLost: { headline: 'Crystal seam sold abroad', image: 'an empty mine cart',
    article: 'Nobody in Feuria stepped forward to work the crystal seam. It was sold abroad this week, and the carts are already rolling to the harbour. The chance will not return.' },
  alliance: { headline: 'Middle realms form alliance with Feuria', image: 'three shields leaning together',
    article: 'Feuria no longer stands alone between the empires. The middle realms have sworn to trade, build and bargain as one. Ameron and Qinara sent no congratulations.' },
  allianceLost: { headline: 'Middle realms choose their own patrons', image: 'an empty wooden chair',
    article: 'The alliance of the middle realms was offered and not taken up. One by one, our neighbours have chosen a patron: some Ameron, some Qinara. Feuria was not in the room.' },
  // consequences that surface weeks after the choice
  pastures: { headline: 'Forge smoke over the old pastures', image: 'a brick forge chimney with smoke',
    article: 'Where drakes grazed two weeks ago, the new inovta forge now burns through the night. Smiths praise the output. Herders say the grass downwind has gone grey.' },
  supplyPact: { headline: 'Ameron raises the price of inovta', image: 'a brass pipe valve',
    article: "The supply pact held for two weeks. Now Ameron's envoy has announced new terms, and Feuria's forges, built around the pipe, have nowhere else to buy." },
  harbourLoan: { headline: 'Qinaran clerks count our harbour tolls', image: 'an open ledger book with a quill',
    article: "The loan was easy to take. This week Qinara's clerks set up desks at the leyline harbours to count every toll, as the contract allows." },
  tradeRoad: { headline: 'First wagons roll on the Lowmere road', image: 'a covered wagon',
    article: "The new road to the middle realms opened this week. Lowmere's weavers sent forty wagons of cloth on the first day, and came back with full purses." },
  greywood: { headline: 'The Greywood has fallen silent', image: 'a tree stump with an axe',
    article: 'The silver came out quickly. So did the oaks above it. Foresters say the birds have gone, and the stream below the mine runs grey.' },
  // the final edition
  flourish: { headline: 'The Reckoning: Feuria chooses its own path', image: 'a hearth fire in a stone fireplace',
    article: 'Ameron and Qinara came for an answer and got one they did not expect. Feuria bows to neither. Its fields are green, its forges are its own, and its terrazones stand together.' },
  ameron: { headline: "The Reckoning: Feuria becomes Ameron's protectorate", image: 'a stone eagle statue',
    article: "Ameron's wardens now stand at our gates, and Ameron's guilds write our rules. The Council still meets, but its decisions are read in Ameron first." },
  qinara: { headline: "The Reckoning: Feuria is Qinara's debtor", image: 'a brass balance scale with coins',
    article: 'The ledgers are in Qinara now. Harbour tolls, market fees and the price of bread are set to repay what we owe. It will take generations.' },
  fading: { headline: 'The Reckoning: Feuria stands alone and fades', image: 'a candle burnt down to a stub',
    article: 'Feuria bowed to no one, and no one waited for it. The empires have moved on. The orbs burn lower each winter, and the young leave by the harbour road.' },
};

export const content: Content = {
  rules: {
    weeks: 12,
    start: { roots: 70, orbs: 60, inovta: 20, ambio: 30, unity: 55, people: 60, independence: 50 },
    eventsPerWeek: 2,
    eventCooldown: 3,
    openCostGrowth: 0.25,
    openPeoplePenalty: 1,
    openAmbioPenalty: 1,
    inovtaDriftBase: 1,
    inovtaDriftGrowth: 0.25,
    boldAmbioGain: 4,
    boldFailChance: 0.25,
    boldFailAmbioLoss: 3,
    inovtaGainBase: 0.5,
    inovtaGainPerAmbio: 0.01,
    inovtaAmbioPivot: 35,
    inovtaAmbioRate: 0.1,
    thrivingFrom: 70,
    holdingFrom: 40,
    forecastWeeks: 3,
  },

  paper: {
    name: 'The Weekly Orb',
    motto: 'All the light that is fit to print',
    opening: { headline: 'The Reckoning comes in twelve weeks', image: 'an hourglass',
      article: 'Ameron and Qinara will make Feuria choose: bow to one of them, or stand alone and fade. The Council has called in an outsider to find a third path. The first letters are already on the table.' },
    quiet: { headline: 'A quiet week in the terrazones', image: 'a brass weathervane',
      article: 'No great decisions fell this week. The fields were worked, the ferries ran, and across the sea the empires kept building.' },
    boldWon: { headline: 'A bold move pays off', image: 'a banner flying on a pole',
      article: "The Council's gamble worked: {option}. In the taverns people are talking about what Feuria might dare next." },
    boldFailed: { headline: 'A bold plan comes to nothing', image: 'a broken wooden cart wheel',
      article: 'It was worth trying, most agree, but it failed: {option}. The orbs are spent, and the mood in the terrazones is a little more careful.' },
    // "News from beyond the borders": line 1 for a weekly Inovta drift of 1, line 2 for 2, and so on.
    beyond: [
      { empire: 'Ameron', lines: [
        'Ameron opens another inovta forge; a small step further ahead.',
        "Ameron's guilds double their inovta output this season.",
        "Ameron's new inovta works run day and night; the gap is widening fast.",
        'Ameron unveils inovta craft no Feurian smith can yet explain.',
      ] },
      { empire: 'Qinara', lines: [
        'Qinara ships a new line of Hollows; a small step further ahead.',
        "Qinara's Hollow yards add a second shift.",
        'Qinara floods three more markets with Hollows; the gap is widening fast.',
        "Qinara's Hollows now build other Hollows, travellers report.",
      ] },
    ],
  },

  // The Inovta Desk explainers and their "In our world" cards live in desk.ts.
  desk: DESK,

  // The opening text, shown before week 1.
  briefing: {
    title: 'Welcome to Feuria',
    paragraphs: [
      'Welcome to Feuria. Our people live in so called terrazones, and every terrazone runs on orbs. They keep the fields green, the homes warm and the people safe. For centuries we made our own. But the world changed.',
      'A new kind of magic arrived: inovta. Those who master it make orbs faster than ever before. The great empires beyond our borders, Ameron and Qinara, had the ambio to chase it. We did not. Franiona just entered an orb recession. Others will follow, unless we act now.',
      'And time is short. In twelve weeks comes the Reckoning. Ameron and Qinara will make us choose: bow to one of them, or stand alone and fade. Unless, by then, we have found a path of our own.',
      "That is your quest. Before the Reckoning, raise our ambio, master inovta and keep Feuria's Future alive: a Feuria that flourishes, relies on itself and holds together in harmony.",
      "Why you? Because you come from outside. You see what we no longer see. The terrazones won't move on their own. Someone has to move them first.",
      'Will you help us?',
    ],
    accept: 'I will help',
  },

  // Shown behind the "i" next to each meter in the UI.
  meterInfo: {
    roots: {
      what: 'Health of the land and the Feurian way of life.',
      up: 'Restoring natural balance; keeping old crafts, festivals and places.',
      down: 'Using up resources: forges on pasture, mining the Greywood, losing the stables.',
    },
    orbs: {
      what: 'Prosperity, and the currency you pay for options with.',
      up: 'Economic wins: trade roads, markets, fairs, loans.',
      down: 'Paying for options. The Orbs are lost when a bold option fails.',
    },
    inovta: {
      what: 'Innovation: inovta craft, forges, Hollows.',
      up: 'Paying Orbs for wells, forges and academies. Bold choices raise it most.',
      down: 'Standing still: Ameron and Qinara pull ahead every week, faster over time.',
    },
    ambio: {
      what: 'Collective ambition. It opens the turning points.',
      up: 'Bold decisions that succeed; backing Feurians with bold plans; high Inovta.',
      down: 'Events left open; bold options that fail; low Inovta.',
    },
    unity: {
      what: 'How well the terrazones hold together.',
      up: 'Decisions that serve all terrazones together.',
      down: 'Favouring one zone, letting a zone suffer, or letting one outgrow the others.',
    },
    people: {
      what: 'Wellbeing of individuals: freedom to pursue their goals, and work.',
      up: 'Jobs, training, support for those who lose their trade.',
      down: 'Shrinking freedom; jobs disappearing (Hollows replacing drake breeders); events left open.',
    },
    independence: {
      what: 'How little Feuria relies on Ameron and Qinara.',
      up: 'Building something itself, or no longer needing the empires for it.',
      down: 'Buying from, borrowing from or selling to Ameron or Qinara.',
    },
  },

  events: [
    {
      id: 'drake_breeders', from: 'Hartmark', title: 'The drake breeders protest',
      writer: "Brenna Aldermoor, drake breeder of Hartmark",
      letter: "Three generations of my family bred the drakes that hauled your grain. Now Hollows do it for nothing. We are standing on the high road until someone tells us what we are for.",
      text: 'Hollows haul what drakes used to haul. The breeders block the high road.',
      options: [
        { label: 'Retrain them as inovta-smiths', style: 'bold', cost: 8, effects: { inovta: 7, people: 3, roots: -3 } },
        { label: 'Subsidise the breeders', style: 'safe', cost: 5, effects: { people: 5, roots: 3 } },
        { label: 'Clear the road by force', style: 'safe', effects: { orbs: 3, unity: -5, people: -6 } },
      ],
    },
    {
      id: 'ameron_aether', from: 'Ameron envoy', title: 'Ameron offers cheap inovta',
      writer: "Tobren Vale, harbour master",
      letter: "An Ameron envoy stepped off the morning ship with a contract. Inovta, piped across the sea, cheaper than any well of ours. He wants an answer before he sails.",
      text: 'Piped in from across the sea, at a price no Feurian well can match.',
      options: [
        { label: 'Sign the supply pact', style: 'safe', cost: 4, effects: { inovta: 8, independence: -10 }, setFlags: ['ameron_aether'], news: NEWS.supplyPact, newsDelay: 2 },
        { label: 'Dig our own inovta wells', style: 'bold', cost: 10, effects: { inovta: 8, independence: 5 } },
        { label: 'Refuse and do without', style: 'safe', effects: { independence: 2, roots: 2 } },
      ],
    },
    {
      id: 'franiona_loan', from: 'Franiona', title: 'Franiona asks for an orb loan',
      writer: "Ilse Marrow, steward of Franiona",
      letter: "Our harvest failed and the orb stores are empty. We ask the Council for a loan. The other terrazones are watching what you do.",
      text: 'Their harvest failed. The other terrazones watch what you do.',
      options: [
        { label: 'Lend freely', style: 'safe', cost: 8, effects: { unity: 8 } },
        { label: 'Found a harvest fund for all terrazones', style: 'bold', cost: 10, effects: { unity: 10, people: 3 } },
        { label: 'Refuse', style: 'safe', effects: { orbs: 2, unity: -8 } },
      ],
    },
    {
      id: 'forge_land', from: 'Guild of smiths', title: 'A new inovta forge needs land',
      writer: "Garrick Stonehand, master of the Guild of smiths",
      letter: "We can build a new inovta forge this season, if we get land. The old drake pastures are flat, dry and close to the road.",
      options: [
        { label: 'Grant the old drake pastures', style: 'bold', cost: 8, effects: { inovta: 10, roots: -8 }, news: NEWS.pastures, newsDelay: 2 },
        { label: 'Refuse, the pastures stay', style: 'safe', effects: { roots: 4, people: -2 } },
        { label: 'Use crystal furnaces, no pasture needed', style: 'safe', cost: 6, effects: { inovta: 7 }, requires: { flags: ['crystal_forge'] } },
      ],
    },
    {
      id: 'qinara_constructs', from: 'Market wardens', title: 'Qinara floods the market with cheap Hollows',
      writer: "Mirel Tansy, market warden",
      letter: "Qinaran Hollows are stacked ten high on every quay, at half the price of ours. Buyers love them. Our makers are closing their shutters.",
      options: [
        { label: 'Let them in', style: 'safe', effects: { orbs: 8, people: -8, independence: -6 }, setFlags: ['qinara_constructs'] },
        { label: 'Raise a tariff wall', style: 'safe', effects: { orbs: 6, people: 3, inovta: -3 } },
        { label: 'Back Feurian Hollow-makers', style: 'bold', cost: 9, effects: { inovta: 6, people: 3, independence: 3 } },
      ],
    },
    {
      id: 'scholars_leave', from: 'Academy of Lutes', title: 'Young inovta-scholars leave for Ameron',
      writer: "Odalys Fenn, rector of the Academy of Lutes",
      letter: "Four of my best inovta-scholars left for Ameron this month. They are not disloyal. There is simply nothing here for them to build.",
      options: [
        { label: 'Found a Feurian academy of inovta', style: 'bold', cost: 9, effects: { inovta: 8, people: 3 } },
        { label: "Let Ameron's guild open a school here", style: 'safe', cost: 3, effects: { inovta: 6, independence: -6, roots: -3 }, setFlags: ['ameron_school'] },
        { label: 'Bind them by oath to stay', style: 'safe', effects: { roots: 2, people: -5 } },
      ],
    },
    {
      id: 'qinara_loan', from: 'Qinaran bankers', title: 'Qinara offers orbs against the leyline harbours',
      writer: "Edda Quill, keeper of the treasury",
      letter: "Qinara's bankers offer us orbs today, against the tolls of the leyline harbours tomorrow. The chests are not full. I need your word.",
      options: [
        { label: 'Take the loan', style: 'safe', effects: { orbs: 14, independence: -9 }, setFlags: ['qinara_loan'], news: NEWS.harbourLoan, newsDelay: 3 },
        { label: 'Borrow from the terrazones instead', style: 'safe', effects: { orbs: 8, unity: -4 } },
        { label: 'Issue Feurian orb-bonds', style: 'bold', cost: 3, effects: { orbs: 16, unity: 3 } },
      ],
    },
    {
      id: 'toll_quarrel', from: 'Two terrazones', title: 'A quarrel over border tolls',
      writer: "Rurik Halloway, toll keeper",
      letter: "Hartmark and Lowmere are charging each other at the bridge again. Wagons have stood there for two days. Somebody has to rule on it.",
      options: [
        { label: 'One toll-free market for all', style: 'bold', cost: 6, effects: { unity: 7, orbs: 14, roots: -3 } },
        { label: 'Side with the richer terrazone', style: 'safe', effects: { orbs: 4, unity: -7 } },
        { label: 'Mediate at length', style: 'safe', cost: 3, effects: { unity: 4, people: 2 } },
      ],
    },
    {
      id: 'harvest_festival', from: 'Village elders', title: 'The harvest festival asks for a grant',
      writer: "Nan Oakes, village elder",
      letter: "The harvest festival is in three weeks and the chest is short. It is the one night all of Feuria sits at the same table.",
      options: [
        { label: 'Fund it fully', style: 'safe', cost: 6, effects: { roots: 6, people: 5 } },
        { label: 'Make it a fair of Feurian inventions', style: 'bold', cost: 8, effects: { inovta: 4, people: 4, roots: 2 } },
        { label: 'Let an Ameron guild sponsor it', style: 'safe', effects: { orbs: 4, roots: -5, independence: -3 } },
      ],
    },
    {
      id: 'border_watch', from: 'Eastern marches', title: 'Raiders at the border; Ameron offers its wardens',
      writer: "Captain Aldric Thorn of the eastern marches",
      letter: "Raiders burned two farms last night. Ameron has offered its wardens, free of charge. Free things from Ameron are never free.",
      options: [
        { label: "Accept Ameron's wardens", style: 'safe', effects: { people: 3, orbs: 3, independence: -10 }, setFlags: ['ameron_wardens'] },
        { label: 'Raise a joint Feurian watch', style: 'bold', cost: 10, effects: { independence: 8, unity: 5 } },
        { label: 'Each terrazone guards its own', style: 'safe', cost: 2, effects: { independence: 2, unity: -5 } },
      ],
    },
    {
      id: 'trade_road', from: 'Lowmere weavers', title: 'The weavers want a trade road', weight: 2,
      writer: "Wenna Loom, weaver of Lowmere",
      letter: "Our cloth is the best there is, and it rots in the storehouse. Give us a road to the middle realms and we will fill it.",
      options: [
        { label: 'Build the road to the middle realms', style: 'bold', cost: 8, effects: { orbs: 22, unity: 3 }, news: NEWS.tradeRoad, newsDelay: 1 },
        { label: "Sell the cloth to Qinara's buyers", style: 'safe', effects: { orbs: 8, independence: -4 } },
        { label: 'Sell it at the home markets', style: 'safe', effects: { orbs: 7, people: 2 } },
      ],
    },
    {
      id: 'greywood_silver', from: 'Greywood foresters', title: 'Silver found under the Greywood', weight: 2,
      writer: "Hobb Underbough, forester of the Greywood",
      letter: "We struck silver under the oldest oaks. A great deal of it. I am writing before anyone else does.",
      options: [
        { label: 'Mine a single careful shaft', style: 'safe', effects: { orbs: 9, roots: -3 } },
        { label: 'Mine it all, fast', style: 'bold', cost: 6, effects: { orbs: 26, roots: -9 }, news: NEWS.greywood, newsDelay: 2 },
        { label: 'Leave the Greywood alone', style: 'safe', effects: { roots: 4, unity: 1 } },
      ],
    },

    // --- Feurians with bold plans of their own ---
    {
      id: 'ysolde', from: 'Ysolde of Hartmark', title: 'Ysolde wants to breed inovta-drakes',
      writer: "Ysolde of Hartmark",
      letter: "I want to cross the old drake stock with inovta craft. Half of Hartmark calls me mad. I need orbs and one season.",
      text: 'Old stock, new craft. Half of Hartmark calls her mad.',
      options: [
        { label: 'Back Ysolde', style: 'safe', cost: 8, effects: {}, back: { who: 'Ysolde', weeks: 3, ambioPerWeek: 3 } },
        { label: 'Make it a crown project', style: 'bold', cost: 10, effects: { inovta: 6, roots: 4 } },
        { label: 'Wish her luck', style: 'safe', effects: { roots: 1, people: 1 } },
      ],
    },
    {
      id: 'corvin', from: 'Corvin the smith', title: 'Corvin wants to build a crystal lathe',
      writer: "Corvin the smith",
      letter: "I have drawn a lathe that cuts crystal fine enough for inovta work. Nobody in Feuria has built one. I would like to be the first.",
      options: [
        { label: 'Back Corvin', style: 'safe', cost: 8, effects: {}, back: { who: 'Corvin', weeks: 3, ambioPerWeek: 3 } },
        { label: 'Commission ten lathes now', style: 'bold', cost: 12, effects: { inovta: 10, people: 2 } },
        { label: 'Tell him to find a patron abroad', style: 'safe', effects: { orbs: 2, independence: -3 } },
      ],
    },
    {
      id: 'maud', from: 'Maud the ferrywoman', title: 'Maud wants a river league of all terrazones',
      writer: "Maud the ferrywoman",
      letter: "Every terrazone taxes my ferry differently. Let me bring the river towns into one league, and goods will move like water.",
      options: [
        { label: 'Back Maud', style: 'safe', cost: 6, effects: { unity: 3 }, back: { who: 'Maud', weeks: 3, ambioPerWeek: 2 } },
        { label: 'Charter the league by decree', style: 'bold', cost: 9, effects: { unity: 8, orbs: 4 } },
        { label: 'Leave the rivers to each terrazone', style: 'safe', effects: { roots: 2, unity: -3 } },
      ],
    },

    // --- symptoms of the world state ---
    {
      id: 'hollow_forges', from: 'Former stablehands', title: 'Hollow forges smoke where the stables stood',
      writer: "Dunmar Reed, former stablehand",
      letter: "Hollow forges smoke where the stables stood. Ameron's guild says we may apply for work there. We would rather not.",
      requires: { flags: ['stables_sold'] }, weight: 3,
      options: [
        { label: 'Tell them to take the forge jobs', style: 'safe', effects: { orbs: 5, roots: -6, independence: -4 } },
        { label: 'Fund small new stables', style: 'safe', cost: 6, effects: { roots: 5, people: 4 } },
        { label: 'Buy one forge and run it the Feurian way', style: 'bold', cost: 10, effects: { inovta: 5, independence: 4, people: 3 } },
      ],
    },
    {
      id: 'drake_fair', from: 'Drake breeders', title: 'The saved stables hold a drake fair',
      writer: "Brenna Aldermoor, drake breeder of Hartmark",
      letter: "The stables are ours, so we are holding a drake fair. Tell us who is welcome.",
      requires: { flags: ['stables_saved'] }, weight: 3,
      options: [
        { label: 'Open it to every realm', style: 'bold', cost: 5, effects: { orbs: 16, unity: 3, roots: -2 } },
        { label: 'Keep it Feurian', style: 'safe', cost: 2, effects: { roots: 4, people: 3 } },
      ],
    },
    {
      id: 'crystal_apprentices', from: 'Crystal Forge', title: 'The Crystal Forge needs apprentices',
      writer: "Sela Brightwater, forewoman of the Crystal Forge",
      letter: "The furnaces are lit and I have nobody to work them. Send me apprentices, or tell me where to hire.",
      requires: { flags: ['crystal_forge'] }, weight: 3,
      options: [
        { label: 'Train stablehands and smiths', style: 'bold', cost: 8, effects: { inovta: 8, people: 5 } },
        { label: 'Hire Qinaran masters', style: 'safe', cost: 4, effects: { inovta: 8, independence: -5 }, setFlags: ['qinara_masters'] },
      ],
    },
    {
      id: 'alliance_leyline', from: 'Middle realms', title: 'The alliance proposes a shared leyline',
      writer: "Oswin Farrow, envoy to the middle realms",
      letter: "The alliance wants to lay one leyline through all its lands. They ask whether Feuria joins, or leads.",
      requires: { flags: ['alliance'] }, weight: 3,
      options: [
        { label: 'Lead it', style: 'bold', cost: 10, effects: { independence: 6, unity: 5, inovta: 4 } },
        { label: 'Join it', style: 'safe', cost: 5, effects: { independence: 6, inovta: 3 } },
      ],
    },
    {
      id: 'hartmark_leaving', from: 'Hartmark', title: 'Hartmark talks of going its own way',
      writer: "Halvard Stone, reeve of Hartmark",
      letter: "Since the Compact fell, Hartmark's moot talks of going its own way. I would rather it did not come to a vote.",
      requires: { flags: ['terrazones_split'] }, weight: 3,
      options: [
        { label: 'Buy their loyalty', style: 'safe', cost: 8, effects: { unity: 7 } },
        { label: 'Call a moot of all terrazones', style: 'bold', cost: 6, effects: { unity: 9, people: 2 } },
        { label: 'Let them talk', style: 'safe', effects: { roots: 2, unity: -6 } },
      ],
    },
  ],

  tasks: [
    {
      id: 'save_stables', title: 'Save the Drake Stables', deadline: 4,
      text: "Ameron's guild has bid for the stables.",
      needs: { inovta: 35, unity: 50 },
      happens: { news: NEWS.stablesSaved, setFlags: ['stables_saved'], effects: { roots: 6, people: 4 }, text: 'The stables stay Feurian.' },
      passes: { news: NEWS.stablesSold, setFlags: ['stables_sold'], effects: { roots: -8, independence: -6, orbs: 4 }, text: "Ameron's guild buys the stables and turns them into Hollow forges." },
    },
    {
      id: 'orb_compact', title: 'The Orb Compact', deadline: 8,
      text: 'One common treasury for all terrazones.',
      needs: { unity: 60, orbs: 50 },
      happens: { news: NEWS.compactSigned, setFlags: ['compact_signed'], effects: { unity: 6, independence: 5 }, text: 'The terrazones pool their orbs.' },
      passes: { news: NEWS.compactFailed, setFlags: ['terrazones_split'], effects: { unity: -10, orbs: -4 }, text: 'The talks collapse. Each terrazone looks after itself.' },
    },
    {
      id: 'buy_back_forges', title: 'Buy back the Hollow forges', deadline: 11,
      requires: { flags: ['stables_sold'] },
      needs: { orbs: 40, people: 45 },
      happens: { news: NEWS.forgesReclaimed, clearFlags: ['stables_sold'], setFlags: ['forges_reclaimed'], effects: { roots: 8, orbs: -10 }, text: 'The forges are Feurian again.' },
      passes: { news: NEWS.ameronFoothold, setFlags: ['ameron_foothold'], effects: { independence: -8 }, text: "Ameron's guild fortifies its quarter." },
    },
    {
      id: 'aether_charter', title: 'The Feurian Inovta Charter', deadline: 11,
      requires: { flags: ['stables_saved'] },
      needs: { inovta: 50, people: 55 },
      happens: { news: NEWS.charterWritten, setFlags: ['aether_charter'], effects: { inovta: 5, independence: 6 }, text: 'Feuria sets its own rules for inovta.' },
      passes: { news: NEWS.charterAdopted, setFlags: ['aether_dependent'], effects: { independence: -6 }, text: "Feuria adopts Ameron's inovta rules wholesale." },
    },
  ],

  turningPoints: [
    {
      id: 'crystal_forge', title: 'The Crystal Forge', week: 6, minAmbio: 55,
      pursued: { news: NEWS.crystalForge, setFlags: ['crystal_forge'], effects: { inovta: 8 }, text: 'A new field opens: crystal-fired inovta.' },
      missed: { news: NEWS.crystalLost, setFlags: ['crystal_forge_lost'], text: 'The crystal seam is sold abroad. The chance is gone.' },
    },
    {
      id: 'alliance', title: 'Alliance of the middle realms', week: 9, minAmbio: 60,
      pursued: { news: NEWS.alliance, setFlags: ['alliance'], effects: { independence: 8, unity: 4, inovta: 6 }, text: 'Feuria no longer stands alone between the empires.' },
      missed: { news: NEWS.allianceLost, setFlags: ['alliance_lost'], text: 'The middle realms choose their own patrons. The chance is gone.' },
    },
  ],

  // Checked in order after the last week; the first match is the ending.
  endings: [
    {
      id: 'flourish', news: NEWS.flourish, win: true, title: 'Feuria flourishes on its own terms',
      when: { anyFlags: ['crystal_forge', 'alliance'], min: { roots: 50, independence: 40, inovta: 40, people: 45 } },
    },
    {
      id: 'ameron', news: NEWS.ameron, win: false, title: "Ameron's protectorate",
      when: { count: { flags: AMERON, min: 3, notFewerThan: QINARA } },
    },
    {
      id: 'qinara', news: NEWS.qinara, win: false, title: "Qinara's debtor",
      when: { count: { flags: QINARA, min: 2 } },
    },
    { id: 'fading', news: NEWS.fading, win: false, title: 'Feuria isolated and fading' },
  ],
};

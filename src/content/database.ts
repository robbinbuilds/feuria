// The data base: real facts about Europe, by problem and by country.
// Every fact comes from docs/"Europe's problems in 2026: research for Feuria" (28 November 2026), with the source
// links of its section (all links: docs/research-sources.md). Nothing here is shown to the player as it is:
// the generator retells each data point in Feurian terms, one symptom per data point.
//
// A problem with three or more data points can become a main task. One with one or two becomes a side quest.
import type { WorldParam } from '../engine/types.ts';

export interface DataPoint {
  id: string;
  fact: string;
  country: string; // 'EU' when it is about the whole of Europe
}
export interface Problem {
  id: string;
  year: number; // the year whose domain it belongs to
  title: string;
  moves: WorldParam[]; // from the research's "Mapping to Feuria" table
  inFeuria: string; // how it could appear, from the same table
  sources: string[];
  dataPoints: DataPoint[];
}

export const DOMAINS = [
  'innovation (Draghi area 1: close the innovation gap)',
  'energy and competitiveness (Draghi area 2: decarbonise and stay competitive)',
  'security and fewer dependencies (Draghi area 3)',
  'holding together: housing, ageing, unrest and the pull to go it alone (PROVISIONAL: the fourth domain is still open)',
];

const S = {
  draghi: ['https://commission.europa.eu/topics/competitiveness/draghi-report_en', 'https://commission.europa.eu/topics/competitiveness/draghi-report/one-year-after_en'],
  economy: ['https://economy-finance.ec.europa.eu/economic-forecast-and-surveys/economic-forecasts/autumn-2026-economic-forecast_en', 'https://www.euinsider.eu/news/eu-autumn-forecast-2026-growth-upgrade-inflation-france'],
  reform: ['https://institutmontaigne.org/en/publications/implementing-draghi-report-moment-truth', 'https://eualive.net/von-der-leyen-tells-draghi-the-eu-is-serious-but-only-15-7-of-his-report-has-been-implemen'],
  ai: ['https://www.trendingtopics.eu/state-of-european-tech-2026-us-ai-europe/', 'https://www.retoria.it/en/osservatorio/europe-second-digital-revolution/', 'https://pbxscience.com/can-the-eu-catch-up-with-the-us-and-china-on-ai-infrastructure/'],
  startups: ['https://www.intereconomics.eu/contents/year/2026/number/5/article/europe-s-scale-up-funding-gap-six-constraint', 'https://neoschronos.com/insights/europes-venture-capital-gap/', 'https://techround.co.uk/business/europe-keeps-launching-scaleup-funds-but-is-cash-really-what-founders-are-mis'],
  trade: ['https://www.rte.ie/news/business/2026/0213/1558320-eu-trade-taking-hits-from-us-tariffs-china-competition/', 'https://www.gmfus.org/news/china-and-eu-imminent-choice-between-trade-deal-and-trade-war', 'https://www.brusselstimes.com/eu-affairs/2424816/eu-trade-deficit-deepens-as-china-dominates-imports-us-leads-'],
  cars: ['https://www.cleanenergywire.org/news/german-car-industry-sheds-42300-jobs-year-amid-chinese-competition', 'https://www.cnbc.com/2026/11/03/schaeffler-job-cuts-europe.html', 'https://www.forbes.com/sites/neilwinton/2026/11/18/german-luxury-carmakers-face-a-reckoning-as-china-turns-the'],
  energy: ['https://www.bloomberg.com/graphics/2026-europe-energy-woes/', 'https://www.cnbc.com/2026/10/30/europe-gas-prices-winter-energy-costs.html'],
  housing: ['https://www.euronews.com/2026/11/20/how-eight-european-countries-are-tackling-the-housing-crisis', 'https://en.wikipedia.org/wiki/2026_European_unrest'],
  defence: ['https://www.kielinstitut.de/fileadmin/Dateiverwaltung/Media/Images/News_Press_Releases/2026/Achieving_European', 'https://economy.ac/news/2026/08/202608289748'],
  materials: ['https://www.euronews.com/green/2026/02/02/eus-climate-goals-at-risk-without-chinas-critical-raw-materials-eu-a', 'https://maxam-group.com/insights/rare-earths-china-export-restrictions-europe', 'https://www.byteseu.com/2535855/'],
  digital: ['https://thenextweb.com/news/europes-cloud-dependency-political-risk', 'https://www.belfercenter.org/research-analysis/eu-tech-sovereignty-package-policy-brief', 'https://techpolicy.press/the-eus-ai-boom-could-undermine-its-own-chip-strategy'],
  sabotage: ['https://www.atlanticcouncil.org/blogs/ukrainealert/european-infrastructure-is-vulnerable-as-putin-escalates-ru'],
  ageing: ['https://www.intellinews.com/eu-population-to-decline-from-2029-east-west-demographic-divide-widens-454611/', 'https://en.ilsole24ore.com/art/italy-is-not-a-country-of-young-people-for-every-nine-under-34-who-go-abroad-on'],
  unrest: ['https://en.wikipedia.org/wiki/2026_European_unrest', 'https://www.cnbc.com/2026/11/05/france-budget-debt-strikes.html', 'https://www.kyivpost.com/post/82340'],
  france: ['https://www.euinsider.eu/news/eu-autumn-forecast-2026-growth-upgrade-inflation-france', 'https://www.euronews.com/2026/10/06/frances-sovereign-debt-crisis-explained-how-dangerous-could-it-be', 'https://finchannel.com/frances-credit-outlook-turns-negative-at-sp-as-budget-pressures-mount/143314/world-2/eu'],
};
const p = (id: string, fact: string, country = 'EU'): DataPoint => ({ id, fact, country });

export const database: Problem[] = [
  // ---------- year 1: innovation ----------
  {
    id: 'cars', year: 1, title: "Germany's car industry is losing to cheaper Chinese rivals", moves: ['roots', 'orbs', 'independence'],
    inFeuria: "Hartmark's drakes against the Hollows", sources: S.cars,
    dataPoints: [
      p('cars-jobs', "Germany's car industry lost 42,300 jobs in a year.", 'Germany'),
      p('cars-low', 'Car industry employment fell to 691,500, the lowest since 2005.', 'Germany'),
      p('cars-vw', "Volkswagen's overhaul is set to cut around 100,000 jobs.", 'Germany'),
      p('cars-schaeffler', 'The supplier Schaeffler is closing five European sites.', 'Germany'),
      p('cars-mercedes', 'Mercedes is considering closing German plants.', 'Germany'),
    ],
  },
  {
    id: 'ai-gap', year: 1, title: 'The AI investment gap with the United States and China', moves: ['aether'],
    inFeuria: 'Ameron and Qinara master aether many times faster', sources: [...S.ai, ...S.draghi],
    dataPoints: [
      p('ai-private', 'Private AI investment in 2025: $285.9 billion in the US, $20.9 billion in Europe, $12.4 billion in China.'),
      p('ai-2026', 'In the first nine months of 2026, US AI and compute companies raised $284 billion, China\'s $35 billion and Europe\'s $20 billion.'),
      p('ai-compute', "The US holds about 74% of the world's high-end AI compute, roughly 17 times Europe's AI supercomputing capacity."),
      p('ai-use', 'About 20% of EU enterprises used at least one AI technology in 2025.'),
      p('ai-giants', "No EU company worth over €100 billion has been founded from scratch in 50 years; four of the world's top 50 tech companies are European."),
    ],
  },
  {
    id: 'startups', year: 1, title: 'Startups cannot find the money to grow in Europe, so they look abroad', moves: ['aether', 'independence'],
    inFeuria: 'Corvin Vael and others taking their ideas across the border', sources: [...S.startups, ...S.draghi],
    dataPoints: [
      p('vc-per-head', 'Venture investment in 2025 was about $887 per American against $138 per European.'),
      p('vc-share', "Europe's share of global venture capital fell from 20% in 2022 to about 9.4%."),
      p('vc-funds', 'Between 2016 and 2024, 12 EU venture funds raised more than $1 billion, against 157 in the US.'),
      p('vc-pensions', 'European pension funds put 0.006% of their assets into venture capital; US funds put in 0.028%.'),
      p('vc-foreign-lead', 'More than four in five EU scale-up deals have a foreign lead investor.'),
      p('vc-leaving', 'Nearly four in ten startups are considering scaling outside Europe; the only large venture-backed European listing of 2026 chose a US exchange.'),
      p('vc-talent', "Europe's net gain of tech workers fell from about 72,000 in 2022 to about 11,000 so far in 2026."),
      p('vc-unicorns', 'Of 147 young companies valued above $1 billion that were founded in Europe from 2008 to 2021, 40 moved their headquarters abroad.'),
    ],
  },
  {
    id: 'tech-bright', year: 1, title: 'Bright spots in European tech', moves: ['aether'],
    inFeuria: 'A few young workshops that are doing well against the odds', sources: S.ai,
    dataPoints: [
      p('bright-investment', 'European tech investment is on track for about $81 billion in 2026, up 62% on 2025, with 58 new companies passing a $1 billion valuation in nine months.'),
      p('bright-fund', 'The EU cleared a €5 billion Scaleup Europe Fund in August 2026.'),
    ],
  },

  // ---------- year 2: energy and competitiveness ----------
  {
    id: 'energy-shock', year: 2, title: 'A second energy shock', moves: ['orbs', 'people'],
    inFeuria: 'A distant strait closes and warming homes costs three times as much', sources: S.energy,
    dataPoints: [
      p('energy-gas', 'Gas passed €100 per megawatt hour at the end of October, more than triple its February level and the highest in almost four years.'),
      p('energy-hormuz', 'War in the Middle East disrupted shipping through the Strait of Hormuz; diesel roughly doubled in a year.'),
      p('energy-storage', 'Gas storage is at record lows going into winter. It is the second energy crisis in under five years.'),
      p('energy-inflation', 'Euro area inflation reached 4.0% in October.'),
      p('energy-prices-us', 'EU companies pay 2 to 3 times US electricity prices and 4 to 5 times US gas prices.'),
    ],
  },
  {
    id: 'trade', year: 2, title: "Europe's export model is squeezed from both sides", moves: ['orbs', 'independence'],
    inFeuria: "Ameron closes its markets while Qinara's cheap goods fill Feuria's", sources: S.trade,
    dataPoints: [
      p('trade-us', "Exports to the US, the EU's largest export market, were down 12.6% on a year earlier as tariffs took effect."),
      p('trade-china', 'The goods deficit with China grew from €306 billion in 2024 to €360 billion in 2025 and could reach €400 billion in 2026, about €1 billion a day.'),
      p('trade-imports', 'China supplied 22.3% of EU imports in the third quarter of 2026, while exports to China were flat.'),
      p('trade-balance', "The EU's goods trade went from a €51 billion surplus in early 2025 to a €22 billion deficit in the second quarter of 2026."),
    ],
  },
  {
    id: 'france-debt', year: 2, title: "France's debt and stalled budget", moves: ['orbs', 'unity'],
    inFeuria: "Franiona's orb recession, with a council that cannot agree how to spend", sources: S.france,
    dataPoints: [
      p('france-growth', 'France is the slowest large economy: 0.4% growth forecast for 2026 and a 0.2% contraction in the third quarter.', 'France'),
      p('france-debt', "France's debt is about 119% of GDP and its deficit 5.4%.", 'France'),
      p('france-borrowing', "France's ten-year borrowing costs passed 5.1%, a 24-year high, and its credit outlook was cut to negative.", 'France'),
      p('france-budget', 'France has no agreed 2027 budget: the National Assembly rejected the draft unanimously.', 'France'),
    ],
  },
  {
    id: 'slow-growth', year: 2, title: 'Slow growth and rising debt across Europe', moves: ['orbs'],
    inFeuria: 'Every terrazone earns a little less and owes a little more each season', sources: S.economy,
    dataPoints: [
      p('growth-eu', 'EU growth is forecast at 1.4% in both 2026 and 2027, with inflation above 3%.'),
      p('growth-investment', 'Investment growth is slowing from 2.6% in 2025 to about 1.5% in 2026 and 2027.'),
    ],
  },

  // ---------- year 3: security and fewer dependencies ----------
  {
    id: 'defence', year: 3, title: 'Europe depends on the United States for its defence', moves: ['independence'],
    inFeuria: 'Ameron guards the borders', sources: [...S.defence, ...S.draghi],
    dataPoints: [
      p('defence-kiel', 'A 2026 study found Europe militarily dependent on the US at every level, above all in intelligence, surveillance, long-range strike and missile defence.'),
      p('defence-cost', 'One estimate puts the cost of reducing that dependence at about $289 billion a year.'),
      p('defence-procurement', '78% of defence procurement spending went to non-EU suppliers, 63% of it to the US.'),
      p('defence-tanks', 'Europe runs 12 types of battle tank; the US makes one.'),
      p('defence-spending', 'EU defence spending rose 60% from 2020 to 2025.'),
    ],
  },
  {
    id: 'raw-materials', year: 3, title: 'China controls critical raw materials', moves: ['independence'],
    inFeuria: 'Qinara controls the ore', sources: S.materials,
    dataPoints: [
      p('materials-share', 'China accounts for about 60% of global production of critical raw materials and 90% of refining.'),
      p('materials-block', 'In July 2026 China blocked rare earth and magnet exports to 14 EU companies.'),
      p('materials-pause', 'Wider export controls were paused again in November, only until January 2027.'),
    ],
  },
  {
    id: 'digital', year: 3, title: 'Europe rents its digital infrastructure from the United States', moves: ['independence', 'aether'],
    inFeuria: "Every workshop runs on Ameron's tools", sources: S.digital,
    dataPoints: [
      p('digital-cloud', 'Three US cloud providers hold about 70% of the European cloud market.'),
      p('digital-imports', 'Europe imports over 80% of its digital services and infrastructure.'),
      p('digital-chips', "Europe makes under 10% of the world's chips."),
    ],
  },
  {
    id: 'sabotage', year: 3, title: 'Sabotage and drone incidents', moves: ['independence', 'people'],
    inFeuria: 'Fires nobody can explain, and strange shapes over the harbours at night', sources: S.sabotage,
    dataPoints: [
      p('sabotage-cases', 'German police counted 165 suspected sabotage cases in the first eight months of 2026.', 'Germany'),
      p('sabotage-drones', 'German police counted 747 suspicious drone incidents in the same period.', 'Germany'),
    ],
  },

  // ---------- year 4: people (provisional domain) ----------
  {
    id: 'housing', year: 4, title: 'Housing costs, evictions and tent camps', moves: ['people'],
    inFeuria: 'An old tenant put out of a lifelong home; students camping in the square', sources: S.housing,
    dataPoints: [
      p('housing-prices', 'House prices in the EU have risen almost 70% since 2015 and rents about 25%, well ahead of incomes.'),
      p('housing-eviction', 'The eviction of an 87-year-old woman from her lifelong home set off national protests and a camp in the main square of the capital.', 'Spain'),
      p('housing-camps', 'Prices hit a record, up 7.5% in a year; tens of thousands marched and police cleared tent camps in two cities.', 'Portugal'),
      p('housing-caps', 'Rent caps led many owners to sell, which shrank the rental supply while uncapped rents kept rising.', 'Netherlands'),
      p('housing-students', 'Students have camped in the central square of the capital for weeks over housing costs.', 'Greece'),
    ],
  },
  {
    id: 'ageing', year: 4, title: 'Ageing, and young people leaving', moves: ['roots', 'people'],
    inFeuria: 'Villages where only the old remain', sources: S.ageing,
    dataPoints: [
      p('ageing-peak', 'The EU population is projected to peak in 2029 and then fall; deaths have exceeded births every year since 2012.'),
      p('ageing-old', 'Almost one in three residents will be 65 or older by 2050, up from about one in five today.'),
      p('ageing-regions', '837 of 1,165 EU regions are expected to lose population by 2050, while capitals and big cities keep growing.'),
      p('ageing-neet', 'About 8 million young people are not in work, education or training.'),
      p('ageing-italy', '630,000 young people emigrated between 2011 and 2024; for every nine who leave, one arrives from another advanced economy.', 'Italy'),
      p('ageing-cycle', 'When young people leave a declining region, services and investment follow, which pushes more to leave.'),
    ],
  },
  {
    id: 'unrest', year: 4, title: 'A year of youth-led protest', moves: ['unity', 'people'],
    inFeuria: 'Squares filling up when choices are left open, and crowds asking what the other terrazones ever did for them', sources: S.unrest,
    dataPoints: [
      p('unrest-france', 'Protests over the cost of living brought 550,000 to 800,000 people onto the streets in one day; rioting led to curfews.', 'France'),
      p('unrest-czechia', 'A plan to abolish the fee that funds public broadcasters brought about 400,000 people to one rally, the largest in the country\'s independent history.', 'Czechia'),
      p('unrest-ireland', 'About 300,000 public sector workers held a general strike over the cost of living and pay.', 'Ireland'),
      p('unrest-germany', 'School strikes over the return of conscription and education funding, with protests in 73 towns on one day.', 'Germany'),
      p('unrest-serbia', 'A student-led list won a parliamentary majority, ending more than 14 years of rule by the governing party.', 'Serbia'),
    ],
  },
  {
    id: 'turning-inward', year: 4, title: 'Countries turning in on themselves', moves: ['unity', 'independence'],
    inFeuria: "A terrazone that says out loud it would be better off alone, and others watching to see if it dares", sources: ['https://www.eurozine.com/the-mainstreaming-of-the-european-far-right/', 'https://www.brookings.edu/articles/europes-fractured-politics-and-what-they-reveal-about-democracy/', 'https://euobserver.com/243071/can-the-eu-survive-with-far-right-leaders-running-major-member-states-the-answer', 'https://www.kyivpost.com/post/82340'],
    dataPoints: [
      p('inward-polls', 'Parties described as far right or populist lead national polls in Germany.', 'Germany'),
      p('inward-governments', 'Such parties sit in the governments of six member states.'),
      p('inward-hungary', 'One member state changed government in 2026 after years of open conflict with the EU.', 'Hungary'),
      p('inward-trust', 'Trust in the EU itself is holding: 51% of citizens say they trust it, and support for the common currency reached a record 74%.'),
    ],
  },
  {
    id: 'slow-decisions', year: 4, title: 'Decisions take too long', moves: ['unity'],
    inFeuria: 'A plan everyone praised and few carried out', sources: [...S.draghi, ...S.reform],
    dataPoints: [
      p('decisions-months', 'EU laws take 19 months on average from proposal to signing, with many players able to block them.'),
      p('decisions-draghi', 'Independent trackers found only 16% to 30% of the Draghi recommendations fully implemented by mid-2026.'),
    ],
  },
];

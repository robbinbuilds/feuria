// Feuria rules engine: types. No interface, no display text, no Feurian names in here.

export const WORLD_PARAMS = ['roots', 'orbs', 'aether', 'unity', 'people', 'independence'] as const;
export type WorldParam = (typeof WORLD_PARAMS)[number];
export type Param = WorldParam | 'ambio';
export const SIZES = ['small', 'medium', 'large'] as const;
export type Size = (typeof SIZES)[number];
export type Side = 'low' | 'high';
/** The parameters the tide pulls at every quarter. */
export const TIDAL = ['orbs', 'independence', 'aether'] as const;
export type Tidal = (typeof TIDAL)[number];

// ---------- content: what is written or generated. It never holds a number. ----------

export interface Effect {
  param: WorldParam; // never Ambio: only the engine moves Ambio
  dir: 'up' | 'down';
  size: Size;
}
export type ProgressMove = 'adds' | 'leaves' | 'takes';
export type AnswerId = 'a' | 'b';

export interface AnswerContent {
  id: AnswerId;
  label: string;
  effects: Effect[];
  progress?: ProgressMove; // only meaningful for a symptom of a main task
}
/** An answer the player wrote in their own words, as a referee read it: still only labels from the fixed table, never a number. */
export interface OwnAnswer {
  label: string; // the player's answer, said short
  effects: Effect[];
  progress?: ProgressMove; // only for a symptom of a main task
}
export interface TaskContent {
  id: string;
  title: string;
  text: string; // what the Feurian says
  from?: string; // who brings it
  dataId?: string; // the data point of the data base it retells
  answers: [AnswerContent, AnswerContent];
}
export interface MainTaskContent {
  id: string;
  title: string;
  text: string;
  terrazones: string[];
  problemId?: string; // the problem of the data base it retells
  ifItSucceeds: string;
  succeeded?: string; // told when it succeeds on its deadline
  failed?: string; // told when it fails
  symptoms: TaskContent[]; // three or more
}
export interface SideQuestContent {
  id: string;
  title: string;
  tasks: TaskContent[]; // one or two
}
export interface AmbitionContent {
  id: string;
  person: string;
  idea: string;
  ifSound?: string; // what the player hears when asking around
  ifReckless?: string;
  worked?: string; // what happened, told after backing: the idea was sound and it worked
  failed?: string; // the idea was sound, but it did not work out
  wentWrong?: string; // the idea was reckless: what it damaged
  successEffects: Effect[]; // "sometimes Aether"
  recklessDamage: WorldParam; // the parameter a reckless idea damages
}
export type SafeId = 's1' | 's2';
export interface TurningPointContent {
  id: string;
  domain: string;
  title: string;
  text: string;
  bold: { label: string; text?: string; effects: Effect[] };
  safe: [{ id: 's1'; label: string; text?: string; effects: Effect[] }, { id: 's2'; label: string; text?: string; effects: Effect[] }];
}
export interface CrisisContent {
  title: string;
  text: string;
  tasks: TaskContent[];
}
/** Something that happens in Feuria and is brought to the player as one urgent letter. */
export interface EventContent {
  id: string;
  title: string;
  text: string; // what happened
  cause?: string; // for a consequence: the earlier decision it follows from, in words
  opportunity?: boolean; // a chance, not a trouble: it only comes to a Feuria that has Ambio
  weak?: WorldParam; // more likely while this parameter is close to a red zone, or in one
  ignored: Effect[]; // what it costs when the letter is not answered in its own quarter
  ignoredText?: string;
  task: TaskContent;
}
export type CrisisKey = `${WorldParam}:${Side}`;
export interface YearContent {
  year: number;
  intro?: { title: string; paragraphs: string[] }; // sets the scene of the year
  mainTasks: [MainTaskContent, MainTaskContent];
  sideQuests: SideQuestContent[];
  ambitions: AmbitionContent[]; // the first is the guaranteed one, the rest are the pool for extra ones
  highRisk?: AmbitionContent; // required in years 2 to 4
  turningPoint: TurningPointContent;
  crises: Record<CrisisKey, CrisisContent>;
  events?: EventContent[]; // the pool the engine draws from
}

// ---------- configuration: every open number ----------

export type ResultLabel = 'groundReady' | 'boldHalf' | 'overreach' | 'soundConsolidation' | 'holdingOn' | 'decline';

export interface Config {
  paramStart: Record<Param, number>;
  paramMin: number;
  paramMax: number;
  redZones: Record<WorldParam, { low: number; high: number }>; // red below low, red above high
  effectSizes: Record<Size, number>;
  slip: { orbs: number; independence: number; aether: number; afterSafe: number; afterBold: number; min: number; perYear: number; floor: number }; // floor: how far Ambio can turn the tide (negative = the parameter rises) // perYear: added at the start of each later year
  safeWorth: number[]; // share of its effects that the 1st, 2nd, ... safe choice is worth
  deadlines: [number, number]; // the quarter in which main task 1 and 2 resolve
  progress: { adds: number; leaves: number; takes: number; redRaisesLine: number };
  crisis: { quarters: number; returnMargin: number; letters: number; collapseAt: number }; // collapseAt: this many parameters in the red at the end of a quarter and Feuria is lost (0 = never) // letters: how many of its letters one crisis brings; the next crisis of the same kind brings the next ones
  ambio: { soundSuccess: number; highRiskSuccess: number; boldCost: number; soundFailed: number; mainSolved: number; recklessLoss: number; holdsBack: number }; // holdsBack: every this many Ambio held takes 1 off each slip (0 = Ambio does not touch the slip)
  backing: { cost: Size; highRiskCost: Size; recklessDamage: Size; highRiskRecklessDamage: Size; turnedAway: Size };
  odds: {
    roll: number;
    highRiskRoll: number;
    recklessShare: number;
    highRiskRecklessShare: number;
    extraBase: number;
    extraUnityBonus: number;
    extraAetherBonus: number;
    attractThreshold: number; // Unity or Aether at or above this raises the odds
    orbsHighFactor: number; // "Comfort: fewer ambitious Feurians appear"
    aetherBetterIdeas: number; // reckless share drops by this when Aether is at or above the threshold
    extraPerAmbio: number; // Ambio opens doors: each Ambio raises the chance of an ambitious Feurian
    recklessPerAmbio: number; // and raises the risk: each Ambio makes ideas wilder, up to recklessAmbioMax
    recklessAmbioMax: number;
  };
  aether: { orbReturnPerQuarter: number }; // "later it pays back orbs", when at or above attractThreshold
  openTask: { peoplePerQuarter: Size; growthPerQuarter: number; growthWhenPeopleLow: number };
  listening: { peoplePerAnswer: number }; // "People is raised by answering what Feurians bring"
  standing: {
    orbsLowPeople: Size;
    rootsLowPeople: Size;
    aetherLowExtraSlip: number;
    aetherHighRoots: Size;
    independenceHighOrbs: Size;
    unityHighBudget: number;
  };
  twist: { chance: number; luckyShare: number };
  ownAnswer: { maxEffects: number }; // an answer in the player's own words may touch at most this many parameters, and may not give more than it costs
  seeds: { maxWaiting: number; minAfter: number; maxAfter: number }; // consequences that arrive later: how many may wait at once, and after how many quarters they may come // an answer can turn out better or worse than expected, by one size step
  warning: { margin: number }; // a parameter this close to a red zone is "close to the red"
  events: { fromYear: number; chance: number; nearRedBonus: number; opportunityAmbio: number; opportunityShare: number }; // with this much Ambio, this share of events are opportunities // chance per quarter (1 to 3), raised per parameter close to or in the red
  clock: { base: number; perConversation: number; secondsPerConversation: number };
  reveal: { conversations: number };
  resultEffects: Record<ResultLabel, Effect[]>; // PLACEHOLDER until the six results are defined
  mainResult: { succeeded: Effect[]; failed: Effect[] }; // what a main task gives back on its deadline: solving a trouble at its root pays
  rules: {
    // PROVISIONAL, on the questions list: what happens to an ambitious Feurian nobody answered
    ambitionUnanswered: 'turnedAway' | 'lapses';
  };
}

// ---------- state ----------

export type TaskSource =
  | { kind: 'main'; index: 0 | 1 }
  | { kind: 'side'; questId: string }
  | { kind: 'crisis'; crisisId: string }
  | { kind: 'event'; eventId: string };

export interface TaskState {
  id: string;
  content: TaskContent;
  source: TaskSource;
  appears: number; // absolute quarter, 1 to 16
  status: 'scheduled' | 'open' | 'answered' | 'closed';
  growth: number; // size steps its costs have grown while left open
  answer?: AnswerId | 'own';
  own?: OwnAnswer; // what was answered, when it was the player's own
}
export interface MainState {
  id: string;
  symptomCount: number;
  deadline: number; // quarter of the year
  progress: number;
  conversations: number;
  revealed: boolean;
  result: boolean | null;
}
export interface AmbitionState {
  id: string;
  content: AmbitionContent;
  highRisk: boolean;
  reckless: boolean; // hidden from the player until known
  known: boolean; // the player asked around
  status: 'offered' | 'backed' | 'turnedAway' | 'lapsed';
}
export interface CrisisState {
  id: string;
  param: WorldParam;
  side: Side;
  started: number; // absolute quarter
  deadline: number; // absolute quarter: lost if still active at the end of it
  status: 'active' | 'completed';
}
export interface PathEntry {
  year: number;
  choice: 'B' | 'S';
  variant?: SafeId;
  main1: boolean;
  main2: boolean;
  label: ResultLabel;
}
export type WorldFact =
  | { kind: 'safeVariant'; year: number; turningPointId: string; variant: SafeId; label: string }
  | { kind: 'ambition'; year: number; ambitionId: string; person: string; outcome: 'backed' | 'turnedAway' };

export type Ending =
  | { kind: 'lost'; param: WorldParam; side: Side; year: number; quarter: number; collapse?: { param: WorldParam; side: Side }[] } // collapse: too much in the red at once
  | { kind: 'final'; pathCode: string; type: FinalType; red: { param: WorldParam; side: Side }[] };

// PROVISIONAL skeleton of the final endings. The document leaves the full list open.
//   outOfBalance           a world parameter is in a red zone at the end (for example "too many orbs")
//   stoodStill             no bold choice was ever made
//   spent                  bold was chosen, but no Ambio is left at the end
//   overreached            two or more of the bold choices were overreaches
//   balanceThroughAmbition everything in balance, reached by daring, and the tide has turned
//   heldForNow             in balance and it dared, but the tide still pulls: it will not last
export type FinalType = 'outOfBalance' | 'stoodStill' | 'spent' | 'overreached' | 'heldForNow' | 'balanceThroughAmbition';

export interface GameState {
  config: Config;
  rng: number;
  year: number;
  quarter: number;
  phase: 'awaitingYear' | 'quarter' | 'ended';
  params: Record<Param, number>;
  slip: Record<Tidal, number>;
  safeCount: number;
  path: PathEntry[];
  facts: WorldFact[];
  content: YearContent | null;
  tasks: TaskState[];
  mains: MainState[];
  ambitions: AmbitionState[];
  ambitionPool: AmbitionContent[];
  guaranteedQuarter: number;
  crises: CrisisState[];
  crisisCount: number;
  eventsSeen: string[];
  seeds: { event: EventContent; due: number; planted: number; status: 'waiting' | 'arrived' }[]; // consequences of earlier answers, on their way
  clock: { budget: number; used: number };
  turningPointChosen: boolean;
  ended: Ending | null;
}

// ---------- actions and events ----------

export type Action =
  | { type: 'beginYear'; content: YearContent }
  | { type: 'answer'; taskId: string; answer: AnswerId }
  | { type: 'ownAnswer'; taskId: string; own: OwnAnswer }
  | { type: 'plant'; event: EventContent; after: number } // a consequence written now, to arrive `after` quarters from now
  | { type: 'askAround'; ambitionId: string }
  | { type: 'back'; ambitionId: string }
  | { type: 'turnAway'; ambitionId: string }
  | { type: 'turningPoint'; choice: 'bold' | SafeId }
  | { type: 'endQuarter' };

export type GameEvent =
  | { type: 'param'; param: Param; delta: number; value: number; reason: string }
  | { type: 'blocked'; param: Param; reason: string }
  | { type: 'quarterStarted'; year: number; quarter: number; budget: number }
  | { type: 'ambitionAppeared'; ambitionId: string; highRisk: boolean }
  | { type: 'asked'; ambitionId: string; reckless: boolean }
  | { type: 'backed'; ambitionId: string; outcome: 'success' | 'failed' | 'reckless' }
  | { type: 'turnedAway'; ambitionId: string; cost: boolean }
  | { type: 'mainRevealed'; index: number }
  | { type: 'mainResolved'; index: number; success: boolean; progress: number; line: number }
  | { type: 'crisisStarted'; crisisId: string; param: WorldParam; side: Side; deadline: number }
  | { type: 'crisisCompleted'; crisisId: string; param: WorldParam }
  | { type: 'twist'; kind: 'lucky' | 'setback'; taskId: string }
  | { type: 'eventHappened'; eventId: string; taskId: string }
  | { type: 'eventIgnored'; eventId: string }
  | { type: 'planted'; eventId: string; due: number }
  | { type: 'turningPoint'; choice: 'B' | 'S'; variant?: SafeId; label: ResultLabel; pathCode: string }
  | { type: 'yearEnded'; year: number }
  | { type: 'ended'; ending: Ending };

export interface Result {
  state: GameState;
  events: GameEvent[];
}

// What a scenario generator receives, as the document describes.
export interface ScenarioContext {
  year: number;
  pathCode: string;
  facts: WorldFact[];
  params: Record<Param, number>;
  redZones: { param: WorldParam; side: Side }[];
}

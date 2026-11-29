// Every open number of Feuria, in one place. Change values here; the engine holds none.
// Nothing in this file is decided: all of it comes from "Still open" in the document.
import type { Config } from './engine/types.ts';

export const defaultConfig: Config = {
  // Parameters run from 0 to 100. Ambio has no red zone and no upper limit.
  // Feuria does not start in balance: the briefing says orbs are already running low.
  paramStart: { roots: 56, orbs: 44, aether: 40, unity: 44, people: 45, independence: 46, ambio: 0 }, // orbs low, but outside the warning band: the first crisis is earned, not given
  paramMin: 0,
  paramMax: 100,

  // Red below "low", red above "high".
  redZones: {
    roots: { low: 25, high: 75 },
    orbs: { low: 25, high: 75 },
    aether: { low: 25, high: 80 },
    unity: { low: 25, high: 80 },
    people: { low: 25, high: 75 },
    independence: { low: 25, high: 75 },
  },

  // The fixed table that content picks from.
  effectSizes: { small: 3, medium: 7, large: 12 }, // medium and large bigger than before, so one answer shows on the map; small (the price of an unanswered letter) unchanged

  // Orbs and Independence slip every quarter. A safe choice speeds the slip up, a bold one slows it.
  // The tide: what Orbs, Independence and Aether lose every quarter. It grows every year.
  slip: { orbs: 3, independence: 3, aether: 1, afterSafe: 1, afterBold: 2, min: 0, perYear: 1, floor: -2 },

  // Each safe choice is worth less than the one before.
  safeWorth: [1, 0.75, 0.5, 0.25],

  // Main task 1 resolves at the end of quarter 2, main task 2 at the end of quarter 3.
  deadlines: [2, 3],

  // Progress per answer. The line is half the symptoms, rounded down, plus one.
  // While any parameter is red the line rises, capped at the number of symptoms.
  progress: { adds: 1, leaves: 0, takes: -1, redRaisesLine: 1 },

  // A crisis gives this many quarters after the one it starts in. Completed, the parameter returns this far inside the safe zone.
  crisis: { quarters: 2, returnMargin: 20, letters: 1, collapseAt: 3 },

  // Ambio is the positive force. Held, it pushes back against the tide: every `holdsBack` Ambio takes 1 off each slip.
  // It is earned by ideas that work (and a little by trying, and by a trouble solved at its root); a reckless idea costs it.
  ambio: { soundSuccess: 3, highRiskSuccess: 5, boldCost: 5, soundFailed: 1, mainSolved: 1, recklessLoss: 2, holdsBack: 3 }, // holdsBack 3: one idea that works already eases the tide, so Ambio is felt at once

  // Sizes from the fixed table: orbs paid to back, damage of a reckless idea, Independence lost when turned away.
  backing: { cost: 'medium', highRiskCost: 'medium', recklessDamage: 'large', highRiskRecklessDamage: 'large', turnedAway: 'medium' },

  odds: {
    roll: 0.65,
    highRiskRoll: 0.4,
    recklessShare: 0.5, // half of all ideas: backing without asking is a coin toss
    highRiskRecklessShare: 0.45,
    extraBase: 0.5, // chance per quarter of an extra ambitious Feurian
    extraUnityBonus: 0.1,
    extraAetherBonus: 0.1,
    attractThreshold: 60,
    orbsHighFactor: 0.5,
    aetherBetterIdeas: 0.1,
    extraPerAmbio: 0.05,
    recklessPerAmbio: 0.03,
    recklessAmbioMax: 0.25,
  },

  aether: { orbReturnPerQuarter: 2 },

  // A task left open: People drops each quarter and its costs grow by size steps.
  openTask: { peoplePerQuarter: 'small', growthPerQuarter: 1, growthWhenPeopleLow: 2 },

  // Every letter that is answered raises People a little: someone was heard.
  listening: { peoplePerAnswer: 1 },

  // Standing effects of red zones, per quarter.
  standing: {
    orbsLowPeople: 'small',
    rootsLowPeople: 'small',
    aetherLowExtraSlip: 2,
    aetherHighRoots: 'small',
    independenceHighOrbs: 'small',
    unityHighBudget: -1,
  },

  // Nothing goes exactly as planned: this share of answers turns out one size step better or worse.
  twist: { chance: 0.25, luckyShare: 0.45 },

  // An answer in the player's own words: read by a referee into the fixed table, then checked here.
  ownAnswer: { maxEffects: 3 },

  // Consequences: an answer can leave something behind that arrives as an urgent letter some seasons later.
  seeds: { maxWaiting: 2, minAfter: 2, maxAfter: 4 },

  // Within this distance of a red zone a parameter is "close to the red": the world shows it and trouble is drawn to it.
  warning: { margin: 12 }, // wider: the map shows the in-between state earlier

  // Events: something happens and one urgent letter arrives, for one quarter only.
  events: { fromYear: 1, chance: 0.35, nearRedBonus: 0.1, opportunityAmbio: 3, opportunityShare: 0.5 },

  // Conversations that fit in a quarter: base + perConversation * conversations on offer, rounded up.
  // secondsPerConversation is only used by an interface that shows a real clock.
  clock: { base: 1, perConversation: 0.6, secondsPerConversation: 20 },

  // A main task shows its progress and line after this many conversations about it.
  reveal: { conversations: 2 },

  // PLACEHOLDER. Matteo is defining what the six results change.
  // These are what makes a year pay off: without them every year costs more than it gives.
  // What a safe result gives is scaled by safeWorth, so it wears out.
  resultEffects: {
    groundReady: [
      { param: 'orbs', dir: 'up', size: 'large' },
      { param: 'people', dir: 'up', size: 'medium' },
      { param: 'independence', dir: 'up', size: 'medium' },
      { param: 'roots', dir: 'up', size: 'medium' },
      { param: 'unity', dir: 'up', size: 'medium' },
    ],
    boldHalf: [
      { param: 'orbs', dir: 'up', size: 'medium' },
      { param: 'people', dir: 'up', size: 'small' },
    ],
    overreach: [
      { param: 'orbs', dir: 'down', size: 'large' },
      { param: 'people', dir: 'down', size: 'medium' },
    ],
    soundConsolidation: [
      { param: 'orbs', dir: 'up', size: 'medium' },
      { param: 'people', dir: 'up', size: 'medium' },
      { param: 'independence', dir: 'up', size: 'small' },
      { param: 'roots', dir: 'up', size: 'small' },
    ],
    holdingOn: [{ param: 'people', dir: 'up', size: 'small' }],
    decline: [
      { param: 'people', dir: 'down', size: 'medium' },
      { param: 'unity', dir: 'down', size: 'small' },
    ],
  },

  // A trouble solved at its root pays back what was spent on it; one that fails leaves people bitter.
  // Without this the orbs spent on troubles never return, and Orbs is a one-way drain (6 crises a game in the simulator).
  mainResult: {
    succeeded: [{ param: 'orbs', dir: 'up', size: 'large' }, { param: 'people', dir: 'up', size: 'small' }],
    failed: [{ param: 'people', dir: 'down', size: 'small' }],
  },

  rules: { ambitionUnanswered: 'turnedAway' },
};

// What is written down about a game, one row per thing the player did and per thing the engine reported.
// Pure: it only reads the engine's state and events, so the page and the simulator both use it.
// No personal data: a game is known by a random id and nothing else.
import { redZones, tide } from '../engine/engine.ts';
import type { Action, GameEvent, GameState } from '../engine/types.ts';

export interface Row {
  game_id: string;
  source: 'play' | 'sim';
  style: string; // 'human', or the name of the automatic player
  content: 'sample' | 'generated';
  seq: number;
  year: number;
  quarter: number;
  kind: 'action' | 'event';
  type: string; // answer, back, turnAway, askAround, turningPoint, endQuarter | crisisStarted, mainResolved, eventHappened, eventIgnored, ended
  ref: string; // which letter, idea, event, trouble or parameter it is about
  choice: string; // a, b, bold, s1, s2
  label: string; // the words of the chosen answer
  outcome: string; // lucky, setback, success, failed, reckless, the result of the year, the ending
  roots: number; orbs: number; aether: number; unity: number; people: number; independence: number; ambio: number;
  tide: number; // what Orbs lose this season, after the action
  red: number; // how many parameters are in the red, after the action
}
export interface Meta { game_id: string; source: 'play' | 'sim'; style: string; content: 'sample' | 'generated' }

/** The rows for one step of a game. `seq` is the number of the first row; the caller adds the number of rows returned. */
export function rowsFor(meta: Meta, seq: number, before: GameState, action: Action, after: GameState, events: GameEvent[]): Row[] {
  if (action.type === 'beginYear') return [];
  const state = { roots: after.params.roots, orbs: after.params.orbs, aether: after.params.aether, unity: after.params.unity, people: after.params.people,
    independence: after.params.independence, ambio: after.params.ambio, tide: after.phase === 'ended' ? 0 : tide(after).orbs, red: redZones(after).length };
  const base = { ...meta, year: before.year, quarter: before.quarter, ...state };
  const out: Row[] = [];
  const add = (kind: Row['kind'], type: string, ref = '', choice = '', label = '', outcome = '') => out.push({ ...base, seq: seq + out.length, kind, type, ref, choice, label, outcome });
  const twist = events.find((e) => e.type === 'twist');
  const backed = events.find((e) => e.type === 'backed');
  const decided = events.find((e) => e.type === 'turningPoint');
  switch (action.type) {
    case 'answer': {
      const t = before.tasks.find((x) => x.id === action.taskId);
      // the id of the letter as it is written, so the same letter is the same row in every game
      const ref = t ? `${t.source.kind}:${t.content.id}` : action.taskId;
      add('action', 'answer', ref, action.answer, t?.content.answers.find((a) => a.id === action.answer)?.label ?? '', twist?.type === 'twist' ? twist.kind : '');
      break;
    }
    case 'ownAnswer': {
      const t = before.tasks.find((x) => x.id === action.taskId);
      // the same letter as its written answers, with the choice "own": what was read from the player's words goes in the outcome
      add('action', 'answer', t ? `${t.source.kind}:${t.content.id}` : action.taskId, 'own', action.own.label, [twist?.type === 'twist' ? twist.kind : '', ...action.own.effects.map((e) => `${e.param}${e.dir === 'up' ? '+' : '-'}${e.size[0]}`)].filter(Boolean).join(' '));
      break;
    }
    case 'plant': add('action', 'plant', '', String(action.after), action.event.title);
      break;
    case 'askAround': { const a = before.ambitions.find((x) => x.id === action.ambitionId); add('action', 'askAround', a?.content.id ?? '', '', '', events.some((e) => e.type === 'asked' && e.reckless) ? 'reckless' : 'sound'); break; }
    case 'back': { const a = before.ambitions.find((x) => x.id === action.ambitionId); add('action', 'back', a?.content.id ?? '', a?.known ? 'asked' : 'blind', '', backed?.type === 'backed' ? backed.outcome : ''); break; }
    case 'turnAway': { const a = before.ambitions.find((x) => x.id === action.ambitionId); add('action', 'turnAway', a?.content.id ?? '', a?.known ? 'asked' : 'blind'); break; }
    case 'turningPoint': add('action', 'turningPoint', before.content?.turningPoint.id ?? '', action.choice, '', decided?.type === 'turningPoint' ? decided.label : ''); break;
    case 'endQuarter': add('action', 'endQuarter', '', '', '', String(before.clock.budget - before.clock.used)); break; // outcome: conversations left unused
  }
  for (const e of events) {
    if (e.type === 'crisisStarted') add('event', 'crisisStarted', `${e.param}:${e.side}`);
    if (e.type === 'crisisCompleted') add('event', 'crisisCompleted', e.param);
    if (e.type === 'mainResolved') add('event', 'mainResolved', before.mains[e.index]?.id ?? '', '', '', e.success ? 'solved' : 'failed');
    if (e.type === 'eventHappened') add('event', 'eventHappened', e.eventId.startsWith('seed') ? 'consequence' : e.eventId);
    if (e.type === 'eventIgnored') add('event', 'eventIgnored', e.eventId);
    if (e.type === 'ended') add('event', 'ended', e.ending.kind === 'lost' ? `${e.ending.param}:${e.ending.side}` : e.ending.pathCode, '', '', e.ending.kind === 'final' ? e.ending.type : e.ending.collapse ? 'collapse' : 'lost');
  }
  return out;
}

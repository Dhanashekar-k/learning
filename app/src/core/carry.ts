// The 7 + 1 cycle's carry-forward of your own misses (Dec 2026).
// A question you marked Missed or Partly on any test stays "still open" on every later test of the same
// track until a later copy of the same question is marked Got it. Copies share an origin: `from` on a
// carried or recalled copy, else the question's own id. Suggestions only: nothing is moved or scheduled.

import type { Curriculum } from './pack';
import type { AnswerState, Assessment, Question, Task } from './types';
import { store } from './store';
import { k } from './progress';
import { attemptIndex, reviewOf } from './dsa';

export interface OpenItem { origin: string; q: Question; a: Assessment; score: 0 | 1; unitLabel: string; copies: number }

const originOf = (q: Question) => (q as any).from || q.id;

/** Cycle assessments (tests and opening tests) of a track in curriculum order. */
export function cycleTests(cur: Curriculum, trackId: string): Assessment[] {
  const order = new Map((cur.unitsOf.get(trackId) || []).map((u, i) => [u.id, i]));
  return cur.pack.assessments.filter((a) => a.trackId === trackId && (a as any).cycle && a.questions?.length)
    .sort((x, y) => (order.get(x.unitId || '') ?? 0) - (order.get(y.unitId || '') ?? 0));
}

/** Items still open before the given unit: the latest self-mark among all copies of a question is Missed or Partly. */
/** The id under which a still-open item is answered again on a later unit (a retry is a copy too). */
export const retryId = (origin: string, unitId: string) => `${origin}~${unitId}`;

export function stillOpen(cur: Curriculum, trackId: string, beforeUnitId?: string): OpenItem[] {
  const order = new Map((cur.unitsOf.get(trackId) || []).map((u, i) => [u.id, i]));
  const limit = beforeUnitId ? order.get(beforeUnitId) ?? Infinity : Infinity;
  const latest = new Map<string, { s: AnswerState; q: Question; a: Assessment; copies: number }>();
  const seen = (o: string, s: AnswerState, q: Question, a: Assessment) => {
    const prev = latest.get(o);
    if (!prev || (s.u || 0) >= (prev.s.u || 0)) latest.set(o, { s, q: prev?.q || q, a: prev?.a || a, copies: (prev?.copies || 0) + 1 });
    else prev.copies++;
  };
  for (const a of cycleTests(cur, trackId)) {
    if ((order.get(a.unitId || '') ?? 0) >= limit) continue;
    for (const q of a.questions || []) {
      const s = store.get<AnswerState>(k.answer(q.id));
      if (s?.selfScore !== undefined) seen(originOf(q), s, q, a);
    }
  }
  for (const [id, s] of store.list<AnswerState>('answer')) {   // retries answered on later units
    const j = id.lastIndexOf('~'); if (j < 0 || s?.selfScore === undefined) continue;
    const o = id.slice(0, j); const at = order.get(id.slice(j + 1));
    if (at === undefined || at >= limit || !latest.has(o)) continue;
    const x = latest.get(o)!; seen(o, s, x.q, x.a);
  }
  const out: OpenItem[] = [];
  for (const [o, x] of latest) if (x.s.selfScore! < 2) out.push({ origin: o, q: x.q, a: x.a, score: x.s.selfScore as 0 | 1, unitLabel: cur.unit.get(x.a.unitId || '')?.label || '', copies: x.copies });
  return out.sort((x, y) => x.score - y.score || (order.get(x.a.unitId || '') ?? 0) - (order.get(y.a.unitId || '') ?? 0));
}

/** DSA: cold, simulation and mock problems on earlier test days, and cold sets placed on a learning day (Day 50's),
 *  that the review queue has not cleared yet. */
export function openColdProblems(cur: Curriculum, beforeUnitId: string): Task[] {
  const units = cur.unitsOf.get('dsa') || []; const i = units.findIndex((u) => u.id === beforeUnitId);
  const ix = attemptIndex(); const out: Task[] = [];
  for (const u of units.slice(0, Math.max(0, i))) {
    const testDay = ['test', 'baseline', 'checkpoint'].includes(u.kind || '');
    for (const t of cur.tasksOfUnit.get(u.id) || []) {
      if (t.type !== 'problem' || !(testDay ? ['cold', 'oa', 'mock'] : ['cold']).includes(t.meta?.role)) continue;
      const r = reviewOf(ix, t.id);
      if (r && !r.done) out.push(t);
    }
  }
  return out;
}

/** True when a unit holds a test of the cycle (DSA test days, design-track tests, weekly opening tests, finals with carried items). */
export const hasCycleTest = (cur: Curriculum, unitId: string) => cur.pack.assessments.some((a) => a.unitId === unitId && (a as any).cycle);

// Actions on progress and the analytics computed from it.
// Nothing here changes progress on its own: every write is the result of an explicit user action.

import { store, rid, localDate } from './store';
import type { Curriculum } from './pack';
import type {
  DoubtState, AnswerState, AttemptState, CustomTaskState, NoteState, Status, Task, TaskState, TimeLogState, TopicState, UnitState,
} from './types';

export const k = {
  task: (id: string) => `task:${id}`, topic: (id: string) => `topic:${id}`, unit: (id: string) => `unit:${id}`,
  answer: (id: string) => `answer:${id}`, note: (id: string) => `note:${id}`, attempt: (id: string) => `attempt:${id}`,
  time: (id: string) => `time:${id}`, custom: (id: string) => `custom:${id}`, lib: (id: string) => `lib:${id}`,
  doubt: (id: string) => `doubt:${id}`,
  settings: 'settings:main',
};

export const taskState = (id: string) => store.get<TaskState>(k.task(id));
export const statusOf = (id: string): Status => taskState(id)?.status || 'backlog';

export function setStatus(task: { id: string; trackId: string }, status: Status, order?: number) {
  const prev = taskState(task.id);
  const now = Date.now();
  const patch: Partial<TaskState> = { status, statusAt: now };
  if (order !== undefined) patch.order = order;
  if (status === 'inprogress' && !prev?.startedAt) patch.startedAt = now;
  if (status === 'done') patch.completedAt = now;
  else if (prev?.completedAt) patch.completedAt = undefined;
  store.put(k.task(task.id), patch);
  if ((prev?.status || 'backlog') !== status) store.log('status', task.id, task.trackId, status);
}

export function patchTask(id: string, patch: Partial<TaskState>) { store.put(k.task(id), patch); }
export function toggleTaskFlag(id: string, flag: 'bookmarked') { const s = taskState(id); store.put(k.task(id), { [flag]: !s?.[flag] }); }
export function toggleSub(id: string, field: 'subtasks' | 'steps', sub: string) {
  const s = taskState(id);
  const m = { ...(s?.[field] || {}) };
  m[sub] = !m[sub];
  store.put(k.task(id), { [field]: m });
}

export const topicState = (id: string) => store.get<TopicState>(k.topic(id));
export function patchTopic(id: string, patch: Partial<TopicState>) { store.put(k.topic(id), patch); }
export function toggleTopicCheck(id: string, item: string) {
  const s = topicState(id); const m = { ...(s?.checklist || {}) }; m[item] = !m[item]; store.put(k.topic(id), { checklist: m });
}
export const unitState = (id: string) => store.get<UnitState>(k.unit(id));
export function toggleUnitCheck(id: string, item: string) {
  const s = unitState(id); const m = { ...(s?.checklist || {}) }; m[item] = !m[item];
  store.put(k.unit(id), { checklist: m, startedAt: s?.startedAt || localDate() });
}
export function setUnitDone(id: string, trackId: string, done: boolean) {
  store.put(k.unit(id), { doneAt: done ? localDate() : undefined });
  store.log(done ? 'unit-done' : 'unit-reopen', id, trackId);
}

export const answerOf = (id: string) => store.get<AnswerState>(k.answer(id));
export function saveAnswer(id: string, patch: Partial<AnswerState>, trackId?: string) {
  const had = !!answerOf(id)?.text;
  store.put(k.answer(id), patch);
  if (!had && patch.text) store.log('answer', id, trackId);
}

export function addNote(n: Omit<NoteState, 'u' | 'd' | 'createdAt'>): string {
  const id = rid('n');
  store.set(k.note(id), { ...n, createdAt: Date.now() });
  store.log('note', id, n.trackId);
  return id;
}
export const notes = () => store.list<NoteState>('note').sort((a, b) => b[1].createdAt - a[1].createdAt);
export const notesFor = (targetId: string) => notes().filter(([, n]) => n.target?.id === targetId);

export function logTime(t: Omit<TimeLogState, 'u' | 'd'>) { store.set(k.time(rid('t')), t); store.log('time', t.targetId, t.trackId, String(t.minutes)); }
export const timeLogs = () => store.list<TimeLogState>('time');

export const customTasks = () => store.list<CustomTaskState>('custom');
export function addCustomTask(t: Omit<CustomTaskState, 'u' | 'd' | 'createdAt'>) { const id = 'x-' + rid(); store.set(k.custom(id), { ...t, createdAt: Date.now() }); return id; }

/** Curriculum tasks plus the learner's own tasks, as one list of Task objects (custom ids start with "x-"). */
export function allTasks(cur: Curriculum): Task[] {
  const extra: Task[] = customTasks().map(([id, c]) => ({
    id, trackId: c.trackId, unitId: c.unitId || '', topicId: c.topicId || '', title: c.title, type: c.type || 'task',
    group: 'My tasks', minutes: c.minutes || 0, required: false, origin: 'new', detail: c.detail, difficulty: c.difficulty,
    meta: { custom: true },
  }));
  return [...cur.pack.tasks, ...extra];
}

export const attempts = () => store.list<AttemptState>('attempt').map(([, a]) => a).filter((a) => !a.del);

// ====================================================================== analytics
// Definitions (also shown in the app):
// * A task is complete only when its status is Completed. Opening, reading or bookmarking never counts.
// * Progress % = minutes of completed required tasks / minutes of all required tasks in the scope.
//   Each curriculum task belongs to exactly one unit, module and track, so scopes nest without double counting,
//   and the overall figure is computed from the summed minutes, not averaged from track percentages.
// * Optional tasks (stretch, news, extras, optional practice) and your own tasks are counted separately.
export interface Prog {
  reqTotal: number; reqDone: number; reqMin: number; reqMinDone: number; optTotal: number; optDone: number;
  inProgress: number; revision: number; pct: number; countPct: number;
}
export function progressOf(tasks: Task[]): Prog {
  const p: Prog = { reqTotal: 0, reqDone: 0, reqMin: 0, reqMinDone: 0, optTotal: 0, optDone: 0, inProgress: 0, revision: 0, pct: 0, countPct: 0 };
  for (const t of tasks) {
    const s = statusOf(t.id);
    if (s === 'inprogress') p.inProgress++;
    if (s === 'revision') p.revision++;
    if (t.required) {
      p.reqTotal++; p.reqMin += t.minutes;
      if (s === 'done') { p.reqDone++; p.reqMinDone += t.minutes; }
    } else {
      p.optTotal++; if (s === 'done') p.optDone++;
    }
  }
  p.pct = p.reqMin ? (100 * p.reqMinDone) / p.reqMin : p.reqTotal ? (100 * p.reqDone) / p.reqTotal : 0;
  p.countPct = p.reqTotal ? (100 * p.reqDone) / p.reqTotal : 0;
  return p;
}
export const trackProgress = (cur: Curriculum, trackId: string) => progressOf(cur.tasksOfTrack.get(trackId) || []);
export const unitProgress = (cur: Curriculum, unitId: string) => progressOf(cur.tasksOfUnit.get(unitId) || []);
export function moduleProgress(cur: Curriculum, moduleId: string) {
  const m = cur.module.get(moduleId);
  return progressOf((m?.unitIds || []).flatMap((u) => cur.tasksOfUnit.get(u) || []));
}
export const overallProgress = (cur: Curriculum) => progressOf(cur.pack.tasks);

export function fmtPct(x: number) { return x > 0 && x < 1 ? '<1%' : `${Math.round(x)}%`; }
export function fmtMin(m: number) { const h = Math.floor(m / 60), r = Math.round(m % 60); return h ? (r ? `${h} h ${r} min` : `${h} h`) : `${r} min`; }

/** Events per local date across all devices, for the activity history. */
export function activityByDay(): Map<string, { n: number; done: number; tracks: Record<string, number> }> {
  const out = new Map<string, { n: number; done: number; tracks: Record<string, number> }>();
  for (const [, a] of store.list<any>('act')) {
    const day = out.get(a.date) || { n: 0, done: 0, tracks: {} };
    for (const e of a.events || []) {
      day.n++;
      if (e.k === 'status' && e.v === 'done') day.done++;
      if (e.tr) day.tracks[e.tr] = (day.tracks[e.tr] || 0) + 1;
    }
    out.set(a.date, day);
  }
  return out;
}

/** Completed tasks grouped by local date of completion (from task records, not the event log). */
export function completionsByDay(cur: Curriculum) {
  const m = new Map<string, number>();
  for (const [id, s] of store.list<TaskState>('task')) {
    if (s.status === 'done' && s.completedAt && cur.task.has(id)) {
      const d = localDate(s.completedAt);
      m.set(d, (m.get(d) || 0) + 1);
    }
  }
  return m;
}

export function minutesLoggedBy(trackId?: string) {
  return timeLogs().filter(([, t]) => !trackId || t.trackId === trackId).reduce((a, [, t]) => a + (t.minutes || 0), 0);
}

export function assessmentStats(cur: Curriculum, trackId?: string) {
  let total = 0, answered = 0, scored = 0, score = 0;
  for (const a of cur.pack.assessments) {
    if (trackId && a.trackId !== trackId) continue;
    for (const q of a.questions || []) {
      total++;
      const s = answerOf(q.id);
      if (s?.text?.trim()) answered++;
      if (s?.selfScore !== undefined) { scored++; score += s.selfScore; }
    }
  }
  // topic questions count too
  for (const t of cur.pack.topics) {
    if (trackId && t.trackId !== trackId) continue;
    for (const q of t.questions || []) {
      total++;
      const s = answerOf(q.id);
      if (s?.text?.trim()) answered++;
      if (s?.selfScore !== undefined) { scored++; score += s.selfScore; }
    }
  }
  return { total, answered, scored, avg: scored ? score / scored : 0 };
}

// ------------------------------------------------------------------ questions and doubts
export function addDoubt(d: Pick<DoubtState, 'text' | 'trackId' | 'target'>): string {
  const id = rid('q');
  store.set(k.doubt(id), { ...d, status: 'open', createdAt: Date.now() });
  store.log('doubt', id, d.trackId);
  return id;
}
export const doubts = () => store.list<DoubtState>('doubt').sort((a, b) => b[1].createdAt - a[1].createdAt);
export const doubtsFor = (targetId: string) => doubts().filter(([, q]) => q.target?.id === targetId);

// ------------------------------------------------------------------ where you are in a track
// Curriculum days and weeks are units of material, not dates. A unit counts as done in proportion
// to the minutes of its required tasks that are Completed, so half of Day 1 is 0.5 days whatever
// the calendar says, and days without study change nothing.

/** Fraction of a unit's required work that is complete (0..1), weighted by task minutes. */
export function unitFraction(cur: Curriculum, unitId: string): number {
  const p = progressOf(cur.tasksOfUnit.get(unitId) || []);
  if (p.reqMin > 0) return p.reqMinDone / p.reqMin;
  return p.reqTotal ? p.reqDone / p.reqTotal : 0;
}

export interface Position {
  label: string; total: number; done: number; remaining: number; pct: number;
  /** Test units of the 7 + 1 cycle (not days or weeks of material); total counts them too. */
  tests: number;
  reqMinLeft: number; allMinLeft: number; reqMin: number; studiedMin: number;
  targetDays: number; start?: string; startFrom?: 'set' | 'activity'; elapsedDays?: number; targetEnd?: string;
}

const DAY = 864e5;
const dateOnly = (s: string) => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
export function addDays(s: string, n: number) { const d = dateOnly(s); d.setDate(d.getDate() + n); return localDate(d.getTime()); }
export function daysBetween(a: string, b: string) { return Math.round((dateOnly(b).getTime() - dateOnly(a).getTime()) / DAY); }

/** The first local date with any recorded activity in the track (status change, answer, attempt, note, time). */
export function firstActivity(trackId: string): string | undefined {
  let first: string | undefined;
  for (const [, a] of store.list<any>('act')) for (const e of a.events || []) if (e.tr === trackId) { const d = localDate(e.t); if (!first || d < first) first = d; }
  for (const [, t] of timeLogs()) if (t.trackId === trackId && t.date && (!first || t.date < first)) first = t.date;
  return first;
}

export function trackStartOf(trackId: string): { date?: string; from?: 'set' | 'activity' } {
  const set = store.get<any>(k.settings)?.trackStart?.[trackId];
  if (set) return { date: set, from: 'set' };
  const a = firstActivity(trackId);
  return a ? { date: a, from: 'activity' } : {};
}

export function positionOf(cur: Curriculum, trackId: string, today = localDate()): Position {
  const t = cur.track.get(trackId)!;
  const units = cur.unitsOf.get(trackId) || [];
  let done = 0, reqMin = 0, reqMinDone = 0, allMin = 0, allMinDone = 0;
  for (const u of units) {
    done += unitFraction(cur, u.id);
    for (const x of cur.tasksOfUnit.get(u.id) || []) {
      const fin = statusOf(x.id) === 'done';
      allMin += x.minutes; if (fin) allMinDone += x.minutes;
      if (x.required) { reqMin += x.minutes; if (fin) reqMinDone += x.minutes; }
    }
  }
  const total = units.length;
  const tests = units.filter((u) => u.kind === 'test' || (u.kind === 'final' && /^(Final test|Test \d)/.test(u.label))).length;
  const per = t.unitLabel === 'Week' ? 7 : 1;
  const st = trackStartOf(trackId);
  const pos: Position = {
    label: t.unitLabel, total, tests, done, remaining: Math.max(0, total - done), pct: total ? (100 * done) / total : 0,
    reqMinLeft: reqMin - reqMinDone, allMinLeft: allMin - allMinDone, reqMin, studiedMin: minutesLoggedBy(trackId),
    targetDays: total * per,
  };
  if (st.date) {
    pos.start = st.date; pos.startFrom = st.from;
    pos.elapsedDays = Math.max(0, daysBetween(st.date, today)) + 1;
    pos.targetEnd = addDays(st.date, pos.targetDays - 1);
  }
  return pos;
}

/** "50 days and 7 tests" (or "52 weeks" when a track has no test units). */
export function unitsPhrase(p: Position) {
  const l = p.label.toLowerCase(); const n = p.total - p.tests;
  return p.tests ? `${n} ${l}s + ${p.tests} test ${l}${p.tests === 1 ? '' : 's'}` : `${p.total} ${l}s`;
}

/** "3.5" rather than "3.50", "0.25" kept, whole numbers without decimals. */
export function fmtUnits(x: number) {
  const r = Math.round(x * 100) / 100;
  return Number.isInteger(r) ? String(r) : r.toFixed(2).replace(/0$/, '');
}
export function fmtSpan(days: number) {
  if (days < 14) return `${days} day${days === 1 ? '' : 's'}`;
  const w = Math.floor(days / 7), d = days % 7;
  return `${w} week${w === 1 ? '' : 's'}${d ? ` ${d} day${d === 1 ? '' : 's'}` : ''}`;
}

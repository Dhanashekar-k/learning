// Actions on progress and the analytics computed from it.
// Nothing here changes progress on its own: every write is the result of an explicit user action.

import { store, rid, localDate } from './store';
import type { Curriculum } from './pack';
import type {
  AnswerState, AttemptState, CustomTaskState, NoteState, Status, Task, TaskState, TimeLogState, TopicState, UnitState,
} from './types';

export const k = {
  task: (id: string) => `task:${id}`, topic: (id: string) => `topic:${id}`, unit: (id: string) => `unit:${id}`,
  answer: (id: string) => `answer:${id}`, note: (id: string) => `note:${id}`, attempt: (id: string) => `attempt:${id}`,
  time: (id: string) => `time:${id}`, custom: (id: string) => `custom:${id}`, lib: (id: string) => `lib:${id}`,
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

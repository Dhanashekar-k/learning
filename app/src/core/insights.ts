// Calendar and pattern figures: when you study, how much, and where the current pace leads.
// Everything here is information only. Nothing is scheduled or marked late.
import { store, localDate } from './store';
import type { Curriculum } from './pack';
import type { TaskState, TimeLogState } from './types';
import { addDays, daysBetween, statusOf } from './progress';

export interface Session { id: string; date: string; start?: number; minutes: number; trackId: string; targetId: string; timed: boolean }
export interface DayStat {
  date: string; min: number; sessions: Session[]; done: string[]; doneMin: number; actions: number; tracks: Record<string, number>;
}

/** Logged study time as sessions. Timer logs know their start; a manual log is placed just before the moment it was saved,
 *  but only when it was saved on the day it is for (otherwise its time of day is unknown). */
export function sessions(): Session[] {
  const out: Session[] = [];
  for (const [id, t] of store.list<TimeLogState>('time')) {
    if (!t.minutes || !t.date) continue;
    let start: number | undefined = t.startedAt, timed = !!t.startedAt;
    if (!start && t.u && localDate(t.u) === t.date) start = t.u - t.minutes * 60000;
    out.push({ id, date: t.date, start, minutes: t.minutes, trackId: t.trackId, targetId: t.targetId, timed });
  }
  return out.sort((a, b) => (a.start || 0) - (b.start || 0));
}

export function dayStats(cur: Curriculum): Map<string, DayStat> {
  const m = new Map<string, DayStat>();
  const day = (d: string) => { let x = m.get(d); if (!x) { x = { date: d, min: 0, sessions: [], done: [], doneMin: 0, actions: 0, tracks: {} }; m.set(d, x); } return x; };
  for (const s of sessions()) { const x = day(s.date); x.min += s.minutes; x.sessions.push(s); x.tracks[s.trackId] = (x.tracks[s.trackId] || 0) + s.minutes; }
  for (const [id, s] of store.list<TaskState>('task')) {
    if (s.status !== 'done' || !s.completedAt) continue;
    const t = cur.task.get(id); if (!t) continue;
    const x = day(localDate(s.completedAt)); x.done.push(id); x.doneMin += t.minutes;
    if (!x.tracks[t.trackId]) x.tracks[t.trackId] = 0;
  }
  for (const [, a] of store.list<any>('act')) { if (a.date) day(a.date).actions += (a.events || []).length; }
  return m;
}

/** Minutes studied in each hour of the day (0–23), spreading each session over the hours it covers. */
export function hourProfile(list = sessions()): number[] {
  const h = new Array(24).fill(0);
  for (const s of list) {
    if (!s.start) continue;
    let t = s.start; let left = s.minutes;
    while (left > 0) {
      const d = new Date(t); const inHour = Math.min(left, 60 - d.getMinutes());
      h[d.getHours()] += inHour; left -= inHour; t += inHour * 60000;
    }
  }
  return h;
}

/** Actions (status changes, answers, attempts, notes) by hour of day: a fallback when little time is logged. */
export function actionHours(): number[] {
  const h = new Array(24).fill(0);
  for (const [, a] of store.list<any>('act')) for (const e of a.events || []) h[new Date(e.t).getHours()]++;
  return h;
}

export const PARTS = [
  { id: 'morning', label: 'Morning', range: '5 am–12 pm', hours: [5, 6, 7, 8, 9, 10, 11] },
  { id: 'afternoon', label: 'Afternoon', range: '12–5 pm', hours: [12, 13, 14, 15, 16] },
  { id: 'evening', label: 'Evening', range: '5–9 pm', hours: [17, 18, 19, 20] },
  { id: 'night', label: 'Night', range: '9 pm–5 am', hours: [21, 22, 23, 0, 1, 2, 3, 4] },
] as const;
export function partsOf(hours: number[]) { return PARTS.map((p) => ({ ...p, v: (p.hours as readonly number[]).reduce((a: number, x: number) => a + hours[x], 0) })); }

/** Average minutes per weekday, Monday first, over the days between from and to (inclusive). */
export function weekdayProfile(days: Map<string, DayStat>, from: string, to: string): number[] {
  const sum = new Array(7).fill(0), n = new Array(7).fill(0);
  for (let d = from; d <= to; d = addDays(d, 1)) {
    const w = (new Date(d + 'T12:00:00').getDay() + 6) % 7;
    n[w]++; sum[w] += days.get(d)?.min || 0;
  }
  return sum.map((s, i) => (n[i] ? s / n[i] : 0));
}

const active = (x?: DayStat) => !!x && (x.min > 0 || x.done.length > 0 || x.actions > 0);

/** Current streak counts today if active, otherwise it runs up to yesterday (today is not over yet). */
export function streaks(days: Map<string, DayStat>, today = localDate()) {
  let current = 0;
  let d = active(days.get(today)) ? today : addDays(today, -1);
  while (active(days.get(d))) { current++; d = addDays(d, -1); }
  const dates = [...days.keys()].filter((x) => active(days.get(x))).sort();
  let longest = 0, run = 0, prev = '';
  for (const x of dates) { run = prev && daysBetween(prev, x) === 1 ? run + 1 : 1; longest = Math.max(longest, run); prev = x; }
  return { current, longest, activeDays: dates.length };
}

/** Monday of the week that contains date. */
export function weekStart(date: string) { const w = (new Date(date + 'T12:00:00').getDay() + 6) % 7; return addDays(date, -w); }

export function minutesBetween(days: Map<string, DayStat>, from: string, to: string) {
  let m = 0; for (let d = from; d <= to; d = addDays(d, 1)) m += days.get(d)?.min || 0; return m;
}

/** Where the last four weeks' pace leads, per track: required minutes completed per week against required minutes left. */
export function heading(cur: Curriculum, today = localDate(), windowDays = 28) {
  const from = addDays(today, -(windowDays - 1));
  return cur.tracks.map((t) => {
    let left = 0, recent = 0;
    for (const x of cur.tasksOfTrack.get(t.id) || []) {
      if (!x.required) continue;
      const st = store.get<TaskState>('task:' + x.id);
      if (statusOf(x.id) !== 'done') { left += x.minutes; continue; }
      if (st?.completedAt && localDate(st.completedAt) >= from) recent += x.minutes;
    }
    const perWeek = (recent * 7) / windowDays;
    const weeks = perWeek > 0 ? left / perWeek : Infinity;
    const finish = Number.isFinite(weeks) && weeks < 520 ? addDays(today, Math.ceil(weeks * 7)) : undefined;
    return { track: t, leftMin: left, perWeekMin: perWeek, weeks, finish };
  });
}

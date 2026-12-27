// The DSA 40 method, ported from the DSA 40 Tracker: attempt classification, the review queue,
// checkpoint gates, levels and the text blocks for the (optional) coach.
// Suggestions only: nothing here reschedules, skips or selects work.

import type { Curriculum } from './pack';
import type { AttemptState, LibraryEntry, Task } from './types';
import { attempts, unitState } from './progress';
import { localDate } from './store';

export type Outcome = 'independent' | 'recalled' | 'hinted' | 'read' | 'unsolved';
export const OUT: Record<Outcome, [string, string]> = {
  independent: ['Independent', 'ok'], recalled: ['Remembered', 'rec'], hinted: ['Hinted', 'hint'], read: ['Read solution', 'read'], unsolved: ['Unsolved', 'miss'],
};
export const OUT_ORDER: Outcome[] = ['independent', 'recalled', 'hinted', 'read', 'unsolved'];
export const HINTS: [string, string][] = [['0', 'None'], ['1', 'Level 1: a nudge'], ['2', 'Level 2: bottleneck named'], ['3', 'Level 3: key idea'], ['4', 'Level 4: pseudocode'], ['5', 'Read or watched a full solution']];
export const STEPS: [string, string, string][] = [
  ['s12', 'Misread the problem (steps 1 and 2)', 'Write the contract and two examples before you think about an approach.'],
  ['s3', 'No brute force (step 3)', 'A comprehension gap. For five problems, state only the brute force and its cost; do not solve them.'],
  ['s5', 'Could not find the key idea (step 5)', 'A recognition gap. Redo the "When the question changes" drills for the topic, and ask the coach for three look-alike problems to classify without solving.'],
  ['s6', 'Picked the wrong tool (step 6)', 'A precondition gap. For each tool you know, state the input on which it gives a wrong answer.'],
  ['s7', 'Right idea, could not code it (step 7)', 'A fluency gap. Rebuild the primitive from its invariant three times on three different days.'],
  ['edge', 'Missed edge cases', 'Run the adversarial list (empty, one element, duplicates, negatives, answer at either end, no answer) before every submit.'],
  ['tle', 'Too slow', 'Compute the budget from the constraints before choosing an approach.'],
  ['time', 'Ran out of time', 'Give steps 1 to 5 ten minutes at most; be typing by minute 12 on a medium.'],
];
export const STEP = Object.fromEntries(STEPS.map((s) => [s[0], s]));
export const LEVELS: [number, string, string][] = [[0, 'Recall-dependent', 'Solves mostly what has been seen before.'], [25, 'Foundations forming', 'Starts unfamiliar mediums correctly and finishes some.'], [45, 'Assessment-viable', 'Finishes about half of unfamiliar mediums in time.'], [65, 'Interview-ready on core topics', 'The final-day target.'], [85, 'Strong', 'Consistent on mediums; ready to push hards.']];
export const MODES: Record<string, [string, string]> = {
  repair: ['Repair', "Core problems only. Replace the optional problems with review-queue re-solves and your checkpoint misses. If you miss the first two core problems, ask the coach for two easier ones on today's topic."],
  steady: ['Steady', 'Core problems, then "More practice" if time remains. Skip stretch.'],
  push: ['Push', 'Core problems, then stretch. Take five minutes off each time limit.'],
};
export const COLD = new Set(['cold', 'mixed', 'oa', 'mock']);
// Gates: the baseline (Day 1) and Tests 1 to 6 of the 7 + 1 cycle, read from the curriculum by unit kind so a
// renumbered plan needs no code change; Test 7 (kind "final", after Day 50) is the final measurement.
const GATE_KINDS = new Set(['baseline', 'checkpoint', 'test']);
export const gateUnits = (cur: Curriculum) => (cur.unitsOf.get('dsa') || []).filter((u) => GATE_KINDS.has(u.kind || ''));
export const finalUnit = (cur: Curriculum) => (cur.unitsOf.get('dsa') || []).find((u) => u.kind === 'final');

export function outcome(a: AttemptState): Outcome {
  if (a.result !== 'ac') return 'unsolved';
  if (a.hint >= 5) return 'read';
  if (a.hint >= 1) return 'hinted';
  if (a.prior === 'known') return 'recalled';
  return 'independent';
}
export const needsWork = (a: AttemptState) => { const o = outcome(a); return o === 'unsolved' || o === 'read' || o === 'hinted' || a.explain === false; };
export const isClean = (a: AttemptState) => a.result === 'ac' && a.hint === 0 && a.explain !== false;
export function outLabel(a: AttemptState) {
  const o = outcome(a); const base = OUT[o][0] + (o === 'hinted' ? ' L' + a.hint : '');
  if (a.review) { if (isClean(a)) return 'Clean re-solve'; if (o === 'recalled') return 'Re-solved but not explained'; return 'Re-solve: ' + base; }
  return base;
}

/** Attempts grouped by task, oldest first. */
export function attemptIndex(): Map<string, AttemptState[]> {
  const ix = new Map<string, AttemptState[]>();
  for (const a of attempts().sort((x, y) => x.t - y.t)) { if (!ix.has(a.taskId)) ix.set(a.taskId, []); ix.get(a.taskId)!.push(a); }
  return ix;
}

// ------------------------------------------------------------------ model loops and solutions (locked documents)
/** Task ids with at least one logged attempt. */
export const attemptedTasks = () => new Set(attempts().map((a) => a.taskId));
/** A model 7-step loop or solutions document stays locked (out of the library list, search and reading) until
 * its problem has a logged attempt, so you compare your reasoning with it only after you have tried. */
export const isLocked = (l: LibraryEntry | undefined, done: Set<string> = attemptedTasks()) => !!l?.lockedBy && !done.has(l.lockedBy);
/** The library as you may see it now: locked documents left out. */
export function visibleLibrary(cur: Curriculum): LibraryEntry[] {
  const done = attemptedTasks();
  return cur.pack.library.filter((l) => !isLocked(l, done));
}
/** The two locked documents of a problem task, and whether they are open yet. */
export function modelDocs(cur: Curriculum, task: Task) {
  const loop = task.meta?.modelLoop ? cur.lib.get(task.meta.modelLoop) : undefined;
  const sol = task.meta?.solutions ? cur.lib.get(task.meta.solutions) : undefined;
  return { loop, sol, open: attemptedTasks().has(task.id) };
}

function addDays(s: string, n: number) { const [y, m, d] = s.split('-').map(Number); const dt = new Date(y, m - 1, d + n); return localDate(dt.getTime()); }

export interface ReviewItem { taskId: string; due?: string; why?: string; streak?: number; need?: number; done?: boolean }
/** The suggested re-solve date for a task, from the original method's spacing. A suggestion only. */
export function reviewOf(ix: Map<string, AttemptState[]>, taskId: string): ReviewItem | null {
  const at = ix.get(taskId); if (!at?.length) return null;
  let j = -1; for (let i = at.length - 1; i >= 0; i--) if (needsWork(at[i])) { j = i; break; }
  if (j < 0) return null;
  const o = outcome(at[j]); const heavy = o === 'unsolved' || o === 'read'; const need = heavy ? 2 : 1; const streak = at.length - 1 - j;
  if (streak >= need) return { taskId, done: true };
  const last = at[at.length - 1]; const gap = streak === 0 ? (heavy ? 2 : o === 'hinted' ? 3 : 4) : 6;
  const why = o === 'unsolved' ? 'Unsolved' : o === 'read' ? 'Read the solution' : o === 'hinted' ? 'Needed hint level ' + at[j].hint : 'Solved but could not explain it';
  return { taskId, due: addDays(localDate(last.t), gap), why, streak, need };
}
export function reviewLists(ix: Map<string, AttemptState[]>) {
  const t = localDate(); const due: ReviewItem[] = []; const later: ReviewItem[] = []; let retired = 0;
  for (const id of ix.keys()) { const r = reviewOf(ix, id); if (!r) continue; if (r.done) { retired++; continue; } (r.due! <= t ? due : later).push(r); }
  const by = (a: ReviewItem, b: ReviewItem) => (a.due! < b.due! ? -1 : a.due! > b.due! ? 1 : 0);
  return { due: due.sort(by), later: later.sort(by), retired };
}

const dayN = (cur: Curriculum, t: Task) => cur.unit.get(t.unitId)?.label || '';

export function gate(cur: Curriculum, ix: Map<string, AttemptState[]>, unitId: string) {
  const ps = (cur.tasksOfUnit.get(unitId) || []).filter((t) => t.meta?.role === 'cold');
  const g = { day: cur.unit.get(unitId)?.n || 0, label: cur.unit.get(unitId)?.label || '', unitId, total: ps.length, n: 0, ok: 0, known: 0, todo: 0, rate: null as number | null, mode: null as string | null };
  for (const p of ps) { const a = ix.get(p.id)?.[0]; if (!a) { g.todo++; continue; } if (a.prior === 'known') { g.known++; continue; } g.n++; if (outcome(a) === 'independent') g.ok++; }
  g.rate = g.n ? Math.round((100 * g.ok) / g.n) : null;
  g.mode = g.n < 3 ? null : g.rate! >= 70 ? 'push' : g.rate! >= 40 ? 'steady' : 'repair';
  return g;
}
export const dayDone = (unitId: string) => !!unitState(unitId)?.doneAt;
export function modeFor(cur: Curriculum, ix: Map<string, AttemptState[]>, n: number) {
  let m: ReturnType<typeof gate> | null = null;
  for (const u of gateUnits(cur)) if (u.n < n && dayDone(u.id)) { const G = gate(cur, ix, u.id); if (G.mode) m = G; }
  return m;
}
export function coldFirsts(cur: Curriculum, ix: Map<string, AttemptState[]>) {
  const out: { p: Task; a: AttemptState }[] = [];
  for (const t of cur.tasksOfTrack.get('dsa') || []) { if (!COLD.has(t.meta?.role)) continue; const a = ix.get(t.id)?.[0]; if (a) out.push({ p: t, a }); }
  return out.sort((x, y) => x.a.t - y.a.t);
}
export function level(cur: Curriculum, ix: Map<string, AttemptState[]>) {
  const med = coldFirsts(cur, ix).filter((x) => x.p.difficulty === 'Medium' && x.a.prior !== 'known').slice(-20);
  if (med.length < 5) return { n: med.length } as { n: number; ok?: number; rate?: number; lv?: number };
  const ok = med.filter((x) => outcome(x.a) === 'independent' && x.a.minutes <= (x.p.meta?.limit || x.p.minutes)).length;
  const rate = Math.round((100 * ok) / med.length); let lv = 0; LEVELS.forEach((L, i) => { if (rate >= L[0]) lv = i; });
  return { n: med.length, ok, rate, lv };
}
export function topicStats(cur: Curriculum, ix: Map<string, AttemptState[]>) {
  const tr = cur.track.get('dsa'); const m: Record<string, any> = {};
  for (const t of tr?.topics || []) m[t.id] = { id: t.id, name: t.name, n: 0, ok: 0, cn: 0, cok: 0, steps: {} as Record<string, number> };
  for (const [tid, at] of ix) {
    const p = cur.task.get(tid); if (!p || p.trackId !== 'dsa') continue; const t = m[p.meta?.dsaTopic]; if (!t) continue;
    const a = at[0]; t.n++; const ind = outcome(a) === 'independent'; if (ind) t.ok++;
    if (COLD.has(p.meta?.role) && a.prior !== 'known') { t.cn++; if (ind) t.cok++; }
    for (const x of at) for (const s of x.tags || []) t.steps[s] = (t.steps[s] || 0) + 1;
  }
  return Object.values(m);
}
export function stepCounts() {
  const c: Record<string, number> = {};
  for (const a of attempts()) for (const s of a.tags || []) if (STEP[s]) c[s] = (c[s] || 0) + 1;
  return Object.entries(c).sort((a, b) => b[1] - a[1]);
}

// ------------------------------------------------------------------ coach text (copy to clipboard)
const probLine = (p: Task) => `${p.title} (${p.difficulty}) ${p.url}`;
export function modeLine(cur: Curriculum, ix: Map<string, AttemptState[]>, n: number) {
  const m = modeFor(cur, ix, n);
  return m ? `${MODES[m.mode!][0]} (${m.label} cold set: ${m.ok} of ${m.n} solved independently)` : 'Steady (no test result yet)';
}
export function txLesson(cur: Curriculum, ix: Map<string, AttemptState[]>, unitId: string, discovery: string) {
  const u = cur.unit.get(unitId)!;
  return `[DSA50 LESSON] ${u.label}: ${u.title}\nMode: ${modeLine(cur, ix, u.n)}\n\nMy attempt at the before-the-lesson task:\n${discovery.trim() || '(nothing written yet; ask me for it first)'}\n\nTeach this day's lesson card, one idea at a time. I will say "move on".`;
}
export function txHint(cur: Curriculum, p: Task, lvl: string, tried: string) {
  return `[DSA50 HINT] ${dayN(cur, p)}. ${probLine(p)}\nHint level requested: ${lvl}. Give only this level.\n\nWhat I have tried and where I am stuck:\n${tried.trim() || '(not written; ask me first)'}`;
}
export function txAttempt(cur: Curriculum, a: AttemptState) {
  const p = cur.task.get(a.taskId)!; const role = cur.track.get('dsa')?.roles?.find((r) => r.id === p.meta?.role)?.name.toLowerCase() || p.group;
  const steps = (a.tags || []).map((t) => STEP[t]?.[1] || t).join('; ');
  return `[DSA50 ATTEMPT] ${dayN(cur, p)}, ${role}${a.review ? ' (re-solve)' : ''}\nProblem: ${probLine(p)}\nDate: ${localDate(a.t)}. Time: ${a.minutes} min (limit ${p.meta?.limit || p.minutes}).\nBefore starting: ${a.review ? 're-solve of a problem I have attempted before' : a.prior === 'new' ? 'never seen it' : a.prior === 'seen' ? 'seen it, did not remember the solution' : 'remembered the solution'}.\nHelp used: ${HINTS[a.hint][1]}.\nResult: ${a.result === 'ac' ? 'accepted' : a.result === 'partial' ? 'partly passing' : 'not solved'}. Could explain why it works: ${a.explain === false ? 'no' : 'yes'}.\nTracker logged it as: ${outLabel(a)}.\nWhere it broke: ${steps || 'nothing tagged'}.\n\nMy approach:\n${a.approach || '(not written)'}\n\nWhy it works (the invariant):\n${a.why || '(not written)'}\n\nMy code:\n\`\`\`python\n${a.code || '# not pasted'}\n\`\`\`\n\nReview this attempt as the project instructions describe and end with the COACH FEEDBACK block.`;
}
export function txDay(cur: Curriculum, ix: Map<string, AttemptState[]>, unitId: string, note: string) {
  const u = cur.unit.get(unitId)!; const lines: string[] = [];
  const ps = (cur.tasksOfUnit.get(unitId) || []).filter((t) => t.type === 'problem');
  for (const p of ps) for (const a of ix.get(p.id) || []) lines.push(`- ${p.title} [${p.meta?.role}]: ${outLabel(a)}, ${a.minutes} min${(a.tags || []).length ? ', broke at ' + a.tags.join(', ') : ''}${a.explain === false ? ', could not explain' : ''}`);
  const todo = ps.filter((p) => p.required && !ix.get(p.id)).map((p) => p.title);
  return `[DSA50 DAY] ${u.label}: ${u.title}\nMode: ${modeLine(cur, ix, u.n)}\nAttempts:\n${lines.join('\n') || '- none logged'}\nRequired problems not attempted: ${todo.join(', ') || 'none'}\n\nMy day note:\n${note.trim() || '(not written)'}\n\nTell me what today shows and the one thing to change tomorrow.`;
}
export function txSnapshot(cur: Curriculum, ix: Map<string, AttemptState[]>) {
  const L: string[] = [`[DSA50 SNAPSHOT] ${localDate()}`];
  const lv = level(cur, ix);
  L.push('Level: ' + (lv.n < 5 ? `not enough cold mediums yet (${lv.n} logged, 5 needed)` : `${lv.lv}, ${LEVELS[lv.lv!][1]} (last ${lv.n} cold mediums: ${lv.rate}% independent inside the limit)`) + '.');
  const by: Record<string, [number, number]> = { Easy: [0, 0], Medium: [0, 0], Hard: [0, 0] }; let known = 0;
  for (const x of coldFirsts(cur, ix)) { if (x.a.prior === 'known') { known++; continue; } const b = by[x.p.difficulty || 'Medium']; if (!b) continue; b[1]++; if (outcome(x.a) === 'independent') b[0]++; }
  L.push(`Cold problems, first attempts, independent of attempted: Easy ${by.Easy.join('/')}, Medium ${by.Medium.join('/')}, Hard ${by.Hard.join('/')}. Excluded because remembered: ${known}.`);
  const ts = topicStats(cur, ix).filter((t: any) => t.n);
  L.push('By topic (independent of first attempts): ' + (ts.map((t: any) => `${t.name} ${t.ok}/${t.n}`).join('; ') || 'none yet') + '.');
  const sc = stepCounts(); L.push('Where attempts break: ' + (sc.map((s) => `${STEP[s[0]][1]} x${s[1]}`).join('; ') || 'nothing tagged yet') + '.');
  const rl = reviewLists(ix); L.push(`Review queue: ${rl.due.length} due now; ${rl.later.length} scheduled.`);
  return L.join('\n');
}

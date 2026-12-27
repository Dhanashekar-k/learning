import { describe, it, expect, beforeEach, beforeAll } from 'vitest';
import { readFileSync, existsSync } from 'node:fs';
import { StateStore, store, newer, localDate } from '../src/core/store';
import { closeDb, wipeLocal } from '../src/core/idb';
import { Curriculum, validatePack, saveLocalPack, loadLocalPack, libraryText } from '../src/core/pack';
import { progressOf, setStatus, statusOf, trackProgress, overallProgress, moduleProgress, unitProgress, assessmentStats, saveAnswer, positionOf } from '../src/core/progress';
import { outcome, reviewOf, isClean, gate, attemptIndex, level, isLocked, visibleLibrary, modelDocs } from '../src/core/dsa';
import { makeBackup, validateBackup, restoreBackup, applyLegacy } from '../src/core/backup';
import { retryPolicy } from '../src/core/sync';
import type { AttemptState, Pack, Task } from '../src/core/types';

import { resolve } from 'node:path';
const PACK_PATH = resolve(__dirname, '../../curriculum/dist/pack-index.json');
let pack: Pack;
beforeAll(() => { pack = JSON.parse(readFileSync(PACK_PATH, 'utf8')); });

async function fresh() { store.clear(); await closeDb(); await wipeLocal(); await store.load(); }

describe('state store', () => {
  beforeEach(fresh);

  it('merges fields, timestamps and lists records', () => {
    store.put('task:a', { status: 'todo' });
    store.put('task:a', { priority: 'High' });
    const r = store.get<any>('task:a');
    expect(r.status).toBe('todo'); expect(r.priority).toBe('High');
    expect(typeof r.u).toBe('number'); expect(r.d).toBe(store.device);
    expect(store.list('task').map(([id]) => id)).toEqual(['a']);
  });

  it('never issues a timestamp lower than one it has seen', () => {
    store.applyRemote('task:x', { u: Date.now() + 60_000, d: 'other', status: 'done' });
    const before = store.get<any>('task:x').u;
    store.put('task:x', { status: 'todo' });
    expect(store.get<any>('task:x').u).toBeGreaterThan(before);
  });

  it('keeps tombstones so deletions sync', () => {
    store.put('note:n1', { md: 'x', createdAt: 1 });
    store.remove('note:n1');
    expect(store.get('note:n1')).toBeUndefined();
    expect(store.raw('note:n1')?.del).toBe(1);
    expect(store.dirty.has('note:n1')).toBe(true);
  });

  it('resolves remote records last-writer-wins on (u, d)', () => {
    store.put('task:t', { status: 'todo' });
    const local = store.raw('task:t')!;
    expect(store.applyRemote('task:t', { u: local.u - 10, d: 'zzz', status: 'done' })).toBe(false);
    expect(statusOf('t')).toBe('todo');
    expect(store.applyRemote('task:t', { u: local.u + 10, d: 'aaa', status: 'done' })).toBe(true);
    expect(statusOf('t')).toBe('done');
    expect(store.dirty.has('task:t')).toBe(false);
    expect(newer({ u: 5, d: 'b' }, { u: 5, d: 'a' })).toBe(true);
  });

  it('calls the conflict hook when a dirty local record loses', () => {
    const seen: string[] = [];
    store.onConflict = (k) => seen.push(k);
    store.put('note:c', { md: 'mine', createdAt: 1 });
    store.applyRemote('note:c', { u: Date.now() + 1e6, d: 'other', md: 'theirs', createdAt: 1 });
    expect(seen).toEqual(['note:c']);
    store.onConflict = null;
  });

  it('keeps the other device\'s concurrent edit when ours wins, but not a version we built on', () => {
    const kept: [string, string][] = [];
    store.onConflict = (_k, loser, _w, which) => kept.push([loser.md, which]);
    // we saw their v1, then edited on top of it: a redelivery of v1 is not a conflict
    const t = Date.now();
    store.applyRemote('note:d', { u: t, d: 'other', md: 'v1', createdAt: 1 });
    store.put('note:d', { md: 'mine on top of v1' });
    store.applyRemote('note:d', { u: t, d: 'other', md: 'v1', createdAt: 1 });
    expect(kept).toEqual([]);
    // meanwhile they edited v1 too, before our edit (older stamp): ours wins, theirs is kept once
    const theirs = { u: t, d: 'other2', md: 'their edit of v1', createdAt: 1 };
    expect(newer(store.raw('note:d'), theirs)).toBe(true);
    store.applyRemote('note:d', theirs);
    store.noteLoser('note:d', theirs, store.raw('note:d')!); // the push transaction sees it again
    expect(kept).toEqual([['their edit of v1', 'other device']]);
    expect(store.get<any>('note:d').md).toBe('mine on top of v1');
    store.onConflict = null;
  });

  it('persists records and the outbox across a restart', async () => {
    store.put('task:p', { status: 'inprogress' });
    await store.flush();
    const s2 = new StateStore();
    await s2.load();
    expect(s2.get<any>('task:p').status).toBe('inprogress');
    expect(s2.dirty.has('task:p')).toBe(true);
    expect(s2.device).toBe(store.device);
  });
});

describe('curriculum pack', () => {
  it('the built pack validates and every task belongs to exactly one unit', () => {
    expect(validatePack(pack)).toEqual([]);
    const cur = new Curriculum(pack);
    const counted = new Map<string, number>();
    for (const [, ts] of cur.tasksOfUnit) for (const t of ts) counted.set(t.id, (counted.get(t.id) || 0) + 1);
    expect(counted.size).toBe(pack.tasks.length);
    expect([...counted.values()].every((n) => n === 1)).toBe(true);
    expect(new Set(cur.rank.values()).size).toBe(pack.tasks.length);
  });

  it('has the five tracks with their units in order', () => {
    const cur = new Curriculum(pack);
    expect(cur.tracks.map((t) => t.id)).toEqual(['llm', 'dsa', 'fin', 'sd', 'hld']);
    expect(cur.unitsOf.get('llm')!.length).toBe(52);
    expect(cur.unitsOf.get('dsa')!.length).toBe(57);
    expect(cur.unitsOf.get('fin')!.length).toBe(13);
    // System Design and HLD + LLD: 50 learning days plus Test 1 to 7, one after every seven days, in order
    for (const tr of ['sd', 'hld']) {
      const us = cur.unitsOf.get(tr)!;
      expect(us.length).toBe(57);
      expect(us.filter((u) => u.kind !== 'test').map((u) => u.n)).toEqual(Array.from({ length: 50 }, (_, i) => i + 1));
      expect(us.filter((u) => u.kind === 'test').map((u) => u.label)).toEqual(Array.from({ length: 7 }, (_, i) => `Test ${i + 1}`));
      expect(us.map((u) => u.n)).toEqual([...us.map((u) => u.n)].sort((a, b) => a - b));
    }
    // DSA 50: fifty learning days (six lesson days and a coverage day per block) and seven test days that are not
    // among the fifty: Tests 1 to 6 after every seven learning days, and Test 7, the final test, after Day 50
    const dsa = cur.unitsOf.get('dsa')!;
    const isTest = (u: { kind?: string }) => u.kind === 'test' || u.kind === 'final';
    expect(dsa.length).toBe(57);
    expect(dsa.filter((u) => !isTest(u)).map((u) => u.n)).toEqual(Array.from({ length: 50 }, (_, i) => i + 1));
    expect(dsa.filter((u) => !isTest(u)).map((u) => u.label)).toEqual(Array.from({ length: 50 }, (_, i) => `Day ${i + 1}`));
    expect(dsa.filter((u) => u.kind === 'test').map((u) => u.label)).toEqual(Array.from({ length: 6 }, (_, i) => `Test ${i + 1}`));
    expect(dsa[dsa.length - 1]).toMatchObject({ kind: 'final', label: 'Test 7 (final)', covers: 'Days 43 to 50' });
    expect(dsa.filter((u) => u.kind === 'coverage').map((u) => u.n)).toEqual([7, 14, 21, 28, 35, 42, 49]);
    expect(dsa.map((u) => u.n)).toEqual([...dsa.map((u) => u.n)].sort((a, b) => a - b));
    let run = 0;
    for (const u of dsa) { if (isTest(u)) { expect(run).toBe(u.kind === 'test' ? 7 : 8); run = 0; } else run++; }
    // no day of the plan is longer than the heaviest original-size day (6.9 h), tests included. The one exception is
    // the Python fluency sheet Shekar asked for on Day 1 (Dec 26), between the solving loop and the cold problems.
    const d1 = dsa.find((u) => u.id === 'dsa-d01')!;
    const py = d1.checklist.findIndex((c) => c.id === 'dsa-d01-bpy');
    expect(d1.checklist[py - 1].text).toMatch(/^Articulation drill/);
    expect(d1.checklist[py + 1].text).toMatch(/^Diagnostic/);
    for (const u of dsa) expect(u.checklist.reduce((a, c) => a + (c.id === 'dsa-d01-bpy' ? 0 : c.minutes || 0), 0)).toBeLessThanOrEqual(415);
    // no lesson day grew: every original lesson day keeps its original schedule plus at most the re-derivation and one coverage lesson
    for (const u of dsa.filter((x) => x.kind === 'concept')) expect(u.checklist.reduce((a, c) => a + (c.minutes || 0), 0)).toBeLessThanOrEqual(420);
    // finance: 13 weeks, each holding two plan weeks as two study pages
    expect(cur.unitsOf.get('fin')!.every((u) => u.topicIds.length === 2)).toBe(true);
  });

  it('keeps original content marked as original', () => {
    const t = pack.tasks.find((x) => x.id === 'llm-w01-build-1')!;
    expect(t.origin).toBe('original');
    // DSA 50: the original 40 days keep every problem and stay original (now spread over learning and test days);
    // new work is the advanced block, the coverage additions, the tests and the spaced re-derivation lists
    const dsa = pack.tasks.filter((x) => x.trackId === 'dsa');
    expect(dsa.filter((x) => x.origin === 'original').length).toBe(363);
    const newOk = (x: Task) => /^dsa-d(3[6-9]|4[0-5])$/.test(x.unitId) || /^dsa-(test|cov)/.test(x.unitId) || x.type === 'test' || x.type === 'review'
      || x.meta?.role === 'cov' || x.meta?.role === 'a2z' || /-gap-/.test(x.id)
      || (x.unitId === 'dsa-d49' && x.meta?.role === 'cold');   // Test 7's new cold set opens Day 50
    expect(dsa.filter((x) => x.origin === 'new').every(newOk)).toBe(true);
    expect(pack.units.find((u) => u.id === 'dsa-d46')!.title).toBe('Repair day 1: your two weakest topics');
    expect(pack.units.find((u) => u.id === 'dsa-d46')!.n).toBe(46);
    expect(pack.tasks.filter((x) => x.trackId === 'sd').every((x) => x.origin === 'new')).toBe(true);
    expect(pack.tasks.filter((x) => x.topicId === 'fin-w01-t1').every((x) => x.origin === 'original')).toBe(true);
  });

  it('rejects malformed packs', () => {
    expect(validatePack(null).length).toBeGreaterThan(0);
    expect(validatePack({ ...pack, schema: 99 }).length).toBeGreaterThan(0);
    const bad = { ...pack, tasks: [...pack.tasks, { ...pack.tasks[0] }] };
    expect(validatePack(bad).some((e) => e.includes('Duplicate'))).toBe(true);
  });

  it('round-trips through local storage with library text', async () => {
    await fresh();
    const p = { ...pack, libraryText: { [pack.library[0].id]: 'hello' } };
    await saveLocalPack(p);
    const back = await loadLocalPack();
    expect(back!.version).toBe(pack.version);
    expect((back as any).libraryText).toBeUndefined();
    expect(await libraryText(pack.library[0].id)).toBe('hello');
  });
});

describe('analytics', () => {
  beforeEach(fresh);
  const mk = (id: string, minutes: number, required = true): Task => ({ id, trackId: 'x', unitId: 'u', topicId: 'tp', title: id, type: 'task', group: '', minutes, required, origin: 'new' });

  it('weights by minutes, counts optional separately, ignores opening pages', () => {
    const ts = [mk('a', 30), mk('b', 90), mk('c', 60, false)];
    setStatus(ts[0], 'done');
    setStatus(ts[2], 'done');
    const p = progressOf(ts);
    expect(p.reqDone).toBe(1); expect(p.reqTotal).toBe(2);
    expect(p.pct).toBeCloseTo(25); expect(p.countPct).toBeCloseTo(50);
    expect(p.optDone).toBe(1);
  });

  it('overall progress equals the sum over tracks (no double counting)', () => {
    const cur = new Curriculum(pack);
    let i = 0;
    for (const t of pack.tasks) { if (i++ % 7 === 0) setStatus(t, 'done'); }
    const ov = overallProgress(cur);
    const sum = cur.tracks.reduce((a, t) => { const p = trackProgress(cur, t.id); return { min: a.min + p.reqMinDone, tot: a.tot + p.reqMin }; }, { min: 0, tot: 0 });
    expect(ov.reqMinDone).toBe(sum.min); expect(ov.reqMin).toBe(sum.tot);
    const mods = (cur.modulesOf.get('sd') || []).map((m) => moduleProgress(cur, m.id));
    expect(mods.reduce((a, m) => a + m.reqMinDone, 0)).toBe(trackProgress(cur, 'sd').reqMinDone);
    const units = (cur.unitsOf.get('hld') || []).map((u) => unitProgress(cur, u.id));
    expect(units.reduce((a, m) => a + m.reqDone, 0)).toBe(trackProgress(cur, 'hld').reqDone);
  });

  it('measures curriculum days by completed work only, never by the calendar', () => {
    const cur = new Curriculum(pack);
    const day1 = cur.tasksOfUnit.get('sd-d01')!.filter((t) => t.required);
    const total = day1.reduce((a, t) => a + t.minutes, 0);
    // complete required tasks of Day 1 until at least half of its minutes are done
    let done = 0;
    for (const t of [...day1].sort((a, b) => a.minutes - b.minutes)) { if (done >= total / 2) break; setStatus(t, 'done'); done += t.minutes; }
    const share = done / total;
    const today = localDate(); const plus5 = localDate(Date.now() + 5 * 864e5 + 3600e3);
    const p = positionOf(cur, 'sd', today);
    expect(p.total).toBe(57);   // 50 learning days and 7 tests
    expect(p.done).toBeCloseTo(share, 10);
    expect(p.remaining).toBeCloseTo(57 - share, 10);
    expect(p.pct).toBeCloseTo((100 * share) / 57, 10);
    // five calendar days later with no study: material figures unchanged, only calendar time moves
    const later = positionOf(cur, 'sd', plus5);
    expect(later.done).toBe(p.done); expect(later.remaining).toBe(p.remaining);
    expect(later.elapsedDays! - p.elapsedDays!).toBe(5);
    expect(later.targetEnd).toBe(p.targetEnd);
    // weeks: finance target duration is 13 weeks = 91 days
    expect(positionOf(cur, 'fin').targetDays).toBe(91);
  });

  it('uses the start date you set over first activity, for reference only', () => {
    const cur = new Curriculum(pack);
    store.put('settings:main', { trackStart: { dsa: '2026-12-01' } });
    const p = positionOf(cur, 'dsa', '2026-12-22');
    expect(p.start).toBe('2026-12-01'); expect(p.startFrom).toBe('set');
    // 50 learning days and 7 test days: 57 units, one a day at the written pace
    expect(p.elapsedDays).toBe(22); expect(p.targetEnd).toBe('2027-01-26');
    expect(p.done).toBe(0); expect(p.remaining).toBe(57); expect(p.tests).toBe(7);
  });

  it('counts answered questions', () => {
    const cur = new Curriculum(pack);
    const before = assessmentStats(cur, 'sd');
    saveAnswer('sd-d01-t1-q1', { text: 'my answer', selfScore: 2 });
    const after = assessmentStats(cur, 'sd');
    expect(after.answered).toBe(before.answered + 1);
    expect(after.scored).toBe(before.scored + 1);
  });
});

describe('DSA 40 method', () => {
  beforeEach(fresh);
  const A = (p: Partial<AttemptState>): AttemptState => ({ u: 0, d: '', taskId: 'dsa-p1', t: Date.now(), review: false, prior: 'new', hint: 0, result: 'ac', explain: true, minutes: 10, tags: [], ...p });

  it('classifies attempts exactly as the original table', () => {
    expect(outcome(A({}))).toBe('independent');
    expect(outcome(A({ prior: 'known' }))).toBe('recalled');
    expect(outcome(A({ hint: 2 }))).toBe('hinted');
    expect(outcome(A({ hint: 5 }))).toBe('read');
    expect(outcome(A({ result: 'fail' }))).toBe('unsolved');
    expect(isClean(A({ explain: false }))).toBe(false);
  });

  it('suggests re-solves with the original spacing', () => {
    const day = 864e5; const t0 = new Date(2026, 0, 10, 12).getTime();
    const ix = new Map([['dsa-p1', [A({ t: t0, result: 'fail' })]]]);
    const r = reviewOf(ix, 'dsa-p1')!;
    expect(r.need).toBe(2); expect(r.due).toBe('2026-01-12');
    ix.set('dsa-p1', [A({ t: t0, result: 'fail' }), A({ t: t0 + 3 * day, review: true })]);
    expect(reviewOf(ix, 'dsa-p1')!.due).toBe('2026-01-19');
    ix.set('dsa-p1', [A({ t: t0, result: 'fail' }), A({ t: t0 + 3 * day, review: true }), A({ t: t0 + 9 * day, review: true })]);
    expect(reviewOf(ix, 'dsa-p1')!.done).toBe(true);
    const h = new Map([['dsa-p2', [A({ taskId: 'dsa-p2', t: t0, hint: 1 })]]]);
    expect(reviewOf(h, 'dsa-p2')!.due).toBe('2026-01-13');
  });

  it('computes checkpoint modes from cold first attempts', () => {
    const cur = new Curriculum(pack);
    const cold = (cur.tasksOfUnit.get('dsa-test1') || []).filter((t) => t.meta?.role === 'cold');
    expect(cold.length).toBe(6);   // the original Checkpoint 1 cold set, kept on the Day 8 test
    const ix = new Map(cold.map((t, i) => [t.id, [A({ taskId: t.id, result: i < 2 ? 'ac' : 'fail' })]]));
    const g = gate(cur, ix, 'dsa-test1');
    expect(g.label).toBe('Test 1');
    expect(g.n).toBe(cold.length); expect(g.ok).toBe(2);
    expect(g.mode).toBe(g.rate! >= 70 ? 'push' : g.rate! >= 40 ? 'steady' : 'repair');
    expect(level(cur, new Map()).n).toBe(0);
    expect(attemptIndex().size).toBe(0);
  });
});

describe('model loops and solutions (locked until attempted)', () => {
  beforeEach(fresh);
  it('links both documents from the problem task, kept separate and locked by that task', () => {
    const cur = new Curriculum(pack);
    const t = cur.task.get('dsa-p1')!;
    expect(t.meta?.modelLoop).toBe('lib-dsa-loop-1'); expect(t.meta?.solutions).toBe('lib-dsa-sol-1');
    const loop = cur.lib.get('lib-dsa-loop-1')!; const sol = cur.lib.get('lib-dsa-sol-1')!;
    expect(loop.lockedBy).toBe('dsa-p1'); expect(sol.lockedBy).toBe('dsa-p1');
    expect(loop.topicIds).toEqual([]);                     // never attached to a study page
    for (const tp of pack.topics) expect(tp.libraryIds.some((l) => l.startsWith('lib-dsa-loop-') || l.startsWith('lib-dsa-sol-'))).toBe(false);
    // every problem that has one has both, and every locked document points at a DSA problem task
    for (const l of pack.library.filter((x) => x.lockedBy)) expect(cur.task.get(l.lockedBy!)?.type).toBe('problem');
  });
  it('hides them from the library until an attempt is logged, then shows both; deleting the attempt locks again', () => {
    const cur = new Curriculum(pack);
    const ids = () => new Set(visibleLibrary(cur).map((l) => l.id));
    expect(isLocked(cur.lib.get('lib-dsa-loop-1'))).toBe(true);
    expect(ids().has('lib-dsa-loop-1') || ids().has('lib-dsa-sol-1')).toBe(false);
    expect(ids().has('lib-dsa-method')).toBe(true);        // ordinary documents are unaffected
    expect(modelDocs(cur, cur.task.get('dsa-p1')!).open).toBe(false);
    store.set('attempt:a1', { taskId: 'dsa-p1', t: Date.now(), review: false, prior: 'new', hint: 0, result: 'fail', explain: false, minutes: 15, tags: [] } as any);
    expect(isLocked(cur.lib.get('lib-dsa-loop-1'))).toBe(false);
    expect(ids().has('lib-dsa-loop-1') && ids().has('lib-dsa-sol-1')).toBe(true);
    expect(modelDocs(cur, cur.task.get('dsa-p1')!)).toMatchObject({ open: true, loop: { id: 'lib-dsa-loop-1' }, sol: { id: 'lib-dsa-sol-1' } });
    const other = pack.library.find((l) => l.lockedBy && l.lockedBy !== 'dsa-p1');
    if (other) expect(isLocked(other)).toBe(true);         // one problem's attempt opens only its own documents
    store.remove('attempt:a1');
    expect(isLocked(cur.lib.get('lib-dsa-sol-1'))).toBe(true);
  });
  it('keeps model loops and solutions out of the Claude tutor data', () => {
    const out = resolve(__dirname, '../../tutor/lessons.json');
    if (!existsSync(out)) return;                         // built by npm run tutor:data
    const txt = readFileSync(out, 'utf8');
    expect(txt.includes('model 7-step loop')).toBe(false);
    expect(txt.includes('Common wrong turn here')).toBe(false);
    expect(txt.includes('lib-dsa-sol-')).toBe(false);
  });
});

describe('7 + 1 cycle', () => {
  beforeEach(fresh);

  it('carries key items forward one, two and four tests later, and gathers them on the final day', () => {
    const qs = (id: string) => pack.assessments.find((a) => a.id === id)!.questions!;
    const keys = (id: string) => qs(id).filter((q) => q.key && !q.from).map((q) => q.id);
    const carried = (id: string) => new Set(qs(id).filter((q) => q.area === 'Carried forward').map((q) => q.from));
    const k1 = keys('dsa-test1-test'); expect(k1.length).toBeGreaterThanOrEqual(3);
    for (const t of ['dsa-test2-test', 'dsa-test3-test', 'dsa-test5-test']) expect(k1.every((x) => carried(t).has(x))).toBe(true);
    expect(k1.some((x) => carried('dsa-test4-test').has(x))).toBe(false);
    // Test 7 is the final test: its written part (on unit dsa-d50) carries Tests 6, 5 and 3, and its cumulative part
    // one key from each other test, so every test returns on the final day
    expect(pack.assessments.find((a) => a.id === 'dsa-test7-test')!.unitId).toBe('dsa-d50');
    const onFinal = new Set([...carried('dsa-test7-test'), ...carried('dsa-d50-test')]);
    for (const t of [1, 2, 3, 4, 5, 6]) expect(keys(`dsa-test${t}-test`).some((x) => onFinal.has(x))).toBe(true);
    for (const t of [3, 5, 6]) expect(keys(`dsa-test${t}-test`).every((x) => carried('dsa-test7-test').has(x))).toBe(true);
    // the same rule on the design tracks, and every copy has its own id (a new retrieval)
    const s1 = keys('sd-t01-assess'); expect(s1.every((x) => carried('sd-t02-assess').has(x) && carried('sd-t05-assess').has(x))).toBe(true);
    const ids = pack.assessments.flatMap((a) => (a.questions || []).map((q) => q.id));
    expect(new Set(ids).size).toBe(ids.length);
  });

  it('opens every week of LLM and Finance with a test on the week before', () => {
    for (const [tr, weeks] of [['llm', 52], ['fin', 13]] as const) {
      for (let w = 2; w <= weeks; w++) {
        const a = pack.assessments.find((x) => x.id === `${tr}-w${String(w).padStart(2, '0')}-ot`)!;
        expect(a.unitId).toBe(`${tr}-w${String(w).padStart(2, '0')}`);
        expect(a.questions!.some((q) => q.area === `Week ${w - 1}`)).toBe(true);
      }
    }
    const t = pack.tasks.find((x) => x.id === 'llm-w06-ot-task')!;
    expect(t.required).toBe(true); expect(t.minutes).toBeGreaterThanOrEqual(60); expect(t.minutes).toBeLessThanOrEqual(90);
  });

  it('keeps a miss open on later tests until a later copy is marked Got it', async () => {
    const { stillOpen, retryId } = await import('../src/core/carry');
    const cur = new Curriculum(pack);
    const q1 = pack.assessments.find((a) => a.id === 'sd-t01-assess')!.questions!.find((q) => q.key)!;
    saveAnswer(q1.id, { text: 'not sure', selfScore: 0 });
    expect(stillOpen(cur, 'sd', 'sd-d08').map((x) => x.origin)).toContain(q1.id);
    expect(stillOpen(cur, 'sd', 'sd-t01').map((x) => x.origin)).not.toContain(q1.id);   // not before the test itself
    // the carried copy on Test 2 is marked Got it: the item is cleared for everything after it
    const copy = pack.assessments.find((a) => a.id === 'sd-t02-assess')!.questions!.find((q) => q.from === q1.id)!;
    await new Promise((r) => setTimeout(r, 2));
    saveAnswer(copy.id, { text: 'got it now', selfScore: 2 });
    expect(stillOpen(cur, 'sd', 'sd-t03').map((x) => x.origin)).not.toContain(q1.id);
    // a non-key miss is cleared by answering it again on a later unit (a retry)
    const q2 = pack.assessments.find((a) => a.id === 'sd-t01-assess')!.questions!.find((q) => !q.key)!;
    saveAnswer(q2.id, { selfScore: 1 });
    expect(stillOpen(cur, 'sd', 'sd-t02').map((x) => x.origin)).toContain(q2.id);
    await new Promise((r) => setTimeout(r, 2));
    saveAnswer(retryId(q2.id, 'sd-t02'), { selfScore: 2 });
    expect(stillOpen(cur, 'sd', 'sd-t03').map((x) => x.origin)).not.toContain(q2.id);
    expect(stillOpen(cur, 'sd', 'sd-t02').map((x) => x.origin)).toContain(q2.id);       // still listed on the day it was retried
  });

  it('lists spaced re-derivations from 1, 3, 7, 15 and 30 learning days back', () => {
    const cur = new Curriculum(pack);
    const t = pack.tasks.find((x) => x.id === 'dsa-d40-respace')!;   // now Day 40: one problem from each of Days 39, 37, 33, 25 and 10
    expect(t.steps!.length).toBe(5);
    expect(t.steps!.map((s) => +s.split(':')[0].replace('Day ', ''))).toEqual([39, 37, 33, 25, 10]);
    expect(cur.unit.get('dsa-d40')!.checklist.some((c) => c.id === 'dsa-d40-brs')).toBe(true);
    expect(cur.unit.get('dsa-d40')!.label).toBe('Day 40');
  });

  it('covers every NeetCode 150 problem as required work', () => {
    const nc = pack.tasks.filter((x) => x.trackId === 'dsa' && x.meta?.nc150);
    expect(nc.length).toBe(150);
    expect(nc.every((x) => x.required)).toBe(true);
    expect(pack.tasks.filter((x) => x.meta?.role === 'a2z').every((x) => !x.required)).toBe(true);
  });
});

describe('backups and migration', () => {
  beforeEach(fresh);

  it('exports, validates and merges without overwriting newer work', async () => {
    store.put('task:a', { status: 'done' });
    store.put('task:b', { status: 'todo' });
    const b = await makeBackup();
    expect(validateBackup(b)).toEqual([]);
    store.put('task:b', { status: 'inprogress' }); // newer than the backup
    store.remove('task:a');                          // tombstone newer than backup
    const r = restoreBackup(b);
    expect(r.kept).toBeGreaterThanOrEqual(2);
    expect(statusOf('b')).toBe('inprogress');
    expect(store.get('task:a')).toBeUndefined();
    await fresh();
    const r2 = restoreBackup(b);
    expect(r2.applied).toBeGreaterThanOrEqual(2);
    expect(statusOf('a')).toBe('done');
    expect(validateBackup({ kind: 'x' }).length).toBe(1);
  });

  it('imports the old trackers once and never overwrites', () => {
    const file = '/home/claude/lp-private/legacy-progress.json';
    if (!existsSync(file)) return;
    const l = JSON.parse(readFileSync(file, 'utf8'));
    store.put('unit:dsa-d01', { checklist: { 'dsa-d01-b3': true } });
    const r = applyLegacy(l);
    expect(r.applied).toBe(l.records.length);
    expect(statusOf('fin-w01-a1')).toBe('done');
    expect(store.get<any>('unit:dsa-d01').checklist).toEqual({ 'dsa-d01-b0': true, 'dsa-d01-b3': true });
    expect(store.get<any>('answer:fin-w01-diag-f1').text.length).toBeGreaterThan(0);
    const again = applyLegacy(l);
    expect(again.skipped).toBeGreaterThan(0);
  });
});

describe('sync retry policy (free quotas, permissions, outages)', () => {
  it('waits for a free quota to come back instead of giving up', () => {
    const p = retryPolicy('resource-exhausted', 0);
    expect(p.state).toBe('quota'); expect(p.delayMs).toBe(30 * 60_000);
    expect(retryPolicy('resource-exhausted', 9).delayMs).toBe(30 * 60_000);
  });
  it('retries every kind of error, with bounded backoff', () => {
    for (const code of ['unavailable', 'deadline-exceeded', 'internal', 'aborted', 'permission-denied', 'unauthenticated', 'invalid-argument', 'something-new']) {
      for (let a = 0; a < 12; a++) {
        const p = retryPolicy(code, a);
        expect(p.delayMs).toBeGreaterThan(0);
        expect(p.delayMs).toBeLessThanOrEqual(60 * 60_000);
      }
    }
    expect(retryPolicy('unavailable', 0).delayMs).toBe(60_000);
    expect(retryPolicy('unavailable', 10).delayMs).toBe(15 * 60_000);
    expect(retryPolicy('unavailable', 0, false).state).toBe('offline');
  });
});

describe('Claude tutor', () => {
  beforeEach(fresh);
  it('links each lesson to the tutor by its id, and uses a link you set', async () => {
    const { tutorLink, TUTOR_URL } = await import('../src/core/tutor');
    expect(tutorLink('sd-d16-t1')).toBe(TUTOR_URL + '#sd-d16-t1');
    store.put('settings:main', { tutorUrl: 'https://claude.ai/artifact/other#old' });
    expect(tutorLink('dsa-p1')).toBe('https://claude.ai/artifact/other#dsa-p1');
  });
  it('imports downloaded chats as answered questions on their lessons, once', async () => {
    const { importTutorExport } = await import('../src/core/tutor');
    const cur = new Curriculum(pack);
    const file = { kind: 'claude-tutor-export', version: 1, threads: [
      { id: 'th1', lesson: 'sd-d16-t1', track: 'sd', msgs: [{ r: 'u', t: 'Why delete on write?', ts: 1 }, { r: 'a', t: 'Because…', ts: 2 }, { r: 'u', t: 'And TTLs?', ts: 3 }] },
      { id: 'th2', lesson: 'dsa-p1', msgs: [{ r: 'u', t: 'Hint 1', ts: 4 }, { r: 'a', t: 'Think complement.', ts: 5 }] }] };
    expect(importTutorExport(cur, file)).toEqual({ added: 3, updated: 0, same: 0 });
    const qs = store.list<any>('doubt');
    const a = qs.find(([id]) => id === 'tutor-th1-0')![1];
    expect(a).toMatchObject({ text: 'Why delete on write?', answer: 'Because…', status: 'answered', target: { type: 'topic', id: 'sd-d16-t1' } });
    expect(qs.find(([id]) => id === 'tutor-th1-2')![1].status).toBe('open');
    expect(qs.find(([id]) => id === 'tutor-th2-0')![1]).toMatchObject({ trackId: 'dsa', target: { type: 'task', id: 'dsa-p1' } });
    expect(importTutorExport(cur, file)).toEqual({ added: 0, updated: 0, same: 3 });
    expect(() => importTutorExport(cur, { threads: [] })).toThrow();
  });
});

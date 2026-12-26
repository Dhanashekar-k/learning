import { app } from '../../core/app';
import { store } from '../../core/store';
import {
  assessmentStats, completionsByDay, fmtMin, fmtPct, fmtUnits, positionOf, minutesLoggedBy, moduleProgress, overallProgress, progressOf, statusOf,
  timeLogs, trackProgress, unitProgress,
} from '../../core/progress';
import {
  attemptIndex, coldFirsts, gate, gateUnits, finalUnit, LEVELS, level, MODES, OUT, OUT_ORDER, outcome, STEP, stepCounts, topicStats, txSnapshot,
} from '../../core/dsa';
import { Bar, copyText, Empty, go, parseHash, TrackChip, useData, withQuery, tc } from '../lib';
import { PositionPanel } from '../position';
import { AskButton } from '../ask';
import { pDsa } from '../../core/ask';
import { Heat } from './track';
import { attempts } from '../../core/progress';

export function Analytics() {
  const cur = useData()!;
  const r = parseHash();
  const tid = r.q.get('track') || '';
  const ov = overallProgress(cur);
  const att = attempts();
  const mix: Record<string, number> = {}; OUT_ORDER.forEach((o) => (mix[o] = 0));
  const ix = attemptIndex();
  for (const [, at] of ix) mix[outcome(at[0])]++;
  const tot = Object.values(mix).reduce((a, b) => a + b, 0);
  const comp = completionsByDay(cur);
  const last7 = [...comp].filter(([d]) => Date.now() - new Date(d).getTime() < 7 * 864e5).reduce((a, [, n]) => a + n, 0);
  const tl = timeLogs();
  return <div>
    <div class="page-head"><div><h1>Progress</h1><p>Progress comes only from tasks you set to Completed. The material is fixed; calendar time is shown for information and never moves, compresses or flags anything.</p></div>
      <div class="seg">{[['', 'All tracks'], ...cur.tracks.map((t) => [t.id, t.short])].map(([v, l]) => <button class={tid === v ? 'on' : ''} onClick={() => withQuery('track', v || null)}>{l}</button>)}</div></div>

    {!tid && <>
      <div class="grid cols-3">
        <Stat label="Required work complete" value={fmtPct(ov.pct)} sub={`${fmtMin(ov.reqMinDone)} of ${fmtMin(ov.reqMin)} estimated · ${ov.reqDone}/${ov.reqTotal} tasks`} pct={ov.pct} />
        <Stat label="Completed in the last 7 days" value={String(last7)} sub={`${ov.inProgress} in progress · ${ov.revision} in revision · optional ${ov.optDone}/${ov.optTotal}`} />
        <Stat label="Hours studied" value={fmtMin(tl.reduce((a, [, t]) => a + t.minutes, 0))} sub="From timers and time you logged." />
      </div>
      <section class="panel" style={{ marginTop: 14 }}><header><h2>Material by track</h2><span class="small muted">in curriculum days or weeks</span></header><div class="body flush scroll-x"><table class="t">
        <thead><tr><th>Track</th><th class="num">Total</th><th class="num">Completed</th><th class="num">Remaining</th><th class="num">Completion</th><th class="num">Content left</th><th class="num">Studied</th><th>Started</th><th class="num">Calendar time</th><th>Original target date</th></tr></thead>
        <tbody>{cur.tracks.map((t) => { const p = positionOf(cur, t.id); const w = t.unitLabel.toLowerCase();
          return <tr class="click" onClick={() => withQuery('track', t.id)}><td><div class="row"><span class="tdot" style={{ '--c': tc(t) } as any} />{t.name}</div></td>
            <td class="num nowrap">{p.total} {w}s</td><td class="num">{fmtUnits(p.done)}</td><td class="num">{fmtUnits(p.remaining)}</td><td class="num">{fmtPct(p.pct)}</td>
            <td class="num nowrap">{Math.round(p.reqMinLeft / 60)} h</td><td class="num nowrap">{fmtMin(p.studiedMin)}</td>
            <td class="small nowrap">{p.start || '–'}</td><td class="num nowrap">{p.elapsedDays ? `${p.elapsedDays} d` : '–'}</td><td class="small nowrap">{p.targetEnd || '–'} <span class="muted">(reference)</span></td></tr>; })}</tbody></table></div></section>
      <section class="panel" style={{ marginTop: 14 }}><header><h2>Tasks by track</h2></header><div class="body flush scroll-x"><table class="t">
        <thead><tr><th>Track</th><th style={{ width: '30%' }}>Required work</th><th class="num">Tasks</th><th class="num">Optional</th><th class="num">In progress</th><th class="num">Revision</th><th class="num">Logged</th><th>Answers</th></tr></thead>
        <tbody>{cur.tracks.map((t) => { const p = trackProgress(cur, t.id); const a = assessmentStats(cur, t.id);
          return <tr class="click" onClick={() => withQuery('track', t.id)}><td><div class="row"><span class="tdot" style={{ '--c': tc(t) } as any} />{t.name}</div></td>
            <td><div class="row"><div class="grow"><Bar pct={p.pct} color={tc(t)} /></div><span class="small">{fmtPct(p.pct)}</span></div></td>
            <td class="num">{p.reqDone}/{p.reqTotal}</td><td class="num">{p.optDone}/{p.optTotal}</td><td class="num">{p.inProgress}</td><td class="num">{p.revision}</td>
            <td class="num nowrap">{fmtMin(minutesLoggedBy(t.id))}</td><td class="small">{a.answered}/{a.total}</td></tr>; })}
          <tr><td><strong>All</strong></td><td><div class="row"><div class="grow"><Bar pct={ov.pct} /></div><span class="small">{fmtPct(ov.pct)}</span></div></td><td class="num">{ov.reqDone}/{ov.reqTotal}</td><td class="num">{ov.optDone}/{ov.optTotal}</td><td class="num">{ov.inProgress}</td><td class="num">{ov.revision}</td><td class="num">{fmtMin(minutesLoggedBy())}</td><td /></tr>
        </tbody></table></div></section>
      <div class="grid cols-2" style={{ marginTop: 14 }}>
        <section class="panel"><header><h2>Activity</h2></header><div class="body"><Heat weeks={26} /></div></section>
        <section class="panel"><header><h2>Exercises</h2><span class="small muted">{att.length} attempts on {tot} problems</span></header><div class="body">
          {!tot ? <Empty>Log an attempt on any problem to see outcomes here.</Empty> : <Outcomes mix={mix} tot={tot} />}</div></section>
      </div>
    </>}
    {tid && <TrackAnalytics tid={tid} />}
    <section class="panel" style={{ marginTop: 14 }}><header><h2>How these numbers are calculated</h2></header><div class="body small stack-s">
      <p><strong>Complete</strong> means the task's status is Completed. Nothing else completes a task.</p>
      <p><strong>Curriculum days and weeks</strong> are amounts of material, not dates. Each day or week counts as done in proportion to the estimated minutes of its required tasks that are Completed, so finishing half of Day 1's required work is 0.5 days completed and 49.5 of 50 remaining, whenever you do it; days without study change nothing. <strong>Completion</strong> for a track = days (or weeks) completed ÷ total. <strong>Content left</strong> = estimated minutes of required tasks not yet Completed.</p>
      <p><strong>Calendar figures</strong> (start date, time since start, original target date) are information only. The start date is the one you set on the track page, or else your first activity in the track. The original target date is the start date plus the material's length at its written pace. Nothing is ever marked overdue, moved, compressed or extended.</p>
      <p><strong>Hours studied</strong> = time recorded by task timers plus time you logged by hand.</p>
      <p><strong>Required work %</strong> (task tables and the overall figure) = estimated minutes of completed required tasks ÷ estimated minutes of all required tasks in the scope. Task counts are shown beside it. A task belongs to exactly one unit, module and track, so module, track and overall figures nest without counting anything twice; the overall figure sums minutes across tracks rather than averaging track percentages.</p>
      <p><strong>Optional</strong> work (stretch reading, news, extras, optional practice) and <strong>your own tasks</strong> are counted separately and never change the required percentage.</p>
      <p><strong>DSA minutes</strong> are the problems' time limits plus lesson time, so the DSA percentage is weighted by time limits; its schedule checklist is tracked separately and does not feed the percentage.</p>
      <p><strong>Answers</strong> count questions with a non-empty saved answer. Self-marks are yours; the app does not grade.</p>
      <p><strong>Exercise outcomes</strong> use each problem's first attempt, classified by the DSA 40 rules from what you report.</p>
      <p><strong>Activity</strong> counts your actions per day (status changes, attempts, answers, notes, time logs). There are no streaks.</p>
    </div></section>
  </div>;
}

function Stat({ label, value, sub, pct }: { label: string; value: string; sub: string; pct?: number }) {
  return <section class="panel"><div class="body stack-s"><div class="small muted">{label}</div><div style={{ fontSize: 26, fontWeight: 600 }}>{value}</div>{pct !== undefined && <Bar pct={pct} />}<div class="small muted">{sub}</div></div></section>;
}
function Outcomes({ mix, tot }: { mix: Record<string, number>; tot: number }) {
  const col: Record<string, string> = { ok: 'var(--ok)', rec: '#6a4ce2', hint: '#d28e05', read: '#257de0', miss: 'var(--bad)' };
  return <div class="stack-s">
    <div style={{ display: 'flex', height: 18, gap: 2 }}>{OUT_ORDER.filter((o) => mix[o]).map((o) => <span title={`${OUT[o][0]}: ${mix[o]}`} style={{ flex: mix[o], background: col[OUT[o][1]], borderRadius: 2 }} />)}</div>
    <div class="row small">{OUT_ORDER.map((o) => <span class="row" style={{ gap: 4 }}><i style={{ width: 10, height: 10, background: col[OUT[o][1]], display: 'inline-block', borderRadius: 2 }} />{OUT[o][0]} {mix[o]} ({Math.round((100 * mix[o]) / tot)}%)</span>)}</div>
  </div>;
}

function TrackAnalytics({ tid }: { tid: string }) {
  const cur = app.cur!;
  const t = cur.track.get(tid)!;
  const p = trackProgress(cur, tid);
  const a = assessmentStats(cur, tid);
  const units = cur.unitsOf.get(tid) || [];
  const tasks = cur.tasksOfTrack.get(tid) || [];
  const byType = new Map<string, ReturnType<typeof progressOf>>();
  for (const ty of new Set(tasks.map((x) => x.type))) byType.set(ty, progressOf(tasks.filter((x) => x.type === ty)));
  return <div class="stack">
    <div class="grid cols-3">
      <Stat label={`${t.name}: required work`} value={fmtPct(p.pct)} sub={`${fmtMin(p.reqMinDone)} of ${fmtMin(p.reqMin)} · ${p.reqDone}/${p.reqTotal} tasks`} pct={p.pct} />
      <Stat label="Answers written" value={`${a.answered}/${a.total}`} sub={a.scored ? `${a.scored} self-marked, average ${(a.avg).toFixed(1)} of 2` : 'None self-marked yet'} />
      <Stat label="Hours studied" value={fmtMin(minutesLoggedBy(tid))} sub={`The material was written for ${t.nominal.weeklyHours} h a week`} />
    </div>
    <PositionPanel trackId={tid} />
    <section class="panel"><header><h2>Modules</h2></header><div class="body flush scroll-x"><table class="t">
      <thead><tr><th>Module</th><th style={{ width: '35%' }}>Required work</th><th class="num">Tasks</th><th class="num">Units</th></tr></thead>
      <tbody>{(cur.modulesOf.get(tid) || []).map((m) => { const mp = moduleProgress(cur, m.id); return <tr><td>{m.title}</td><td><div class="row"><div class="grow"><Bar pct={mp.pct} color={tc(t)} /></div><span class="small">{fmtPct(mp.pct)}</span></div></td><td class="num">{mp.reqDone}/{mp.reqTotal}</td><td class="num">{m.unitIds.length}</td></tr>; })}</tbody></table></div></section>
    <section class="panel"><header><h2>{t.unitLabel}s</h2><span class="small muted">each cell is one {t.unitLabel.toLowerCase()}, filled by required work done</span></header>
      <div class="body"><div class="strip" style={{ '--c': tc(t) } as any}>{units.map((u) => { const up = unitProgress(cur, u.id); return <a href={`#/unit/${u.id}`} class={up.pct >= 99.5 ? 'full' : ''} title={`${u.label}: ${fmtPct(up.pct)}`}><span style={{ height: `${up.pct}%` }} /></a>; })}</div></div></section>
    <section class="panel"><header><h2>By task type</h2></header><div class="body flush scroll-x"><table class="t">
      <thead><tr><th>Type</th><th class="num">Required done</th><th class="num">Optional done</th><th class="num">In progress</th></tr></thead>
      <tbody>{[...byType].map(([ty, bp]) => <tr><td>{ty}</td><td class="num">{bp.reqDone}/{bp.reqTotal}</td><td class="num">{bp.optDone}/{bp.optTotal}</td><td class="num">{bp.inProgress}</td></tr>)}</tbody></table></div></section>
    <section class="panel"><header><h2>Activity in this track</h2></header><div class="body"><Heat weeks={26} trackId={tid} /></div></section>
    {tid === 'dsa' && <DsaReadout />}
  </div>;
}

function DsaReadout() {
  const cur = app.cur!;
  const ix = attemptIndex();
  const lv = level(cur, ix);
  const by: Record<string, { n: number; ok: number; it: number }> = { Easy: { n: 0, ok: 0, it: 0 }, Medium: { n: 0, ok: 0, it: 0 }, Hard: { n: 0, ok: 0, it: 0 } }; let known = 0;
  for (const x of coldFirsts(cur, ix)) { if (x.a.prior === 'known') { known++; continue; } const b = by[x.p.difficulty || 'Medium']; if (!b) continue; b.n++; if (outcome(x.a) === 'independent') { b.ok++; if (x.a.minutes <= (x.p.meta?.limit || x.p.minutes)) b.it++; } }
  const ts = topicStats(cur, ix).filter((x: any) => x.n).sort((a: any, b: any) => a.ok / a.n - b.ok / b.n);
  const sc = stepCounts();
  return <>
    <section class="panel"><header><h2>DSA readout</h2><AskButton small label="Ask Claude where I stand" prompt={() => pDsa(cur, undefined, txSnapshot(cur, ix) + '\n\nTell me where I stand, my two weakest areas by the numbers, and what to change this week.')} /></header><div class="body stack">
      <p class="small muted">The only evidence that counts is a first attempt at an unlabeled problem you did not remember, solved with no help.</p>
      <div><h3 style={{ marginBottom: 6 }}>Level</h3><p class="small">{lv.n < 5 ? `Needs 5 cold mediums; ${lv.n} logged.` : `Last ${lv.n} cold mediums: ${lv.ok} solved independently inside the limit (${lv.rate}%).`}</p>
        <table class="t"><tbody>{LEVELS.map((L, i) => <tr style={lv.n >= 5 && lv.lv === i ? { background: 'var(--mark)' } : undefined}><td class="nowrap"><strong>L{i}</strong></td><td>{L[1]}. <span class="muted">{L[2]}</span></td><td class="small nowrap">{i < 4 ? `${L[0]}% to ${LEVELS[i + 1][0] - 1}%` : `${L[0]}% and up`}{i === 3 ? ' · target' : ''}</td></tr>)}</tbody></table></div>
      <div><h3 style={{ marginBottom: 6 }}>Cold problems (first attempts, remembered excluded)</h3><table class="t"><thead><tr><th>Difficulty</th><th class="num">Attempted</th><th class="num">Independent</th><th class="num">Inside limit</th><th>Rate</th></tr></thead>
        <tbody>{['Easy', 'Medium', 'Hard'].map((d) => <tr><td>{d}</td><td class="num">{by[d].n}</td><td class="num">{by[d].ok}</td><td class="num">{by[d].it}</td><td>{by[d].n ? <div class="row"><div class="grow"><Bar pct={(100 * by[d].ok) / by[d].n} /></div><span class="small">{Math.round((100 * by[d].ok) / by[d].n)}%</span></div> : <span class="small muted">no attempts</span>}</td></tr>)}</tbody></table>
        <p class="tiny muted">{known} cold problems excluded because you remembered the solution.</p></div>
      <div><h3 style={{ marginBottom: 6 }}>Test days (cold sets)</h3><table class="t"><thead><tr><th>Day</th><th class="num">Independent</th><th>Rate</th><th>Mode it suggests</th></tr></thead>
        <tbody>{[...gateUnits(cur), ...[finalUnit(cur)].filter(Boolean)].map((u) => { const fin = u!.kind === 'final'; const G = gate(cur, ix, u!.id); return <tr class="click" onClick={() => go(`/unit/${u!.id}`)}><td>{u!.label}{u!.kind === 'baseline' ? ' (baseline)' : fin ? ' (final)' : ' (test)'}</td><td class="num">{G.n ? `${G.ok} of ${G.n}` : 'not taken'}</td><td>{G.n ? `${G.rate}%` : ''}</td><td>{G.mode && !fin ? MODES[G.mode][0] : G.n && !fin ? 'too few to decide' : ''}</td></tr>; })}</tbody></table>
        <p class="tiny muted">The cold set of each test day sets the suggested mode for the next seven learning days. Under 40% suggests Repair, 40% to 69% Steady, 70% and above Push. A cold set has five or six problems, so one problem moves the rate by 17 to 20 points.</p></div>
      <div><h3 style={{ marginBottom: 6 }}>By topic</h3>{!ts.length ? <Empty>No attempts yet.</Empty> : <table class="t"><thead><tr><th>Topic</th><th class="num">First attempts</th><th>Independent</th><th class="num">Cold</th><th>Breaks most at</th></tr></thead>
        <tbody>{ts.map((x: any) => { const top = Object.keys(x.steps).sort((a, b) => x.steps[b] - x.steps[a])[0]; return <tr><td>{x.name}</td><td class="num">{x.n}</td><td>{x.ok} of {x.n}</td><td class="num">{x.cn ? `${x.cok} of ${x.cn}` : ''}</td><td class="small">{top ? STEP[top]?.[1] : ''}</td></tr>; })}</tbody></table>}</div>
      <div><h3 style={{ marginBottom: 6 }}>Where attempts break</h3>{!sc.length ? <p class="small muted">Tag the first failed step when you log an attempt and the pattern shows up here.</p> :
        <><table class="t"><tbody>{sc.map(([s, n]) => <tr><td>{STEP[s][1]}</td><td style={{ width: '40%' }}><Bar pct={(100 * n) / sc[0][1]} /></td><td class="num">{n}</td></tr>)}</tbody></table>
          <div class="note-box small" style={{ marginTop: 8 }}><strong>Most frequent: {STEP[sc[0][0]][1]}. </strong>{STEP[sc[0][0]][2]}</div></>}</div>
    </div></section>
  </>;
}

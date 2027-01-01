import { useState } from 'preact/hooks';
import { app } from '../../core/app';
import { store } from '../../core/store';
import {
  activityByDay, addNote, fmtMin, fmtPct, fmtUnits, minutesLoggedBy, moduleProgress, positionOf, unitFraction, notesFor, overallProgress, patchTopic, setUnitDone,
  statusOf, taskState, topicState, toggleTopicCheck, toggleUnitCheck, trackProgress, unitProgress, unitState, unitsPhrase, k,
} from '../../core/progress';
import { attemptIndex, modeFor, MODES, txDay, txLesson } from '../../core/dsa';
import { openColdProblems, retryId, stillOpen } from '../../core/carry';
import type { Question, Task, Topic, Unit } from '../../core/types';
import { Bar, copyText, Empty, Icon, Markdown, Origin, StatusChip, TrackChip, useData, plural, openTask, tc } from '../lib';
import { AnswerBox, NoteItem, TaskRow } from './task';
import { AskButton, DoubtsBox, SaveReply, TutorButton } from '../ask';
import { PositionLine, PositionPanel } from '../position';
import { pAnswer, pDsa } from '../../core/ask';
import { localDate } from '../../core/store';
import { greetingAt } from '../../core/sky';
import { dayStats, minutesBetween, streaks, weekStart } from '../../core/insights';
import { Ring, weeklyGoalMin } from './calendar';

// ====================================================================== Home
export function Home() {
  const cur = useData()!;
  const recent = store.list<any>('task').filter(([id, s]) => s.statusAt && cur.task.has(id)).sort((a, b) => b[1].statusAt - a[1].statusAt).slice(0, 8);
  const budgets = cur.tracks.map((t) => `${t.short} ${t.nominal.weeklyHours}`).join(' · ');
  return <div data-testid="home">
    <Hero />
    <div class="section-h home-gap"><h2>Tracks</h2><span class="small muted">Weekly hours the material was written for: {budgets}. They describe how much content there is, not a schedule.</span></div>
    <div class="track-grid">{cur.tracks.map((t) => <TrackCard id={t.id} />)}</div>
    <div class="grid cols-2 home-gap">
      <section class="panel glow"><header><h2>Recently moved</h2><a class="small" href="#/board">Board</a></header><div class="body flush">
        {!recent.length ? <Empty>Move a card or change a task's status and it shows here.</Empty> :
          <table class="t"><tbody>{recent.map(([id, s]) => { const t = cur.task.get(id)!; return <tr class="click" onClick={() => openTask(id)}><td><TrackChip id={t.trackId} /></td><td>{t.title}</td><td><StatusChip s={s.status || 'backlog'} /></td></tr>; })}</tbody></table>}
      </div></section>
      <section class="panel glow"><header><h2>Activity</h2><a class="small" href="#/calendar">Calendar</a></header><div class="body"><Heat weeks={18} /></div></section>
    </div>
  </div>;
}

/** The welcome: a greeting that follows the clock, today's numbers, overall progress, and the next thing to pick up. */
function Hero() {
  const cur = useData()!;
  const now = new Date(); const today = localDate();
  const g = greetingAt(now);
  const name = (store.get<any>(k.settings)?.name || 'Shekar').split(' ')[0];
  const ov = overallProgress(cur);
  const days = dayStats(cur); const st = streaks(days, today);
  const td = days.get(today);
  const weekMin = minutesBetween(days, weekStart(today), today); const goal = weeklyGoalMin();
  const next = store.list<any>('task').filter(([id, s]) => s.status === 'inprogress' && cur.task.has(id)).sort((a, b) => b[1].statusAt - a[1].statusAt)[0];
  const nextTask = next ? cur.task.get(next[0]) : undefined;
  const phase = document.documentElement.dataset.sky || 'night';
  return <section class={'hero glow hero-' + g.part}>
    <div class="hero-main">
      <div class="eyebrow"><Icon n={phase === 'day' ? 'sun' : 'moon'} s={14} />{now.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' })} · {({ dawn: 'Dawn', day: 'Daylight', dusk: 'Dusk', night: 'Night sky' } as any)[phase]}</div>
      <h1>{g.hello}, {name}.</h1>
      <p>{g.line}</p>
      <div class="hero-chips">
        <span class="hchip"><Icon n="timer" s={14} /><b>{fmtMin(td?.min || 0)}</b> today</span>
        <span class="hchip"><Icon n="assess" s={14} /><b>{td?.done.length || 0}</b> done today</span>
        <span class="hchip"><Icon n="flame" s={14} /><b>{st.current}</b> day streak</span>
      </div>
      <div class="hero-progress">
        <div class="row" style={{ justifyContent: 'space-between' }}><span class="small"><b>Overall progress</b> · {ov.reqDone} of {ov.reqTotal} required tasks</span><span class="hero-pct">{fmtPct(ov.pct)}</span></div>
        <Bar pct={ov.pct} />
        <div class="tiny muted">{fmtMin(ov.reqMinDone)} of {fmtMin(ov.reqMin)} estimated · {ov.inProgress} in progress · {ov.revision} in revision</div>
      </div>
      <div class="row">
        {nextTask ? <button class="btn primary" onClick={() => openTask(nextTask.id)}>Continue: {nextTask.title.length > 46 ? nextTask.title.slice(0, 44) + '…' : nextTask.title}</button>
          : <a class="btn primary" href="#/board"><Icon n="board" /> Pick something on the board</a>}
        <a class="btn" href="#/calendar"><Icon n="calendar" /> Calendar</a>
      </div>
    </div>
    <div class="hero-side"><Ring value={weekMin} max={goal} size={132} label={fmtMin(weekMin)} sub={`this week · goal ${goal / 60} h`} />
      <div class="tiny muted" style={{ textAlign: 'center', maxWidth: 160 }}>{fmtMin(Math.max(0, goal - weekMin))} to your weekly goal</div></div>
  </section>;
}

function TrackCard({ id }: { id: string }) {
  const cur = app.cur!;
  const t = cur.track.get(id)!;
  const p = trackProgress(cur, id);
  const pos = positionOf(cur, id);
  const inprog = (cur.tasksOfTrack.get(id) || []).filter((x) => statusOf(x.id) === 'inprogress').slice(0, 3);
  return <article class="tcard glow" style={{ '--c': tc(t) } as any}>
    <div class="row" style={{ justifyContent: 'space-between' }}><h3><a href={`#/track/${id}`}>{t.name}</a></h3><TrackChip id={id} /></div>
    <div class="row" style={{ alignItems: 'baseline' }}><span class="big">{fmtUnits(pos.done)}</span><span class="small muted">of {unitsPhrase(pos)} done · {fmtPct(pos.pct)}</span></div>
    <Bar pct={pos.pct} color={tc(t)} />
    <PositionLine trackId={id} />
    <div class="small muted">{p.reqDone}/{p.reqTotal} required tasks · {p.inProgress} in progress{p.revision ? ` · ${p.revision} revision` : ''}{pos.studiedMin ? ` · ${fmtMin(pos.studiedMin)} studied` : ''}</div>
    {inprog.length ? <ul>{inprog.map((x) => <li><a href="#" onClick={(e) => { e.preventDefault(); openTask(x.id); }}>{x.title}</a></li>)}</ul> : <div class="small muted">Nothing in progress.</div>}
  </article>;
}

export function Heat({ weeks = 26, trackId }: { weeks?: number; trackId?: string }) {
  const by = activityByDay();
  const days: { d: string; n: number }[] = [];
  const end = new Date(); const start = new Date(end); start.setDate(end.getDate() - (weeks * 7 - 1) - end.getDay());
  for (let x = new Date(start); x <= end; x.setDate(x.getDate() + 1)) {
    const d = localDate(x.getTime()); const e = by.get(d);
    days.push({ d, n: e ? (trackId ? e.tracks[trackId] || 0 : e.n) : 0 });
  }
  const lv = (n: number) => (n === 0 ? '' : n < 3 ? 'l1' : n < 8 ? 'l2' : n < 16 ? 'l3' : 'l4');
  const active = days.filter((x) => x.n).length;
  return <div class="stack-s"><div class="heat" aria-label="Activity by day">{days.map((x) => <i class={lv(x.n)} title={`${x.d}: ${x.n} actions`} />)}</div>
    <div class="tiny muted">{active} active days in the last {weeks} weeks. Each square is a day; darker means more actions (status changes, attempts, answers, notes).</div></div>;
}

// ====================================================================== All tracks
export function Tracks() {
  const cur = useData()!;
  return <div>
    <div class="page-head"><div><h1>All tracks</h1><p>Five independent tracks, each a fixed amount of material measured in days or weeks of content. A day or week counts as done in proportion to its completed required work.</p></div></div>
    <div class="panel scroll-x"><table class="t">
      <thead><tr><th>Track</th><th>Length</th><th class="num">Done</th><th class="num">Remaining</th><th style={{ width: '18%' }}>Completion</th><th class="num">Content left</th><th class="num">Studied</th><th>Written for</th><th>Content</th></tr></thead>
      <tbody>{cur.tracks.map((t) => { const p = positionOf(cur, t.id); const w = t.unitLabel.toLowerCase(); return <tr class="click" onClick={() => (location.hash = `#/track/${t.id}`)}>
        <td><div class="row"><span class="tdot" style={{ '--c': tc(t) } as any} /><strong>{t.name}</strong></div></td>
        <td class="nowrap">{unitsPhrase(p)}</td>
        <td class="num nowrap">{fmtUnits(p.done)}</td><td class="num nowrap">{fmtUnits(p.remaining)}</td>
        <td><div class="row"><div class="grow"><Bar pct={p.pct} color={tc(t)} /></div><span class="small">{fmtPct(p.pct)}</span></div></td>
        <td class="num nowrap">{Math.round(p.reqMinLeft / 60)} h</td><td class="num nowrap">{fmtMin(p.studiedMin)}</td>
        <td class="small nowrap">{t.nominal.weeklyHours} h/week</td><td><Origin o={t.origin} /></td>
      </tr>; })}</tbody></table></div>
  </div>;
}

// ====================================================================== Track
export function TrackView({ id }: { id: string }) {
  const cur = useData()!;
  const t = cur.track.get(id);
  if (!t) return <Empty>Unknown track.</Empty>;
  const p = trackProgress(cur, id);
  const mods = cur.modulesOf.get(id) || [];
  const ix = id === 'dsa' ? attemptIndex() : null;
  const lib = cur.pack.library.filter((l) => l.trackId === id);
  return <div style={{ '--c': tc(t) } as any}>
    <div class="page-head" style={{ borderLeft: `4px solid ${tc(t)}`, paddingLeft: 12 }}>
      <div><h1>{t.name}</h1><p>{t.description}</p>
        <div class="row small muted" style={{ marginTop: 6 }}>
          <span>{p.reqDone}/{p.reqTotal} required tasks</span><span>·</span>
          <span>{Math.round(p.reqMin / 60)} h of required content, {Math.round((t.nominal.allHours || 0))} h with optional</span><span>·</span><span>written for {t.nominal.weeklyHours} h/week</span>
        </div></div>
      <div class="row">
        <a class="btn" href={`#/board?track=${id}`}><Icon n="board" /> Board</a>
        {t.methodDocId && <a class="btn" href={`#/library/${t.methodDocId}`}>The method</a>}
        {id === 'fin' && <a class="btn" href="#/library/lib-fin-roadmap">Roadmap tab</a>}
        <a class="btn" href={`#/library?track=${id}`}>Library ({lib.length})</a>
      </div>
    </div>
    <PositionPanel trackId={id} />
    {t.nominal.note && <p class="small muted" style={{ marginTop: -6, marginBottom: 12 }}>{t.nominal.note}</p>}
    {t.intro?.goal && <div class="note-box small" style={{ marginBottom: 12 }}><strong>Goal. </strong>{t.intro.goal}{t.intro.compute && <><br /><strong>Compute. </strong>{t.intro.compute}</>}</div>}
    <div class="stack">
      {mods.map((m) => { const mp = moduleProgress(cur, m.id); return <section class="panel">
        <header><div class="grow"><h2>{m.title}</h2><div class="small muted" style={{ marginTop: 2 }}>{m.summary}</div>
          {m.gate && <div class="small" style={{ marginTop: 4 }}><strong>Gate:</strong> {m.gate}</div>}</div>
          <div style={{ width: 170 }}><Bar pct={mp.pct} color={tc(t)} /><div class="tiny muted" style={{ marginTop: 3 }}>{fmtUnits(m.unitIds.reduce((a, x) => a + unitFraction(cur, x), 0))} of {m.unitIds.length} {t.unitLabel.toLowerCase()}s · {mp.reqDone}/{mp.reqTotal} tasks</div></div></header>
        <div class="units">{m.unitIds.map((uid) => { const u = cur.unit.get(uid)!; const up = unitProgress(cur, uid); const us = unitState(uid);
          return <a class="urow" href={`#/unit/${uid}`}>
            <span class="lbl">{u.label}</span>
            <span class="grow" style={{ minWidth: 0 }}>{u.title}{u.kind && u.kind !== 'concept' && <span class="chip" style={{ marginLeft: 6 }}>{t.kinds?.[u.kind] || u.kind}</span>}{us?.doneAt && <span class="chip st-done" style={{ marginLeft: 6 }}>Marked complete</span>}</span>
            <Bar pct={up.pct} color={tc(t)} /><span class="small muted" style={{ textAlign: 'right' }}>{up.reqDone}/{up.reqTotal}</span>
          </a>; })}</div>
      </section>; })}
    </div>
    {ix && <p class="small muted" style={{ marginTop: 12 }}>DSA readout (level, checkpoints, review queue) is under <a href="#/analytics?track=dsa">Progress</a> and <a href="#/exercises">Coding exercises</a>.</p>}
  </div>;
}

// ====================================================================== Unit
export function UnitView({ id }: { id: string }) {
  const cur = useData()!;
  const u = cur.unit.get(id);
  if (!u) return <Empty>Unknown unit.</Empty>;
  const t = cur.track.get(u.trackId)!; const m = cur.module.get(u.moduleId)!;
  const us = unitState(id);
  const tasks = cur.tasksOfUnit.get(id) || [];
  const up = unitProgress(cur, id);
  const units = cur.unitsOf.get(u.trackId)!; const i = units.indexOf(u);
  const [note, setNote] = useState('');
  return <div class="reading" style={{ '--c': tc(t) } as any}>
    <div class="crumbs"><a href={`#/track/${t.id}`}>{t.name}</a>›<span>{m.title}</span></div>
    <div class="page-head"><div><h1>{u.title.startsWith(u.label) ? u.title : `${u.label}: ${u.title}`}</h1>{u.goal && <p>{u.goal}</p>}{u.why && <p class="small">{u.why}</p>}
      <div class="row small muted" style={{ marginTop: 6 }}><Origin o={u.origin} /><span>{fmtUnits(unitFraction(cur, id))} of this {u.label.split(' ')[0].toLowerCase()} done · {up.reqDone}/{up.reqTotal} required tasks · {fmtMin(up.reqMin)} of required work</span>{u.nominalDates && <span>· originally dated {u.nominalDates} (reference only)</span>}</div></div>
      <div class="row">{u.topicIds.map((tp, j) => <a class="btn primary" href={`#/topic/${tp}`}>{u.topicIds.length > 1 ? `Study page ${j + 1}: ${cur.topic.get(tp)?.title}` : 'Open study page'}</a>)}
        <TutorButton id={id} label={`Chat with Claude about this ${u.label.split(' ')[0].toLowerCase()}`} />
        <button class="btn" onClick={() => setUnitDone(id, u.trackId, !us?.doneAt)}>{us?.doneAt ? `Completed ${us.doneAt} · Reopen` : `Mark ${u.label.toLowerCase()} complete`}</button></div>
    </div>
    {u.note && <div class="note-box small" style={{ marginBottom: 12 }}>{u.note}</div>}
    {u.gate && <div class="note-box info small" style={{ marginBottom: 12 }}><strong>Gate: </strong>{u.gate}</div>}
    {u.trackId === 'dsa' && !['test', 'final', 'coverage'].includes(u.kind || '') && <DsaMode unit={u} />}
    <div class="stack">
      {!!u.checklist.length && <section class="section-card"><h2>{u.checklistTitle || 'Checklist'} <span class="small muted">{u.checklist.reduce((a, c) => a + (c.minutes || 0), 0)} min</span></h2>
        <ul class="checks">{u.checklist.map((c) => { const on = !!us?.checklist?.[c.id]; const extra = /-retdraw$/.test(c.id); return <li class={`${on ? 'on' : ''}${extra ? ' extras-sep' : ''}`}>{extra && <div class="extras-label small muted">Extras — mixed problems from earlier days (optional, speed-run)</div>}<input type="checkbox" id={c.id} checked={on} onChange={() => toggleUnitCheck(id, c.id)} />
          <label for={c.id}><span>{c.minutes ? <span class="mono muted">{c.minutes} min · </span> : null}<strong>{c.text}</strong></span>{c.detail && <div class="small muted">{c.detail}</div>}</label></li>; })}</ul>
        <p class="tiny muted">Schedule checkboxes are your own tracking of the day's plan; progress percentages come from tasks.</p>
      </section>}
      <section class="section-card"><h2>Tasks</h2><TaskGroups tasks={tasks} /></section>
      <CycleTests unit={u} />
      {u.trackId === 'dsa' && <section class="section-card"><h2>Day note</h2>
        <p class="small muted">Which step of the loop failed most today? What will you do differently tomorrow? Paste mock scorecards here.</p>
        {notesFor(id).map(([nid, n]) => <NoteItem id={nid} n={n} />)}
        <textarea value={note} onInput={(e) => setNote((e.target as HTMLTextAreaElement).value)} />
        <div class="row" style={{ marginTop: 6 }}><button class="btn sm" disabled={!note.trim()} onClick={() => { addNote({ md: note, trackId: 'dsa', target: { type: 'unit', id } }); setNote(''); }}>Save note</button>
          <AskButton small label="Ask Claude to review my day" prompt={() => pDsa(cur, id, txDay(cur, attemptIndex(), id, notesFor(id).map(([, n]) => n.md).join('\n\n')))} />
          <SaveReply target={{ type: 'unit', id }} trackId="dsa" label="Save the review" asked={`Day review: ${u.label}`} /></div>
      </section>}
    </div>
    <nav class="row" style={{ justifyContent: 'space-between', marginTop: 18 }}>
      {i > 0 ? <a class="btn" href={`#/unit/${units[i - 1].id}`}>← {units[i - 1].label}</a> : <span />}
      {i < units.length - 1 ? <a class="btn" href={`#/unit/${units[i + 1].id}`}>{units[i + 1].label} →</a> : <span />}
    </nav>
  </div>;
}

// ---------------------------------------------------------------- the 7 + 1 cycle: tests on their unit, and what is still open
function groupByArea(qs: Question[]) {
  const g: [string, Question[]][] = [];
  for (const q of qs) { const a = q.area || 'Questions'; const x = g.find((y) => y[0] === a); if (x) x[1].push(q); else g.push([a, [q]]); }
  return g;
}

function CycleTests({ unit }: { unit: Unit }) {
  const cur = app.cur!;
  const tests = cur.pack.assessments.filter((a) => a.unitId === unit.id && a.cycle);
  if (!tests.length) return null;
  const today = new Set(tests.flatMap((a) => (a.questions || []).map((q) => q.from || q.id)));
  const open = stillOpen(cur, unit.trackId, unit.id).filter((x) => !today.has(x.origin));   // asked again today anyway
  const cold = unit.trackId === 'dsa' ? openColdProblems(cur, unit.id) : [];
  return <>
    <section class="section-card" id="still-open"><h2>Still open from earlier tests <span class="small muted">{open.length + cold.length}</span></h2>
      {!open.length && !cold.length ? <p class="small muted">Nothing open. Anything you mark Missed or Partly on a test appears here on every later test until you mark a later answer Got it.</p> : <>
        <p class="small muted">Answer each again from memory before today's test, then open the model answer and mark yourself. Got it clears it from later tests.</p>
        {open.map((x) => { const rid = retryId(x.origin, unit.id); const r = store.get<any>(`answer:${rid}`);
          return <div class="q"><div class="row small"><span class={`chip ${x.score === 0 ? 'st-revision' : ''}`}>{x.score === 0 ? 'Missed' : 'Partly'}</span><span class="muted">{x.unitLabel}{x.copies > 1 ? ` · marked ${x.copies} times` : ''}</span>{r?.selfScore === 2 && <span class="chip st-done">Cleared today</span>}</div>
            <Markdown md={x.q.q} compact /><AnswerBox id={rid} trackId={unit.trackId} rows={2} />
            <div class="row"><details class="fold grow"><summary>Model answer</summary><Markdown md={x.q.a} compact /></details>
              <AskButton small quiet label="Ask Claude to mark my answer" prompt={() => pAnswer(cur, unit.trackId, x.q, r?.text || '', unit.topicIds[0])} /></div></div>; })}
        {!!cold.length && <><h3>Cold problems from earlier test days, not yet cleared</h3><p class="small muted">From the review queue; re-solve them from a blank editor and log the attempt.</p>{cold.map((t) => <TaskRow task={t} />)}</>}
      </>}
    </section>
    {tests.map((a) => <section class="section-card" id={a.id}><h2>{a.title} <span class="small muted">{a.questions!.length} items</span></h2>
      {a.note && <p class="small muted">{a.note}</p>}
      {groupByArea(a.questions!).map(([area, qs]) => <div><h3>{area}</h3>
        {(cur.track.get(unit.trackId) as any)?.cycleAreas?.[area] && <p class="small muted">{(cur.track.get(unit.trackId) as any).cycleAreas[area]}</p>}
        {qs.map((q, i) => <div class="q"><div><strong>{i + 1}. </strong>{q.key && <span class="chip" title="Key item: it comes back on later tests" style={{ marginRight: 6 }}>key</span>}<Markdown md={q.q} compact /></div>
          <AnswerBox id={q.id} trackId={a.trackId} rows={3} />
          <div class="row">{q.a ? <details class="fold grow"><summary>Model answer</summary><Markdown md={q.a} compact /></details> : <p class="tiny muted grow">No model answer: this one is about your own work.</p>}
            <AskButton small quiet label="Ask Claude to mark my answer" prompt={() => pAnswer(cur, unit.trackId, q, store.get<any>(`answer:${q.id}`)?.text || '', unit.topicIds[0])} /></div></div>)}</div>)}
    </section>)}
  </>;
}

function DsaMode({ unit }: { unit: Unit }) {
  const cur = app.cur!; const ix = attemptIndex(); const m = modeFor(cur, ix, unit.n);
  return <div class="note-box small" style={{ marginBottom: 12 }}>
    <strong>Suggested mode: {m ? MODES[m.mode!][0] : 'Steady'}</strong> {m ? `(set by the ${m.label} cold set, ${m.ok} of ${m.n} solved independently). ` : '(no test result yet). '}
    {MODES[m ? m.mode! : 'steady'][1]} <span class="muted">A suggestion from the DSA 40 method; the app changes nothing on its own.</span>
  </div>;
}

export function TaskGroups({ tasks }: { tasks: Task[] }) {
  const groups: [string, Task[]][] = [];
  for (const t of tasks) { const g = groups.find((x) => x[0] === t.group); if (g) g[1].push(t); else groups.push([t.group, [t]]); }
  if (!tasks.length) return <Empty>No tasks.</Empty>;
  return <div>{groups.map(([g, ts]) => <div><div class="group-h"><h4>{g || 'Tasks'}</h4><span class="tiny muted">{ts.reduce((a, t) => a + t.minutes, 0)} min{ts.every((t) => !t.required) ? ' · optional' : ''}</span></div>
    {ts.map((t) => <TaskRow task={t} />)}</div>)}</div>;
}

// ====================================================================== Topic (the study page)
export function TopicView({ id }: { id: string }) {
  const cur = useData()!;
  const tp = cur.topic.get(id);
  const [disc, setDisc] = useState<string | null>(null);
  const [note, setNote] = useState('');
  if (!tp) return <Empty>Unknown topic.</Empty>;
  const t = cur.track.get(tp.trackId)!; const u = cur.unit.get(tp.unitId)!;
  const ts = topicState(id);
  const tasks = tp.taskIds.map((x) => cur.task.get(x)!).filter(Boolean);
  const discKey = `${id}-discovery`;
  const discRec = store.get<any>(k.answer(discKey));
  const revealed = !!discRec?.revealed;
  const all = cur.pack.topics.filter((x) => x.trackId === tp.trackId);
  const order = (cur.unitsOf.get(tp.trackId) || []).flatMap((x) => x.topicIds);
  const i = order.indexOf(id);
  return <div style={{ '--c': tc(t) } as any}>
    <div class="crumbs"><a href={`#/track/${t.id}`}>{t.name}</a>›<a href={`#/unit/${u.id}`}>{u.label}</a></div>
    <div class="page-head"><div><h1>{tp.title}</h1>
      <div class="row small" style={{ marginTop: 6 }}><Origin o={tp.origin} />
        <TutorButton id={id} small primary />
        <button class={'btn sm' + (ts?.bookmarked ? ' primary' : '')} onClick={() => patchTopic(id, { bookmarked: !ts?.bookmarked })}><Icon n="star" s={14} />{ts?.bookmarked ? 'Bookmarked' : 'Bookmark'}</button>
        <button class={'btn sm' + (ts?.revision ? ' primary' : '')} onClick={() => patchTopic(id, { revision: !ts?.revision })}>{ts?.revision ? 'Marked for revision' : 'Mark for revision'}</button>
        {ts?.revision && <label class="row">Review on <input type="date" value={ts?.reviewOn || ''} onChange={(e) => patchTopic(id, { reviewOn: (e.target as HTMLInputElement).value || undefined })} /></label>}
      </div></div></div>
    <div class="stack" style={{ maxWidth: 900 }}>
      {!!tp.objectives.length && <section class="section-card"><h2>Objectives</h2><ul>{tp.objectives.map((o) => <li><Markdown md={o} compact /></li>)}</ul></section>}
      {!!tp.prerequisites.length && <section class="section-card"><h2>Prerequisites</h2><p class="small muted">Shown for orientation; nothing is locked.</p>
        <ul>{tp.prerequisites.map((p) => { const x = cur.topic.get(p) || cur.topic.get(p + '-t1'); const xu = x && cur.unit.get(x.unitId); return <li>{x ? <a href={`#/topic/${x.id}`}>{cur.track.get(x.trackId)?.short} · {xu?.label}: {x.title}</a> : p}</li>; })}</ul></section>}
      {tp.sections.map((s) => <section class="section-card"><h2>{s.title}</h2><Markdown md={s.md} /></section>)}
      {tp.lesson && <section class="section-card lesson-card"><h2>Lesson</h2>
        <h3>Before the lesson</h3><Markdown md={tp.lesson.derive || ''} />
        <label class="field" style={{ marginTop: 8 }}><span>Your attempt (write it before you open the card)</span>
          <textarea value={disc ?? discRec?.text ?? ''} onInput={(e) => setDisc((e.target as HTMLTextAreaElement).value)} onBlur={(e) => { store.put(k.answer(discKey), { text: (e.target as HTMLTextAreaElement).value }); setDisc(null); }} /></label>
        <div class="row" style={{ marginTop: 8 }}>
          {!revealed && <button class="btn primary" onClick={() => store.put(k.answer(discKey), { revealed: true })}>I have attempted it. Show the lesson card</button>}
          <AskButton label="Ask Claude to teach this lesson" prompt={() => pDsa(cur, u.id, txLesson(cur, attemptIndex(), u.id, discRec?.text || ''))} />
          <SaveReply target={{ type: 'topic', id }} trackId="dsa" label="Save the lesson notes" asked={`Lesson: ${tp.title}`} />
        </div>
        {revealed && <div>
          <h3>The idea</h3><Markdown md={tp.lesson.idea || ''} /><h3>The invariant</h3><Markdown md={tp.lesson.invariant || ''} />
          {!!tp.lesson.cues?.length && <><h3>Recognise it</h3><ul>{tp.lesson.cues.map((c) => <li><Markdown md={c} compact /></li>)}</ul></>}
          {!!tp.lesson.switch?.length && <><h3>When the question changes</h3><ul>{tp.lesson.switch.map((c) => <li><Markdown md={c} compact /></li>)}</ul></>}
          {!!tp.lesson.traps?.length && <><h3>Traps</h3><ul>{tp.lesson.traps.map((c) => <li><Markdown md={c} compact /></li>)}</ul></>}
          {tp.lesson.refId && cur.lib.get(tp.lesson.refId)
            ? <p class="small muted" data-testid="lesson-ref">Deeper reference from your own notes, for after you have attempted the problems: <a href={`#/library/${tp.lesson.refId}`}>{cur.lib.get(tp.lesson.refId)!.title}</a></p>
            : tp.lesson.ref ? <p class="small muted" data-testid="lesson-ref">Deeper reference in the original project, for after you have attempted the problems: <code>{tp.lesson.ref}</code></p>
            : !!tp.libraryIds.length && <p class="small muted" data-testid="lesson-ref">Deeper reading from your own notes, for after you have attempted the problems: {tp.libraryIds.filter((l) => cur.lib.get(l)).map((l, n) => <>{n ? ' · ' : ''}<a href={`#/library/${l}`}>{cur.lib.get(l)!.title}</a></>)}</p>}
        </div>}
      </section>}
      {!!tasks.length && <section class="section-card"><h2>Tasks</h2><TopicTasks tasks={tasks} /></section>}
      {!!tp.questions?.length && <section class="section-card"><h2>Check yourself</h2>
        {tp.questions.map((q, n) => <div class="q"><div><strong>{n + 1}. </strong><Markdown md={q.q} compact /></div>
          <AnswerBox id={q.id} trackId={tp.trackId} rows={3} />
          <div class="row"><details class="fold grow"><summary>Model answer</summary><Markdown md={q.a} compact /></details>
            <AskButton small quiet label="Ask Claude to mark my answer" prompt={() => pAnswer(cur, tp.trackId, q, store.get<any>(k.answer(q.id))?.text || '', tp.id)} />
            <SaveReply target={{ type: 'topic', id: tp.id }} trackId={tp.trackId} label="Save reply" asked={`Mark my answer: ${q.q.slice(0, 300)}`} /></div></div>)}</section>}
      {!!tp.mistakes.length && <section class="section-card"><h2>Common mistakes</h2>
        {tp.mistakes.map((m) => <div class="q"><Markdown md={m.text} compact />{m.counterexample && <div class="note-box warn small"><strong>Counterexample. </strong><Markdown md={m.counterexample} compact /></div>}</div>)}</section>}
      {!!tp.refs.length && <section class="section-card"><h2>References</h2><ul>{tp.refs.map((r) => <li>{r.url ? <a href={r.url} target="_blank" rel="noopener noreferrer">{r.title}</a> : r.title}{r.source && <span class="muted"> · {r.source}</span>}{r.note && <div class="small muted">{r.note}</div>}</li>)}</ul></section>}
      {!!tp.libraryIds.length && <section class="section-card"><h2>In your library</h2><ul>{tp.libraryIds.map((l) => <li><a href={`#/library/${l}`}>{cur.lib.get(l)?.title || l}</a> <span class="small muted">{cur.lib.get(l)?.group}</span></li>)}</ul></section>}
      {!!tp.checklist.length && <section class="section-card"><h2>Checklist</h2><ul class="checks">{tp.checklist.map((c) => { const on = !!ts?.checklist?.[c.id];
        return <li class={on ? 'on' : ''}><input type="checkbox" id={c.id} checked={on} onChange={() => toggleTopicCheck(id, c.id)} /><label for={c.id}>{c.text}</label></li>; })}</ul></section>}
      {!!tp.related.length && <section class="section-card"><h2>Related in other tracks</h2><ul>{tp.related.map((r) => { const x = cur.topic.get(r) || cur.topic.get(r + '-t1'); const xu = x && cur.unit.get(x.unitId);
        return <li>{x ? <a href={`#/topic/${x.id}`}><TrackChip id={x.trackId} /> {xu?.label}: {x.title}</a> : r}</li>; })}</ul></section>}
      <DoubtsBox target={{ type: 'topic', id }} trackId={tp.trackId} />
      <section class="section-card"><h2>Notes</h2>
        <div class="stack-s">{notesFor(id).map(([nid, n]) => <NoteItem id={nid} n={n} />)}</div>
        <textarea style={{ marginTop: 8 }} placeholder="Your notes on this topic (Markdown, math with \( \) and $$ $$)" value={note} onInput={(e) => setNote((e.target as HTMLTextAreaElement).value)} />
        <button class="btn sm" style={{ marginTop: 6 }} disabled={!note.trim()} onClick={() => { addNote({ md: note, trackId: tp.trackId, target: { type: 'topic', id } }); setNote(''); }}>Save note</button>
      </section>
      <nav class="row" style={{ justifyContent: 'space-between' }}>
        {i > 0 ? <a class="btn" href={`#/topic/${order[i - 1]}`}>← {cur.unit.get(cur.topic.get(order[i - 1])!.unitId)?.label}</a> : <span />}
        {i < order.length - 1 && i >= 0 ? <a class="btn" href={`#/topic/${order[i + 1]}`}>{cur.unit.get(cur.topic.get(order[i + 1])!.unitId)?.label} →</a> : <span />}
      </nav>
      <p class="tiny muted">{all.length} study pages in this track. Opening a page never marks anything complete.</p>
    </div>
  </div>;
}

function TopicTasks({ tasks }: { tasks: Task[] }) {
  const groups: [string, Task[]][] = [];
  for (const t of tasks) { const g = groups.find((x) => x[0] === t.group); if (g) g[1].push(t); else groups.push([t.group, [t]]); }
  return <div>{groups.map(([g, ts]) => <div><div class="group-h"><h4>{g}</h4><span class="tiny muted">{ts.reduce((a, t) => a + t.minutes, 0)} min</span></div>
    {ts.map((t) => <div class="trow" style={{ display: 'block' }}>
      <TaskRow task={t} />
      {t.detail && <div style={{ paddingLeft: 4 }}><Markdown md={t.detail} compact /></div>}
      {t.url && <div class="small"><a href={t.url} target="_blank" rel="noopener noreferrer">{t.source || 'Open link'}</a></div>}
      {t.type === 'drill' && t.answer && <div class="stack-s" style={{ marginTop: 6 }}><AnswerBox id={t.id} trackId={t.trackId} rows={3} /><details class="fold"><summary>Model answer</summary><Markdown md={t.answer} compact /></details></div>}
      {t.steps && t.type !== 'drill' && <details class="fold"><summary>{t.steps.length} steps{t.check ? ' and the check' : ''}</summary><ol>{t.steps.map((s) => <li><Markdown md={s} compact /></li>)}</ol>{t.check && <div class="note-box small"><strong>Done when: </strong>{t.check}</div>}</details>}
    </div>)}</div>)}</div>;
}

import { useEffect, useMemo, useState } from 'preact/hooks';
import { app } from '../../core/app';
import { store } from '../../core/store';
import { libraryText } from '../../core/pack';
import {
  addNote, allTasks, answerOf, k, notes, notesFor, statusOf, taskState, topicState, unitProgress, fmtPct,
} from '../../core/progress';
import { attemptIndex, outcome, outLabel, reviewLists, gate, gateUnits, finalUnit, isLocked, visibleLibrary } from '../../core/dsa';
import type { LibraryEntry, NoteState, Task } from '../../core/types';
import { Bar, Empty, Icon, Markdown, Origin, StatusChip, TrackChip, go, openTask, parseHash, useData, withQuery, plural, tc } from '../lib';
import { AnswerBox, NoteItem, TaskRow } from './task';
import { stillOpen } from '../../core/carry';

// ====================================================================== Roadmaps
export function Roadmaps() {
  const cur = useData()!;
  return <div>
    <div class="page-head"><div><h1>Roadmaps</h1><p>Each track's sequence of modules and units, shaded by your progress. Order is a suggestion; open any unit at any time.</p></div></div>
    <div class="stack">{cur.tracks.map((t) => { const units = cur.unitsOf.get(t.id) || []; return <section class="panel" style={{ '--c': tc(t) } as any}>
      <header><div class="row"><span class="tdot" /><h2><a href={`#/track/${t.id}`} style={{ color: 'inherit' }}>{t.name}</a></h2><span class="small muted">{units.length} {t.unitLabel.toLowerCase()}s</span></div></header>
      <div class="body stack-s">
        {(cur.modulesOf.get(t.id) || []).map((m) => <div class="rm">
          <div class="small"><strong>{m.title}</strong><div class="tiny muted">{m.unitIds.length} {t.unitLabel.toLowerCase()}s</div></div>
          <div class="strip">{m.unitIds.map((uid) => { const u = cur.unit.get(uid)!; const p = unitProgress(cur, uid);
            return <a href={`#/unit/${uid}`} class={p.pct >= 99.5 ? 'full' : ''} title={`${u.label}: ${u.title} (${fmtPct(p.pct)})`} aria-label={`${u.label}: ${u.title}, ${fmtPct(p.pct)}`}><span style={{ height: `${p.pct}%` }} /></a>; })}</div>
        </div>)}
      </div></section>; })}</div>
  </div>;
}

// ====================================================================== Library
export function Library() {
  const cur = useData()!;
  const r = parseHash();
  const track = r.q.get('track') || '';
  const [q, setQ] = useState('');
  const items = visibleLibrary(cur).filter((l) => (!track || l.trackId === track) && (!q || (l.title + ' ' + l.path + ' ' + l.group).toLowerCase().includes(q.toLowerCase())));
  const groups = new Map<string, LibraryEntry[]>();
  for (const l of items) { const g = `${l.trackId}|${l.group || 'Other'}`; if (!groups.has(g)) groups.set(g, []); groups.get(g)!.push(l); }
  return <div>
    <div class="page-head"><div><h1>Library</h1><p>Every original note, write-up, problem list and method document, kept whole and searchable. Stored on this device for offline reading.</p></div></div>
    <div class="filters">
      <select value={track} onChange={(e) => withQuery('track', (e.target as HTMLSelectElement).value || null)} aria-label="Track"><option value="">All tracks</option>{cur.tracks.map((t) => <option value={t.id}>{t.name}</option>)}</select>
      <input type="search" placeholder="Filter by title" value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)} aria-label="Filter library" />
      <span class="small muted">{plural(items.length, 'document')}</span>
      <a class="small" href={`#/search?lib=1`}>Search inside documents</a>
    </div>
    <div class="stack">{[...groups].map(([g, ls]) => { const [tid, name] = g.split('|'); return <section class="panel">
      <header><div class="row"><TrackChip id={tid} /><h2>{name}</h2></div><span class="small muted">{ls.length}</span></header>
      <div class="body flush scroll-x"><table class="t"><tbody>{ls.map((l) => { const st = store.get<any>(k.lib(l.id));
        return <tr class="click" onClick={() => go(`/library/${l.id}`)}><td>{l.title}{st?.bookmarked && ' ★'}</td><td class="small muted">{l.kind}</td><td class="num small muted nowrap">{(l.bytes / 1024).toFixed(0)} KB</td><td><Origin o={l.origin} /></td></tr>; })}</tbody></table></div>
    </section>; })}</div>
    {!items.length && <Empty>No documents match.</Empty>}
  </div>;
}

export function LibraryDoc({ id }: { id: string }) {
  const cur = useData()!;
  const l = cur.lib.get(id);
  const [text, setText] = useState<string | null | undefined>(undefined);
  const [toc, setToc] = useState<{ id: string; text: string; level: number }[]>([]);
  const [note, setNote] = useState('');
  const locked = isLocked(l);
  useEffect(() => { setText(undefined); if (!locked) libraryText(id).then(setText); }, [id, locked]);
  if (!l) return <Empty>Unknown document.</Empty>;
  if (locked) {
    const t = cur.task.get(l.lockedBy!);
    return <div data-testid="locked-doc">
      <div class="crumbs"><a href={`#/library?track=${l.trackId}`}>Library</a>›<span>{l.group}</span></div>
      <div class="page-head"><div><h1>Locked until you attempt the problem</h1></div></div>
      <div class="note-box info">This document opens after you log an attempt on {t ? <a href={`#/unit/${t.unitId}?task=${t.id}`}>{t.title}</a> : 'its problem'}, so you compare your reasoning with it only after you have tried. Log the attempt in the task's Attempts section, whatever the result.</div>
    </div>;
  }
  const st = store.get<any>(k.lib(id));
  const topics = cur.topicsByLib.get(id) || [];
  return <div>
    <div class="crumbs"><a href={`#/library?track=${l.trackId}`}>Library</a>›<span>{l.group}</span></div>
    <div class="page-head"><div><h1>{l.title}</h1><div class="row small muted" style={{ marginTop: 6 }}><TrackChip id={l.trackId} /><Origin o={l.origin} /><span class="mono">{l.path}</span><span>{(l.bytes / 1024).toFixed(0)} KB</span></div></div>
      <div class="row">
        <button class={'btn sm' + (st?.bookmarked ? ' primary' : '')} onClick={() => store.put(k.lib(id), { bookmarked: !st?.bookmarked })}><Icon n="star" s={14} />{st?.bookmarked ? 'Bookmarked' : 'Bookmark'}</button>
        <button class={'btn sm' + (st?.revision ? ' primary' : '')} onClick={() => store.put(k.lib(id), { revision: !st?.revision })}>{st?.revision ? 'Marked for revision' : 'Mark for revision'}</button>
      </div></div>
    {!!topics.length && <p class="small">Used by: {topics.map((t, i) => { const tp = cur.topic.get(t)!; return <>{i > 0 && ' · '}<a href={`#/topic/${t}`}>{cur.unit.get(tp.unitId)?.label}: {tp.title}</a></>; })}</p>}
    {text === undefined ? <p class="muted">Loading…</p> : text === null ? <div class="note-box warn">This document is not on this device yet. Sign in so it downloads from your cloud, or import the curriculum pack in Settings.</div> :
      <div class="doc-layout">
        <div class="section-card">{l.kind === 'markdown' ? <Markdown md={text} onToc={setToc} /> : l.kind === 'csv' ? <CsvTable text={text} /> : <Markdown md={'```' + (l.kind === 'code' ? 'python' : '') + '\n' + text + '\n```'} />}</div>
        {toc.length > 2 && <nav class="toc" aria-label="Contents">{toc.filter((h) => h.level <= 3).map((h) => <a class={'l' + h.level} href={`#/library/${id}`} onClick={(e) => { e.preventDefault(); const to = () => document.getElementById(h.id)?.scrollIntoView({ behavior: 'smooth', block: 'start' }); if (!document.getElementById(h.id) && (h as any).mount) { (h as any).mount(); setTimeout(to, 60); } else to(); }}>{h.text}</a>)}</nav>}
      </div>}
    <section class="section-card" style={{ marginTop: 14, maxWidth: 900 }}><h2>Notes on this document</h2>
      <div class="stack-s">{notesFor(id).map(([nid, n]) => <NoteItem id={nid} n={n} />)}</div>
      <textarea style={{ marginTop: 8 }} value={note} onInput={(e) => setNote((e.target as HTMLTextAreaElement).value)} />
      <button class="btn sm" style={{ marginTop: 6 }} disabled={!note.trim()} onClick={() => { addNote({ md: note, trackId: l.trackId, target: { type: 'library', id } }); setNote(''); }}>Save note</button></section>
  </div>;
}

function parseCsv(text: string): string[][] {
  const rows: string[][] = []; let row: string[] = []; let f = ''; let q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"') q = true; else if (c === ',') { row.push(f); f = ''; } else if (c === '\n') { row.push(f); rows.push(row); row = []; f = ''; } else if (c !== '\r') f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  return rows;
}
function CsvTable({ text }: { text: string }) {
  const rows = useMemo(() => parseCsv(text), [text]);
  const [q, setQ] = useState(''); const [lim, setLim] = useState(200);
  const head = rows[0] || []; const body = rows.slice(1).filter((r) => !q || r.join(' ').toLowerCase().includes(q.toLowerCase()));
  return <div class="stack-s"><input type="search" placeholder="Filter rows" value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)} />
    <div class="scroll-x"><table class="t"><thead><tr>{head.map((h) => <th>{h}</th>)}</tr></thead>
      <tbody>{body.slice(0, lim).map((r) => <tr>{r.map((c, i) => <td class="small">{/^https?:/.test(c) ? <a href={c} target="_blank" rel="noopener noreferrer">link</a> : /Acceptance/.test(head[i] || '') ? (100 * +c).toFixed(1) + '%' : c}</td>)}</tr>)}</tbody></table></div>
    {body.length > lim && <button class="btn sm" onClick={() => setLim(lim + 500)}>Show more ({body.length - lim} left)</button>}
    <p class="tiny muted">{body.length} rows</p></div>;
}

// ====================================================================== Coding exercises
const CODE_TYPES = new Set(['problem', 'build', 'lab', 'exercise', 'code', 'machine']);
export function Exercises() {
  const cur = useData()!;
  const r = parseHash();
  const track = r.q.get('track') || ''; const diff = r.q.get('diff') || ''; const st = r.q.get('status') || ''; const role = r.q.get('role') || '';
  const ix = attemptIndex();
  const list = allTasks(cur).filter((t) => CODE_TYPES.has(t.type) && (!track || t.trackId === track) && (!diff || t.difficulty === diff) && (!st || statusOf(t.id) === st) && (!role || t.meta?.role === role));
  const [lim, setLim] = useState(150);
  const rl = reviewLists(ix);
  const roles = cur.track.get('dsa')?.roles || [];
  return <div>
    <div class="page-head"><div><h1>Coding exercises</h1><p>Problems, labs and builds from every track. For LeetCode problems, log attempts with the DSA 40 method; results are what you report, never simulated.</p></div></div>
    <div class="grid cols-2" style={{ marginBottom: 14 }}>
      <section class="panel"><header><h2>Suggested re-solves</h2><span class="small muted">{rl.due.length} due · {rl.later.length} later · {rl.retired} cleared</span></header>
        <div class="body flush">{!rl.due.length ? <Empty>Nothing suggested today. Problems you needed help on come back here a few days later, as the DSA 40 method describes.</Empty> :
          <table class="t"><tbody>{rl.due.map((x) => { const t = cur.task.get(x.taskId)!; return <tr class="click" onClick={() => openTask(t.id)}><td>{t.title}</td><td class="small muted">{x.why}</td><td class="small nowrap">{x.streak}/{x.need}</td></tr>; })}</tbody></table>}</div></section>
      <section class="panel"><header><h2>DSA tests</h2><a class="small" href="#/analytics?track=dsa">Full readout</a></header>
        <div class="body flush"><table class="t"><tbody>{[...gateUnits(cur), ...[finalUnit(cur)].filter(Boolean)].map((u) => { const G = gate(cur, ix, u!.id); return <tr class="click" onClick={() => go(`/unit/${u!.id}`)}><td>{u!.label}</td><td class="small">{G.n ? `${G.ok} of ${G.n} independent` : 'not taken'}</td><td style={{ width: '35%' }}>{G.n ? <Bar pct={G.rate || 0} /> : null}</td></tr>; })}</tbody></table></div></section>
    </div>
    <div class="filters">
      <select value={track} onChange={(e) => withQuery('track', (e.target as HTMLSelectElement).value || null)} aria-label="Track"><option value="">All tracks</option>{cur.tracks.map((t) => <option value={t.id}>{t.name}</option>)}</select>
      <select value={diff} onChange={(e) => withQuery('diff', (e.target as HTMLSelectElement).value || null)} aria-label="Difficulty"><option value="">Any difficulty</option><option>Easy</option><option>Medium</option><option>Hard</option></select>
      <select value={st} onChange={(e) => withQuery('status', (e.target as HTMLSelectElement).value || null)} aria-label="Status"><option value="">Any status</option><option value="backlog">Backlog</option><option value="todo">To Do</option><option value="inprogress">In Progress</option><option value="revision">Revision</option><option value="done">Completed</option></select>
      {(!track || track === 'dsa') && <select value={role} onChange={(e) => withQuery('role', (e.target as HTMLSelectElement).value || null)} aria-label="Problem set"><option value="">Any DSA set</option>{roles.map((x) => <option value={x.id}>{x.name}</option>)}</select>}
      <span class="small muted">{plural(list.length, 'exercise')}</span>
    </div>
    <div class="panel scroll-x"><table class="t">
      <thead><tr><th>Exercise</th><th>Track</th><th>Unit</th><th>Difficulty</th><th class="num">Min</th><th>Status</th><th>Last attempt</th></tr></thead>
      <tbody>{list.slice(0, lim).map((t) => { const at = ix.get(t.id) || []; const last = at[at.length - 1];
        return <tr class="click" onClick={() => openTask(t.id)}><td>{t.title}{!t.required && <span class="chip" style={{ marginLeft: 6 }}>opt</span>}</td><td><TrackChip id={t.trackId} /></td>
          <td class="small nowrap">{cur.unit.get(t.unitId)?.label}</td><td>{t.difficulty && <span class={`chip diff-${t.difficulty}`}>{t.difficulty}</span>}</td>
          <td class="num">{t.minutes}</td><td><StatusChip s={statusOf(t.id)} /></td><td class="small">{last ? `${outLabel(last)} (${at.length})` : ''}</td></tr>; })}</tbody></table></div>
    {list.length > lim && <button class="btn" style={{ marginTop: 10 }} onClick={() => setLim(lim + 300)}>Show more</button>}
  </div>;
}

// ====================================================================== Assessments
export function Assessments() {
  const cur = useData()!;
  const banks = cur.tracks.map((t) => {
    const qs = cur.pack.topics.filter((x) => x.trackId === t.id).flatMap((x) => (x.questions || []).map((q) => ({ q, tp: x })));
    const drills = (cur.tasksOfTrack.get(t.id) || []).filter((x) => x.type === 'drill');
    return { t, qs, drills };
  });
  return <div>
    <div class="page-head"><div><h1>Assessments</h1><p>Diagnostics, tests, checkpoints and every question bank. Write your answer, open the model answer, and mark yourself. The app does not grade or invent feedback.</p></div></div>
    <section class="panel"><header><h2>Tests and checkpoints</h2></header><div class="body flush scroll-x"><table class="t">
      <thead><tr><th>Assessment</th><th>Track</th><th>Kind</th><th class="num">Items</th><th>Answered / attempted</th></tr></thead>
      <tbody>{cur.pack.assessments.map((a) => { const n = a.questions?.length || a.taskIds?.length || 0;
        const done = a.questions ? a.questions.filter((q) => answerOf(q.id)?.text?.trim()).length : (a.taskIds || []).filter((t) => attemptIndex().has(t)).length;
        return <tr class="click" onClick={() => go(`/assessment/${a.id}`)}><td>{a.title}</td><td><TrackChip id={a.trackId} /></td><td class="small">{a.kind}</td><td class="num">{n}</td><td class="small">{done} of {n}</td></tr>; })}</tbody></table></div></section>
    <section class="panel" style={{ marginTop: 14 }}><header><h2>Question banks</h2></header><div class="body flush scroll-x"><table class="t">
      <thead><tr><th>Track</th><th class="num">Topic questions</th><th class="num">Drills</th><th>Answered</th><th>Self-marked "got it"</th></tr></thead>
      <tbody>{banks.map(({ t, qs, drills }) => { const ids = [...qs.map((x) => x.q.id), ...drills.map((d) => d.id)];
        const ans = ids.filter((i) => answerOf(i)?.text?.trim()).length; const got = ids.filter((i) => answerOf(i)?.selfScore === 2).length;
        return <tr class="click" onClick={() => go(`/questions/${t.id}`)}><td><div class="row"><span class="tdot" style={{ '--c': tc(t) } as any} />{t.name}</div></td><td class="num">{qs.length}</td><td class="num">{drills.length}</td><td class="small">{ans} of {ids.length}</td><td class="small">{got}</td></tr>; })}</tbody></table></div></section>
  </div>;
}

export function AssessmentView({ id }: { id: string }) {
  const cur = useData()!;
  const a = cur.assessment.get(id);
  if (!a) return <Empty>Unknown assessment.</Empty>;
  const ix = attemptIndex();
  return <div class="reading">
    <div class="crumbs"><a href="#/assessments">Assessments</a>›<a href={`#/track/${a.trackId}`}>{cur.track.get(a.trackId)?.name}</a></div>
    <div class="page-head"><div><h1>{a.title}</h1>{a.note && <p>{a.note}</p>}<div class="row small" style={{ marginTop: 6 }}><Origin o={a.origin} />{a.unitId && <a href={`#/unit/${a.unitId}`}>{cur.unit.get(a.unitId)?.label}</a>}</div></div></div>
    {a.questions && <div class="section-card">{a.questions.map((q, n) => { let area = ''; return <div class="q">
      {q.area && <h4 style={{ marginBottom: 4 }}>{q.area}</h4>}
      <div><strong>{n + 1}. </strong><Markdown md={q.q} compact /></div>
      <AnswerBox id={q.id} trackId={a.trackId} rows={3} />
      {q.a ? <details class="fold"><summary>Model answer</summary><Markdown md={q.a} compact /></details> : <p class="tiny muted">No model answer: this question is about you.</p>}
    </div>; })}</div>}
    {a.taskIds && <div class="section-card">{a.taskIds.map((tid) => { const t = cur.task.get(tid)!; const at = ix.get(tid)?.[0];
      return <div class="trow"><div class="grow"><div class="title" onClick={() => openTask(tid)}>{t.title}</div><div class="small muted">{t.difficulty} · limit {t.meta?.limit} min</div></div>
        <span class="small">{at ? `${outLabel(at)}${at.prior === 'known' ? ' (excluded)' : ''}` : 'not attempted'}</span></div>; })}</div>}
  </div>;
}

export function QuestionBank({ trackId }: { trackId: string }) {
  const cur = useData()!;
  const t = cur.track.get(trackId)!;
  const [only, setOnly] = useState('');
  const tps = cur.pack.topics.filter((x) => x.trackId === trackId && ((x.questions?.length || 0) > 0 || x.taskIds.some((i) => cur.task.get(i)?.type === 'drill')));
  const keep = (id: string) => !only || (only === 'unanswered' ? !answerOf(id)?.text?.trim() : only === 'missed' ? (answerOf(id)?.selfScore ?? 9) < 2 : true);
  return <div class="reading">
    <div class="crumbs"><a href="#/assessments">Assessments</a></div>
    <div class="page-head"><div><h1>{t.name}: questions</h1><p>Questions from each study page and every drill, in curriculum order.</p></div>
      <div class="seg">{[['', 'All'], ['unanswered', 'Unanswered'], ['missed', 'Not yet "got it"']].map(([v, l]) => <button class={only === v ? 'on' : ''} onClick={() => setOnly(v)}>{l}</button>)}</div></div>
    <div class="stack">{tps.map((tp) => { const qs = (tp.questions || []).filter((q) => keep(q.id)); const ds = tp.taskIds.map((i) => cur.task.get(i)!).filter((d) => d?.type === 'drill' && keep(d.id));
      if (!qs.length && !ds.length) return null;
      return <section class="section-card"><h2><a href={`#/topic/${tp.id}`}>{cur.unit.get(tp.unitId)?.label}: {tp.title}</a></h2>
        {qs.map((q) => <div class="q"><Markdown md={q.q} compact /><AnswerBox id={q.id} trackId={trackId} rows={2} /><details class="fold"><summary>Model answer</summary><Markdown md={q.a} compact /></details></div>)}
        {ds.map((d) => <div class="q"><Markdown md={d.title} compact /><AnswerBox id={d.id} trackId={trackId} rows={2} /><details class="fold"><summary>Model answer</summary><Markdown md={d.answer || ''} compact /></details></div>)}
      </section>; })}</div>
  </div>;
}

// ====================================================================== Revision
export function Revision() {
  const cur = useData()!;
  const tasks = allTasks(cur).filter((t) => statusOf(t.id) === 'revision');
  const topics = store.list<any>('topic').filter(([, s]) => s.revision).map(([id, s]) => ({ id, s, tp: cur.topic.get(id) })).filter((x) => x.tp);
  const libs = store.list<any>('lib').filter(([, s]) => s.revision).map(([id]) => cur.lib.get(id)).filter(Boolean) as LibraryEntry[];
  const weak = store.list<any>('answer').filter(([, a]) => a.selfScore !== undefined && a.selfScore < 2).length;
  const rl = reviewLists(attemptIndex());
  const opens = cur.tracks.map((t) => ({ t, items: stillOpen(cur, t.id) })).filter((x) => x.items.length);
  const byDate = (a?: string, b?: string) => (a || '9999') < (b || '9999') ? -1 : 1;
  return <div>
    <div class="page-head"><div><h1>Revision</h1><p>Everything you have marked to revisit. Items stay here until you move them; review dates are ones you set.</p></div></div>
    {!!opens.length && <section class="panel" style={{ marginBottom: 14 }}><header><h2>Still open from tests</h2><span class="small muted">Missed or Partly, not yet marked Got it on a later copy</span></header><div class="body flush"><table class="t"><tbody>
      {opens.map(({ t, items }) => <tr><td><TrackChip id={t.id} /></td><td class="num">{items.length}</td><td class="small">{items.filter((x) => x.score === 0).length} missed, {items.filter((x) => x.score === 1).length} partly</td><td class="small muted">They appear at the top of your next test{t.unitLabel === 'Week' ? ' (each week opens with one)' : ''}.</td></tr>)}</tbody></table></div></section>}
    <div class="grid cols-2">
      <section class="panel"><header><h2>Tasks in Revision</h2><span class="small muted">{tasks.length}</span></header><div class="body">
        {!tasks.length ? <Empty>Move a card to the Revision column to keep it here.</Empty> : tasks.sort((a, b) => byDate(taskState(a.id)?.reviewOn, taskState(b.id)?.reviewOn)).map((t) => <div><TaskRow task={t} showTrack showUnit />{taskState(t.id)?.reviewOn && <div class="tiny muted">Review on {taskState(t.id)?.reviewOn}</div>}</div>)}</div></section>
      <section class="panel"><header><h2>Study pages marked for revision</h2><span class="small muted">{topics.length}</span></header><div class="body flush">
        {!topics.length ? <Empty>Use "Mark for revision" on any study page.</Empty> : <table class="t"><tbody>{topics.sort((a, b) => byDate(a.s.reviewOn, b.s.reviewOn)).map(({ id, s, tp }) =>
          <tr class="click" onClick={() => go(`/topic/${id}`)}><td><TrackChip id={tp!.trackId} /></td><td>{cur.unit.get(tp!.unitId)?.label}: {tp!.title}</td><td class="small muted nowrap">{s.reviewOn || ''}</td></tr>)}</tbody></table>}</div></section>
      <section class="panel"><header><h2>Library documents</h2><span class="small muted">{libs.length}</span></header><div class="body flush">
        {!libs.length ? <Empty>Nothing marked.</Empty> : <table class="t"><tbody>{libs.map((l) => <tr class="click" onClick={() => go(`/library/${l.id}`)}><td><TrackChip id={l.trackId} /></td><td>{l.title}</td></tr>)}</tbody></table>}</div></section>
      <section class="panel"><header><h2>Questions to revisit</h2></header><div class="body small">
        <p>{weak} answers you marked "Missed it" or "Partly". Open a question bank and filter to <em>Not yet "got it"</em>.</p>
        <div class="row">{cur.tracks.map((t) => <a class="btn sm" href={`#/questions/${t.id}`}>{t.short}</a>)}</div>
        <p class="muted">DSA re-solves suggested by the method: {rl.due.length} due, {rl.later.length} later. <a href="#/exercises">Open coding exercises</a>.</p></div></section>
    </div>
  </div>;
}

// ====================================================================== Bookmarks
export function Bookmarks() {
  const cur = useData()!;
  const tasks = allTasks(cur).filter((t) => taskState(t.id)?.bookmarked);
  const topics = store.list<any>('topic').filter(([, s]) => s.bookmarked).map(([id]) => cur.topic.get(id)).filter(Boolean);
  const libs = store.list<any>('lib').filter(([, s]) => s.bookmarked).map(([id]) => cur.lib.get(id)).filter(Boolean) as LibraryEntry[];
  return <div>
    <div class="page-head"><div><h1>Bookmarks</h1></div></div>
    <div class="grid cols-3">
      <section class="panel"><header><h2>Tasks</h2><span class="small muted">{tasks.length}</span></header><div class="body">{tasks.length ? tasks.map((t) => <TaskRow task={t} showTrack showUnit />) : <Empty>Bookmark a task from its panel.</Empty>}</div></section>
      <section class="panel"><header><h2>Study pages</h2><span class="small muted">{topics.length}</span></header><div class="body flush">{topics.length ? <table class="t"><tbody>{topics.map((tp) => <tr class="click" onClick={() => go(`/topic/${tp!.id}`)}><td><TrackChip id={tp!.trackId} /></td><td>{tp!.title}</td></tr>)}</tbody></table> : <Empty>None yet.</Empty>}</div></section>
      <section class="panel"><header><h2>Library</h2><span class="small muted">{libs.length}</span></header><div class="body flush">{libs.length ? <table class="t"><tbody>{libs.map((l) => <tr class="click" onClick={() => go(`/library/${l.id}`)}><td><TrackChip id={l.trackId} /></td><td>{l.title}</td></tr>)}</tbody></table> : <Empty>None yet.</Empty>}</div></section>
    </div>
  </div>;
}

// ====================================================================== Notes
export function Notes() {
  const cur = useData()!;
  const [q, setQ] = useState(''); const [track, setTrack] = useState('');
  const [draft, setDraft] = useState(''); const [title, setTitle] = useState('');
  const list = notes().filter(([, n]) => (!track || n.trackId === track) && (!q || (n.md + ' ' + (n.title || '')).toLowerCase().includes(q.toLowerCase())));
  const targetLabel = (n: NoteState) => {
    const t = n.target; if (!t) return null;
    const href = t.type === 'task' ? `#/notes?task=${t.id}` : t.type === 'library' ? `#/library/${t.id}` : `#/${t.type}/${t.id}`;
    const label = t.type === 'task' ? cur.task.get(t.id)?.title : t.type === 'topic' ? cur.topic.get(t.id)?.title : t.type === 'unit' ? cur.unit.get(t.id)?.label : t.type === 'library' ? cur.lib.get(t.id)?.title : t.id;
    return <a href={href} class="small">{label || t.id}</a>;
  };
  return <div>
    <div class="page-head"><div><h1>Notes</h1><p>All your notes, including those attached to tasks, study pages and documents. Markdown, with math in \( \) or $$ $$.</p></div></div>
    <section class="panel" style={{ marginBottom: 14 }}><div class="body stack-s">
      <div class="row"><input type="text" placeholder="Title (optional)" value={title} onInput={(e) => setTitle((e.target as HTMLInputElement).value)} class="grow" />
        <select value={track} onChange={(e) => setTrack((e.target as HTMLSelectElement).value)} aria-label="Track"><option value="">No track / all</option>{cur.tracks.map((t) => <option value={t.id}>{t.name}</option>)}</select></div>
      <textarea placeholder="New note" value={draft} onInput={(e) => setDraft((e.target as HTMLTextAreaElement).value)} />
      <div><button class="btn primary sm" disabled={!draft.trim()} onClick={() => { addNote({ md: draft, title: title || undefined, trackId: track || undefined }); setDraft(''); setTitle(''); }}>Save note</button></div>
    </div></section>
    <div class="filters"><input type="search" placeholder="Search notes" value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)} /><span class="small muted">{plural(list.length, 'note')}</span></div>
    <div class="stack">{list.map(([id, n]) => <div><div class="row tiny" style={{ marginBottom: 4 }}>{n.trackId && <TrackChip id={n.trackId} />}{targetLabel(n)}</div><NoteItem id={id} n={n} /></div>)}</div>
    {!list.length && <Empty>No notes yet.</Empty>}
  </div>;
}

// ====================================================================== Search
export function Search() {
  const cur = useData()!;
  const r = parseHash();
  const q = (r.q.get('q') || '').trim();
  const terms = q.toLowerCase().split(/\s+/).filter(Boolean);
  const [libHits, setLibHits] = useState<{ id: string; snip: string }[] | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => setLibHits(null), [q]);
  const m = (s: string) => terms.length > 0 && terms.every((t) => s.includes(t));
  const tasks = terms.length ? allTasks(cur).filter((t) => m((t.title + ' ' + (t.detail || '') + ' ' + (t.tags || []).join(' ')).toLowerCase())).slice(0, 80) : [];
  const topics = terms.length ? cur.pack.topics.filter((t) => m((t.title + ' ' + t.sections.map((s) => s.md).join(' ') + ' ' + t.objectives.join(' ')).toLowerCase())).slice(0, 60) : [];
  const visible = visibleLibrary(cur);
  const libs = terms.length ? visible.filter((l) => m((l.title + ' ' + l.path).toLowerCase())).slice(0, 60) : [];
  const ns = terms.length ? notes().filter(([, n]) => m((n.md + ' ' + (n.title || '')).toLowerCase())).slice(0, 40) : [];
  const deep = async () => {
    setBusy(true);
    const hits: { id: string; snip: string }[] = [];
    for (const l of visible) {             // locked model loops and solutions are never searched
      const t = await libraryText(l.id); if (!t) continue;
      const low = t.toLowerCase(); if (!terms.every((x) => low.includes(x))) continue;
      const i = low.indexOf(terms[0]); hits.push({ id: l.id, snip: t.slice(Math.max(0, i - 80), i + 160).replace(/\s+/g, ' ') });
      if (hits.length >= 100) break;
    }
    setLibHits(hits); setBusy(false);
  };
  return <div>
    <div class="page-head"><div><h1>Search</h1><p>{q ? <>Results for <strong>{q}</strong></> : 'Type in the search box at the top.'}</p></div>
      {q && <button class="btn" disabled={busy} onClick={deep}>{busy ? 'Searching documents…' : 'Search inside library documents'}</button>}</div>
    {q && <div class="grid cols-2">
      <section class="panel"><header><h2>Tasks</h2><span class="small muted">{tasks.length}</span></header><div class="body">{tasks.map((t) => <TaskRow task={t} showTrack showUnit />)}{!tasks.length && <Empty>None</Empty>}</div></section>
      <div class="stack">
        <section class="panel"><header><h2>Study pages</h2><span class="small muted">{topics.length}</span></header><div class="body flush"><table class="t"><tbody>{topics.map((t) => <tr class="click" onClick={() => go(`/topic/${t.id}`)}><td><TrackChip id={t.trackId} /></td><td>{cur.unit.get(t.unitId)?.label}: {t.title}</td></tr>)}</tbody></table>{!topics.length && <Empty>None</Empty>}</div></section>
        <section class="panel"><header><h2>Library titles</h2><span class="small muted">{libs.length}</span></header><div class="body flush"><table class="t"><tbody>{libs.map((l) => <tr class="click" onClick={() => go(`/library/${l.id}`)}><td><TrackChip id={l.trackId} /></td><td>{l.title}</td></tr>)}</tbody></table>{!libs.length && <Empty>None</Empty>}</div></section>
        {libHits && <section class="panel"><header><h2>Inside documents</h2><span class="small muted">{libHits.length}</span></header><div class="body flush"><table class="t"><tbody>{libHits.map((h) => <tr class="click" onClick={() => go(`/library/${h.id}`)}><td><strong>{cur.lib.get(h.id)?.title}</strong><div class="small muted">…{h.snip}…</div></td></tr>)}</tbody></table>{!libHits.length && <Empty>No document contains every term.</Empty>}</div></section>}
        <section class="panel"><header><h2>Notes</h2><span class="small muted">{ns.length}</span></header><div class="body">{ns.map(([id, n]) => <NoteItem id={id} n={n} />)}{!ns.length && <Empty>None</Empty>}</div></section>
      </div>
    </div>}
  </div>;
}

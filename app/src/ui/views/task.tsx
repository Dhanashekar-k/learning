import { useState } from 'preact/hooks';
import { app } from '../../core/app';
import { store, rid, localDate } from '../../core/store';
import { pDsa } from '../../core/ask';
import { AskButton, DoubtsBox, TaskAsk, TutorButton } from '../ask';
import { TimerButton } from '../timer';
import {
  addNote, k, logTime, notesFor, patchTask, setStatus, statusOf, taskState, toggleSub, toggleTaskFlag, allTasks,
} from '../../core/progress';
import { attemptIndex, HINTS, modelDocs, outcome, outLabel, OUT, reviewOf, STEPS, txAttempt, txHint } from '../../core/dsa';
import { STATUSES, STATUS_LABEL, type AttemptState, type Status, type Task } from '../../core/types';
import { Bar, copyText, go, Icon, Markdown, Modal, openTask, Origin, StatusChip, toast, TrackChip, withQuery, useData } from '../lib';

export function StatusSelect({ task }: { task: Task }) {
  const s = statusOf(task.id);
  return <select class="status-select" aria-label="Status" value={s} onChange={(e) => setStatus(task, (e.target as HTMLSelectElement).value as Status)} onClick={(e) => e.stopPropagation()}>
    {STATUSES.map((x) => <option value={x}>{STATUS_LABEL[x]}</option>)}
  </select>;
}

export function TaskRow({ task, showTrack, showUnit }: { task: Task; showTrack?: boolean; showUnit?: boolean }) {
  const st = taskState(task.id);
  const cur = app.cur!;
  const u = cur.unit.get(task.unitId);
  return <div class="trow">
    <StatusSelect task={task} />
    <div class="grow">
      <div class="title" onClick={() => openTask(task.id)} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && openTask(task.id)}>
        {task.title}
      </div>
      <div class="row small muted" style={{ marginTop: 2 }}>
        {showTrack && <TrackChip id={task.trackId} />}
        {showUnit && u && <span>{u.label}</span>}
        <span>{task.minutes} min</span>
        {task.difficulty && <span class={`chip diff-${task.difficulty}`}>{task.difficulty}</span>}
        {!task.required && <span class="chip">Optional</span>}
        {st?.priority && <span class="chip">{st.priority}</span>}
        {st?.bookmarked && <span class="chip">★</span>}
        {task.meta?.pending && <span class="chip">Needed your country: covered in Week 3</span>}
      </div>
    </div>
  </div>;
}

/** The task panel, opened from anywhere with ?task=<id>. */
export function TaskDrawer({ id }: { id: string }) {
  const cur = useData()!;
  const [mins, setMins] = useState('');
  const [tag, setTag] = useState('');
  const [nt, setNt] = useState('');
  const [showAns, setShowAns] = useState(false);
  const [ask, setAsk] = useState(false);
  const task = cur.task.get(id) || allTasks(cur).find((t) => t.id === id);
  const close = () => withQuery('task', null);
  if (!task) return <div class="drawer-wrap" onClick={close}><div class="drawer"><p>Task not found.</p></div></div>;
  const st = taskState(task.id);
  const s = statusOf(task.id);
  const tr = cur.track.get(task.trackId); const u = cur.unit.get(task.unitId); const tp = cur.topic.get(task.topicId);
  const isProblem = task.type === 'problem' || task.trackId === 'dsa' && task.type !== 'lesson';
  return <div class="drawer-wrap" onClick={(e) => e.target === e.currentTarget && close()} onKeyDown={(e) => e.key === 'Escape' && close()}>
    <div class="drawer stack" role="dialog" aria-modal="true" aria-label={task.title}>
      <div class="row" style={{ justifyContent: 'space-between' }}>
        <div class="crumbs" style={{ margin: 0 }}>
          {tr && <a href={`#/track/${tr.id}`}>{tr.name}</a>}{u && <>›<a href={`#/unit/${u.id}`}>{u.label}</a></>}
          {tp && <>›<a href={`#/topic/${tp.id}`}>Study page</a></>}
        </div>
        <button class="iconbtn" onClick={close} aria-label="Close"><Icon n="close" /></button>
      </div>
      <h1 style={{ fontSize: 19 }}>{task.title}</h1>
      <div class="row small">
        <TrackChip id={task.trackId} /><span class="chip">{task.type}</span><span class="muted">{task.group}</span>
        <span class="muted">{task.minutes} min{task.meta?.limit ? ' time limit' : ''}</span>
        {task.difficulty && <span class={`chip diff-${task.difficulty}`}>{task.difficulty}</span>}
        {!task.required && <span class="chip">Optional</span>}<Origin o={task.origin} />
      </div>
      <div class="status-bar" role="group" aria-label="Status">
        {STATUSES.map((x) => <button class={(s === x ? 'on ' : '') + x} aria-pressed={s === x} onClick={() => setStatus(task, x)}>{STATUS_LABEL[x]}</button>)}
      </div>
      <div class="row">
        <TimerButton taskId={task.id} trackId={task.trackId} label={task.title} limitMin={task.meta?.limit} />
        <TutorButton id={task.id} small primary />
        {!isProblem && <button class="btn sm quiet" onClick={() => setAsk(true)} title="Copies a self-contained prompt for a new chat in Claude">Prompt for a new chat</button>}
      </div>
      <div class="row">
        <button class={'btn sm' + (st?.bookmarked ? ' primary' : '')} onClick={() => toggleTaskFlag(task.id, 'bookmarked')}><Icon n="star" s={14} />{st?.bookmarked ? 'Bookmarked' : 'Bookmark'}</button>
        <label class="row small">Priority
          <select value={st?.priority || ''} onChange={(e) => patchTask(task.id, { priority: ((e.target as HTMLSelectElement).value || undefined) as any })}>
            <option value="">None</option><option>High</option><option>Medium</option><option>Low</option>
          </select></label>
        <label class="row small">Effort
          <select value={String(st?.effort || '')} onChange={(e) => patchTask(task.id, { effort: +(e.target as HTMLSelectElement).value || undefined })}>
            <option value="">–</option>{[1, 2, 3, 4, 5].map((n) => <option value={n}>{n}</option>)}
          </select></label>
        {(s === 'revision') && <label class="row small">Review on <input type="date" value={st?.reviewOn || ''} onChange={(e) => patchTask(task.id, { reviewOn: (e.target as HTMLInputElement).value || undefined })} /></label>}
      </div>
      <div class="row small">
        {(st?.tags || []).map((t) => <span class="chip">{t} <button class="iconbtn" style={{ minWidth: 0, minHeight: 0, padding: 0 }} aria-label={`Remove tag ${t}`} onClick={() => patchTask(task.id, { tags: (st?.tags || []).filter((x) => x !== t) })}>×</button></span>)}
        {(task.tags || []).map((t) => <span class="chip outline">{t}</span>)}
        <form class="row" onSubmit={(e) => { e.preventDefault(); if (tag.trim()) { patchTask(task.id, { tags: [...new Set([...(st?.tags || []), tag.trim()])] }); setTag(''); } }}>
          <input type="text" placeholder="Add tag" value={tag} onInput={(e) => setTag((e.target as HTMLInputElement).value)} style={{ width: 110, minHeight: 26, padding: '2px 6px' }} />
        </form>
      </div>

      {task.meta?.pending && <div class="note-box info small">This item waited for your country. The finance track now covers US accounts, taxes and credit in <a href={`#/topic/${task.meta.coveredBy}`}>{cur.unit.get(cur.topic.get(task.meta.coveredBy)?.unitId || '')?.label || 'a later week'}: {cur.topic.get(task.meta.coveredBy)?.title}</a>.</div>}
      {task.detail && <Markdown md={task.detail} compact />}
      {(task.url || task.links?.length || task.meta?.writeup || (task.meta?.wrapper && tp)) && <div class="stack-s">
        {task.url && <div><a href={task.url} target="_blank" rel="noopener noreferrer"><Icon n="link" s={14} /> {task.source || new URL(task.url).hostname}</a></div>}
        {task.links?.map((l) => <div><a href={l.url} target="_blank" rel="noopener noreferrer"><Icon n="link" s={14} /> {l.label}</a></div>)}
        {task.meta?.wrapper && tp && <div><a href={`#/topic/${tp.id}`} data-testid="lesson-card-link">Open the lesson card ({u?.label} study page)</a></div>}
        {task.meta?.writeup && <div><a href={`#/library/${task.meta.writeup}`} data-testid="writeup-link">{task.type === 'lesson' ? `Open the lesson: ${cur.lib.get(task.meta.writeup)?.title || 'library'}` : 'Your worked write-up of this problem (library)'}</a></div>}
      </div>}
      {!!task.steps?.length && <section><h4>Steps</h4><ul class="checks">{task.steps.map((x, i) => {
        const on = !!st?.steps?.[i]; return <li class={on ? 'on' : ''}><input type="checkbox" id={`st-${i}`} checked={on} onChange={() => toggleSub(task.id, 'steps', String(i))} /><label for={`st-${i}`}><Markdown md={x} compact /></label></li>;
      })}</ul></section>}
      {!!task.subtasks?.length && <section><h4>Subtasks</h4><ul class="checks">{task.subtasks.map((x) => {
        const on = !!st?.subtasks?.[x.id]; return <li class={on ? 'on' : ''}><input type="checkbox" id={x.id} checked={on} onChange={() => toggleSub(task.id, 'subtasks', x.id)} /><label for={x.id}>{x.title}</label></li>;
      })}</ul></section>}
      {task.check && <div class="note-box"><strong>Done when: </strong><Markdown md={task.check} compact /></div>}
      {task.answer && <section class="stack-s">
        <h4>{task.type === 'drill' ? 'Your answer' : 'Answer'}</h4>
        {task.type === 'drill' && <AnswerBox id={task.id} trackId={task.trackId} />}
        <details class="fold" open={showAns} onToggle={(e) => setShowAns((e.target as HTMLDetailsElement).open)}><summary>Model answer</summary><Markdown md={task.answer} compact /></details>
      </section>}
      {isProblem && task.type === 'problem' && <Attempts task={task} />}

      <section class="stack-s">
        <h4>Time</h4>
        <form class="row" onSubmit={(e) => { e.preventDefault(); const m = Math.round(+mins); if (m > 0) { logTime({ targetId: task.id, trackId: task.trackId, minutes: m, date: localDate() }); setMins(''); toast(`Logged ${m} min`); } }}>
          <input type="number" min="1" max="600" placeholder="Minutes" value={mins} onInput={(e) => setMins((e.target as HTMLInputElement).value)} style={{ width: 110 }} />
          <button class="btn sm">Log time</button>
          <span class="small muted">Or use the timer above. Logged here: {store.list<any>('time').filter(([, t]) => t.targetId === task.id).reduce((a, [, t]) => a + t.minutes, 0)} min</span>
        </form>
      </section>
      <section class="stack-s">
        <h4>Notes</h4>
        {notesFor(task.id).map(([nid, n]) => <NoteItem id={nid} n={n} />)}
        <textarea placeholder="Add a note to this task (Markdown)" value={nt} onInput={(e) => setNt((e.target as HTMLTextAreaElement).value)} />
        <button class="btn sm" disabled={!nt.trim()} onClick={() => { addNote({ md: nt, trackId: task.trackId, target: { type: 'task', id: task.id } }); setNt(''); }}>Save note</button>
      </section>
      <DoubtsBox target={{ type: 'task', id: task.id }} trackId={task.trackId} title="Questions about this task" />
      {st?.completedAt && <p class="tiny muted">Completed {new Date(st.completedAt).toLocaleString()}</p>}
      {ask && <TaskAsk task={task} onClose={() => setAsk(false)} />}
    </div>
  </div>;
}

export function NoteItem({ id, n }: { id: string; n: any }) {
  const [edit, setEdit] = useState(false);
  const [txt, setTxt] = useState(n.md);
  return <div class="panel"><div class="body stack-s">
    {n.title && <strong>{n.title}</strong>}
    {edit ? <><textarea value={txt} onInput={(e) => setTxt((e.target as HTMLTextAreaElement).value)} />
      <div class="row"><button class="btn sm primary" onClick={() => { store.put(k.note(id), { md: txt }); setEdit(false); }}>Save</button><button class="btn sm quiet" onClick={() => setEdit(false)}>Cancel</button></div></>
      : <Markdown md={n.md} compact />}
    <div class="row tiny muted"><span>{new Date(n.createdAt).toLocaleString()}</span>
      {!edit && <button class="btn sm quiet" onClick={() => { setTxt(n.md); setEdit(true); }}>Edit</button>}
      <button class="btn sm quiet" onClick={() => { if (confirm('Delete this note?')) store.remove(k.note(id)); }}>Delete</button></div>
  </div></div>;
}

export function AnswerBox({ id, trackId, rows = 4 }: { id: string; trackId?: string; rows?: number }) {
  const a = store.get<any>(k.answer(id));
  const [txt, setTxt] = useState<string | null>(null);
  const v = txt ?? a?.text ?? '';
  const save = (val: string) => { if (val !== (a?.text || '')) { store.put(k.answer(id), { text: val }); if (!a?.text && val) store.log('answer', id, trackId); } };
  return <div class="stack-s">
    <textarea rows={rows} value={v} placeholder="Write your answer before opening the model answer" onInput={(e) => setTxt((e.target as HTMLTextAreaElement).value)} onBlur={(e) => { save((e.target as HTMLTextAreaElement).value); setTxt(null); }} />
    <div class="row small"><span class="muted">How did it go?</span>
      <div class="seg" role="group" aria-label="Self-mark">
        {([[0, 'Missed it'], [1, 'Partly'], [2, 'Got it']] as const).map(([n, l]) => <button class={a?.selfScore === n ? 'on' : ''} onClick={() => store.put(k.answer(id), { selfScore: a?.selfScore === n ? undefined : n })}>{l}</button>)}
      </div>
      <span class="tiny muted">You mark it yourself; the app never grades answers.</span>
    </div>
  </div>;
}

// ------------------------------------------------------------------ DSA attempts (the original tracker's logging form)
function Attempts({ task }: { task: Task }) {
  const cur = app.cur!;
  const ix = attemptIndex();
  const at = ix.get(task.id) || [];
  const rv = reviewOf(ix, task.id);
  const [form, setForm] = useState<null | { edit?: AttemptState }>(null);
  const [hint, setHint] = useState(false);
  return <section class="stack-s">
    <div class="row" style={{ justifyContent: 'space-between' }}><h4>Attempts</h4>
      <div class="row"><button class="btn sm" onClick={() => setHint(true)}><Icon n="spark" s={13} />Ask for a hint…</button><button class="btn sm primary" onClick={() => setForm({})}>{at.length ? 'Log re-solve' : 'Log attempt'}</button></div></div>
    {rv && !rv.done && <div class="small muted">Suggested re-solve: {rv.due} ({rv.why}; {rv.streak} of {rv.need} clean re-solves). A suggestion only.</div>}
    {rv?.done && <div class="small muted">Cleared by clean re-solves.</div>}
    {!at.length && <div class="small muted">No attempts logged.</div>}
    <ModelDocs task={task} />
    {at.map((a) => <div class="row small"><span class={`chip`}>{outLabel(a)}</span><span>{new Date(a.t).toLocaleDateString()}, {a.minutes} min</span>
      <button class="btn sm quiet" onClick={() => setForm({ edit: a })}>Open</button><AskButton small quiet label="Ask Claude to review" prompt={() => pDsa(cur, task.unitId, txAttempt(cur, a))} /></div>)}
    {form && <AttemptForm task={task} prior={at} edit={form.edit} onClose={() => setForm(null)} />}
    {hint && <HintForm task={task} onClose={() => setHint(false)} />}
  </section>;
}

/** The model 7-step loop and the solutions, two separate documents, locked until an attempt is logged. */
function ModelDocs({ task }: { task: Task }) {
  const { loop, sol, open } = modelDocs(app.cur!, task);
  if (!loop && !sol) return null;
  const why = open ? undefined : 'Log an attempt first';
  return <div class="row small" data-testid="model-docs">
    {loop && <button class="btn sm" data-testid="open-model-loop" disabled={!open} title={why || 'The reasoning to compare with yours, step by step'} onClick={() => go(`/library/${loop.id}`)}>Model 7-step loop</button>}
    {sol && <button class="btn sm" data-testid="open-solutions" disabled={!open} title={why || 'Brute force and every optimised approach, with code'} onClick={() => go(`/library/${sol.id}`)}>Solutions</button>}
    {!open && <span class="muted" data-testid="model-docs-locked">Log an attempt first</span>}
  </div>;
}

function HintForm({ task, onClose }: { task: Task; onClose: () => void }) {
  const [lvl, setLvl] = useState('1'); const [tried, setTried] = useState('');
  return <Modal title={`Ask for a hint: ${task.title}`} onClose={onClose} footer={<><button class="btn" onClick={onClose}>Cancel</button><AskButton label="Ask Claude for this hint" prompt={() => pDsa(app.cur!, task.unitId, txHint(app.cur!, task, lvl, tried))} /></>}>
    <div class="stack">
      <p class="small muted">Walk the stuck ladder first: constraints, a smaller version, a slow hand-solved example, what the brute force wastes, sorting or precomputing, the last decision. The prompt carries the day's lesson card and the coaching rules, so a new chat has everything it needs.</p>
      <div class="seg">{[['1', 'Level 1: a nudge'], ['2', 'Level 2: the bottleneck'], ['3', 'Level 3: the key idea'], ['4', 'Level 4: pseudocode']].map(([v, l]) => <button class={lvl === v ? 'on' : ''} onClick={() => setLvl(v)}>{l}</button>)}</div>
      <label class="field"><span>What you have tried, and the step you are stuck at</span><textarea value={tried} onInput={(e) => setTried((e.target as HTMLTextAreaElement).value)} /></label>
    </div>
  </Modal>;
}

function AttemptForm({ task, prior, edit, onClose }: { task: Task; prior: AttemptState[]; edit?: AttemptState; onClose: () => void }) {
  const isReview = edit ? edit.review : prior.length > 0;
  const [v, setV] = useState<any>(edit ? { ...edit } : { prior: null, hint: null, result: null, explain: null, minutes: '', tags: [], approach: '', why: '', code: '', feedback: '' });
  const [err, setErr] = useState('');
  const set = (p: any) => setV({ ...v, ...p });
  const R = (name: string, opts: [any, string][]) => <div class="seg" role="radiogroup" aria-label={name}>{opts.map(([val, l]) => <button type="button" role="radio" aria-checked={v[name] === val} class={v[name] === val ? 'on' : ''} onClick={() => set({ [name]: val })}>{l}</button>)}</div>;
  const preview = v.result && v.hint !== null && (isReview || v.prior) ? outcome({ ...v, prior: isReview ? 'known' : v.prior } as any) : null;
  const save = () => {
    if (!isReview && !v.prior) return setErr('Say whether you had seen this problem before.');
    if (v.hint === null) return setErr('Say what help you used.');
    if (!v.result) return setErr('Say how it ended.');
    if (!(+v.minutes >= 1)) return setErr('Enter the minutes you spent.');
    if (v.explain === null) return setErr('Say whether you could explain why it works.');
    const id = edit ? (store.list<AttemptState>('attempt').find(([, a]) => a === edit)?.[0] || rid('a')) : rid('a');
    const rec = { taskId: task.id, t: edit?.t || Date.now(), review: isReview, prior: isReview ? 'known' : v.prior, hint: +v.hint, result: v.result, explain: !!v.explain,
      minutes: Math.round(+v.minutes), tags: v.tags, approach: v.approach, why: v.why, code: v.code, feedback: v.feedback };
    store.set(k.attempt(id), rec);
    if (!edit) store.log('attempt', task.id, task.trackId, rec.result);
    toast('Attempt saved'); onClose();
  };
  return <Modal title={(edit ? 'Edit attempt: ' : isReview ? 'Log re-solve: ' : 'Log attempt: ') + task.title} onClose={onClose}
    footer={<>{err && <span class="small" style={{ color: 'var(--bad)', marginRight: 'auto' }}>{err}</span>}
      {edit && <button class="btn danger" onClick={() => { const id = store.list<AttemptState>('attempt').find(([, a]) => a === edit)?.[0]; if (id && confirm('Delete this attempt?')) { store.remove(k.attempt(id)); onClose(); } }}>Delete</button>}
      <button class="btn" onClick={onClose}>Cancel</button><button class="btn primary" onClick={save}>Save attempt</button></>}>
    <div class="stack">
      {isReview ? <p class="note-box small">This is a re-solve. Start from a blank editor and write the invariant before any code.</p>
        : <div><div class="small" style={{ fontWeight: 600, marginBottom: 4 }}>Before you started</div>{R('prior', [['new', 'Never seen it'], ['seen', 'Seen it, did not remember'], ['known', 'Remembered the solution']])}</div>}
      <div><div class="small" style={{ fontWeight: 600, marginBottom: 4 }}>Help used</div>{R('hint', HINTS.map(([a, b]) => [+a, b]))}</div>
      <div class="row" style={{ alignItems: 'flex-start' }}>
        <div><div class="small" style={{ fontWeight: 600, marginBottom: 4 }}>How it ended</div>{R('result', [['ac', 'Accepted'], ['partial', 'Partly passing'], ['fail', 'Not solved']])}</div>
        <label class="field"><span>Minutes (limit {task.meta?.limit || task.minutes})</span><input type="number" min="1" max="600" value={v.minutes} onInput={(e) => set({ minutes: (e.target as HTMLInputElement).value })} style={{ width: 100 }} /></label>
      </div>
      <div><div class="small" style={{ fontWeight: 600, marginBottom: 4 }}>Could you explain why it works, without looking?</div>{R('explain', [[true, 'Yes'], [false, 'No']])}</div>
      {preview && <div class="note-box small"><strong>Logged as: </strong>{isReview && v.result === 'ac' && +v.hint === 0 && v.explain ? 'Clean re-solve' : OUT[preview][0]}</div>}
      <div><div class="small" style={{ fontWeight: 600, marginBottom: 4 }}>Where it broke (the first step that failed)</div>
        <div class="row">{STEPS.map(([id, l]) => <label class="row small" style={{ gap: 4 }}><input type="checkbox" checked={v.tags.includes(id)} onChange={() => set({ tags: v.tags.includes(id) ? v.tags.filter((x: string) => x !== id) : [...v.tags, id] })} />{l}</label>)}</div></div>
      <label class="field"><span>Your approach, in two sentences</span><textarea value={v.approach} onInput={(e) => set({ approach: (e.target as HTMLTextAreaElement).value })} /></label>
      <label class="field"><span>Why it works: the redundancy you removed and the invariant</span><textarea value={v.why} onInput={(e) => set({ why: (e.target as HTMLTextAreaElement).value })} /></label>
      <label class="field"><span>Your code</span><textarea class="code" spellcheck={false} value={v.code} onInput={(e) => set({ code: (e.target as HTMLTextAreaElement).value })} /></label>
      <label class="field"><span>Claude's feedback (paste the COACH FEEDBACK block after asking for a review)</span><textarea value={v.feedback} onInput={(e) => set({ feedback: (e.target as HTMLTextAreaElement).value })} /></label>
      <div><button type="button" class="btn sm" onClick={async () => { try { set({ feedback: await navigator.clipboard.readText() }); } catch { toast('Paste with ⌘V instead'); } }}>Paste from clipboard</button></div>
    </div>
  </Modal>;
}

export function ProgressLine({ done, total, pct, color }: { done: number; total: number; pct: number; color?: string }) {
  return <div class="row small" style={{ gap: 8 }}><div class="grow"><Bar pct={pct} color={color} /></div><span class="muted nowrap">{done}/{total}</span></div>;
}
export { StatusChip };

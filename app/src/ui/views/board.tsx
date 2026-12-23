import { useEffect, useRef, useState } from 'preact/hooks';
import { app } from '../../core/app';
import { store } from '../../core/store';
import { addCustomTask, allTasks, setStatus, statusOf, taskState } from '../../core/progress';
import { STATUSES, STATUS_LABEL, type Status, type Task } from '../../core/types';
import { Icon, Modal, openTask, parseHash, TrackChip, useData, withQuery, plural, tc } from '../lib';

const PAGE = 40;

/** Filters live in the URL so a filtered board can be bookmarked and the back button works. */
function useFilters() {
  const r = parseHash();
  const f = {
    track: r.q.get('track') || '', module: r.q.get('module') || '', type: r.q.get('type') || '', diff: r.q.get('diff') || '',
    prio: r.q.get('prio') || '', tag: r.q.get('tag') || '', req: r.q.get('req') || '', q: r.q.get('q') || '', unit: r.q.get('unit') || '',
  };
  return f;
}

export function Board() {
  const cur = useData()!;
  const f = useFilters();
  const [more, setMore] = useState<Record<string, number>>({});
  const [newOpen, setNewOpen] = useState(false);
  const [text, setText] = useState(f.q);
  useEffect(() => setText(f.q), [f.q]);
  const tasks = allTasks(cur);
  const types = [...new Set(tasks.map((t) => t.type))].sort();
  const tags = [...new Set([...tasks.flatMap((t) => t.tags || []), ...store.list<any>('task').flatMap(([, s]) => s.tags || [])])].sort();
  const mods = f.track ? cur.modulesOf.get(f.track) || [] : [];
  const terms = f.q.toLowerCase().split(/\s+/).filter(Boolean);
  const filtered = tasks.filter((t) => {
    if (f.track && t.trackId !== f.track) return false;
    if (f.module && cur.unit.get(t.unitId)?.moduleId !== f.module) return false;
    if (f.unit && t.unitId !== f.unit) return false;
    if (f.type && t.type !== f.type) return false;
    if (f.diff && t.difficulty !== f.diff) return false;
    const st = taskState(t.id);
    if (f.prio && (st?.priority || '') !== f.prio) return false;
    if (f.tag && !(t.tags || []).includes(f.tag) && !(st?.tags || []).includes(f.tag)) return false;
    if (f.req === 'req' && !t.required) return false;
    if (f.req === 'opt' && t.required) return false;
    if (f.req === 'mine' && !t.meta?.custom) return false;
    if (f.req === 'bm' && !st?.bookmarked) return false;
    if (terms.length) { const hay = (t.title + ' ' + (cur.unit.get(t.unitId)?.label || '') + ' ' + (t.tags || []).join(' ') + ' ' + (st?.tags || []).join(' ')).toLowerCase(); if (!terms.every((x) => hay.includes(x))) return false; }
    return true;
  });
  const cols: Record<Status, Task[]> = { backlog: [], todo: [], inprogress: [], revision: [], done: [] };
  for (const t of filtered) cols[statusOf(t.id)].push(t);
  const ord = (t: Task) => taskState(t.id)?.order ?? (cur.rank.get(t.id) ?? 1e7);
  for (const s of STATUSES) cols[s].sort((a, b) => ord(a) - ord(b));
  const sel = (key: string, label: string, opts: [string, string][]) => <select aria-label={label} value={(f as any)[key]} onChange={(e) => withQuery(key, (e.target as HTMLSelectElement).value || null)}>
    <option value="">{label}</option>{opts.map(([v, l]) => <option value={v}>{l}</option>)}</select>;

  const drag = useDrag(cols, ord);
  return <div>
    <div class="page-head"><div><h1>Board</h1><p>Every task from every track on one board. Drag cards between columns (long-press on touch), or open a card and set its status. Nothing moves unless you move it.</p></div>
      <button class="btn primary" onClick={() => setNewOpen(true)}><Icon n="plus" /> New task</button></div>
    <div class="filters">
      {sel('track', 'All tracks', cur.tracks.map((t) => [t.id, t.name]))}
      {f.track && sel('module', 'All modules', mods.map((m) => [m.id, m.title]))}
      {sel('type', 'Any type', types.map((t) => [t, t]))}
      {sel('diff', 'Any difficulty', [['Easy', 'Easy'], ['Medium', 'Medium'], ['Hard', 'Hard']])}
      {sel('prio', 'Any priority', [['High', 'High'], ['Medium', 'Medium'], ['Low', 'Low']])}
      {tags.length > 0 && sel('tag', 'Any tag', tags.map((t) => [t, t]))}
      {sel('req', 'Required and optional', [['req', 'Required only'], ['opt', 'Optional only'], ['bm', 'Bookmarked'], ['mine', 'My own tasks']])}
      <form onSubmit={(e) => { e.preventDefault(); withQuery('q', text.trim() || null); }} class="row"><input type="search" placeholder="Filter cards" value={text} onInput={(e) => setText((e.target as HTMLInputElement).value)} aria-label="Filter cards" /></form>
      {f.unit && <span class="chip">{cur.unit.get(f.unit)?.label} <button class="iconbtn" style={{ minHeight: 0, minWidth: 0, padding: 0 }} onClick={() => withQuery('unit', null)} aria-label="Clear unit filter">×</button></span>}
      <span class="small muted">{plural(filtered.length, 'card')}</span>
    </div>
    <div class="board" ref={drag.boardRef}>
      {STATUSES.map((s) => <section class="col" data-col={s} aria-label={STATUS_LABEL[s]}>
        <div class="col-h"><span>{STATUS_LABEL[s]}</span><span>{cols[s].length}</span></div>
        {cols[s].slice(0, more[s] || PAGE).map((t) => <Card t={t} onPointerDown={(e: PointerEvent) => drag.start(e, t)} />)}
        {cols[s].length > (more[s] || PAGE) && <button class="btn sm quiet" onClick={() => setMore({ ...more, [s]: (more[s] || PAGE) + PAGE * 2 })}>Show {Math.min(PAGE * 2, cols[s].length - (more[s] || PAGE))} more</button>}
        {!cols[s].length && <div class="tiny muted" style={{ padding: 8 }}>No cards</div>}
      </section>)}
    </div>
    {newOpen && <NewTask defaultTrack={f.track} onClose={() => setNewOpen(false)} />}
  </div>;
}

function Card({ t, onPointerDown }: { t: Task; onPointerDown: (e: PointerEvent) => void }) {
  const cur = app.cur!;
  const tr = cur.track.get(t.trackId); const u = cur.unit.get(t.unitId); const st = taskState(t.id);
  const [menu, setMenu] = useState(false);
  const s = statusOf(t.id);
  return <div class="card" data-id={t.id} style={{ '--c': tr && tc(tr) } as any} onPointerDown={onPointerDown as any}
    onClick={(e) => { if ((e.target as HTMLElement).closest('button,select')) return; if (!(window as any).__dragJustEnded) openTask(t.id); }}
    tabIndex={0} onKeyDown={(e) => { if (e.key === 'Enter') openTask(t.id); }} role="button" aria-label={t.title}>
    <div class="ct">{t.title}</div>
    <div class="row tiny muted" style={{ gap: 6 }}>
      <TrackChip id={t.trackId} />{u && <span>{u.label}</span>}<span>{t.minutes} min</span>
      {t.difficulty && <span class={`chip diff-${t.difficulty}`}>{t.difficulty}</span>}
      {st?.priority && <span class="chip">{st.priority}</span>}{st?.bookmarked && <span>★</span>}{!t.required && <span class="chip">opt</span>}
      <span class="grow" />
      <select class="status-select" aria-label="Move to" value={s} onChange={(e) => setStatus(t, (e.target as HTMLSelectElement).value as Status)} onClick={(e) => e.stopPropagation()} onPointerDown={(e) => e.stopPropagation()}>
        {STATUSES.map((x) => <option value={x}>{STATUS_LABEL[x]}</option>)}</select>
    </div>
  </div>;
}

/** Pointer-based drag and drop: works with mouse, pen and touch (long-press to pick up on touch). */
function useDrag(cols: Record<Status, Task[]>, ord: (t: Task) => number) {
  const boardRef = useRef<HTMLDivElement>(null);
  const st = useRef<any>(null);
  const colsRef = useRef(cols); colsRef.current = cols;
  const cleanup = () => {
    const s = st.current; if (!s) return;
    clearTimeout(s.timer); s.ghost?.remove(); s.ph?.remove(); s.el?.classList.remove('dragging');
    document.querySelectorAll('.col.drop').forEach((c) => c.classList.remove('drop'));
    removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', cancel);
    removeEventListener('touchmove', block as any); removeEventListener('keydown', esc);
    st.current = null;
  };
  const block = (e: TouchEvent) => { if (st.current?.active) e.preventDefault(); };
  const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') cancel(); };
  const cancel = () => cleanup();
  const begin = () => {
    const s = st.current; if (!s || s.active) return;
    s.active = true;
    const r = s.el.getBoundingClientRect();
    const g = s.el.cloneNode(true) as HTMLElement; g.classList.add('ghost'); g.style.width = r.width + 'px';
    document.body.appendChild(g); s.ghost = g; s.dx = s.x - r.left; s.dy = s.y - r.top;
    s.el.classList.add('dragging');
    s.ph = document.createElement('div'); s.ph.className = 'placeholder';
    place(s.x, s.y);
    navigator.vibrate?.(10);
  };
  const place = (x: number, y: number) => {
    const s = st.current; if (!s?.ghost) return;
    s.ghost.style.left = x - s.dx + 'px'; s.ghost.style.top = y - s.dy + 'px';
    const under = document.elementFromPoint(x, y) as HTMLElement | null;
    const col = under?.closest('[data-col]') as HTMLElement | null;
    document.querySelectorAll('.col.drop').forEach((c) => c !== col && c.classList.remove('drop'));
    if (!col) { s.target = null; s.ph.remove(); return; }
    col.classList.add('drop');
    const cards = Array.from(col.querySelectorAll('.card:not(.dragging)')) as HTMLElement[];
    let before: HTMLElement | null = null;
    for (const c of cards) { const rr = c.getBoundingClientRect(); if (y < rr.top + rr.height / 2) { before = c; break; } }
    if (before) col.insertBefore(s.ph, before); else { const last = cards[cards.length - 1]; if (last) last.after(s.ph); else col.querySelector('.col-h')!.after(s.ph); }
    s.target = { col: col.dataset.col as Status, before: before?.dataset.id || null, after: (before ? before.previousElementSibling?.previousElementSibling : cards[cards.length - 1]) as HTMLElement | null };
    // auto-scroll the board horizontally near its edges
    const b = boardRef.current; if (b) { const br = b.getBoundingClientRect(); if (x < br.left + 40) b.scrollLeft -= 12; else if (x > br.right - 40) b.scrollLeft += 12; }
  };
  const move = (e: PointerEvent) => {
    const s = st.current; if (!s) return;
    s.x = e.clientX; s.y = e.clientY;
    if (!s.active) {
      const d = Math.hypot(e.clientX - s.x0, e.clientY - s.y0);
      if (s.touch) { if (d > 10) cancel(); return; }   // touch: moving before the long-press means scrolling
      if (d > 6) begin(); else return;
    }
    e.preventDefault();
    place(e.clientX, e.clientY);
  };
  const up = () => {
    const s = st.current; if (!s) return;
    if (s.active && s.target) {
      const t: Task = s.task; const col: Status = s.target.col;
      const list = colsRef.current[col].filter((x) => x.id !== t.id);
      const beforeId = s.target.before;
      const idx = beforeId ? list.findIndex((x) => x.id === beforeId) : list.length;
      const prev = idx > 0 ? ord(list[idx - 1]) : null; const next = idx < list.length ? ord(list[idx]) : null;
      const order = prev === null && next === null ? 0 : prev === null ? next! - 1 : next === null ? prev + 1 : (prev + next) / 2;
      setStatus(t, col, order);
      (window as any).__dragJustEnded = true; setTimeout(() => ((window as any).__dragJustEnded = false), 50);
    }
    cleanup();
  };
  const start = (e: PointerEvent, task: Task) => {
    if (e.button !== 0 || (e.target as HTMLElement).closest('select,button,input')) return;
    cleanup();
    const el = (e.currentTarget as HTMLElement);
    st.current = { el, task, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, active: false, touch: e.pointerType === 'touch' };
    if (st.current.touch) st.current.timer = setTimeout(begin, 280);
    addEventListener('pointermove', move, { passive: false }); addEventListener('pointerup', up); addEventListener('pointercancel', cancel);
    addEventListener('touchmove', block as any, { passive: false }); addEventListener('keydown', esc);
  };
  return { boardRef, start };
}

function NewTask({ defaultTrack, onClose }: { defaultTrack: string; onClose: () => void }) {
  const cur = app.cur!;
  const [v, setV] = useState({ title: '', trackId: defaultTrack || cur.tracks[0].id, unitId: '', type: 'task', minutes: '30', detail: '', difficulty: '' });
  const units = cur.unitsOf.get(v.trackId) || [];
  const save = () => {
    if (!v.title.trim()) return;
    const id = addCustomTask({ title: v.title.trim(), trackId: v.trackId, unitId: v.unitId || undefined, topicId: v.unitId ? cur.unit.get(v.unitId)?.topicIds[0] : undefined, type: v.type, minutes: +v.minutes || 0, detail: v.detail || undefined, difficulty: v.difficulty || undefined });
    setStatus({ id, trackId: v.trackId }, 'todo');
    onClose();
  };
  return <Modal title="New task" onClose={onClose} footer={<><button class="btn" onClick={onClose}>Cancel</button><button class="btn primary" disabled={!v.title.trim()} onClick={save}>Create</button></>}>
    <div class="stack">
      <label class="field"><span>Title</span><input type="text" style={{ width: '100%' }} value={v.title} onInput={(e) => setV({ ...v, title: (e.target as HTMLInputElement).value })} /></label>
      <div class="row">
        <label class="field"><span>Track</span><select value={v.trackId} onChange={(e) => setV({ ...v, trackId: (e.target as HTMLSelectElement).value, unitId: '' })}>{cur.tracks.map((t) => <option value={t.id}>{t.name}</option>)}</select></label>
        <label class="field"><span>Unit (optional)</span><select value={v.unitId} onChange={(e) => setV({ ...v, unitId: (e.target as HTMLSelectElement).value })}><option value="">None</option>{units.map((u) => <option value={u.id}>{u.label}: {u.title}</option>)}</select></label>
      </div>
      <div class="row">
        <label class="field"><span>Type</span><select value={v.type} onChange={(e) => setV({ ...v, type: (e.target as HTMLSelectElement).value })}>{['task', 'read', 'problem', 'build', 'review', 'write'].map((x) => <option>{x}</option>)}</select></label>
        <label class="field"><span>Minutes</span><input type="number" min="0" value={v.minutes} onInput={(e) => setV({ ...v, minutes: (e.target as HTMLInputElement).value })} style={{ width: 90 }} /></label>
        <label class="field"><span>Difficulty</span><select value={v.difficulty} onChange={(e) => setV({ ...v, difficulty: (e.target as HTMLSelectElement).value })}><option value="">–</option><option>Easy</option><option>Medium</option><option>Hard</option></select></label>
      </div>
      <label class="field"><span>Details (Markdown)</span><textarea value={v.detail} onInput={(e) => setV({ ...v, detail: (e.target as HTMLTextAreaElement).value })} /></label>
      <p class="tiny muted">Your own tasks appear on the board and in search, and are counted separately from the curriculum's percentages.</p>
    </div>
  </Modal>;
}

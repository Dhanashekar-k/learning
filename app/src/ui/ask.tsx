import { useState } from 'preact/hooks';
import { app } from '../core/app';
import { store } from '../core/store';
import { askSettings, claudeUrl, pDoubt, pTask } from '../core/ask';
import { tutorLink } from '../core/tutor';
import { addDoubt, doubts, doubtsFor, k } from '../core/progress';
import type { DoubtState, Task } from '../core/types';
import { copyText, Empty, Icon, Markdown, Modal, toast, TrackChip, useData, plural } from './lib';

/** Open the Claude tutor at this lesson. Its chats run on your Claude plan and are saved with the lesson. */
export function TutorButton({ id, label = 'Chat with Claude', small, primary }: { id: string; label?: string; small?: boolean; primary?: boolean }) {
  return <a class={`btn${small ? ' sm' : ''}${primary ? ' primary' : ''}`} href={tutorLink(id)} target="_blank" rel="noopener"
    title="Opens your Claude tutor at this lesson, with its course material. Chats are saved there with the lesson."><Icon n="spark" s={small ? 13 : 15} />{label}</a>;
}

/** Copy the prompt, then open a new Claude chat (prefilled where the link allows). */
export async function askClaude(prompt: string) {
  const s = askSettings();
  await copyText(prompt);
  if (s.target !== 'copy') {
    const w = window.open(claudeUrl(prompt, s.target), '_blank', 'noopener');
    if (!w && s.target === 'web') location.href = claudeUrl(prompt, 'web');
  }
  toast(`Prompt copied${s.target === 'copy' ? '' : ' and Claude opened'}. Use ${s.model}.`);
}

export function AskButton({ prompt, label = 'Ask Claude', small, quiet }: { prompt: () => string; label?: string; small?: boolean; quiet?: boolean }) {
  const s = askSettings();
  return <span class="ask">
    <button class={`btn${small ? ' sm' : ''}${quiet ? ' quiet' : ''}`} title={`Copies a self-contained prompt and opens a new Claude chat. Choose ${s.model} in Claude's model menu.`} onClick={() => askClaude(prompt())}>
      <Icon n="spark" s={small ? 13 : 15} />{label}</button>
    <button class={`iconbtn${small ? ' sm' : ''}`} aria-label="Copy the prompt only" title="Copy the prompt only" onClick={() => copyText(prompt())}><Icon n="copy" s={14} /></button>
  </span>;
}

async function readClipboard(): Promise<string | null> {
  try { return await navigator.clipboard.readText(); } catch { toast('The browser did not allow reading the clipboard: paste with ⌘V instead'); return null; }
}

/** Save Claude's reply back into the app, as an answered question attached to the page or task you asked about. */
export function SaveReply({ target, trackId, asked, label = "Save Claude's reply" }: { target: NonNullable<DoubtState['target']>; trackId: string; asked: string; label?: string }) {
  const [open, setOpen] = useState(false);
  const [reply, setReply] = useState('');
  if (!open) return <button class="btn sm quiet" onClick={() => setOpen(true)}>{label}</button>;
  return <div class="stack-s" style={{ width: '100%' }}>
    <textarea rows={6} placeholder="Paste Claude's reply here (Markdown keeps code and maths)" value={reply} onInput={(e) => setReply((e.target as HTMLTextAreaElement).value)} />
    <div class="row">
      <button class="btn sm" onClick={async () => { const t = await readClipboard(); if (t !== null) setReply(t); }}>Paste from clipboard</button>
      <button class="btn sm primary" disabled={!reply.trim()} onClick={() => {
        const id = addDoubt({ text: asked.trim() || 'Asked Claude', trackId, target });
        store.put(k.doubt(id), { answer: reply, status: 'answered' }); setReply(''); setOpen(false); toast('Saved under Questions');
      }}>Save</button>
      <button class="btn sm quiet" onClick={() => setOpen(false)}>Cancel</button>
    </div>
  </div>;
}

/** Explain / hint / review for any task, with a box for your own work. */
export function TaskAsk({ task, onClose }: { task: Task; onClose: () => void }) {
  const [kind, setKind] = useState<'explain' | 'hint' | 'review'>(task.type === 'design' || task.type === 'code' || task.type === 'build' || task.type === 'lab' ? 'review' : 'explain');
  const [mine, setMine] = useState('');
  const cur = app.cur!;
  return <Modal title={`Ask Claude: ${task.title}`} onClose={onClose} footer={<><button class="btn" onClick={onClose}>Close</button>
    <AskButton prompt={() => pTask(cur, task, kind, mine)} /></>}>
    <div class="stack">
      <div class="seg" role="radiogroup" aria-label="What to ask">{([['explain', 'Explain it'], ['hint', 'Give me a hint'], ['review', 'Review my work']] as const).map(([v, l]) =>
        <button role="radio" aria-checked={kind === v} class={kind === v ? 'on' : ''} onClick={() => setKind(v)}>{l}</button>)}</div>
      <label class="field"><span>{kind === 'review' ? 'Paste your design, answer or code' : kind === 'hint' ? 'What you tried, and where you are stuck' : 'What you understand so far (optional)'}</span>
        <textarea rows={8} class={kind === 'review' ? 'code' : ''} value={mine} onInput={(e) => setMine((e.target as HTMLTextAreaElement).value)} /></label>
      <p class="small muted">The prompt includes this task and its study page, so a fresh chat has the context. In Claude, pick {askSettings().model}.</p>
      <SaveReply target={{ type: 'task', id: task.id }} trackId={task.trackId} label="Save Claude's reply to this task"
        asked={`${kind === 'explain' ? 'Explain' : kind === 'hint' ? 'Hint' : 'Review'}: ${task.title}${mine.trim() ? '\n\n' + mine.trim().slice(0, 1500) : ''}`} />
    </div>
  </Modal>;
}

// ------------------------------------------------------------------ questions and doubts
function DoubtItem({ id, q, showWhere }: { id: string; q: DoubtState; showWhere?: boolean }) {
  const cur = app.cur!;
  const [ans, setAns] = useState<string | null>(null);
  const put = (p: Partial<DoubtState>) => store.put(k.doubt(id), p);
  const where = q.target ? (q.target.type === 'topic' ? cur.topic.get(q.target.id)?.title : q.target.type === 'task' ? cur.task.get(q.target.id)?.title
    : q.target.type === 'unit' ? cur.unit.get(q.target.id)?.title : q.target.type === 'library' ? cur.lib.get(q.target.id)?.title : '') : '';
  const href = q.target ? (q.target.type === 'task' ? `#/doubts?task=${q.target.id}` : `#/${q.target.type}/${q.target.id}`) : '';
  return <div class="panel"><div class="body stack-s">
    <div class="row small">
      <span class={`chip ${q.status === 'open' ? 'st-todo' : q.status === 'answered' ? 'st-inprogress' : 'st-done'}`}>{q.status === 'open' ? 'Open' : q.status === 'answered' ? 'Answered' : 'Resolved'}</span>
      {showWhere && q.trackId && <TrackChip id={q.trackId} />}{showWhere && where && <a href={href} class="small">{where}</a>}
      <span class="muted tiny">{new Date(q.createdAt).toLocaleDateString()}</span>
    </div>
    <Markdown md={q.text} compact />
    {q.answer && ans === null && <details class="fold" open><summary>Answer</summary><Markdown md={q.answer} /></details>}
    {ans !== null && <><textarea rows={8} placeholder="Paste Claude's answer (Markdown keeps code and maths)" value={ans} onInput={(e) => setAns((e.target as HTMLTextAreaElement).value)} />
      <div class="row"><button class="btn sm" onClick={async () => { const t = await readClipboard(); if (t !== null) setAns(t); }}>Paste from clipboard</button>
        <button class="btn sm primary" onClick={() => { put({ answer: ans, status: ans.trim() ? (q.status === 'resolved' ? 'resolved' : 'answered') : 'open' }); setAns(null); }}>Save answer</button>
        <button class="btn sm quiet" onClick={() => setAns(null)}>Cancel</button></div></>}
    <div class="row">
      <AskButton small prompt={() => { put({ askedAt: Date.now() }); return pDoubt(cur, q); }} />
      {ans === null && <button class="btn sm" onClick={() => setAns(q.answer || '')}>{q.answer ? 'Edit answer' : 'Paste answer'}</button>}
      {q.status !== 'resolved' ? <button class="btn sm quiet" onClick={() => put({ status: 'resolved' })}>Mark resolved</button>
        : <button class="btn sm quiet" onClick={() => put({ status: q.answer ? 'answered' : 'open' })}>Reopen</button>}
      <button class="btn sm quiet" onClick={() => { if (confirm('Delete this question?')) store.remove(k.doubt(id)); }}>Delete</button>
    </div>
  </div></div>;
}

/** The questions box on a study page, unit or task. */
export function DoubtsBox({ target, trackId, title = 'Questions and doubts' }: { target: NonNullable<DoubtState['target']>; trackId: string; title?: string }) {
  useData();
  const [text, setText] = useState('');
  const list = doubtsFor(target.id);
  return <section class="section-card"><h2>{title} {list.length > 0 && <span class="small muted">{plural(list.length, 'question')}</span>}</h2>
    <p class="small muted">Anything confusing, any claim you doubt, any exercise you are stuck on (say what you tried). Save it, ask Claude, and paste the answer back so it stays with this page.</p>
    <div class="stack-s">
      <textarea rows={3} placeholder="Your question" value={text} onInput={(e) => setText((e.target as HTMLTextAreaElement).value)} />
      <div class="row"><button class="btn sm primary" disabled={!text.trim()} onClick={() => { addDoubt({ text: text.trim(), trackId, target }); setText(''); }}>Save question</button>
        <AskButton small quiet label="Ask without saving" prompt={() => pDoubt(app.cur!, { text, trackId, target })} /></div>
      {list.map(([id, q]) => <DoubtItem id={id} q={q} />)}
    </div>
  </section>;
}

export function DoubtsView() {
  const cur = useData()!;
  const [track, setTrack] = useState(''); const [status, setStatus] = useState('');
  const [text, setText] = useState(''); const [nt, setNt] = useState('');
  const all = doubts();
  const list = all.filter(([, q]) => (!track || q.trackId === track) && (!status || q.status === status));
  return <div class="reading">
    <div class="page-head"><div><h1>Questions and doubts</h1><p>Every question you saved, across tracks. Ask Claude from any of them; the prompt carries the page or task it belongs to. Answers you paste back are saved and synced.</p></div></div>
    <section class="panel" style={{ marginBottom: 14 }}><div class="body stack-s">
      <div class="row"><select value={nt} onChange={(e) => setNt((e.target as HTMLSelectElement).value)} aria-label="Track for the new question"><option value="">Track…</option>{cur.tracks.map((t) => <option value={t.id}>{t.name}</option>)}</select></div>
      <textarea rows={3} placeholder="A general question (questions about a page are best asked from that page)" value={text} onInput={(e) => setText((e.target as HTMLTextAreaElement).value)} />
      <div><button class="btn sm primary" disabled={!text.trim() || !nt} onClick={() => { addDoubt({ text: text.trim(), trackId: nt }); setText(''); }}>Save question</button></div>
    </div></section>
    <div class="filters">
      <select value={track} onChange={(e) => setTrack((e.target as HTMLSelectElement).value)} aria-label="Track"><option value="">All tracks</option>{cur.tracks.map((t) => <option value={t.id}>{t.name}</option>)}</select>
      <select value={status} onChange={(e) => setStatus((e.target as HTMLSelectElement).value)} aria-label="Status"><option value="">Any status</option><option value="open">Open</option><option value="answered">Answered</option><option value="resolved">Resolved</option></select>
      <span class="small muted">{plural(list.length, 'question')}</span>
    </div>
    <div class="stack">{list.map(([id, q]) => <DoubtItem id={id} q={q} showWhere />)}</div>
    {!list.length && <Empty>No questions yet. Every study page has a box for them.</Empty>}
  </div>;
}

import { useEffect, useState } from 'preact/hooks';
import { logTime } from '../core/progress';
import { localDate } from '../core/store';
import { Icon, toast } from './lib';

// A study timer. Its state lives on this device only; stopping it logs the time to the task, which syncs.
interface Running { taskId: string; trackId: string; label: string; startedAt: number; limitMin?: number }
const KEY = 'study-timer';
let running: Running | null = (() => { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { return null; } })();
const subs = new Set<() => void>();
const save = () => { try { running ? localStorage.setItem(KEY, JSON.stringify(running)) : localStorage.removeItem(KEY); } catch { /* storage unavailable */ } subs.forEach((f) => f()); };

export function startTimer(r: Omit<Running, 'startedAt'>) {
  if (running && !confirm(`A timer is running for "${running.label}". Stop it and log its time first?`)) return;
  if (running) stopTimer(true);
  running = { ...r, startedAt: Date.now() }; save();
}
export function stopTimer(log: boolean) {
  if (!running) return;
  const min = Math.round((Date.now() - running.startedAt) / 60000);
  if (log && min >= 1) { logTime({ targetId: running.taskId, trackId: running.trackId, minutes: min, date: localDate(running.startedAt), startedAt: running.startedAt }); toast(`Logged ${min} min to ${running.label}`); }
  else if (log) toast('Under a minute: nothing logged');
  running = null; save();
}
export function useTimer() {
  const [, set] = useState(0);
  useEffect(() => { const f = () => set((x) => x + 1); subs.add(f); return () => { subs.delete(f); }; }, []);
  return running;
}

const fmt = (ms: number) => { const s = Math.max(0, Math.floor(ms / 1000)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60; return (h ? `${h}:${String(m).padStart(2, '0')}` : String(m)) + ':' + String(x).padStart(2, '0'); };

export function TimerButton({ taskId, trackId, label, limitMin }: { taskId: string; trackId: string; label: string; limitMin?: number }) {
  const r = useTimer();
  if (r?.taskId === taskId) return <button class="btn sm" onClick={() => stopTimer(true)}><Icon n="timer" s={14} />Stop and log</button>;
  return <button class="btn sm" onClick={() => startTimer({ taskId, trackId, label, limitMin })}><Icon n="timer" s={14} />{limitMin ? `Start ${limitMin}-minute timer` : 'Start timer'}</button>;
}

export function TimerWidget() {
  const r = useTimer();
  const [, tick] = useState(0);
  useEffect(() => { if (!r) return; const i = setInterval(() => tick((x) => x + 1), 1000); return () => clearInterval(i); }, [r?.startedAt]);
  if (!r) return null;
  const el = Date.now() - r.startedAt;
  const left = r.limitMin ? r.limitMin * 60000 - el : null;
  return <div class={'timer' + (left !== null && left < 0 ? ' over' : '')} role="timer" aria-live="off">
    <Icon n="timer" s={15} />
    <a href={`#/board?task=${r.taskId}`} class="lbl" title={r.label}>{r.label}</a>
    <span class="mono">{fmt(el)}</span>
    {left !== null && <span class="mono small">{left >= 0 ? `${fmt(left)} left` : `${fmt(-left)} over`}</span>}
    <button class="btn sm" onClick={() => stopTimer(true)}>Stop and log</button>
    <button class="iconbtn" aria-label="Discard timer" title="Discard without logging" onClick={() => { if (confirm('Discard this timer without logging?')) stopTimer(false); }}><Icon n="close" s={14} /></button>
  </div>;
}

import { useState } from 'preact/hooks';
import { app } from '../core/app';
import { store, localDate } from '../core/store';
import { fmtMin, fmtSpan, fmtUnits, k, positionOf, unitFraction, unitsPhrase, type Position } from '../core/progress';
import { Bar, tc } from './lib';

const unitWord = (p: Position, n: number) => p.tests ? 'units' : `${p.label.toLowerCase()}${n === 1 ? '' : 's'}`;
const niceDate = (s: string) => new Date(s + 'T12:00:00').toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });

/** One line for cards: material left, in curriculum days or weeks, and the content hours it holds. */
export function PositionLine({ trackId }: { trackId: string }) {
  const p = positionOf(app.cur!, trackId);
  return <div class="small"><strong>{fmtUnits(p.remaining)}</strong> {unitWord(p, p.remaining)} left · about {Math.round(p.reqMinLeft / 60)} h of content</div>;
}

/** The full readout for a track page. Calendar figures are information only; nothing is moved or flagged. */
export function PositionPanel({ trackId }: { trackId: string }) {
  const cur = app.cur!;
  const t = cur.track.get(trackId)!;
  const p = positionOf(cur, trackId);
  const [edit, setEdit] = useState(false);
  const settings = store.get<any>(k.settings) || {};
  const setStart = (v: string | undefined) => {
    const ts = { ...(settings.trackStart || {}) };
    if (v) ts[trackId] = v; else delete ts[trackId];
    store.put(k.settings, { trackStart: ts }); setEdit(false);
  };
  const L = p.label, l = L.toLowerCase();
  return <section class="panel" style={{ marginBottom: 14 }}>
    <header><h2>Where you are</h2><span class="small muted">Measured only by completed work</span></header>
    <div class="body stack">
      <div class="row" style={{ alignItems: 'baseline', gap: 10 }}>
        <span class="big">{fmtUnits(p.done)} / {p.total}</span><span class="muted">{p.tests ? `of ${unitsPhrase(p)} completed` : `${l}s of material completed`} · {fmtUnits(p.remaining)} {unitWord(p, p.remaining)} remaining</span>
      </div>
      <Bar pct={p.pct} color={tc(t)} />
      <div class="pos">
        <div><div class="k">Completion</div><div class="v">{p.pct > 0 && p.pct < 1 ? '<1' : Math.round(p.pct)}%</div><div class="s">{fmtUnits(p.done)} of {unitsPhrase(p)}</div></div>
        <div><div class="k">Content remaining</div><div class="v">{Math.round(p.reqMinLeft / 60)} h</div><div class="s">required; {Math.round(p.allMinLeft / 60)} h including optional</div></div>
        <div><div class="k">Hours studied</div><div class="v">{fmtMin(p.studiedMin)}</div><div class="s">from timers and time you logged</div></div>
        <div><div class="k">Original target duration</div><div class="v">{p.tests ? unitsPhrase(p) : `${p.total} ${l}s`}</div><div class="s">{L === 'Week' ? `${p.targetDays} days` : `about ${Math.round(p.targetDays / 7)} weeks`} at the written pace ({t.nominal.weeklyHours} h/week)</div></div>
        <div><div class="k">Started</div><div class="v">{p.start ? niceDate(p.start) : 'Not yet'}</div><div class="s">{p.start ? (p.startFrom === 'set' ? 'set by you' : 'your first activity in this track') : 'set when you first complete or log something'}</div></div>
        <div><div class="k">Calendar time since start</div><div class="v">{p.elapsedDays ? fmtSpan(p.elapsedDays) : '–'}</div><div class="s">information only</div></div>
        <div><div class="k">Original target date</div><div class="v">{p.targetEnd ? niceDate(p.targetEnd) : '–'}</div><div class="s">for reference; nothing moves if you pass it</div></div>
        <div><div class="k">{L}s fully completed</div><div class="v">{(cur.unitsOf.get(trackId) || []).filter((u) => unitFraction(cur, u.id) >= 1 - 1e-9).length}</div><div class="s">the rest count by their completed share</div></div>
      </div>
      <div class="row small">
        {!edit ? <button class="btn sm quiet" onClick={() => setEdit(true)}>{p.startFrom === 'set' ? 'Change start date' : 'Set start date'}</button>
          : <><input type="date" defaultValue={p.start || localDate()} id={`start-${trackId}`} />
            <button class="btn sm primary" onClick={() => setStart((document.getElementById(`start-${trackId}`) as HTMLInputElement).value || undefined)}>Save</button>
            {p.startFrom === 'set' && <button class="btn sm quiet" onClick={() => setStart(undefined)}>Use first activity instead</button>}
            <button class="btn sm quiet" onClick={() => setEdit(false)}>Cancel</button></>}
        <span class="muted tiny">Half of a {l}'s required work completed counts as 0.5 {l}s, whenever you do it. Days without study change nothing here.</span>
      </div>
    </div>
  </section>;
}

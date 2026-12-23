import { useMemo, useState } from 'preact/hooks';
import { store, localDate } from '../../core/store';
import { addDays, fmtMin, k } from '../../core/progress';
import { actionHours, dayStats, heading, hourProfile, minutesBetween, partsOf, sessions, streaks, weekStart, weekdayProfile, type DayStat } from '../../core/insights';
import { Bar, Empty, Icon, TrackChip, openTask, tc, useData } from '../lib';

// The calendar: hours per day, when in the day you study, streaks, weeks, and where the current pace leads.
// Time comes from the study timer and from "Log time" on tasks; completed tasks add their estimated minutes as a second figure.

const WD = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const fmtH = (m: number) => (m <= 0 ? '' : m < 60 ? `${Math.round(m)}m` : `${(m / 60).toFixed(m < 600 ? 1 : 0).replace(/\.0$/, '')}h`);
const dayName = (d: string, opts: Intl.DateTimeFormatOptions) => new Date(d + 'T12:00:00').toLocaleDateString(undefined, opts);
const clock = (ms: number) => new Date(ms).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });

export function weeklyGoalMin() { return (store.get<any>(k.settings)?.weeklyRefHours || 20) * 60; }

export function Ring({ value, max, size = 92, label, sub, color }: { value: number; max: number; size?: number; label: string; sub?: string; color?: string }) {
  const r = size / 2 - 7, c = 2 * Math.PI * r, f = Math.max(0, Math.min(1, max ? value / max : 0));
  return <div class="ring" style={{ width: size, height: size, '--rc': color || 'var(--primary)' } as any} role="img" aria-label={`${label}${sub ? ' ' + sub : ''}`}>
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      <circle cx={size / 2} cy={size / 2} r={r} class="ring-track" />
      <circle cx={size / 2} cy={size / 2} r={r} class="ring-fill" style={{ strokeDasharray: c, strokeDashoffset: c * (1 - f), '--c0': c } as any} />
    </svg>
    <div class="ring-txt"><b>{label}</b>{sub && <span>{sub}</span>}</div>
  </div>;
}

export function CalendarView() {
  const cur = useData()!;
  const today = localDate();
  const [month, setMonth] = useState(today.slice(0, 7));
  const [sel, setSel] = useState(today);
  const days = useMemo(() => dayStats(cur), [cur, store.version]);
  const sess = useMemo(() => sessions(), [store.version]);
  const goal = weeklyGoalMin();

  const wk0 = weekStart(today);
  const weekMin = minutesBetween(days, wk0, today);
  const st = streaks(days, today);
  const last30 = minutesBetween(days, addDays(today, -29), today);
  const hours = hourProfile(sess);
  const timed = hours.some((x) => x > 0);
  const hp = timed ? hours : actionHours();
  const parts = partsOf(hp);
  const best = parts.reduce((a, b) => (b.v > a.v ? b : a), parts[0]);
  const wd = weekdayProfile(days, addDays(today, -55), today);
  const head = heading(cur, today);

  // month grid, Monday first
  const first = month + '-01';
  const gridStart = weekStart(first);
  const cells: string[] = [];
  for (let d = gridStart; cells.length < 42; d = addDays(d, 1)) cells.push(d);
  while (cells.length > 35 && cells[35].slice(0, 7) !== month) cells.splice(35);
  const monthDays = cells.filter((d) => d.slice(0, 7) === month);
  const monthMin = monthDays.reduce((a, d) => a + (days.get(d)?.min || 0), 0);
  const monthDone = monthDays.reduce((a, d) => a + (days.get(d)?.done.length || 0), 0);
  const maxDay = Math.max(60, ...monthDays.map((d) => days.get(d)?.min || 0));
  const shift = (n: number) => { const [y, m] = month.split('-').map(Number); const x = new Date(y, m - 1 + n, 1); setMonth(`${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}`); };

  // last 12 weeks
  const weeks = Array.from({ length: 12 }, (_, i) => { const s = addDays(wk0, -7 * (11 - i)); return { s, m: minutesBetween(days, s, addDays(s, 6) > today ? today : addDays(s, 6)) }; });
  const wMax = Math.max(goal, ...weeks.map((w) => w.m));

  return <div>
    <div class="page-head"><div><h1>Calendar</h1>
      <p>When you study, how much, and where the current pace leads. Hours come from the study timer and from Log time on tasks. Everything here is information: nothing is scheduled or marked late.</p></div></div>

    <div class="cal-stats">
      <section class="panel glow stat"><Ring value={weekMin} max={goal} label={`${(weekMin / 60).toFixed(1).replace(/\.0$/, '')} h`} sub={`of ${goal / 60} h`} />
        <div><h4>This week</h4><div class="small">{Math.round((100 * weekMin) / goal)}% of your weekly goal</div><div class="tiny muted">Goal set in Settings</div></div></section>
      <section class="panel glow stat"><div class="stat-ico"><Icon n="flame" s={22} /></div>
        <div><h4>Streak</h4><div class="stat-v">{st.current} day{st.current === 1 ? '' : 's'}</div><div class="tiny muted">Longest {st.longest} · {st.activeDays} active days in total</div></div></section>
      <section class="panel glow stat"><div class="stat-ico"><Icon n="timer" s={22} /></div>
        <div><h4>Last 30 days</h4><div class="stat-v">{fmtMin(last30)}</div><div class="tiny muted">{(last30 / 60 / 30 * 7).toFixed(1)} h a week on average</div></div></section>
      <section class="panel glow stat"><div class="stat-ico"><Icon n={best.id === 'night' || best.id === 'evening' ? 'moon' : 'sun'} s={22} /></div>
        <div><h4>Best time</h4><div class="stat-v">{best.v ? best.label : '—'}</div><div class="tiny muted">{best.v ? `${best.range}, ${timed ? 'by minutes studied' : 'by actions (log time to sharpen this)'}` : 'Start a timer to see your rhythm'}</div></div></section>
    </div>

    <div class="cal-main">
      <section class="panel glow"><header>
        <div class="row"><button class="iconbtn" aria-label="Previous month" onClick={() => shift(-1)}><Icon n="collapse" /></button>
          <h2 style={{ minWidth: 150, textAlign: 'center' }}>{dayName(first, { month: 'long', year: 'numeric' })}</h2>
          <button class="iconbtn" aria-label="Next month" onClick={() => shift(1)}><Icon n="expand" /></button>
          {month !== today.slice(0, 7) && <button class="btn sm quiet" onClick={() => { setMonth(today.slice(0, 7)); setSel(today); }}>Today</button>}</div>
        <span class="small muted">{fmtMin(monthMin)} logged · {monthDone} tasks completed</span></header>
        <div class="body">
          <div class="month" role="grid" aria-label="Study by day">
            {WD.map((w) => <div class="wd" role="columnheader">{w}</div>)}
            {cells.map((d) => {
              const x = days.get(d); const out = d.slice(0, 7) !== month; const fut = d > today;
              const v = x ? Math.min(1, x.min / maxDay) : 0;
              const trs = x ? Object.keys(x.tracks) : [];
              return <button role="gridcell" class={'day' + (out ? ' out' : '') + (d === today ? ' today' : '') + (d === sel ? ' sel' : '') + (fut ? ' fut' : '') + (x && (x.min || x.done.length) ? ' has' : '')}
                style={{ '--v': v } as any} onClick={() => setSel(d)} aria-label={`${dayName(d, { weekday: 'long', month: 'long', day: 'numeric' })}: ${x ? fmtMin(x.min) : 'nothing'} logged${x?.done.length ? `, ${x.done.length} tasks completed` : ''}`}>
                <span class="dn">{Number(d.slice(8))}</span>
                {x && x.min > 0 && <span class="dh">{fmtH(x.min)}</span>}
                <span class="dots">{trs.slice(0, 5).map((t) => { const tr = cur.track.get(t); return tr ? <i style={{ background: tc(tr) }} /> : null; })}</span>
                {x && x.done.length > 0 && <span class="dd">{x.done.length}✓</span>}
              </button>;
            })}
          </div>
        </div></section>
      <DayDetail date={sel} x={days.get(sel)} />
    </div>

    <div class="grid cols-2 home-gap">
      <section class="panel glow"><header><h2>Time of day</h2><span class="small muted">{timed ? 'Minutes studied, all time' : 'Actions so far (no timed sessions yet)'}</span></header>
        <div class="body stack-s">
          <div class="hours" aria-label="Study by hour of day">{hp.map((v, h) => { const mx = Math.max(1, ...hp); return <div class="hcol" title={`${h}:00–${h + 1}:00 · ${timed ? fmtMin(v) : v + ' actions'}`}><i style={{ height: `${(100 * v) / mx}%`, '--d': `${h * 12}ms` } as any} class={v ? 'on' : ''} /></div>; })}</div>
          <div class="hlabels"><span>12 am</span><span>6 am</span><span>12 pm</span><span>6 pm</span><span>12 am</span></div>
          <div class="parts">{parts.map((p) => { const tot = parts.reduce((a, b) => a + b.v, 0) || 1; return <div class={p.id === best.id && best.v ? 'best' : ''}><b>{p.label}</b><span class="tiny muted">{p.range}</span><span class="small">{Math.round((100 * p.v) / tot)}%</span></div>; })}</div>
        </div></section>
      <section class="panel glow"><header><h2>Your week</h2><span class="small muted">Average per weekday, last 8 weeks</span></header>
        <div class="body"><div class="wdays">{wd.map((v, i) => { const mx = Math.max(1, ...wd); return <div class="wcol"><div class="wbar"><i style={{ height: `${(100 * v) / mx}%` }} /></div><b class="tiny">{WD[i]}</b><span class="tiny muted">{fmtH(v) || '0'}</span></div>; })}</div></div></section>
    </div>

    <section class="panel glow home-gap"><header><h2>Last 12 weeks</h2><span class="small muted">Hours logged each week · line is your {goal / 60} h goal</span></header>
      <div class="body"><div class="weeks" style={{ '--goal-f': goal / wMax } as any}>{weeks.map((w) => <div class="wkcol" title={`Week of ${dayName(w.s, { month: 'short', day: 'numeric' })}: ${fmtMin(w.m)}`}>
        <div class="wbar"><i style={{ height: `${(100 * w.m) / wMax}%` }} class={w.m >= goal ? 'met' : ''} /></div><span class="tiny muted">{dayName(w.s, { month: 'short', day: 'numeric' })}</span></div>)}</div></div></section>

    <section class="panel glow home-gap"><header><h2>Where you're headed</h2><span class="small muted">At the pace of the last 4 weeks of completed required work</span></header>
      <div class="body flush scroll-x"><table class="t"><thead><tr><th>Track</th><th>Required work left</th><th class="num">Pace</th><th>At this pace, finished around</th></tr></thead>
        <tbody>{head.map((h) => <tr><td><div class="row"><span class="tdot" style={{ '--c': tc(h.track) } as any} /><strong>{h.track.name}</strong></div></td>
          <td style={{ minWidth: 160 }}><div class="small">{fmtMin(h.leftMin)}</div></td>
          <td class="num small">{h.perWeekMin ? `${fmtMin(h.perWeekMin)} / week` : '—'}</td>
          <td class="small">{h.finish ? dayName(h.finish, { month: 'long', day: 'numeric', year: 'numeric' }) : <span class="muted">Complete some required tasks to see a projection</span>}</td></tr>)}</tbody></table></div></section>
  </div>;
}

function DayDetail({ date, x }: { date: string; x?: DayStat }) {
  const cur = useData()!;
  return <section class="panel glow day-detail"><header><h2>{dayName(date, { weekday: 'long', month: 'long', day: 'numeric' })}</h2></header>
    <div class="body stack">
      {!x || (!x.min && !x.done.length && !x.actions) ? <Empty>{date > localDate() ? 'Still ahead.' : 'Nothing recorded on this day.'}</Empty> : <>
        <div class="row small"><span class="chip">{fmtMin(x.min)} logged</span>{x.done.length > 0 && <span class="chip st-done">{x.done.length} completed · about {fmtMin(x.doneMin)} of estimated work</span>}{x.actions > 0 && <span class="chip">{x.actions} actions</span>}</div>
        {Object.entries(x.tracks).filter(([, m]) => m > 0).length > 0 && <div class="stack-s">{Object.entries(x.tracks).filter(([, m]) => m > 0).map(([t, m]) => { const tr = cur.track.get(t); return tr ? <div class="row small"><span style={{ width: 90 }}><TrackChip id={t} /></span><div class="grow"><Bar pct={(100 * m) / x.min} color={tc(tr)} /></div><span class="muted" style={{ width: 60, textAlign: 'right' }}>{fmtMin(m)}</span></div> : null; })}</div>}
        {x.sessions.length > 0 && <div><h4>Sessions</h4><ul class="sessions">{x.sessions.map((s) => { const t = cur.task.get(s.targetId); return <li>
          <span class="mono small">{s.start ? `${clock(s.start)}–${clock(s.start + s.minutes * 60000)}` : 'time not recorded'}</span>
          <TrackChip id={s.trackId} />{t ? <a href="#" onClick={(e) => { e.preventDefault(); openTask(t.id); }}>{t.title}</a> : <span>{s.targetId}</span>}<span class="muted small">{fmtMin(s.minutes)}{s.start && !s.timed ? ' · logged by hand' : ''}</span></li>; })}</ul></div>}
        {x.done.length > 0 && <div><h4>Completed</h4><ul class="sessions">{x.done.map((id) => { const t = cur.task.get(id)!; return <li><TrackChip id={t.trackId} /><a href="#" onClick={(e) => { e.preventDefault(); openTask(id); }}>{t.title}</a><span class="muted small">{t.minutes} min est.</span></li>; })}</ul></div>}
      </>}
    </div></section>;
}

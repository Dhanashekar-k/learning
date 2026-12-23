import { useEffect, useState } from 'preact/hooks';
import { app } from '../core/app';
import { store } from '../core/store';
import { k, statusOf } from '../core/progress';
import { Icon, tc, Toaster, go, useData, useRoute, useSync } from './lib';
import { Home, Tracks, TrackView, UnitView, TopicView } from './views/track';
import { Board } from './views/board';
import { Roadmaps, Library, LibraryDoc, Exercises, Assessments, AssessmentView, QuestionBank, Revision, Bookmarks, Notes, Search } from './views/misc';
import { Analytics } from './views/analytics';
import { Settings, Welcome, applyTheme } from './views/settings';
import { TaskDrawer } from './views/task';
import { DoubtsView } from './ask';
import { TimerWidget } from './timer';
import { Sky, useSpotlight } from './sky';
import { CalendarView } from './views/calendar';
import { minutesToNextPhase } from '../core/sky';
import { doubts } from '../core/progress';

const NAV: [string, string, string][] = [
  ['/', 'home', 'Home'], ['/tracks', 'tracks', 'All tracks'], ['/calendar', 'calendar', 'Calendar'], ['/board', 'board', 'Board'], ['/roadmaps', 'roadmap', 'Roadmaps'],
  ['/library', 'library', 'Library'], ['/exercises', 'code', 'Coding exercises'], ['/assessments', 'assess', 'Assessments'],
  ['/revision', 'revision', 'Revision'], ['/doubts', 'question', 'Questions'], ['/bookmarks', 'bookmark', 'Bookmarks'], ['/notes', 'notes', 'Notes'],
  ['/analytics', 'chart', 'Progress'], ['/settings', 'settings', 'Settings'],
];

export function App() {
  const cur = useData();
  const route = useRoute();
  const s = useSync();
  const [drawer, setDrawer] = useState(false);
  const [q, setQ] = useState('');
  const collapsed = !!store.get<any>(k.settings)?.sidebarCollapsed;
  useEffect(() => { setDrawer(false); window.scrollTo(0, 0); }, [route.path]);
  useEffect(() => {
    applyTheme();
    const m = matchMedia('(prefers-color-scheme: dark)'); m.addEventListener?.('change', applyTheme);
    // the sky changes at dawn, day, dusk and night: wake at the next boundary, and on return to the app
    let t: any; const plan = () => { clearTimeout(t); t = setTimeout(() => { applyTheme(); plan(); }, minutesToNextPhase() * 60000 + 2000); };
    const vis = () => { if (document.visibilityState === 'visible') { applyTheme(); plan(); } };
    plan(); document.addEventListener('visibilitychange', vis);
    return () => { m.removeEventListener?.('change', applyTheme); clearTimeout(t); document.removeEventListener('visibilitychange', vis); };
  }, [app.ready]);
  useSpotlight();
  useEffect(() => {
    const f = (e: KeyboardEvent) => { if ((e.metaKey || e.ctrlKey) && e.key === 'k') { e.preventDefault(); (document.getElementById('gsearch') as HTMLInputElement)?.focus(); } };
    addEventListener('keydown', f); return () => removeEventListener('keydown', f);
  }, []);
  if (!app.ready) return <div class="empty" style={{ marginTop: 80 }}>Loading…</div>;
  if (app.error) return <div class="empty" style={{ marginTop: 80 }}>Could not open local storage: {app.error}. If this is a private browsing window, open the app in a normal window.</div>;
  const [p0, p1] = route.parts;
  const active = (href: string) => (href === '/' ? !p0 || p0 === 'home' : '/' + p0 === href);
  let view: any;
  if (!cur && p0 !== 'settings') view = <Welcome />;
  else switch (p0 || 'home') {
    case 'home': view = <Home />; break;
    case 'tracks': view = <Tracks />; break;
    case 'calendar': view = <CalendarView />; break;
    case 'track': view = <TrackView id={p1} />; break;
    case 'unit': view = <UnitView id={p1} />; break;
    case 'topic': view = <TopicView id={p1} />; break;
    case 'board': view = <Board />; break;
    case 'roadmaps': view = <Roadmaps />; break;
    case 'library': view = p1 ? <LibraryDoc id={p1} /> : <Library />; break;
    case 'exercises': view = <Exercises />; break;
    case 'assessments': view = <Assessments />; break;
    case 'assessment': view = <AssessmentView id={p1} />; break;
    case 'questions': view = <QuestionBank trackId={p1} />; break;
    case 'revision': view = <Revision />; break;
    case 'bookmarks': view = <Bookmarks />; break;
    case 'notes': view = <Notes />; break;
    case 'doubts': view = <DoubtsView />; break;
    case 'analytics': view = <Analytics />; break;
    case 'settings': view = <Settings />; break;
    case 'search': view = <Search />; break;
    default: view = <div class="empty">Page not found. <a href="#/">Home</a></div>;
  }
  const taskId = route.q.get('task');
  const reading = ['topic', 'unit', 'settings', 'assessment', 'questions'].includes(p0);
  const openQ = cur ? doubts().filter(([, q]) => q.status === 'open').length : 0;
  const revCount = cur ? cur.pack.tasks.filter((t) => statusOf(t.id) === 'revision').length : 0;
  return <><Sky /><div class={'shell' + (collapsed ? ' collapsed' : '') + (drawer ? ' drawer' : '')}>
    <div class="backdrop" onClick={() => setDrawer(false)} />
    <nav class="sidebar" aria-label="Main">
      <div class="brand"><span class="brand-mark">S</span><span class="lbl grow">Study</span>
        <button class="iconbtn" aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'} onClick={() => store.put(k.settings, { sidebarCollapsed: !collapsed })}><Icon n={collapsed ? 'expand' : 'collapse'} /></button></div>
      <div class="nav">
        {NAV.slice(0, 3).map(([h, i, l]) => <a href={'#' + h} class={active(h) ? 'on' : ''} title={l}><span class="ico"><Icon n={i} /></span><span class="lbl">{l}</span></a>)}
        <div class="nav-label">Tracks</div>
        {cur?.tracks.map((t) => <a href={`#/track/${t.id}`} class={p0 === 'track' && p1 === t.id ? 'on' : ''} title={t.name}><span class="dot" style={{ background: tc(t) }} /><span class="lbl">{t.name}</span></a>)}
        <div class="nav-label">Work</div>
        {NAV.slice(3).map(([h, i, l]) => <a href={'#' + h} class={active(h) ? 'on' : ''} title={l}><span class="ico"><Icon n={i} /></span><span class="lbl">{l}</span>{h === '/revision' && revCount > 0 && <span class="count">{revCount}</span>}{h === '/doubts' && openQ > 0 && <span class="count">{openQ}</span>}</a>)}
      </div>
    </nav>
    <div class="main">
      <UpdateBanner />
      <header class="topbar">
        <button class="iconbtn hamburger" aria-label="Menu" onClick={() => setDrawer(true)}><Icon n="menu" /></button>
        <form class="search" role="search" onSubmit={(e) => { e.preventDefault(); if (q.trim()) go(`/search?q=${encodeURIComponent(q.trim())}`); }}>
          <Icon n="search" /><input id="gsearch" type="search" placeholder="Search tasks, pages, library, notes (⌘K)" value={q} onInput={(e) => setQ((e.target as HTMLInputElement).value)} aria-label="Search" />
        </form>
        <span class="grow" />
        <button class={`sync ${s.state}`} onClick={() => go('/settings')} title={s.error || ''} aria-label={`Sync: ${syncText(s.state, s.pending)}`}><i /><span>{syncText(s.state, s.pending)}</span></button>
      </header>
      <main class={'content' + (reading ? ' reading' : '')} id="main"><div class="page" key={route.path}>{view}</div></main>
    </div>
    {taskId && cur && <TaskDrawer id={taskId} />}
    <Toaster />
    <TimerWidget />
  </div></>;
}

function syncText(st: string, pending: number) {
  switch (st) {
    case 'local': return 'Saved on this device';
    case 'signed-out': return 'Signed out · saved on device';
    case 'connecting': return 'Connecting…';
    case 'synced': return 'Synced';
    case 'pushing': return `Syncing ${pending}…`;
    case 'offline': return pending ? `Offline · ${pending} queued` : 'Offline';
    case 'quota': return pending ? `Free limit reached · ${pending} saved on device` : 'Free limit reached · will retry';
    case 'error': return 'Sync problem';
    default: return st;
  }
}

let updateFn: ((reload?: boolean) => Promise<void>) | null = null;
let showUpdate: ((b: boolean) => void) | null = null;
export function setUpdate(fn: (reload?: boolean) => Promise<void>) { updateFn = fn; showUpdate?.(true); }
function UpdateBanner() {
  const [on, set] = useState(false);
  useEffect(() => { showUpdate = set; if (updateFn) set(true); }, []);
  if (!on) return null;
  return <div class="banner" role="status">A new version of the app is ready. <button class="btn sm primary" onClick={() => updateFn?.(true)}>Reload</button><button class="btn sm quiet" onClick={() => set(false)}>Later</button></div>;
}

import { useEffect, useState } from 'preact/hooks';
import { app } from '../../core/app';
import { store } from '../../core/store';
import { sync } from '../../core/sync';
import { cachedLibraryIds } from '../../core/pack';
import { wipeLocal } from '../../core/idb';
import { applyLegacy, makeBackup, restoreBackup, validateBackup } from '../../core/backup';
import { k } from '../../core/progress';
import { copyText, download, readFile, toast, useData, useSync, Modal } from '../lib';
import type { Pack } from '../../core/types';
import { TUTOR_URL, importTutorExport, tutorLink } from '../../core/tutor';
import { resolvePhase, type Phase } from '../../core/sky';

const BAR_COLOR: Record<Phase, string> = { night: '#03050d', dusk: '#0b0820', dawn: '#0a1030', day: '#17345e' };
/** Sets the look for now: the theme setting (default: follow the time of day) picks a sky phase. */
export function applyTheme() {
  const st = store.get<any>(k.settings) || {};
  const phase = resolvePhase(st.theme, new Date(), matchMedia('(prefers-color-scheme: dark)').matches);
  const root = document.documentElement;
  root.dataset.sky = phase; root.dataset.theme = 'dark'; // every phase is a dark sky; day is blue daylight
  root.dataset.starfield = st.starfield === 'still' ? 'still' : 'calm';
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', BAR_COLOR[phase]);
}

export function PackImporter({ label = 'Import curriculum pack…' }: { label?: string }) {
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  return <div class="stack-s">
    <label class="btn primary" style={{ cursor: busy ? 'wait' : 'pointer' }}>
      {busy ? 'Importing…' : label}
      <input type="file" accept="application/json,.json" class="sr" disabled={busy} data-testid="pack-input" onChange={async (e) => {
        const f = (e.target as HTMLInputElement).files?.[0]; if (!f) return;
        setBusy(true); setMsg('Reading file…');
        try {
          const pack = JSON.parse(await readFile(f)) as Pack;
          const errs = await app.installPack(pack, setMsg);
          setMsg(errs.length ? 'Not imported: ' + errs.join(' ') : `Installed curriculum ${pack.version}. Your progress was not changed.`);
        } catch (err: any) { setMsg('Not imported: ' + (err?.message || err)); }
        setBusy(false); (e.target as HTMLInputElement).value = '';
      }} />
    </label>
    {msg && <div class="small" role="status">{msg}</div>}
  </div>;
}

export function Welcome() {
  const s = useSync();
  return <div class="reading" style={{ maxWidth: 720, margin: '40px auto' }}>
    <div class="stack">
      <h1>Your study platform</h1>
      <p>This device has no curriculum yet. The curriculum is private, so it is not part of the app itself: it comes from your own cloud account or from your curriculum pack file.</p>
      {sync.configured && !s.user && <div class="panel"><div class="body stack-s"><h2>Sign in</h2><p class="small muted">If you have already set up another device, sign in and everything downloads.</p><Account /></div></div>}
      {s.user && <div class="note-box info small">Signed in as {s.user.email || s.user.uid}. {s.cloudCurriculum ? 'Downloading your curriculum…' : 'Your cloud has no curriculum yet: import the pack below and it uploads for your other devices.'}</div>}
      <div class="panel"><div class="body stack-s"><h2>Import the curriculum pack</h2>
        <p class="small muted">On your Mac this is <code>curriculum/dist/pack.json</code> in the project folder. Import it once; signed-in devices then sync it.</p>
        <PackImporter /></div></div>
    </div>
  </div>;
}

function Account() {
  const s = useSync();
  const [email, setEmail] = useState(''); const [pw, setPw] = useState(''); const [err, setErr] = useState(''); const [busy, setBusy] = useState(false);
  if (!sync.configured) return <p class="small">Cloud sync is not configured in this build. Everything is saved on this device only. See <code>docs/DEPLOY.md</code> to connect Firebase.</p>;
  if (s.user) return <div class="stack-s small"><div>Signed in as <strong>{s.user.email || s.user.name || s.user.uid}</strong></div>
    <div class="row tiny muted"><span>User ID: <code>{s.user.uid}</code></span><button class="btn sm quiet" onClick={() => { copyText(s.user!.uid); toast('User ID copied'); }}>Copy</button></div>
    {s.state === 'quota' && <div class="note-box info">A free daily Firebase limit is used up. Nothing is charged and nothing is lost: everything keeps working on this device, unsent changes wait here, and the app retries every 30 minutes and whenever you reopen it. Firestore's free quotas reset around midnight Pacific time.</div>}
    {s.error === 'permission-denied' && <div class="note-box warn">The cloud refused access to this account. If you have just set up Firebase, put this user ID into <code>firebase/firestore.rules</code> with <code>node set-owner.mjs {s.user.uid}</code> and deploy the rules (docs/DEPLOY.md, step 6). Your work is still saved on this device.</div>}
    <button class="btn sm" onClick={() => sync.signOut()}>Sign out</button>
    <p class="muted">Signing out keeps this device's copy. Changes you make while signed out sync the next time you sign in.</p></div>;
  const run = async (f: () => Promise<any>) => { setBusy(true); setErr(''); try { await f(); } catch (e: any) { setErr(e?.code || String(e)); } setBusy(false); };
  return <form class="stack-s" onSubmit={(e) => { e.preventDefault(); run(() => sync.signInEmail(email, pw)); }}>
    <label class="field"><span>Email</span><input type="email" autocomplete="username" value={email} onInput={(e) => setEmail((e.target as HTMLInputElement).value)} style={{ width: '100%' }} /></label>
    <label class="field"><span>Password</span><input type="password" autocomplete="current-password" value={pw} onInput={(e) => setPw((e.target as HTMLInputElement).value)} style={{ width: '100%' }} /></label>
    <div class="row"><button class="btn primary" disabled={busy}>Sign in</button>
      <button type="button" class="btn" disabled={busy || !email || pw.length < 8} onClick={() => run(() => sync.createAccount(email, pw))}>Create account</button>
      <button type="button" class="btn quiet" disabled={busy} onClick={() => run(() => sync.signInGoogle())}>Sign in with Google</button>
      <button type="button" class="btn quiet" disabled={busy || !email} onClick={() => run(async () => { await sync.resetPassword(email); toast('Reset email sent'); })}>Forgot password</button></div>
    {err && <div class="small" style={{ color: 'var(--bad)' }}>{err}</div>}
    <p class="tiny muted">Create your account once (here or in the Firebase console), then add its user ID to the security rules (docs/DEPLOY.md). On an iPhone or iPad home-screen app, email and password is the most reliable sign-in; Google sign-in opens a pop-up that some home-screen apps block.</p>
  </form>;
}

export function Settings() {
  const cur = useData();
  const s = useSync();
  const settings = store.get<any>(k.settings) || {};
  const [libCount, setLibCount] = useState<number | null>(null);
  const [restore, setRestore] = useState<any>(null);
  const [msg, setMsg] = useState('');
  useEffect(() => { cachedLibraryIds().then((m) => setLibCount(m.size)); }, [cur?.pack.version, s.libraryProgress?.done]);
  const est = (navigator as any).storage?.estimate;
  const [usage, setUsage] = useState('');
  useEffect(() => { est && (navigator as any).storage.estimate().then((e: any) => setUsage(`${(e.usage / 1048576).toFixed(1)} MB used of ${(e.quota / 1048576 / 1024).toFixed(1)} GB available to this app`)); }, []);
  const [kept, setKept] = useState<boolean | null>(null);
  useEffect(() => { (navigator as any).storage?.persisted?.().then((v: boolean) => setKept(v)).catch(() => {}); }, []);
  return <div class="reading">
    <div class="page-head"><div><h1>Settings</h1></div></div>
    <div class="stack">
      <section class="panel"><header><h2>Account and sync</h2><span class="small muted">{s.state}{s.pending ? ` · ${s.pending} to upload` : ''}</span></header><div class="body stack-s">
        <Account />
        {s.user && <div class="small muted">Last synced: {s.lastSync ? new Date(s.lastSync).toLocaleString() : 'not yet'}{s.error ? ` · last error: ${s.error}` : ''}</div>}
        {s.user && <button class="btn sm" onClick={() => sync.syncNow()}>Sync now</button>}
      </div></section>

      <section class="panel"><header><h2>Curriculum</h2></header><div class="body stack-s small">
        {cur ? <dl class="kv"><dt>On this device</dt><dd>{cur.pack.version} (built {cur.pack.generatedAt.slice(0, 10)})</dd>
          <dt>In your cloud</dt><dd>{s.user ? s.cloudCurriculum || 'none yet' : 'sign in to see'}</dd>
          <dt>Tracks</dt><dd>{cur.tracks.map((t) => t.short).join(', ')} · {cur.pack.tasks.length} tasks · {cur.pack.topics.length} study pages</dd>
          <dt>Library offline</dt><dd>{libCount ?? '…'} of {cur.pack.library.length} documents on this device{s.libraryProgress && s.libraryProgress.done < s.libraryProgress.total ? ` (downloading ${s.libraryProgress.done}/${s.libraryProgress.total})` : ''}</dd></dl> : <p>No curriculum on this device.</p>}
        <PackImporter label="Import or update curriculum pack…" />
        {cur && s.user && <button class="btn sm" onClick={async () => { setMsg('Uploading…'); const p = await app.fullPack(); if (p) await sync.uploadCurriculum(p, setMsg).catch((e) => setMsg('Upload failed: ' + (e?.code || e))); }}>Upload this device's curriculum to the cloud</button>}
        {msg && <div role="status">{msg}</div>}
        <p class="muted">Updating the curriculum never changes progress: tasks keep their ids, and progress on a task that a new pack drops is kept and shown again if it returns.</p>
      </div></section>

      <section class="panel"><header><h2>Backups</h2></header><div class="body stack-s small">
        <p>A backup holds all your progress (statuses, answers, attempts, notes, time logs, settings), not the curriculum. Keep one somewhere outside this app, for example iCloud Drive, every week or two.</p>
        <div class="row">
          <button class="btn" onClick={async () => { const b = await makeBackup(); download(`study-progress-${new Date().toISOString().slice(0, 10)}.json`, JSON.stringify(b)); }}>Export progress backup</button>
          <label class="btn">Restore from backup…<input type="file" accept=".json,application/json" class="sr" onChange={async (e) => {
            const f = (e.target as HTMLInputElement).files?.[0]; if (!f) return; (e.target as HTMLInputElement).value = '';
            try { const b = JSON.parse(await readFile(f)); const errs = validateBackup(b); if (errs.length) { toast(errs[0]); return; } setRestore(b); } catch (err: any) { toast('Could not read that file'); }
          }} /></label>
          <label class="btn">Import from the old trackers…<input type="file" accept=".json,application/json" class="sr" onChange={async (e) => {
            const f = (e.target as HTMLInputElement).files?.[0]; if (!f) return; (e.target as HTMLInputElement).value = '';
            try { const r = applyLegacy(JSON.parse(await readFile(f))); toast(`Imported ${r.applied} records; ${r.skipped} already present`); } catch (err: any) { toast(String(err?.message || err)); }
          }} /></label>
        </div>
        <p class="muted">Restoring merges: for each record the newer version wins, so restoring an old backup cannot overwrite newer work.</p>
      </div></section>

      <section class="panel"><header><h2>Preferences</h2></header><div class="body stack-s small">
        <label class="row">Theme <select value={({ light: 'day', dark: 'night' } as any)[settings.theme] || settings.theme || 'sky'} onChange={(e) => { store.put(k.settings, { theme: (e.target as HTMLSelectElement).value }); setTimeout(applyTheme); }}>
          <option value="sky">Follow the time of day</option><option value="night">Night</option><option value="dusk">Dusk</option><option value="dawn">Dawn</option>
          <option value="day">Day</option><option value="system">Match the device (night or day)</option></select></label>
        <p class="muted">Following the time of day: dawn 5–8 am, day 8 am–5 pm, dusk 5–8 pm, night 8 pm–5 am, on this device's clock.</p>
        <label class="row">Sky motion <select value={settings.starfield || 'calm'} onChange={(e) => { store.put(k.settings, { starfield: (e.target as HTMLSelectElement).value }); setTimeout(applyTheme); }}>
          <option value="calm">Twinkling stars and drifting clouds</option><option value="still">Still sky</option></select></label>
        <label class="row">Name for the greeting <input type="text" value={settings.name || ''} placeholder="Shekar" style={{ width: 180 }}
          onChange={(e) => store.put(k.settings, { name: (e.target as HTMLInputElement).value.trim() || undefined })} /></label>
        <label class="row">Weekly study goal <input type="number" min={1} max={100} value={settings.weeklyRefHours || 20} style={{ width: 80 }}
          onChange={(e) => { const v = Number((e.target as HTMLInputElement).value); store.put(k.settings, { weeklyRefHours: v > 0 ? v : undefined }); }} /> hours, for the calendar's week ring (information only)</label>
      </div></section>

      <section class="panel"><header><h2>Asking Claude</h2></header><div class="body stack-s small">
        <p>The course is complete without AI. To ask about a lesson, use <strong>Chat with Claude</strong> on any study page, day, week or task. It opens your Claude tutor at that lesson: a private page in your Claude account where Claude gets the lesson's course material with every question and each chat is saved with its lesson, on all your devices. It runs on your Claude plan, like any chat; this app sends nothing and uses no API key. With usage credits off, reaching a limit pauses answers and nothing is charged.</p>
        <div class="row"><a class="btn primary" href={tutorLink()} target="_blank" rel="noopener">Open the Claude tutor</a></div>
        <label class="field"><span>Tutor link</span><input type="text" value={settings.tutorUrl || TUTOR_URL} style={{ width: '100%', maxWidth: 520 }} onChange={(e) => { const v = (e.target as HTMLInputElement).value.trim(); store.put(k.settings, { tutorUrl: v && v !== TUTOR_URL ? v : undefined }); }} /></label>
        <label class="row">Keep an offline copy of tutor chats: <input type="file" accept="application/json,.json" onChange={async (e) => {
          const f = (e.target as HTMLInputElement).files?.[0]; if (!f) return;
          try { const r = importTutorExport(app.cur!, JSON.parse(await readFile(f))); toast(`Imported ${r.added} new, updated ${r.updated}, ${r.same} unchanged. They are under Questions.`); }
          catch (err: any) { toast(err?.message || 'That file could not be read.'); }
          (e.target as HTMLInputElement).value = '';
        }} /></label>
        <p class="muted">In the tutor, choose Download all chats, then pick that file here. Each question and Claude's answer appear under Questions, attached to their lesson. Importing the same file twice adds nothing.</p>
        <details><summary>Prompts for a new chat instead</summary><div class="stack-s" style={{ marginTop: 8 }}>
        <p>Buttons named Prompt for a new chat, and the DSA hint and review buttons, copy a self-contained prompt and open a new Claude chat, for when you want it in a normal chat or a Claude project.</p>
        <label class="row">Open in <select value={settings.askTarget || 'web'} onChange={(e) => store.put(k.settings, { askTarget: (e.target as HTMLSelectElement).value as any })}>
          <option value="web">claude.ai (web, or the Claude app on iPhone and iPad)</option><option value="desktop">Claude desktop app on this Mac</option><option value="copy">Nowhere: only copy the prompt</option></select></label>
        <label class="row">Model to use <input type="text" value={settings.askModel ?? 'Claude Opus 4.8, High effort'} style={{ width: 260 }} onChange={(e) => store.put(k.settings, { askModel: (e.target as HTMLInputElement).value || undefined })} /></label>
        <p class="muted">A link cannot choose Claude's model, so pick this model and effort in Claude's model menu. Long prompts (over about 12,000 characters) open an empty chat: paste the copied prompt.</p>
        </div></details>
      </div></section>

      <section class="panel"><header><h2>Weekly hours the material was written for</h2></header><div class="body small">
        <table class="t"><tbody>{(cur?.tracks || []).map((t) => <tr><td>{t.name}</td><td class="num nowrap">{t.nominal.weeklyHours} h/week</td><td class="muted">{t.nominal.note}</td></tr>)}</tbody></table>
        <p class="muted" style={{ marginTop: 8 }}>These describe how much content each day or week holds. They are not a schedule: progress is measured by completed work, and nothing moves if you take longer.</p>
      </div></section>

      <section class="panel"><header><h2>This device</h2></header><div class="body stack-s small">
        <div>{usage}</div>
        {kept !== null && <div>{kept ? 'The browser has agreed to keep this app\'s storage (curriculum, library and unsent changes).'
          : 'The browser may clear this app\'s storage if the device runs short of space or the site goes unused. Install the app (Add to Home Screen on iPhone and iPad, Add to Dock or Install on Mac) and keep cloud sync on, so nothing exists only here.'}</div>}
        <div>Device id: <code>{store.device}</code> · {store.recs.size} progress records · {store.dirty.size} waiting to upload</div>
        <button class="btn sm danger" onClick={async () => {
          if (store.dirty.size && sync.status.user) { if (!confirm(`${store.dirty.size} changes have not reached the cloud yet. Remove anyway?`)) return; }
          else if (!sync.status.user && !confirm('You are not signed in, so this device holds the only copy of your progress. Export a backup first. Remove all local data?')) return;
          else if (!confirm('Remove the curriculum and progress stored on this device? Your cloud copy is not touched.')) return;
          await wipeLocal(); location.reload();
        }}>Remove local data from this device</button>
      </div></section>

      <section class="panel"><header><h2>About</h2></header><div class="body small stack-s">
        <div>App build {__BUILD__}. Works offline once loaded; updates install when you choose "Reload" on the update notice.</div>
        <div class="muted">No paid AI service is used. "Copy for coach" buttons only copy text to your clipboard.</div>
      </div></section>
    </div>
    {restore && <Modal title="Restore from backup" onClose={() => setRestore(null)} footer={<><button class="btn" onClick={() => setRestore(null)}>Cancel</button>
      <button class="btn primary" onClick={() => { const r = restoreBackup(restore); setRestore(null); toast(`Restored ${r.applied} records; kept ${r.kept} newer ones`); }}>Merge into this device</button></>}>
      <p class="small">Backup from {restore.exportedAt} with {Object.keys(restore.records).length} records. Records newer on this device are kept; older ones are replaced by the backup's. The result syncs to your other devices.</p>
    </Modal>}
  </div>;
}

declare const __BUILD__: string;

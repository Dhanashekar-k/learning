// Cloud sync with Firebase Auth + Cloud Firestore.
//
// Layout (everything under one user's uid; security rules allow only that uid):
//   users/{uid}/state/{key}          progress records, key "<kind>:<id>", plus su = server time of last write
//   users/{uid}/curriculum/manifest  { version, schema, chunks, libHashes, uploadedAt }
//   users/{uid}/curriculum/chunk-NNN { i, version, data }   the pack index as JSON text, split
//   users/{uid}/library/{libId}      { text, hash }
//
// Progress: local-first. Every change is written to IndexedDB and queued; the queue is pushed in
// transactions that never overwrite a newer remote record (last writer wins on the record's own
// timestamp, not on arrival order). Pulls use a cursor on su so only changed records are read.
// Curriculum: fetched only when the manifest's version differs from this device's copy.

import { store, newer } from './store';
import { metaGet, metaSet } from './idb';
import { cachedLibraryIds, putLibraryText, saveLocalPack, validatePack } from './pack';
import type { Pack, Rec } from './types';

export type SyncState = 'local' | 'signed-out' | 'connecting' | 'synced' | 'pushing' | 'offline' | 'quota' | 'error';

/**
 * What to do after a Firestore error. Nothing is ever dropped: unsent changes stay in the outbox on the device
 * and the app keeps working offline. Every error is retried later, and again whenever the device comes back
 * online or the app returns to the foreground.
 * - resource-exhausted: a free daily quota (Spark) is used up. Firebase stops serving rather than charging;
 *   quotas reset around midnight Pacific time, so retry every 30 minutes.
 * - permission-denied / unauthenticated: usually the owner list in the security rules; retry slowly.
 * - anything else (unavailable, deadline-exceeded, network): retry with backoff from one minute to 15.
 */
export function retryPolicy(code: string, attempt: number, online = true): { state: SyncState; delayMs: number } {
  const min = 60_000;
  if (code === 'resource-exhausted') return { state: 'quota', delayMs: 30 * min };
  if (code === 'permission-denied' || code === 'unauthenticated') return { state: 'error', delayMs: Math.min(60 * min, 5 * min * 2 ** attempt) };
  if (code === 'invalid-argument' || code === 'failed-precondition') return { state: 'error', delayMs: 30 * min };
  return { state: online ? 'error' : 'offline', delayMs: Math.min(15 * min, min * 2 ** attempt) };
}
export interface SyncStatus {
  state: SyncState; pending: number; lastSync?: number; error?: string; user?: { uid: string; email?: string | null; name?: string | null };
  cloudCurriculum?: string; libraryProgress?: { done: number; total: number };
}

export function firebaseConfig(): Record<string, string> | null {
  const env = import.meta.env;
  if (!env.VITE_FB_API_KEY || !env.VITE_FB_PROJECT_ID) return null;
  return {
    apiKey: env.VITE_FB_API_KEY, authDomain: env.VITE_FB_AUTH_DOMAIN || `${env.VITE_FB_PROJECT_ID}.firebaseapp.com`,
    projectId: env.VITE_FB_PROJECT_ID, appId: env.VITE_FB_APP_ID || '', messagingSenderId: env.VITE_FB_SENDER_ID || '',
  };
}

type Listener = (s: SyncStatus) => void;
const CHUNK = 700_000;

export class SyncEngine {
  status: SyncStatus = { state: 'local', pending: 0 };
  private listeners = new Set<Listener>();
  private fb: any = null; // lazily imported firebase modules
  private auth: any = null;
  private fs: any = null;
  private uid: string | null = null;
  private unsubs: (() => void)[] = [];
  private pushTimer: any = null;
  private pushing = false;
  private failures = 0;
  private listening = false;
  private listenFailures = 0;
  private restartTimer: any = null;
  /** After a quota or permission error, automatic attempts wait until this time ("Sync now" still tries at once). */
  private holdUntil = 0;
  onCurriculum: ((pack: Pack) => void) | null = null;
  localCurriculumVersion: () => string | undefined = () => undefined;
  localPackForUpload: () => Promise<Pack | null> = async () => null;

  subscribe(fn: Listener) { this.listeners.add(fn); fn(this.status); return () => this.listeners.delete(fn); }
  private set(p: Partial<SyncStatus>) {
    this.status = { ...this.status, ...p, pending: store.dirty.size };
    this.listeners.forEach((f) => f(this.status));
  }

  get configured() { return !!firebaseConfig(); }

  async init() {
    const cfg = firebaseConfig();
    if (!cfg) { this.set({ state: 'local' }); return; }
    this.set({ state: 'connecting' });
    const [appM, authM, fsM] = await Promise.all([import('firebase/app'), import('firebase/auth'), import('firebase/firestore')]);
    this.fb = { ...appM, ...authM, ...fsM };
    const app = appM.initializeApp(cfg);
    this.auth = authM.initializeAuth(app, { persistence: [authM.indexedDBLocalPersistence, authM.browserLocalPersistence] });
    // our own IndexedDB store is the offline copy, so Firestore keeps only a memory cache
    this.fs = fsM.initializeFirestore(app, { localCache: fsM.memoryLocalCache(), ignoreUndefinedProperties: true });
    if (import.meta.env.VITE_FB_EMULATOR) {
      authM.connectAuthEmulator(this.auth, 'http://127.0.0.1:9099', { disableWarnings: true });
      fsM.connectFirestoreEmulator(this.fs, '127.0.0.1', 8080);
    }
    store.subscribe(() => { if (this.uid) this.schedulePush(); else this.set({}); });
    window.addEventListener('online', () => this.resume());
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') this.resume(); });
    window.addEventListener('offline', () => { if (this.uid) this.set({ state: 'offline' }); });
    authM.onAuthStateChanged(this.auth, (user: any) => {
      if (user) this.start(user); else { this.stop(); this.set({ state: 'signed-out', user: undefined }); }
    });
  }

  /** Called when the device comes online or the app returns to the foreground: restart what stopped, push what waits. */
  resume() {
    if (!this.auth?.currentUser || !navigator.onLine || Date.now() < this.holdUntil) return;
    if (!this.listening) { clearTimeout(this.restartTimer); this.start(this.auth.currentUser); return; }
    this.schedulePush(0);
  }

  /** "Sync now": ignore any hold, restart listeners if they stopped, push the outbox. */
  async syncNow() {
    this.holdUntil = 0; this.failures = 0; this.listenFailures = 0;
    if (!this.listening && this.auth?.currentUser) { clearTimeout(this.restartTimer); await this.start(this.auth.currentUser); return; }
    return this.pushNow();
  }

  /** A listener failed: Firestore detaches it, so stop both and start again after the policy's delay. */
  private listenerError(e: any) {
    const code = e?.code || String(e);
    this.unsubs.forEach((u) => u()); this.unsubs = []; this.listening = false;
    const p = retryPolicy(code, this.listenFailures++, navigator.onLine);
    if (p.state !== 'offline' && p.delayMs >= 5 * 60_000) this.holdUntil = Date.now() + p.delayMs;
    this.set({ state: p.state, error: code });
    clearTimeout(this.restartTimer);
    this.restartTimer = setTimeout(() => { if (this.auth?.currentUser) this.start(this.auth.currentUser); }, p.delayMs);
  }

  // ------------------------------------------------------------------ auth
  async signInEmail(email: string, password: string) { return this.fb.signInWithEmailAndPassword(this.auth, email, password); }
  async createAccount(email: string, password: string) { return this.fb.createUserWithEmailAndPassword(this.auth, email, password); }
  async resetPassword(email: string) { return this.fb.sendPasswordResetEmail(this.auth, email); }
  async signInGoogle() {
    const provider = new this.fb.GoogleAuthProvider();
    try { return await this.fb.signInWithPopup(this.auth, provider); }
    catch (e: any) {
      if (e?.code === 'auth/popup-blocked' || e?.code === 'auth/operation-not-supported-in-this-environment') return this.fb.signInWithRedirect(this.auth, provider);
      throw e;
    }
  }
  async signOut() { await this.pushNow().catch(() => {}); return this.fb.signOut(this.auth); }

  // ------------------------------------------------------------------ lifecycle
  private col(...path: string[]) { return this.fb.collection(this.fs, 'users', this.uid!, ...path); }
  private ref(...path: string[]) { return this.fb.doc(this.fs, 'users', this.uid!, ...path); }

  private async start(user: any) {
    this.stop();
    const prevUid = await metaGet<string>('syncUid');
    if (prevUid && prevUid !== user.uid) {
      // a different account on this device: its cursor does not apply; push nothing it did not write
      await metaSet('syncCursor', null);
    }
    await metaSet('syncUid', user.uid);
    this.uid = user.uid;
    this.set({ state: navigator.onLine ? 'connecting' : 'offline', user: { uid: user.uid, email: user.email, name: user.displayName }, error: undefined });
    const f = this.fb;
    const cur = await metaGet<{ s: number; n: number }>('syncCursor');
    const since = cur ? new f.Timestamp(cur.s, cur.n) : new f.Timestamp(0, 0);
    const q = f.query(this.col('state'), f.where('su', '>=', since));
    this.unsubs.push(f.onSnapshot(q, { includeMetadataChanges: false }, (snap: any) => this.onState(snap), (e: any) => this.listenerError(e)));
    this.unsubs.push(f.onSnapshot(this.ref('curriculum', 'manifest'), (snap: any) => this.onManifest(snap), (e: any) => this.listenerError(e)));
    this.listening = true;
    this.schedulePush(500);
  }

  private stop() { this.unsubs.forEach((u) => u()); this.unsubs = []; this.uid = null; this.listening = false; clearTimeout(this.restartTimer); }

  private async onState(snap: any) {
    let maxS = await metaGet<{ s: number; n: number }>('syncCursor');
    for (const ch of snap.docChanges()) {
      const doc = ch.doc;
      if (doc.metadata.hasPendingWrites) continue;
      const data = doc.data();
      if (!data || !data.su) continue;
      const { su, ...rec } = data;
      store.applyRemote(doc.id, rec as Rec);
      if (!maxS || su.seconds > maxS.s || (su.seconds === maxS.s && su.nanoseconds > maxS.n)) maxS = { s: su.seconds, n: su.nanoseconds };
    }
    if (maxS) await metaSet('syncCursor', maxS);
    if (!snap.metadata.fromCache) { this.listenFailures = 0; this.set({ state: store.dirty.size ? 'pushing' : 'synced', lastSync: Date.now(), error: undefined }); }
    this.schedulePush();
  }

  // ------------------------------------------------------------------ push
  schedulePush(ms = 800) {
    if (!this.uid) return;
    clearTimeout(this.pushTimer);
    const wait = Math.max(ms, this.holdUntil - Date.now());
    this.pushTimer = setTimeout(() => this.pushNow().catch(() => {}), wait);
    this.set({});
  }

  async pushNow() {
    if (!this.uid || this.pushing || !navigator.onLine) return;
    const keys = [...store.dirty];
    if (!keys.length) { if (this.status.state !== 'synced' && this.status.state !== 'error') this.set({ state: 'synced' }); return; }
    this.pushing = true;
    this.set({ state: 'pushing' });
    const f = this.fb;
    try {
      for (let i = 0; i < keys.length; i += 25) {
        const part = keys.slice(i, i + 25);
        const sent = new Map<string, Rec>();
        const won = new Map<string, Rec>();
        const lost = new Map<string, Rec>();
        await f.runTransaction(this.fs, async (tx: any) => {
          sent.clear(); won.clear(); lost.clear();
          const refs = part.map((k) => this.ref('state', k));
          const snaps = await Promise.all(refs.map((r) => tx.get(r)));
          snaps.forEach((s: any, j: number) => {
            const key = part[j];
            const local = store.raw(key);
            if (!local) return;
            const remote = s.exists() ? (({ su, ...r }) => r)(s.data()) as Rec : undefined;
            if (remote && newer(remote, local)) { won.set(key, remote); return; }
            if (remote && !(remote.u === local.u && remote.d === local.d)) lost.set(key, remote);
            tx.set(refs[j], { ...local, su: f.serverTimestamp() });
            sent.set(key, local);
          });
        });
        for (const [k, r] of lost) store.noteLoser(k, r, sent.get(k)!);
        for (const [k, r] of sent) store.markClean(k, r);
        for (const [k, r] of won) store.applyRemote(k, r);
      }
      this.failures = 0; this.holdUntil = 0;
      this.set({ state: store.dirty.size ? 'pushing' : 'synced', lastSync: Date.now(), error: undefined });
      await store.flush();
    } catch (e: any) {
      const code = e?.code || String(e);
      const p = retryPolicy(code, this.failures++, navigator.onLine);
      if (p.state !== 'offline' && p.delayMs >= 5 * 60_000) this.holdUntil = Date.now() + p.delayMs;
      this.set({ state: p.state, error: code });
      setTimeout(() => this.schedulePush(0), p.delayMs);
    } finally {
      this.pushing = false;
      if (store.dirty.size && this.failures === 0) this.schedulePush(300);
    }
  }

  // ------------------------------------------------------------------ curriculum
  private async onManifest(snap: any) {
    if (!snap.exists()) {
      this.set({ cloudCurriculum: undefined });
      // first sign-in with a curriculum already on this device: upload it so other devices get it
      const local = await this.localPackForUpload();
      if (local) await this.uploadCurriculum(local).catch((e) => this.set({ error: 'curriculum upload: ' + (e?.code || e) }));
      return;
    }
    const m = snap.data();
    this.set({ cloudCurriculum: m.version });
    const localV = this.localCurriculumVersion();
    if (localV !== m.version) {
      // never replace a newer local curriculum with an older cloud one
      const localGen = (await this.localPackForUpload())?.generatedAt;
      if (localGen && m.generatedAt && localGen > m.generatedAt) {
        const local = await this.localPackForUpload();
        if (local) await this.uploadCurriculum(local).catch(() => {});
        return;
      }
      await this.downloadCurriculum(m);
    } else {
      this.syncLibrary(m.libHashes || {}).catch(() => {});
    }
  }

  async downloadCurriculum(m: any) {
    const f = this.fb;
    const parts: string[] = [];
    for (let i = 0; i < m.chunks; i++) {
      const s = await f.getDoc(this.ref('curriculum', `chunk-${String(i).padStart(3, '0')}`));
      if (!s.exists() || s.data().version !== m.version) throw new Error('curriculum chunk missing');
      parts.push(s.data().data);
    }
    const pack = JSON.parse(parts.join('')) as Pack;
    const errs = validatePack(pack);
    if (errs.length) { this.set({ error: 'cloud curriculum invalid: ' + errs[0] }); return; }
    await saveLocalPack(pack);
    this.onCurriculum?.(pack);
    await this.syncLibrary(m.libHashes || {});
  }

  /** Fetch library texts whose hash differs from this device's copy. */
  async syncLibrary(hashes: Record<string, string>) {
    const f = this.fb;
    const have = await cachedLibraryIds();
    const need = Object.keys(hashes).filter((id) => have.get(id) !== hashes[id]);
    let done = 0;
    for (const id of need) {
      const s = await f.getDoc(this.ref('library', id));
      if (s.exists()) await putLibraryText(id, s.data().text, s.data().hash);
      done++;
      if (done % 10 === 0 || done === need.length) this.set({ libraryProgress: { done, total: need.length } });
    }
  }

  /** Write a curriculum pack (with library text) to the cloud. The manifest goes last. */
  async uploadCurriculum(pack: Pack, onProgress?: (msg: string) => void) {
    if (!this.uid) throw new Error('Sign in first.');
    const f = this.fb;
    const { libraryText, ...index } = pack;
    const json = JSON.stringify(index);
    const chunks: string[] = [];
    for (let i = 0; i < json.length; i += CHUNK) chunks.push(json.slice(i, i + CHUNK));
    let batch = f.writeBatch(this.fs); let bytes = 0; let ops = 0;
    const commit = async () => { if (ops) await batch.commit(); batch = f.writeBatch(this.fs); bytes = 0; ops = 0; };
    for (let i = 0; i < chunks.length; i++) {
      batch.set(this.ref('curriculum', `chunk-${String(i).padStart(3, '0')}`), { i, version: pack.version, data: chunks[i] });
      ops++; bytes += chunks[i].length;
      if (bytes > 6_000_000) await commit();
    }
    await commit();
    onProgress?.('Curriculum index uploaded');
    const hashes: Record<string, string> = {};
    const remoteHashes: Record<string, string> = (await f.getDoc(this.ref('curriculum', 'manifest'))).data()?.libHashes || {};
    if (libraryText) {
      const ids = Object.keys(libraryText);
      let n = 0;
      for (const id of ids) {
        const h = pack.library.find((l) => l.id === id)?.hash || '';
        hashes[id] = h;
        n++;
        if (remoteHashes[id] === h) continue;
        const t = libraryText[id];
        if (bytes + t.length > 6_000_000 || ops >= 400) await commit();
        batch.set(this.ref('library', id), { text: t, hash: h });
        bytes += t.length; ops++;
        if (n % 25 === 0) onProgress?.(`Library ${n} of ${ids.length}`);
      }
      await commit();
    } else {
      for (const l of pack.library) hashes[l.id] = l.hash;
    }
    await f.setDoc(this.ref('curriculum', 'manifest'), {
      version: pack.version, schema: pack.schema, chunks: chunks.length, libHashes: hashes,
      generatedAt: pack.generatedAt, uploadedAt: f.serverTimestamp(),
    });
    onProgress?.('Done');
  }
}

export const sync = new SyncEngine();

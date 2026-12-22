import { db, metaGet, metaSet } from './idb';
import type { ActivityEvent, Rec } from './types';

export function newer(a: { u: number; d: string } | undefined, b: { u: number; d: string } | undefined): boolean {
  if (!a) return false;
  if (!b) return true;
  return a.u > b.u || (a.u === b.u && a.d > b.d);
}

export function localDate(ms = Date.now()): string {
  const d = new Date(ms);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export function rid(prefix = ''): string {
  const r = crypto.getRandomValues(new Uint8Array(6));
  return prefix + Date.now().toString(36) + Array.from(r, (b) => b.toString(36).padStart(2, '0')).join('').slice(0, 8);
}

const sig = (r: { u: number; d: string }) => `${r.u}|${r.d}`;

type Listener = () => void;

/**
 * The progress store. All records are held in memory (a learner has thousands, not millions),
 * written through to IndexedDB, and queued in an outbox for the cloud sync engine.
 */
export class StateStore {
  recs = new Map<string, Rec>();
  dirty = new Set<string>();
  /** For each unpushed key, the version ("u|d", or "" for none) the local edit was made on top of. */
  base = new Map<string, string>();
  device = '';
  version = 0;
  private lastU = 0;
  private listeners = new Set<Listener>();
  private pending = new Map<string, Rec>();
  private flushTimer: any = null;
  private emitTimer: any = null;
  loaded = false;
  /** Called with the version that lost a concurrent edit, so its text can be kept. `which` says whose it was. */
  onConflict: ((key: string, loser: Rec, winner: Rec, which: 'this device' | 'other device') => void) | null = null;

  async load() {
    const d = await db();
    let device = await metaGet<string>('deviceId');
    if (!device) { device = rid('dev'); await metaSet('deviceId', device); }
    this.device = device;
    const tx = d.transaction('state', 'readonly');
    let cursor = await tx.store.openCursor();
    while (cursor) {
      const v = cursor.value as Rec;
      this.recs.set(String(cursor.key), v);
      if (v.u > this.lastU) this.lastU = v.u;
      cursor = await cursor.continue();
    }
    const outbox = (await metaGet<string[]>('outbox')) || [];
    outbox.forEach((k) => this.dirty.add(k));
    const base = (await metaGet<Record<string, string>>('outboxBase')) || {};
    for (const k of Object.keys(base)) if (this.dirty.has(k)) this.base.set(k, base[k]);
    this.loaded = true;
    this.emit(true);
  }

  /** Hybrid timestamp: wall clock, but never behind anything this device has seen. */
  now(): number {
    const t = Math.max(Date.now(), this.lastU + 1);
    this.lastU = t;
    return t;
  }

  subscribe(fn: Listener): () => void { this.listeners.add(fn); return () => this.listeners.delete(fn); }

  emit(sync = false) {
    this.version++;
    if (sync) { this.listeners.forEach((f) => f()); return; }
    if (this.emitTimer) return;
    this.emitTimer = setTimeout(() => { this.emitTimer = null; this.listeners.forEach((f) => f()); }, 0);
  }

  get<T extends Rec = Rec>(key: string): T | undefined {
    const r = this.recs.get(key);
    return r && !r.del ? (r as T) : undefined;
  }

  raw(key: string): Rec | undefined { return this.recs.get(key); }

  /** All live records of one kind, as [id, record]. */
  list<T extends Rec = Rec>(kind: string): [string, T][] {
    const out: [string, T][] = [];
    const p = kind + ':';
    for (const [k, v] of this.recs) if (k.startsWith(p) && !v.del) out.push([k.slice(p.length), v as T]);
    return out;
  }

  /** Merge fields into a record (creating it if absent). */
  put<T extends Rec = Rec>(key: string, patch: Partial<T>): T {
    const old = this.recs.get(key);
    const base = old && !old.del ? old : {};
    const rec = { ...base, ...patch, u: this.now(), d: this.device } as T;
    delete (rec as any).del;
    for (const k of Object.keys(rec)) if ((rec as any)[k] === undefined) delete (rec as any)[k];
    this.write(key, rec);
    return rec;
  }

  /** Replace a record entirely. */
  set<T extends Rec = Rec>(key: string, value: Omit<T, 'u' | 'd'>): T {
    const rec = { ...value, u: this.now(), d: this.device } as unknown as T;
    for (const k of Object.keys(rec)) if ((rec as any)[k] === undefined) delete (rec as any)[k];
    this.write(key, rec);
    return rec;
  }

  remove(key: string) {
    if (!this.recs.has(key)) return;
    this.write(key, { u: this.now(), d: this.device, del: 1 });
  }

  private write(key: string, rec: Rec) {
    if (!this.dirty.has(key)) { const old = this.recs.get(key); this.base.set(key, old ? sig(old) : ''); }
    this.recs.set(key, rec);
    this.dirty.add(key);
    this.pending.set(key, rec);
    this.scheduleFlush();
    this.emit();
  }

  /** Apply a record that came from the cloud. Returns true if it replaced the local copy. */
  applyRemote(key: string, remote: Rec): boolean {
    const local = this.recs.get(key);
    if (remote.u > this.lastU) this.lastU = remote.u;
    if (local && !newer(remote, local)) {
      // ours is at least as new: if it is identical, there is nothing to push
      if (local.u === remote.u && local.d === remote.d) { this.dirty.delete(key); this.base.delete(key); }
      else this.noteLoser(key, remote, local);
      return false;
    }
    if (local && this.dirty.has(key) && !local.del && this.onConflict) this.onConflict(key, local, remote, 'this device');
    this.recs.set(key, remote);
    this.dirty.delete(key);
    this.base.delete(key);
    this.pending.set(key, remote);
    this.scheduleFlush();
    this.emit();
    return true;
  }

  /** Merge a record from a backup file: kept only if newer than ours, and queued for upload. */
  importRec(key: string, rec: Rec): boolean {
    const local = this.recs.get(key);
    if (local && !newer(rec, local)) return false;
    if (rec.u > this.lastU) this.lastU = rec.u;
    this.write(key, rec);
    return true;
  }

  markClean(key: string, sent: Rec) {
    const cur = this.recs.get(key);
    if (cur && cur.u === sent.u && cur.d === sent.d) { this.dirty.delete(key); this.base.delete(key); this.scheduleFlush(); }
  }

  /**
   * Another device's version that is older than our unpushed edit, and is not the version our edit
   * was made on, was written concurrently: ours will win the record, so keep theirs as a copy (once).
   */
  noteLoser(key: string, remote: Rec, local: Rec) {
    if (!this.dirty.has(key) || remote.d === this.device || remote.del || local.del) return;
    const s = sig(remote);
    if (this.base.get(key) === s) return;
    this.base.set(key, s);
    this.scheduleFlush();
    this.onConflict?.(key, remote, local, 'other device');
  }

  private scheduleFlush() {
    if (this.flushTimer) return;
    this.flushTimer = setTimeout(() => this.flush(), 150);
  }

  async flush() {
    if (this.flushTimer) { clearTimeout(this.flushTimer); this.flushTimer = null; }
    const batch = [...this.pending];
    this.pending.clear();
    const d = await db();
    const tx = d.transaction(['state', 'meta'], 'readwrite');
    const st = tx.objectStore('state');
    for (const [k, v] of batch) st.put(v, k);
    tx.objectStore('meta').put([...this.dirty], 'outbox');
    tx.objectStore('meta').put(Object.fromEntries([...this.base].filter(([k]) => this.dirty.has(k))), 'outboxBase');
    await tx.done;
  }

  // -------------------------------------------------------------- activity log
  /** Append an event to today's activity record for this device (one record per device per day). */
  log(k: string, id: string, tr?: string, v?: string) {
    const date = localDate();
    const key = `act:${date}:${this.device}`;
    const cur = this.get<any>(key);
    const ev: ActivityEvent = { t: Date.now(), k, id };
    if (tr) ev.tr = tr;
    if (v !== undefined) ev.v = v;
    const events = [...(cur?.events || []), ev].slice(-500);
    this.put(key, { date, events });
  }

  /** Reset in-memory state (tests, wipe). */
  clear() { this.recs.clear(); this.dirty.clear(); this.base.clear(); this.pending.clear(); this.lastU = 0; this.emit(true); }
}

export const store = new StateStore();

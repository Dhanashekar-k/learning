// Export, import and legacy migration. Backups contain progress only, never curriculum,
// so restoring a backup can never change course material, and a curriculum update can never reset progress.

import { store } from './store';
import { metaGet } from './idb';
import type { Rec } from './types';

export const BACKUP_KIND = 'study-platform-progress';
export const BACKUP_SCHEMA = 1;

export interface Backup { kind: string; schema: number; exportedAt: string; device: string; curriculumVersion?: string; records: Record<string, Rec> }

export async function makeBackup(): Promise<Backup> {
  await store.flush();
  const records: Record<string, Rec> = {};
  for (const [k, v] of store.recs) records[k] = v;
  return { kind: BACKUP_KIND, schema: BACKUP_SCHEMA, exportedAt: new Date().toISOString(), device: store.device,
    curriculumVersion: await metaGet('curriculumVersion'), records };
}

export function validateBackup(b: any): string[] {
  const e: string[] = [];
  if (!b || b.kind !== BACKUP_KIND) e.push('This is not a progress backup from this app.');
  else if (b.schema > BACKUP_SCHEMA) e.push(`Backup schema ${b.schema} is newer than this app (${BACKUP_SCHEMA}). Update the app first.`);
  else if (!b.records || typeof b.records !== 'object') e.push('The backup has no records.');
  else for (const [k, v] of Object.entries<any>(b.records)) {
    if (!/^[a-z]+:[^/]+$/.test(k)) { e.push(`Bad record key ${k}`); break; }
    if (typeof v?.u !== 'number' || typeof v?.d !== 'string') { e.push(`Record ${k} has no timestamp.`); break; }
  }
  return e;
}

/** Merge a backup: each record is kept if it is newer than this device's copy. Returns counts. */
export function restoreBackup(b: Backup) {
  let applied = 0, kept = 0;
  for (const [k, v] of Object.entries(b.records)) (store.importRec(k, migrateRecord(k, v, b.schema)) ? applied++ : kept++);
  return { applied, kept };
}

/** Versioned record migrations. schema 1 is current; add a step per future schema, never edit an old one. */
export function migrateRecord(key: string, rec: Rec, fromSchema: number): Rec {
  let r = { ...rec };
  if (fromSchema < 1) { /* no earlier schema existed */ }
  return r;
}

// ---------------------------------------------------------------- legacy trackers (one-time import)
export interface LegacyImport { kind: 'study-platform-legacy'; generatedAt: string; sources: string[]; records: { key: string; value: any; mode: 'if-absent' | 'merge-map' }[]; skipped: string[] }

export function applyLegacy(l: LegacyImport) {
  if (l?.kind !== 'study-platform-legacy') throw new Error('Not a legacy import file.');
  let applied = 0, skipped = 0;
  for (const { key, value, mode } of l.records) {
    const cur = store.get<any>(key);
    if (mode === 'if-absent') {
      if (cur) { skipped++; continue; }
      store.put(key, value); applied++;
    } else {
      // merge-map: combine map fields (checklists, trackStart) without overwriting existing entries
      const next: any = { ...(cur || {}) };
      for (const [f, v] of Object.entries<any>(value)) {
        if (v && typeof v === 'object' && !Array.isArray(v)) next[f] = { ...v, ...(cur?.[f] || {}) };
        else if (next[f] === undefined) next[f] = v;
      }
      store.put(key, next); applied++;
    }
  }
  store.put(`meta:legacy-${l.generatedAt.slice(0, 10)}`, { sources: l.sources, at: Date.now() });
  return { applied, skipped };
}

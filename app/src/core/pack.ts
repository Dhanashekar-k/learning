import { db, metaGet, metaSet } from './idb';
import type { Assessment, LibraryEntry, Module, Pack, Task, Topic, Track, Unit } from './types';

export const SUPPORTED_SCHEMA = 1;

/** In-memory indexes over a curriculum pack. Read-only. */
export class Curriculum {
  pack: Pack;
  tracks: Track[];
  track = new Map<string, Track>();
  module = new Map<string, Module>();
  unit = new Map<string, Unit>();
  topic = new Map<string, Topic>();
  task = new Map<string, Task>();
  lib = new Map<string, LibraryEntry>();
  assessment = new Map<string, Assessment>();
  modulesOf = new Map<string, Module[]>();
  unitsOf = new Map<string, Unit[]>();
  tasksOfUnit = new Map<string, Task[]>();
  tasksOfTrack = new Map<string, Task[]>();
  rank = new Map<string, number>(); // curriculum order of each task, for stable default sorting
  topicsByLib = new Map<string, string[]>();

  constructor(pack: Pack) {
    this.pack = pack;
    this.tracks = [...pack.tracks].sort((a, b) => a.order - b.order);
    for (const t of this.tracks) { this.track.set(t.id, t); this.modulesOf.set(t.id, []); this.unitsOf.set(t.id, []); this.tasksOfTrack.set(t.id, []); }
    for (const m of [...pack.modules].sort((a, b) => a.order - b.order)) { this.module.set(m.id, m); this.modulesOf.get(m.trackId)?.push(m); }
    const unitOrder = new Map<string, number>();
    for (const m of this.modulesOf.values()) for (const mm of m) mm.unitIds.forEach((u, i) => unitOrder.set(u, mm.order * 1000 + i));
    for (const u of [...pack.units].sort((a, b) => (unitOrder.get(a.id) ?? a.n) - (unitOrder.get(b.id) ?? b.n))) {
      this.unit.set(u.id, u); this.unitsOf.get(u.trackId)?.push(u); this.tasksOfUnit.set(u.id, []);
    }
    for (const t of pack.topics) this.topic.set(t.id, t);
    let r = 0;
    // tasks in curriculum order: track, unit order, topic task order
    for (const tr of this.tracks) for (const u of this.unitsOf.get(tr.id) || []) for (const tpId of u.topicIds) {
      const tp = this.topic.get(tpId);
      if (!tp) continue;
      for (const tid of tp.taskIds) this.rank.set(tid, r++);
    }
    for (const t of pack.tasks) {
      this.task.set(t.id, t);
      this.tasksOfUnit.get(t.unitId)?.push(t);
      this.tasksOfTrack.get(t.trackId)?.push(t);
      if (!this.rank.has(t.id)) this.rank.set(t.id, r++);
    }
    for (const arr of [...this.tasksOfUnit.values(), ...this.tasksOfTrack.values()]) arr.sort((a, b) => this.rank.get(a.id)! - this.rank.get(b.id)!);
    for (const l of pack.library) this.lib.set(l.id, l);
    for (const tp of pack.topics) for (const l of tp.libraryIds) {
      if (!this.topicsByLib.has(l)) this.topicsByLib.set(l, []);
      this.topicsByLib.get(l)!.push(tp.id);
    }
    for (const a of pack.assessments) this.assessment.set(a.id, a);
  }

  trackOf(id: string): Track | undefined {
    const x = this.task.get(id) || this.topic.get(id) || this.unit.get(id) || this.module.get(id) || this.lib.get(id) || this.assessment.get(id);
    return x ? this.track.get((x as any).trackId) : this.track.get(id);
  }
}

/** Structural checks on a pack before it is accepted. Returns a list of problems (empty = valid). */
export function validatePack(p: any): string[] {
  const errs: string[] = [];
  if (!p || typeof p !== 'object') return ['Not a JSON object.'];
  if (p.schema !== SUPPORTED_SCHEMA) errs.push(`Unsupported schema ${p.schema}; this app reads schema ${SUPPORTED_SCHEMA}.`);
  for (const k of ['tracks', 'modules', 'units', 'topics', 'tasks', 'library', 'assessments']) if (!Array.isArray(p[k])) errs.push(`Missing list "${k}".`);
  if (errs.length) return errs;
  const seen = new Set<string>();
  for (const k of ['tracks', 'modules', 'units', 'topics', 'tasks', 'library', 'assessments']) for (const o of p[k]) {
    if (!o || typeof o.id !== 'string' || !/^[a-z0-9][a-z0-9-]*$/.test(o.id)) { errs.push(`Bad id in ${k}: ${JSON.stringify(o?.id)}`); continue; }
    if (seen.has(o.id)) errs.push(`Duplicate id ${o.id}`);
    seen.add(o.id);
  }
  const tracks = new Set(p.tracks.map((t: any) => t.id));
  const units = new Set(p.units.map((t: any) => t.id));
  const topics = new Set(p.topics.map((t: any) => t.id));
  for (const t of p.tasks) {
    if (!tracks.has(t.trackId) || !units.has(t.unitId) || !topics.has(t.topicId)) errs.push(`Task ${t.id} points at a missing parent.`);
    if (typeof t.minutes !== 'number' || t.minutes < 0) errs.push(`Task ${t.id} has bad minutes.`);
  }
  if (typeof p.version !== 'string' || !p.version) errs.push('Missing version.');
  return errs.slice(0, 50);
}

// -------------------------------------------------------------- local persistence of the curriculum
export async function loadLocalPack(): Promise<Pack | null> {
  const p = await (await db()).get('curriculum', 'pack');
  return (p as Pack) || null;
}

/** Store a pack on this device: the index in one record, library texts one record each. */
export async function saveLocalPack(pack: Pack, onProgress?: (done: number, total: number) => void): Promise<void> {
  const { libraryText, ...index } = pack;
  const d = await db();
  await d.put('curriculum', index, 'pack');
  if (libraryText) {
    const ids = Object.keys(libraryText);
    const hashOf = new Map(pack.library.map((l) => [l.id, l.hash]));
    let done = 0;
    for (let i = 0; i < ids.length; i += 40) {
      const tx = d.transaction('library', 'readwrite');
      for (const id of ids.slice(i, i + 40)) tx.store.put({ text: libraryText[id], hash: hashOf.get(id) || '' }, id);
      await tx.done;
      done += Math.min(40, ids.length - i);
      onProgress?.(done, ids.length);
    }
  }
  await metaSet('curriculumVersion', pack.version);
}

export async function libraryText(id: string): Promise<string | null> {
  const r = await (await db()).get('library', id);
  return r ? (r as any).text : null;
}

export async function putLibraryText(id: string, text: string, hash: string) {
  await (await db()).put('library', { text, hash }, id);
}

/** Library ids cached on this device, with the content hash of each. */
export async function cachedLibraryIds(): Promise<Map<string, string>> {
  const d = await db();
  const out = new Map<string, string>();
  let c = await d.transaction('library').store.openCursor();
  while (c) { out.set(String(c.key), (c.value as any).hash); c = await c.continue(); }
  return out;
}

export async function localCurriculumVersion(): Promise<string | undefined> { return metaGet('curriculumVersion'); }

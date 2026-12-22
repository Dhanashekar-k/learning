import { store } from './store';
import { Curriculum, loadLocalPack, saveLocalPack, validatePack, libraryText } from './pack';
import { db } from './idb';
import { sync } from './sync';
import { addNote } from './progress';
import type { Pack, Rec } from './types';

type L = () => void;

/** Application-level state: the curriculum in memory, readiness, and change notification for the UI. */
class AppState {
  cur: Curriculum | null = null;
  ready = false;
  error = '';
  version = 0;
  private ls = new Set<L>();
  subscribe(f: L) { this.ls.add(f); return () => this.ls.delete(f); }
  emit() { this.version++; this.ls.forEach((f) => f()); }

  async init() {
    try {
      await store.load();
      const p = await loadLocalPack();
      if (p) this.cur = new Curriculum(p);
      store.onConflict = (key, loser, winner, which) => this.keepConflict(key, loser, winner, which);
      sync.localCurriculumVersion = () => this.cur?.pack.version;
      sync.localPackForUpload = () => this.fullPack();
      sync.onCurriculum = (pack) => { this.cur = new Curriculum(pack); this.emit(); };
      this.ready = true;
      this.emit();
      sync.init().catch((e) => console.error('sync init', e));
    } catch (e: any) {
      this.error = String(e?.message || e);
      this.ready = true;
      this.emit();
    }
  }

  /**
   * Two devices edited the same text while apart. The newer edit wins the record; the other version
   * is kept as a note so nothing typed is lost. Statuses and toggles have no text and just take the winner.
   */
  keepConflict(key: string, loser: Rec, winner: Rec, which: 'this device' | 'other device') {
    if (key.startsWith('note:') && loser.md && loser.md !== winner.md && !String(loser.title || '').startsWith('Conflicted copy')) {
      addNote({ md: loser.md, title: `Conflicted copy: ${loser.title || 'note'} (${which})`, trackId: loser.trackId, target: loser.target });
    } else if (key.startsWith('answer:') && loser.text && loser.text !== winner.text) {
      addNote({ md: loser.text, title: `Conflicted copy of your answer ${key.slice(7)} (${which})` });
    } else if (key.startsWith('doubt:') && ((loser.answer && loser.answer !== winner.answer) || loser.text !== winner.text)) {
      addNote({ md: `${loser.text}${loser.answer ? '\n\n---\n\n' + loser.answer : ''}`, title: `Conflicted copy of a question (${which})`, trackId: loser.trackId });
    } else if (key.startsWith('attempt:') && (loser.code !== winner.code || loser.approach !== winner.approach)) {
      addNote({ md: '```python\n' + (loser.code || '') + '\n```\n\n' + (loser.approach || ''), title: `Conflicted copy of attempt ${key.slice(8)} (${which})` });
    }
  }

  async fullPack(): Promise<Pack | null> {
    if (!this.cur) return null;
    const libraryText_: Record<string, string> = {};
    for (const l of this.cur.pack.library) { const t = await libraryText(l.id); if (t !== null) libraryText_[l.id] = t; }
    return { ...this.cur.pack, libraryText: libraryText_ };
  }

  /** Install a curriculum pack from a file the learner chose. Progress is untouched. */
  async installPack(pack: Pack, onProgress?: (msg: string) => void): Promise<string[]> {
    const errs = validatePack(pack);
    if (errs.length) return errs;
    if (this.cur && pack.generatedAt < this.cur.pack.generatedAt) {
      // allowed, but say so: an older pack hides newer material (progress is kept either way)
      onProgress?.('Note: this pack is older than the one installed.');
    }
    await saveLocalPack(pack, (d, t) => onProgress?.(`Saving library on this device: ${d} of ${t}`));
    this.cur = new Curriculum({ ...pack, libraryText: undefined });
    this.emit();
    if (sync.status.user) await sync.uploadCurriculum(pack, onProgress);
    return [];
  }
}

export const app = new AppState();
export { db };

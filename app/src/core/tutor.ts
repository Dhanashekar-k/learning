// The Claude tutor: a private claude.ai page where each lesson has its own saved chats with Claude,
// running on the learner's Claude plan (no API key). This app links to it by lesson id and can import
// a download of its chats as answered questions, so they are also available offline here.
import type { Curriculum } from './pack';
import type { DoubtState } from './types';
import { store } from './store';
import { k } from './progress';

export const TUTOR_URL = 'https://claude.ai/artifact/DG94YLKhj7afVvgaQBcykS';
export const tutorBase = () => ((store.get<any>(k.settings)?.tutorUrl as string) || TUTOR_URL).replace(/#.*$/, '');
/** The tutor opened at one lesson: a study page, a task or a whole day or week. */
export const tutorLink = (id?: string) => tutorBase() + (id ? '#' + id : '');

interface ExportMsg { r: 'u' | 'a'; t: string; ts?: number }
interface ExportThread { id: string; lesson: string; track?: string; title?: string; msgs: ExportMsg[] }

/** Each question in a downloaded tutor chat becomes an answered question here, attached to its lesson.
 * Importing the same file again changes nothing; a newer download updates answers that changed. */
export function importTutorExport(cur: Curriculum, data: any) {
  if (data?.kind !== 'claude-tutor-export' || !Array.isArray(data.threads)) throw new Error('This is not a download from the Claude tutor.');
  let added = 0, updated = 0, same = 0;
  for (const t of data.threads as ExportThread[]) {
    if (!t?.id || !Array.isArray(t.msgs)) continue;
    const type = cur.task.has(t.lesson) ? 'task' : cur.topic.has(t.lesson) ? 'topic' : cur.unit.has(t.lesson) ? 'unit' : null;
    const trackId = t.track || (type === 'task' ? cur.task.get(t.lesson)!.trackId : type === 'topic' ? cur.topic.get(t.lesson)!.trackId : type === 'unit' ? cur.unit.get(t.lesson)!.trackId : undefined);
    t.msgs.forEach((m, i) => {
      if (m?.r !== 'u' || typeof m.t !== 'string') return;
      const next = t.msgs[i + 1];
      const answer = next?.r === 'a' && typeof next.t === 'string' ? next.t : undefined;
      const id = `tutor-${String(t.id).replace(/[^A-Za-z0-9_-]/g, '')}-${i}`;
      const prev = store.get<DoubtState>(k.doubt(id));
      if (prev) {
        if (answer && prev.answer !== answer) { store.put(k.doubt(id), { answer, status: prev.status === 'resolved' ? 'resolved' : 'answered' }); updated++; } else same++;
        return;
      }
      store.set(k.doubt(id), { text: m.t, trackId, ...(type ? { target: { type, id: t.lesson } } : {}), status: answer ? 'answered' : 'open', ...(answer ? { answer } : {}), createdAt: m.ts || Date.now(), source: 'tutor' } as any);
      added++;
    });
  }
  return { added, updated, same };
}

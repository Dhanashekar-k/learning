// Curriculum pack (read-only material) and progress state (the learner's own data).
// The two never share documents: a curriculum update cannot touch progress.

export type Origin = 'original' | 'new' | 'adapted';

export interface Track {
  id: string; name: string; short: string; color: string; icon?: string; order: number;
  description: string; unitLabel: 'Week' | 'Day'; origin: Origin;
  nominal: { weeklyHours: number; note: string; units?: number; requiredHours?: number; allHours?: number };
  sources?: string[]; methodDocId?: string;
  intro?: { goal?: string; compute?: string };
  roles?: { id: string; name: string; hint: string }[];
  kinds?: Record<string, string>;
  topics?: { id: string; name: string }[];
  stats?: Record<string, number>;
}
export interface Module {
  id: string; trackId: string; order: number; title: string; summary: string; gate?: string; span?: string;
  unitIds: string[]; origin: Origin;
}
export interface ChecklistItem { id: string; text: string; detail?: string; minutes?: number }
export interface Unit {
  id: string; trackId: string; moduleId: string; n: number; label: string; title: string;
  goal?: string; why?: string; note?: string; gate?: string; kind?: string; nominalDates?: string; covers?: string; absorbs?: string;
  topicIds: string[]; checklist: ChecklistItem[]; checklistTitle?: string;
  sims?: { kind: string; label: string; minutes: number }[]; origin: Origin;
}
export interface Section { kind: string; title: string; md: string }
export interface Ref { title: string; url?: string; source?: string; note?: string }
export interface Question { id: string; q: string; a: string; area?: string; legacyId?: string; from?: string; key?: boolean }
export interface Lesson { derive?: string; idea?: string; invariant?: string; cues?: string[]; switch?: string[]; traps?: string[]; ref?: string; refId?: string }
export interface Topic {
  id: string; trackId: string; unitId: string; title: string; origin: Origin;
  objectives: string[]; prerequisites: string[]; related: string[];
  sections: Section[]; mistakes: { text: string; counterexample?: string }[]; refs: Ref[];
  checklist: ChecklistItem[]; taskIds: string[]; libraryIds: string[];
  questions?: Question[]; lesson?: Lesson | null; dsaTopic?: string | null;
}
export interface Task {
  id: string; trackId: string; unitId: string; topicId: string; title: string; type: string; group: string;
  minutes: number; required: boolean; origin: Origin;
  url?: string; source?: string; detail?: string; check?: string; answer?: string;
  difficulty?: 'Easy' | 'Medium' | 'Hard' | string; priority?: string;
  steps?: string[]; tags?: string[]; subtasks?: { id: string; title: string }[];
  links?: { label: string; url: string }[];
  meta?: Record<string, any>;
}
export interface LibraryEntry {
  id: string; trackId: string; title: string; kind: 'markdown' | 'code' | 'csv' | 'text'; bytes: number; hash: string;
  origin: Origin; path: string; topicIds: string[]; group: string; description?: string;
  /** A DSA model loop or solutions document: hidden until this problem task has a logged attempt. */
  lockedBy?: string;
}
export interface Assessment {
  id: string; trackId: string; unitId?: string; kind: string; title: string; origin: Origin;
  questions?: Question[]; taskIds?: string[]; note?: string; cycle?: 'test' | 'opening';
}
export interface Pack {
  schema: number; version: string; contentHash: string; generatedAt: string;
  tracks: Track[]; modules: Module[]; units: Unit[]; topics: Topic[]; tasks: Task[];
  library: LibraryEntry[]; assessments: Assessment[];
  libraryText?: Record<string, string>;
}

// ----------------------------------------------------------------- progress state
// Every record lives under a key "<kind>:<id>". Records are replaced whole and resolved last-writer-wins
// on (u, d): u is a hybrid timestamp in ms, d the writing device. Deletions are tombstones (del: 1).

export type Status = 'backlog' | 'todo' | 'inprogress' | 'revision' | 'done';
export const STATUSES: Status[] = ['backlog', 'todo', 'inprogress', 'revision', 'done'];
export const STATUS_LABEL: Record<Status, string> = {
  backlog: 'Backlog', todo: 'To Do', inprogress: 'In Progress', revision: 'Revision', done: 'Completed',
};

export interface Rec { u: number; d: string; del?: 1; [k: string]: any }

export interface TaskState extends Rec {
  status?: Status; order?: number; priority?: 'High' | 'Medium' | 'Low';
  tags?: string[]; bookmarked?: boolean; subtasks?: Record<string, boolean>; steps?: Record<string, boolean>;
  effort?: number; startedAt?: number; completedAt?: number; reviewOn?: string; statusAt?: number;
}
export interface TopicState extends Rec { bookmarked?: boolean; revision?: boolean; reviewOn?: string; checklist?: Record<string, boolean> }
export interface UnitState extends Rec { checklist?: Record<string, boolean>; startedAt?: string; doneAt?: string }
export interface AnswerState extends Rec { text?: string; selfScore?: 0 | 1 | 2; revealed?: boolean }
export interface NoteState extends Rec {
  md: string; title?: string; trackId?: string; target?: { type: 'task' | 'topic' | 'unit' | 'library' | 'track'; id: string };
  createdAt: number;
}
export interface AttemptState extends Rec {
  taskId: string; t: number; review: boolean; prior?: 'new' | 'seen' | 'known'; hint: number;
  result: 'ac' | 'partial' | 'fail'; explain: boolean; minutes: number; tags: string[];
  approach?: string; why?: string; code?: string; feedback?: string;
}
export interface TimeLogState extends Rec { targetId: string; trackId: string; minutes: number; date: string; note?: string; startedAt?: number }
export interface CustomTaskState extends Rec {
  title: string; trackId: string; unitId?: string; topicId?: string; type: string; minutes: number; detail?: string;
  difficulty?: string; createdAt: number;
}
export interface LibState extends Rec { bookmarked?: boolean; revision?: boolean }
/** A question or doubt you saved, with the answer you pasted back from Claude. */
export interface DoubtState extends Rec {
  text: string; trackId?: string; target?: { type: 'task' | 'topic' | 'unit' | 'library' | 'track' | 'question'; id: string };
  status: 'open' | 'answered' | 'resolved'; answer?: string; createdAt: number; askedAt?: number;
}
export interface ActivityEvent { t: number; k: string; id: string; tr?: string; v?: string }
export interface ActivityState extends Rec { date: string; events: ActivityEvent[] }
export interface Settings extends Rec {
  theme?: 'sky' | 'system' | 'dawn' | 'day' | 'dusk' | 'night' | 'light' | 'dark'; weeklyRefHours?: number; name?: string; starfield?: 'calm' | 'still'; sidebarCollapsed?: boolean;
  askTarget?: 'web' | 'desktop' | 'copy'; askModel?: string; tutorUrl?: string;
  trackStart?: Record<string, string>; hiddenTracks?: string[];
}

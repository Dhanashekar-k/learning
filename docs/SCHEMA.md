# Data schema

There are two kinds of data, and they never share a record:

- **Curriculum** (read-only material): tracks, modules, units, topics, tasks, library documents and
  assessments. Built by `curriculum/build_pack.py` into one *pack*. Replacing the pack never touches
  progress.
- **Progress** (your own data): statuses, notes, answers, attempts, time logs, custom tasks,
  bookmarks, settings and the activity log. Keyed by the stable ids of curriculum items.

Types are defined in `app/src/core/types.ts`.

## Curriculum pack (`pack.json`, schema 1)

```
Pack { schema, version, contentHash, generatedAt, tracks[], modules[], units[], topics[], tasks[],
       library[], assessments[], libraryText{id: text} }
```

Hierarchy: **Track > Module > Unit (a Week or a Day) > Topic > Task > Subtask/step.** Every task
belongs to exactly one unit and one topic; the builder fails if any id is duplicated or any reference
points nowhere.

| Entity | Key fields |
|---|---|
| Track | `id` (`llm`, `dsa`, `fin`, `sd`, `hld`), `name`, `unitLabel` (Week/Day), `nominal.weeklyHours` (the pace the material was written at; informational), `methodDocId` |
| Module | `id`, `trackId`, `order`, `title`, `summary`, `gate`, `unitIds[]` |
| Unit | `id` (`sd-d08`, `fin-w15`, `llm-w07`), `n`, `title`, `goal`, `why`, `gate`, `topicIds[]`, `checklist[]` |
| Topic | the study page: `objectives[]`, `prerequisites[]` and `related[]` (topic or unit ids; shown, never locked), `sections[]` (`kind`, `title`, `md`), `questions[]` (`q`, model answer `a`), `mistakes[]` (with counterexamples), `refs[]`, `checklist[]`, `taskIds[]`, `libraryIds[]` |
| Task | `id`, `trackId`, `unitId`, `topicId`, `title`, `type` (read, build, design, quiz, drill, problem, …), `group`, `minutes`, `required`, `steps[]`, `check` (done-when), `answer` (model answer), `url`, `difficulty`, `tags[]`, `subtasks[]`, `meta` |
| LibraryEntry | `id` (`lib-…`), `title`, `kind` (markdown, code, csv, text), `bytes`, `hash` (sha256 prefix of the text), `topicIds[]`; the text itself is in `libraryText` |
| Assessment | `id`, `trackId`, `unitId`, `kind` (diagnostic, test, checkpoint), `questions[]`, `taskIds[]` |

Every entity carries `origin`: `original` (carried over word for word from your trackers or files),
`adapted` (original content restructured), or `new` (written for this platform). The app shows a
small **Original** or **New** label.

`version` is `YYYY.MM.DD-<contentHash>`; devices compare it to decide whether to download the
curriculum, and compare each library `hash` to download only changed documents.

### Id rules (what keeps progress attached)

- LLM tasks keep the ids of the 52-week plan, prefixed: `llm-<legacy id>`.
- DSA tasks keep the DSA 40 tracker's ids: `dsa-p<LeetCode number>` for problems, `dsa-d<nn>-…` for day blocks.
- Finance Week 1 keeps the journal's ids (`fin-w01-a1`, …); diagnostic questions are `fin-w01-diag-<id>`
  with the journal's id (`g1`…`c2`) kept as `legacyId`.
- New tracks derive ids from position: `{unit}-{type}{index}`, e.g. `sd-d08-read1`. When editing a
  source file, append new tasks at the end of a unit's list, or give a task an explicit id
  (CURRICULUM.md), so existing ids do not shift.

## Progress records

Every record is stored under a key `<kind>:<id>` and carries:

- `u`: a hybrid timestamp in ms (wall clock, never lower than any timestamp the device has seen);
- `d`: the id of the device that wrote it;
- `del: 1` when deleted (a tombstone, so the deletion syncs).

| Key | Fields |
|---|---|
| `task:<taskId>` | `status` (backlog, todo, inprogress, revision, done), `order` (position in a board column), `priority`, `tags[]`, `bookmarked`, `subtasks{}`, `steps{}`, `effort`, `startedAt`, `completedAt`, `statusAt`, `reviewOn` |
| `topic:<topicId>` | `bookmarked`, `revision`, `reviewOn`, `checklist{}` |
| `unit:<unitId>` | `checklist{}`, `startedAt`, `doneAt` (set only when you mark the unit done) |
| `answer:<questionId>` | `text`, `selfScore` (0 missed, 1 partly, 2 got it: always set by you), `revealed` |
| `note:<id>` | `md`, `title`, `trackId`, `target` {type, id}, `createdAt` |
| `attempt:<id>` | DSA attempt: `taskId`, `t`, `review`, `prior`, `hint` (level 0–5), `result`, `explain`, `minutes`, `tags[]`, `approach`, `why`, `code`, `feedback` |
| `time:<id>` | `targetId`, `trackId`, `minutes`, `date`, `note` |
| `custom:x-<id>` | a task you added: `title`, `trackId`, `unitId`, `topicId`, `type`, `minutes`, `detail` |
| `lib:<libId>` | `bookmarked`, `revision` |
| `act:<date>:<device>` | the activity log for one local date on one device: `events[]` {`t`, `k`, `id`, `tr`, `v`} |
| `settings:main` | `theme`, `weeklyRefHours`, `sidebarCollapsed`, `trackStart{}`, `hiddenTracks[]` |

A task with no record is in **Backlog**. Opening a page writes nothing: viewing is never progress.

### Merging

Records are whole values resolved **last writer wins** on `(u, d)`. When two devices edit the same
note, answer or DSA attempt while apart, the newer edit wins the record and the other version is kept
as a separate note titled "Conflicted copy …", so nothing typed is lost. Statuses and toggles simply
take the newer value. Activity records are per device, so two devices never overwrite each other's
log.

## Analytics (exact definitions)

- **Percent complete** of a unit, module, track or everything
  = minutes of *required* tasks with status Completed ÷ minutes of all *required* tasks in it.
  Each task belongs to exactly one unit, so the overall figure equals the minute-weighted sum of
  the tracks; nothing is counted twice.
- **Optional tasks** (marked "optional" in the material) and **your custom tasks** are counted
  separately and never change the percentage.
- **Task counts** (e.g. "12/288 tasks") count required tasks only.
- **In progress** and **Revision** are counts of tasks currently in those columns.
- **Activity** counts events you caused (status changes, units marked done or reopened, first
  answers written, DSA attempts, notes, time logged), per local date, across devices. Opening a page is not an event.
- **Assessments:** answered = questions with non-empty answer text; score = the average of the
  self-marks you gave (0, 1 or 2). The app never grades an answer.
- **DSA readout** (level, checkpoints, re-solve suggestions) follows the DSA 40 method exactly; see
  the method document in the library. Suggestions are never turned into due dates.
- **Logged time** is only what you enter; nothing is inferred from time spent on a page.

## Cloud layout (Firestore)

```
users/{uid}/state/{key}             one progress record + su (server time of the write)
users/{uid}/curriculum/manifest     { version, schema, chunks, libHashes{id: hash}, uploadedAt }
users/{uid}/curriculum/chunk-NNN    the pack index as JSON text, in 700 KB pieces
users/{uid}/library/{libId}         { text, hash }
```

Security rules (`firebase/firestore.rules`) allow only the owner account, only under its own
`users/{uid}`, validate key shapes and require `su == request.time`, and forbid deleting progress.

## Backup file

```
{ kind: "study-platform-progress", schema: 1, exportedAt, device, curriculumVersion, records: { key: record } }
```

Holds progress only, never the curriculum. Restoring merges record by record (newer wins), so it is
safe to restore an old backup onto a device with newer work.

## Migrations

`BACKUP_SCHEMA` and `migrateRecord()` in `app/src/core/backup.ts` version the progress format; the
IndexedDB database is versioned in `app/src/core/idb.ts`. A future format change adds a migration
step for the new version and never edits an old one. The curriculum pack has its own `schema`
number, checked by `validatePack()`.

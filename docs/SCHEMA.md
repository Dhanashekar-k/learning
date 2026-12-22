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
  DSA 50 inserted ten new days after Day 35, so the original Days 36–40 are now Days 46–50: their problems keep
  `dsa-p<number>`, their day-level ids (`dsa-d46-…`) were renumbered (no progress existed there).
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
| `doubt:<id>` | a question you saved: `text`, `trackId`, `target` {type, id}, `status` (open, answered, resolved), `answer` (pasted back from Claude), `createdAt`, `askedAt` |
| `act:<date>:<device>` | the activity log for one local date on one device: `events[]` {`t`, `k`, `id`, `tr`, `v`} |
| `settings:main` | `theme`, `sidebarCollapsed`, `trackStart{}` (optional start date per track, reference only), `askTarget` (web, desktop, copy), `askModel`, `hiddenTracks[]` |

A task with no record is in **Backlog**. Opening a page writes nothing: viewing is never progress.

### Merging

Records are whole values resolved **last writer wins** on `(u, d)`. When two devices edit the same
note, answer, question or DSA attempt while apart, the newer edit wins the record and the other version is kept
as a separate note titled "Conflicted copy …", so nothing typed is lost. Statuses and toggles simply
take the newer value. Activity records are per device, so two devices never overwrite each other's
log.

## Analytics (exact definitions)

- **Curriculum days and weeks are amounts of material, not dates.** A unit (day or week) counts as done in
  proportion to the estimated minutes of its required tasks that are Completed:
  `unit fraction = completed required minutes ÷ required minutes of the unit`.
  Half of Day 1's required work is 0.5 days, whenever it happens; days without study change nothing.
- **Completed** (days or weeks) = sum of unit fractions. **Remaining** = total units − completed.
- **Completion %** of a track = completed units ÷ total units.
- **Content remaining** = estimated minutes of required tasks not yet Completed (also shown including optional).
- **Hours studied** = minutes recorded by task timers plus minutes you logged by hand.
- **Started** = the start date you set on the track page, or else the date of your first activity in the track.
  **Calendar time since start** = days from that date to today, inclusive. **Original target duration** = the number of
  units (× 7 days for weekly tracks). **Original target date** = start + duration − 1. All three are information only:
  no task is ever moved, compressed, extended or marked overdue.
- **Required work %** (task tables and the overall figure across tracks) = minutes of Completed required tasks ÷ minutes
  of all required tasks in the scope. Each task belongs to exactly one unit, so module, track and overall figures nest
  without double counting; overall sums minutes because days and weeks cannot be added across tracks.
- **Optional tasks** and **your custom tasks** are counted separately and never change either percentage.
- **Activity** counts events you caused (status changes, units marked done or reopened, first answers written, DSA
  attempts, notes, questions, time logged), per local date, across devices. Opening a page is not an event.
- **Assessments:** answered = questions with non-empty answer text; score = the average of the self-marks you gave
  (0, 1 or 2). The app never grades an answer.
- **DSA readout** (level, checkpoints on Days 1, 7, 14, 21, 28, 35, 45 and the final Day 50, re-solve suggestions)
  follows the DSA 40 method; see the method document in the library. Suggestions are never turned into due dates.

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

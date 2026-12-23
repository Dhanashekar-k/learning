# Architecture

```
        curriculum/sources ──build_pack.py──▶ pack.json (private)
                                                 │ imported once in Settings
                                                 ▼
 ┌──────────────── PWA (each device) ────────────────┐        ┌──── Firebase (your project) ────┐
 │ UI views (Preact)                                  │        │ Hosting: the app's static files │
 │   │ read                       │ write              │        │ Auth: your account               │
 │ Curriculum (in memory)   StateStore (in memory)    │◀──────▶│ Firestore users/{uid}/           │
 │   ▲ IndexedDB curriculum,   ▲ IndexedDB state,     │  sync  │   state/*   progress records     │
 │   │ library                 │ outbox               │ engine │   curriculum/* the pack index    │
 │ Service worker: app shell, offline, updates        │        │   library/*  documents           │
 └────────────────────────────────────────────────────┘        └──────────────────────────────────┘
```

## Pieces

- **App** (`app/`): Vite, Preact and TypeScript. Markdown through `marked` and DOMPurify, math through
  KaTeX, code highlighting through highlight.js. No server code.
- **Curriculum** (`src/core/pack.ts`): the pack is validated, stored in IndexedDB (library text
  separately), and indexed in memory (maps from id to track, module, unit, topic, task).
- **StateStore** (`src/core/store.ts`): every progress record in memory, written through to
  IndexedDB, with an outbox of keys not yet uploaded. Records carry a hybrid timestamp and the device
  id; see SCHEMA.md for merging.
- **Sync engine** (`src/core/sync.ts`): loaded only when Firebase is configured and you are signed
  in (the Firebase SDK is a separate, lazily loaded chunk).
  - *Push:* outbox keys in Firestore transactions of 25; a record is written only if the cloud copy is
    not newer.
  - *Pull:* a live query on `state` where the server write time is at or after the last one seen.
  - *Concurrent edits:* each unpushed edit remembers which version it was made on; if another
    device's different version arrives, the newer one wins and, for notes, answers and attempts, the
    other is saved as a "Conflicted copy" note.
  - *Curriculum:* when the cloud has no curriculum, the device that has one uploads it; when the
    version differs, devices download it; library documents are compared by hash.
  - *Errors never stop sync for good:* a failed listener (Firestore detaches it) is restarted after a delay, and
    failed uploads are retried, following `retryPolicy`: quota errors every 30 minutes, permission errors with slow
    backoff, everything else with backoff from 1 to 15 minutes. Coming back online or bringing the app to the
    foreground resumes at once (unless a quota or permission hold is active); "Sync now" clears holds.
  - Firestore runs with an in-memory cache; persistence across reloads and offline periods comes from
    the app's own IndexedDB copy and outbox.
- **Service worker** (vite-plugin-pwa, Workbox): precaches the app shell (about 2.7 MB) so the app
  starts offline. Curriculum and progress are in IndexedDB, not in the service worker cache.

## Asking Claude, without depending on it

The curriculum pack holds every lesson, exercise, question, model answer and assessment; the app never generates
content. Asking is for doubts, explanations, hints and reviews. `src/core/ask.ts` builds a prompt from fixed parts:
per-track tutoring rules (the DSA 40 coaching rules, condensed, for DSA), your feedback preferences, the relevant
course material (the study page, the task, the day's lesson card, your attempt), and your request. `src/ui/ask.tsx`
copies it and opens `https://claude.ai/new?q=…` (or `claude://claude.ai/new?q=…` for the desktop app; prompts over
about 12,000 characters open an empty chat to paste into). The model is chosen in Claude's menu (Claude Opus 4.8,
High effort); a link cannot set it. Questions you save (`doubt:` records) keep the answer you paste back.

### The Claude tutor (`tutor/`)

A single page kept as a private artifact in your Claude account (see docs/TUTOR.md). The app links to it as
`<tutor link>#<lesson id>` (a study page, a task or a day/week). The page reads `lessons.json`, built from the pack by
`app/scripts/tutor-data.ts` with the same prompt code (`src/core/prompts.ts`), asks Claude through the page's `sample`
capability (the viewer's own Claude plan, Opus 4.8 at high effort by name, falling back to the most capable model the
plan allows and saying so), and saves chats in the page's per-user database (`data/users/<you>/<thread>` plus
`chunks/<n>` of at most about 180 KB each). Claude's answers are Markdown, sanitized with DOMPurify, shown in a shadow
root, with KaTeX maths and highlighted code. Download all chats gives a JSON file that Settings imports as answered
questions (`tutor-<thread>-<n>` ids, so re-importing adds nothing).

## Study timer

`src/ui/timer.tsx` keeps one running timer per device (in localStorage, so it survives reloads). Stopping it writes a
time log to the task, which syncs; DSA problems start a countdown at their time limit.

## Updates

A new deploy produces a new service worker. The app notices it and shows **Update available**;
nothing changes until you choose **Reload**. The data in IndexedDB and Firestore is independent of
the app version; when a future version changes the progress format, it ships a numbered migration
(SCHEMA.md, "Migrations").

## Security and privacy

- No secrets in the client: the Firebase web config only names the project. Access is enforced by
  Authentication plus `firebase/firestore.rules` (owner list, own folder only, no deletes of
  progress, key and field validation). The rules are tested against the Firestore emulator.
- The deployed app contains no curriculum and no personal data. Hosting sends `noindex` and
  hardening headers (`firebase/firebase.json`).
- The app makes no network requests except to Firebase (and the links you open yourself). It loads
  no fonts, scripts or analytics from other sites.

## Freedom of study (how it is enforced in code)

- No code path changes a task's status, position or dates except your own action: dragging a card,
  the status buttons, or an import or restore you start. Ticking a step or a checklist item ticks only
  that item; marking a unit done does not change its tasks.
- There are no due dates. DSA review spacing from the original method appears as "suggested
  re-solve" text only. Original target dates are computed from your start date for reference and never move content.
- Progress is measured only by completed work: a curriculum day counts by the share of its required minutes completed.
- Prerequisites are shown with "nothing is locked"; every page is reachable from the sidebar,
  search, roadmaps and links.
- No streaks, reminders, notifications or penalties exist.

# Testing

All results below are from runs on 2026-12-22 and 2026-12-23 (latest: the Claude tutor) in a Linux cloud workspace (headless Chromium through
Playwright, the Firebase emulators from firebase-tools 14 on Java 21).

| Suite | Command | Result |
|---|---|---|
| Curriculum build and validation | `cd curriculum && python3 build_pack.py` | 0 errors, 0 warnings |
| Type check (app and tests) | `cd app && npm run typecheck` | clean |
| Unit tests (store, merging, concurrent edits, pack validation incl. DSA 50 / 13-week finance / 50-day design, analytics, fractional curriculum days, start dates, sync retry policy, DSA method, backups, legacy import) | `cd app && npx vitest run` | 26 passed |
| Security rules against the Firestore emulator | `cd app && npm run test:rules` | 5 passed |
| Browser tests, local mode | `cd app && npm run build && npm run preview` then `python3 tests/e2e.py` | 96 passed (Dec 28) |
| Two-device sync against the Auth and Firestore emulators | see below | 17 passed |
| Curriculum upload from GitHub (`firebase/upload-curriculum.mjs`) against the same emulators: newer pack reaches a signed-in device and a new one, only changed library documents re-sent, re-runs change nothing, older packs never replace newer | as for the sync test, then `python3 tests/e2e_curriculum_upload.py` | 11 passed |
| DSA model loops and solutions: every approach in each `solutions.md` against its brute force (300+ random small inputs, hand-picked edge cases), `loop.md`'s adversarial tests, timing at the maximum constraint size, on Python 3.14 (LeetCode's version) | `python3 curriculum/tools/check_solutions.py --block 1 --block 2 --block 3 --block 4 --block 5 --block 6 --block 7 --require`, then `--block 1 --block 2 --block 3 --block 4 --block 5 --block 6 --block 7 --optional --require` (or `--all`) | 391 of 391 required and 315 of 315 optional passed (Dec 27) |
| Claude tutor page, with a stand-in for Claude and its database | `python3 -m http.server 4180 --directory tutor` then `cd app && python3 tests/tutor_e2e.py` | 20 passed |

## What the browser tests cover (`app/tests/e2e.py`)

First run and pack import; 27 routes render with no console errors (including new DSA, HLD and finance pages);
the track page's "Where you are" panel shows every measure and a fractional day after part of Day 1 is completed;
a question saved on a study page, Ask Claude copying a self-contained prompt that carries the page's material, an
answer pasted back and shown on the Questions page; the study timer surviving a reload and logging 25 minutes to its
task; KaTeX math and code copy
buttons; status change from the task drawer and persistence across reload; drag and drop on the
board with a mouse; answers, self-marks and notes saved; a DSA attempt logged and classified as in
the original method; legacy import (finance ticks and all 20 diagnostic answers); backup export
(progress only) and restore into a fresh browser; the app starting with the network off (service
worker), library documents readable offline, and progress changed offline; iPhone 14 emulation with
no horizontal overflow, the menu, and a touch long-press drag; iPad Pro 11 emulation in dark mode.
Model 7-step loop and Solutions (Dec 27): both buttons disabled with "Log an attempt first" before an attempt;
the two documents absent from the library list and from title and in-document search; a locked document opened by its
address shows only the lock notice; after an attempt both open separately (the loop without code, the solutions with
code) and appear in the library.
Lesson cards (Dec 28): a lesson-card task's drawer links to its study page; a revealed card links its reference file to
the library document (no bare path), or, when the day has no reference file, links the day's notes from the library;
Day 2's lesson task carries its own title.
Screenshots are written to `shots/e2e/`.

## What the sync test covers (`app/tests/e2e_sync.py`)

Two separate browser profiles act as two devices against the emulators:

- a stranger who creates an account is refused by the rules;
- the owner signs in on device A; the curriculum uploads; device B signs in and downloads the
  curriculum and all 292 library documents;
- a status change on A appears on B without a reload;
- B goes offline, changes a status (shown as queued), reconnects, and the change reaches A;
- both devices edit the same note while offline; after reconnecting they agree on one version and
  the other is kept as a "Conflicted copy" note;
- the cloud refuses writes (rules switched to deny-all, standing in for a used-up quota or a rules mistake): the
  change stays queued on the device, the sync pill reports it, and after the cloud recovers "Sync now" uploads it and
  the other device receives it;
- B's sign-in survives a reload.

A real Spark quota cannot be exhausted on purpose in the emulator; the quota path uses the same code with a 30-minute
retry (unit-tested in the retry policy).

To run it:

```bash
cd app
VITE_FB_API_KEY=fake VITE_FB_PROJECT_ID=demo-study VITE_FB_AUTH_DOMAIN=demo-study.firebaseapp.com \
  VITE_FB_APP_ID=1:1:web:1 VITE_FB_EMULATOR=1 npx vite build --outDir dist-emu
(cd ../firebase && npx -y firebase-tools@14 emulators:start --only auth,firestore --project demo-study) &
npx vite preview --outDir dist-emu --port 4174 &
BASE=http://localhost:4174/ python3 tests/e2e_sync.py
```

(firebase-tools 16 needs Java 25; version 14 works with Java 21.)

## Bugs the tests found and fixed

- Two devices editing the same note while offline: the older edit was overwritten on both devices
  with no copy kept. Fixed by tracking the version each local edit was based on (SCHEMA.md,
  "Merging"); covered by a unit test and the sync test.
- Several smaller ones during development (a hidden menu button showing on desktop, plain text
  wrongly highlighted as code, a hooks-order error in the task drawer).

## Not verified here (needs your devices or your Firebase project)

- Real iPhone and iPad hardware: Safari's Add to Home Screen, storage behaviour, touch drag with a
  real finger, the on-screen keyboard. Emulation in Chromium covers layout and touch events, not
  WebKit itself.
- Safari on macOS.
- The real Firebase project: deploy, the production rules, Google sign-in (the emulator test used
  email and password), and quotas.
- Links: in the first build, the 8 least certain of 113 new-track links were fetched and matched; for the 50-day
  design tracks, six System Design School pages were fetched (all exist; two of them, consistency models and message
  queue, are thin overviews, and the Google Maps solution asks for a free account to read all of it). The other new
  links were not opened from here: 293 unique URLs in new content, of which 108 are LeetCode problem pages built from
  the problem number and title (the generator checks numbers against DSA 40, not against LeetCode itself).
- Opening a prefilled chat with `claude.ai/new?q=` on the web, and `claude://` on the Mac: the prompt is always
  copied first, so pasting works even where prefilling does not. The LLM and DSA links come from your
  original trackers and were not re-checked.

A short checklist for your first session on each device: install, sign in, open a study page with
maths, drag a card, turn on airplane mode and reopen the app, make a change, turn airplane mode off
and see it arrive on another device.

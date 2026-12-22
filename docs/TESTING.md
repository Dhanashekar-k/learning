# Testing

All results below are from runs on 2026-12-22 in a Linux cloud workspace (headless Chromium through
Playwright, the Firebase emulators from firebase-tools 14 on Java 21).

| Suite | Command | Result |
|---|---|---|
| Curriculum build and validation | `cd curriculum && python3 build_pack.py` | 0 errors, 0 warnings |
| Type check (app and tests) | `cd app && npm run typecheck` | clean |
| Unit tests (store, merging, concurrent edits, pack validation, analytics, DSA method, backups, legacy import) | `cd app && npx vitest run` | 20 passed |
| Security rules against the Firestore emulator | `cd app && npm run test:rules` | 5 passed |
| Browser tests, local mode | `cd app && npm run build && npm run preview` then `python3 tests/e2e.py` | 47 passed |
| Two-device sync against the Auth and Firestore emulators | see below | 14 passed |

## What the browser tests cover (`app/tests/e2e.py`)

First run and pack import; 22 routes render with no console errors; KaTeX math and code copy
buttons; status change from the task drawer and persistence across reload; drag and drop on the
board with a mouse; answers, self-marks and notes saved; a DSA attempt logged and classified as in
the original method; legacy import (finance ticks and all 20 diagnostic answers); backup export
(progress only) and restore into a fresh browser; the app starting with the network off (service
worker), library documents readable offline, and progress changed offline; iPhone 14 emulation with
no horizontal overflow, the menu, and a touch long-press drag; iPad Pro 11 emulation in dark mode.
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
- B's sign-in survives a reload.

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
- About 105 of the 113 links in the new tracks were not opened from here; the 8 least certain were
  checked by fetching them and all matched their titles. The LLM and DSA links come from your
  original trackers and were not re-checked.

A short checklist for your first session on each device: install, sign in, open a study page with
maths, drag a card, turn on airplane mode and reopen the app, make a change, turn airplane mode off
and see it arrive on another device.

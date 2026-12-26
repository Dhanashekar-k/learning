# Study platform: implementation state

Persistent record of the consolidation project, kept so work can resume without re-deriving anything.
Last updated: 2026-12-22, third session (zero-cost and offline requirements). Curriculum pack version 2026.12.22-1ab6ffa6a44e.
The fuller, current record (theme, calendar, tutor, GitHub deploys) is the claude.ai project doc
`study-platform/IMPLEMENTATION_STATE.md`; this copy adds only the summary below for later sessions.

## Dec 25 2026: 7 + 1 cycles (sixth session)

A test after every seven learning days, key items carried forward, and a retention-first DSA method covering
NeetCode 150 and Striver A2Z. 50 learning days plus 7 test days (57 units) in DSA, System Design and HLD + LLD. Pack 2026.12.26-fdc15a687e20. Details:
docs/CURRICULUM.md, "The 7 + 1 cycle".

- DSA 50: 50 learning days in blocks of six lesson days and one coverage day (`dsa-cov1..7`); Tests 1 to 6
  after Days 7 to 42 (`dsa-test1..6`, keeping the old checkpoints' cold sets, simulations and the Day 14 lesson
  card); the last block also holds Day 50, and Test 7 is the final test (`dsa-d50`, label "Test 7 (final)").
  To keep Test 7 one sitting (6.75 h): its new cold set opens Day 50, Day 50's timed-set problems moved to Days
  44, 45, 47 and 49, the invariant sheet to Day 49, Online-assessment simulation 5 to Day 48. No day over 6.9 h. Learning units keep their ids;
  spaced re-derivation on every learning day; 143 written test items (`sources/dsa/gen_cycle.py`, harness-checked).
- Coverage: all 150 NeetCode problems required (core ones on their day, the rest on the block's coverage day), 7
  coverage lessons (`sources/dsa/gaps/`), 240 Striver A2Z problems as an optional bank, A2Z DP set required on the
  last coverage day.
- SD and HLD + LLD: Test 1 to 7 after every seventh day (`sources/<track>/tests.txt`), 57 units each.
- LLM and Finance: each week opens with a test on the week before (`llm-wNN-ot`, `fin-wNN-ot`).
- App: `core/carry.ts` keeps Missed/Partly test items "still open" on later tests until a later copy is Got it
  (and Day 50's cold problems until cleared); DSA gates come from unit kinds; progress reads "50 days + 7 test days".
- Required hours: DSA 195.8 -> 259.3 (lesson days avg 6.2 h, max 6.9 h), SD 67.7 -> 79.6, HLD 92.3 -> 104.2,
  LLM 954.4 -> 1011.4, Finance 163.9 -> 173.1.
- Verified: 38 unit tests, 79/79 browser tests, task-id diff against the Dec 22 pack (no task id removed).
- Taught-before rule (Dec 26): checked every required problem against the day its topic is first taught and every
  test item for later techniques. Fixed: Single Number, Number of 1 Bits, Counting Bits moved from Day 35 to Day 42
  (bits are Day 36); 1043 left Test 6 for Day 49 (needs Day 43's partition DP), 2080 replaced it; a Test 4 follow-up
  rung asked for 0-1 BFS (Day 39), now plain BFS; four model answers no longer lean on later days; new coverage
  lesson "matrices and simulation" on Day 7 (gaps/matrix.md, code tested) for Rotate Image, Spiral Matrix, Set
  Matrix Zeroes and Plus One, which no lesson taught. The builder now errors on any future violation.
- Curriculum from GitHub (Dec 25, late): `.github/workflows/curriculum.yml` builds the pack on pushes touching
  `curriculum/` and uploads it with `firebase/upload-curriculum.mjs` (firebase-admin; same documents as the app's
  import; finds the one account with data, or OWNER_UID; skips same or newer cloud versions; prints counts only).
  Needs the github-deploy service account to get the "Cloud Datastore User" role (Shekar, in Google Cloud IAM);
  until then the workflow fails with that instruction and importing in Settings still works. Tested against the
  emulators: 11 checks (tests/e2e_curriculum_upload.py).

## Decisions (confirmed with Shekar on 2026-12-22)
- Five independent tracks: LLM Research Year (52 weeks), DSA 40 (40 days), Finance & Quant (26 weeks, six-month objective), System Design Foundations (40 days, concepts on DDIA 2nd ed.), HLD + LLD Practice (40 days, applies SD concepts).
- Design split: SD = concepts; HLD/LLD = design practice. No topic taught in both; HLD days cross-reference SD days.
- No Flutter code exists (trackers were plain HTML/JS; none on GitHub or in ~/code), so the app is a web PWA (Vite + Preact + TypeScript), not Flutter Web.
- Cloud: Firebase Auth + Firestore + Hosting on the Spark plan, set up by Shekar at the end (docs/DEPLOY.md). The app runs local-only until configured.
- Security rules carry an owner list (`firebase/set-owner.mjs <uid>`), so accounts created by anyone else can store nothing.
- ~/Desktop/leetcode granted read-only; all 282 files imported into the DSA library.
- Second session (Dec 22, 16:18–): weekly hours DSA 40, SD + HLD/LLD 25, LLM 25 (all reference only). DSA becomes 50 days
  (ten new advanced days 36–45; original 36–40 now 46–50). System Design and HLD + LLD become 50 days each in the System
  Design School roadmap order, with 20 new days and SDS solution comparisons. Finance becomes 13 weeks (two plan weeks per week).
- Principle (Shekar, 16:51): content is fixed and pre-generated; consumption is flexible; progress is measured only by
  completed work (fractional curriculum days); calendar time and original target dates are information only.
- Ask Claude: buttons copy a self-contained prompt and open claude.ai (model chosen in Claude: Opus 4.8, High effort).
  No API calls from the app. Questions and doubts are saved records with pasted answers.
- GitHub: https://github.com/Dhanashekar-k/learning (public, by Shekar's choice after being told it includes his
  leetcode notes and the behavioural story bank). Private files (pack.json, legacy-progress.json, backups) are never pushed.
- Zero-cost requirements (Shekar, 17:07): Firebase Spark only (no Blaze, billing account or card), Claude subscription
  only (no API keys or usage credits), offline-first on Mac, iPhone and iPad, automatic sync when back online, quota
  exhaustion must keep local work and pending changes. Curriculum unchanged. Audit in docs/COSTS.md.
- Sync recovery: failed listeners restart; failed uploads retry (quota every 30 min, permission errors with slow
  backoff, others 1 to 15 min); coming online or foregrounding resumes; "Sync now" clears holds. Pill state "quota".
- Every Ask Claude spot can save Claude's pasted reply back into the app as an answered question attached to the
  task, topic or day ("Paste from clipboard" buttons included).

## Where things are
- `lp/` git repo (4 commits): `curriculum/` (builder + sources), `app/` (PWA + tests), `firebase/` (rules, config, set-owner), `migration/`, `docs/`.
- `lp-private/`: `backup-2026-12-22/` (byte copies of all four tracker artifacts, their database exports, the staged ~/Desktop/leetcode files) and `legacy-progress.json`. Contains personal answers; never committed.
- Delivered to Shekar as zips: the repo without node_modules, and the private files separately.

## Sources found
| Source | Status |
|---|---|
| LLM Research Year artifact (52 weeks, 1531 tasks) | converted, ids `llm-<legacy id>` |
| LLM Study Tracker artifact (old weekly tracker, 7 weeks) | archived verbatim to the library (its items overlap the 52-week plan) |
| DSA 40 Tracker artifact (40 days, problems, lessons, coach text, method) | converted; method and coach text in the library |
| ~/Desktop/leetcode (notes, knowledge base, write-ups, CSV lists, practice code) | library, linked to DSA days and problems |
| Finance and quant journal artifact (Week 1, diagnostic, roadmap) | Week 1 verbatim; roadmap in the library; weeks 2–26 new |
| claude.ai "leetcode" / "system design" / "finance" project docs and chats | NOT reachable from this project (project-scoped). DSA40-LESSONS.md, DSA40-COACH-INSTRUCTIONS.md (beyond the copy inside the tracker), the DDIA module files and the finance project instructions were not read. |

## Progress migrated from the old trackers (legacy-progress.json, 26 records)
- Finance: Week 1 tasks a1, a2, m1, m2 ticked; all 20 diagnostic answers.
- DSA 40: started 2026-12-10; Day 1 block 0 ticked; no attempts.
- LLM Research Year and LLM Study Tracker: no ticks.

## Checklist (16 steps of the spec)
1. [x] Discovery of reachable sources
2. [x] Backup (outside repo) + git checkpoint
3. [x] Requirements and decisions recorded here
4. [x] Unified schema (docs/SCHEMA.md) and builder with validation
5. [x] LLM + DSA + Finance W1 converted without loss
6. [x] Finance weeks 2–26 written (26 weeks, 208 tasks, tests at weeks 4, 8, 12, 16, 20, 26)
7. [x] System Design 40 days written (120 tasks, about 50 h)
8. [x] HLD + LLD 40 days written (106 tasks, about 48 h)
9. [x] PWA shell, all views, board drag and drop, topic pages, math/code rendering
10. [x] Local-first store, Firestore sync engine, conflict copies, curriculum upload/download
11. [x] Security rules (owner list) + emulator tests (5 passing)
12. [x] Legacy progress migration file + import tested in the browser
13. [x] Unit tests (24), rules tests (5), browser tests (59), two-device sync tests against emulators (17, including refused-write recovery)
14. [x] Docs: README, INSTALL, DEPLOY, COSTS, BACKUP, CURRICULUM, ARCHITECTURE, SCHEMA, TESTING
15. [x] Verification in emulated phone/tablet sizes, dark mode, offline
16. [x] Hand-off package

## Totals in the pack
| Track | Units | Tasks | Required | Required hours | Written for |
|---|---|---|---|---|---|
| LLM | 52 weeks | 1531 | 1115 | 954.4 | 25 h/week |
| DSA 50 | 50 days | 479 | 371 | 195.8 (blocks: about 5.8 h/day) | 40 h/week |
| Finance | 13 weeks (26 study pages) | 208 | 207 | 163.9 | 12.5 h/week |
| System Design | 50 days | 171 | 167 | 67.7 | 9.5 h/week |
| HLD + LLD | 50 days | 198 | 198 | 92.3 | 13 h/week |

Library 292 documents (13.5 MB); assessments include DSA checkpoints on Days 1, 7, 14, 21, 28, 35, 45 and the final Day 50.
SD + HLD written work is about 22.4 h/week against the 25 h/week budget (the rest is revision).

## Known limits / next steps (need Shekar)
- Firebase project, sign-in providers, rules deploy and hosting deploy need his Google account (docs/DEPLOY.md, about 20 minutes).
- Not verified on real iPhone/iPad/Safari; browser tests emulate sizes and touch in Chromium.
- Google sign-in not exercised (emulator test used email/password).
- A real Spark quota was not exhausted; the quota path shares code with the refused-write test and has a unit-tested 30-minute retry.
- Most links in new content not opened (293 unique; spot checks listed in docs/TESTING.md).
- The unreachable claude.ai project docs (above) could add DSA lesson text and DDIA module notes if he pastes them or opens them in this project.
- Open question to him: pause the Sunday 6:41 PM scheduled review that still writes weeks into the old LLM Study Tracker?

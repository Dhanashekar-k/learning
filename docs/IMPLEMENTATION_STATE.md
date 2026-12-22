# Study platform: implementation state

Persistent record of the consolidation project, kept so work can resume without re-deriving anything.
Last updated: 2026-12-22.

## Decisions (confirmed with Shekar on 2026-12-22)
- Five independent tracks: LLM Research Year (52 weeks), DSA 40 (40 days), Finance & Quant (26 weeks, six-month objective), System Design Foundations (40 days, concepts on DDIA 2nd ed.), HLD + LLD Practice (40 days, applies SD concepts).
- Design split: SD = concepts; HLD/LLD = design practice. No topic taught in both; HLD days cross-reference SD days.
- No Flutter code exists (trackers were plain HTML/JS; none on GitHub or in ~/code), so the app is a web PWA (Vite + Preact + TypeScript), not Flutter Web.
- Cloud: Firebase Auth + Firestore, set up at the end by Shekar (Spark plan). App runs local-only until configured.
- ~/Desktop/leetcode granted read-only; all 282 files imported into the DSA library.

## Where things are (in the cloud workspace; Shekar gets a zip)
- `lp/` git repo: `curriculum/` (builder + sources), `app/` (PWA), `firebase/` (rules, config), `docs/`, `migration/` (gitignored).
- `lp-private/backup-2026-12-22/`: byte copies of all four tracker artifacts, their database exports, and the staged ~/Desktop/leetcode files. Contains personal answers; never committed.

## Sources found
| Source | Status |
|---|---|
| LLM Research Year artifact (52 weeks, 1531 tasks) | converted, ids `llm-<legacy id>` |
| LLM Study Tracker artifact (old weekly tracker, 7 weeks) | archived verbatim to library (its items overlap the 52-week plan) |
| DSA 40 Tracker artifact (40 days, 328 problems, lessons, coach text, method) | converted; method + coach text in library |
| ~/Desktop/leetcode (Aug notes, Sept knowledge base, 171 write-ups, CSV lists, practice code) | library, linked to DSA days/problems |
| Finance and quant journal artifact (Week 1, diagnostic, roadmap) | Week 1 verbatim; roadmap in library; weeks 2-26 new |
| claude.ai "leetcode" / "system design" / "finance" project docs and chats | NOT reachable from this project (project-scoped). DSA40-LESSONS.md and the DDIA module files from the system design project were not read. |

## Progress found in the old trackers (to migrate)
- Finance: Week 1 tasks a1, a2, m1, m2 ticked; all 20 diagnostic answers written.
- DSA 40: started 2026-12-10; Day 1 schedule block 0 ticked; no attempts.
- LLM Research Year and LLM Study Tracker: no ticks.

## Checklist (16 steps of the spec)
1. [x] Discovery of reachable sources
2. [x] Backup (outside repo) + git checkpoint
3. [x] Requirements and decisions recorded here
4. [x] Unified schema (docs/SCHEMA.md) and builder with validation
5. [x] LLM + DSA + Finance W1 converted without loss
6. [ ] Finance weeks 2-26 written
7. [ ] System Design 40 days written
8. [ ] HLD + LLD 40 days written
9. [x] PWA shell, all views, kanban drag and drop, topic pages, math/code rendering
10. [x] Local-first store, Firestore sync engine, conflict copies, curriculum upload/download
11. [ ] Security rules + emulator tests
12. [ ] Legacy progress migration file + import tested
13. [ ] Unit tests, browser tests
14. [ ] Docs: install (Mac/iPhone/iPad), backup, curriculum update, add a track, costs, external config
15. [ ] Final verification, screenshots on phone/tablet sizes
16. [ ] Hand-off package

## Known limits
- Not verified on real iPhone/iPad hardware from here; browser tests emulate sizes and touch.
- Firebase project, auth providers and deploy need Shekar's Google account.

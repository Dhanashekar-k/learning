# Study platform

A personal learning platform that brings five study tracks into one app with a Jira-style board,
study pages, a library, assessments and progress analytics. It is a Progressive Web App: one code
base that installs on a Mac, an iPhone and an iPad, works offline, and syncs between them through
your own private Firebase project.

| Track | Length | Written pace | Origin |
|---|---|---|---|
| LLM Research Year | 52 weeks | 20 h/week | your 52-week plan, converted without loss; the old weekly tracker archived in the library |
| DSA 40 | 40 plan days | about 5.7 h per plan day | your DSA 40 tracker and the whole `~/Desktop/leetcode` folder |
| Finance & Quant | 26 weeks | about 6.5 h/week | your Week 1 and roadmap kept word for word; weeks 2 to 26 new |
| System Design Foundations | 40 days | about 75 min/day | new, built on DDIA 2nd edition |
| HLD + LLD Practice | 40 days | about 70 to 90 min/day | new; applies the System Design concepts |

Nothing is scheduled for you. The 20 hours a week is a reference figure only: the app never moves,
reschedules or re-prioritises work, and an unfinished task stays exactly where it is until you move it.

## Repository

```
app/          the PWA (Vite + Preact + TypeScript); src/core is the data layer, src/ui the views
curriculum/   build_pack.py and the curriculum sources; builds dist/pack.json (private, not committed)
firebase/     firebase.json, security rules, indexes, set-owner.mjs
migration/    make_legacy_import.py (builds the import file for progress in the old trackers)
docs/         everything below
```

## Documents

- [docs/INSTALL.md](docs/INSTALL.md): put the app on your Mac, iPhone and iPad
- [docs/DEPLOY.md](docs/DEPLOY.md): the one-time Firebase set-up only you can do (about 20 minutes)
- [docs/COSTS.md](docs/COSTS.md): what it costs (nothing on the free Spark plan) and what could ever cost money
- [docs/BACKUP.md](docs/BACKUP.md): backups, restore, and recovering from a lost device or account
- [docs/CURRICULUM.md](docs/CURRICULUM.md): the curriculum format, updating content, adding a track
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): how the app, the store and sync work
- [docs/SCHEMA.md](docs/SCHEMA.md): every curriculum and progress record, and how analytics are computed
- [docs/TESTING.md](docs/TESTING.md): the tests, how to run them, and what is not verified
- [docs/IMPLEMENTATION_STATE.md](docs/IMPLEMENTATION_STATE.md): status of every step, decisions and known limits

## Quick start (local, no cloud)

```bash
cd curriculum && python3 build_pack.py          # builds dist/pack.json
cd ../app && npm install && npm run build && npm run preview   # http://localhost:4173
```

Open the app, choose **Import curriculum pack** and pick `curriculum/dist/pack.json`. Everything is
saved in the browser until you connect Firebase (docs/DEPLOY.md).

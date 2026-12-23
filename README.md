# Study platform

A personal learning platform that brings five study tracks into one app with a Jira-style board,
study pages, a library, assessments and progress analytics. It is a Progressive Web App: one code
base that installs on a Mac, an iPhone and an iPad, works offline, and syncs between them through
your own private Firebase project.

| Track | Material | Written for | Origin |
|---|---|---|---|
| LLM Research Year | 52 weeks | 25 h/week (18.4 required + optional) | your 52-week plan, converted without loss; the old weekly tracker archived in the library |
| DSA 50 | 50 days | 40 h/week (about 5.8 h per day) | your DSA 40 tracker, unchanged as Days 1–35 and 46–50; Days 36–45 new (107 problems); all of `~/Desktop/leetcode` in the library |
| Finance & Quant | 13 weeks | about 12.5 h/week | your Week 1 and roadmap word for word; the six-month plan folded into three months, two plan weeks per week |
| System Design Foundations | 50 days | about 9.5 h/week | new; System Design School roadmap order, DDIA 2nd edition and the SDS primer |
| HLD + LLD Practice | 50 days | about 13 h/week | new; 45 design and machine-coding problems, each compared with the System Design School solution, plus RAG, LLM serving and a coding agent |

**Content is fixed; consumption is flexible.** Every lesson, exercise, question, model answer, reference and assessment is
pre-built in the curriculum pack; nothing is generated when you open the app. Days and weeks are amounts of material:
finishing half of Day 1's required work leaves 49.5 days, however many calendar days pass. Calendar time and the original
target dates are shown for reference only; nothing is ever rescheduled, compressed, extended or marked overdue.

**Asking Claude** (doubts, explanations, hints, reviews of your work) is optional. **Chat with Claude** on any study
page, day, week or task opens the Claude tutor (`tutor/`, a private page in your Claude account) at that lesson: Claude
gets the lesson's course material with every question, answers with Opus 4.8 at high effort on your Claude plan, and
each chat is saved with its lesson on all your devices (docs/TUTOR.md). Prompt for a new chat copies a self-contained
prompt for an ordinary Claude chat instead. No API key or paid API is involved.

## Repository

On GitHub at `Dhanashekar-k/learning` (public). It holds the app, the curriculum sources (including your `~/Desktop/leetcode` notes) and the docs; your progress, answers and backups never go there.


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
cd curriculum && python3 build_pack.py          # builds dist/pack.json (about 17 MB)
cd ../app && npm install && npm run build && npm run preview   # http://localhost:4173
```

Open the app, choose **Import curriculum pack** and pick `curriculum/dist/pack.json`. Everything is
saved in the browser until you connect Firebase (docs/DEPLOY.md).

# Curriculum: format, updates, new tracks

The curriculum is built from the files in `curriculum/sources/` by `curriculum/build_pack.py`, which
writes `curriculum/dist/pack.json` (everything, about 16 MB), `pack-index.json` (without library
text) and `report.txt` (counts per track). The build stops with an error on any duplicate id, any
reference to a missing topic, unit or library document, a self-check task without a model answer,
or a library document over 900 KB (Firestore's limit is 1 MiB per document).

`dist/` is not committed and the pack is never bundled into the public app: it contains your own
material (and your finance diagnostic context), and it reaches your devices only through your
private Firestore.

## Where each track comes from

| Track | Sources | Builder |
|---|---|---|
| LLM Research Year | `sources/llm/plan.json` (the 52-week plan exported from its artifact), `old-tracker-*.jsonl` (the old weekly tracker, kept as library documents) | `build_llm` |
| DSA 40 | `sources/dsa/dsa40.json` (the tracker's plan data), `method.md`, and `sources/library/leetcode/` (your `~/Desktop/leetcode` folder) | `build_dsa`, `build_library_leetcode` |
| Finance & Quant | `week01-original.json` and `roadmap-original.md` (word for word), `diagnostic-answers.json`, then `w00-modules.txt`, `w02-12.txt`, `w13-26.txt` | `build_fin` + the text format |
| System Design | `sources/sd/*.txt` | the text format |
| HLD + LLD | `sources/hld/*.txt` | the text format |

## The text format (Finance weeks 2–26, System Design, HLD + LLD, and new tracks)

```
@module sd-m2 | Module 2: Data models and storage | One-line summary.
@gate What you can do when the module is done.

=== 6 | sd-m2 | Relational and document models        <- unit number | module id | title
goal: One sentence.
why: Why it matters.
gate: What done looks like for this unit (optional).
prereq: sd-d05-t1                                       <- topic or unit ids, comma-separated; shown, never locked
related: hld-d04
origin: new                                             <- optional: original | adapted | new
assessment: Week 4 test                                 <- optional title for the ## assessment section
## objectives
- One bullet per objective.
## explain                                               <- Markdown; math in \( \) or $$ $$ (never single $)
Text...
## explain: A titled sub-section
## math
## code
```python
...
```
## worked
## questions
- Question text.
  = Model answer (may run over several indented lines).
## mistakes
- The mistake.
  ! A concrete counterexample.
## refs
- Title | https://url | Source
## checklist
- Item
## tasks
- [read 40] Title | https://url | Source        <- [type minutes] or [type minutes @group]
  1. A step (numbered steps become a checklist inside the task)
  check: What done looks like.
  answer: Model answer (required for quiz tasks; may continue on following lines).
  diff: Easy | Medium | Hard
  req: no                                       <- optional task: counted separately, never in the %
  tags: storage, indexes
  sub: A subtask
  meta: key=value
  id: sim-binomial                              <- optional explicit id (see below)
## assessment                                     <- optional: questions that form a test
- Question                                        <- title from the unit's "assessment:" field
  area: storage                                   <- optional, groups results
  = Answer
```

Task types in the current sources: `read`, `task`, `quiz`, `review`, `code`, `lab`, `build`,
`design`, `exercise`, `checkpoint`. Any word works as a type; `optional`, `stretch` and `extra` make
the task optional (never counted in the percentage), as does `req: no`.

## Keeping progress attached

Progress is keyed by task id, so ids must not change:

- Without an `id:` line, a task's id is `<unit>-<type><position>` (e.g. `sd-d08-read1`). Inserting
  or reordering tasks inside a unit changes the ids after that point. To insert safely, either add the
  new task at the end of the unit's list or give it an explicit `id:`.
- Before replacing a pack, run the builder and compare `report.txt`, or diff the task ids:
  `python3 -c "import json;print(sorted(t['id'] for t in json.load(open('dist/pack-index.json'))['tasks']))"`
- Progress for an id that disappears is kept in storage and in backups; it reappears if the id
  comes back. Nothing is deleted by a curriculum update.

## Updating the curriculum on your devices

1. Edit the sources, run `python3 build_pack.py`, check `errors 0`.
2. In the app on any signed-in device: **Settings > Curriculum > Import curriculum pack**, pick the
   new `dist/pack.json`.
3. It replaces the curriculum on that device and uploads to your Firestore; the other devices see the
   new version and download it (only changed library documents are fetched again).

Progress, notes and answers are separate records and are never touched by this.

## Adding a track

1. Create `curriculum/sources/<id>/track.json` (the id is short, lowercase, e.g. `stats`):

```json
{ "name": "Statistics Refresher", "short": "STAT", "color": "#6b4fbb", "icon": "ST",
  "unitLabel": "Week", "description": "What the track is for.",
  "nominal": { "weeklyHours": 4, "note": "About 4 hours a week." } }
```

   `unitLabel` is `Week` or `Day`; ids become `<id>-w01…` or `<id>-d01…` (override with `idPrefix`).
2. Add one or more `.txt` files in the text format above, with `@module <id>-m1 | …` lines and units
   `=== 1 | <id>-m1 | Title`.
3. Run `python3 build_pack.py` and import the pack. The new track appears in the sidebar, on Home,
   the board, roadmaps and analytics with no app change. (Tested on 2026-12-22 with a scratch
   one-week track.)

Tracks with their own data shape (like the LLM plan's JSON or DSA 40's problem table) need a small
builder function in `build_pack.py`; the DSA-specific features (attempt log, hint levels, review
suggestions) are tied to the `dsa` track.

## Library documents

Library entries are any Markdown, code, CSV or text files. For the DSA track they come from
`sources/library/leetcode/`; the mapping of knowledge-base files to DSA days is the `DSA_TOPIC_FILES`
table in `build_pack.py`. Each entry's `hash` lets devices fetch only what changed.

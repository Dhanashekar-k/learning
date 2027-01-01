#!/usr/bin/env python3
"""Build the curriculum pack for the study platform.

Inputs (curriculum/sources/):
  llm/plan.json                 LLM Research Year (52 weeks), original
  llm/old-tracker-weeks.jsonl   LLM Study Tracker weeks (Nov-Dec 2026), original, archived to the library
  dsa/dsa40.json                DSA 40 Tracker plan data, original
  dsa/method.md                 DSA 40 method tab, original (transcribed)
  fin/week01-original.json      Finance journal week 1 + diagnostic, original
  fin/roadmap-original.md       Finance journal roadmap tab, original (transcribed)
  fin/*.txt, sd/*.txt, hld/*.txt  new curriculum in the unit text format (see docs/CURRICULUM.md)
  */track.json                  track metadata
  library/leetcode/**           the DSA notes from ~/Desktop/leetcode, original

Output (curriculum/dist/):
  pack.json        the whole curriculum including library text (import this file in the app)
  pack-index.json  the same without library text (used by tests and for diffing)
  report.txt       counts, hours and validation notes

The pack is private material: it is never bundled into the public app build.
"""
import csv, hashlib, io, json, os, re, sys
from datetime import date, datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "sources")
DIST = os.path.join(ROOT, "dist")
SCHEMA = 1

errors, warnings = [], []
def err(msg): errors.append(msg)
def warn(msg): warnings.append(msg)

def slug(s, n=60):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:n].strip("-")

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

# ---------------------------------------------------------------- containers
P = {"tracks": [], "modules": [], "units": [], "topics": [], "tasks": [], "library": [], "assessments": []}
LIBTEXT = {}
IDS = set()

def add(kind, obj):
    oid = obj["id"]
    if oid in IDS:
        err(f"duplicate id {oid}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", oid):
        err(f"bad id {oid!r}")
    IDS.add(oid)
    P[kind].append(obj)
    return obj

def task(**kw):
    t = {"id": kw["id"], "trackId": kw["trackId"], "unitId": kw["unitId"], "topicId": kw["topicId"],
         "title": kw["title"].strip(), "type": kw.get("type", "task"), "group": kw.get("group", ""),
         "minutes": int(kw.get("minutes") or 0), "required": bool(kw.get("required", True)),
         "origin": kw["origin"]}
    for k in ("url", "source", "detail", "check", "answer", "difficulty", "priority"):
        v = kw.get(k)
        if v not in (None, ""):
            t[k] = v
    for k in ("steps", "tags", "subtasks", "links"):
        v = kw.get(k)
        if v:
            t[k] = v
    if kw.get("meta"):
        t["meta"] = kw["meta"]
    if t.get("url") and not re.match(r"https?://", t["url"]):
        err(f"{t['id']}: url not http(s): {t['url']}")
    return add("tasks", t)

def libentry(id, trackId, title, kind, text, origin, path="", topicIds=None, description="", group=""):
    e = {"id": id, "trackId": trackId, "title": title, "kind": kind, "bytes": len(text.encode("utf-8")),
         "hash": hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
         "origin": origin, "path": path, "topicIds": topicIds or [], "group": group}
    if description:
        e["description"] = description
    add("library", e)
    LIBTEXT[id] = text
    return e

def trackmeta(tid):
    return json.loads(read(os.path.join(SRC, tid, "track.json")))

# ====================================================================== LLM
def build_llm():
    meta = trackmeta("llm")
    plan = json.loads(read(os.path.join(SRC, "llm", "plan.json")))
    tr = dict(meta, id="llm", origin="original", unitLabel="Week")
    mods = []
    for ph in plan["phases"]:
        m = add("modules", {"id": f"llm-m{ph['n']}", "trackId": "llm", "order": ph["n"],
                            "title": f"Phase {ph['n']}: {ph['name']}", "summary": ph["goal"],
                            "unitIds": [], "origin": "original"})
        mods.append((ph, m))
    sect_type = {"core": "read", "build": "build", "drills": "drill", "stretch": "read", "news": "news"}
    sect_title = {"core": "Core reading", "build": "Build", "drills": "Drills", "stretch": "Stretch", "news": "This week in AI"}
    counted = {"core", "build", "drills"}
    for w in plan["weeks"]:
        n = w["n"]
        mod = next(m for ph, m in mods if ph["from"] <= n <= ph["to"])
        uid = f"llm-w{n:02d}"
        topic_id = f"{uid}-t1"
        sections = []
        if w.get("goal"):
            sections.append({"kind": "explanation", "title": "Goal", "md": w["goal"]})
        if w.get("why"):
            sections.append({"kind": "explanation", "title": "Why this week", "md": w["why"]})
        if w.get("note"):
            sections.append({"kind": "note", "title": "Note", "md": w["note"]})
        topic = add("topics", {"id": topic_id, "trackId": "llm", "unitId": uid, "title": w["title"],
                               "origin": "original", "objectives": [], "prerequisites": [],
                               "sections": sections, "mistakes": [], "refs": [], "checklist": [],
                               "related": [], "taskIds": [], "libraryIds": []})
        unit = add("units", {"id": uid, "trackId": "llm", "moduleId": mod["id"], "n": n, "label": f"Week {n}",
                             "title": w["title"], "goal": w.get("goal", ""), "why": w.get("why", ""),
                             "note": w.get("note", ""), "nominalDates": w.get("dates", ""),
                             "topicIds": [topic_id], "checklist": [], "origin": "original"})
        mod["unitIds"].append(uid)
        for s in w["sections"]:
            key = s["key"]
            for it in s["items"]:
                t = task(id=f"llm-{it['id']}", trackId="llm", unitId=uid, topicId=topic_id, title=it["title"],
                         type=sect_type.get(key, "task"), group=sect_title.get(key, key), minutes=it.get("minutes", 0),
                         required=key in counted, url=it.get("url"), source=it.get("source"), detail=it.get("detail"),
                         steps=it.get("steps"), check=it.get("check"), answer=it.get("answer"),
                         links=it.get("links"), origin="original", meta={"legacyId": it["id"]})
                topic["taskIds"].append(t["id"])
        for it in w.get("extras", []):
            t = task(id=f"llm-{it['id']}", trackId="llm", unitId=uid, topicId=topic_id, title=it["title"],
                     type="extra", group="Extra material", minutes=it.get("minutes", 0), required=False,
                     url=it.get("url"), source=it.get("source"), detail=it.get("detail"), origin="original",
                     meta={"legacyId": it["id"]})
            topic["taskIds"].append(t["id"])
    tr["intro"] = {"goal": plan.get("goal", ""), "compute": plan.get("compute", "")}
    tr["sources"] = ["LLM Research Year artifact (ee855066-3d46-4008-858d-c6b51f4bf9a8)",
                     "LLM Study Tracker artifact (b5d4ee4f-543b-414b-a8cb-c14f96b88101), weeks archived in the library"]
    add("tracks", tr)

    # archive: the old weekly tracker (Nov 9 - Dec 27 2026) as library documents, verbatim
    rows = [json.loads(l) for l in read(os.path.join(SRC, "llm", "old-tracker-weeks.jsonl")).splitlines() if l.strip()]
    logs = {json.loads(l)["id"]: json.loads(l)["data"] for l in read(os.path.join(SRC, "llm", "old-tracker-log.jsonl")).splitlines() if l.strip()}
    for r in sorted(rows, key=lambda r: r["id"]):
        d = r["data"]
        out = [f"# LLM Study Tracker, Week {r['id']}: {d.get('title','')}", "",
               f"*{d.get('dates','')}. Archived verbatim from the LLM Study Tracker artifact. Original content. "
               "Its readings and drills continue in the LLM Research Year track; this copy is kept for reference.*", ""]
        if d.get("goal"):
            out += ["**Goal.** " + d["goal"], ""]
        for s in d.get("sections", []):
            out += [f"## {s.get('title') or s.get('key','').title()}", ""]
            if s.get("note"):
                out += [f"*{s['note']}*", ""]
            for it in s.get("items", []):
                head = f"- **{it.get('title','')}**"
                if it.get("minutes"):
                    head += f" ({it['minutes']} min)"
                if it.get("url"):
                    head += f" — {it['url']}"
                out.append(head)
                for k in ("source", "detail", "why", "tag"):
                    if it.get(k):
                        out.append(f"  - {k.title()}: {it[k]}")
                for st in it.get("steps", []) or []:
                    out.append(f"  - Step: {st}")
                if it.get("answer"):
                    out.append(f"  - Model answer: {it['answer']}")
                for ln in it.get("links", []) or []:
                    out.append(f"  - Link: {ln.get('label','')} {ln.get('url','')}")
            out.append("")
        lg = logs.get(r["id"])
        if lg:
            out += ["## Progress log entry", ""] + [f"- {k}: {v}" for k, v in lg.items()] + [""]
        extras = d.get("extras") or []
        if extras:
            out += ["## Extras", ""]
            for it in extras:
                out.append(f"- **{it.get('title','')}** ({it.get('minutes','')} min) {it.get('url','')} — {it.get('detail','')}")
        libentry(f"lib-llm-oldtracker-w{r['id']}", "llm", f"Archive: LLM Study Tracker week {r['id']} — {d.get('title','')}",
                 "markdown", "\n".join(out), "original", path=f"llm-study-tracker/week{r['id']}.md",
                 group="LLM Study Tracker archive (Nov–Dec 2026)")

# ====================================================================== DSA
DSA_TOPIC_FILES = {  # DSA 40 topic id -> library ids (filled after library scan, by filename keyword)
    "hash": ["04-hashing-complete", "kb-00-problem-solving-framework"],
    "twoptr": ["03-two-pointers-complete"],
    "window": ["07-sliding-window-complete"],
    "prefix": ["04-hashing-complete", "kb-07-prefix-sums-difference-arrays"],
    "stack": ["09-stacks-monotonic-complete"],
    "bsearch": ["08-binary-search-complete"],
    "linked": ["12-linked-lists-design-complete"],
    "intervals": ["11-heaps-intervals-complete"],
    "recursion": ["kb-16-recursion-divide-conquer"],
    "tree": ["trees-practice-notes-05-trees-foundations", "trees-practice-notes-05-trees-block1"],
    "heap": ["11-heaps-intervals-complete"],
    "backtrack": ["13-backtracking-complete"],
    "graph": ["06-graphs-foundations", "06-graphs-complete", "kb-15-matrix-grid"],
    "paths": ["06-graphs-complete", "kb-30-advanced-graphs"],
    "design": ["kb-19-tries", "12-linked-lists-design-complete"],
    "dp": ["14-greedy-dp-complete", "kb-24-dp-advanced"],
    "greedy": ["14-greedy-dp-complete"],
    "basics": ["kb-26-bit-manipulation", "kb-01-complexity-and-python-costs"],
}

def build_library_leetcode():
    base = os.path.join(SRC, "library", "leetcode")
    byslug = {}
    for dirpath, dirs, files in os.walk(base):
        dirs.sort()                        # same order on every machine, so GitHub and local builds match
        for fn in sorted(files):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, base)
            if fn.startswith(".") or "__pycache__" in rel:
                continue
            ext = fn.rsplit(".", 1)[-1].lower()
            text = read(full)
            stem = rel.rsplit(".", 1)[0]
            if rel.startswith("knowledge-base-2026-09/"):
                lid = "lib-dsa-kb-" + slug(fn.rsplit(".", 1)[0]); group = "Knowledge base (Sept 2026)"
            elif rel.startswith("code/"):
                lid = "lib-dsa-code-" + slug(fn.rsplit(".", 1)[0]); group = "Worked problems (Aug 2026)"
            elif rel.startswith("trees-practice/"):
                lid = "lib-dsa-" + slug(stem.replace("/", "-")); group = "Trees practice (Aug 2026)"
            elif rel.startswith("verify/"):
                lid = "lib-dsa-" + slug(stem.replace("/", "-")); group = "Verification scripts (Aug 2026)"
            elif ext == "csv":
                lid = "lib-dsa-list-" + slug(fn.rsplit(".", 1)[0]); group = "Company problem lists"
            elif ext == "py":
                lid = "lib-dsa-py-" + slug(fn.rsplit(".", 1)[0]); group = "Practice code (Aug 2026)"
            else:
                lid = "lib-dsa-" + slug(fn.rsplit(".", 1)[0]); group = "Crash-course notes (Aug 2026)"
            kind = {"md": "markdown", "py": "code", "csv": "csv"}.get(ext, "text")
            title = fn
            if kind == "markdown":
                m = re.search(r"^#\s+(.+)$", text, re.M)
                if m:
                    title = m.group(1).strip()
                    if rel.startswith("code/"):
                        title = f"{fn[:3]}. {title}"
            elif kind == "csv":
                title = "Problem list: " + fn.rsplit(".", 1)[0]
            e = libentry(lid, "dsa", title, kind, text, "original", path="leetcode/" + rel, group=group)
            if rel.startswith("code/"):
                m = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", text)
                if m:
                    byslug[m.group(1)] = lid
    return byslug

# ---------------------------------------------------------------- the 7 + 1 cycle (Dec 2026)
# Every seven learning days are followed by a test day. Tests carry key items forward: a key
# item from test k is asked again (as a fresh copy, so it is a new retrieval) in tests k+1, k+2
# and k+4, and the final day gathers one key from every test. Learning units keep their content
# ids (progress stays attached); only their position and label change.
CARRY_OFFSETS = (1, 2, 4)
DAYREF = re.compile(r"\b(Days?)( |\u00a0)(\d+)(?:(\s*(?:to|and|\u2013|-)\s*)(\d+))?")

def remap_days(text, f):
    """Rewrite 'Day N' and 'Days N to M' references with f(N) -> new number (None keeps the text)."""
    if not text or not isinstance(text, str):
        return text
    def sub(m):
        a = f(int(m.group(3)))
        if a is None:
            return m.group(0)
        if m.group(5):
            b = f(int(m.group(5)))
            if isinstance(a, str):          # a range starting at a test: leave it alone
                return m.group(0)
            return f"{m.group(1)}{m.group(2)}{a}{m.group(4)}{b if b is not None else m.group(5)}"
        if isinstance(a, str):              # the day became a test ("Test 3", "the final test")
            if a.startswith("the ") and text[max(0, m.start() - 4):m.start()].lower() == "the ":
                a = a[4:]
            return a
        return f"{m.group(1)}{m.group(2)}{a}"
    return DAYREF.sub(sub, text)

def strip_test_prefix(title):
    """'Test 3: recursion, trees' -> 'Recursion, trees' (the unit label already says Test 3)."""
    t = re.sub(r"^Test \d+: *", "", title)
    return t[:1].upper() + t[1:]

def carry_plan(n_tests):
    """For each test index k (1-based) the earlier test indices whose key items it repeats."""
    return {k: [k - o for o in CARRY_OFFSETS if k - o >= 1] for k in range(1, n_tests + 1)}

def carried_copy(uid, q, src_label):
    """A fresh copy of an earlier question (its own id, so it is answered again)."""
    base = q.get("from") or q["id"]
    return {"id": f"{uid}-cf-{base}", "area": "Carried forward", "from": base, "key": True,
            "q": f"*Carried forward from {src_label}.* " + q["q"], "a": q["a"]}

def dsa_coverage_doc(days, D, BANK, COV, nc):
    """A generated map: where each NeetCode 150 problem and each Striver A2Z topic lives in DSA 50.
    `days` are the learning days (coverage days included) and the final, each with its new number in `_n`."""
    lab = lambda d: "Test 7 (final)" if d.get("kind") == "final" else f"Day {d['_n']}"
    where, bankday = {}, {}
    for d in days:
        for p in d.get("problems", []):
            where[p["url"].rstrip("/").split("/")[-1]] = (lab(d), d["_n"], p["role"])
        for b in d.get("bank", []):
            bankday[b["a2z"]] = (lab(d), d["_n"])
        for b in d.get("a2zRequired", []):
            bankday[b["a2z"]] = (lab(d) + " (required)", d["_n"])
    out = ["# Coverage map: NeetCode 150 and Striver's A2Z sheet", "",
           "*Generated by the curriculum builder (new, Dec 2026). Day numbers are the 7 + 1 schedule: 50 learning days, tests between blocks.*", "",
           "Every NeetCode 150 problem is in the plan and required: on its topic day if it was a core problem there, otherwise on the "
           "block's coverage day. Every Striver A2Z topic is taught on the days listed below; A2Z problems not already in the plan sit on "
           "those days as an optional bank (the last block's coverage day makes its DP problems required). Where A2Z teaches something the "
           "original lessons did not, a coverage lesson was added (last table).", "",
           "## NeetCode 150", "", "| Category | Problem | Where | Set |", "|---|---|---|---|"]
    rn = {r["id"]: r["name"] for r in D["roles"]}
    for o in nc.values():
        w = where.get(o["slug"])
        out.append(f"| {o['cat']} | {o['id']}. {o['title']} | {w[0] if w else 'MISSING'} | {rn.get(w[2], w[2]) if w else ''} |")
    out += ["", "## Striver A2Z, by step and topic", "",
            "| Step / topic | Problems | Already in the plan | Optional bank or required | On |", "|---|---|---|---|---|"]
    A = BANK["all"]
    groups = {}
    for a in A:
        groups.setdefault((a["step"], a["stepTitle"], a["topic"]), []).append(a)
    for (st, stt, tp), xs in sorted(groups.items(), key=lambda kv: (kv[0][0], A.index(kv[1][0]))):
        inplan = [x for x in xs if x.get("lcSlug") in where]
        places = {}
        for x in xs:
            if x["a2z"] in bankday:
                places[bankday[x["a2z"]][1]] = bankday[x["a2z"]][0]
            elif x.get("lcSlug") in where:
                places[where[x["lcSlug"]][1]] = where[x["lcSlug"]][0]
        out.append(f"| {st}. {stt} / {tp} | {len(xs)} | {len(inplan)} | {len(xs) - len(inplan)} | "
                   f"{', '.join(places[k] for k in sorted(places))} |")
    out += ["", "## Coverage lessons added for A2Z topics", "", "| Lesson | On | Minutes |", "|---|---|---|"]
    gl = {}
    for d in days:
        for g in d.get("gaps", []):
            gl[g["key"]] = lab(d)
    for g in COV["gapLessons"]:
        if g.get("coverageMap", True):        # the Python fluency sheet is not an A2Z coverage lesson
            out.append(f"| {g['title']} | {gl.get(g['key'], '?')} | {g['minutes']} |")
    return "\n".join(out) + "\n"

def build_dsa():
    meta = trackmeta("dsa")
    D = json.loads(read(os.path.join(SRC, "dsa", "dsa40.json")))
    # DSA 50: ten new days inserted after the extension's insertAfter day; the original days after it
    # keep their content and move down by ten (their problems keep their ids: dsa-p<number>).
    extp = os.path.join(SRC, "dsa", "dsa50-extension.json")
    ext_notes = {}
    if os.path.exists(extp):
        X = json.loads(read(extp))
        cut = X["insertAfter"]
        for d in D["days"]:
            d.setdefault("origin", "original")
            if d["n"] > cut:
                d["n"] += len(X["days"])
        D["days"] = sorted(D["days"] + X["days"], key=lambda d: d["n"])
        D["phases"] = D["phases"] + [X["phase"]]
        D["topics"] = D["topics"] + X["topics"]
        DSA_TOPIC_FILES.update(X["topicFiles"])
        ext_notes = {int(k): v for k, v in X["notesOnOriginalDays"].items()}
    byslug = build_library_leetcode()
    method = read(os.path.join(SRC, "dsa", "method.md"))
    method = ("> **Note (Dec 2026, new).** The loop, the stuck ladder, attempt classification and modes below still apply. The schedule parts "
              "(a checkpoint every seventh day, the Day 40 target) are replaced by the 7 + 1 cycle: 50 learning days in blocks of seven "
              "(the last has eight), a test after each block that is not one of the 50 days (50 learning days plus 7 test days; Test 7, "
              "the final test, comes after Day 50), and spaced re-derivation on learning days. See *The retention method* in the library.\n\n" + method)
    libentry("lib-dsa-method", "dsa", "The DSA 40 method", "markdown", method, "original", path="dsa40/method.md", group="DSA 40")
    libentry("lib-dsa-coach", "dsa", "DSA 40 coach instructions", "markdown",
             "*Copied verbatim from the DSA 40 Tracker (the text its \"Copy coach instructions\" button produced). Original content.*\n\n" + D["coach"],
             "original", path="dsa40/coach-instructions.md", group="DSA 40")
    libids = {e["id"] for e in P["library"]}
    def resolve(key):
        for cand in ("lib-dsa-" + key, "lib-dsa-" + slug(key)):
            if cand in libids:
                return cand
        warn(f"dsa topic file not found in library: {key}")
        return None
    COV = json.loads(read(os.path.join(SRC, "dsa", "coverage.json")))
    CYC = json.loads(read(os.path.join(SRC, "dsa", "cycle.json")))
    D["roles"] = D["roles"] + COV["roles"]
    D["topics"] = D["topics"] + COV.get("topics", [])
    rolename = {r["id"]: r["name"] for r in D["roles"]}
    # --- coverage: NeetCode 150 additions, the NC flag, and the Striver A2Z bank
    nc = {o["slug"]: o for o in json.loads(read(os.path.join(SRC, "dsa", "neetcode150.json")))}
    byn = {d["n"]: d for d in D["days"]}
    for d in D["days"]:
        for j, b in enumerate(d.get("blocks", [])):
            b.setdefault("_id", f"dsa-d{d['n']:02d}-b{j}")
    def before_debrief_early(blocks, b):
        at = next((j for j, c in enumerate(blocks) if c.get("label","").lower().startswith("debrief")), len(blocks))
        blocks.insert(at, b)
    for a in COV["neetcodeAdd"]:
        p = {k: a[k] for k in ("id", "title", "diff", "topic")}
        p.update(url=f"https://leetcode.com/problems/{a['slug']}/", role="nc",
                 limit={"Easy": 15, "Medium": 30, "Hard": 45}[a["diff"]], added=True, premium=a.get("premium", False))
        byn[a["day"]]["problems"].append(p)
    nc_seen = set()
    for d in D["days"]:
        for p in d["problems"]:
            s = p["url"].rstrip("/").split("/")[-1]
            if s in nc:
                p["nc150"] = True; nc_seen.add(s)
                if p["role"] in ("more", "stretch"):
                    p["role"] = "nc"
    for s in set(nc) - nc_seen:
        err(f"NeetCode 150 problem not in DSA 50: {s}")
    for mv in COV.get("moveNc", []):          # a problem that needs a later day's topic moves to that day's block
        src = byn[mv["from"]]["problems"]
        pr = next((p for p in src if p["id"] == mv["id"]), None)
        if not pr:
            err(f"dsa: moveNc {mv['id']} is not on DSA 50 day {mv['from']}"); continue
        src.remove(pr)
        byn[mv["to"]]["problems"].append(dict(pr, topic=mv.get("topic", pr["topic"]), _org=pr.get("_org", byn[mv["from"]].get("origin", "original"))))
    have_slugs = {p["url"].rstrip("/").split("/")[-1] for d in D["days"] for p in d["problems"]}
    BANK = json.loads(read(os.path.join(SRC, "dsa", "a2z-bank.json")))
    for b in BANK["items"]:
        if b.get("lcSlug") in have_slugs:
            err(f"A2Z bank item {b['a2z']} duplicates a plan problem ({b['lcSlug']})")
        byn[b["day"]].setdefault("bank", []).append(b)
    for g in COV["gapLessons"]:
        byn[g["day"]].setdefault("gaps", []).append(g)
        if g.get("change"):
            byn[g["day"]].setdefault("_changes", []).append(g["change"])

    # --- Retention bank + end-of-day draw (new, Jan 2027; Shekar's design).
    # The true optionals (more / stretch that are NOT NeetCode 150) are pooled into one bank,
    # tagged by origin day and concept. core stays on the day; cold/oa/mock/mixed/nc keep their
    # own machinery and NeetCode 150 coverage is untouched. From Day 5 on, the end of each learning
    # day gets a ~60-minute "Retention draw (bank)" block that the app fills from the bank of PRIOR
    # days only, unlabeled and spaced. The draw is pulled at runtime (costless, no LLM), so the
    # curriculum emits the bank, the per-day block and the rules; it does not pre-pick problems.
    import importlib.util as _ilu
    _gr_path = os.path.join(SRC, "dsa", "gen_retention.py")
    _spec = _ilu.spec_from_file_location("gen_retention", _gr_path)
    gen_retention = _ilu.module_from_spec(_spec); _spec.loader.exec_module(gen_retention)
    learning_days = [d for d in D["days"]]           # already renumbered; tests are separate
    _nc_slugs = set(nc.keys())   # NeetCode 150 slugs: never pooled into the bank (coverage stays on the day)
    retn_bank = gen_retention.build_bank(
        [{"day": d["n"], "topic": d.get("topic"), "problems": d.get("problems", [])} for d in learning_days],
        exclude_slugs=_nc_slugs)
    # Fold in the usable Striver A2Z optional problems (LeetCode + difficulty) so mid/late days have
    # a richer retention pool. NeetCode 150 and plan problems are excluded. A2Z pattern-drill and
    # untagged entries are skipped inside add_a2z.
    _a2z_items = BANK.get("items", [])
    _have_ids = {p["id"] for d in learning_days for p in d.get("problems", []) if isinstance(p, dict)}
    _a2z_added = gen_retention.add_a2z(retn_bank, _a2z_items, exclude_slugs=_nc_slugs, have_ids=_have_ids)
    # Fold in FAANG+ company-tagged problems (Medium/Hard, recent-weighted, concept-mapped).
    _co_path = os.path.join(SRC, "dsa", "company-bank.json")
    _existing_urls = {p.get("url","") for d in learning_days for p in d.get("problems", []) if isinstance(p, dict)}
    _company = json.loads(read(_co_path))
    _co_added = gen_retention.add_company(retn_bank, _company.get("items", []),
                                          exclude_slugs=_nc_slugs, have_ids=_have_ids, existing_urls=_existing_urls)
    # The bank lists optional problems that the draw may use. We do NOT delete them from their
    # day (their problem tasks carry model loops and solutions, and removing the task would orphan
    # those docs). Instead we flag each as bankOnly: the app keeps the task (and its unlocked docs)
    # but does not render it in the day's inline optional list; it appears only via the Retention
    # draw. NeetCode 150 problems are never in the bank, so coverage is untouched.
    bank_ids_by_day = {}
    for item in retn_bank:
        bank_ids_by_day.setdefault(item["originDay"], set()).add(item["id"])
    for d in learning_days:
        bids = bank_ids_by_day.get(d["n"])
        if bids:
            for p in d["problems"]:
                if isinstance(p, dict) and p.get("id") in bids and p.get("role") in gen_retention.OPTIONAL_ROLES:
                    p["bankOnly"] = True
    # Add the end-of-day draw block from Day 5 on (Day 4 and earlier untouched).
    for d in learning_days:
        if d["n"] >= 5:
            before_debrief_early(d["blocks"], gen_retention.draw_block(d["n"]))
    RETENTION_BANK = {"min": gen_retention.BANK_MIN, "items": retn_bank}
    # --- the sequence: 50 learning days and 7 test days. Each block is six lesson days and a coverage day, then a
    # test; tests are not days. Tests 1 to 6 follow Days 7 to 42; the last block also holds Day 50 (fifty is seven
    # weeks and one day), and Test 7 is the final test after it. Coverage days take the NeetCode 150 problems that
    # were optional or missing on the block's lesson days (in mixed order), so no lesson day grows and nothing is dropped.
    cps = {d["n"]: d for d in D["days"] if d["kind"] == "checkpoint"}
    final_day = next(d for d in D["days"] if d["kind"] == "final")
    tests = CYC["tests"]
    every = CYC["learnPerTest"]
    t7 = tests[-1]
    if not t7.get("final"):
        err("dsa: the last test in cycle.json must be the final test")
    # Test 7 = the final test, kept to one sitting without dropping anything: Test 7's new cold set opens Day 50
    # (repair day 2) in place of that day's timed set, whose four problems move to Days 44, 45, 47 and 49; the
    # invariant sheet moves to Day 49; Online-assessment simulation 5 moves from the final day to Day 48.
    def take_block(d, prefix):
        i = next(i for i, b in enumerate(d["blocks"]) if b["label"].startswith(prefix))
        return d["blocks"].pop(i)
    def before_debrief(blocks, b):
        at = next((j for j, c in enumerate(blocks) if c["label"].lower().startswith("debrief")), len(blocks))
        blocks.insert(at, b)
    rep2 = byn[49]
    timed = take_block(rep2, "Timed set")
    invariant = take_block(rep2, "Invariant sheet")
    cold7 = [dict(p, _org="new", group="Cold set: Days 43 to 49") for p in t7["cold"]]
    timed.update(label="Cold set on Days 43 to 49", min=sum(p["limit"] for p in cold7),
                 detail=("Five problems you have not practised, at their limits and under exam conditions: no hints, no notes, no "
                         "searching. Classify each one before you code. Do this first: its misses are today's first repair targets."))
    rep2["blocks"].insert(next(j for j, b in enumerate(rep2["blocks"]) if b["label"].startswith("Pick the targets")), timed)
    mixed = {p["id"]: dict(p, _org=p.get("_org", rep2.get("origin", "original"))) for p in rep2["problems"] if p["role"] == "mixed"}
    rep2["problems"] = [p for p in rep2["problems"] if p["role"] != "mixed"] + cold7
    MIXED_TO = {1014: 43, 1669: 44, 2001: 47}          # DSA 50 day numbers (Days 44, 45 and 47); 1765 goes to Day 49
    if set(mixed) != set(MIXED_TO) | {1765}:
        err(f"dsa: Day 50 timed set changed: {sorted(mixed)}")
    for pid, dn in MIXED_TO.items():
        host = byn[dn]; pr = mixed[pid]
        host["problems"].append(pr)
        before_debrief(host["blocks"], {"_id": f"dsa-d{dn:02d}-bmix", "label": "Mixed review problem", "min": pr["limit"],
                                        "detail": f"{pr['id']}. {pr['title']}, unlabeled: say which tool it needs and why before you code, then solve it at the limit."})
        host.setdefault("_changes", []).append(f"One mixed review problem ({pr['id']}. {pr['title']}) moved here from Day 50, where Test 7's cold set now opens the day.")
    oa_block = take_block(final_day, "Online-assessment simulation")
    oa = [dict(p, _org=p.get("_org", final_day.get("origin", "original"))) for p in final_day["problems"] if p["role"] == "oa"]
    final_day["problems"] = [p for p in final_day["problems"] if p["role"] != "oa"]
    byn[48]["problems"] += oa
    before_debrief(byn[48]["blocks"], oa_block)
    byn[48].setdefault("_changes", []).append("Online-assessment simulation 5 moved here from the final day, which is now Test 7, so that the test stays one sitting.")
    rep2["_changes"] = ["Today opens with the cold set on Days 43 to 49 (it was going to be its own test before Test 7 became the final test), so that "
                        "today's repair starts from what it shows. The four timed-set problems that were here moved to Days 44, 45, 47 and 49, and the "
                        "invariant sheet to Day 49."]
    if final_day.get("notes"):
        final_day["notes"] = final_day["notes"].replace("between the cold set and the simulation", "between the cold set and the written test")
    late = {"problems": [mixed[1765]], "blocks": [invariant],
            "change": "1765. Map of Highest Peak and the invariant sheet moved here from Day 50, where Test 7's cold set now opens the day."}
    # a cold problem whose topic comes after its test moves to the last coverage day (tests use only days already taught)
    for x in tests:
        for pid in x.get("coldOut", []):
            cp = cps[x["absorbs"]]
            pr = next(p for p in cp["problems"] if p["id"] == pid)
            cp["problems"].remove(pr)
            late["problems"].append(dict(pr, role="cov", _org=pr.get("_org", cp.get("origin", "original"))))
            late["change"] += f" {pr['id']}. {pr['title']} moved here from Test 6: it needs Day 43's partition DP."
    covcfg = {c["block"]: c for c in COV.get("coverageDays", [])}
    bank_by_id = {b["a2z"]: b for b in BANK["items"]}
    used = set()
    seq = []
    for k, blk in enumerate(CYC["blocks"], 1):
        days = [byn[n] for n in blk]
        used |= set(blk)
        cov = {"n": f"cov{k}", "kind": "coverage", "phase": days[-1]["phase"], "origin": "new", "block": k, "src": days,
               "problems": [], "gaps": [], "extra": covcfg.get(k, {})}
        moved = [[dict(p, _org=p.get("_org", d.get("origin", "original"))) for p in d["problems"] if p["role"] == "nc"] for d in days]
        for d in days:
            d["problems"] = [p for p in d["problems"] if p["role"] != "nc"]
            keep = []
            for g in d.get("gaps", []):
                (cov["gaps"] if g.get("on") == "coverage" else keep).append(g)
            d["gaps"] = keep
        while any(moved):                     # round-robin over the block's days: interleaved, not grouped
            for lst in moved:
                if lst:
                    p = lst.pop(0); p["role"] = "cov"; cov["problems"].append(p)
        for aid in cov["extra"].get("requireA2Z", []):
            b = bank_by_id[aid]
            byn[b["day"]]["bank"] = [x for x in byn[b["day"]].get("bank", []) if x["a2z"] != aid]
            cov.setdefault("a2zRequired", []).append(b)
        if k == len(CYC["blocks"]):
            cov["problems"] += late["problems"]; cov["moved"] = late["blocks"]; cov["change"] = late["change"]
        seq += [("learn", d) for d in days] + [("learn", cov)]
        if k < len(tests):
            seq.append(("test", tests[k - 1]))
    seq += [("learn", byn[n]) for n in CYC["tail"]]
    used |= set(CYC["tail"])
    seq.append(("final", final_day))
    missing = [d["n"] for d in D["days"] if d["kind"] not in ("checkpoint", "final") and d["n"] not in used]
    if missing:
        err(f"dsa: days not placed in any block: {missing}")
    if len(CYC["blocks"]) != len(tests):
        err(f"dsa: {len(CYC['blocks'])} blocks but {len(tests)} tests")
    pos, dayno, k = {}, 0, 0
    for i, (kind, x) in enumerate(seq):
        if kind == "learn":
            dayno += 1; x["_n"] = dayno
            if isinstance(x["n"], int):
                pos[x["n"]] = dayno
        elif kind == "test":
            k += 1; x["_n"] = dayno + 0.5; x["_k"] = k; x["_phase"] = seq[i - 1][1]["phase"]
            if x.get("absorbs"):
                pos[x["absorbs"]] = f"Test {k}"
        else:
            x["_n"] = dayno + 0.5; t7["_k"] = len(tests); t7["_uid"] = f"dsa-test{len(tests)}"
            pos[x["n"]] = "the final test"
    if dayno != 50:
        err(f"dsa: {dayno} learning days, expected 50")
    def f50(x):  # DSA 50 day number -> new day number (or the test that replaced it)
        return pos.get(x)
    def f40(x):  # DSA 40 day number (original text) -> the same
        return pos.get(x if x <= 35 else x + 10)
    def rew(d, s):
        return remap_days(s, f40 if d.get("origin", "original") == "original" else f50)

    tr = dict(meta, id="dsa", origin="original", unitLabel="Day")
    tr["roles"] = D["roles"]; tr["topics"] = D["topics"]
    tr["kinds"] = dict(D["kinds"], test="Test", coverage="Coverage day", final="Test 7 (final)")
    tr["sources"] = ["DSA 40 Tracker artifact (5553f49b-cbb2-4e44-942c-f71304356c3a)",
                     "~/Desktop/leetcode on the Mac (knowledge base, August notes, 171 worked problems, problem lists)",
                     "NeetCode 150 list (coverage check)", "Striver's A2Z DSA Sheet, as listed by github.com/geckguy/striver-a2z-sheet (coverage check and optional bank)"]
    tr["methodDocId"] = "lib-dsa-method"
    tr["retentionDocId"] = "lib-dsa-retention"
    tr["retentionBank"] = RETENTION_BANK   # optional-problem bank for the end-of-day Retention draw (Jan 2027)
    mods = {}
    for ph in D["phases"]:
        ns = [x["_n"] for kind, x in seq if kind == "learn" and x["phase"] == ph["id"]]
        span = (f"Day {ns[0]}" if len(ns) == 1 else f"Days {min(ns)} to {max(ns)}") if ns else ph.get("days", "")
        if ph["id"] == final_day["phase"]:
            span += " and Test 7 (final)"
        label = None if ph["id"] == 5 else f"Phase {ph['id']}"
        mods[ph["id"]] = add("modules", {"id": f"dsa-m{ph['id']}", "trackId": "dsa", "order": ph.get("order", ph["id"]),
                                          "title": f"{label}: {ph['name']}" if label else ph["name"], "summary": ph["why"],
                                          "span": span, "unitIds": [], "origin": "new" if ph["id"] == 5 else "original"})
    topicname = {t["id"]: t["name"] for t in D["topics"]}
    REQ = {"drill", "cold", "core", "mixed", "oa", "mock", "cov"}
    retention = read(os.path.join(SRC, "dsa", "retention.md"))
    libentry("lib-dsa-retention", "dsa", "The retention method: 7 + 1 cycles (Dec 2026)", "markdown", retention, "new",
             path="dsa50/retention.md", group="DSA 50")
    coverage_md = dsa_coverage_doc([x for kd, x in seq if kd in ("learn", "final")], D, BANK, COV, nc)
    libentry("lib-dsa-coverage", "dsa", "Coverage map: NeetCode 150 and Striver A2Z", "markdown", coverage_md, "new",
             path="dsa50/coverage.md", group="DSA 50")
    for g in COV["gapLessons"]:
        libentry(f"lib-dsa-gap-{g['key']}", "dsa", g["title"], "markdown", read(os.path.join(SRC, "dsa", g["doc"])), "new",
                 path=f"dsa50/{g['doc']}", group=g.get("libGroup", "DSA 50 coverage lessons"))

    def add_problem(p, uid, tid, topic, org):
        m = re.search(r"/problems/([a-z0-9-]+)", p["url"])
        sl = m.group(1) if m else ""
        tags = [t for t in [p.get("topic")] if t]
        if p.get("nc150"):
            tags.append("NeetCode 150")
        detail = None
        if p.get("premium"):
            detail = ("LeetCode Premium. NeetCode hosts a free version of this problem: search its title at "
                      "https://neetcode.io/practice. Use the same time limit and log it here.")
        t = task(id=f"dsa-p{p['id']}", trackId="dsa", unitId=uid, topicId=tid, type="problem",
                 group=p.get("group") or rolename[p["role"]], title=f"{p['id']}. {p['title']}", minutes=p["limit"], url=p["url"],
                 source="LeetCode", difficulty=p["diff"], required=p["role"] in REQ,
                 origin="new" if p.get("added") else p.get("_org", org), tags=tags, detail=detail,
                 meta={"lc": p["id"], "slug": sl, "role": p["role"], "limit": p["limit"], "dsaTopic": p.get("topic"),
                       "writeup": byslug.get(sl), "nc150": bool(p.get("nc150"))})
        topic["taskIds"].append(t["id"])

    def add_bank(b, uid, tid, topic, dsa_topic, required=False):
        lim = {"Easy": 15, "Medium": 30, "Hard": 45}.get(b.get("diff") or "", 30 if required else 10)
        t = task(id=f"dsa-a2z-{b['a2z'].split('-')[-1]}", trackId="dsa", unitId=uid, topicId=tid, type="problem",
                 group=rolename["cov" if required else "a2z"], title=b["title"], minutes=lim, url=b["url"],
                 source={"leetcode": "LeetCode", "gfg": "GeeksforGeeks", "takeuforward": "takeUforward"}.get(b["platform"], b["platform"]),
                 difficulty=b.get("diff") or None, required=required, origin="new",
                 tags=["Striver A2Z", b["stepTitle"]],
                 detail=(f"Striver A2Z, {b['stepTitle']} / {b['topic']}." + (" LeetCode Premium." if b.get("premium") else "")),
                 meta={"role": "cov" if required else "a2z", "limit": lim, "dsaTopic": dsa_topic, "a2z": b["a2z"], "slug": b.get("lcSlug") or ""})
        topic["taskIds"].append(t["id"])

    # spaced re-derivation: learning day i revisits one core problem from learning days i-1, i-3, i-7, i-15, i-30
    learn = [x for kind, x in seq if kind == "learn"]
    core_of = [[p for p in d["problems"] if p["role"] in ("core", "cov", "drill")] for d in learn]
    used_ct = [0] * len(learn)

    test_qs = {}
    learn_i = 0
    for i, (kind, x) in enumerate(seq):
        if kind == "test":
            k = x["_k"]; n = x["_n"]
            cp = cps.get(x.get("absorbs")) if x.get("absorbs") else None
            uid = f"dsa-test{k}"; tid = f"{uid}-t1"
            first, last = k * every - every + 1, k * every
            sections = [{"kind": "explanation", "title": "Goal", "md": x["goal"]},
                        {"kind": "note", "title": "How a test works", "md": CYC["howTestDayWorks"]}]
            if x.get("notes"):
                sections.append({"kind": "note", "title": "Notes for this test", "md": x["notes"]})
            if cp and cp.get("notes"):
                sections.append({"kind": "note", "title": "From the original checkpoint (kept)", "md": rew(cp, cp["notes"])})
            CL = cp.get("lesson") if cp else None
            lesson = None
            if CL:
                lesson = {kk: CL.get(kk) for kk in ("derive", "idea", "invariant", "cues", "switch", "traps", "ref")}
                for kk in ("derive", "idea", "invariant"):
                    lesson[kk] = rew(cp, lesson[kk])
                for kk in ("cues", "switch", "traps"):
                    lesson[kk] = [rew(cp, s) for s in (lesson[kk] or [])]
            topic = add("topics", {"id": tid, "trackId": "dsa", "unitId": uid, "title": strip_test_prefix(x["title"]), "origin": "new",
                                   "objectives": [], "prerequisites": [], "sections": sections, "lesson": lesson,
                                   "mistakes": [], "refs": [], "checklist": [], "related": [], "taskIds": [],
                                   "libraryIds": ["lib-dsa-retention", "lib-dsa-method"], "dsaTopic": None})
            checklist = [{"id": f"{uid}-b{j}", "text": b["label"], "detail": b["detail"], "minutes": b["min"]}
                         for j, b in enumerate(x["blocks"])]
            add("units", {"id": uid, "trackId": "dsa", "moduleId": f"dsa-m{x['_phase']}", "n": n, "label": f"Test {k}",
                          "title": strip_test_prefix(x["title"]), "goal": x["goal"], "note": "", "kind": "test",
                          "covers": f"Days {first} to {last}", "absorbs": f"dsa-d{cp['n']:02d}" if cp else "",
                          "topicIds": [tid], "checklist": checklist, "checklistTitle": "Schedule",
                          "sims": cp.get("sims", []) if cp else [], "origin": "new"})
            mods[x["_phase"]]["unitIds"].append(uid)
            if lesson:   # the original checkpoint's lesson card, kept under its original task id
                t = task(id=f"dsa-d{cp['n']:02d}-lesson", trackId="dsa", unitId=uid, topicId=tid, type="lesson", group="Lesson",
                         title="Lesson: how to sit an online assessment", minutes=15,
                         detail="Write your attempt at the before-the-lesson task first, then study the lesson card.",
                         required=True, origin=cp.get("origin", "original"), meta={"wrapper": True})
                topic["taskIds"].append(t["id"])
            secs = {}
            for q in x["questions"]:
                secs.setdefault(q["area"], []).append(q)
            for area, qs in secs.items():
                t = task(id=f"{uid}-sec-{slug(area, 24)}", trackId="dsa", unitId=uid, topicId=tid, type="test",
                         group="Written test", title=f"{area} ({len(qs)} item{'s' if len(qs) != 1 else ''})",
                         minutes=sum(q.get("min", 3) for q in qs), required=True, origin="new",
                         detail=CYC["areas"].get(area, ""), meta={"assessment": f"{uid}-test"})
                topic["taskIds"].append(t["id"])
            probs = cp["problems"] + [dict(p, _org="new") for p in x.get("cold", [])] if cp else x["cold"]
            for p in probs:
                add_problem(p, uid, tid, topic, cp.get("origin", "original") if cp else "new")
            add("assessments", {"id": f"{uid}-gate", "trackId": "dsa", "unitId": uid, "kind": "problem-set",
                                "title": f"Test {k}: cold set", "origin": cp.get("origin", "original") if cp else "new",
                                "taskIds": [f"dsa-p{p['id']}" for p in probs if p["role"] == "cold"],
                                "note": "Cold set. Rates count only first attempts at problems you did not remember."})
            test_qs[k] = [dict(q, id=f"{uid}-{q['id']}") for q in x["questions"]]
            for q in test_qs[k]:
                q.pop("min", None)
            x["_uid"] = uid
            continue

        d = x; n = d["_n"]
        if kind == "final":
            uid = f"dsa-d{d['n']:02d}"; label = f"Test {t7['_k']} (final)"
        elif d.get("kind") == "coverage":
            uid = f"dsa-{d['n']}"; label = f"Day {n}"
        else:
            uid = f"dsa-d{d['n']:02d}"; label = f"Day {n}"
        tid = f"{uid}-t1"
        org = d.get("origin", "original")
        if d.get("kind") == "coverage":
            src = d["src"]; a, b = src[0]["_n"], src[-1]["_n"]
            title = f"Coverage day: NeetCode 150 and Striver A2Z for Days {a} to {b}"
            goal = (f"Close the NeetCode 150 and Striver A2Z gaps for Days {a} to {b}, in mixed order, so that you practise "
                    "choosing the tool as well as using it.")
            sections = [{"kind": "explanation", "title": "Goal", "md": goal},
                        {"kind": "note", "title": "Why a coverage day", "md": COV["coverageDayNote"]}]
            if d["extra"].get("note"):
                sections.append({"kind": "note", "title": "Notes for today", "md": d["extra"]["note"]})
            if d.get("change"):
                sections.append({"kind": "note", "title": "Changed (Dec 2026)", "md": d["change"]})
            topic = add("topics", {"id": tid, "trackId": "dsa", "unitId": uid, "title": title, "origin": "new",
                                   "objectives": [], "prerequisites": [], "sections": sections, "lesson": None,
                                   "mistakes": [], "refs": [], "checklist": [], "related": [], "taskIds": [],
                                   "libraryIds": ["lib-dsa-coverage"] + [f"lib-dsa-gap-{g['key']}" for g in d["gaps"]], "dsaTopic": None})
            checklist = [{"id": f"{uid}-b0", "text": "Warm-up: review queue", "minutes": 20,
                          "detail": "Only what is due today; the spaced re-derivation below is the main retrieval."}]
            set_min = sum(p["limit"] for p in d["problems"]) + sum(30 if not bb.get("diff") else {"Easy": 15, "Medium": 30, "Hard": 45}[bb["diff"]] for bb in d.get("a2zRequired", []))
            for g in d["gaps"]:
                checklist.append({"id": f"{uid}-bg-{g['key']}", "text": "Coverage lesson", "detail": g["title"], "minutes": g["minutes"]})
            checklist.append({"id": f"{uid}-bset", "text": "Mixed coverage set", "minutes": set_min,
                              "detail": "In the order listed (mixed on purpose). Before each problem write which day's tool it is and why the next-closest tool fails; then the full loop, timed and logged."})
            for xt in d["extra"].get("tasks", []):
                checklist.append({"id": f"{uid}-bx-{xt['id']}", "text": xt["title"], "detail": xt["detail"], "minutes": xt["minutes"]})
            for b in d.get("moved", []):
                checklist.append({"id": b["_id"], "text": b["label"], "detail": b["detail"], "minutes": b["min"]})
            checklist.append({"id": f"{uid}-b9", "text": "Debrief", "minutes": 20,
                              "detail": "Which problems did you classify wrongly before solving? Those are your recognition gaps for the test; write them in the day note."})
            dkind, dtitle, dgoal, dnote = "coverage", title, goal, ""
        else:
            sections = [{"kind": "explanation", "title": "Goal", "md": rew(d, d["goal"])}]
            if kind == "final":
                sections += [{"kind": "note", "title": "How a test works", "md": CYC["howTestDayWorks"]},
                             {"kind": "note", "title": "Notes for this test", "md": t7["notes"]}]
            if d.get("notes"):
                sections.append({"kind": "note", "title": "Notes for today", "md": rew(d, d["notes"])})
            if d.get("_changes"):
                sections.append({"kind": "note", "title": "Changed (Dec 2026)", "md": " ".join(d["_changes"])})
            if n != d["n"] or (org == "original" and d["n"] > 45):
                was = f"DSA 50 Day {d['n']}" + (f", originally DSA 40 Day {d['n'] - 10}" if org == "original" and d["n"] > 45 else "")
                now = "Test 7, the final test, after Day 50" if kind == "final" else f"Day {n}"
                sections.append({"kind": "note", "title": "Renumbered (Dec 2026)",
                                 "md": f"This was {was}; it is now {now}. Tests come after every seven learning days and are not counted "
                                       "among the 50 days, and each block now ends with a coverage day. Day references in this page's text use the new numbers."})
            L = d.get("lesson")
            lesson = None
            if L:
                lesson = {kk: L.get(kk) for kk in ("derive", "idea", "invariant", "cues", "switch", "traps", "ref")}
                for kk in ("derive", "idea", "invariant"):
                    lesson[kk] = rew(d, lesson[kk])
                for kk in ("cues", "switch", "traps"):
                    lesson[kk] = [rew(d, s) for s in (lesson[kk] or [])]
            libs = []
            if d.get("topic"):
                for key in DSA_TOPIC_FILES.get(d["topic"], []):
                    r = resolve(key)
                    if r and r not in libs:
                        libs.append(r)
            for g in d.get("gaps", []):
                libs.append(f"lib-dsa-gap-{g['key']}")
            topic = add("topics", {"id": tid, "trackId": "dsa", "unitId": uid, "title": d["title"], "origin": org,
                                   "objectives": [], "prerequisites": [], "sections": sections, "lesson": lesson,
                                   "mistakes": [], "refs": [], "checklist": [], "related": [], "taskIds": [],
                                   "libraryIds": libs, "dsaTopic": d.get("topic")})
            checklist = [{"id": b.get("_id") or f"{uid}-b{j}", "text": b["label"], "detail": rew(d, b["detail"]), "minutes": b["min"]}
                         for j, b in enumerate(d["blocks"])]
            if kind == "final":      # Test 7: the final day's blocks plus the written test of a test day
                plan7 = carry_plan(len(tests))[t7["_k"]]
                n_carried = sum(1 for j in plan7 for q in tests[j - 1]["questions"] if q.get("key"))
                w_min = sum(q.get("min", 3) for q in t7["questions"]) + 2 * n_carried + CYC["final"]["minutes"]
                byt = {c["text"]: c for c in checklist}
                cold_b = next(c for c in checklist if "cold set" in c["text"].lower())
                checklist = ([{"id": f"{uid}-bopen", "text": "Read your still-open list", "minutes": 10,
                               "detail": "The list at the top of this page: test items you marked Missed or Partly, and cold problems not yet cleared, including Day 50's."}]
                             + [c for c in checklist if c is not cold_b and checklist.index(c) < checklist.index(cold_b)] + [cold_b]
                             + [{"id": f"{uid}-bwritten", "text": "Written test", "minutes": w_min,
                                 "detail": (f"Closed book, three parts: Days 43 to 50 in the interview formats, the key items carried from Tests "
                                            f"{', '.join(str(j) for j in sorted(plan7)[:-1])} and {sorted(plan7)[-1]}, and the cumulative part. Write each answer before you open its model answer.")},
                                {"id": f"{uid}-bmark", "text": "Mark and post-mortem", "minutes": 30,
                                 "detail": "Mark every written item against the model answer. For each cold miss, tag the first failed step of the loop."}]
                             + [c for c in checklist if checklist.index(c) > checklist.index(cold_b)])
            for g in d.get("gaps", []):
                sch = g.get("schedule")
                if not sch:
                    continue
                at = next((j for j, c in enumerate(checklist) if c["text"].startswith(sch["before"])), None)
                if at is None:
                    err(f"dsa: gap lesson {g['key']}: no schedule block starting with {sch['before']!r} on {uid}")
                    at = len(checklist)
                mins = g["minutes"] + sum(h["minutes"] for h in d.get("gaps", []) if h.get("scheduleWith") == g["key"])   # parts that share this block
                checklist.insert(at, {"id": sch["id"], "text": sch["label"], "detail": sch["detail"], "minutes": mins})
                for pre, extra in sch.get("appendDetail", {}).items():
                    hit = [c for c in checklist if c["text"].startswith(pre)]
                    if len(hit) != 1:
                        err(f"dsa: gap lesson {g['key']}: appendDetail {pre!r} matches {len(hit)} blocks on {uid}")
                    for c in hit:
                        c["detail"] = c["detail"].rstrip() + " " + extra
            gap_min = sum(g["minutes"] for g in d.get("gaps", []) if not g.get("schedule") and not g.get("scheduleWith"))
            for g in d.get("gaps", []):
                if g.get("scheduleWith") and not any(h["key"] == g["scheduleWith"] and h.get("schedule") for h in d.get("gaps", [])):
                    err(f"dsa: gap lesson {g['key']}: scheduleWith {g['scheduleWith']!r} names no scheduled lesson on {uid}")
            if gap_min:
                at = next((j for j, c in enumerate(checklist) if c["text"].lower().startswith("debrief")), len(checklist))
                checklist.insert(at, {"id": f"{uid}-bcov", "text": "Coverage lesson (Striver A2Z)",
                                      "detail": " and ".join(g["title"] for g in d["gaps"] if not g.get("schedule") and not g.get("scheduleWith")) + ". Added in Dec 2026 so that no Striver A2Z topic is skipped.",
                                      "minutes": gap_min})
            dkind, dtitle, dgoal, dnote = d["kind"], d["title"], rew(d, d["goal"]), rew(d, d.get("notes") or "")
        picks = []
        if kind == "learn":
            learn_i += 1
            for off in (1, 3, 7, 15, 30):
                j = learn_i - off
                if j >= 1 and core_of[j - 1]:
                    p = core_of[j - 1][used_ct[j - 1] % len(core_of[j - 1])]; used_ct[j - 1] += 1
                    picks.append((learn[j - 1]["_n"], p))
            if picks:
                checklist.insert(1 if checklist and "review queue" in checklist[0]["text"].lower() else 0,
                                 {"id": f"{uid}-brs", "text": "Spaced re-derivation",
                                  "detail": "From memory, for each listed problem: the cue, the brute force, the redundancy, the invariant, the complexity. Code only the ones you could not say.",
                                  "minutes": 5 * len(picks)})
        mod = d["phase"]
        add("units", {"id": uid, "trackId": "dsa", "moduleId": f"dsa-m{mod}", "n": n, "label": label,
                      "title": dtitle, "goal": dgoal, "note": dnote, "kind": dkind,
                      **({"covers": f"Days {len(tests) * every - every + 1} to 50"} if kind == "final" else {}),
                      "topicIds": [tid], "checklist": checklist, "checklistTitle": "Schedule",
                      "sims": d.get("sims", []), "origin": org})
        mods[mod]["unitIds"].append(uid)
        if picks:
            t = task(id=f"{uid}-respace", trackId="dsa", unitId=uid, topicId=tid, type="review", group="Spaced re-derivation",
                     title=f"Spaced re-derivation: {len(picks)} problem{'s' if len(picks) != 1 else ''} from earlier days",
                     minutes=5 * len(picks), required=True, origin="new", detail=CYC["respaceDetail"],
                     steps=[f"Day {dn}: {p['id']}. {p['title']}" for dn, p in picks],
                     meta={"respace": [f"dsa-p{p['id']}" for _, p in picks]})
            topic["taskIds"].append(t["id"])
        L = d.get("lesson")
        if L:
            t = task(id=f"{uid}-lesson", trackId="dsa", unitId=uid, topicId=tid, type="lesson", group="Lesson",
                     title=f"Lesson: {d.get('lessonTitle') or topicname.get(d.get('topic'), d['title'])}",
                     minutes=next((b["min"] for b in d["blocks"] if "esson" in b["label"]), 45),
                     detail="Write your attempt at the before-the-lesson task first, then study the lesson card.",
                     required=True, origin=org, meta={"wrapper": True})
            topic["taskIds"].append(t["id"])
        for g in d.get("gaps", []):
            host = f"dsa-d{g['day']:02d}"
            t = task(id=f"{host}-gap-{g['key']}", trackId="dsa", unitId=uid, topicId=tid, type="lesson",
                     group=g.get("group", "Coverage lesson (Striver A2Z)"), title=g["title"], minutes=g["minutes"], required=True, origin="new",
                     detail=g["summary"], meta={"writeup": f"lib-dsa-gap-{g['key']}"})
            topic["taskIds"].append(t["id"])
        for p in d["problems"]:
            add_problem(p, uid, tid, topic, org)
        for b in d.get("a2zRequired", []):
            add_bank(b, uid, tid, topic, None, required=True)
        for xt in d.get("extra", {}).get("tasks", []) if d.get("kind") == "coverage" else []:
            t = task(id=f"{uid}-{xt['id']}", trackId="dsa", unitId=uid, topicId=tid, type=xt.get("type", "review"),
                     group="Coverage set (mixed order)", title=xt["title"], minutes=xt["minutes"], required=True, origin="new",
                     detail=xt["detail"], steps=xt.get("steps"))
            topic["taskIds"].append(t["id"])
        for b in d.get("bank", []):
            add_bank(b, uid, tid, topic, d.get("topic"))
        if kind == "final":
            secs = {}
            for q in t7["questions"]:
                secs.setdefault(q["area"], []).append(q)
            for area, qs in secs.items():
                t = task(id=f"{t7['_uid']}-sec-{slug(area, 24)}", trackId="dsa", unitId=uid, topicId=tid, type="test",
                         group="Written test", title=f"{area} ({len(qs)} item{'s' if len(qs) != 1 else ''})",
                         minutes=sum(q.get("min", 3) for q in qs), required=True, origin="new",
                         detail=CYC["areas"].get(area, ""), meta={"assessment": f"{t7['_uid']}-test"})
                topic["taskIds"].append(t["id"])
            test_qs[t7["_k"]] = [dict(q, id=f"{t7['_uid']}-{q['id']}") for q in t7["questions"]]
            for q in test_qs[t7["_k"]]:
                q.pop("min", None)
        if dkind in ("baseline", "final"):
            add("assessments", {"id": f"{uid}-gate", "trackId": "dsa", "unitId": uid, "kind": "problem-set",
                                "title": f"{label}: cold set" if kind == "final" else f"{label}: {d['title']}", "origin": org,
                                "taskIds": [f"dsa-p{p['id']}" for p in d["problems"] if p["role"] == "cold"],
                                "note": "Cold set. Rates count only first attempts at problems you did not remember."})
    # --- carry forward: key items return in later tests, and the final test gathers one key from every test
    plan = carry_plan(len(tests))
    fuid = f"dsa-d{final_day['n']:02d}"
    for x in tests:
        k = x["_k"]; uid = x["_uid"]; qs = list(test_qs[k])
        for j in plan[k]:
            qs += [carried_copy(uid, q, f"Test {j}") for q in test_qs[j] if q.get("key")]
        last = 50 if x is t7 else k * every
        add("assessments", {"id": f"{uid}-test", "trackId": "dsa", "unitId": fuid if x is t7 else uid, "kind": "quiz", "cycle": "test",
                            "title": f"Test {k}: Days {k * every - every + 1} to {last}", "origin": "new",
                            "note": CYC["testNote"], "questions": qs})
    # the cumulative part: new recognition items, and one key item from every test not already carried into Test 7
    fq = [dict(q, id=f"{fuid}-{q['id']}") for q in CYC["final"]["questions"]]
    for q in fq:
        q.pop("min", None)
    for j in range(1, len(tests)):
        if j in plan[t7["_k"]]:
            continue
        fq += [carried_copy(fuid, q, f"Test {j}") for q in [q for q in test_qs[j] if q.get("key")][:1]]
    add("assessments", {"id": f"{fuid}-test", "trackId": "dsa", "unitId": fuid, "kind": "quiz", "cycle": "test",
                        "title": f"Test {t7['_k']}: cumulative part", "origin": "new", "note": CYC["testNote"], "questions": fq})
    ftopic = next(t for t in P["topics"] if t["id"] == f"{fuid}-t1")
    t = task(id=f"{fuid}-sec-written", trackId="dsa", unitId=fuid, topicId=ftopic["id"], type="test", group="Written test",
             title=f"Cumulative part ({len(fq)} items)", minutes=CYC["final"]["minutes"], required=True, origin="new",
             detail=CYC["final"]["detail"], meta={"assessment": f"{fuid}-test"})
    ftopic["taskIds"].append(t["id"])
    probs = [t for t in P["tasks"] if t["trackId"] == "dsa" and t["type"] == "problem" and t["meta"].get("role") != "a2z"]
    tr["stats"] = {"total": len(probs), "easy": sum(1 for t in probs if t.get("difficulty") == "Easy"),
                   "medium": sum(1 for t in probs if t.get("difficulty") == "Medium"),
                   "hard": sum(1 for t in probs if t.get("difficulty") == "Hard"),
                   "assessment": sum(1 for t in probs if t["meta"]["role"] in ("cold", "mixed", "oa", "mock")),
                   "required": sum(1 for t in probs if t["required"]), "neetcode": sum(1 for t in probs if t["meta"].get("nc150")),
                   "a2zBank": sum(1 for t in P["tasks"] if t["trackId"] == "dsa" and t.get("meta", {}).get("role") == "a2z"),
                   "tests": len(tests)}
    # nothing required is asked before its topic is taught (Day 1's baseline excepted): a problem's topic must have
    # been a core topic on an earlier day, or on the same day when the problem is practice rather than a test, or be
    # taught by a coverage lesson on or before that day
    order = {u["id"]: i for i, u in enumerate(u for u in P["units"] if u["trackId"] == "dsa")}
    ukind = {u["id"]: u["kind"] for u in P["units"] if u["trackId"] == "dsa"}
    dprobs = sorted((t for t in P["tasks"] if t["trackId"] == "dsa" and t["type"] == "problem"), key=lambda t: order[t["unitId"]])
    first = {}
    for t in dprobs:
        if t["meta"]["role"] == "core" and t["meta"].get("dsaTopic"):
            first.setdefault(t["meta"]["dsaTopic"], order[t["unitId"]])
    for t in P["tasks"]:
        if t["trackId"] == "dsa" and t["id"].endswith(tuple(f"-gap-{g['key']}" for g in COV["gapLessons"])):
            key = t["id"].rsplit("-gap-", 1)[1]
            first[key] = min(first.get(key, 10 ** 6), order[t["unitId"]])
    for t in dprobs:
        tp, role, at = t["meta"].get("dsaTopic"), t["meta"]["role"], order[t["unitId"]]
        if not t["required"] or ukind[t["unitId"]] == "baseline" or not tp:
            continue
        testlike = role in ("cold", "oa", "mock", "mixed") or ukind[t["unitId"]] in ("test", "final")
        if tp not in first or at < first[tp] or (testlike and at == first[tp] and ukind[t["unitId"]] != "coverage"):
            err(f"dsa: {t['title']} ({tp}) is required on {t['unitId']} before its topic is taught")
    tr["cycle"] = {"learnPerTest": every, "learningDays": 50, "tests": [f"Test {x['_k']}" for x in tests],
                   "finalTest": f"Test {t7['_k']}", "finalAfterDay": 50}
    tr["cycleAreas"] = CYC["areas"]
    add("tracks", tr)
    return byslug

FIN_AREAS = {"assess": "Assessment", "money": "Personal finance", "markets": "Markets", "quant": "Math and quant",
             "code": "Programming", "review": "Review"}

# ====================================================================== unit text format (new tracks)
HDR = re.compile(r"^=== *(T?\d+) *\| *([a-z0-9-]+) *\| *(.+?)\s*$")
TASKHDR = re.compile(r"^- \[(\w+) +(\d+)(?: +@([\w-]+))?\] +(.+)$")

def parse_units(trackid, unit_label, files, origin_default="new"):
    """Parse new-format unit files. Returns list of dict units (raw)."""
    units, modules = [], []
    for fp in files:
        lines = read(fp).splitlines()
        cur = None; sect = None; buf = []
        def flush():
            nonlocal buf
            if cur is not None and sect is not None:
                cur["_sections"].append((sect, buf))
            buf = []
        for ln in lines:
            if ln.startswith("@module "):
                flush(); sect = None
                parts = [x.strip() for x in ln[8:].split("|")]
                modules.append({"id": parts[0], "title": parts[1], "summary": parts[2] if len(parts) > 2 else "", "gate": ""})
                cur = None
                continue
            if ln.startswith("@gate ") and modules:
                modules[-1]["gate"] = ln[6:].strip(); continue
            m = HDR.match(ln)
            if m:
                flush(); sect = None
                nn = m.group(1)
                cur = {"n": int(nn) if nn.isdigit() else nn, "moduleId": m.group(2), "title": m.group(3), "_head": {}, "_sections": [], "_file": os.path.basename(fp)}
                units.append(cur)
                continue
            if cur is None:
                continue
            if ln.startswith("## "):
                flush(); sect = ln[3:].strip().lower(); continue
            if sect is None:
                mm = re.match(r"^(\w+):\s*(.*)$", ln)
                if mm:
                    cur["_head"][mm.group(1)] = mm.group(2).strip()
                elif ln.strip():
                    warn(f"{trackid} unit {cur['n']}: stray header line {ln[:60]!r}")
                continue
            buf.append(ln)
        flush()
    return modules, units

def bullets(lines):
    """Split '- ' bullets with indented continuation lines. Returns list of lists of lines (first without '- ')."""
    out = []
    for ln in lines:
        if ln.startswith("- "):
            out.append([ln[2:]])
        elif ln.startswith("  ") and out:
            out[-1].append(ln[2:])
        elif ln.strip() == "":
            if out:
                out[-1].append("")
        else:
            warn(f"bullet parse: unexpected line {ln[:70]!r}")
    return [[x for x in b] for b in out]

def md_block(lines):
    return "\n".join(lines).strip("\n")

def build_text_track(trackid, unit_label, prefix):
    meta = trackmeta(trackid)
    files = sorted(os.path.join(SRC, trackid, f) for f in os.listdir(os.path.join(SRC, trackid)) if f.endswith(".txt") and f != "tests.txt")
    modules, units = parse_units(trackid, unit_label, files)
    test_units = []
    if meta.get("cycle"):
        _, test_units = parse_units(trackid, unit_label, [os.path.join(SRC, trackid, "tests.txt")])
    tr = dict(meta, id=trackid, unitLabel=unit_label)
    tr.setdefault("origin", "new")
    mod_objs = {}
    for i, m in enumerate(modules):
        mod_objs[m["id"]] = add("modules", {"id": m["id"], "trackId": trackid, "order": i, "title": m["title"],
                                            "summary": m["summary"], "gate": m["gate"], "unitIds": [], "origin": "new"})
    for u in sorted(units, key=lambda u: u["n"]):
        n = u["n"]; uid = f"{prefix}{n:02d}"; tid = f"{uid}-t1"
        head = u["_head"]
        origin = head.get("origin", "new")
        if u["moduleId"] not in mod_objs:
            err(f"{uid}: unknown module {u['moduleId']}"); continue
        topic = {"id": tid, "trackId": trackid, "unitId": uid, "title": head.get("topic", u["title"]), "origin": origin,
                 "objectives": [], "prerequisites": [x.strip() for x in head.get("prereq", "").split(",") if x.strip()],
                 "related": [x.strip() for x in head.get("related", "").split(",") if x.strip()],
                 "sections": [], "mistakes": [], "refs": [], "checklist": [], "taskIds": [], "libraryIds": [],
                 "questions": []}
        if head.get("goal"):
            topic["sections"].append({"kind": "explanation", "title": "Goal", "md": head["goal"]})
        unit = {"id": uid, "trackId": trackid, "moduleId": u["moduleId"], "n": n, "label": f"{unit_label} {n}",
                "title": u["title"], "goal": head.get("goal", ""), "why": head.get("why", ""), "note": head.get("note", ""),
                "gate": head.get("gate", ""), "topicIds": [tid], "checklist": [], "origin": origin}
        if head.get("why"):
            topic["sections"].append({"kind": "explanation", "title": "Why it matters", "md": head["why"]})
        tasks_raw = []
        assessment = None
        for sect, lines in u["_sections"]:
            if sect == "objectives":
                topic["objectives"] = [" ".join(b).strip() for b in bullets(lines)]
            elif sect in ("explain", "explanation"):
                topic["sections"].append({"kind": "explanation", "title": "Explanation", "md": md_block(lines)})
            elif sect.startswith("explain:"):
                topic["sections"].append({"kind": "explanation", "title": sect.split(":", 1)[1].strip().capitalize(), "md": md_block(lines)})
            elif sect == "math":
                topic["sections"].append({"kind": "math", "title": "The maths", "md": md_block(lines)})
            elif sect == "code":
                topic["sections"].append({"kind": "code", "title": "Code", "md": md_block(lines)})
            elif sect == "worked":
                topic["sections"].append({"kind": "worked", "title": "Worked example", "md": md_block(lines)})
            elif sect == "questions":
                for i, b in enumerate(bullets(lines), 1):
                    q, a, mode = [], [], "q"
                    for x in b:
                        if x.startswith("= "):
                            mode = "a"; a.append(x[2:]); continue
                        (a if mode == "a" else q).append(x[2:] if (mode == "a" and x.startswith("  ")) else x)
                    if not a:
                        err(f"{uid}: question without answer: {' '.join(q)[:60]}")
                    topic["questions"].append({"id": f"{tid}-q{i}", "q": "\n".join(q).strip(), "a": "\n".join(a).strip()})
            elif sect == "mistakes":
                for b in bullets(lines):
                    txt, ce, mode = [], [], "t"
                    for x in b:
                        if x.startswith("! "):
                            mode = "c"; ce.append(x[2:]); continue
                        (ce if mode == "c" else txt).append(x)
                    mk = {"text": "\n".join(txt).strip()}
                    if ce:
                        mk["counterexample"] = "\n".join(ce).strip()
                    topic["mistakes"].append(mk)
            elif sect in ("refs", "references"):
                for b in bullets(lines):
                    parts = [x.strip() for x in b[0].split("|")]
                    r = {"title": parts[0]}
                    if len(parts) > 1 and parts[1]:
                        r["url"] = parts[1]
                        if not re.match(r"https?://", parts[1]):
                            err(f"{uid}: ref url {parts[1]}")
                    if len(parts) > 2 and parts[2]:
                        r["source"] = parts[2]
                    if len(b) > 1 and "".join(b[1:]).strip():
                        r["note"] = " ".join(x.strip() for x in b[1:] if x.strip())
                    topic["refs"].append(r)
            elif sect == "checklist":
                topic["checklist"] = [{"id": f"{tid}-c{i}", "text": " ".join(b).strip()} for i, b in enumerate(bullets(lines), 1)]
            elif sect == "tasks":
                tasks_raw += lines
            elif sect == "assessment":
                qs = []
                for i, b in enumerate(bullets(lines), 1):
                    q, a, area, mode, key = [], [], "", "q", False
                    for x in b:
                        if x.startswith("= "):
                            mode = "a"; a.append(x[2:]); continue
                        if x.startswith("area: "):
                            area = x[6:].strip(); continue
                        if x.startswith("key: ") and mode == "q":
                            key = x[5:].strip().lower() in ("yes", "true"); continue
                        (a if mode == "a" else q).append(x[2:] if (mode == "a" and x.startswith("  ")) else x)
                    qq = {"id": f"{uid}-a{i}", "area": area, "q": "\n".join(q).strip(), "a": "\n".join(a).strip()}
                    if key:
                        qq["key"] = True
                    if not qq["a"]:
                        err(f"{uid}: assessment question without answer: {qq['q'][:60]}")
                    qs.append(qq)
                assessment = {"id": f"{uid}-assess", "trackId": trackid, "unitId": uid, "kind": "quiz",
                              "title": head.get("assessment", f"{unit_label} {n} test"), "origin": origin, "questions": qs}
            else:
                warn(f"{uid}: unknown section {sect}")
        # tasks
        tb, curt = [], None
        for ln in tasks_raw:
            m = TASKHDR.match(ln)
            if m:
                curt = {"type": m.group(1), "minutes": int(m.group(2)), "group": m.group(3) or "", "head": m.group(4), "body": []}
                tb.append(curt); continue
            if curt is not None and (ln.startswith("  ") or not ln.strip()):
                curt["body"].append(ln[2:] if ln.startswith("  ") else ""); continue
            if ln.strip():
                warn(f"{uid}: stray task line {ln[:60]!r}")
        for i, t in enumerate(tb, 1):
            parts = [x.strip() for x in t["head"].split("|")]
            group = t["group"]
            if trackid == "fin" and group in FIN_AREAS:
                kw_tags = [group]; group = FIN_AREAS[group]
            else:
                kw_tags = []
            kw = {"id": f"{uid}-{slug(t['type'], 8)}{i}", "trackId": trackid, "unitId": uid, "topicId": tid,
                  "title": parts[0], "type": t["type"], "minutes": t["minutes"], "group": group, "origin": origin,
                  "required": True}
            for x in t["body"]:  # an explicit id keeps progress attached when tasks are inserted or reordered
                if x.startswith("id: "):
                    kw["id"] = f"{uid}-{x[4:].strip()}"
            if kw_tags:
                kw["tags"] = kw_tags
            if len(parts) > 1 and parts[1]:
                kw["url"] = parts[1]
            if len(parts) > 2 and parts[2]:
                kw["source"] = parts[2]
            detail, steps, mode = [], [], "d"
            for x in t["body"]:
                sm = re.match(r"^(\d+)\. (.+)$", x)
                if x.startswith("id: "):
                    continue
                if x.startswith("check: "):
                    kw["check"] = x[7:].strip(); mode = "c"; continue
                if x.startswith("answer: "):
                    kw["answer"] = x[8:].strip(); mode = "a"; continue
                if x.startswith("diff: "):
                    kw["difficulty"] = x[6:].strip(); continue
                if x.startswith("req: "):
                    kw["required"] = x[5:].strip().lower() not in ("no", "false", "optional"); continue
                if x.startswith("tags: "):
                    kw["tags"] = kw.get("tags", []) + [y.strip() for y in x[6:].split(",") if y.strip()]; continue
                if x.startswith("sub: "):
                    kw.setdefault("subtasks", []).append({"id": f"{kw['id']}-s{len(kw.get('subtasks', [])) + 1}", "title": x[5:].strip()}); continue
                if x.startswith("meta: "):
                    k2, v2 = x[6:].split("=", 1); kw.setdefault("meta", {})[k2.strip()] = v2.strip(); continue
                if sm:
                    steps.append(sm.group(2)); mode = "s"; continue
                if mode == "a" and x.strip():
                    kw["answer"] += "\n" + x; continue
                if mode == "c" and x.strip():
                    kw["check"] += " " + x.strip(); continue
                if mode == "s" and x.startswith("   ") and steps:
                    steps[-1] += " " + x.strip(); continue
                detail.append(x)
            if detail and "".join(detail).strip():
                kw["detail"] = "\n".join(detail).strip()
            if steps:
                kw["steps"] = steps
            if t["type"] in ("optional", "stretch", "extra"):
                kw["required"] = False
            tt = task(**kw)
            topic["taskIds"].append(tt["id"])
        add("topics", topic)
        add("units", unit)
        mod_objs[u["moduleId"]]["unitIds"].append(uid)
        if assessment:
            add("assessments", assessment)
    if meta.get("cycle"):
        build_text_tests(trackid, unit_label, prefix, meta["cycle"], test_units, mod_objs)
        tr["cycleAreas"] = TEXT_TEST_AREAS
    disambiguate(trackid)
    add("tracks", tr)

def build_text_tests(trackid, unit_label, prefix, cyc, test_units, mod_objs):
    """Insert a test after every `learnPerTest` learning units of a day-based text track (7 + 1 cycle).
    Each test: the authored questions in tests.txt, `retrievalPerDay` questions from each covered day
    asked again as fresh copies, and key items carried forward from earlier tests. Learning units keep
    their ids and day numbers; tests are labelled Test 1, Test 2, ..."""
    every, per_day = cyc.get("learnPerTest", 7), cyc.get("retrievalPerDay", 2)
    units = {u["n"]: u for u in P["units"] if u["trackId"] == trackid}
    topics = {t["id"]: t for t in P["topics"] if t["trackId"] == trackid}
    last = max(units)
    final = units[last]
    authored = {int(u["n"][1:]): u for u in test_units}
    tests, keys = [], {}
    for k in range(1, (last - 1) // every + 1):
        anchor = units[k * every]
        if k not in authored:
            err(f"{trackid}: tests.txt has no T{k} (after {unit_label} {k * every})")
            continue
        src = authored[k]; head = src["_head"]
        uid = f"{trackid}-t{k:02d}"; tid = f"{uid}-t1"
        first = k * every - every + 1
        qs = []
        for sect, lines in src["_sections"]:
            if sect != "assessment":
                warn(f"{uid}: tests.txt section {sect} ignored"); continue
            for i, b in enumerate(bullets(lines), 1):
                q, a, area, mode, key = [], [], "Apply it", "q", False
                for x in b:
                    if x.startswith("= "):
                        mode = "a"; a.append(x[2:]); continue
                    if x.startswith("area: ") and mode == "q":
                        area = x[6:].strip(); continue
                    if x.startswith("key: ") and mode == "q":
                        key = x[5:].strip().lower() in ("yes", "true"); continue
                    (a if mode == "a" else q).append(x[2:] if (mode == "a" and x.startswith("  ")) else x)
                qq = {"id": f"{uid}-q{i}", "area": area, "q": "\n".join(q).strip(), "a": "\n".join(a).strip()}
                if key:
                    qq["key"] = True
                if not qq["a"]:
                    err(f"{uid}: question without answer: {qq['q'][:60]}")
                qs.append(qq)
        keys[k] = [q for q in qs if q.get("key")]
        recall = []
        for dn in range(first, k * every + 1):
            tqs = [q for tp in units[dn]["topicIds"] for q in topics[tp].get("questions", [])]
            pick = tqs[:1] + tqs[-1:] if per_day == 2 and len(tqs) > 1 else tqs[:per_day]
            for q in pick:
                recall.append({"id": f"{uid}-r-{q['id']}", "area": f"Recall: {unit_label} {dn}", "from": q["id"],
                               "q": q["q"], "a": q["a"]})
        carried = []
        for j in carry_plan(k)[k]:
            carried += [carried_copy(uid, q, f"Test {j}") for q in keys.get(j, [])]
        allq = qs + recall + carried
        sections = [{"kind": "explanation", "title": "Goal", "md": head.get("goal") or f"Test {k} covers {unit_label}s {first} to {k * every}."},
                    {"kind": "note", "title": "How a test works", "md": TEXT_TEST_HOW}]
        topic = {"id": tid, "trackId": trackid, "unitId": uid, "title": strip_test_prefix(src["title"]), "origin": "new", "objectives": [],
                 "prerequisites": [], "related": [], "sections": sections, "mistakes": [], "refs": [], "checklist": [],
                 "taskIds": [], "libraryIds": [], "questions": []}
        for label, items, per in (("Apply it", qs, 10), ("Recall", recall, 3), ("Carried forward", carried, 4)):
            if not items:
                continue
            t = task(id=f"{uid}-{slug(label, 12)}", trackId=trackid, unitId=uid, topicId=tid, type="test", group="Test",
                     title=f"{label} ({len(items)} item{'s' if len(items) != 1 else ''})", minutes=per * len(items),
                     required=True, origin="new", detail=TEXT_TEST_AREAS[label], meta={"assessment": f"{uid}-assess"})
            topic["taskIds"].append(t["id"])
        add("topics", topic)
        unit = {"id": uid, "trackId": trackid, "moduleId": anchor["moduleId"], "n": k * every + 0.5, "label": f"Test {k}",
                "title": strip_test_prefix(src["title"]), "goal": head.get("goal", ""), "why": "", "note": "", "gate": "", "kind": "test",
                "covers": f"{unit_label}s {first} to {k * every}", "topicIds": [tid], "checklist": [], "origin": "new"}
        add("units", unit)
        ids = mod_objs[anchor["moduleId"]]["unitIds"]
        ids.insert(ids.index(anchor["id"]) + 1, uid)
        add("assessments", {"id": f"{uid}-assess", "trackId": trackid, "unitId": uid, "kind": "quiz", "cycle": "test",
                            "title": f"Test {k}: {unit_label}s {first} to {k * every}", "origin": "new",
                            "note": TEXT_TEST_NOTE, "questions": allq})
        tests.append(k)
    # the final unit gathers one key item from every test, and every key item of the last test
    fq = []
    for k in tests:
        take = keys[k] if k == tests[-1] else keys[k][:1]
        fq += [carried_copy(final["id"], q, f"Test {k}") for q in take]
    if fq:
        ftp = topics[final["topicIds"][0]]
        t = task(id=f"{final['id']}-carried", trackId=trackid, unitId=final["id"], topicId=ftp["id"], type="test", group="Test",
                 title=f"Carried forward ({len(fq)} items)", minutes=4 * len(fq), required=True, origin="new",
                 detail=TEXT_TEST_AREAS["Carried forward"], meta={"assessment": f"{final['id']}-carry"})
        ftp["taskIds"].append(t["id"])
        add("assessments", {"id": f"{final['id']}-carry", "trackId": trackid, "unitId": final["id"], "kind": "quiz", "cycle": "test",
                            "title": f"{unit_label} {last}: carried forward from every test", "origin": "new",
                            "note": TEXT_TEST_NOTE, "questions": fq})

TEXT_TEST_HOW = ("Seven learning days, then a test. Three parts: **Apply it**, new scenarios that make you use the week's ideas; "
                 "**Recall**, two questions from each of the seven days, asked again as fresh copies; and **Carried forward**, key "
                 "items from earlier tests, which come back one, two and four tests later and once more on the final day. Anything "
                 "you mark Missed or Partly on any test stays on your still-open list (top of every later test) until a later copy "
                 "is marked Got it. Closed book: write before you open a model answer.")
TEXT_TEST_NOTE = ("Closed book. Write your answer first, then open the model answer and mark yourself Got it, Partly or Missed. "
                  "Missed and Partly items stay on your still-open list until a later copy is marked Got it.")
TEXT_TEST_AREAS = {
    "Apply it": "New scenarios that use the last seven days' ideas together. Write the answer as you would say it in an interview: the decision, the reason, the trade-off.",
    "Recall": "Two questions from each of the last seven days, asked again. Answer from memory, without opening the study page.",
    "Carried forward": "Key items from earlier tests, asked again at growing gaps. Answer them fresh: a copy is a new retrieval, not a re-read.",
}

def disambiguate(trackid):
    """Titles used more than once in a track ("Weekly review") get the unit's title appended,
    so every card on the board says what it is about."""
    from collections import Counter
    ts = [t for t in P["tasks"] if t["trackId"] == trackid]
    units = {u["id"]: u for u in P["units"] if u["trackId"] == trackid}
    c = Counter(t["title"] for t in ts)
    for t in ts:
        if c[t["title"]] >= 2 and t["unitId"] in units:
            t.setdefault("meta", {})["baseTitle"] = t["title"]
            t["title"] = f"{t['title']} · {units[t['unitId']]['title']}"

# ---------------------------------------------------------------- weekly tracks: each week opens with a test on the last
LLM_KEY_WORDS = re.compile(r"loss|gradient|attention|token|train|model|softmax|learning rate|optimi|weight|layer|norm|"
                           r"logit|embedding|sampling|scaling|batch|precision|kv|cache|reward|rlhf|dpo|eval|probe|feature|"
                           r"circuit|head|context|data|fine-tun|lora|init|overfit|generali|perplexity|entropy|bias|variance", re.I)
LLM_TOOL_WORDS = re.compile(r"\bgit\b|bash|shell|lockfile|uv\.lock|\bci\b|dataclass|pytest|ruff|pyright|docker|ssh|vim|tmux", re.I)

def opening_tests(trackid, items_of, key_of, build_prompt, closing=False):
    """Week n (n >= 2) opens with a test on week n - 1: that week's items asked again, key items carried from
    the weeks one, two and four before it, and one question about your own build. Optionally the last week
    also gets a closing test on itself."""
    units = sorted((u for u in P["units"] if u["trackId"] == trackid), key=lambda u: u["n"])
    by_n = {u["n"]: u for u in units}
    keys = {}
    for u in units:
        keys[u["n"]] = key_of(u, items_of(u))
    plan_offsets = CARRY_OFFSETS
    def make(host, covered, suffix, label):
        items = items_of(by_n[covered])
        if not items:
            return
        qs = [{"id": f"{host['id']}-{suffix}-{x['id']}", "area": f"Week {covered}", "from": x["id"], "q": x["q"], "a": x["a"]} for x in items]
        carried = []
        for o in plan_offsets:
            w = covered - o
            if w >= 1:
                carried += [carried_copy(f"{host['id']}-{suffix}", x, f"Week {w}") for x in keys.get(w, [])]
        own = {"id": f"{host['id']}-{suffix}-own", "area": "Your own work", "q": build_prompt(covered), "a": ""}
        allq = qs + carried + [own]
        aid = f"{host['id']}-{suffix}"
        add("assessments", {"id": aid, "trackId": trackid, "unitId": host["id"], "kind": "quiz", "cycle": "opening",
                            "title": f"{label} on Week {covered}", "origin": "new", "note": WEEK_TEST_NOTE, "questions": allq})
        tp = next(t for t in P["topics"] if t["id"] == host["topicIds"][0])
        t = task(id=f"{aid}-task", trackId=trackid, unitId=host["id"], topicId=tp["id"], type="test", group=label,
                 title=f"{label}: Week {covered} ({len(allq)} items)", minutes=4 * len(qs) + 4 * len(carried) + 10,
                 required=True, origin="new", detail=WEEK_TEST_DETAIL, meta={"assessment": aid})
        tp["taskIds"].insert(0, t["id"])
    for u in units:
        if u["n"] >= 2:
            make(u, u["n"] - 1, "ot", "Opening test")
    tr = next(t for t in P["tracks"] if t["id"] == trackid)
    tr["cycleAreas"] = {"Carried forward": TEXT_TEST_AREAS["Carried forward"],
                        "Your own work": "About what you built or decided, so there is no model answer: check it against your own code, notes or results."}
    tr["cycle"] = {"opening": True}
    if closing:
        make(units[-1], units[-1]["n"], "ct", "Closing test")

WEEK_TEST_NOTE = ("Closed book, at the start of the week, before any new material. Write each answer, then open the model "
                  "answer and mark yourself Got it, Partly or Missed. Missed and Partly items stay on your still-open list "
                  "until a later copy is marked Got it.")
WEEK_TEST_DETAIL = ("Do this first, before the new week's material: last week's questions asked again, key items from earlier "
                    "weeks carried forward (one, two and four weeks back), and one question about your own work. About a minute "
                    "or two per item; answer from memory.")

def llm_items(u):
    out = []
    for tid in u["topicIds"]:
        tp = next(t for t in P["topics"] if t["id"] == tid)
        for x in tp["taskIds"]:
            t = next(tt for tt in P["tasks"] if tt["id"] == x)
            if t["type"] == "drill" and t.get("answer"):
                out.append({"id": t["id"], "q": t["title"], "a": t["answer"]})
    return out

def llm_keys(u, items):
    def score(x):
        return len(LLM_KEY_WORDS.findall(x["q"] + " " + x["a"][:300])) - 5 * len(LLM_TOOL_WORDS.findall(x["q"]))
    ranked = sorted(range(len(items)), key=lambda i: (-score(items[i]), i))[:2]
    return [dict(items[i], key=True) for i in sorted(ranked)]

def fin_items(u):
    out = []
    for tid in u["topicIds"]:
        tp = next(t for t in P["topics"] if t["id"] == tid)
        out += [{"id": q["id"], "q": q["q"], "a": q["a"]} for q in tp.get("questions", []) if q.get("a")]
    return out

def fin_keys(u, items):
    seen, out = set(), []
    for x in items:   # the first question of each study page
        page = x["id"].rsplit("-q", 1)[0]
        if page not in seen:
            seen.add(page); out.append(dict(x, key=True))
    return out[:2]

# ====================================================================== Finance
def build_fin():
    W = json.loads(read(os.path.join(SRC, "fin", "week01-original.json")))
    AREAS = {"assess": "Assessment", "money": "Personal finance", "markets": "Markets", "quant": "Math and quant",
             "code": "Programming", "review": "Review"}
    libentry("lib-fin-roadmap", "fin", "Roadmap: zero to quant-ready", "markdown",
             read(os.path.join(SRC, "fin", "roadmap-original.md")), "original", path="finance/roadmap.md", group="Finance journal")
    build_text_track("fin", "Week", "fin-w")
    # replace unit 1 (a placeholder in the text source) with the original week, verbatim
    u1 = next(u for u in P["units"] if u["id"] == "fin-w01")
    t1 = next(t for t in P["topics"] if t["id"] == "fin-w01-t1")
    u1.update({"title": W["title"], "goal": W["focus"], "gate": W["gate"], "origin": "original", "nominalDates": W["dates"]})
    t1.update({"title": W["title"], "origin": "original", "sections": [
        {"kind": "explanation", "title": "Focus", "md": W["focus"]},
        {"kind": "explanation", "title": "Pass this week when", "md": W["gate"]}]})
    for x in W["tasks"]:
        meta = {"legacyId": x["id"], "area": x["track"]}
        if x.get("pending"):
            meta["pending"] = True
            meta["coveredBy"] = "fin-w03-t1"
        links = [{"label": x.get("linkText", "Link"), "url": x["link"]}] if x.get("link") else None
        t = task(id=f"fin-w01-{x['id']}", trackId="fin", unitId="fin-w01", topicId="fin-w01-t1", title=x["title"],
                 type="task", group=AREAS.get(x["track"], x["track"]), minutes=x["mins"], required=not x.get("pending"),
                 detail=x["detail"], links=links, origin="original", tags=[x["track"]], meta=meta)
        t1["taskIds"].append(t["id"])
    add("assessments", {"id": "fin-w01-diagnostic", "trackId": "fin", "unitId": "fin-w01", "kind": "diagnostic",
                        "title": "Week 1 diagnostic", "origin": "original",
                        "note": "Answer closed-book. Write \u201cguess\u201d where you guess. Skip anything personal you'd rather not share.",
                        "questions": [{"id": f"fin-w01-diag-{q['id']}", "area": q["area"], "q": q["q"],
                                       "a": FIN_DIAG_ANSWERS.get(q["id"], ""), "legacyId": q["id"]} for q in W["assessment"]]})
    regroup_weeks("fin")

def regroup_weeks(trackid):
    """Fold consecutive plan weeks into one calendar week (track.json: weekPairs, weekTitles).
    Topics and tasks keep their ids, so progress stays attached; each folded week becomes one study page."""
    meta = json.loads(read(os.path.join(SRC, trackid, "track.json")))
    pairs, titles = meta.get("weekPairs"), meta.get("weekTitles")
    if not pairs:
        return
    old = {u["n"]: u for u in P["units"] if u["trackId"] == trackid}
    assert sorted(n for g in pairs for n in g) == sorted(old), "weekPairs must cover every week exactly once"
    idmap, new_units = {}, []
    for k, grp in enumerate(pairs, 1):
        us = [old[n] for n in grp]
        nid = f"{trackid}-w{k:02d}"
        for u in us:
            idmap[u["id"]] = nid
        origins = {u["origin"] for u in us}
        nu = {"id": nid, "trackId": trackid, "moduleId": us[0]["moduleId"], "n": k, "label": f"Week {k}",
              "title": titles[k - 1],
              "goal": " ".join(u["goal"] for u in us if u.get("goal")),
              "why": " ".join(u.get("why", "") for u in us if u.get("why")),
              "gate": " ".join(u.get("gate", "") for u in us if u.get("gate")),
              "note": "This week holds two plan weeks of the original six-month roadmap: " + " and ".join(f"\u201c{u['title']}\u201d" for u in us) + ". Each has its own study page.",
              "topicIds": [t for u in us for t in u["topicIds"]],
              "checklist": [c for u in us for c in u.get("checklist", [])],
              "origin": origins.pop() if len(origins) == 1 else "adapted", "parts": [u["title"] for u in us]}
        new_units.append(nu)
    first = next(i for i, u in enumerate(P["units"]) if u["trackId"] == trackid)
    P["units"] = [u for u in P["units"] if u["trackId"] != trackid]
    P["units"][first:first] = new_units
    for coll in ("tasks", "topics", "assessments"):
        for o in P[coll]:
            if o.get("unitId") in idmap and o.get("trackId") == trackid:
                o["unitId"] = idmap[o["unitId"]]
    for t in P["topics"]:
        t["prerequisites"] = list(dict.fromkeys(idmap.get(x, x) for x in t["prerequisites"]))
        t["related"] = list(dict.fromkeys(idmap.get(x, x) for x in t["related"]))
        if t["unitId"] in idmap.values():
            t["prerequisites"] = [x for x in t["prerequisites"] if x != t["unitId"]]
    for m in P["modules"]:
        if m["trackId"] == trackid:
            m["unitIds"] = [u["id"] for u in new_units if u["moduleId"] == m["id"]]
            ns = [u["n"] for u in new_units if u["moduleId"] == m["id"]]
            if ns:
                m["span"] = f"Week {ns[0]}" if len(ns) == 1 else f"Weeks {min(ns)} to {max(ns)}"

# model answers for the diagnostic's knowledge questions (new content; personal questions have none)
FIN_DIAG_ANSWERS = {}

def load_fin_answers():
    p = os.path.join(SRC, "fin", "diagnostic-answers.json")
    if os.path.exists(p):
        FIN_DIAG_ANSWERS.update(json.loads(read(p)))

# ====================================================================== validate + write
# ====================================================================== DSA model loops and solutions
# sources/dsa/solutions/<lc or a2z-n>/loop.md (the model 7-step loop) and solutions.md (brute force and every
# optimised approach), each checked by its check.py (tools/check_solutions.py runs them on Python 3.14). Both
# become library documents that the app keeps locked until the problem has a logged attempt (lockedBy).
SOLDIR = os.path.join(SRC, "dsa", "solutions")
LOOP_STEPS = ["1. Constraints", "2. Contract", "3. Brute force", "4. Target complexity", "5. Redundancy",
              "6. Tool and invariant", "7. Plan and adversarial tests", "If you got stuck"]
LABEL = re.compile(r"\[(Certain|Likely|Unclear|Guessing)\]")
SOLREPORT = []

def _sentences(s):
    s = re.sub(r"`[^`]*`", "x", s).strip()
    return len([x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z(\"'*])", s) if x.strip()])

def check_loop(pid, title, text):
    sys.path.insert(0, SOLDIR)
    import harness
    where = f"dsa solutions {pid}/loop.md"
    probs = []
    if not text.startswith(f"# {title}: model 7-step loop\n"):
        probs.append(f"first line must be '# {title}: model 7-step loop'")
    if "```" in text:
        probs.append("no code allowed (fenced block found)")
    secs = harness.md_sections(text)
    heads = [h for h, _ in secs]
    if heads != LOOP_STEPS:
        probs.append(f"sections must be exactly {LOOP_STEPS}, found {heads}")
    body = {h: "\n".join(b) for h, b in secs}
    for h in LOOP_STEPS[:7]:
        if body.get(h, "").count("**Common wrong turn here:**") != 1:
            probs.append(f"'{h}' needs exactly one '**Common wrong turn here:**' line")
    for h, lo, hi in (("5. Redundancy", 1, 1), ("6. Tool and invariant", 1, 2)):
        quotes = [l[1:].strip() for l in body.get(h, "").split("\n") if l.startswith(">")]
        if len(quotes) != 1 or not lo <= _sentences(quotes[0]) <= hi:
            probs.append(f"'{h}' needs one quoted line ('> ...') of {lo}{'' if lo == hi else ' or ' + str(hi)} sentence(s)")
    try:
        tests = harness.loop_tests_text(text)
        if not 4 <= len(tests) <= 6:
            probs.append(f"step 7 needs 4 to 6 tests in its table, found {len(tests)}")
    except Exception as e:  # malformed table cell
        probs.append(f"step 7 table: {e}")
    stuck = body.get("If you got stuck", "").lower()
    for k in ("step 3", "step 5", "step 7"):
        if k not in stuck:
            probs.append(f"'If you got stuck' must cover {k}")
    if not LABEL.search(text):
        probs.append("no [Certain]/[Likely]/[Unclear]/[Guessing] label")
    for x in probs:
        err(f"{where}: {x}")
    return not probs

def check_solutions_md(pid, title, text):
    sys.path.insert(0, SOLDIR)
    import harness
    where = f"dsa solutions {pid}/solutions.md"
    probs = []
    if not text.startswith(f"# {title}: solutions\n"):
        probs.append(f"first line must be '# {title}: solutions'")
    secs = harness.md_sections(text)
    heads = [h for h, _ in secs]
    if not heads or heads[0] != "Brute force":
        probs.append("the first section must be '## Brute force'")
    apps = [h for h in heads if re.match(r"Approach \d+: \S", h)]
    if [int(re.match(r"Approach (\d+)", h).group(1)) for h in apps] != list(range(1, len(apps) + 1)):
        probs.append(f"approach sections must be 'Approach 1: ...', 'Approach 2: ...' in order, found {apps}")
    if not apps:
        probs.append("at least one '## Approach 1: <name>' section is required")
    if "Interview choice" not in heads:
        probs.append("missing '## Interview choice'")
    for h, b in secs:
        blocks = harness.python_blocks(b)
        for i, code in enumerate(blocks):
            try:
                compile(code, f"{pid}:{h}:{i}", "exec")
            except SyntaxError as e:
                probs.append(f"'{h}' block {i + 1} does not compile: {e}")
        if h == "Brute force" or h in apps:
            txt = "\n".join(b)
            need = ["**Idea.**", "**Complexity.**"] + (["**Why it works.**"] if h in apps else [])
            for k in need:
                if k not in txt:
                    probs.append(f"'{h}' is missing {k}")
            cx = re.search(r"\*\*Complexity\.\*\*([^\n]*)", txt)
            if cx and not ("time" in cx.group(1).lower() and "space" in cx.group(1).lower()):
                probs.append(f"'{h}' complexity line must give time and space")
            if not blocks:
                probs.append(f"'{h}' has no python code")
    if not LABEL.search(text):
        probs.append("no [Certain]/[Likely]/[Unclear]/[Guessing] label")
    for x in probs:
        err(f"{where}: {x}")
    return not probs

def build_dsa_solutions():
    if not os.path.isdir(SOLDIR):
        return
    probs = [t for t in P["tasks"] if t["trackId"] == "dsa" and t["type"] == "problem"]
    by = {}
    for t in probs:
        m = t.get("meta") or {}
        key = str(m["lc"]) if m.get("lc") else m.get("a2z")
        if key:
            by[key] = t
    n_loop = n_sol = 0
    for pid in sorted(os.listdir(SOLDIR), key=lambda d: (not d.isdigit(), int(d) if d.isdigit() else 0, d)):
        d = os.path.join(SOLDIR, pid)
        if not os.path.isdir(d) or not re.fullmatch(r"\d+|a2z-\d+", pid):
            continue
        t = by.get(pid)
        if not t:
            err(f"dsa solutions {pid}: no DSA problem task with this LeetCode number or A2Z id")
            continue
        if not os.path.isfile(os.path.join(d, "check.py")):
            err(f"dsa solutions {pid}: check.py missing (every problem needs a checker)")
        for fname, kind in (("loop.md", "loop"), ("solutions.md", "sol")):
            f = os.path.join(d, fname)
            if not os.path.isfile(f):
                err(f"dsa solutions {pid}: {fname} missing")
                continue
            text = read(f)
            ok = check_loop(pid, t["title"], text) if kind == "loop" else check_solutions_md(pid, t["title"], text)
            if not ok:
                continue
            lid = f"lib-dsa-{kind}-{pid}"
            e = libentry(lid, "dsa", text.split("\n", 1)[0][2:].strip(), "markdown", text, "new",
                         path=f"dsa/solutions/{pid}/{fname}",
                         group="DSA 50 model loops" if kind == "loop" else "DSA 50 solutions",
                         description="Locked until you log an attempt on this problem.")
            e["lockedBy"] = t["id"]
            t["meta"]["modelLoop" if kind == "loop" else "solutions"] = lid
            if kind == "loop":
                n_loop += 1
            else:
                n_sol += 1
    def both(ts):
        return sum(1 for t in ts if t["meta"].get("modelLoop") and t["meta"].get("solutions"))
    req = [t for t in probs if t["required"]]
    opt = [t for t in probs if not t["required"]]
    SOLREPORT.append(f"dsa solutions: model loops {n_loop}, solutions {n_sol}; required problems with both "
                     f"{both(req)} of {len(req)}, optional {both(opt)} of {len(opt)}")


def link_lesson_refs():
    """A lesson card's `ref` names a file of the original leetcode project (e.g. claude/19-tries.md or
    knowledge-base-2026-09/19-tries.md). Resolve it by file name to the library document holding that file,
    so the app can show a link instead of a bare path. A ref that matches no library document is an error."""
    by_name = {}
    for e in P["library"]:
        if e["trackId"] == "dsa" and e.get("path", "").startswith("leetcode/"):
            by_name.setdefault(os.path.basename(e["path"]), []).append(e["id"])
    for t in P["topics"]:
        L = t.get("lesson")
        if not L or not L.get("ref"):
            continue
        hits = by_name.get(os.path.basename(L["ref"]), [])
        if len(hits) != 1:
            err(f"{t['id']}: lesson ref {L['ref']} matches {len(hits)} library documents (need exactly 1)")
            continue
        L["refId"] = hits[0]

def validate():
    # cloud sync stores each library document as one Firestore document (limit 1 MiB)
    for lid, txt in LIBTEXT.items():
        if len(txt.encode()) > 900_000:
            err(f"library document {lid} is {len(txt.encode())} bytes; split it below 900 KB so it can sync")
    ids = {k: {o["id"] for o in P[k]} for k in P}
    allt = ids["topics"]
    for t in P["topics"]:
        for x in t["prerequisites"] + t["related"]:
            if x not in allt and x not in ids["units"]:
                err(f"{t['id']}: unknown topic reference {x}")
        for x in t["libraryIds"]:
            if x not in ids["library"]:
                err(f"{t['id']}: unknown library id {x}")
        for x in t["taskIds"]:
            if x not in ids["tasks"]:
                err(f"{t['id']}: unknown task {x}")
    for u in P["units"]:
        if u["moduleId"] not in ids["modules"]:
            err(f"{u['id']}: unknown module")
    for tk in P["tasks"]:
        if tk["unitId"] not in ids["units"] or tk["topicId"] not in allt:
            err(f"{tk['id']}: dangling parent")
        if tk["minutes"] < 0:
            err(f"{tk['id']}: negative minutes")
        if tk["type"] == "drill" and not tk.get("answer"):
            err(f"{tk['id']}: drill without model answer")
    for a in P["assessments"]:
        for tid in a.get("taskIds", []):
            if tid not in ids["tasks"]:
                err(f"{a['id']}: unknown task {tid}")
    for tr in P["tracks"]:
        for k in ("name", "short", "color", "description"):
            if not tr.get(k):
                err(f"track {tr['id']}: missing {k}")

def summarise():
    lines = []
    for tr in P["tracks"]:
        tid = tr["id"]
        ts = [t for t in P["tasks"] if t["trackId"] == tid]
        req = [t for t in ts if t["required"]]
        us = [u for u in P["units"] if u["trackId"] == tid]
        mins = sum(t["minutes"] for t in req)
        orig = sum(1 for t in ts if t["origin"] == "original")
        tr["nominal"]["units"] = len(us)
        tr["nominal"]["requiredHours"] = round(mins / 60, 1)
        tr["nominal"]["allHours"] = round(sum(t["minutes"] for t in ts) / 60, 1)
        lines.append(f"{tid:4} {tr['name']:<38} units={len(us):3} modules={sum(1 for m in P['modules'] if m['trackId']==tid):2} "
                     f"topics={sum(1 for t in P['topics'] if t['trackId']==tid):3} tasks={len(ts):4} required={len(req):4} "
                     f"required_h={mins/60:6.1f} all_h={sum(t['minutes'] for t in ts)/60:6.1f} original_tasks={orig}")
    lines.append(f"library entries={len(P['library'])} bytes={sum(e['bytes'] for e in P['library'])}")
    lines.append(f"assessments={len(P['assessments'])}")
    return lines

def main():
    load_fin_answers()
    build_llm()
    opening_tests("llm", llm_items, llm_keys,
                  lambda w: f"Without notes: what does your Week {w} build do, one way it could be silently wrong, and how would you detect it?",
                  closing=True)
    build_dsa()
    link_lesson_refs()
    build_dsa_solutions()
    build_fin()
    opening_tests("fin", fin_items, fin_keys,
                  lambda w: f"Without notes: what did you build or decide in Week {w}, and what would you now do differently?")
    # every other folder in sources/ with a track.json and unit .txt files is a text-format track
    # (docs/CURRICULUM.md, "Adding a track"); the unit label and id prefix come from its track.json
    extra = []
    for tid in sorted(os.listdir(SRC)):
        d = os.path.join(SRC, tid)
        if tid in ("llm", "dsa", "fin", "library") or not os.path.isfile(os.path.join(d, "track.json")):
            continue
        if not any(f.endswith(".txt") for f in os.listdir(d)):
            continue
        meta = json.load(open(os.path.join(d, "track.json"), encoding="utf-8"))
        label = meta.get("unitLabel", "Day")
        build_text_track(tid, label, meta.get("idPrefix", f"{tid}-{'w' if label == 'Week' else 'd'}"))
        extra.append(tid)
    order = {"llm": 0, "dsa": 1, "fin": 2, "sd": 3, "hld": 4}
    P["tracks"].sort(key=lambda t: (order.get(t["id"], 99), t["id"]))
    for i, t in enumerate(P["tracks"]):
        t["order"] = i
    validate()
    rep = summarise() + SOLREPORT
    content_hash = hashlib.sha256(json.dumps(P, sort_keys=True).encode() + json.dumps(LIBTEXT, sort_keys=True).encode()).hexdigest()[:12]
    now = datetime.now(timezone.utc)
    pack = {"schema": SCHEMA, "version": now.strftime("%Y.%m.%d-") + content_hash, "contentHash": content_hash,
            "generatedAt": now.isoformat(timespec="seconds"), **P}
    os.makedirs(DIST, exist_ok=True)
    with open(os.path.join(DIST, "pack-index.json"), "w", encoding="utf-8") as f:
        json.dump(pack, f, ensure_ascii=False)
    pack["libraryText"] = LIBTEXT
    with open(os.path.join(DIST, "pack.json"), "w", encoding="utf-8") as f:
        json.dump(pack, f, ensure_ascii=False)
    rep += [f"version {pack['version']}", f"errors {len(errors)}", f"warnings {len(warnings)}"]
    rep += ["ERROR " + e for e in errors] + ["WARN " + w for w in warnings]
    open(os.path.join(DIST, "report.txt"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep[:12 + 0]))
    if errors:
        print("\n".join("ERROR " + e for e in errors[:40]))
        sys.exit(1)
    if warnings:
        print("\n".join("WARN " + w for w in warnings[:40]))

if __name__ == "__main__":
    main()

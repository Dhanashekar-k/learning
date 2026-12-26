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
    for dirpath, _, files in os.walk(base):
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
            return f"{m.group(1)}{m.group(2)}{a}{m.group(4)}{b if b is not None else m.group(5)}"
        return f"{m.group(1)}{m.group(2)}{a}"
    return DAYREF.sub(sub, text)

def carry_plan(n_tests):
    """For each test index k (1-based) the earlier test indices whose key items it repeats."""
    return {k: [k - o for o in CARRY_OFFSETS if k - o >= 1] for k in range(1, n_tests + 1)}

def carried_copy(uid, q, src_label):
    """A fresh copy of an earlier question (its own id, so it is answered again)."""
    base = q.get("from") or q["id"]
    return {"id": f"{uid}-cf-{base}", "area": "Carried forward", "from": base, "key": True,
            "q": f"*Carried forward from {src_label}.* " + q["q"], "a": q["a"]}

def dsa_coverage_doc(D, BANK, COV, nc, pos):
    """A generated map: where each NeetCode 150 problem and each Striver A2Z topic lives in DSA 50."""
    where = {}
    for d in D["days"]:
        for p in d["problems"]:
            where[p["url"].rstrip("/").split("/")[-1]] = (pos.get(d["n"]), p["role"])
    out = ["# Coverage map: NeetCode 150 and Striver's A2Z sheet", "",
           "*Generated by the curriculum builder (new, Dec 2026). Day numbers are the 7 + 1 schedule.*", "",
           "Every NeetCode 150 problem is in the plan and required (role *NeetCode 150* where it would otherwise have been optional). "
           "Every Striver A2Z topic is taught on the day listed below; A2Z problems that are not already in the plan sit on that day as an "
           "optional bank. Where A2Z teaches something the original lessons did not, a coverage lesson was added (last table).", "",
           "## NeetCode 150", "", "| Category | Problem | Day | Set |", "|---|---|---|---|"]
    rn = {r["id"]: r["name"] for r in D["roles"]}
    for o in nc.values():
        dd, role = where.get(o["slug"], (None, None))
        out.append(f"| {o['cat']} | {o['id']}. {o['title']} | {dd or 'MISSING'} | {rn.get(role, role)} |")
    out += ["", "## Striver A2Z, by step and topic", "",
            "| Step / topic | Problems | Already in the plan | Optional bank | Taught on |", "|---|---|---|---|---|"]
    A = BANK["all"]
    groups = {}
    for a in A:
        groups.setdefault((a["step"], a["stepTitle"], a["topic"]), []).append(a)
    bankday = {b["a2z"]: b["day"] for b in BANK["items"]}
    for (s, st, tp), xs in sorted(groups.items(), key=lambda kv: (kv[0][0], A.index(kv[1][0]))):
        inplan = [x for x in xs if x.get("lcSlug") in where]
        days = sorted({pos.get(bankday[x["a2z"]]) for x in xs if x["a2z"] in bankday} |
                      {where[x["lcSlug"]][0] for x in inplan})
        out.append(f"| {s}. {st} / {tp} | {len(xs)} | {len(inplan)} | {len(xs) - len(inplan)} | "
                   f"{', '.join('Day ' + str(x) for x in days if x)} |")
    out += ["", "## Coverage lessons added for A2Z topics", "", "| Lesson | Day | Minutes |", "|---|---|---|"]
    for g in COV["gapLessons"]:
        out.append(f"| {g['title']} | {pos.get(g['day'])} | {g['minutes']} |")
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
              "(a checkpoint every seventh day, the Day 40 target) are replaced by the 7 + 1 cycle: tests on Days 8, 16, 24, 32, 40 and 48, the "
              "final on Day 50, and spaced re-derivation on learning days. See *The retention method* in the library.\n\n" + method)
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
    have_slugs = {p["url"].rstrip("/").split("/")[-1] for d in D["days"] for p in d["problems"]}
    BANK = json.loads(read(os.path.join(SRC, "dsa", "a2z-bank.json")))
    for b in BANK["items"]:
        if b.get("lcSlug") in have_slugs:
            err(f"A2Z bank item {b['a2z']} duplicates a plan problem ({b['lcSlug']})")
        byn[b["day"]].setdefault("bank", []).append(b)
    for g in COV["gapLessons"]:
        byn[g["day"]].setdefault("gaps", []).append(g)
    # --- the sequence: seven learning days, then a test day
    learn = [d for d in D["days"] if d["kind"] not in ("checkpoint", "final")]
    finals = [d for d in D["days"] if d["kind"] == "final"]
    cps = {d["n"]: d for d in D["days"] if d["kind"] == "checkpoint"}
    tests = CYC["tests"]
    every = CYC["learnPerTest"]
    seq, k = [], 0
    for i, d in enumerate(learn, 1):
        seq.append(("learn", d))
        if i % every == 0 and k < len(tests):
            seq.append(("test", tests[k])); k += 1
    if k != len(tests):
        err(f"dsa: {len(tests)} tests defined but only {k} blocks of {every} learning days")
    seq += [("final", d) for d in finals]
    for i, (kind, x) in enumerate(seq):
        if kind == "test":
            x["_phase"] = seq[i - 1][1]["phase"]
    pos = {}
    for i, (kind, x) in enumerate(seq, 1):
        if kind == "test":
            pos[x["absorbs"]] = i
            x["_n"] = i
        else:
            pos[x["n"]] = i
    def f50(x):  # DSA 50 day number -> new day number
        return pos.get(x)
    def f40(x):  # DSA 40 day number (original text) -> new day number
        return pos.get(x if x <= 35 else x + 10)
    def rew(d, s):
        return remap_days(s, f40 if d.get("origin", "original") == "original" else f50)

    tr = dict(meta, id="dsa", origin="original", unitLabel="Day")
    tr["roles"] = D["roles"]; tr["kinds"] = dict(D["kinds"], test="Test day"); tr["topics"] = D["topics"]
    tr["sources"] = ["DSA 40 Tracker artifact (5553f49b-cbb2-4e44-942c-f71304356c3a)",
                     "~/Desktop/leetcode on the Mac (knowledge base, August notes, 171 worked problems, problem lists)",
                     "NeetCode 150 list (coverage check)", "Striver's A2Z DSA Sheet, as listed by github.com/geckguy/striver-a2z-sheet (coverage check and optional bank)"]
    tr["methodDocId"] = "lib-dsa-method"
    tr["retentionDocId"] = "lib-dsa-retention"
    mods = {}
    for ph in D["phases"]:
        ns = []
        for i, (kind, x) in enumerate(seq, 1):
            phx = x["_phase"] if kind == "test" else x["phase"]
            if phx == ph["id"]:
                ns.append(i)
        span = (f"Day {ns[0]}" if len(ns) == 1 else f"Days {min(ns)} to {max(ns)}") if ns else ph.get("days", "")
        label = None if ph["id"] == 5 else f"Phase {ph['id']}"
        mods[ph["id"]] = add("modules", {"id": f"dsa-m{ph['id']}", "trackId": "dsa", "order": ph.get("order", ph["id"]),
                                          "title": f"{label}: {ph['name']}" if label else ph["name"], "summary": ph["why"],
                                          "span": span, "unitIds": [], "origin": "new" if ph["id"] == 5 else "original"})
    topicname = {t["id"]: t["name"] for t in D["topics"]}
    REQ = {"drill", "cold", "core", "mixed", "oa", "mock", "nc"}
    retention = read(os.path.join(SRC, "dsa", "retention.md"))
    libentry("lib-dsa-retention", "dsa", "The retention method: 7 + 1 cycles (Dec 2026)", "markdown", retention, "new",
             path="dsa50/retention.md", group="DSA 50")
    coverage_md = dsa_coverage_doc(D, BANK, COV, nc, pos)
    libentry("lib-dsa-coverage", "dsa", "Coverage map: NeetCode 150 and Striver A2Z", "markdown", coverage_md, "new",
             path="dsa50/coverage.md", group="DSA 50")
    for g in COV["gapLessons"]:
        libentry(f"lib-dsa-gap-{g['key']}", "dsa", g["title"], "markdown", read(os.path.join(SRC, "dsa", g["doc"])), "new",
                 path=f"dsa50/{g['doc']}", group="DSA 50 coverage lessons")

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
                 group=rolename[p["role"]], title=f"{p['id']}. {p['title']}", minutes=p["limit"], url=p["url"],
                 source="LeetCode", difficulty=p["diff"], required=p["role"] in REQ,
                 origin="new" if p.get("added") else org, tags=tags, detail=detail,
                 meta={"lc": p["id"], "slug": sl, "role": p["role"], "limit": p["limit"], "dsaTopic": p.get("topic"),
                       "writeup": byslug.get(sl), "nc150": bool(p.get("nc150"))})
        topic["taskIds"].append(t["id"])

    # spaced re-derivation lists: learning day i revisits one core problem from learning days i-1, i-3, i-7, i-15, i-30
    core_of = []
    for d in learn:
        cs = [p for p in d["problems"] if p["role"] in ("core", "nc", "drill")]
        core_of.append(cs)
    used = [0] * len(learn)

    test_qs = {}   # test index -> list of question dicts (authored, before carry)
    learn_i = 0
    for i, (kind, x) in enumerate(seq, 1):
        n = i
        if kind == "test":
            k = tests.index(x) + 1
            cp = cps[x["absorbs"]]
            uid = f"dsa-test{k}"; tid = f"{uid}-t1"
            first = n - every
            sections = [{"kind": "explanation", "title": "Goal", "md": x["goal"]},
                        {"kind": "note", "title": "How a test day works", "md": CYC["howTestDayWorks"]}]
            if x.get("notes"):
                sections.append({"kind": "note", "title": "Notes for today", "md": x["notes"]})
            if cp.get("notes"):
                sections.append({"kind": "note", "title": "From the original checkpoint (kept)", "md": rew(cp, cp["notes"])})
            CL = cp.get("lesson")
            lesson = None
            if CL:
                lesson = {kk: CL.get(kk) for kk in ("derive", "idea", "invariant", "cues", "switch", "traps", "ref")}
                for kk in ("derive", "idea", "invariant"):
                    lesson[kk] = rew(cp, lesson[kk])
                for kk in ("cues", "switch", "traps"):
                    lesson[kk] = [rew(cp, s) for s in (lesson[kk] or [])]
            topic = add("topics", {"id": tid, "trackId": "dsa", "unitId": uid, "title": x["title"], "origin": "new",
                                   "objectives": [], "prerequisites": [], "sections": sections, "lesson": lesson,
                                   "mistakes": [], "refs": [], "checklist": [], "related": [], "taskIds": [],
                                   "libraryIds": ["lib-dsa-retention", "lib-dsa-method"], "dsaTopic": None})
            checklist = [{"id": f"{uid}-b{j}", "text": b["label"], "detail": b["detail"], "minutes": b["min"]}
                         for j, b in enumerate(x["blocks"])]
            add("units", {"id": uid, "trackId": "dsa", "moduleId": f"dsa-m{x['_phase']}", "n": n, "label": f"Day {n}",
                          "title": x["title"], "goal": x["goal"], "note": "", "kind": "test",
                          "covers": f"Days {first} to {n - 1}", "absorbs": f"dsa-d{cp['n']:02d}",
                          "topicIds": [tid], "checklist": checklist, "checklistTitle": "Schedule",
                          "sims": cp.get("sims", []), "origin": "new"})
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
                         group="Test", title=f"{area} ({len(qs)} item{'s' if len(qs) != 1 else ''})",
                         minutes=sum(q.get("min", 3) for q in qs), required=True, origin="new",
                         detail=CYC["areas"].get(area, ""), meta={"assessment": f"{uid}-test"})
                topic["taskIds"].append(t["id"])
            for p in cp["problems"]:
                add_problem(p, uid, tid, topic, cp.get("origin", "original"))
            add("assessments", {"id": f"{uid}-gate", "trackId": "dsa", "unitId": uid, "kind": "problem-set",
                                "title": f"Day {n}: cold set", "origin": cp.get("origin", "original"),
                                "taskIds": [f"dsa-p{p['id']}" for p in cp["problems"] if p["role"] == "cold"],
                                "note": "Cold set. Rates count only first attempts at problems you did not remember."})
            test_qs[k] = [dict(q, id=f"{uid}-{q['id']}") for q in x["questions"]]
            for q in test_qs[k]:
                q.pop("min", None)
            x["_uid"] = uid
            continue

        d = x
        cn = d["n"]; uid = f"dsa-d{cn:02d}"; tid = f"{uid}-t1"
        org = d.get("origin", "original")
        sections = [{"kind": "explanation", "title": "Goal", "md": rew(d, d["goal"])}]
        if d.get("notes"):
            sections.append({"kind": "note", "title": "Notes for today", "md": rew(d, d["notes"])})
        if org == "original" and cn == 1:
            sections.append({"kind": "note", "title": "DSA 50 note (new)", "md": ext_notes.get(1, "")})
        if n != cn or (org == "original" and cn > 45):
            was = f"DSA 50 Day {cn}" + (f", originally DSA 40 Day {cn - 10}" if org == "original" and cn > 45 else "")
            sections.append({"kind": "note", "title": "Renumbered (Dec 2026)",
                             "md": f"This day was {was}. Tests now follow every seven learning days, so the plan was renumbered; "
                                   "day references in this page's text use the new numbers."})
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
        checklist = [{"id": f"{uid}-b{j}", "text": b["label"], "detail": rew(d, b["detail"]), "minutes": b["min"]}
                     for j, b in enumerate(d["blocks"])]
        if kind == "learn":
            learn_i += 1
            picks = []
            for off in (1, 3, 7, 15, 30):
                j = learn_i - off
                if j >= 1 and core_of[j - 1]:
                    p = core_of[j - 1][used[j - 1] % len(core_of[j - 1])]; used[j - 1] += 1
                    picks.append((pos[learn[j - 1]["n"]], p))
            if picks:
                checklist.insert(1 if checklist and "review queue" in checklist[0]["text"].lower() else 0,
                                 {"id": f"{uid}-brs", "text": "Spaced re-derivation",
                                  "detail": "From memory, for each listed problem: the cue, the brute force, the redundancy, the invariant, the complexity. Code only the ones you could not say.",
                                  "minutes": 5 * len(picks)})
        cov_min = sum(p["limit"] for p in d["problems"] if p["role"] == "nc") + sum(g["minutes"] for g in d.get("gaps", []))
        if cov_min:
            at = next((j for j, c in enumerate(checklist) if c["text"].lower().startswith("debrief")), len(checklist))
            parts = []
            if any(p["role"] == "nc" for p in d["problems"]):
                parts.append("the NeetCode 150 problems listed under that heading (full loop, timed, logged)")
            if d.get("gaps"):
                parts.append("the coverage lesson")
            checklist.insert(at, {"id": f"{uid}-bcov", "text": "NeetCode 150 and coverage work",
                                  "detail": "Required since Dec 2026 so that nothing in NeetCode 150 or Striver A2Z is skipped: " + " and ".join(parts) + ".",
                                  "minutes": cov_min})
        add("units", {"id": uid, "trackId": "dsa", "moduleId": f"dsa-m{d['phase']}", "n": n, "label": f"Day {n}",
                      "title": d["title"], "goal": rew(d, d["goal"]), "note": rew(d, d.get("notes") or ""), "kind": d["kind"],
                      "topicIds": [tid], "checklist": checklist, "checklistTitle": "Schedule",
                      "sims": d.get("sims", []), "origin": org})
        mods[d["phase"]]["unitIds"].append(uid)
        if kind == "learn" and picks:
            t = task(id=f"{uid}-respace", trackId="dsa", unitId=uid, topicId=tid, type="review", group="Spaced re-derivation",
                     title=f"Spaced re-derivation: {len(picks)} problem{'s' if len(picks) != 1 else ''} from earlier days",
                     minutes=5 * len(picks), required=True, origin="new",
                     detail=CYC["respaceDetail"],
                     steps=[f"Day {dn}: {p['id']}. {p['title']}" for dn, p in picks],
                     meta={"respace": [f"dsa-p{p['id']}" for _, p in picks]})
            topic["taskIds"].append(t["id"])
        if L:
            t = task(id=f"{uid}-lesson", trackId="dsa", unitId=uid, topicId=tid, type="lesson", group="Lesson",
                     title=f"Lesson: {topicname.get(d.get('topic'), d['title'])}",
                     minutes=next((b["min"] for b in d["blocks"] if "esson" in b["label"]), 45),
                     detail="Write your attempt at the before-the-lesson task first, then study the lesson card.",
                     required=True, origin=org, meta={"wrapper": True})
            topic["taskIds"].append(t["id"])
        for g in d.get("gaps", []):
            t = task(id=f"{uid}-gap-{g['key']}", trackId="dsa", unitId=uid, topicId=tid, type="lesson",
                     group="Coverage lesson (Striver A2Z)", title=g["title"], minutes=g["minutes"], required=True, origin="new",
                     detail=g["summary"], meta={"writeup": f"lib-dsa-gap-{g['key']}"})
            topic["taskIds"].append(t["id"])
        for p in d["problems"]:
            add_problem(p, uid, tid, topic, org)
        for b in d.get("bank", []):
            lim = {"Easy": 15, "Medium": 30, "Hard": 45}.get(b.get("diff") or "", 10)
            t = task(id=f"dsa-a2z-{b['a2z'].split('-')[-1]}", trackId="dsa", unitId=uid, topicId=tid, type="problem",
                     group=rolename["a2z"], title=b["title"], minutes=lim, url=b["url"],
                     source={"leetcode": "LeetCode", "gfg": "GeeksforGeeks", "takeuforward": "takeUforward"}.get(b["platform"], b["platform"]),
                     difficulty=b.get("diff") or None, required=False, origin="new",
                     tags=["Striver A2Z", b["stepTitle"]],
                     detail=(f"Striver A2Z, {b['stepTitle']} / {b['topic']}." + (" LeetCode Premium." if b.get("premium") else "")),
                     meta={"role": "a2z", "limit": lim, "dsaTopic": d.get("topic"), "a2z": b["a2z"], "slug": b.get("lcSlug") or ""})
            topic["taskIds"].append(t["id"])
        if d["kind"] in ("baseline", "final"):
            add("assessments", {"id": f"{uid}-gate", "trackId": "dsa", "unitId": uid, "kind": "problem-set",
                                "title": f"Day {n}: {d['title']}", "origin": org,
                                "taskIds": [f"dsa-p{p['id']}" for p in d["problems"] if p["role"] == "cold"],
                                "note": "Cold set. Rates count only first attempts at problems you did not remember."})
    # --- carry forward: key items return in later tests, and the final day gathers one key from each test
    plan = carry_plan(len(tests))
    for k, x in enumerate(tests, 1):
        uid = x["_uid"]; qs = list(test_qs[k])
        for j in plan[k]:
            src = f"Day {tests[j - 1]['_n']} (test {j})"
            qs += [carried_copy(uid, q, src) for q in test_qs[j] if q.get("key")]
        add("assessments", {"id": f"{uid}-test", "trackId": "dsa", "unitId": uid, "kind": "quiz", "cycle": "test",
                            "title": f"Day {x['_n']}: test on Days {x['_n'] - every} to {x['_n'] - 1}", "origin": "new",
                            "note": CYC["testNote"], "questions": qs})
    fin = finals[0]; fuid = f"dsa-d{fin['n']:02d}"
    fq = [dict(q, id=f"{fuid}-{q['id']}") for q in CYC["final"]["questions"]]
    for q in fq:
        q.pop("min", None)
    for j in range(1, len(tests) + 1):
        keys = [q for q in test_qs[j] if q.get("key")]
        take = keys if j == len(tests) else keys[:1]
        fq += [carried_copy(fuid, q, f"Day {tests[j - 1]['_n']} (test {j})") for q in take]
    add("assessments", {"id": f"{fuid}-test", "trackId": "dsa", "unitId": fuid, "kind": "quiz", "cycle": "test",
                        "title": f"Day {pos[fin['n']]}: final written test", "origin": "new", "note": CYC["testNote"], "questions": fq})
    ftopic = next(t for t in P["topics"] if t["id"] == f"{fuid}-t1")
    t = task(id=f"{fuid}-sec-written", trackId="dsa", unitId=fuid, topicId=ftopic["id"], type="test", group="Test",
             title=f"Final written test ({len(fq)} items)", minutes=CYC["final"]["minutes"], required=True, origin="new",
             detail=CYC["final"]["detail"], meta={"assessment": f"{fuid}-test"})
    ftopic["taskIds"].append(t["id"])
    # stats recomputed for DSA 50 with the coverage additions
    probs = [t for t in P["tasks"] if t["trackId"] == "dsa" and t["type"] == "problem" and t["meta"].get("role") != "a2z"]
    tr["stats"] = {"total": len(probs), "easy": sum(1 for t in probs if t.get("difficulty") == "Easy"),
                   "medium": sum(1 for t in probs if t.get("difficulty") == "Medium"),
                   "hard": sum(1 for t in probs if t.get("difficulty") == "Hard"),
                   "assessment": sum(1 for t in probs if t["meta"]["role"] in ("cold", "mixed", "oa", "mock")),
                   "required": sum(1 for t in probs if t["required"]), "neetcode": sum(1 for t in probs if t["meta"].get("nc150")),
                   "a2zBank": len(BANK["items"]), "tests": len(tests) + 1}
    tr["cycle"] = {"learnPerTest": every, "testDays": [x["_n"] for x in tests], "finalDay": pos[fin["n"]]}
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
        topic = {"id": tid, "trackId": trackid, "unitId": uid, "title": src["title"], "origin": "new", "objectives": [],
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
                "title": src["title"], "goal": head.get("goal", ""), "why": "", "note": "", "gate": "", "kind": "test",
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
    rep = summarise()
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

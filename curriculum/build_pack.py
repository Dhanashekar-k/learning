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
    tr = dict(meta, id="dsa", origin="original", unitLabel="Day")
    tr["roles"] = D["roles"]; tr["kinds"] = D["kinds"]; tr["topics"] = D["topics"]; tr["stats"] = D["stats"]
    tr["sources"] = ["DSA 40 Tracker artifact (5553f49b-cbb2-4e44-942c-f71304356c3a)",
                     "~/Desktop/leetcode on the Mac (knowledge base, August notes, 171 worked problems, problem lists)"]
    tr["methodDocId"] = "lib-dsa-method"
    mods = {}
    for ph in D["phases"]:
        ns = [d["n"] for d in D["days"] if d["phase"] == ph["id"]]
        span = (f"Day {ns[0]}" if len(ns) == 1 else f"Days {min(ns)} to {max(ns)}") if ns else ph.get("days", "")
        label = None if ph["id"] == 5 else f"Phase {ph['id']}"
        mods[ph["id"]] = add("modules", {"id": f"dsa-m{ph['id']}", "trackId": "dsa", "order": ph.get("order", ph["id"]),
                                          "title": f"{label}: {ph['name']}" if label else ph["name"], "summary": ph["why"],
                                          "span": span, "unitIds": [], "origin": "new" if ph["id"] == 5 else "original"})
    topicname = {t["id"]: t["name"] for t in D["topics"]}
    REQ = {"drill", "cold", "core", "mixed", "oa", "mock"}
    for d in D["days"]:
        n = d["n"]; uid = f"dsa-d{n:02d}"; tid = f"{uid}-t1"
        org = d.get("origin", "original")
        sections = [{"kind": "explanation", "title": "Goal", "md": d["goal"]}]
        if d.get("notes"):
            sections.append({"kind": "note", "title": "Notes for today", "md": d["notes"]})
        old_n = n - (10 if org == "original" and ext_notes and n > 45 else 0)
        if org == "original" and old_n in ext_notes and old_n == n:
            sections.append({"kind": "note", "title": "DSA 50 note (new)", "md": ext_notes[old_n]})
        if org == "original" and n > 45:
            sections.append({"kind": "note", "title": "DSA 50 note (new)",
                             "md": f"This is the original DSA 40 Day {n - 10}, unchanged. In DSA 50 it is Day {n}; references to Days 36 to 40 in its text mean Days 46 to 50."})
        L = d.get("lesson")
        lesson = None
        if L:
            lesson = {k: L.get(k) for k in ("derive", "idea", "invariant", "cues", "switch", "traps", "ref")}
        libs = []
        if d.get("topic"):
            for key in DSA_TOPIC_FILES.get(d["topic"], []):
                r = resolve(key)
                if r and r not in libs:
                    libs.append(r)
        topic = add("topics", {"id": tid, "trackId": "dsa", "unitId": uid, "title": d["title"], "origin": org,
                               "objectives": [], "prerequisites": [], "sections": sections, "lesson": lesson,
                               "mistakes": [], "refs": [], "checklist": [], "related": [], "taskIds": [],
                               "libraryIds": libs, "dsaTopic": d.get("topic")})
        checklist = [{"id": f"{uid}-b{i}", "text": b["label"], "detail": b["detail"], "minutes": b["min"]}
                     for i, b in enumerate(d["blocks"])]
        add("units", {"id": uid, "trackId": "dsa", "moduleId": f"dsa-m{d['phase']}", "n": n, "label": f"Day {n}",
                      "title": d["title"], "goal": d["goal"], "note": d.get("notes") or "", "kind": d["kind"],
                      "topicIds": [tid], "checklist": checklist, "checklistTitle": "Schedule",
                      "sims": d.get("sims", []), "origin": org})
        mods[d["phase"]]["unitIds"].append(uid)
        if L:
            t = task(id=f"{uid}-lesson", trackId="dsa", unitId=uid, topicId=tid, type="lesson", group="Lesson",
                     title=f"Lesson: {topicname.get(d.get('topic'), d['title'])}",
                     minutes=next((b["min"] for b in d["blocks"] if "esson" in b["label"]), 45),
                     detail="Write your attempt at the before-the-lesson task first, then study the lesson card.",
                     required=True, origin=org, meta={"wrapper": True})
            topic["taskIds"].append(t["id"])
        for p in d["problems"]:
            m = re.search(r"/problems/([a-z0-9-]+)", p["url"])
            sl = m.group(1) if m else ""
            t = task(id=f"dsa-p{p['id']}", trackId="dsa", unitId=uid, topicId=tid, type="problem",
                     group=next(r["name"] for r in D["roles"] if r["id"] == p["role"]),
                     title=f"{p['id']}. {p['title']}", minutes=p["limit"], url=p["url"], source="LeetCode",
                     difficulty=p["diff"], required=p["role"] in REQ, origin=org,
                     tags=[t for t in [p.get("topic")] if t],
                     meta={"lc": p["id"], "slug": sl, "role": p["role"], "limit": p["limit"], "dsaTopic": p.get("topic"),
                           "writeup": byslug.get(sl)})
            topic["taskIds"].append(t["id"])
        # assessment sets: checkpoints and simulations are problem sets
        if d["kind"] in ("baseline", "checkpoint", "final"):
            add("assessments", {"id": f"{uid}-gate", "trackId": "dsa", "unitId": uid, "kind": "problem-set",
                                "title": f"Day {n}: {d['title']}", "origin": org,
                                "taskIds": [f"dsa-p{p['id']}" for p in d["problems"] if p["role"] == "cold"],
                                "note": "Cold set. Rates count only first attempts at problems you did not remember."})
    add("tracks", tr)
    return byslug

FIN_AREAS = {"assess": "Assessment", "money": "Personal finance", "markets": "Markets", "quant": "Math and quant",
             "code": "Programming", "review": "Review"}

# ====================================================================== unit text format (new tracks)
HDR = re.compile(r"^=== *(\d+) *\| *([a-z0-9-]+) *\| *(.+?)\s*$")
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
                cur = {"n": int(m.group(1)), "moduleId": m.group(2), "title": m.group(3), "_head": {}, "_sections": [], "_file": os.path.basename(fp)}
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
    files = sorted(os.path.join(SRC, trackid, f) for f in os.listdir(os.path.join(SRC, trackid)) if f.endswith(".txt"))
    modules, units = parse_units(trackid, unit_label, files)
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
                    q, a, area, mode = [], [], "", "q"
                    for x in b:
                        if x.startswith("= "):
                            mode = "a"; a.append(x[2:]); continue
                        if x.startswith("area: "):
                            area = x[6:].strip(); continue
                        (a if mode == "a" else q).append(x[2:] if (mode == "a" and x.startswith("  ")) else x)
                    qs.append({"id": f"{uid}-a{i}", "area": area, "q": "\n".join(q).strip(), "a": "\n".join(a).strip()})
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
    disambiguate(trackid)
    add("tracks", tr)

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
              "note": "This week holds two plan weeks of the original six-month roadmap: " + " and ".join(f"\u201c{u['title']}\u201d" for u in us) + ". Each has its own study page below.",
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
    build_dsa()
    build_fin()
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

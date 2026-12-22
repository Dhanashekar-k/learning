#!/usr/bin/env python3
"""Turn the old trackers' saved data into a one-time import file for the study platform.

Usage: python3 make_legacy_import.py <backup-folder> <output.json>

The backup folder is the one taken on 2026-12-22 (dsa40/, finance/, llm-study-tracker-old/ with db/*.jsonl).
The output contains your own answers and ticks: keep it private (it is git-ignored) and import it in
Settings > "Import from the old trackers". Importing twice is harmless: existing records are never overwritten.
"""
import json, os, sys
from datetime import datetime, timezone

def rows(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]

def ms(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)

def main(src, out):
    records, skipped = [], []
    # ---- Finance and quant journal: week 1 ticks and diagnostic answers
    for r in rows(os.path.join(src, "finance/db/progress.jsonl")):
        if r["id"] != "w01":
            skipped.append(f"finance progress {r['id']}: no matching week in the new curriculum"); continue
        for tid, on in (r["data"].get("done") or {}).items():
            if on:
                records.append({"key": f"task:fin-w01-{tid}", "mode": "if-absent",
                                "value": {"status": "done", "completedAt": ms(r["updatedAt"]), "statusAt": ms(r["updatedAt"]), "imported": "finance-journal"}})
        if r["data"].get("hours") is not None:
            records.append({"key": "time:legacy-fin-w01", "mode": "if-absent",
                            "value": {"targetId": "fin-w01", "trackId": "fin", "minutes": round(60 * float(r["data"]["hours"])), "date": r["updatedAt"][:10], "note": "Hours logged in the finance journal"}})
        if r["data"].get("review"):
            records.append({"key": "note:legacy-fin-w01-review", "mode": "if-absent",
                            "value": {"md": r["data"]["review"], "title": "Week 1 review (finance journal)", "trackId": "fin", "target": {"type": "unit", "id": "fin-w01"}, "createdAt": ms(r["updatedAt"])}})
    for r in rows(os.path.join(src, "finance/db/answers.jsonl")):
        if r["id"] != "w01":
            skipped.append(f"finance answers {r['id']}"); continue
        for qid, text in (r["data"].get("a") or {}).items():
            if text and text.strip():
                records.append({"key": f"answer:fin-w01-diag-{qid}", "mode": "if-absent", "value": {"text": text, "imported": "finance-journal"}})
    for name in ("notes", "questions"):
        for r in rows(os.path.join(src, f"finance/db/{name}.jsonl")):
            d = r["data"]
            md = d.get("text", "") + (("\n\n**Answer:** " + d["answer"]) if d.get("answer") else "")
            records.append({"key": f"note:legacy-fin-{name}-{r['id']}", "mode": "if-absent",
                            "value": {"md": md, "title": f"Finance journal {name[:-1]}", "trackId": "fin", "createdAt": d.get("ts") or ms(r["updatedAt"])}})
    # ---- DSA 40 tracker: start date, schedule checkboxes, day notes, attempts
    main_rows = {r["id"]: r["data"] for r in rows(os.path.join(src, "dsa40/db/main.jsonl"))}
    starts = {}
    if main_rows.get("meta", {}).get("startedAt"):
        starts["dsa"] = main_rows["meta"]["startedAt"]
    for key, d in main_rows.items():
        if not key.startswith("day-") or d.get("del"):
            continue
        n = int(key[4:])
        if not 1 <= n <= 40:
            continue
        uid = f"dsa-d{n:02d}"
        checks = {f"{uid}-b{i}": True for i, v in (d.get("blocks") or {}).items() if v}
        value = {"checklist": checks}
        if d.get("startedAt"): value["startedAt"] = d["startedAt"]
        if d.get("doneAt"): value["doneAt"] = d["doneAt"]
        records.append({"key": f"unit:{uid}", "mode": "merge-map", "value": value})
        if d.get("note"):
            records.append({"key": f"note:legacy-dsa-{uid}", "mode": "if-absent",
                            "value": {"md": d["note"], "title": f"Day {n} note (DSA 40)", "trackId": "dsa", "target": {"type": "unit", "id": uid}, "createdAt": d.get("u") or 0}})
        if d.get("discovery"):
            records.append({"key": f"answer:{uid}-t1-discovery", "mode": "if-absent", "value": {"text": d["discovery"], "revealed": bool(d.get("revealed"))}})
        for pid in d.get("carried") or []:
            records.append({"key": f"task:dsa-p{pid}", "mode": "if-absent", "value": {"status": "todo", "imported": "dsa40-carried"}})
    for r in rows(os.path.join(src, "dsa40/db/attempts.jsonl")):
        a = r["data"]
        if a.get("del") or not a.get("pid"):
            continue
        records.append({"key": f"attempt:{r['id']}", "mode": "if-absent", "value": {
            "taskId": f"dsa-p{a['pid']}", "t": a.get("t"), "review": bool(a.get("review")), "prior": a.get("prior"), "hint": a.get("hint", 0),
            "result": a.get("result"), "explain": a.get("explain") is not False, "minutes": a.get("minutes"), "tags": a.get("tags", []),
            "approach": a.get("approach", ""), "why": a.get("why", ""), "code": a.get("code", ""), "feedback": a.get("feedback", "")}})
    # ---- LLM trackers: record what was found, even when nothing was ticked
    old_progress = rows(os.path.join(src, "llm-study-tracker-old/db/progress.jsonl"))
    if not old_progress:
        skipped.append("LLM Study Tracker: no ticked items, notes or drill answers were saved")
    skipped.append("LLM Research Year: no progress saved (created 2026-12-21)")
    skipped.append("Finance journal 'current week' pointer: not imported, the new app has no current-week pointer")
    if starts:
        records.append({"key": "settings:main", "mode": "merge-map", "value": {"trackStart": starts}})
    out_obj = {"kind": "study-platform-legacy", "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "sources": ["Finance and quant journal (44b638c8)", "DSA 40 Tracker (5553f49b)", "LLM Study Tracker (b5d4ee4f)", "LLM Research Year (ee855066)"],
               "records": records, "skipped": skipped}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(out_obj, f, ensure_ascii=False, indent=1)
    kinds = {}
    for r in records:
        kinds[r["key"].split(":")[0]] = kinds.get(r["key"].split(":")[0], 0) + 1
    print(f"{len(records)} records {kinds}; skipped: {len(skipped)}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

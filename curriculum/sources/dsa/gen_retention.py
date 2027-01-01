"""
Retention bank + end-of-day draw (new, Jan 2027).

Shekar's design: required (core) problems stay on their day; the true optionals
(stretch / more / drill) are pooled into one bank tagged by origin day and concept.
At the END of each learning day from Day 5 on, after the day's required work, a
~60-minute "Retention draw" pulls a small spaced set from the bank of PRIOR days
only, unlabeled (the problem's concept is hidden so he classifies it himself).

This sits alongside the existing spaced re-derivation / test machinery in
retention.md; it does NOT touch cold / oa / mock / mixed problems, which that
machinery owns. It only pools stretch/more/drill.

The draw is time-boxed, not count-fixed: ~60 min of easy+medium, typically ~3
problems. The selection is deterministic given the completed-day set, so the app
can reproduce it; the app filters out problems already solved and may re-draw.
"""

OPTIONAL_ROLES = {"stretch", "more", "drill"}
# The mixed optional block is sized by PROBLEM COUNT, not a time cap: it replaces the day's
# same-topic optional set (which ran ~15-20 problems) with a mixed set of the same substance,
# drawn from prior days' topics. Same volume, interleaved.
DRAW_MIN_N = 10         # fewest problems in the mixed draw
DRAW_MAX_N = 15         # most problems in the mixed draw
BANK_MIN = 60           # retained only as a soft "at least an hour" hint in the block text


def build_bank(learning_days, exclude_slugs=None):
    """learning_days: list of {day, topic, problems:[{id,diff,role,topic,...}]} in order.
    exclude_slugs: LeetCode url-slugs to keep OUT of the bank (the NeetCode 150 set, which must
    stay on its day as coverage). Returns the bank: a flat list of optional problems tagged with
    originDay + concept."""
    exclude_slugs = exclude_slugs or set()
    bank = []
    for d in learning_days:
        day_n = d["day"]
        for p in d.get("problems", []):
            if not isinstance(p, dict):
                continue
            slug = p.get("url", "").rstrip("/").split("/")[-1]
            if slug in exclude_slugs:
                continue
            if p.get("role") in OPTIONAL_ROLES:
                bank.append({
                    "id": p["id"],
                    "title": p.get("title", ""),
                    "url": p.get("url", ""),
                    "diff": p.get("diff", "Medium"),
                    # concept = the problem's own topic if tagged, else the day's topic
                    "concept": p.get("topic") or d.get("topic") or "mixed",
                    "originDay": day_n,
                })
    return bank


def draw_block(day_n):
    """The end-of-day retention block for a learning day. The actual problem
    selection happens in the app from the bank (prior days, not-yet-done,
    concept-spaced); the curriculum emits the block, its budget and its rules so
    it is consistent and costless. Unlabeled by construction."""
    detail = (
        f"Your mixed optional set: {DRAW_MIN_N} to {DRAW_MAX_N} problems drawn from the days "
        "BEFORE today, done after today's required problems. This is the same amount of optional "
        "practice as before, but MIXED across earlier topics instead of all on one topic. The app "
        "picks them from days you have already passed, favouring concepts you have not touched in a "
        "while and never re-serving one you have already cleared.\n\n"
        "The problems arrive UNLABELLED: you get the statement only, no topic. For each one, first "
        "name the move and the cue that gives it away, then solve it from a blank editor. This is the "
        "retention test: if today's idea is all you can reach for, that is exactly the bias this is "
        "here to break. Plan on roughly an hour or more; log each with a spoken note (the audio box) "
        "and bring back only the ones that stumped you."
    )
    return {
        "_id": f"dsa-d{day_n:02d}-retdraw",
        "label": "Mixed optional set (from earlier days)",
        "min": 0,          # optional reservoir, like the same-topic optionals it replaces: not counted in the day's required minutes
        "optional": True,
        "detail": detail,
        "kind": "retention-draw",
        "bankDraw": True,          # app reads this to render the draw from the bank
        "drawMin": DRAW_MIN_N,
        "drawMax": DRAW_MAX_N,
        "priorDaysOnly": True,
        "unlabeled": True,
    }


def add_a2z(bank, a2z_items, exclude_slugs=None, have_ids=None):
    """Fold usable Striver A2Z problems into the bank: only those with a real LeetCode slug
    AND a difficulty (skips platform-specific pattern drills and untagged entries). Excludes
    NeetCode 150 slugs and problems already in the plan (by id). Tagged with originDay + concept
    like the rest. Returns the count added."""
    exclude_slugs = exclude_slugs or set()
    have_ids = have_ids or set()
    added = 0
    seen = {it["id"] for it in bank}
    for it in a2z_items:
        slug = it.get("lcSlug") or ""
        diff = it.get("diff") or ""
        if not slug or not diff:
            continue
        if slug in exclude_slugs:
            continue
        # derive a numeric id from slug if possible; else keep slug as id
        pid = it.get("id")
        if pid is None:
            # A2Z items have no LeetCode number; use the slug as a stable string id
            pid = f"a2z:{slug}"
        if pid in seen or pid in have_ids:
            continue
        bank.append({
            "id": pid,
            "title": it.get("title", ""),
            "url": f"https://leetcode.com/problems/{slug}/",
            "diff": diff,
            "concept": (it.get("topic") or "mixed"),
            "originDay": it.get("day") or 1,
            "source": "a2z",
        })
        seen.add(pid); added += 1
    return added


def add_company(bank, company_items, exclude_slugs=None, have_ids=None, existing_urls=None):
    """Fold FAANG+ company-tagged problems (factual mapping) into the bank. Each carries its
    concept, originDay (the day its concept is first taught, so prior-days gating works), the
    companies that ask it, and a recent flag. Excludes NeetCode 150 and anything already present
    (by id or url). Returns count added."""
    exclude_slugs = exclude_slugs or set()
    have_ids = have_ids or set()
    existing_urls = existing_urls or set()
    seen_ids = {it["id"] for it in bank}
    seen_urls = {it.get("url","") for it in bank} | existing_urls
    added = 0
    for it in company_items:
        slug = it["url"].rstrip("/").split("/")[-1]
        if slug in exclude_slugs: continue
        if it["id"] in seen_ids or it["url"] in seen_urls: continue
        bank.append({
            "id": it["id"], "title": it["title"], "url": it["url"], "diff": it["diff"],
            "concept": it["concept"], "originDay": it["originDay"],
            "companies": it.get("companies", []), "recent": it.get("recent", False),
            "source": "company",
        })
        seen_ids.add(it["id"]); seen_urls.add(it["url"]); added += 1
    return added

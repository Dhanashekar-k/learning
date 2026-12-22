#!/usr/bin/env python3
"""One-off migration (2026-12-22): System Design and HLD+LLD from 40 to 50 days, in the order of the
System Design School roadmap. Existing days are moved (renumbered, with every id and "Day N" reference
rewritten), ten new days per track are merged in from curriculum/staging/, and existing days gain
System Design School readings, solution comparisons and extra practice.

Already applied on 2026-12-22 (it read the new days from curriculum/staging/, since merged into sources/). Kept as a record; do not run again.
It rewrites sources/sd/*.txt and sources/hld/*.txt; the previous files are kept in git history."""
import os, re, sys, glob

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "sources")
SDS = "https://systemdesignschool.io"

SD_MAP = {**{i: i for i in range(1, 14)},
          33: 22, 34: 23, 35: 24, 36: 25, 37: 26,
          22: 28, 23: 29, 24: 30, 14: 31, 15: 32, 16: 33, 17: 34, 18: 35, 19: 36, 20: 37, 21: 38,
          26: 39, 27: 40, 28: 41, 29: 42, 25: 43, 30: 45, 31: 46, 32: 47,
          38: 48, 39: 49, 40: 50}
HLD_MAP = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 9: 6, 8: 7, 13: 8, 6: 9, 10: 10, 14: 12,
           25: 13, 26: 14, 27: 15, 28: 16, 29: 17, 30: 18, 31: 19,
           12: 20, 11: 21, 23: 24, 22: 25,
           32: 27, 33: 28, 34: 29, 35: 30, 36: 31, 37: 32, 38: 33,
           17: 34, 16: 35, 20: 36, 21: 37, 7: 39, 24: 40,
           18: 41, 19: 42, 15: 45, 39: 49, 40: 50}
assert sorted(SD_MAP) == list(range(1, 41)) and len(set(SD_MAP.values())) == 40
assert sorted(HLD_MAP) == list(range(1, 41)) and len(set(HLD_MAP.values())) == 40
MAPS = {"sd": SD_MAP, "hld": HLD_MAP}

SD_MODULES = [  # (id, first, last, title, summary, gate)
    ("sd-m1", 1, 5, "Module 1: Foundations and requirements",
     "DDIA 2e chapters 1–2 and the System Design School primer. Trade-offs, nonfunctional requirements, reliability, scalability and maintainability.",
     "You can turn a vague product into measurable requirements (percentiles, availability, load parameters) and argue a trade-off in both directions."),
    ("sd-m2", 6, 13, "Module 2: Data models, storage engines and encoding",
     "DDIA 2e chapters 3–5. How data is shaped, laid out on disk, indexed, and encoded so that old and new code can read it.",
     "You have built a working log-structured key-value store with compaction, can explain LSM vs B-tree amplification trade-offs, and can say which schema changes are backward and forward compatible."),
    ("sd-m3", 14, 19, "Module 3: Scaling reads: load balancing, caching and approximate structures",
     "The roadmap's scaling branch: stateless services and load balancing, read/write separation, caching, push vs pull and fan-out, probabilistic data structures.",
     "You can size a stateless tier, choose a cache pattern and defend it against stampedes and hot keys, compute fan-out costs, and size a Bloom filter."),
    ("sd-m4", 20, 26, "Module 4: Services, messaging, batch and streams",
     "Synchronous and asynchronous microservices, then DDIA 2e chapters 11–13: batch processing, streams and the philosophy of streaming systems.",
     "You can make a call chain survive slow dependencies, build an idempotent consumer with an outbox, and explain event time, windows and exactly-once processing."),
    ("sd-m5", 27, 38, "Module 5: Storage choices, transactions, replication and sharding",
     "Choosing stores, then DDIA 2e chapters 8, 6 and 7: what transactions promise, keeping copies, and splitting data across machines.",
     "You can choose a store per data set, name the isolation anomaly in a timeline, explain each replication-lag anomaly, compute quorum overlaps and build a consistent-hash ring."),
    ("sd-m6", 39, 47, "Module 6: Failure, consistency and consensus",
     "DDIA 2e chapters 9–10 with distributed transactions and sagas: networks, clocks, linearizability, ordering and Raft.",
     "You can reason about partial failure and clocks, explain linearizability and CAP precisely, design a saga with compensations, and walk through Raft's election and commit."),
    ("sd-m7", 48, 50, "Module 7: Responsibility and synthesis",
     "DDIA 2e chapter 14, then choosing data systems for whole products and the final assessment.",
     "You can choose and justify a data architecture end to end and pass the final assessment."),
]
HLD_MODULES = [
    ("hld-m1", 1, 4, "Module 1: Method and building blocks",
     "The six-step method on a 45-minute clock, estimation, building blocks and API design.",
     "You can run the six steps on a fresh prompt in 45 minutes and produce estimates and an API without notes."),
    ("hld-m2", 5, 12, "Module 2: Read-heavy systems and caching",
     "URL shortener, ID generation, distributed cache, autocomplete, rate limiter, news feed and top-K, then a timed mock.",
     "Checkpoint 1 scored with the rubric: every deep dive names a bottleneck and a number."),
    ("hld-m3", 13, 19, "Module 3: Low-level design foundations",
     "Object modelling, SOLID with counterexamples, design patterns, concurrency and the machine-coding routine.",
     "Checkpoint 2: a working, tested low-level design in 90 minutes."),
    ("hld-m4", 20, 26, "Module 4: Asynchronous, real-time and streaming systems",
     "Notifications and webhooks, chat, a message queue, an online judge, a job scheduler, metrics and an ad click aggregator.",
     "You can design a queue-centred system end to end, with delivery guarantees, idempotency and back pressure."),
    ("hld-m5", 27, 33, "Module 5: Machine coding",
     "Seven timed machine-coding problems with an extension requirement each.",
     "Each problem runs, is tested, and absorbs its extension without rewriting existing classes."),
    ("hld-m6", 34, 40, "Module 6: Storage, transactions and consistency",
     "Dropbox, video streaming, ticketing, payments, Google Docs and a Dynamo-style store, then a second timed mock.",
     "Checkpoint 3 scored with the rubric, with correct consistency reasoning in every deep dive."),
    ("hld-m7", 41, 45, "Module 7: Geospatial, search and crawling",
     "Proximity search, ride-hailing, Google Maps, post search and a web crawler.",
     "You can choose a geospatial index, design an inverted index with sharding, and explain a crawler's politeness and deduplication."),
    ("hld-m8", 46, 50, "Module 8: AI systems and the finals",
     "RAG, LLM chat serving and a coding agent, then the final mock and readout.",
     "You can design an LLM system with its cost, latency and evaluation story, and pass the final HLD and LLD mock."),
]

def sol(slug, title):
    return f"{SDS}/problems/{slug}/solution", title

# extra tasks appended to existing days (keyed by OLD day number); refs appended likewise
SD_EXTRA = {
    1: ["- [read 20] System Design School primer: \"What is system design?\" and \"Core design challenges\" | https://systemdesignschool.io/primer | System Design School"],
    4: ["- [read 20] System Design School primer: \"Designing for scale\" (estimating the load, decomposition, vertical and horizontal scaling) | https://systemdesignschool.io/primer | System Design School"],
    5: ["- [read 10] System Design School primer: \"Adapting to changing business requirements\" | https://systemdesignschool.io/primer | System Design School"],
    6: ["- [read 20] System Design School: Technology choices | https://systemdesignschool.io/technologies/technology-choices | System Design School"],
    12: ["- [read 15] System Design School: Asynchronous jobs | https://systemdesignschool.io/patterns/asynchronous-jobs | System Design School"],
    15: ["- [read 20] System Design School: Consistency models | https://systemdesignschool.io/domain-knowledge/consistency-models | System Design School"],
    18: ["- [read 15] System Design School: Consistent hashing | https://systemdesignschool.io/fundamentals/consistent-hashing | System Design School"],
    22: ["- [read 15] System Design School primer: \"Contention and concurrency\" (Consistency and tradeoffs) | https://systemdesignschool.io/primer | System Design School"],
    26: ["- [read 20] System Design School: Distributed system theory | https://systemdesignschool.io/domain-knowledge/distributed-system-theory | System Design School"],
    29: ["- [read 15] System Design School primer: \"The CAP theorem\" and \"Consistency models\" | https://systemdesignschool.io/primer | System Design School"],
    35: ["- [read 15] System Design School: Message queue | https://systemdesignschool.io/fundamentals/message-queue | System Design School"],
    39: ["- [read 20] System Design School: The template (one diagram for most questions) | https://systemdesignschool.io/template | System Design School"],
}

def cmp(slug, name):
    return f"- [read 30] Compare with System Design School: {name} (solution); list three differences and decide which you would keep | {SDS}/problems/{slug}/solution | System Design School"

def sketch(slug, name, mins=25):
    return (f"- [design {mins}] Sketch: {name} in {mins} minutes (requirements, estimates, diagram, one deep dive), then read the System Design School solution | {SDS}/problems/{slug}/solution | System Design School")

HLD_EXTRA = {
    1: [f"- [read 25] System Design School primer: \"Problem decomposition framework\" and \"Interview step-by-step\" (Design Twitter) | {SDS}/primer | System Design School"],
    2: [f"- [exercise 30] Estimate three System Design School problems before reading them: Pastebin, Instagram, ad click aggregator (QPS, storage per year, bandwidth) | {SDS}/problems | System Design School",
        "  check: Three estimates with every assumption written down."],
    3: [f"- [read 30] System Design School primer: \"Main components\" and the master template | {SDS}/primer | System Design School"],
    4: ["- [design 30] API design practice: an Amazon Locker service",
        "  Resources, endpoints, request and response bodies, error codes, idempotency for \"reserve a locker\" and \"pick up with a code\", and pagination for a courier's deliveries.",
        "  check: Every write endpoint is idempotent or says why not; every error has a status code."],
    5: [cmp("url-shortener", "URL shortener"), sketch("pastebin", "Pastebin")],
    9: ["- [design 30] Variant: IDs across three regions with no coordination at request time",
        "  Lay out the bits, say how region and worker ids are assigned, and what happens on clock regression.",
        "  check: A bit layout with the year it runs out, and a clock-regression policy."],
    8: [cmp("distributed-cache", "Distributed cache")],
    13: [cmp("typeahead", "Typeahead"), f"- [read 15] System Design School: Tries and prefix search | {SDS}/technologies/tries-and-prefix-search | System Design School"],
    6: [cmp("rate-limiter", "Distributed rate limiter")],
    10: [cmp("news-feed", "News feed"), sketch("instagram", "Instagram")],
    14: [f"- [design 45] Second mock: Twitter, 45 minutes, scored with the same rubric; then read the System Design School solution | {SDS}/problems/twitter/solution | System Design School"],
    12: [sketch("webhook", "Webhook delivery", 30)],
    11: [cmp("chatapp", "Chat app"), sketch("live-comments", "Live comments")],
    23: [cmp("job-scheduler", "Distributed job scheduler")],
    22: [cmp("metrics-monitoring", "Metrics monitoring")],
    17: [cmp("dropbox", "Dropbox")],
    16: [cmp("youtube", "YouTube"), sketch("netflix", "Netflix")],
    20: [cmp("ticketmaster", "Ticketmaster"), sketch("online-auction", "Online auction")],
    21: [cmp("payment-system", "Payment system"), sketch("robinhood", "Robinhood (stock trading)")],
    7: [cmp("distributed-kv-store", "Distributed key-value store")],
    24: [f"- [design 45] Second mock: Google Calendar, 45 minutes, scored with the rubric; then read the System Design School solution | {SDS}/problems/google-calendar/solution | System Design School"],
    18: [cmp("yelp", "Yelp"), sketch("tinder", "Tinder")],
    19: [cmp("uber", "Uber"), sketch("local-delivery", "Local delivery (Gopuff)")],
    15: [cmp("web-crawler", "Web crawler"), sketch("news-aggregator", "News aggregator")],
    25: ["- [design 35] Model an Amazon Locker system: classes, enums, relationships and the pickup-code flow",
         "  check: A class diagram (text is fine) and the sequence of calls for deliver, notify and pick up."],
    26: ["- [exercise 30] Refactor exercise: write a 60-line NotificationService that violates single responsibility and open-closed on purpose, then refactor it",
         "  check: Adding a new channel (push) needs no edit to existing classes."],
    27: ["- [code 30] A rate-limiter factory with dependency injection",
         "  Choose token bucket or sliding window from configuration; inject the clock so tests control time.",
         "  check: Tests that advance a fake clock and pass for both algorithms."],
    28: ["- [code 35] Observer and strategy: a stock-price alert system",
         "  Subscribers register alert rules (threshold, percentage move, moving-average cross) as strategies; the price feed notifies observers.",
         "  check: Adding a new rule type touches one new class only."],
    29: ["- [code 40] A thread-safe bounded blocking queue with tests",
         "  put blocks when full and take blocks when empty (threading.Condition); test with 4 producers and 4 consumers moving 100,000 items.",
         "  check: Every item consumed exactly once, no deadlock, and a timeout option on both operations."],
    30: ["- [code 45] Timed run of the routine: an LRU cache with TTL in 45 minutes",
         "  check: The cache passes eviction, expiry and update tests written before the code."],
    31: ["- [design 40] Second LLD prompt: hotel booking (rooms, reservations, payments, cancellations) in 40 minutes",
         "  check: Entities, interfaces and the reservation state machine, with one concurrency issue named and handled."],
    32: ["- [code 30] Extension: add EV charging spots and hourly pricing tiers without editing existing classes",
         "  check: Only new classes and configuration changed."],
    33: ["- [code 30] Extension: express elevators that serve only some floors, and a swappable dispatch strategy",
         "  check: The dispatcher choice is injected; tests cover both strategies."],
    34: ["- [code 30] Extension: percentage splits and \"simplify debts\" (minimum number of transfers, greedy on net balances)",
         "  check: Net balances are unchanged after simplification and the transfer count is printed."],
    35: ["- [code 30] Extension: a maintenance state and an audit log through an observer",
         "  check: Every transition appears in the audit log; illegal events in maintenance are rejected."],
    36: ["- [code 30] Extension: nested transactions (BEGIN inside BEGIN) and snapshot reads",
         "  check: Rolling back an inner transaction keeps the outer transaction's writes."],
    37: ["- [code 30] Extension: seat holds that expire, tested with two concurrent users on the same seats",
         "  check: No seat is sold twice in 1,000 randomized concurrent runs."],
    38: ["- [code 30] Extension: undo and redo through the command pattern",
         "  check: Undo restores the exact previous position, including captures and castling."],
}

HLD_TITLES = {14: ("Checkpoint 1: a timed mock design", "Checkpoint 1: a timed mock design"),
              31: ("Checkpoint 3: LLD", "Checkpoint 2: LLD"),
              24: ("Checkpoint 2: a second timed mock", "Checkpoint 3: a second timed mock")}

HDR = re.compile(r"^=== *(\d+) *\| *([a-z0-9-]+) *\| *(.+?)\s*$")
ID = re.compile(r"\b(sd|hld)-d(\d{2})\b")
DAYREF = re.compile(r"(?P<pre>\b(?:SD|HLD|LLD|DSA)(?: track,)? )?\b(?P<w>Days?) (?P<a>\d+)(?P<rng>\s*(?:–|-|to)\s*(?P<b>\d+))?(?P<post> SD\b)?")

def parse(files):
    units = {}
    for fp in files:
        cur = None
        for ln in open(fp, encoding="utf-8").read().splitlines():
            m = HDR.match(ln)
            if m:
                cur = int(m.group(1)); units[cur] = [ln]; continue
            if ln.startswith("@module") or ln.startswith("@gate"):
                cur = None; continue
            if cur is not None:
                units[cur].append(ln)
    for k in units:
        while units[k] and not units[k][-1].strip():
            units[k].pop()
    return units

def remap_text(text, track, warn):
    def idrep(m):
        tr, n = m.group(1), int(m.group(2))
        return f"{tr}-d{MAPS[tr][n]:02d}" if n in MAPS[tr] else m.group(0)
    text = ID.sub(idrep, text)
    def dayrep(m):
        pre, post = m.group("pre") or "", m.group("post") or ""
        if pre.startswith("DSA"):
            return m.group(0)
        tgt = "sd" if (pre.startswith("SD") or post) else "hld" if pre.startswith(("HLD", "LLD")) else track
        mp = MAPS[tgt]
        a = int(m.group("a"))
        if a not in mp:
            return m.group(0)
        na = mp[a]
        if m.group("b"):
            b = int(m.group("b"))
            nb = mp.get(b, b)
            if nb < na:
                warn.append(f"range out of order after remap: {m.group(0)!r} -> {na}..{nb}")
            rng = m.group("rng").replace(m.group("b"), str(nb))
            return f"{pre}{m.group('w')} {na}{rng}{post}"
        return f"{pre}{m.group('w')} {na}{post}"
    return DAYREF.sub(dayrep, text)

def append_to_section(lines, section, extra):
    """Append extra lines at the end of '## section' (creating it at the end if missing)."""
    start = next((i for i, l in enumerate(lines) if l.strip() == f"## {section}"), None)
    if start is None:
        return lines + [f"## {section}"] + extra
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    while end > start + 1 and not lines[end - 1].strip():
        end -= 1
    return lines[:end] + extra + lines[end:]

def migrate(track, modules, extras, titles, newfile):
    old_files = sorted(glob.glob(os.path.join(SRC, track, "*.txt")))
    old = parse(old_files)
    new = parse([newfile])
    mp = MAPS[track]
    final, warn = {}, []
    modof = {n: mid for (mid, a, b, *_r) in modules for n in range(a, b + 1)}
    for o, lines in old.items():
        n = mp[o]
        m = HDR.match(lines[0])
        title = m.group(3)
        if o in titles and title == titles[o][0]:
            title = titles[o][1]
        body = [remap_text(l, track, warn) for l in lines[1:]]
        if o in extras:
            body = append_to_section(body, "tasks", extras[o])
        final[n] = [f"=== {n} | {modof[n]} | {title}"] + body
    for n, lines in new.items():
        m = HDR.match(lines[0])
        assert m.group(2) == modof[n], f"{track} new day {n} is in {m.group(2)}, expected {modof[n]}"
        assert n not in final, f"{track} day {n} defined twice"
        final[n] = lines
    missing = [n for n in range(1, 51) if n not in final]
    assert not missing, f"{track} missing days {missing}"
    for fp in old_files:
        os.remove(fp)
    for i, (mid, a, b, title, summary, gate) in enumerate(modules, 1):
        slug = re.sub(r"[^a-z0-9]+", "-", title.split(":", 1)[1].lower()).strip("-")[:28].rstrip("-")
        out = [f"@module {mid} | {title} | {summary}", f"@gate {gate}", ""]
        for n in range(a, b + 1):
            out += final[n] + [""]
        with open(os.path.join(SRC, track, f"m{i}-{slug}.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(out).rstrip() + "\n")
    return warn

if __name__ == "__main__":
    w = migrate("sd", SD_MODULES, SD_EXTRA, {}, os.path.join(HERE, "staging", "sd-new.txt"))
    w += migrate("hld", HLD_MODULES, HLD_EXTRA, HLD_TITLES, os.path.join(HERE, "staging", "hld-new.txt"))
    print("\n".join(w) or "no warnings")

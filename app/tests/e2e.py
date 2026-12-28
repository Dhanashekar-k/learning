#!/usr/bin/env python3
"""Browser tests of the built app (local mode, no cloud). Run `npm run build` and `npm run preview` first.

Checks: pack import, navigation of every view, status changes from the drawer and by drag and drop
(mouse and touch long-press), persistence across reloads, answers, notes, DSA attempts, backup export
and restore, legacy import, offline start-up through the service worker, phone/tablet layouts, dark mode.
"""
import json, os, sys, time, tempfile
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("BASE", "http://localhost:4173/")
PACK = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../curriculum/dist/pack.json"))
LEGACY = "/home/claude/lp-private/legacy-progress.json"
SHOTS = os.environ.get("SHOTS", "/home/claude/lp/shots/e2e/")
os.makedirs(SHOTS, exist_ok=True)
results, errors = [], []

def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))

def watch(page, label):
    page.on("pageerror", lambda e: errors.append(f"{label} pageerror: {e}"))
    page.on("console", lambda m: m.type == "error" and errors.append(f"{label} console: {m.text}"))

def status_in_store(page, task_id):
    return page.evaluate("""async (id) => {
      const db = await new Promise((res, rej) => { const r = indexedDB.open('study-platform'); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
      return await new Promise((res) => { const t = db.transaction('state').objectStore('state').get('task:' + id); t.onsuccess = () => res(t.result ? t.result.status : null); });
    }""", task_id)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True, permissions=["clipboard-read", "clipboard-write"])
    pg = ctx.new_page(); watch(pg, "desktop")

    # ---------------------------------------------------------------- first run and import
    pg.goto(BASE)
    expect(pg.get_by_text("Import the curriculum pack").first).to_be_visible()
    check("welcome screen shown with no curriculum", True)
    pg.set_input_files("[data-testid=pack-input]", PACK)
    pg.wait_for_selector("[data-testid=home] h1", timeout=120000)
    cards = pg.locator(".tcard").count()
    check("home shows five track panels", cards == 5, f"{cards}")

    # ---------------------------------------------------------------- every view renders
    views = {"tracks": "All tracks", "calendar": "Calendar", "board": "Board", "roadmaps": "Roadmaps", "library": "Library", "exercises": "Coding exercises",
             "assessments": "Assessments", "revision": "Revision", "bookmarks": "Bookmarks", "notes": "Notes", "analytics": "Progress",
             "settings": "Settings", "track/sd": "System Design Foundations", "track/hld": "HLD + LLD Practice", "track/fin": "Finance & Quant",
             "unit/sd-d08": "Day 8", "topic/sd-d08-t1": "Storage engines I", "topic/hld-d09-t1": "Design a rate limiter", "topic/hld-d46-t1": "retrieval-augmented generation", "topic/dsa-d41-t1": "Range queries", "unit/fin-w08": "Week 8", "doubts": "Questions and doubts",
             "topic/fin-w15-t1": "Bonds", "library/lib-dsa-method": "The DSA 40 method", "assessment/fin-w01-diagnostic": "Week 1 diagnostic",
             "questions/sd": "System Design Foundations: questions", "search?q=raft": "Search"}
    for path, text in views.items():
        pg.goto(BASE + "#/" + path)
        try:
            pg.wait_for_selector(f"h1:has-text(\"{text}\")", timeout=8000); ok = True
        except Exception:
            ok = False
        check(f"view #/{path} renders", ok)
    # ---------------------------------------------------------------- 7 + 1 cycle (Dec 2026)
    for path, text in {"unit/dsa-test1": "Test 1: Hashing", "unit/sd-t01": "Test 1:", "unit/hld-t07": "Test 7:", "unit/llm-w02": "Week 2",
                       "unit/dsa-d50": "Test 7 (final)", "unit/dsa-cov1": "Day 7: Coverage day", "unit/dsa-d49": "Day 50", "library/lib-dsa-retention": "The retention method", "library/lib-dsa-coverage": "Coverage map"}.items():
        pg.goto(BASE + "#/" + path)
        try:
            pg.wait_for_selector(f"h1:has-text(\"{text}\")", timeout=8000); ok = True
        except Exception:
            ok = False
        check(f"cycle view #/{path} renders", ok)
    pg.goto(BASE + "#/unit/dsa-test1"); pg.wait_for_selector("text=Recognise the pattern")
    check("a DSA test day shows its written test and still-open list", pg.locator("#dsa-test1-test .q").count() >= 19 and pg.locator("#still-open").count() == 1)
    pg.goto(BASE + "#/unit/llm-w02"); pg.wait_for_selector("text=Opening test on Week 1")
    check("an LLM week opens with a test on the week before", pg.locator("#llm-w02-ot .q").count() >= 9)
    pg.goto(BASE + "#/unit/sd-t01"); pg.wait_for_selector("#sd-t01-assess")
    q = pg.locator("#sd-t01-assess .q").nth(1)          # Test 1's second item is not a key item, so it is not carried
    q.locator("textarea").fill("only half of it"); q.locator("textarea").blur()
    q.get_by_role("button", name="Missed it").click()
    pg.goto(BASE + "#/unit/sd-t02"); pg.wait_for_selector("#still-open")
    so = pg.locator("#still-open .q")
    check("a missed item from Test 1 is still open on Test 2", so.count() == 1 and "40 times in parallel" in so.first.inner_text(), str(so.count()))
    so.first.get_by_role("button", name="Got it").click(); pg.wait_for_timeout(200)
    check("answering it again on Test 2 marks it cleared there", pg.locator("#still-open .chip.st-done").count() == 1)
    pg.goto(BASE + "#/unit/sd-t03"); pg.wait_for_selector("#still-open")
    check("and it is gone from Test 3", pg.locator("#still-open .q").count() == 0)
    pg.goto(BASE + "#/revision"); pg.wait_for_selector("h1:has-text('Revision')")
    check("revision page has no still-open panel once everything is cleared", pg.locator("text=Still open from tests").count() == 0)
    pg.goto(BASE + "#/analytics?track=dsa"); pg.wait_for_selector("text=Tests (cold sets)")
    check("the DSA readout lists the baseline, Tests 1 to 6 and Test 7 (final)", pg.locator("td:text-matches('^Test [1-6]$')").count() == 6 and pg.locator("td:text-is('Test 7 (final)')").count() == 1)
    pg.goto(BASE + "#/track/dsa"); pg.wait_for_selector("text=Where you are")
    check("DSA counts 50 days + 7 test days", "50 days + 7 test days" in pg.locator(".panel").first.inner_text())

    pg.goto(BASE + "#/topic/sd-d02-t1"); pg.wait_for_timeout(600)
    check("math renders with KaTeX", pg.locator(".katex").count() > 0)
    check("code blocks get copy buttons", pg.locator("pre .copy").count() > 0)
    pg.screenshot(path=SHOTS + "topic-sd-d02.png", full_page=False)

    # ---------------------------------------------------------------- status from the drawer, persistence
    tid = "sd-d01-read1"
    pg.goto(BASE + f"#/unit/sd-d01?task={tid}")
    pg.wait_for_selector(".drawer")
    pg.locator(".status-bar button", has_text="In Progress").click()
    pg.wait_for_timeout(400)
    check("drawer sets status", status_in_store(pg, tid) == "inprogress")
    pg.reload(); pg.wait_for_selector("h1"); pg.wait_for_timeout(300)
    check("status survives reload", status_in_store(pg, tid) == "inprogress")

    # ---------------------------------------------------------------- board drag and drop with the mouse
    pg.goto(BASE + "#/board?track=sd&module=sd-m1")
    pg.wait_for_selector(".card")
    card = pg.locator("[data-col=backlog] .card").first
    moved_id = card.get_attribute("data-id")
    target = pg.locator("[data-col=done]")
    cb, tb = card.bounding_box(), target.bounding_box()
    pg.mouse.move(cb["x"] + 30, cb["y"] + 15); pg.mouse.down()
    for i in range(1, 16):
        pg.mouse.move(cb["x"] + 30 + (tb["x"] + 60 - cb["x"] - 30) * i / 15, cb["y"] + 15 + (tb["y"] + 60 - cb["y"] - 15) * i / 15)
        pg.wait_for_timeout(15)
    pg.mouse.up(); pg.wait_for_timeout(400)
    check("mouse drag moves a card to Completed", status_in_store(pg, moved_id) == "done", moved_id)
    check("dragged card shows in Completed column", pg.locator(f"[data-col=done] .card[data-id='{moved_id}']").count() == 1)
    pg.screenshot(path=SHOTS + "board.png")

    # ---------------------------------------------------------------- answers, notes, attempts
    pg.goto(BASE + "#/topic/sd-d02-t1"); pg.wait_for_selector("text=Check yourself")
    ta = pg.locator(".q textarea").first
    ta.fill("Use p99 in the SLO because the mean hides the tail."); ta.blur(); pg.wait_for_timeout(300)
    pg.locator(".q .seg button", has_text="Got it").first.click(); pg.wait_for_timeout(200)
    pg.reload(); pg.wait_for_selector("text=Check yourself")
    check("answer persists", "mean hides the tail" in pg.locator(".q textarea").first.input_value())
    pg.locator("textarea[placeholder^='Your notes']").fill("Little's law: L = λW"); pg.get_by_role("button", name="Save note").last.click(); pg.wait_for_timeout(300)
    pg.goto(BASE + "#/notes"); pg.wait_for_selector("h1:has-text('Notes')")
    check("note appears in Notes", pg.get_by_text("Little's law").count() > 0)

    # model 7-step loop and solutions: locked everywhere until the problem has a logged attempt
    pg.goto(BASE + "#/exercises?task=dsa-p1"); pg.wait_for_selector(".drawer [data-testid=model-docs]")
    ml, sl = pg.locator("[data-testid=open-model-loop]"), pg.locator("[data-testid=open-solutions]")
    check("before an attempt, Model 7-step loop and Solutions are disabled with 'Log an attempt first'",
          ml.is_disabled() and sl.is_disabled() and pg.locator("[data-testid=model-docs-locked]").inner_text() == "Log an attempt first")
    pg.goto(BASE + "#/library?track=dsa"); pg.wait_for_selector("h1:has-text('Library')")
    check("locked model loops and solutions are not in the library list",
          pg.get_by_text("Two Sum: model 7-step loop").count() == 0 and pg.locator("h2", has_text="DSA 50 solutions").count() == 0
          and pg.locator("h2", has_text="DSA 50 model loops").count() == 0)
    pg.goto(BASE + "#/search?q=two%20sum"); pg.wait_for_selector("h1:has-text('Search')")
    pg.get_by_role("button", name="Search inside library documents").click(); pg.wait_for_selector("h2:has-text('Inside documents')", timeout=60000)
    found = pg.locator(".panel").all_inner_texts()
    check("search finds neither locked document, by title or inside documents",
          not any("model 7-step loop" in x or "Two Sum: solutions" in x for x in found))
    pg.goto(BASE + "#/library/lib-dsa-sol-1"); pg.wait_for_selector("[data-testid=locked-doc]")
    check("opening a locked document by its address shows only the lock notice",
          pg.locator(".md").count() == 0 and "Approach 1" not in pg.locator("main").inner_text())
    pg.goto(BASE + "#/exercises?task=dsa-p1"); pg.wait_for_selector(".drawer")
    pg.get_by_role("button", name="Log attempt").click(); pg.wait_for_selector(".modal")
    pg.get_by_role("radio", name="Never seen it").click()
    pg.get_by_role("radio", name="Level 2: bottleneck named").click()
    pg.get_by_role("radio", name="Accepted").click()
    pg.locator(".modal input[type=number]").fill("18")
    pg.get_by_role("radio", name="Yes").click()
    pg.get_by_role("button", name="Save attempt").click(); pg.wait_for_timeout(300)
    check("attempt logged and classified as hinted", pg.locator(".drawer").get_by_text("Hinted L2").count() > 0)
    check("hinted attempt gets a suggested re-solve", pg.locator(".drawer").get_by_text("Suggested re-solve").count() > 0)
    check("after an attempt both buttons are enabled and the lock note is gone",
          ml.is_enabled() and sl.is_enabled() and pg.locator("[data-testid=model-docs-locked]").count() == 0)
    ml.click(); pg.wait_for_selector("h1:has-text('1. Two Sum: model 7-step loop')"); pg.wait_for_selector(".md h2")
    body = pg.locator(".md").inner_text()
    check("Model 7-step loop opens its own document: the seven steps, wrong turns and tests, no code",
          all(x in body for x in ["1. Constraints", "7. Plan and adversarial tests", "Common wrong turn here", "If you got stuck"])
          and "Approach 1" not in body and pg.locator(".md pre code").count() == 0)
    pg.goto(BASE + "#/exercises?task=dsa-p1"); pg.wait_for_selector("[data-testid=open-solutions]:enabled")
    pg.locator("[data-testid=open-solutions]").click(); pg.wait_for_selector("h1:has-text('1. Two Sum: solutions')"); pg.wait_for_selector(".md pre code")
    body = pg.locator(".md").inner_text()
    check("Solutions opens a separate document: brute force, approaches with code, interview choice",
          all(x in body for x in ["Brute force", "Approach 1", "Interview choice"]) and "Common wrong turn here" not in body
          and pg.locator(".md pre code").count() >= 3)
    pg.goto(BASE + "#/library?track=dsa"); pg.wait_for_selector("h2:has-text('DSA 50 solutions')")
    check("once unlocked, both documents are listed in the library", pg.get_by_text("1. Two Sum: model 7-step loop").count() == 1
          and pg.get_by_text("1. Two Sum: solutions").count() == 1)
    pg.goto(BASE + "#/exercises?task=dsa-p1"); pg.wait_for_selector(".drawer")
    pg.keyboard.press("Escape")

    # ---------------------------------------------------------------- material-based position
    pg.goto(BASE + "#/track/sd"); pg.wait_for_selector("text=Where you are")
    before = pg.locator(".pos").inner_text()
    check("track page shows the position panel with all measures", all(x in before for x in ["Completion", "Content remaining", "Hours studied", "Original target duration", "Calendar time since start", "Original target date"]))
    # sd-d01-read1 was set In Progress above; complete Day 1's tasks one at a time and watch the fractional day
    ids = pg.evaluate("""() => [...document.querySelectorAll('a.urow')].length""")
    pg.goto(BASE + "#/unit/sd-d01"); pg.wait_for_selector(".trow")
    pg.locator(".trow select").first.select_option("done"); pg.wait_for_timeout(300)
    pg.goto(BASE + "#/track/sd"); pg.wait_for_selector("text=Where you are")
    big = pg.locator(".panel .big").first.inner_text()
    check("completing part of Day 1 gives a fractional day", big.startswith("0.") and big.endswith("/ 57"), big)   # 50 days and 7 tests

    # ---------------------------------------------------------------- questions and Ask Claude (copy only)
    pg.goto(BASE + "#/settings"); pg.wait_for_selector("h1:has-text('Settings')")
    pg.locator("summary", has_text="Prompts for a new chat instead").click()
    pg.locator("select").filter(has=pg.locator("option[value=copy]")).select_option("copy"); pg.wait_for_timeout(200)
    pg.goto(BASE + "#/topic/sd-d16-t1"); pg.wait_for_selector("text=Questions and doubts")
    pg.locator("textarea[placeholder='Your question']").fill("Why delete the cache entry on write instead of updating it?")
    pg.get_by_role("button", name="Save question").click(); pg.wait_for_timeout(300)
    check("question saved on the study page", pg.get_by_text("Why delete the cache entry on write").count() > 0)
    pg.locator(".section-card", has_text="Questions and doubts").get_by_role("button", name="Ask Claude").first.click(); pg.wait_for_timeout(400)
    clip = pg.evaluate("navigator.clipboard.readText()")
    check("Ask Claude copies a self-contained prompt with the course material", "[Study platform" in clip and "Caching I" in clip and "Why delete the cache entry" in clip, clip[:120])
    pg.locator(".section-card", has_text="Questions and doubts").get_by_role("button", name="Paste answer").first.click()
    pg.locator(".section-card", has_text="Questions and doubts").locator("textarea").nth(1).fill("Because concurrent updates can leave the cache wrong; deleting forces a reload.")
    pg.get_by_role("button", name="Save answer").click(); pg.wait_for_timeout(300)
    pg.goto(BASE + "#/doubts"); pg.wait_for_selector("h1:has-text('Questions and doubts')")
    check("the question and its answer appear on the Questions page", pg.get_by_text("deleting forces a reload").count() > 0 and pg.locator(".chip", has_text="Answered").count() > 0)

    # saving Claude's reply from a task's Ask Claude window (the clipboard stands in for copying Claude's answer)
    pg.goto(BASE + "#/unit/sd-d03?task=sd-d03-read1"); pg.wait_for_selector(".drawer")
    pg.locator(".drawer").get_by_role("button", name="Prompt for a new chat").click(); pg.wait_for_selector("text=Save Claude's reply to this task")
    pg.get_by_role("button", name="Save Claude's reply to this task").click()
    pg.evaluate("navigator.clipboard.writeText('Replication lag means a read can miss a write that was just acknowledged.')")
    pg.get_by_role("button", name="Paste from clipboard").click(); pg.wait_for_timeout(200)
    pg.get_by_role("button", name="Save", exact=True).click(); pg.wait_for_timeout(300)
    pg.goto(BASE + "#/doubts"); pg.wait_for_selector("h1:has-text('Questions and doubts')")
    check("a reply pasted from the clipboard is saved under Questions, answered", pg.get_by_text("Replication lag means a read can miss").count() > 0)

    # the Claude tutor: every lesson, day and task links to its own chats
    pg.goto(BASE + "#/topic/sd-d16-t1"); pg.wait_for_selector("text=Chat with Claude")
    href = pg.locator("a", has_text="Chat with Claude").first.get_attribute("href")
    check("a study page's Chat with Claude opens the tutor at that page", href.startswith("https://claude.ai/artifact/") and href.endswith("#sd-d16-t1"), href)
    pg.goto(BASE + "#/unit/dsa-d01?task=dsa-p1"); pg.wait_for_selector(".drawer")
    href = pg.locator(".drawer a", has_text="Chat with Claude").first.get_attribute("href")
    check("a task's Chat with Claude opens the tutor at that task", href.endswith("#dsa-p1"), href)
    # Day 1: the 5-part Python fluency course sits between the solving-loop lesson and the cold set; each part's drawer opens it
    pg.goto(BASE + "#/unit/dsa-d01"); pg.wait_for_selector(".trow")
    titles = [t.strip() for t in pg.locator(".trow").all_inner_texts()]
    i_py = next((i for i, t in enumerate(titles) if "Python fluency 1 of 5" in t), -1)
    in_order = i_py > 0 and all(f"Python fluency {k} of 5" in titles[i_py + k - 1] for k in range(1, 6))
    check("Day 1 lists the 5 Python fluency parts in order after the lesson and before the cold set",
          in_order and "Lesson:" in titles[i_py - 1] and "1207." in titles[i_py + 5], titles[:4])
    pg.goto(BASE + "#/unit/dsa-d01?task=dsa-d01-gap-python"); pg.wait_for_selector(".drawer")
    link = pg.locator("[data-testid=writeup-link]")
    check("a lesson task's drawer opens its part of the course", link.count() == 1 and link.get_attribute("href") == "#/library/lib-dsa-gap-python"
          and "Open the lesson: Python fluency 1 of 5" in link.inner_text())
    # lesson-card tasks have no URL of their own: the drawer links to the study page that holds the card
    pg.goto(BASE + "#/unit/dsa-d03?task=dsa-d03-lesson"); pg.wait_for_selector(".drawer")
    link = pg.locator("[data-testid=lesson-card-link]")
    check("a lesson-card task's drawer links to its study page", link.count() == 1 and link.get_attribute("href") == "#/topic/dsa-d03-t1")
    link.click(); pg.wait_for_selector(".lesson-card")
    pg.get_by_role("button", name="I have attempted it. Show the lesson card").click(); pg.wait_for_selector("[data-testid=lesson-ref] a")
    hrefs = [a.get_attribute("href") for a in pg.locator("[data-testid=lesson-ref] a").all()]
    check("a lesson card with no reference file links the day's notes from the library", "#/library/lib-dsa-04-hashing-complete" in hrefs, str(hrefs))
    pg.goto(BASE + "#/topic/dsa-d26-t1"); pg.wait_for_selector(".lesson-card")
    pg.get_by_role("button", name="I have attempted it. Show the lesson card").click(); pg.wait_for_selector("[data-testid=lesson-ref] a")
    check("a lesson card's reference file is a link to that library document, not a bare path",
          pg.locator("[data-testid=lesson-ref] a").first.get_attribute("href") == "#/library/lib-dsa-kb-19-tries" and pg.locator("[data-testid=lesson-ref] code").count() == 0)
    pg.goto(BASE + "#/unit/dsa-d02?task=dsa-d02-lesson"); pg.wait_for_selector(".drawer h1")
    check("Day 2's lesson is titled by its own subject, not hash maps", pg.locator(".drawer h1").inner_text() == "Lesson: Complexity and what Python really costs",
          pg.locator(".drawer h1").inner_text())
    pg.goto(BASE + "#/library/lib-dsa-gap-python-04")     # Part 4, the longest document: mounted in sections
    pg.wait_for_selector(".md-long .mdsec h1")
    first = int(pg.locator(".md-long").get_attribute("data-mounted")); total = int(pg.locator(".md-long").get_attribute("data-sections"))
    check("a long document mounts only its first sections at first", 0 < first < total and pg.locator("pre code").count() < 15, f"{first}/{total}")
    for _ in range(80):                                   # scrolling down mounts the rest
        if pg.locator(".mdsec-more").count() == 0: break
        pg.locator(".mdsec-more").scroll_into_view_if_needed(); pg.wait_for_timeout(150)
    check("scrolling a long document mounts every section and all its code", pg.locator(".mdsec").count() == total and pg.locator("pre code").count() == 53,
          f"{pg.locator('.mdsec').count()}/{total}, {pg.locator('pre code').count()} code blocks")
    folds = pg.locator(".md details")
    check("spoiler folds render closed, with their code inside", folds.count() == 15 and pg.locator(".md details[open]").count() == 0
          and pg.locator(".md details pre code").count() == 14, f"{folds.count()} folds, {pg.locator('.md details pre code').count()} code blocks inside")

    # ---------------------------------------------------------------- study timer
    pg.goto(BASE + "#/unit/sd-d02?task=sd-d02-read1"); pg.wait_for_selector(".drawer")
    pg.get_by_role("button", name="Start timer").click(); pg.wait_for_selector(".timer")
    pg.evaluate("""() => { const t = JSON.parse(localStorage.getItem('study-timer')); t.startedAt -= 25 * 60000; localStorage.setItem('study-timer', JSON.stringify(t)); }""")
    pg.reload(); pg.wait_for_selector(".timer")
    check("timer survives a reload", "25:" in pg.locator(".timer").inner_text())
    pg.locator(".timer").get_by_role("button", name="Stop and log").click(); pg.wait_for_timeout(400)
    logged = pg.evaluate("""async () => { const db = await new Promise(r => { const q = indexedDB.open('study-platform'); q.onsuccess = () => r(q.result); });
      return await new Promise(r => { let m = 0; const c = db.transaction('state').objectStore('state').openCursor(); c.onsuccess = e => { const x = e.target.result; if (!x) return r(m); if (String(x.key).startsWith('time:') && x.value.targetId === 'sd-d02-read1') m += x.value.minutes; x.continue(); }; }); }""")
    check("stopping the timer logs the minutes to the task", logged == 25, str(logged))

    # ---------------------------------------------------------------- legacy import
    if os.path.exists(LEGACY):
        pg.goto(BASE + "#/settings"); pg.wait_for_selector("h1:has-text('Settings')")
        pg.locator("label:has-text('Import from the old trackers') input").set_input_files(LEGACY); pg.wait_for_timeout(600)
        check("legacy import marks finance week 1 ticks", status_in_store(pg, "fin-w01-a1") == "done")
        pg.goto(BASE + "#/assessment/fin-w01-diagnostic"); pg.wait_for_timeout(500)
        filled = pg.evaluate("Array.from(document.querySelectorAll('.q textarea')).filter(t => t.value.trim()).length")
        check("legacy import restores the 20 diagnostic answers", filled == 20, str(filled))

    # ---------------------------------------------------------------- backup export and restore
    pg.goto(BASE + "#/settings"); pg.wait_for_selector("h1:has-text('Settings')")
    with pg.expect_download() as dl:
        pg.get_by_role("button", name="Export progress backup").click()
    path = dl.value.path(); backup = json.load(open(path))
    tid_status = status_in_store(pg, tid)
    check("backup exports progress records", backup["kind"] == "study-platform-progress" and len(backup["records"]) > 5, str(len(backup["records"])))
    check("backup contains no curriculum", "tasks" not in backup and "library" not in backup)

    # ---------------------------------------------------------------- offline start-up via the service worker
    pg.goto(BASE); pg.wait_for_timeout(1500)
    pg.evaluate("navigator.serviceWorker.ready.then(() => true)")
    pg.reload(); pg.wait_for_timeout(1000)
    ctx.set_offline(True)
    pg.reload();
    try:
        pg.wait_for_selector("[data-testid=home] h1", timeout=10000); off = True
    except Exception:
        off = False
    check("app starts offline from the service worker", off)
    pg.goto(BASE + "#/library/lib-dsa-kb-00-problem-solving-framework"); pg.wait_for_timeout(800)
    check("library documents readable offline", pg.locator(".md h1").count() > 0)
    pg.goto(BASE + f"#/unit/sd-d01?task=sd-d01-quiz3"); pg.wait_for_selector(".drawer")
    pg.locator(".status-bar button", has_text="Completed").click(); pg.wait_for_timeout(300)
    check("progress can be changed offline", status_in_store(pg, "sd-d01-quiz3") == "done")
    ctx.set_offline(False)
    pg.screenshot(path=SHOTS + "desktop-home.png")

    # ---------------------------------------------------------------- restore into a fresh browser
    ctx2 = b.new_context(viewport={"width": 1280, "height": 800})
    p2 = ctx2.new_page(); watch(p2, "restore")
    p2.goto(BASE); p2.set_input_files("[data-testid=pack-input]", PACK); p2.wait_for_selector("[data-testid=home] h1", timeout=120000)
    p2.goto(BASE + "#/settings"); p2.wait_for_selector("h1:has-text('Settings')")
    p2.locator("label:has-text('Restore from backup') input").set_input_files(path)
    p2.get_by_role("button", name="Merge into this device").click(); p2.wait_for_timeout(500)
    check("backup restores into a fresh device", status_in_store(p2, tid) == tid_status and status_in_store(p2, moved_id) == "done")
    ctx2.close()

    # ---------------------------------------------------------------- iPhone: layout and touch drag
    iphone = p.devices["iPhone 14"]
    ctx3 = b.new_context(**{k: v for k, v in iphone.items() if k != "default_browser_type"})
    m = ctx3.new_page(); watch(m, "iphone")
    m.goto(BASE); m.set_input_files("[data-testid=pack-input]", PACK); m.wait_for_selector("[data-testid=home] h1", timeout=120000)
    m.screenshot(path=SHOTS + "iphone-home.png")
    w = m.evaluate("document.documentElement.scrollWidth"); vw = m.evaluate("innerWidth")
    check("phone home has no horizontal overflow", w <= vw + 1, f"{w} > {vw}")
    m.locator(".hamburger").click(); m.wait_for_timeout(300)
    check("phone menu opens", m.locator(".shell.drawer").count() == 1)
    m.screenshot(path=SHOTS + "iphone-menu.png")
    m.goto(BASE + "#/topic/hld-d05-t1"); m.wait_for_timeout(500); m.screenshot(path=SHOTS + "iphone-topic.png")
    m.goto(BASE + "#/board?track=hld&module=hld-m1"); m.wait_for_selector(".card")
    card = m.locator("[data-col=backlog] .card").first; cid = card.get_attribute("data-id")
    cb = card.bounding_box(); col = m.locator("[data-col=todo]");
    cdp = ctx3.new_cdp_session(m)
    x0, y0 = cb["x"] + 20, cb["y"] + 12
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
    m.wait_for_timeout(450)
    col.scroll_into_view_if_needed(); tb = col.bounding_box()
    tx, ty = tb["x"] + 40, tb["y"] + 40
    for i in range(1, 12):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (tx - x0) * i / 11, "y": y0 + (ty - y0) * i / 11}]})
        m.wait_for_timeout(20)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); m.wait_for_timeout(400)
    check("touch long-press drag moves a card", status_in_store(m, cid) == "todo", cid)
    m.goto(BASE + "#/board?task=hld-d05-design1"); m.wait_for_selector(".drawer"); m.wait_for_timeout(300)
    m.screenshot(path=SHOTS + "iphone-task.png")
    ctx3.close()

    # ---------------------------------------------------------------- iPad, dark mode
    ipad = p.devices["iPad Pro 11"]
    ctx4 = b.new_context(**{k: v for k, v in ipad.items() if k != "default_browser_type"}, color_scheme="dark")
    t = ctx4.new_page(); watch(t, "ipad")
    t.goto(BASE); t.set_input_files("[data-testid=pack-input]", PACK); t.wait_for_selector("[data-testid=home] h1", timeout=120000)
    sky = t.evaluate("[document.documentElement.dataset.sky, document.documentElement.dataset.theme, new Date().getHours()]")
    exp = "dawn" if 5 <= sky[2] < 8 else "day" if 8 <= sky[2] < 17 else "dusk" if 17 <= sky[2] < 20 else "night"
    check("theme follows the time of day by default", sky[0] == exp and sky[1] == "dark", str(sky))
    check("home greets by the time of day", t.locator("[data-testid=home] h1").inner_text().startswith(("Good morning", "Good afternoon", "Good evening", "Good night")))
    t.goto(BASE + "#/settings"); t.locator("select").filter(has=t.locator("option[value=sky]")).select_option("system"); t.wait_for_timeout(200)
    check("match-the-device gives the night sky on a dark device", t.evaluate("document.documentElement.dataset.sky") == "night" and t.evaluate("document.documentElement.dataset.theme") == "dark")
    t.goto(BASE)
    t.screenshot(path=SHOTS + "ipad-dark-home.png")
    t.goto(BASE + "#/topic/fin-w15-t1"); t.wait_for_timeout(600); t.screenshot(path=SHOTS + "ipad-dark-topic.png")
    t.set_viewport_size({"width": 1194, "height": 834}); t.goto(BASE + "#/board"); t.wait_for_timeout(500); t.screenshot(path=SHOTS + "ipad-landscape-board.png")
    ctx4.close()
    b.close()

real_errors = [e for e in errors if "favicon" not in e]
check("no page errors or console errors", not real_errors, "; ".join(real_errors[:5]))
failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)

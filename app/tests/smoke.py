import sys, json, time
from playwright.sync_api import sync_playwright
BASE = "http://localhost:4173/"
PACK = "/home/claude/lp/curriculum/dist/pack.json"
OUT = "/home/claude/lp/shots/"
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text))
    pg.goto(BASE); pg.wait_for_selector("text=Import the curriculum pack")
    pg.screenshot(path=OUT + "00-welcome.png")
    t = time.time()
    pg.set_input_files("[data-testid=pack-input]", PACK)
    pg.wait_for_selector("h1:has-text(\"Home\")", timeout=120000)
    print("import secs", round(time.time() - t, 1))
    for name, h in [("01-home", "#/"), ("02-tracks", "#/tracks"), ("03-track-llm", "#/track/llm"), ("04-unit-dsa", "#/unit/dsa-d03"),
                    ("05-topic-dsa", "#/topic/dsa-d03-t1"), ("06-board", "#/board"), ("07-roadmaps", "#/roadmaps"), ("08-library", "#/library"),
                    ("09-libdoc", "#/library/lib-dsa-kb-00-problem-solving-framework"), ("10-exercises", "#/exercises"), ("11-assess", "#/assessments"),
                    ("12-analytics", "#/analytics"), ("13-settings", "#/settings"), ("14-topic-llm", "#/topic/llm-w05-t1"), ("15-fin", "#/topic/fin-w01-t1"),
                    ("16-task", "#/track/llm?task=llm-w01-build-1")]:
        pg.goto(BASE + h); pg.wait_for_timeout(500); pg.screenshot(path=OUT + name + ".png")
    print("errors", errs[:20])
    b.close()

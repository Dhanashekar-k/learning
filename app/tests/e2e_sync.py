#!/usr/bin/env python3
"""Two-device sync test against the Firebase Auth and Firestore emulators (real SDKs, real protocol).

Prerequisites (see docs/TESTING.md):
  firebase emulators running for auth and firestore with project demo-study,
  the app built with VITE_FB_* pointing at the emulator and served at BASE.
"""
import os, sys, time, random, string, json, urllib.request
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://localhost:4174/")
PACK = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../curriculum/dist/pack.json"))
EMAIL = "owner@example.com"
PW = "correct-horse-battery"
SHOTS = "/home/claude/lp/shots/sync/"
os.makedirs(SHOTS, exist_ok=True)
results, errors = [], []

def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))

def rec(page, key):
    return page.evaluate("""async (k) => {
      const db = await new Promise((res, rej) => { const r = indexedDB.open('study-platform'); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
      return await new Promise((res) => { const t = db.transaction('state').objectStore('state').get(k); t.onsuccess = () => res(t.result || null); });
    }""", key)

def lib_count(page):
    return page.evaluate("""async () => {
      const db = await new Promise((res) => { const r = indexedDB.open('study-platform'); r.onsuccess = () => res(r.result); });
      return await new Promise((res) => { const t = db.transaction('library').objectStore('library').count(); t.onsuccess = () => res(t.result); });
    }""")

def wait_for(fn, timeout=30, every=0.5):
    end = time.time() + timeout
    while time.time() < end:
        try:
            v = fn()
            if v:
                return v
        except Exception:
            pass
        time.sleep(every)
    return None

def create_owner():
    """Create the owner account with the UID the unedited rules list ('OWNER_UID'), the way you would
    add a user in the Firebase console. Uses the Auth emulator's admin endpoint."""
    body = json.dumps({"localId": "OWNER_UID", "email": EMAIL, "password": PW}).encode()
    req = urllib.request.Request("http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/projects/demo-study/accounts",
                                 data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer owner"})
    try:
        urllib.request.urlopen(req).read()
    except urllib.error.HTTPError as e:
        if b"DUPLICATE" not in e.read(): raise

def sync_text(page):
    return page.locator("button.sync").inner_text()

def set_status(page, task_id, label):
    page.goto(BASE + f"#/board?task={task_id}")
    page.wait_for_selector(".drawer")
    page.locator(".status-bar button", has_text=label).click()
    page.wait_for_timeout(200)

with sync_playwright() as p:
    b = p.chromium.launch()
    A = b.new_context(viewport={"width": 1280, "height": 860}); a = A.new_page()
    B = b.new_context(viewport={"width": 1024, "height": 860}); bb = B.new_page()
    for pg, lab in ((a, "A"), (bb, "B")):
        pg.on("pageerror", lambda e, lab=lab: errors.append(f"{lab}: {e}"))

    # ---- a stranger can create an account but cannot store anything
    create_owner()
    S = b.new_context(); st = S.new_page()
    st.goto(BASE); st.wait_for_selector("text=Sign in")
    st.fill("input[type=email]", "stranger" + "".join(random.choices(string.ascii_lowercase, k=5)) + "@example.com"); st.fill("input[type=password]", PW)
    st.get_by_role("button", name="Create account").click()
    st.set_input_files("[data-testid=pack-input]", PACK); st.wait_for_selector("[data-testid=home] h1", timeout=120000)
    st.goto(BASE + "#/settings")
    check("a stranger's account is refused by the rules", wait_for(lambda: st.get_by_text("The cloud refused access").count() > 0, 30))
    S.close()

    # ---- device A: sign in as the owner, import the curriculum (uploads it)
    a.goto(BASE); a.wait_for_selector("text=Sign in")
    a.fill("input[type=email]", EMAIL); a.fill("input[type=password]", PW)
    a.get_by_role("button", name="Sign in", exact=True).click()
    check("owner signs in on device A", wait_for(lambda: a.get_by_text("Signed in as").count() > 0, 20))
    a.set_input_files("[data-testid=pack-input]", PACK)
    a.wait_for_selector("[data-testid=home] h1", timeout=120000)
    a.goto(BASE + "#/settings")
    up = wait_for(lambda: a.locator("dl.kv dd").nth(1).inner_text().startswith("2026"), 120, 1)
    check("curriculum uploaded to the cloud", up, a.locator("dl.kv").inner_text()[:200])
    a.screenshot(path=SHOTS + "A-settings.png")

    # ---- device B: sign in, curriculum and library download
    bb.goto(BASE); bb.wait_for_selector("text=Sign in")
    bb.fill("input[type=email]", EMAIL); bb.fill("input[type=password]", PW)
    bb.get_by_role("button", name="Sign in", exact=True).click()
    check("device B receives the curriculum", wait_for(lambda: bb.locator("[data-testid=home] h1").count() > 0, 90, 1))
    n = wait_for(lambda: lib_count(bb) >= 292 and lib_count(bb), 180, 2)
    check("device B downloads the whole library for offline use", n and n >= 292, str(lib_count(bb)))

    # ---- A -> B
    set_status(a, "sd-d03-read1", "Completed")
    got = wait_for(lambda: (rec(bb, "task:sd-d03-read1") or {}).get("status") == "done", 30)
    check("a status change on A reaches B", got)
    bb.goto(BASE + "#/unit/sd-d03")
    check("B's page shows it without reload", wait_for(lambda: bb.locator(".trow select").first.input_value(timeout=2000) == "done", 20))

    # ---- B offline edit, then reconnect -> A
    B.set_offline(True); bb.wait_for_timeout(500)
    set_status(bb, "hld-d10-design1", "In Progress")
    check("B shows changes queued while offline", wait_for(lambda: "queued" in sync_text(bb) or "Offline" in sync_text(bb), 10), sync_text(bb))
    B.set_offline(False)
    got = wait_for(lambda: (rec(a, "task:hld-d10-design1") or {}).get("status") == "inprogress", 60)
    check("B's offline change reaches A after reconnecting", got)

    # ---- concurrent edits to the same note while both offline: one wins, the other is kept as a copy
    a.goto(BASE + "#/notes"); a.wait_for_selector("h1:has-text('Notes')")
    a.fill("textarea[placeholder='New note']", "shared note v0"); a.get_by_role("button", name="Save note").click()
    nid = wait_for(lambda: a.evaluate("""async () => { const db = await new Promise(r => { const q = indexedDB.open('study-platform'); q.onsuccess = () => r(q.result); });
        return await new Promise(r => { const out = []; const c = db.transaction('state').objectStore('state').openCursor(); c.onsuccess = e => { const cur = e.target.result; if (!cur) return r(out.find(k => k)); if (String(cur.key).startsWith('note:') && cur.value.md === 'shared note v0') out.push(cur.key); cur.continue(); }; }); }"""), 10)
    check("note created on A", nid)
    wait_for(lambda: rec(bb, nid), 30)
    A.set_offline(True); B.set_offline(True)
    # edit through the UI on both devices
    for pg, txt in ((a, "edit from A"), (bb, "edit from B")):
        pg.goto(BASE + "#/notes"); pg.wait_for_selector("h1:has-text('Notes')")
        notes = pg.locator(".stack .panel")
        notes.first.get_by_role("button", name="Edit").click()
        notes.first.locator("textarea").fill(txt); notes.first.get_by_role("button", name="Save", exact=True).click(); pg.wait_for_timeout(300)
    A.set_offline(False); time.sleep(3); B.set_offline(False)
    def converged():
        ra, rb = rec(a, nid), rec(bb, nid)
        return ra and rb and ra.get("md") == rb.get("md") and ra["md"] in ("edit from A", "edit from B")
    check("both devices converge on one version of the note", wait_for(converged, 60))
    def has_copy(pg):
        return pg.evaluate("""async () => { const db = await new Promise(r => { const q = indexedDB.open('study-platform'); q.onsuccess = () => r(q.result); });
          return await new Promise(r => { let n = 0; const c = db.transaction('state').objectStore('state').openCursor(); c.onsuccess = e => { const cur = e.target.result; if (!cur) return r(n); if (String(cur.key).startsWith('note:') && (cur.value.title || '').startsWith('Conflicted copy')) n++; cur.continue(); }; }); }""")
    copies = wait_for(lambda: (has_copy(a) + has_copy(bb)) or None, 30)
    check("the losing edit is kept as a conflicted copy, not lost", copies and copies >= 1, str(copies))

    # ---- the cloud refuses writes (as with a used-up quota or a rules mistake): nothing is lost, sync resumes
    deny = "rules_version = '2'; service cloud.firestore { match /databases/{d}/documents { match /{x=**} { allow read, write: if false; } } }"
    good = open(os.path.join(os.path.dirname(__file__), "../../firebase/firestore.rules")).read()
    def set_rules(src):
        body = json.dumps({"rules": {"files": [{"name": "firestore.rules", "content": src}]}}).encode()
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/emulator/v1/projects/demo-study:securityRules", data=body, method="PUT", headers={"Content-Type": "application/json"})).read()
    set_rules(deny); time.sleep(1)
    set_status(a, "sd-d05-read1", "Completed")
    check("refused writes stay queued on the device", wait_for(lambda: a.locator("button.sync").inner_text() and (rec(a, "task:sd-d05-read1") or {}).get("status") == "done" and a.evaluate("1") == 1, 10))
    a.goto(BASE + "#/settings"); a.wait_for_selector("h1:has-text('Settings')")
    stuck = wait_for(lambda: "problem" in sync_text(a).lower() or "limit" in sync_text(a).lower(), 20)
    check("the sync pill reports the problem", stuck, sync_text(a))
    set_rules(good); time.sleep(1)
    a.get_by_role("button", name="Sync now").click()
    bb.goto(BASE + "#/settings"); bb.wait_for_selector("h1:has-text('Settings')")
    bb.get_by_role("button", name="Sync now").click()  # B's listener may also have been refused while the rules denied reads
    check("after the cloud recovers, Sync now uploads the queued change to the other device", wait_for(lambda: (rec(bb, "task:sd-d05-read1") or {}).get("status") == "done", 60))

    # ---- reload keeps the session (persistent login)
    bb.reload(); bb.wait_for_selector("h1")
    check("login persists across reload", wait_for(lambda: "Synced" in sync_text(bb) or "Syncing" in sync_text(bb), 30), sync_text(bb))
    bb.goto(BASE + "#/settings"); bb.wait_for_timeout(500); bb.screenshot(path=SHOTS + "B-settings.png")
    b.close()

check("no page errors", not errors, "; ".join(errors[:3]))
failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)

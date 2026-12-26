#!/usr/bin/env python3
"""The GitHub curriculum upload (firebase/upload-curriculum.mjs) against the Auth and Firestore emulators.

A signed-in device runs an older curriculum; the script uploads a newer pack the way the workflow does; the device,
and a second device signing in afterwards, end up on the newer curriculum with the changed library text. Running it
again changes nothing, and an older pack never replaces a newer one.

Prerequisites: the same as e2e_sync.py (emulators for auth and firestore with project demo-study, the emulator build
served at BASE), and `npm install --no-save firebase-admin@14` in firebase/.
"""
import json, os, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright

BASE = os.environ.get("BASE", "http://localhost:4174/")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
NEW = os.path.join(ROOT, "curriculum/dist/pack.json")
OLD = "/tmp/old-curriculum-pack.json"
EMAIL, PW = "owner@example.com", "correct-horse-battery"
results, errors = [], []

def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))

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
    body = json.dumps({"localId": "OWNER_UID", "email": EMAIL, "password": PW}).encode()
    req = urllib.request.Request("http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/projects/demo-study/accounts",
                                 data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer owner"})
    try:
        urllib.request.urlopen(req).read()
    except urllib.error.HTTPError as e:
        if b"DUPLICATE" not in e.read(): raise

def upload(pack):
    env = dict(os.environ, FIRESTORE_EMULATOR_HOST="127.0.0.1:8080", GCLOUD_PROJECT="demo-study", FIREBASE_PROJECT_ID="demo-study")
    env.pop("OWNER_UID", None)
    r = subprocess.run(["node", os.path.join(ROOT, "firebase/upload-curriculum.mjs"), pack], env=env, capture_output=True, text=True, timeout=300)
    return r.returncode, (r.stdout + r.stderr).strip()

def kv(page, i):
    page.goto(BASE + "#/settings"); page.wait_for_selector("dl.kv")
    return page.locator("dl.kv dd").nth(i).inner_text()

def lib_hash(page, lid):
    return page.evaluate("""async (id) => { const db = await new Promise((r) => { const q = indexedDB.open('study-platform'); q.onsuccess = () => r(q.result); });
      return await new Promise((r) => { const t = db.transaction('library').objectStore('library').get(id); t.onsuccess = () => r(t.result ? t.result.hash : null); }); }""", lid)

# an older pack: earlier build time and version, one library document with different text
new = json.load(open(NEW))
old = json.loads(json.dumps(new))
old["version"] = "2026.12.20-000000000000"; old["generatedAt"] = "2026-12-20T00:00:00+00:00"
lid = old["library"][0]["id"]
old["libraryText"][lid] = "old text"; old["library"][0]["hash"] = "oldhash"
json.dump(old, open(OLD, "w"))
new_hash = new["library"][0]["hash"]

with sync_playwright() as p:
    b = p.chromium.launch()
    A = b.new_context(); a = A.new_page()
    a.on("pageerror", lambda e: errors.append(f"A: {e}"))
    create_owner()
    a.goto(BASE); a.wait_for_selector("text=Sign in")
    a.fill("input[type=email]", EMAIL); a.fill("input[type=password]", PW)
    a.get_by_role("button", name="Sign in", exact=True).click()
    check("owner signs in", wait_for(lambda: a.get_by_text("Signed in as").count() > 0, 20))
    a.set_input_files("[data-testid=pack-input]", OLD); a.wait_for_selector("[data-testid=home] h1", timeout=120000)
    check("the device's older curriculum is in the cloud", wait_for(lambda: kv(a, 1) == old["version"], 120, 2), kv(a, 1))
    a.goto(BASE + "#/")

    code, out = upload(NEW)
    check("the upload script uploads the newer pack", code == 0 and f"Uploaded curriculum {new['version']}" in out, out)
    check("it re-sends only the changed library document", "and 1 changed library documents" in out, out)
    check("it prints no personal content (versions and counts only)", len(out) < 400 and lid not in out, out)
    check("the signed-in device switches to the newer curriculum without a reload",
          wait_for(lambda: kv(a, 0).startswith(new["version"]), 120, 2), kv(a, 0))
    check("and fetches the changed library text", wait_for(lambda: lib_hash(a, lid) == new_hash, 60, 1), str(lib_hash(a, lid)))

    B = b.new_context(); bb = B.new_page()
    bb.goto(BASE); bb.wait_for_selector("text=Sign in")
    bb.fill("input[type=email]", EMAIL); bb.fill("input[type=password]", PW)
    bb.get_by_role("button", name="Sign in", exact=True).click()
    check("a second device signing in gets the newer curriculum", wait_for(lambda: bb.locator("[data-testid=home] h1").count() > 0 and kv(bb, 0).startswith(new["version"]), 120, 2))

    code, out = upload(NEW)
    check("running it again changes nothing", code == 0 and "already in the cloud" in out, out)
    code, out = upload(OLD)
    check("an older pack never replaces a newer one", code == 0 and "Left it alone" in out and kv(a, 1) == new["version"], out)
    b.close()

check("no page errors", not errors, "; ".join(errors[:3]))
failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)

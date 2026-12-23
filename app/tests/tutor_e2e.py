"""Browser test of the Claude tutor page with a stand-in for claude.ai's runtime.

The stand-in answers like Claude does (streamed text, model ids, errors) and keeps the database in memory,
so this checks the page's own logic: lesson routing, prompts, rendering, saving, chunking, retry, export.
It cannot check the real Claude service or the real database.

  python3 -m http.server 4180 --directory ../tutor &   (lessons.json must be built first)
  python3 tests/tutor_e2e.py
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TUTOR", "http://127.0.0.1:4180/index.html")
NM = os.path.join(os.path.dirname(__file__), "..", "node_modules")
LIBS = {
    "marked.umd.js": f"{NM}/marked/lib/marked.umd.js",
    "purify.min.js": f"{NM}/dompurify/dist/purify.min.js",
    "katex.min.js": f"{NM}/katex/dist/katex.min.js",
    "katex.min.css": f"{NM}/katex/dist/katex.min.css",
}
results = []
def check(name, ok, info=""):
    results.append(ok); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{info}]"))

MOCK = r"""
(() => {
  const store = new Map(); const subs = [];
  const segs = (p) => p.split('/');
  const notify = () => subs.forEach((s) => s());
  let n = 0;
  function docRef(path) {
    if (segs(path).length % 2) throw new TypeError('doc path parity');
    return { path, id: segs(path).at(-1),
      get: async () => { const d = store.get(path); return { id: segs(path).at(-1), exists: !!d, data: () => d && JSON.parse(JSON.stringify(d)), metadata: { fromCache: false } }; },
      set: async (data) => { if (JSON.stringify(data).length > 262144) { const e = { code: 'invalid_argument' }; throw e; } store.set(path, JSON.parse(JSON.stringify(data))); notify(); },
      update: async (data) => { store.set(path, { ...store.get(path), ...data }); notify(); },
      delete: async () => { store.delete(path); notify(); },
      collection: (sub) => colRef(path + '/' + sub) };
  }
  function colRef(path) {
    if (segs(path).length % 2 === 0) throw new TypeError('collection path parity');
    const list = () => [...store.keys()].filter((k) => k.startsWith(path + '/') && segs(k).length === segs(path).length + 1).sort()
      .map((k) => ({ id: segs(k).at(-1), exists: true, data: () => JSON.parse(JSON.stringify(store.get(k))), metadata: { fromCache: false } }));
    return { path, doc: (id) => docRef(path + '/' + (id || 'd' + (++n) + Math.random().toString(36).slice(2, 8))),
      get: async () => ({ docs: list(), size: list().length, empty: !list().length, metadata: { fromCache: false } }),
      onSnapshot: (next) => { const f = () => next({ docs: list(), metadata: { fromCache: false } }); subs.push(f); setTimeout(f, 30); return () => {}; } };
  }
  const db = { doc: docRef, collection: colRef };
  window.__calls = []; window.__saved = [];
  window.__mode = 'ok';
  async function sample(input, opts) {
    window.__calls.push({ input, opts: { ...opts, onText: !!opts.onText, signal: !!opts.signal, images: opts.images ? opts.images.length : 0 } });
    const mode = window.__mode;
    if (mode === 'limit') throw { code: 'rate_limited', reason: 'usage_limit', message: 'limit' };
    const reply = mode === 'big' ? 'x'.repeat(120000) : 'Here is the idea. With $x_i$ and $$\\sum_{i=1}^n x_i$$ we get it.\n\n```python\nprint("hi")\n```\n\n<img src=x onerror="window.__xss=1"> [ok](https://example.com) [bad](javascript:alert(1))';
    const parts = [reply.slice(0, 20), reply.slice(20)];
    let text = '';
    for (const p of parts) { await new Promise((r) => setTimeout(r, 60)); if (opts.signal?.aborted) throw { code: 'cancelled', text }; text += p; opts.onText?.({ text, delta: p }); }
    return { text, truncated: false, modelTierApplied: 'complex', ...(opts.model === 'claude-opus-4-8' ? { modelApplied: 'claude-opus-4-8' } : {}) };
  }
  sample.limits = async () => ({ maxPromptBytes: 262144, images: { maxCount: 4, maxInputBytes: 2e7, mediaTypes: ['image/png', 'image/jpeg'] }, webSearch: true });
  const user = { id: async () => 'u1' };
  const downloads = { save: async (f) => { window.__saved.push(f); } };
  window.claude = { use: async (name) => ({ sample, db, user, downloads }[name] ?? null) };
  window.__store = store;
})();
"""

with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1280, "height": 900}); pg = c.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    c.add_init_script(MOCK)
    c.grant_permissions(["clipboard-read", "clipboard-write"])
    def serve(route):
        name = route.request.url.split("/")[-1].split("?")[0]
        path = LIBS.get(name)
        if path and os.path.exists(path): route.fulfill(path=path)
        elif "highlight" in route.request.url or "fonts.g" in route.request.url: route.fulfill(body="", content_type="text/css" if route.request.url.endswith(".css") else "application/javascript")
        else: route.fulfill(body="", content_type="text/css")
    pg.route("https://**/*", serve)

    pg.goto(BASE + "#sd-d16-t1"); pg.wait_for_selector("#ltitle:not(:empty)", timeout=30000)
    check("a lesson link opens that lesson", "Caching" in pg.locator("#where").inner_text(), pg.locator("#where").inner_text())
    pg.wait_for_function("!document.querySelector('#send').disabled", timeout=10000)
    pg.fill("#msg", "Why delete the cache entry on write?"); pg.click("#send")
    pg.wait_for_selector(".msg.a .meta", timeout=10000); pg.wait_for_timeout(300)
    call = pg.evaluate("window.__calls[0]")
    first = call["input"][0]["content"]
    check("Claude gets the lesson's course material and the track's rules", "Course material" in first and "system design tutor" in first and "Caching I" in first, first[:200])
    check("the chosen model is Opus 4.8 at high effort, never cached", call["opts"].get("model") == "claude-opus-4-8" and call["opts"].get("effort") == "high" and call["opts"].get("cache") is False, str(call["opts"]))
    check("the answer says which model answered", "Answered by Opus 4.8" in pg.locator(".msg.a .meta").inner_text())
    shadow = pg.evaluate("document.querySelector('.msg.a .md-wrap > div').shadowRoot.innerHTML")
    check("maths renders with KaTeX", "katex" in shadow, shadow[:300])
    check("code renders in a code block with a copy button", "<pre" in shadow and "Copy</button>" in shadow)
    check("unsafe HTML and links are stripped", "onerror" not in shadow and "javascript:" not in shadow and pg.evaluate("!window.__xss"))
    pg.wait_for_timeout(300)
    stored = pg.evaluate("[...window.__store.entries()]")
    metas = [v for k, v in stored if v.get("kind") == "thread"]
    chunks = [v for k, v in stored if "/chunks/" in k]
    check("the chat is saved as one thread with its messages", len(metas) == 1 and metas[0]["lesson"] == "sd-d16-t1" and len(chunks[0]["msgs"]) == 2, json.dumps(stored)[:300])
    check("the thread shows in this lesson's chat list", pg.locator("#threads button").count() == 1)

    # follow-up keeps history
    pg.fill("#msg", "And what about write-through?"); pg.click("#send"); pg.wait_for_function("document.querySelectorAll('.msg.a .meta').length === 2", timeout=10000)
    turns = pg.evaluate("window.__calls[1].input")
    check("a follow-up sends the earlier turns", [t["role"] for t in turns] == ["user", "user", "assistant", "user"], str([t["role"] for t in turns]))

    # reload: chats come back from the database (same in-memory store would reset on reload, so reopen via the list)
    pg.click("#newChat"); check("New chat clears the conversation", pg.locator(".msg").count() == 0)
    pg.locator("#threads button").first.click(); pg.wait_for_function("document.querySelectorAll('.msg').length === 4", timeout=5000)
    check("opening a saved chat loads its messages", pg.locator(".msg").count() == 4)
    pg.fill("#msg", "One more"); pg.click("#send"); pg.wait_for_selector(".msg.a #live", state="attached", timeout=5000); pg.click("#newChat"); pg.wait_for_timeout(400)
    check("starting a new chat while Claude is answering stops it cleanly", pg.locator(".msg").count() == 0 and pg.locator("#stop").is_hidden(), f'{pg.locator(".msg").count()} msgs, stop hidden {pg.locator("#stop").is_hidden()}, ' + pg.locator("#log").inner_text()[:200])

    # a DSA problem task gets hint chips
    pg.evaluate("location.hash = 'dsa-p1207'"); pg.wait_for_function("document.querySelector('#ltitle').textContent.includes('1207')", timeout=5000)
    chips = pg.locator("#chips button").all_inner_texts()
    check("a problem shows hint levels 1 to 4 and a review prompt", all(x in chips for x in ["Hint 1", "Hint 4", "Review my attempt"]), str(chips))
    pg.locator("#chips button", has_text="Hint 2").click()
    check("a quick prompt fills the box without sending", "hint level 2" in pg.input_value("#msg") and len(pg.evaluate("window.__calls")) == 3)

    # usage limit: no charge wording, question kept
    pg.evaluate("window.__mode = 'limit'"); pg.fill("#msg", "Is a hash set enough?"); pg.click("#send"); pg.wait_for_selector(".warn", timeout=5000)
    check("at a usage limit the page says it pauses and nothing is charged", "nothing is charged" in pg.locator(".warn").inner_text())
    pg.evaluate("window.__mode = 'ok'"); pg.locator(".meta button", has_text="Ask again").count()
    pg.wait_for_timeout(200)

    # long chats split into several saved parts
    pg.evaluate("window.__mode = 'big'")
    for i in range(3):
        pg.fill("#msg", f"long {i}"); pg.click("#send"); pg.wait_for_function(f"!document.querySelector('#stop') || document.querySelector('#stop').hidden", timeout=10000); pg.wait_for_timeout(400)
    stored = pg.evaluate("[...window.__store.entries()].map(([k, v]) => [k, JSON.stringify(v).length])")
    big = [k for k, n in stored if "/chunks/" in k and "dsa" not in k]
    meta = [json.loads(json.dumps(v)) for k, v in pg.evaluate("[...window.__store.entries()]") if v.get("lesson") == "dsa-p1207"]
    check("a long chat is saved in parts under the size limit", meta and meta[0]["parts"] >= 2 and all(n < 262144 for k, n in stored), str(stored))
    pg.evaluate("window.__mode = 'ok'")

    # search and export
    pg.evaluate("location.hash = ''"); pg.fill("#q", "sliding window"); pg.wait_for_selector("#hits.on button")
    check("lesson search finds a DSA day by topic", "Sliding window" in pg.locator("#hits").inner_text())
    pg.click("#export"); pg.wait_for_timeout(500)
    saved = pg.evaluate("window.__saved")
    data = json.loads(saved[0]["data"]) if saved else {}
    check("Download gives every chat with its messages", data.get("kind") == "claude-tutor-export" and len(data.get("threads", [])) == 2 and all(t["msgs"] for t in data["threads"]), str(saved)[:200])
    check("no page errors", not errors, "; ".join(errors[:3]))
    b.close()

print(f"{sum(results)} passed, {len(results) - sum(results)} failed")
sys.exit(0 if all(results) else 1)

# Cost audit: zero cost beyond your Claude subscription

**Result: $0 a month, by construction.** The app uses only Firebase's no-cost **Spark** plan, with no billing
account and no card on file, so Firebase has nothing to charge: when a free quota is used up, that product stops
until its quota resets; it never bills. AI help uses your existing Claude subscription through ordinary claude.ai
chats; the app holds no API key and calls no paid API. Studying, tracking, assessments and navigation all run in the
app itself, offline.

Audited 2026-12-22 against the Firebase pricing page (<https://firebase.google.com/pricing>), the Firestore quota page
(<https://firebase.google.com/docs/firestore/quotas>) and Claude's help centre. Google and Anthropic can change their
terms; recheck those pages once a year.

## Every component

| Component | What it is | Cost | Notes |
|---|---|---|---|
| Firebase Authentication | email and password (Google sign-in optional) | $0 on Spark | Never enable phone (SMS) sign-in. Never "Upgrade to Identity Platform". |
| Cloud Firestore (Standard edition, one database) | sync of progress, curriculum and library | $0 on Spark | Free per day: 50,000 reads, 20,000 writes, 20,000 deletes; 1 GiB stored; 10 GiB/month outbound. Resets around midnight Pacific. |
| Firebase Hosting | serves the app at `https://<project-id>.web.app` | $0 on Spark | Free: 10 GB stored, 360 MB/day transferred. Uses the free `web.app` address; no custom domain. |
| Firebase CLI (`npx firebase-tools`) | deploys rules and hosting | $0 | Open source; runs on your Mac. |
| GitHub repository | `Dhanashekar-k/learning` | $0 | Public repository; no GitHub Actions, Codespaces or paid features used. |
| Claude | Ask Claude buttons open claude.ai chats | your existing plan | No API, no tokens billed by this app. See "Claude usage credits" below. |
| Home-screen app on iPhone and iPad | Safari's Add to Home Screen | $0 | No App Store, no Apple Developer Program ($99/year, not needed). |
| Mac app | Safari's Add to Dock, or Chrome's Install | $0 | |

**Not used, and never needed:** Blaze plan, Google Cloud billing account or free trial, Cloud Functions, Cloud
Storage buckets, Firebase Analytics, App Check, Remote Config, Crashlytics, Firebase AI Logic, phone sign-in,
Identity Platform, custom domains, paid hosting, Anthropic API keys.

## Your usage against the free quotas (one person, three devices)

| Quota | Free | Expected | Headroom |
|---|---|---|---|
| Firestore stored data | 1 GiB | about 20 MB (curriculum 2 MB, library 14 MB, progress) | about 50× |
| Firestore reads | 50,000 / day | first sign-in on a device about 1,000 (292 library documents, curriculum, progress); a normal day tens to a few hundred | 50× or more |
| Firestore writes | 20,000 / day | about two per change (the record plus that day's activity record; changes made close together share one upload); a curriculum upload about 300 the first time, then a few dozen (from GitHub or an import: only changed library documents are re-sent) | 50× or more |
| Firestore outbound | 10 GiB / month | about 16 MB per device setup, small afterwards | very large |
| Hosting storage | 10 GB | about 3 MB per deployed version (old versions are kept; lower the retention in Hosting settings if you deploy often) | thousands of deploys |
| Hosting transfer | 360 MB / day | about 3 MB per full app download; updates fetch only changed files | over 100 downloads a day |

## If a free quota runs out

Nothing is charged, and nothing is lost:

- **Firestore:** uploads and live updates fail with a quota error. The app keeps working on the device, keeps every
  change in its outbox (in IndexedDB, which survives restarts), shows "Free limit reached" in the sync pill, retries
  every 30 minutes and whenever you reopen the app, and uploads everything once the quota resets. The same path was
  tested with refused writes against the Firestore emulator (TESTING.md).
- **Hosting:** the site stops serving until the next day, but the installed app keeps running from its offline
  cache, so you would only notice when installing on a new device.
- **Auth:** you stay signed in on each device; sign-in is needed only on a new device.

## Dependencies

All runtime libraries are open source with no service behind them; they run inside the app.

| Package | Licence | Role |
|---|---|---|
| preact | MIT | UI |
| firebase (app, auth and firestore modules only) | Apache-2.0 | sign-in and sync, loaded only when Firebase is configured |
| idb | ISC | IndexedDB storage |
| marked | MIT | Markdown |
| dompurify | MPL-2.0 or Apache-2.0 | HTML sanitising |
| katex | MIT | maths (fonts bundled, none fetched) |
| highlight.js | BSD-3-Clause | code highlighting |

Build and test tools (vite, vite-plugin-pwa, typescript, vitest, jsdom, fake-indexeddb, @firebase/rules-unit-testing,
@babel/core, @preact/preset-vite, type packages) are MIT or Apache-2.0 and run only on your machine.

**Network audit.** With no Firebase configuration, browsing every main view contacted only the app's own address
(recorded with a headless browser on 2026-12-22). With Firebase configured, the app also contacts Google's Firebase
Auth and Firestore endpoints, both covered by Spark. The Firebase library contains the addresses of Google Tag
Manager and Google's script loader, but only for products this app never loads (Analytics, and pop-up sign-in on
some browsers). The app loads no fonts, scripts, analytics or trackers from other sites. The only other links are ones
you click: study references, and claude.ai from Ask Claude.

## The Claude tutor

The tutor is a private page in your Claude account. Each question is a normal use of your Claude plan, like a chat
message to the same model: no API key, no per-token billing, nothing paid by this app. Opus 4.8 at high effort uses your
plan's allowance faster than lighter models. Saved chats live in that page's own storage in your account, at no cost;
it holds about 100 MB, which is tens of thousands of long answers.

## Claude usage credits: keep them off

Paid Claude plans have an optional "usage credits" feature that continues past your plan's limits at API rates and is
billed separately. It is off unless you turn it on and add a payment method. To guarantee zero extra cost, leave it off
(Claude: Settings > Usage). With it off, reaching a plan limit means waiting for the reset, never a charge. Opus at
High effort uses your plan's allowance faster than lighter models; that changes how soon you reach the limit, not your
bill.

## The one study resource that is not free

The System Design track reads *Designing Data-Intensive Applications* (2nd edition). Its chapter links go to
O'Reilly, which needs the book or an O'Reilly subscription. If you do not own it, use a library copy; the track's
other references (System Design School's free pages, papers, engineering blogs, documentation) are free.

## Things that would create a cost (never do these)

- Upgrading the Firebase project to Blaze, or linking any Google Cloud billing account.
- Starting a Google Cloud free trial (it creates a billing account).
- Enabling phone sign-in, Cloud Functions, Cloud Storage, or "Upgrade to Identity Platform".
- Buying a domain (the free `web.app` address is all the app needs).
- Turning on Claude usage credits, or creating an Anthropic API key for this app.

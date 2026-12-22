# Costs

**Expected monthly cost: $0.** Everything runs on Firebase's no-cost **Spark** plan, which needs no
payment method. On Spark, nothing can be charged: if a free limit were ever exceeded, that product
stops for the rest of the day or month instead of billing you. No paid LLM API or any other paid
service is used; studying, tracking, assessments and navigation all run in the app itself. Ask Claude buttons open a
chat in your existing Claude plan; the app sends nothing and needs no API key.

Limits below were checked on the Firebase pricing page on 2026-12-22
(<https://firebase.google.com/pricing>). Google can change them; check that page before relying on
exact figures.

| Product | Spark limit | This app, one person | Headroom |
|---|---|---|---|
| Authentication (email/password, Google) | no charge | 1 account | n/a |
| Firestore stored data | 1 GiB | about 20 MB (curriculum 2 MB + library 14 MB + progress) | about 50× |
| Firestore document reads | 50,000 / day | first sign-in on a device: about 1,000 (library 292 docs, curriculum chunks, progress); a normal day: tens to a few hundred | 50× or more |
| Firestore document writes | 20,000 / day | one write per change you make; curriculum upload about 300 | 50× or more |
| Firestore network egress | 10 GiB / month | about 16 MB per new device, small after | very large |
| Hosting storage | 10 GB | about 3 MB per deployed version | very large |
| Hosting data transfer | 360 MB / day | about 3 MB per app download; updates download only changed files | 100× |

## What could ever cost money

Only these, and only if you choose them:

- **Upgrading to the Blaze plan.** Never needed for this app. If you ever upgrade for another
  reason, set a budget alert in Google Cloud first; the usage above stays inside Blaze's free tier.
- **A custom domain.** Firebase Hosting's custom domain and certificate are free, but buying the
  domain itself costs money (typically $10 to $20 a year at a registrar).
- **The Apple Developer Program ($99/year)** would only be needed for a native App Store app, which
  this is not. The home-screen web app needs no Apple account.

Nothing in the app calls a paid API. One study resource is not free: the System Design track reads
*Designing Data-Intensive Applications* (2nd edition). Its chapter links go to O'Reilly, which needs
the book or an O'Reilly subscription. The track's other references (papers, engineering blogs,
documentation) are free.

# Backup and recovery

Your work exists in up to three places:

1. **Each device** keeps a full copy (IndexedDB), so the app works offline.
2. **Your Firestore** keeps the synced copy once you sign in.
3. **Backup files** you export.

## Export a backup

**Settings > Backups > Export progress backup** downloads `study-progress-YYYY-MM-DD.json`: every
progress record (statuses, notes, answers, DSA attempts, time logs, custom tasks, bookmarks,
settings, activity). It does not include the curriculum, which you can always rebuild from the
sources. Keep a monthly copy in iCloud Drive or similar. On iPhone, the file goes to the Files app.

## Restore

**Settings > Backups > Restore from backup…**, pick the file, then **Merge into this device**.
Restoring merges record by record and keeps whichever version is newer, so restoring an old
backup never overwrites newer work. If you are signed in, the restored records upload to Firestore.

## Recovery situations

| Situation | What to do |
|---|---|
| Lost or reset a device | Install the app (INSTALL.md) and sign in. Everything downloads. |
| Safari cleared the home-screen app's storage | Same: sign in again. |
| Firestore data damaged or deleted | Sign in on a device that still has its copy: anything newer than the cloud uploads. Otherwise restore the latest backup file on any signed-in device. |
| Forgot the password | Settings shows **Forgot password** on the sign-in form (sends a reset email), or reset it in the Firebase console. |
| Firebase project lost | Create a new one (DEPLOY.md), import the pack, restore the latest backup file. |
| A curriculum update looks wrong | Import the previous `pack.json`; progress is untouched either way. |

Progress records are never deleted from Firestore by the app (the rules forbid it); a deleted note
or a cleared status is stored as a newer version, so a stolen session cannot erase history in one
request.

## The original trackers

Your four original claude.ai trackers (LLM Research Year, the old LLM Study Tracker, DSA 40, and the
Finance and quant journal) were not modified or deleted. Byte-for-byte copies of their pages and
exports of their saved data, plus the copied `~/Desktop/leetcode` files, are in the private backup
archive delivered with this project (`lp-private/backup-2026-12-22/`).

Their saved progress (Finance Week 1 ticks and your 20 diagnostic answers, DSA 40 Day 1) is in
`legacy-progress.json`: import it once under **Settings > Import from the old trackers**. The import
only fills records that are empty, so running it twice changes nothing.

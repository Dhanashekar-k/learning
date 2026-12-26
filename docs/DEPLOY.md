# Deploying: the one-time Firebase set-up

These steps need your Google account, so only you can do them. Allow about 20 minutes. Everything
stays on the free **Spark** plan: no billing account, no card, no trial, so nothing can be charged
(see COSTS.md for the full audit).

**Rules for every step:** if the Firebase or Google Cloud console offers *Upgrade*, *Blaze*, *Start free trial*,
*Add billing* or *Upgrade to Identity Platform*, choose cancel. None of them is needed.

You need Node.js 20 or later on the Mac. The Firebase CLI is run with `npx`, so there is nothing to
install globally. Java is needed only for the local emulators used by the tests, not for deploying.

## 1. Create the project

1. Open <https://console.firebase.google.com>, choose **Create a project**, name it (for example
   `shekar-study`). Google Analytics is not needed: turn it off.
2. Stay on the Spark plan. If the console ever offers to upgrade to Blaze, decline.

## 2. Register the web app

1. In the project overview, click the **Web** (`</>`) icon, give it a nickname, leave Hosting unticked
   (it is configured from this repo), and register.
2. Copy the `firebaseConfig` values into `app/.env.local` (copy `app/.env.example` first):

```
VITE_FB_API_KEY=...
VITE_FB_AUTH_DOMAIN=<project-id>.firebaseapp.com
VITE_FB_PROJECT_ID=<project-id>
VITE_FB_APP_ID=...
VITE_FB_SENDER_ID=...
```

These values identify the project; they are not secrets, and Google designs them to ship in web
apps. Access is controlled by Authentication plus the security rules in step 6. `.env.local` is
git-ignored all the same.

## 3. Turn on sign-in

**Build > Authentication > Get started**, then under **Sign-in method**:

- enable **Email/Password** (required; the most reliable on iPhone and iPad home-screen apps);
- optionally enable **Google**.

Under **Settings > Authorized domains**, check that `<project-id>.web.app` and
`<project-id>.firebaseapp.com` are listed (they are by default). Add your own domain here if you
later use one.

## 4. Create your account

**Authentication > Users > Add user**: your email and a strong password. Copy the **User UID**
shown in the list; you need it in step 6.

(You can instead use **Create account** in the app's Settings; the app then shows your user ID with a
copy button.)

Do not enable **Phone** sign-in (SMS is billed) and do not upgrade to Identity Platform. Strangers who
create accounts cannot store anything: step 6 locks the database to your account.

## 5. Create the database

**Build > Firestore Database > Create database**, **Standard edition**, **production mode**, and a
location near you (for Columbus, `nam5 (United States)` or `us-east1`). The location cannot be
changed later. Create only this one database: the free quota covers one database per project.
Do not open **Storage** or **Functions**; the app does not use them.

## 6. Lock the rules to your account and deploy

```bash
cd firebase
cp .firebaserc.example .firebaserc      # then put your project id in it
node set-owner.mjs <your-user-uid>      # writes your UID into firestore.rules
npx firebase-tools login
npx firebase-tools deploy --only firestore:rules,firestore:indexes
```

The rules let only the listed account read or write, only under `users/<uid>/`, and never delete
progress records. Until your UID is in the list nobody can read or write anything.

## 7. Build and deploy the app

```bash
cd ../app && npm install && npm run deploy
```

`npm run deploy` builds the app, copies the build into `firebase/public` (Firebase only deploys a folder inside
`firebase/`), and deploys it. If the Firebase tool says there is no active project, run
`npx firebase-tools use --add` once in `firebase/` and pick your project.

The CLI prints the address, `https://<project-id>.web.app`. Hosting serves the app with
`noindex` headers so search engines do not list it. The app itself contains no curriculum and no
personal data; those live only in your Firestore.

## 8. First sign-in and curriculum upload

1. Open the address on the Mac, open **Settings**, sign in.
2. Under **Curriculum**, choose **Import curriculum pack** and pick `curriculum/dist/pack.json`. It
   is saved on the Mac and uploaded to your Firestore (about 16 MB, one minute).
3. Under **Import from the old trackers**, pick `legacy-progress.json` (sent separately; it holds your
   Week 1 finance ticks and diagnostic answers, and DSA Day 1).
4. Install the app on each device (INSTALL.md) and sign in there: the curriculum and the library
   download by themselves.

## Check that it costs nothing

1. Firebase console > the gear icon > **Usage and billing**: the plan says **Spark**.
2. Google Cloud console (<https://console.cloud.google.com/billing>): **no billing account** linked to the project.
3. Claude: Settings > Usage: **Usage credits** not enabled.

## Updating the app later

Either let GitHub deploy for you (next section), or `git pull`, then `cd app && npm run deploy`.
Open apps show a **"A new version of the app is ready"** banner with **Reload**; your data is untouched
(see ARCHITECTURE.md, "Updates"). The banner appears only after a new version has actually been deployed,
and an app that is already open checks about once an hour, so fully close and reopen it to see the update sooner.

## Deploy from GitHub (no Mac needed after the set-up)

`.github/workflows/deploy.yml` builds the app on GitHub and deploys it to Hosting whenever `app/` changes on
`main` (and from **Actions > Deploy app to Firebase Hosting > Run workflow**). It deploys Hosting only, never the
Firestore rules. It is free: Actions minutes are free for public repositories, and Hosting stays on Spark.

One-time set-up, in a browser:

1. **Service account.** Open <https://console.cloud.google.com/iam-admin/serviceaccounts>, pick your Firebase
   project in the top bar, **Create service account**, name it `github-deploy`, and give it two roles:
   **Firebase Hosting Admin** and **API Keys Viewer**. Finish.
2. **Key.** Open the new account > **Keys** > **Add key** > **Create new key** > **JSON**. A `.json` file downloads.
   Treat it like a password: it can deploy your site.
3. **GitHub secrets.** In the repository, **Settings > Secrets and variables > Actions > New repository secret**,
   add each of these (exact names):
   - `FIREBASE_SERVICE_ACCOUNT`: paste the whole contents of the `.json` file;
   - `FIREBASE_PROJECT_ID`: your project id (the part before `.web.app`);
   - `VITE_FB_API_KEY`, `VITE_FB_AUTH_DOMAIN`, `VITE_FB_PROJECT_ID`, `VITE_FB_APP_ID`, `VITE_FB_SENDER_ID`:
     the values from `app/.env.local`.
4. Delete the downloaded `.json` file from your Downloads folder.
5. **Actions > Deploy app to Firebase Hosting > Run workflow**. A green tick means it is live.

If the key step says key creation is disabled by an organisation policy, the project belongs to an
organisation; personal Google accounts are not affected.

## Curriculum from GitHub (no pack to import)

`.github/workflows/curriculum.yml` builds the curriculum on GitHub whenever `curriculum/` changes on `main` and
uploads it to your Firestore with `firebase/upload-curriculum.mjs`: the same documents the app writes when you import
a pack, so every signed-in device switches to it on its next sync. It skips the upload when the cloud already has that
version or a newer one. The built pack never leaves the runner (not committed, not deployed to Hosting, not kept as an
artifact), and the step prints versions and counts only, because logs of a public repository are public. Free: a few
dozen Firestore writes per upload.

It reuses the deploy key above, which can deploy your site but not write to Firestore. One-time set-up:

1. Open <https://console.cloud.google.com/iam-admin/iam?project=learning-71b7f> (your project's IAM page).
2. On the row for `github-deploy@...iam.gserviceaccount.com`, press the pencil (**Edit principal**) > **Add another
   role** > **Cloud Datastore User** > **Save**.
3. **Actions > Upload curriculum to Firestore > Run workflow**. A green tick and "Uploaded curriculum ..." in the
   run's summary mean your devices will pick it up.

The script finds your account by itself (the rules let only you store data). If it ever reports more than one
account, add a repository secret `OWNER_UID` with your UID.

What the role allows: that key can now read and change everything in your Firestore, not only the curriculum. It
could already replace the app itself (Hosting Admin), and a replaced app could read your data once you signed in,
so the added exposure is small, but keep the key secret all the same. To undo it, remove the role on the same page;
the workflow then fails with a message saying so, and importing a pack in Settings works as before.

## What could go wrong

| Symptom | Cause and fix |
|---|---|
| Settings says "The cloud refused access" | Your UID is not in `firestore.rules`: repeat step 6. |
| `auth/unauthorized-domain` on sign-in | Add the domain in Authentication > Settings > Authorized domains. |
| Google sign-in does nothing on iPhone | Home-screen apps can block the pop-up; use email and password. |
| Sync pill says "error" with `resource-exhausted` | A daily free quota was used up (unlikely; see COSTS.md). Work continues offline and syncs the next day. |

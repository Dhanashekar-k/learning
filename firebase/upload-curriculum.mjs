#!/usr/bin/env node
// Upload a curriculum pack to your Firestore: the same documents the app writes when you import a pack in
// Settings, so every signed-in device picks it up on its next sync. Run by .github/workflows/curriculum.yml on
// every push that changes curriculum/; it can also be run by hand:
//
//   cd firebase && npm install --no-save firebase-admin@14
//   FIREBASE_PROJECT_ID=<id> GOOGLE_APPLICATION_CREDENTIALS=key.json node upload-curriculum.mjs ../curriculum/dist/pack.json
//
// Environment:
//   FIREBASE_SERVICE_ACCOUNT  the service account key as JSON text (or GOOGLE_APPLICATION_CREDENTIALS, a key file)
//   FIREBASE_PROJECT_ID       the Firebase project id
//   OWNER_UID                 optional: whose account to write to. Found automatically when exactly one account
//                             has data (the rules let only owners store anything).
//   FIRESTORE_EMULATOR_HOST   for tests: talk to the emulator instead
//
// The service account needs the "Cloud Datastore User" role. The pack holds personal material, and GitHub
// Actions logs of a public repository are public, so this script prints versions and counts only.
import { readFileSync, appendFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { initializeApp, cert, applicationDefault } from 'firebase-admin/app';
import { getFirestore, FieldValue } from 'firebase-admin/firestore';

const CHUNK = 700_000; // must match CHUNK in app/src/core/sync.ts

const path = process.argv[2] || fileURLToPath(new URL('../curriculum/dist/pack.json', import.meta.url));
const projectId = process.env.FIREBASE_PROJECT_ID || process.env.GCLOUD_PROJECT;
const sa = process.env.FIREBASE_SERVICE_ACCOUNT;

function say(line) {
  console.log(line);
  if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, line + '\n');
}

async function main() {
  const pack = JSON.parse(readFileSync(path, 'utf8'));
  if (!pack.version || !pack.generatedAt || !Array.isArray(pack.library)) throw new Error(`${path} is not a curriculum pack`);
  initializeApp(process.env.FIRESTORE_EMULATOR_HOST ? { projectId }
    : { credential: sa ? cert(JSON.parse(sa)) : applicationDefault(), projectId });
  const db = getFirestore();

  let uid = process.env.OWNER_UID;
  if (!uid) {
    // users/{uid} documents may not exist themselves; listDocuments also returns ones that only hold subcollections
    const refs = await db.collection('users').listDocuments();
    if (refs.length !== 1) {
      throw new Error(refs.length ? `${refs.length} accounts have data: add an OWNER_UID repository secret to choose yours`
        : 'no account has data yet: sign in to the app once, then run this again');
    }
    uid = refs[0].id;
  }
  const ref = (coll, id) => db.collection('users').doc(uid).collection(coll).doc(id);

  const m = (await ref('curriculum', 'manifest').get()).data();
  if (m?.version === pack.version) { say(`Curriculum ${pack.version} is already in the cloud. Nothing to upload.`); return; }
  // the app's rule too: never replace a newer curriculum with an older one
  if (m?.generatedAt && m.generatedAt > pack.generatedAt) {
    say(`The cloud already has a newer curriculum (${m.version}) than this build (${pack.version}). Left it alone.`);
    return;
  }

  const { libraryText, ...index } = pack;
  const json = JSON.stringify(index);
  const chunks = [];
  for (let i = 0; i < json.length; i += CHUNK) chunks.push(json.slice(i, i + CHUNK));
  let batch = db.batch(); let bytes = 0; let ops = 0;
  const commit = async () => { if (ops) await batch.commit(); batch = db.batch(); bytes = 0; ops = 0; };
  for (let i = 0; i < chunks.length; i++) {
    batch.set(ref('curriculum', `chunk-${String(i).padStart(3, '0')}`), { i, version: pack.version, data: chunks[i] });
    ops++; bytes += chunks[i].length;
    if (bytes > 6_000_000) await commit();
  }
  await commit();

  const remote = m?.libHashes || {};
  const hashOf = new Map(pack.library.map((l) => [l.id, l.hash]));
  const hashes = {}; let sent = 0;
  if (libraryText) {
    for (const [id, text] of Object.entries(libraryText)) {
      const h = hashOf.get(id) || '';
      hashes[id] = h;
      if (remote[id] === h) continue;
      if (bytes + text.length > 6_000_000 || ops >= 400) await commit();
      batch.set(ref('library', id), { text, hash: h });
      bytes += text.length; ops++; sent++;
    }
    await commit();
  } else {
    for (const l of pack.library) hashes[l.id] = l.hash;
  }

  // the manifest goes last: devices only react to it, so they never see a half-written curriculum
  await ref('curriculum', 'manifest').set({
    version: pack.version, schema: pack.schema, chunks: chunks.length, libHashes: hashes,
    generatedAt: pack.generatedAt, uploadedAt: FieldValue.serverTimestamp(),
  });
  say(`Uploaded curriculum ${pack.version} (the cloud had ${m?.version || 'none'}): ${chunks.length} index chunks and `
    + `${sent} changed library documents. Signed-in devices pick it up on their next sync.`);
}

main().catch((e) => {
  const msg = String(e?.message || e);
  if (e?.code === 7 || /PERMISSION_DENIED|insufficient permissions/i.test(msg)) {
    console.error('::error::The service account in FIREBASE_SERVICE_ACCOUNT may not write to Firestore. Give it the '
      + '"Cloud Datastore User" role (docs/DEPLOY.md, "Curriculum from GitHub"), then run this workflow again.');
  } else {
    console.error(`::error::Curriculum upload failed: ${msg.split('\n')[0]}`);
  }
  process.exit(1);
});

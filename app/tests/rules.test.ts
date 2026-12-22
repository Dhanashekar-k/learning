// @vitest-environment node
// Runs against the Firestore emulator: npm run test:rules (see package.json).
import { describe, it, beforeAll, afterAll, beforeEach } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { initializeTestEnvironment, assertFails, assertSucceeds, type RulesTestEnvironment } from '@firebase/rules-unit-testing';
import { doc, setDoc, getDoc, deleteDoc, serverTimestamp, collection, getDocs } from 'firebase/firestore';

let env: RulesTestEnvironment;
const run = !!process.env.FIRESTORE_EMULATOR_HOST;

describe.runIf(run)('firestore security rules', () => {
  beforeAll(async () => {
    env = await initializeTestEnvironment({
      projectId: 'demo-study',
      // the real rules file, with the owner list set to the two test accounts
      firestore: { rules: readFileSync(resolve(__dirname, '../../firebase/firestore.rules'), 'utf8').replace("['OWNER_UID']", "['alice', 'bob']") },
    });
  });
  afterAll(async () => { await env?.cleanup(); });
  beforeEach(async () => { await env.clearFirestore(); });

  const rec = () => ({ status: 'done', u: Date.now(), d: 'dev1', su: serverTimestamp() });

  it('lets a user read and write only their own progress', async () => {
    const alice = env.authenticatedContext('alice').firestore();
    const bob = env.authenticatedContext('bob').firestore();
    await assertSucceeds(setDoc(doc(alice, 'users/alice/state/task:llm-w01-core-1'), rec()));
    await assertSucceeds(getDoc(doc(alice, 'users/alice/state/task:llm-w01-core-1')));
    await assertFails(getDoc(doc(bob, 'users/alice/state/task:llm-w01-core-1')));
    await assertFails(setDoc(doc(bob, 'users/alice/state/task:x'), rec()));
    await assertFails(getDocs(collection(bob, 'users/alice/state')));
  });

  it('refuses a signed-in stranger who is not in the owner list, even in their own folder', async () => {
    const mallory = env.authenticatedContext('mallory').firestore();
    await assertFails(setDoc(doc(mallory, 'users/mallory/state/task:a'), rec()));
    await assertFails(getDoc(doc(mallory, 'users/mallory/curriculum/manifest')));
    await assertFails(setDoc(doc(mallory, 'users/mallory/library/lib-x'), { text: 'x', hash: 'h' }));
    await assertFails(getDoc(doc(mallory, 'users/alice/state/task:a')));
  });

  it('refuses unauthenticated access everywhere', async () => {
    const anon = env.unauthenticatedContext().firestore();
    await assertFails(getDoc(doc(anon, 'users/alice/state/task:a')));
    await assertFails(getDoc(doc(anon, 'users/alice/curriculum/manifest')));
    await assertFails(setDoc(doc(anon, 'users/alice/library/lib-x'), { text: 'x', hash: 'h' }));
    await assertFails(setDoc(doc(anon, 'anything/else'), { a: 1 }));
  });

  it('requires timestamps and a server write time on progress records', async () => {
    const alice = env.authenticatedContext('alice').firestore();
    await assertFails(setDoc(doc(alice, 'users/alice/state/task:a'), { status: 'done', d: 'dev1', su: serverTimestamp() }));
    await assertFails(setDoc(doc(alice, 'users/alice/state/task:a'), { status: 'done', u: 1, d: 'dev1', su: new Date(0) }));
    await assertFails(setDoc(doc(alice, 'users/alice/state/BAD KEY'), rec()));
  });

  it('never allows deleting progress, but allows replacing curriculum', async () => {
    const alice = env.authenticatedContext('alice').firestore();
    await assertSucceeds(setDoc(doc(alice, 'users/alice/state/note:n1'), { md: 'x', createdAt: 1, ...rec() }));
    await assertFails(deleteDoc(doc(alice, 'users/alice/state/note:n1')));
    await assertSucceeds(setDoc(doc(alice, 'users/alice/curriculum/chunk-000'), { i: 0, version: 'v', data: '{}' }));
    await assertSucceeds(setDoc(doc(alice, 'users/alice/curriculum/manifest'), { version: 'v', chunks: 1 }));
    await assertFails(setDoc(doc(alice, 'users/alice/curriculum/other'), { x: 1 }));
    await assertSucceeds(deleteDoc(doc(alice, 'users/alice/curriculum/chunk-000')));
    await assertSucceeds(setDoc(doc(alice, 'users/alice/library/lib-dsa-method'), { text: '# x', hash: 'abc' }));
    await assertFails(setDoc(doc(alice, 'users/alice/library/lib-dsa-method'), { text: 1, hash: 'abc' }));
  });
});

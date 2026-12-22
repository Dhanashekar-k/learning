#!/usr/bin/env node
// Put your Firebase user UID(s) into firestore.rules: node set-owner.mjs <uid> [<uid> ...]
// Then deploy the rules: npx firebase-tools deploy --only firestore:rules
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const uids = process.argv.slice(2);
if (!uids.length || uids.some((u) => !/^[A-Za-z0-9_-]{1,128}$/.test(u))) {
  console.error('usage: node set-owner.mjs <uid> [<uid> ...]   (UIDs are letters, digits, - and _)');
  process.exit(1);
}
const file = join(dirname(fileURLToPath(import.meta.url)), 'firestore.rules');
const src = readFileSync(file, 'utf8');
const out = src.replace(/return \[[^\]]*\]; \/\/ owners/, `return [${uids.map((u) => `'${u}'`).join(', ')}]; // owners`);
if (out === src && !src.includes(`'${uids[0]}'`)) { console.error('could not find the owners() line in firestore.rules'); process.exit(1); }
writeFileSync(file, out);
console.log(`firestore.rules now allows: ${uids.join(', ')}`);

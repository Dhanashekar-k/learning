import { openDB, type IDBPDatabase } from 'idb';

// One IndexedDB database per browser profile. Stores:
//   state       progress records, key "<kind>:<id>" -> record
//   meta        small values: deviceId, outbox, sync cursor, curriculum version
//   curriculum  "pack" -> curriculum pack without library text
//   library     library id -> { text, version }
export const DB_NAME = 'study-platform';
export const DB_VERSION = 1;

let dbp: Promise<IDBPDatabase> | null = null;

export function db(): Promise<IDBPDatabase> {
  if (!dbp) {
    dbp = openDB(DB_NAME, DB_VERSION, {
      upgrade(d, oldVersion) {
        // versioned upgrades: add a branch per version, never edit an old one
        if (oldVersion < 1) {
          d.createObjectStore('state');
          d.createObjectStore('meta');
          d.createObjectStore('curriculum');
          d.createObjectStore('library');
        }
      },
      blocked() { console.warn('IndexedDB upgrade blocked by another tab'); },
    });
  }
  return dbp;
}

export async function metaGet<T = any>(key: string): Promise<T | undefined> {
  return (await db()).get('meta', key);
}
export async function metaSet(key: string, value: any): Promise<void> {
  await (await db()).put('meta', value, key);
}

/** Close and forget the connection (tests and "remove local data"). */
export async function closeDb() {
  if (dbp) { (await dbp).close(); dbp = null; }
}

export async function wipeLocal() {
  await closeDb();
  await new Promise<void>((res, rej) => {
    const r = indexedDB.deleteDatabase(DB_NAME);
    r.onsuccess = () => res(); r.onerror = () => rej(r.error); r.onblocked = () => res();
  });
}

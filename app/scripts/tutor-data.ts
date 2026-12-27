// Builds the Claude tutor's data file from the curriculum pack, with the same prompt code the app uses.
//   npx tsx scripts/tutor-data.ts ../curriculum/dist/pack.json ../tutor/lessons.json
// Output: one JSON array, one record per line (meta, tracks, units, topics, tasks). Curriculum text only:
// no progress, notes, answers you wrote, or library documents.
import { readFileSync, writeFileSync } from 'node:fs';
import { Curriculum } from '../src/core/pack';
import { RULES, STYLE, taskLines, topicContext } from '../src/core/prompts';

const [, , src, out] = process.argv;
if (!src || !out) { console.error('usage: tutor-data.ts <pack.json> <lessons.json>'); process.exit(2); }
const cur = new Curriculum(JSON.parse(readFileSync(src, 'utf8')));
const recs: unknown[] = [{ k: 'meta', version: cur.pack.version, style: STYLE }];
for (const t of cur.tracks) recs.push({ k: 'track', id: t.id, name: t.name, short: t.short, color: t.color, unitLabel: t.unitLabel, rules: RULES[t.id] || '' });
for (const t of cur.tracks) for (const u of cur.unitsOf.get(t.id) || []) {
  recs.push({ k: 'unit', id: u.id, track: t.id, label: u.label, title: u.title, topics: u.topicIds });
  for (const tpId of u.topicIds) {
    const tp = cur.topic.get(tpId); if (!tp) continue;
    recs.push({ k: 'topic', id: tp.id, track: t.id, unit: u.id, title: tp.title, ctx: topicContext(cur, tp.id, 12000), tasks: tp.taskIds });
    for (const id of tp.taskIds) {
      const k = cur.task.get(id); if (!k) continue;
      const r: Record<string, unknown> = { k: 'task', id, track: t.id, unit: u.id, topic: tp.id, title: k.title, type: k.type, min: k.minutes, req: !!k.required, lines: taskLines(k) };
      if (k.answer) r.answer = k.answer;
      recs.push(r);
    }
  }
}
const json = '[\n' + recs.map((r) => JSON.stringify(r)).join(',\n') + '\n]\n';
// The DSA model loops and solutions are locked until you attempt each problem; the tutor never gets them.
for (const l of cur.pack.library.filter((x) => x.lockedBy)) {
  const head = (cur.pack.libraryText?.[l.id] || '').split('\n', 1)[0];
  if (json.includes(l.id) || (head && json.includes(head))) { console.error(`tutor data would contain locked document ${l.id}`); process.exit(1); }
}
writeFileSync(out, json);
console.log(`${recs.length} records, ${(readFileSync(out).length / 1e6).toFixed(2)} MB, pack ${cur.pack.version}`);

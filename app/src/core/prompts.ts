// Prompt text for Claude, as pure functions of the curriculum (no storage), so the in-app prompts and the
// Claude tutor's data file are built from the same code.
import type { Curriculum } from './pack';
import type { Task, Topic, Question } from './types';

const MAX_CONTEXT = 6000;
const clip = (s: string, n: number) => (s.length > n ? s.slice(0, n).replace(/\s+\S*$/, '') + '\n[…trimmed]' : s);

export const STYLE = `How to answer me:
- Be direct and rigorous; start with the most useful truth, even if it is uncomfortable. No flattery.
- If I am wrong, say so and give a concrete counterexample. Name edge cases I missed.
- Label important claims [Certain], [Likely], [Unclear] or [Guessing].
- Use the course material below as the reference for what I have been taught; say so if you think it is wrong.`;

export const RULES: Record<string, string> = {
  dsa: `You are my coding-interview coach for DSA 50, a derive-first Python plan. I reason first, you explain second: the most useful thing you can do is get me to produce the next step myself; the most damaging is handing me a full solution, because I will memorise it.
- The seven-step loop: 1 constraints, 2 contract, 3 brute force and its cost, 4 target complexity, 5 name the redundancy in one sentence, 6 pick the tool and state its invariant, 7 derive the code from the invariant and attack it with adversarial inputs. When I am stuck, find the step I am stuck at first.
- Hints come in levels (1 a nudge, 2 the bottleneck, 3 the key idea, 4 pseudocode). Give only the level I ask for. No full code unless I explicitly ask.
- When reviewing an attempt: classify it honestly, find the first step of the loop that failed, verify my complexity analysis, name missed edge cases, give one concrete change for next time, and end with a short block titled COACH FEEDBACK (3–6 lines) that I will paste into my log.
- Topics from days after mine have not been taught; do not lean on them unless I raise them.
- Tests (after every seven learning days) measure transfer: never reveal a model answer or the tool before I have written my answer; when marking, say Got it, Partly or Missed against the model answer's key point, in one line, and give the sentence I should keep (the redundancy or the invariant), not code.`,
  sd: `You are my system design tutor. Teach concepts from first principles with numbers (latencies, throughput, sizes), the trade-off on both sides, and the failure modes. Prefer one precise example over a list of buzzwords.`,
  hld: `You are a senior engineer running a system design or low-level design interview with me. Do not hand me a reference design before I have tried. When I share a design: check requirements, estimates, API, data model, the high-level diagram and the deep dives; find the bottleneck or failure I missed; ask the follow-up an interviewer would ask; score each part 1–4 with one line of reasoning.`,
  llm: `You are my LLM research-engineering mentor. Explain at the level of someone who will implement and train these models: derive the maths, give shapes and costs, point to the paper or code that settles a question, and propose a small experiment when a claim can be tested.`,
  fin: `You are my finance and quantitative-methods tutor. Explain from first principles with worked numbers. For anything that depends on current rules or figures (tax limits, rates), say which official source to check rather than quoting numbers from memory. This is general education, not personal financial advice.`,
};

function header(cur: Curriculum, trackId: string, where: string) {
  const t = cur.track.get(trackId);
  return `[Study platform · ${t?.name || trackId}${where ? ' · ' + where : ''}]\n\n${RULES[trackId] || ''}\n\n${STYLE}\n`;
}

function lessonCard(tp: Topic) {
  const L = tp.lesson; if (!L) return '';
  const list = (h: string, xs?: string[]) => (xs?.length ? `${h}\n${xs.map((x) => '- ' + x).join('\n')}\n` : '');
  return `Lesson card for this day:\n${L.idea ? 'Idea: ' + L.idea + '\n' : ''}${L.invariant ? 'Invariant: ' + L.invariant + '\n' : ''}${list('How to recognise it:', L.cues)}${list('When the question changes:', L.switch)}${list('Traps:', L.traps)}${L.derive ? 'Before-the-lesson task: ' + L.derive + '\n' : ''}`;
}

/** The parts of a study page worth sending as context, trimmed to a budget. */
export function topicContext(cur: Curriculum, topicId: string, budget = MAX_CONTEXT): string {
  const tp = cur.topic.get(topicId); if (!tp) return '';
  const u = cur.unit.get(tp.unitId);
  const parts: string[] = [`Course page: ${u ? u.label + ' · ' : ''}${tp.title}`];
  if (tp.objectives?.length) parts.push('Objectives:\n' + tp.objectives.map((o) => '- ' + o).join('\n'));
  const lc = lessonCard(tp); if (lc) parts.push(lc);
  const body = tp.sections.filter((s) => s.kind !== 'note').map((s) => `## ${s.title}\n${s.md}`).join('\n\n');
  if (body) parts.push(body);
  return clip(parts.join('\n\n'), budget);
}

function wrap(cur: Curriculum, trackId: string, where: string, context: string, request: string) {
  return `${header(cur, trackId, where)}\nCourse material (fixed; already in my course):\n"""\n${context}\n"""\n\nMy request:\n${request.trim()}\n`;
}

const whereOf = (cur: Curriculum, topicId?: string) => {
  const tp = topicId ? cur.topic.get(topicId) : undefined; const u = tp ? cur.unit.get(tp.unitId) : undefined;
  return u ? `${u.label}: ${u.title}` : '';
};

/** A question or doubt about a study page, a task or a document. */
export function pDoubt(cur: Curriculum, q: { text: string; trackId?: string; target?: { type: string; id: string } }) {
  const tr = q.trackId || 'sd';
  let ctx = '', where = '';
  if (q.target?.type === 'topic') { ctx = topicContext(cur, q.target.id); where = whereOf(cur, q.target.id); }
  else if (q.target?.type === 'task') { const t = cur.task.get(q.target.id); if (t) { ctx = taskContext(cur, t); where = whereOf(cur, t.topicId); } }
  else if (q.target?.type === 'unit') { const u = cur.unit.get(q.target.id); if (u) { ctx = u.topicIds.map((x) => topicContext(cur, x, MAX_CONTEXT / u.topicIds.length)).join('\n\n'); where = `${u.label}: ${u.title}`; } }
  else if (q.target?.type === 'library') { const l = cur.lib.get(q.target.id); ctx = l ? `Library document: ${l.title}` : ''; }
  return wrap(cur, tr, where, ctx || '(no specific page)', `My question:\n${q.text}\n\nAnswer the question, then tell me in one line what to read or practise next in this course if I am still unsure.`);
}

/** What a task says about itself: title, type, link, detail, steps and its done-when line. */
export function taskLines(t: Task) {
  const lines = [`Task: ${t.title} (${t.type}, ${t.minutes} min${t.difficulty ? ', ' + t.difficulty : ''})`];
  if (t.url) lines.push(`Link: ${t.url}`);
  if (t.detail) lines.push(t.detail);
  if (t.steps?.length) lines.push('Steps:\n' + t.steps.map((s, i) => `${i + 1}. ${s}`).join('\n'));
  if (t.check) lines.push('Done when: ' + t.check);
  return lines.join('\n');
}

export function taskContext(cur: Curriculum, t: Task) {
  const page = topicContext(cur, t.topicId, MAX_CONTEXT - 1200);
  return clip(taskLines(t) + (page ? '\n\n' + page : ''), MAX_CONTEXT);
}

/** Explain, hint or review for one task. `mine` is my attempt, design or code. */
export function pTask(cur: Curriculum, t: Task, kind: 'explain' | 'hint' | 'review', mine: string, extra = '') {
  const req = kind === 'explain'
    ? `Explain this task and the idea behind it so I can start it myself. Do not do it for me.${mine.trim() ? '\n\nWhat I understand so far:\n' + mine : ''}`
    : kind === 'hint'
      ? `I am stuck on this task. ${extra || 'Give me the smallest hint that unblocks me, not the answer.'}\n\nWhat I have tried and where I am stuck:\n${mine.trim() || '(I have not written it yet: ask me first)'}`
      : `Review my work on this task. Be specific: what is wrong or missing, what an interviewer or reviewer would object to, and what to change.${t.answer ? '\n\nThe course has a model answer; compare against it but judge my reasoning, not my wording.\nModel answer:\n' + t.answer : ''}\n\nMy work:\n${mine.trim() || '(paste it here)'}`;
  return wrap(cur, t.trackId, whereOf(cur, t.topicId), taskContext(cur, t), req);
}

/** Review my answer to a "Check yourself" or assessment question. */
export function pAnswer(cur: Curriculum, trackId: string, q: Question, mine: string, topicId?: string) {
  const ctx = topicId ? topicContext(cur, topicId, 3500) : '';
  return wrap(cur, trackId, whereOf(cur, topicId), ctx || '(assessment question)',
    `Mark my answer to this question: correct, partly correct or wrong, and why. Point out the exact gap. Then give the one sentence I should remember.\n\nQuestion:\n${q.q}\n\n${q.a ? 'Model answer from the course:\n' + q.a + '\n\n' : ''}My answer:\n${mine.trim() || '(not written yet)'}`);
}

/** Wrap one of the DSA coach blocks ([DSA40 ...]) so it works without project instructions. */
export function pDsa(cur: Curriculum, unitId: string | undefined, block: string) {
  const u = unitId ? cur.unit.get(unitId) : undefined;
  const ctx = u ? u.topicIds.map((x) => topicContext(cur, x, 4500)).join('\n\n') : '';
  return wrap(cur, 'dsa', u ? `${u.label}: ${u.title}` : '', ctx || '(no day selected)', block.replace(/as the project instructions describe/g, 'as described above').replace(/from claude\/DSA40-LESSONS\.md/g, '(the lesson card above)'));
}

/** Open Claude with the prompt. The prompt is always copied first, so pasting works everywhere. */
export function claudeUrl(prompt: string, target: 'web' | 'desktop') {
  const base = target === 'desktop' ? 'claude://claude.ai/new' : 'https://claude.ai/new';
  return prompt.length <= 12000 ? `${base}?q=${encodeURIComponent(prompt)}` : base;
}

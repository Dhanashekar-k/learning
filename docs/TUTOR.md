# The Claude tutor

A private page in your Claude account for asking Claude about any lesson in the course, with every chat saved
with its lesson. Link: https://claude.ai/artifact/DG94YLKhj7afVvgaQBcykS (only you can open it; the study app's
Settings, Asking Claude, can point at another copy).

## Using it

- In the study app, press **Chat with Claude** on a study page, a day or week, or a task. The tutor opens at that
  lesson. You can also find any lesson with the tutor's search box ("Week 12", "sliding window").
- The first question on a device asks you to allow the page to use Claude. Choose Allow.
- Claude gets the lesson's course material and the track's tutoring rules with every question, plus the earlier
  turns of the chat. The left side shows exactly what it gets.
- Quick prompts: Explain it, Quiz me, and for tasks Give me a hint or Review my work. DSA problems get hint levels 1
  to 4 (nudge, bottleneck, key idea, pseudocode) and Review my attempt, following the DSA 50 coaching rules. A quick
  prompt only fills the box, so you can add your attempt before sending.
- Add a photo of handwritten working where the page offers it. Photos are sent with that question but not saved.
- Search the web, where offered, lets Claude look things up and shows its sources. It is slower and uses more of
  your plan.
- Every chat is saved with its lesson and shows on your Mac, iPad and iPhone. New chat starts another one about the
  same lesson.

## Model and cost

- The model menu defaults to Opus 4.8 at high effort, as you asked. Opus 5.5 is offered too. If the named model is not
  available to your plan in that view, the most capable one your plan allows answers, and the answer says so.
- It runs on your Claude plan's usage, like any chat. With usage credits off (Claude Settings, Usage), reaching a
  limit pauses answers until the limit resets; nothing is charged.

## Keeping a copy in the study app

Tutor chats are stored in your Claude account, not in Firebase. To keep a copy in the study app (searchable offline,
under Questions): in the tutor, Download all chats; in the study app, Settings, Asking Claude, choose that file.
Importing again only adds or updates what changed.

## When the curriculum changes

The tutor reads `tutor/lessons.json`, built from the curriculum pack:

    cd app && npm run tutor:data

Then ask Claude to update the tutor page with the new `lessons.json` (it lives in your Claude account, so it is
updated from a Claude session, not by deploying). Saved chats are kept: they are stored by lesson id, and ids do not
change.

## Limits

- Chats need a connection; the study app itself works offline.
- Claude cannot open links from the course; it answers from the material sent, its own knowledge and, if you turn it
  on, web search.
- The page is private to your Claude account: anyone signed in to that account can open the tutor and its chats.

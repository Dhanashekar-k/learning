# The DSA 40 method

*Transcribed word for word from the Method tab of the DSA 40 Tracker artifact (Dec 2026). Original content.*

You have plenty of material. What was missing is attempts on problems you had not rehearsed, and the habit of deriving a solution instead of recalling one. Everything here serves that.

## Five rules

1. **Attempt before explanation.** Every lesson opens with a task you try before you read the card or ask the coach.
2. **Derive, do not recall.** A solve counts only if you can state what the brute force recomputes and the invariant your code keeps.
3. **The smallest possible help, on a clock.** Easy 15 minutes, Medium 30, Hard 45. Walk the stuck ladder, then ask for hint level 1 before 2, 3 or 4.
4. **Every miss comes back.** Hinted, read, unsolved or unexplained problems return to be solved from a blank editor.
5. **Measure only on unfamiliar problems.** One unlabeled problem every lesson day, a checkpoint every seventh day.

## The seven-step loop

Run it on every problem, aloud or in writing.

1. Read the constraints before the story.
2. Restate the problem as an input to output contract.
3. Say a brute force and its complexity.
4. Compute the target complexity from the constraints.
5. Name the redundancy in one sentence: the brute force recomputes ___ for every ___.
6. Pick the tool that removes it, and state its invariant.
7. Derive the code from the invariant, then attack it with adversarial inputs.

If you are stuck, you are stuck at one of these steps. Name it first: step 3 is comprehension, step 5 is the real difficulty, step 7 is implementation.

### The stuck ladder, before any hint

1. Reread the constraints. What complexity do they allow?
2. Solve a smaller version: n = 1, 2, 3.
3. Hand-solve one example slowly and write down each decision you made.
4. Name what the brute force wastes.
5. Try sorting or precomputing.
6. Think about the last decision.

## How an attempt is classified

You answer what happened; the tracker picks the label.

| Result | Help used | Before starting | Logged as |
|---|---|---|---|
| Accepted | None | Never seen, or seen but not remembered | Independent |
| Accepted | None | Remembered the solution | Remembered |
| Accepted | Hint level 1 to 4 | Any | Hinted |
| Accepted | Read a solution | Any | Read solution |
| Not accepted | Any | Any | Unsolved |

Hinted or unexplained: one clean re-solve three or four days later clears it. Read or unsolved: two clean re-solves, after two days and then six more. A clean re-solve is accepted, with no help, and explained. A remembered solve you can explain is not queued; the coach tests it with a variation instead.

## Modes, levels and the Day 40 target

Each checkpoint (Days 1, 7, 14, 21, 28, 35) sets the mode for the days that follow.

- **Repair (under 40%).** Core problems only. Replace the optional problems with review-queue re-solves and your checkpoint misses. If you miss the first two core problems, ask the coach for two easier ones on today's topic.
- **Steady (40% to 69%).** Core problems, then "More practice" if time remains. Skip stretch.
- **Push (70% and above).** Core problems, then stretch. Take five minutes off each time limit.

Your level is the share of your last twenty cold mediums solved independently inside 30 minutes. The Day 40 target is Level 3: at least 65% of cold mediums and 90% of cold easies inside the limit, the invariant stated for every independent solve, no line under 3 of 4 on the last two mock scorecards, and four of six simulation problems accepted inside the clock. On hard problems the target is a correct brute force and a named bottleneck.

Level 3 is not an offer. Interviews also score behavioural answers and sometimes design, and the problem you draw matters.

| Level | Name | Meaning | Range |
|---|---|---|---|
| L0 | Recall-dependent | Solves mostly what has been seen before. | 0% to 24% |
| L1 | Foundations forming | Starts unfamiliar mediums correctly and finishes some. | 25% to 44% |
| L2 | Assessment-viable | Finishes about half of unfamiliar mediums in time. | 45% to 64% |
| L3 | Interview-ready on core topics | The Day 40 target. | 65% to 84% |
| L4 | Strong | Consistent on mediums; ready to push hards. | 85% and up |

## Missed days

Day N is always the next unfinished day, whatever the date. Nothing is skipped and nothing is doubled.

- Away 1 day: clear the review queue, then continue.
- Away 2 to 3 days: clear the review queue and re-solve one problem from the last finished day.
- Away 4 to 7 days: a 90-minute re-entry before new material.
- Away 8 days or more: re-take three problems from your last checkpoint before moving on.

## Where attempts break (tags and the fix for each)

| Tag | Meaning | What to do about it |
|---|---|---|
| Steps 1–2 | Misread the problem | Write the contract and two examples before you think about an approach. |
| Step 3 | No brute force | A comprehension gap. For five problems, state only the brute force and its cost; do not solve them. |
| Step 5 | Could not find the key idea | A recognition gap. Redo the "When the question changes" drills for the topic, and ask the coach for three look-alike problems to classify without solving. |
| Step 6 | Picked the wrong tool | A precondition gap. For each tool you know, state the input on which it gives a wrong answer. |
| Step 7 | Right idea, could not code it | A fluency gap. Rebuild the primitive from its invariant three times on three different days. |
| Edge cases | Missed edge cases | Run the adversarial list (empty, one element, duplicates, negatives, answer at either end, no answer) before every submit. |
| Too slow | TLE | Compute the budget from the constraints before choosing an approach. |
| Ran out of time | — | Give steps 1 to 5 ten minutes at most; be typing by minute 12 on a medium. |

## Working with your coach

1. Once: paste the coach instructions into the project's instructions, so every chat in the project follows them.
2. Each day: start a new chat in the project. Use the copy buttons here; each one produces a block that starts with [DSA40 ...] and carries the state the coach needs.
3. Lesson request after you attempt the discovery task. Hint request at the smallest level. Attempt review after you log. Paste the COACH FEEDBACK block back into the attempt.
4. When you ask where you stand, paste the progress snapshot first.

*Note added in the consolidated app (new): the coach is optional. Every copy button still works, but nothing in the app needs a Claude chat or a paid model. The app never moves a day, re-plans or chooses the next problem for you; the review queue and modes above are shown as suggestions you can act on or ignore.*

# Asteroid Collision

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/asteroid-collision
**Topics:** Array, Stack, Simulation
**Main Pattern:** Elimination stack — process left to right, keep the survivors, and let each incoming left-mover fight the stack top until it dies or the fight ends
**CSV Position:** 45
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get an array of non-zero integers standing for asteroids in a row, listed in order of
position from left to right. `|value|` is the asteroid's size; the sign is its direction —
positive means it flies right, negative means it flies left. **Every asteroid moves at the
same speed.** We simulate all the collisions and return whatever is left, in position order.

Collision rules: the smaller one explodes; if the sizes are equal **both** explode; two
asteroids moving the same way never meet.

The details that actually change the code:

- **Same speed** is the load-bearing physical fact, and it is easy to skim past. Because
  everything moves at the same rate, `+` never catches `+` and `-` never catches `-`, and a
  `-` sitting to the *left* of a `+` is moving away from it forever. **The only pattern that
  ever collides is a `+` immediately followed (among the current survivors) by a `-`.**
  Every other adjacency is permanently safe.
- **"Immediately followed among survivors", not "immediately followed in the input."** In
  `[10, 2, -5]` the `-5` first meets `2`, destroys it, and only *then* meets the `10`.
  Destroying one asteroid can expose a new collision behind it — collisions cascade.
- **Equal sizes kill both.** This is the rule people implement halfway: they remember to
  remove the one already stored but forget that the incoming one dies too, so it keeps flying
  and destroys things it should never have reached. `[9, 1, 2, 3, -3]` is `[9, 1, 2]`, not
  `[9]`.
- **Order is preserved.** We return survivors in their original left-to-right order, so
  whatever structure we use has to give the answer back in that order.
- Constraints: `2 <= len(asteroids) <= 10^4`, `-1000 <= asteroids[i] <= 1000`,
  `asteroids[i] != 0`. So there is no "zero-size" asteroid to reason about, sizes repeat
  freely (equality is common, not exotic), and `n = 10^4` is exactly the size where an O(n²)
  simulation becomes too slow in Python.

What makes it hard is not any single collision — it is that resolving one collision can
create another one *behind* it, so a naive "scan and fix" turns into "scan and fix, then
start over", and that repetition is the thing to remove.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the setup and immediately pin down the *only* collision pattern (`+` then `-`).
   Getting that out early shows you read "all move at the same speed" and understood it.
2. Confirm the equal-size rule out loud — it is the rule most likely to be misremembered.
3. Do `[10, 2, -5]` by hand to expose the cascade: one asteroid can win several fights in a
   row.
4. Name the naive fixpoint simulation, give its cost, and say what you want to avoid.

Something you could actually say:

> "Everything moves at the same speed, so two asteroids only ever meet if the left one is
> going right and the right one is going left — a `+` immediately before a `-`. Every other
> arrangement is safe forever: `+ +` never catch each other, `- -` never catch each other,
> and `- +` are flying apart. So the whole problem is: repeatedly find a `+ -` adjacency,
> resolve it, and note that resolving it can create a new `+ -` adjacency where the two
> neighbours used to be separated.
>
> Let me do `[10, 2, -5]`. The `2` and `-5` meet, `-5` is bigger so the `2` goes. Now `10`
> and `-5` are adjacent, they meet, `10` wins. Answer `[10]` — so the `-5` fought twice.
>
> The straightforward version is: scan for a `+ -` pair, delete the loser or losers, and
> start the scan again. Each pass removes at least one asteroid so it terminates, but that's
> O(n²) and `n` is 10⁴. Let me get that right first and then look at what I'm re-scanning."

---

# 3. Clarifying Questions

- On equal sizes, do both really explode, or does one survive? (Both — but confirm it, since
  it is the rule that most changes the code.)
- Can a value be `0`? (Constraints say no. Worth asking because a zero-size asteroid would
  need a direction rule.)
- Is the array given in position order, and must the output preserve that order? (Yes to
  both.)
- Do asteroids that already left the row keep travelling, i.e. can a surviving left-mover at
  the very front still hit something? (No — anything that reaches the left end just flies
  away. The array is the whole universe.)
- Can two asteroids start at the same position? (No — they are "in a row", distinct
  positions; that is what makes adjacency well defined.)
- Do the returned survivors need their positions updated? (No, just the values in order.)

**Which constraints decide the algorithm:** `n <= 10^4` is the number that matters. A
fixpoint simulation is O(n²) in the worst case, which is 10⁸ elementary steps in Python —
seconds, not milliseconds, and that is before counting that each `del` from a Python list is
itself O(n). So the target is a **single left-to-right pass**. The size bound `|v| <= 1000`
is deliberately small and tells you nothing about the algorithm — no bucketing or counting
trick is intended; sizes are only ever compared. The guarantee `asteroids[i] != 0` removes the
only genuinely ambiguous input.

---

# 4. What Should I Notice?

### "They all move at the same speed"

This is the sentence that collapses the problem. With equal speeds, relative motion between
two asteroids is zero unless their signs differ *in the specific way* `+` then `-`. So there
is no physics to simulate, no positions to track, no time steps. The entire dynamics reduce to
a rule about **adjacent pairs in a sequence**, and the problem becomes a string-rewriting
problem: repeatedly rewrite the pattern `+x, -y` according to the size comparison, until no
occurrence of the pattern remains. Recognising "this is a rewriting-to-a-normal-form problem"
is worth more here than any specific data structure.

### Resolving a collision can create a new one

`[10, 2, -5]`: killing the `2` puts `10` and `-5` next to each other. So this is not a single
scan — it is a **cascade**, and cascades are exactly what a stack handles well, because the
thing you must reconsider after a removal is always the element *immediately before* the one
you just removed.

### Which survivors are still at risk?

This is the observation the whole optimal solution is built on. Walk the input left to right
and keep the current survivors. Ask: **which of them can still be destroyed by an asteroid I
have not read yet?** A future asteroid can only reach leftwards, so it must be a `-`. A `-`
cannot hurt another `-` (same direction). So **only the right-moving survivors are at risk,
and a left-moving survivor is settled forever the moment it is placed.** Furthermore an
incoming `-` reaches the *nearest* right-mover first — the most recently added one.

Most recently added, removed first, added at the same end: that is the definition of a
**stack**. The structure is not a guess; it falls out of "the survivor that gets attacked next
is always the one added last".

### The survivor list has a shape

Follow that reasoning one step further and you get a real invariant: at every moment the
survivor list is **all left-movers, then all right-movers** (`-,-,…,-,+,+,…,+`). It cannot
contain a `+` before a `-`, because that pair would have collided. So the "at-risk" part is
exactly the suffix of positives — a contiguous block at the top of the stack.

### `n = 10^4` with an O(n²) obvious solution

The gap between the naive bound (10⁸) and the target (10⁴) is four orders of magnitude, which
is the standard signal for "replace repeated re-scanning with one pass plus a helper
structure".

---

# 5. Brute-Force Approach

## Intuition

Take the rules literally. Look for any place where a right-moving asteroid is immediately
followed by a left-moving one, resolve that collision by deleting the loser (or both on a
tie), and then start looking again from the front — because the deletion may have created a
new collidable pair. Repeat until a full scan finds nothing. That is a fixpoint computation:
keep rewriting until nothing can be rewritten.

## Algorithm

1. Copy the input into `result` so we do not mutate the caller's list.
2. Set `collided = True`.
3. While `collided`:
4. &nbsp;&nbsp;Set `collided = False`.
5. &nbsp;&nbsp;For each `i` from `0` to `len(result) - 2`:
6. &nbsp;&nbsp;&nbsp;&nbsp;If `result[i] > 0` and `result[i+1] < 0` — the only collidable
   pattern — compare `result[i]` with `-result[i+1]`: delete index `i` if the left one is
   smaller, delete index `i+1` if the right one is smaller, delete both on a tie. Set
   `collided = True` and `break` out of the scan to restart from the front.
7. Return `result`.

## Python Code

```python
from typing import List


class SolutionBruteForce:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        result = list(asteroids)

        collided = True
        while collided:
            collided = False
            for i in range(len(result) - 1):
                left, right = result[i], result[i + 1]
                if left > 0 and right < 0:          # only this pattern ever meets
                    if left < -right:
                        del result[i]               # left one is smaller: it explodes
                    elif left > -right:
                        del result[i + 1]           # right one is smaller: it explodes
                    else:
                        del result[i:i + 2]         # equal sizes: both explode
                    collided = True
                    break                           # restart the scan from the front

        return result
```

## Time Complexity

**O(n²).** Every execution of the `while` body that sets `collided = True` deletes at least
one element, and the list only ever shrinks, so there are at most `n` such rounds. Each round
costs two things: the scan, which walks up to `n - 1` adjacent pairs, and the deletion, which
in a Python list shifts every element after the removal point and is itself O(n). So each
round is O(n) and the total is `n × O(n) = O(n²)`.

The bound is tight, not pessimistic. Take `[1] * 9999 + [-1000]`. The only collidable pair is
at the very end, so every round scans ~10⁴ positions to find it, deletes one `1`, and starts
over — 9999 rounds × ~10⁴ steps ≈ **10⁸ elementary operations**, plus 9999 O(n) deletions on
top.

## Space Complexity

**O(n)** for the working copy of the array. That copy is also the output, so the auxiliary
space beyond the answer is O(1). Nothing else is allocated.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is specific and easy to name: **after resolving a collision we throw away
everything we learned and re-scan the array from index 0.** But the deletion is local — it
can only create a new collidable pair *at the seam where the deletion happened*. Every pair we
re-examine to the left of that seam was checked in the previous round and was safe then and is
still safe now, because nothing about it changed. So each round re-verifies `O(n)` facts that
were already established, in order to discover one new local fact.

The `del` calls are a second, independent inefficiency: removing from the middle of a Python
list is O(n) memory movement, and we do it up to `n` times. Even a version with a perfect
"resume where you left off" scan would still pay O(n²) for the deletions alone unless it
switches to a structure where removal is O(1) at the end.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct repetitions, and it is worth separating them because they need different fixes.

**Repetition 1 — the restarted scan.** After a deletion at position `i`, the brute force
re-checks pairs `(0,1), (1,2), …` from scratch. But a pair `(j, j+1)` with `j + 1 < i` is
made of the same two asteroids it was made of last round, in the same order, so its
collidability is unchanged. We are re-deriving `O(n)` unchanged facts per round, `n` times.

**Repetition 2 — the deletions.** Each `del result[i]` shifts the entire tail of the list.
Over a run we shift `O(n)` elements `O(n)` times.

Underneath both is a single conceptual mistake: we are treating the array as a static thing
to be repeatedly patched, when what we actually have is a **left-to-right process**.

## What information do I wish I had?

Reframe: instead of fixing up a whole array, read the asteroids one at a time in order and
maintain the set of survivors of the prefix read so far. Now ask the question that matters:

> **"Of the survivors so far, which ones can a future asteroid still destroy — and in what
> order will it reach them?"**

Answer it carefully, because this single answer is the entire optimal solution:

- A future asteroid destroys leftwards only if it is itself a **left-mover** (`-`). A future
  `+` is flying away from everything already placed and can never touch any of it.
- A left-mover cannot destroy a survivor that is also a left-mover — same direction, same
  speed, they never meet. **So a `-` in the survivor list is permanently safe the instant it
  is placed. It is never revisited.**
- A left-mover therefore only threatens the **right-moving** survivors, and it meets the
  nearest one first — which, since we are appending survivors in order, is the **most recently
  added** survivor.
- If that fight destroys the stacked right-mover, the incoming `-` keeps flying and meets the
  **next** most recently added right-mover, and so on. Removal continues from the same end.

So my wish is precise: *"give me the most recently added survivor in O(1), let me remove it in
O(1), and then give me the next one, also in O(1) — and let me append in O(1) when the fight
ends."*

## What data structure or technique provides that?

A **stack** — literally a Python list used with `append` and `pop` at the right end. Every
operation in the wish list is exactly one stack operation:

| Wish | Stack operation | Cost |
| ---- | --------------- | ---- |
| Which survivor does the incoming `-` meet next? | `survivors[-1]` | O(1) |
| The stacked one exploded, expose the next | `survivors.pop()` | O(1) |
| This asteroid survived, record it | `survivors.append(asteroid)` | O(1) |
| Produce the answer in position order | return the stack itself | O(1) |

That last row deserves emphasis: because we push survivors in input order and only ever pop
from the top, the stack's bottom-to-top order **is** left-to-right position order. There is no
reversal at the end, unlike most stack problems. The stack is the answer.

Contrast this with the alternatives to show why the stack is the *right* structure, not just
*a* structure: a doubly linked list would also give O(1) deletion, but you would still need a
"where do I resume scanning?" rule and you would pay pointer bookkeeping to get the answer
back in order. A queue is wrong outright — the asteroid we must reconsider after a removal is
the most recent, not the oldest. The LIFO discipline is not incidental; it is forced by
"the incoming left-mover meets the nearest right-mover first, and the nearest is the newest".

## What complexity does that remove?

It removes the outer `while` loop entirely — the restart is gone, replaced by "keep fighting
the top until this asteroid's fate is decided".

Time drops from **O(n²) to O(n) amortized**. The `while` inside the loop is not O(1) per
iteration, so the accounting has to be amortized, and the argument is a one-liner: **every
asteroid is pushed at most once and popped at most once.** The total number of pops across the
entire run is therefore at most `n`, no matter how they are distributed. A single incoming
asteroid may pop 9999 predecessors — but then those 9999 are gone forever and can never be
popped again. Total work: at most `n` pushes, at most `n` pops, `n` loop iterations → O(n).

Space stays **O(n)**, but it is now the output itself rather than a scratch copy, and the
per-deletion O(n) shifting is gone because `pop()` from the end moves nothing.

`10^8 → 10^4` operations at the maximum constraint.

---

# 7. Optimal Approach

## Core Idea

Sweep left to right keeping a stack of survivors. A right-moving asteroid is never in danger
from anything already on the stack, so it is pushed immediately. A left-moving asteroid fights
the stack top for as long as that top is a right-mover: it pops smaller ones and keeps going,
it dies against a bigger one, and on a tie both it and the top die. When the fighting stops —
because the stack is empty, or the top is a left-mover, or the incoming asteroid was
destroyed — push the incoming asteroid if and only if it is still alive. At the end, the stack
*is* the answer, already in order.

## Why This Works

Each asteroid's fate is decided the moment it is read, using only asteroids to its left,
because the only thing that can ever destroy it later is a left-mover further right — and that
future left-mover will meet it as the stack top at the time, which is precisely the situation
the loop handles. Nothing is ever left "pending" in a way that requires revisiting: a
right-mover on the stack is either popped later by some incoming left-mover, or it survives to
the end; a left-mover on the stack is never touched again by anyone.

Because the survivor list always has the shape "left-movers then right-movers", the fight loop
terminating on `survivors[-1] < 0` is not an arbitrary stopping rule — it means the entire
at-risk block has been consumed and everything below is permanently safe.

## Invariant

**After processing the first `i` asteroids, `survivors` is exactly the final answer for the
prefix `asteroids[0..i-1]` considered in isolation, in left-to-right order, and it has the
form `[negatives…][positives…]` — every left-mover comes before every right-mover.**

Three consequences, each of which is used by the code:

1. **The positives form a contiguous block at the top of the stack.** So "keep popping while
   the top is positive" walks exactly the at-risk region and stops precisely at its boundary.
2. **The negatives below are final.** Once the fight loop sees `survivors[-1] < 0` it can stop
   without checking anything deeper — there is nothing deeper that is positive.
3. **The stack never needs reversing.** Pushes happen in input order and pops only remove;
   relative order of the remaining elements is never disturbed.

The shape is preserved by every operation: pushing a `+` appends to the positive block; a `+`
is never popped except from that block's right end; and a `-` is only ever pushed after the
fight loop has emptied the positive block (the loop exits with the stack empty or its top
negative), so the negative block stays contiguous at the bottom.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty list `survivors` used as a stack.
2. For each `asteroid` in the input, in order:
3. &nbsp;&nbsp;Set `alive = True` — a flag for "this asteroid has not been destroyed yet".
4. &nbsp;&nbsp;While **all four** of these hold: `alive`, `asteroid < 0`, `survivors` is
   non-empty, and `survivors[-1] > 0` — i.e. a live left-mover is facing a right-mover:
5. &nbsp;&nbsp;&nbsp;&nbsp;If `survivors[-1] < -asteroid`: the stacked asteroid is smaller, so
   `pop()` it and loop again — the incoming asteroid is still flying.
6. &nbsp;&nbsp;&nbsp;&nbsp;Else if `survivors[-1] == -asteroid`: equal sizes, so `pop()` the
   stacked one **and** set `alive = False`. Both are gone.
7. &nbsp;&nbsp;&nbsp;&nbsp;Else the stacked asteroid is bigger: set `alive = False` and pop
   nothing.
8. &nbsp;&nbsp;After the loop, if `alive`, `append(asteroid)` to `survivors`.
9. Return `survivors`.

Two things to state while writing it: `-asteroid` is the incoming asteroid's **size** (it is
negative, so negating gives the magnitude — using `abs()` is equally fine and arguably
clearer), and the `append` must sit **outside** the `while`, guarded by `alive`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        survivors = []          # asteroids that can never collide with each other

        for asteroid in asteroids:
            alive = True

            # Only a right-mover on top of the stack meeting a left-mover collides.
            while alive and asteroid < 0 and survivors and survivors[-1] > 0:
                if survivors[-1] < -asteroid:
                    survivors.pop()         # the stacked one is smaller: it explodes, keep going
                elif survivors[-1] == -asteroid:
                    survivors.pop()         # equal sizes: both explode
                    alive = False
                else:
                    alive = False           # the stacked one is bigger: the new one explodes

            if alive:
                survivors.append(asteroid)

        return survivors
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) amortized.** The `for` loop runs exactly `n` times. The inner `while` is *not* O(1) per
outer iteration — a single asteroid can pop many predecessors — so the bound must be argued by
amortization rather than by multiplying loop counts:

Each asteroid is `append`-ed to `survivors` at most once (only in step 8, only once per outer
iteration). Each `pop()` removes one asteroid from `survivors`, and a popped asteroid is gone
permanently — nothing is ever re-pushed. Therefore **the total number of `pop()` calls over the
whole run is at most the total number of pushes, which is at most `n`.** Summing: at most `n`
outer iterations of O(1) fixed work, at most `n` pushes, at most `n` pops, giving `O(n)` total
regardless of how unevenly the pops are distributed.

The worst single iteration is Θ(n) — `[1] * 9999 + [-1000]` makes the last asteroid pop 9999
elements — which is exactly why "O(1) per iteration × n iterations" would be the wrong
argument even though the conclusion is right.

`survivors[-1]`, `pop()` and `append()` are all O(1) on a Python list (amortized for `append`,
because the underlying array occasionally doubles).

## Space Complexity

**O(n)** for the stack in the worst case — `[-1, -2, …]` or `[1, 2, 3, …]` has no collisions
at all, so every asteroid survives and the stack holds all `n`. But the stack **is** the
returned answer, so the *auxiliary* space beyond the required output is **O(1)**: two scalars,
`asteroid` and `alive`. No copy of the input is made, and there is no recursion.

---

# 11. Why Is This Optimal?

**Time: optimal, with a defensible lower bound.** Any correct algorithm must read every
asteroid. If it skipped `asteroids[k]`, an adversary could replace that value with `-1000` or
`+1000` — changing whether a whole run of neighbours survives — without the algorithm
noticing. So Ω(n) reads are necessary and this is O(n). Up to constant factors it cannot be
beaten.

**Space: optimal.** The output alone can be Θ(n) (nothing collides in `[1, 2, 3, …]`), so
Ω(n) space for the answer is unavoidable, and we use O(1) beyond it. There is no version of
this that is meaningfully leaner.

The honest caveat is about constants, not asymptotics: the solution reads each asteroid once
and touches the stack at most twice per asteroid, so there is no second pass to eliminate.
Micro-optimising `-asteroid` into a precomputed `size` variable saves a negation and nothing
else.

---

# 12. Correctness Reasoning

**The collision rule is applied to the right pairs.** The `while` guard fires only when the
incoming asteroid is negative and the stack top is positive — a right-mover positioned to the
left of a left-mover. By the "same speed" argument this is the one and only configuration that
ever meets, so we never resolve a collision that does not happen. Conversely we never miss
one: if the incoming asteroid is negative and the top is positive, they *must* collide, and
the loop always processes that case.

**Each asteroid's fate is decided correctly.** Fix an incoming `asteroid < 0` and let the
right-moving survivors be `p_1, …, p_m` from bottom to top. The asteroid physically meets
`p_m` first, then `p_{m-1}`, and so on. The loop follows exactly that order. At each meeting
one of three things happens, matching the statement: the smaller explodes (pop and continue if
that was `p_j`; set `alive = False` and stop if it was the incoming one), or on equal sizes
both explode (pop **and** `alive = False`). The loop stops when the incoming asteroid is dead,
or when there is no right-mover left to meet — at which point the asteroid is safe forever
(everything below is a left-mover), so pushing it is correct.

**Left-movers on the stack are never wrongly left in danger.** By the invariant in section 7
the stack is `[negatives][positives]`. Anything that could still attack must come from the
right and be negative, and a negative never meets another negative. So once a negative is
pushed, no later input can affect it. This is why the algorithm never needs to look below the
positive block.

**The answer order is correct.** Elements enter the stack strictly in input order and are only
ever removed from the top; removal does not reorder the elements that remain. So the final
bottom-to-top order equals the original left-to-right order restricted to survivors — which is
what the problem asks for. No reversal is needed.

**Resolving collisions in stack order gives the same result as resolving them in any other
order.** This is worth spelling out, because the stack resolves collisions in a very different
sequence than the brute force does, and both must be right. At any moment, consider two
distinct collidable pairs `(i, i+1)` and `(j, j+1)`, both matching `+` then `-`. They cannot
overlap: sharing an index would force some asteroid to be both `+` and `-`. So all collidable
pairs at a given instant are pairwise disjoint, which means resolving one does not change
whether another is collidable or how it resolves — the two rewrites commute. Every rewrite
strictly shortens the sequence, so the process terminates. Locally confluent plus terminating
gives a **unique normal form** (Newman's lemma), so the final answer does not depend on the
order in which collisions are resolved. The verify script leans on this: it runs the stack
version, a leftmost-first fixpoint version, and a rightmost-first version over ~5,400
exhaustive small cases and ~1,600 random ones, and all three agree.

**It terminates.** The outer loop is a bounded `for`. The inner `while` pops on every
iteration that does not set `alive = False`, and the stack is finite, so it cannot spin.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Equal sizes annihilate both | `[8, -8]` → `[]` | Popping the stacked one but letting the incoming one live, or vice versa — the single most common bug here | The `==` branch does **both**: `pop()` *and* `alive = False` |
| Equal-size tie mid-cascade | `[9, 1, 2, 3, -3]` → `[9, 1, 2]` | Forgetting `alive = False` on the tie, so `-3` keeps eating and wrongly returns `[9]` | `alive = False` ends the `while` immediately; `1` and `2` are never reached |
| Moving apart | `[-2, 2]` → `[-2, 2]` | Comparing signs without checking *which* is on the left, so any `+`/`-` mix "collides" | The guard requires `survivors[-1] > 0` **and** `asteroid < 0`; here the top is negative, so the loop body never runs |
| Same direction | `[1, 2, 3]`, `[-1, -2, -3]` → unchanged | Comparing sizes of same-sign neighbours and destroying one | Positive input skips the loop entirely; a negative meeting a negative top fails the guard |
| Left-mover clears everything and survives | `[1, 2, 3, -4]` → `[-4]` | Stopping after one pop, or crashing on `survivors[-1]` when the stack empties mid-cascade | The loop keeps popping; `survivors` in the guard short-circuits before `survivors[-1]` is evaluated |
| Left-mover clears some, then dies | `[5, 1, 2, 3, -4]` → `[5]` | Pushing the incoming asteroid unconditionally after the loop | `append` is guarded by `if alive`, which the `else` branch cleared |
| Everything annihilates | `[4, -4, 5, -5]` → `[]` | Returning `None` or crashing on an empty result | An empty stack is a valid answer and is returned as `[]` |
| Maximum length, one huge cascade | `[1] * 9999 + [-1000]` → `[-1000]` | An O(n²) fixpoint solution timing out; or believing the inner `while` breaks the O(n) claim | Total pops ≤ total pushes ≤ n, so the run is O(n) amortized |

---

# 14. Dry Run the Optimal Solution

`asteroids = [3, 5, -6, 2, -1, 4]`

| i | asteroid | stack before | fight? | what happens | alive | stack after |
| - | -------: | ------------ | ------ | ------------ | ----- | ----------- |
| 0 | 3 | `[]` | no — moving right | push | yes | `[3]` |
| 1 | 5 | `[3]` | no — moving right | push | yes | `[3, 5]` |
| 2 | −6 | `[3, 5]` | yes, top `5 > 0` | `5 < 6` → pop the 5, keep flying | yes | `[3]` |
| 2 | −6 | `[3]` | yes, top `3 > 0` | `3 < 6` → pop the 3, keep flying | yes | `[]` |
| 2 | −6 | `[]` | no — stack empty | push | yes | `[-6]` |
| 3 | 2 | `[-6]` | no — moving right | push | yes | `[-6, 2]` |
| 4 | −1 | `[-6, 2]` | yes, top `2 > 0` | `2 > 1` → the incoming −1 explodes | **no** | `[-6, 2]` |
| 5 | 4 | `[-6, 2]` | no — moving right | push | yes | `[-6, 2, 4]` |

Result `[-6, 2, 4]`. Note row 4: the `-1` never reaches the `-6`, and note that the final
stack has the invariant shape — one negative, then two positives.

---

# 15. How I Would Explain This While Coding

> "Because everything moves at the same speed, the only thing that ever collides is a
> right-mover with a left-mover immediately after it. So I'll sweep left to right and keep a
> stack of survivors.
>
> If the asteroid I'm reading is positive, it's flying away from everything I've already seen
> — nothing on the stack can ever catch it, and it can't catch anything. Straight onto the
> stack.
>
> If it's negative, it flies left into whatever I've got. It meets the top of the stack first,
> because that's the nearest one. But it only fights the top if the top is positive: if the
> top is negative they're both going left at the same speed and never meet, so I'm done and I
> just push. That's why the negatives on the stack are permanently settled — nothing that
> comes later can ever reach them.
>
> The fight itself has three outcomes. If the stacked one is smaller, it pops and my asteroid
> keeps flying, so I loop and fight the next one. If the stacked one is bigger, my asteroid
> dies and I stop without pushing. If they're the same size, both die — so I pop *and* mark
> mine dead. That third case is the one that's easy to half-implement, and getting it wrong
> means my asteroid keeps eating things it should never have reached.
>
> At the end I push only if I'm still alive, and the stack is already the answer in order —
> I pushed in input order and only ever removed from the top, so no reversal.
>
> Time is O(n) amortized: every asteroid gets pushed at most once and popped at most once, so
> even though one asteroid might pop thousands, the total across the whole run is bounded by
> n. Space is O(n) for the stack, which is the output itself."

---

# 16. How I Should Code It in an Interview

1. `survivors = []` and say out loud what it means: *survivors so far, and nothing in it can
   collide with anything else in it.*
2. `for asteroid in asteroids:` then `alive = True`. Introduce the flag before the loop that
   uses it, and explain it as "has this asteroid been destroyed yet".
3. Write the `while` guard as four conditions in this exact order:
   `alive and asteroid < 0 and survivors and survivors[-1] > 0`. Order matters — `survivors`
   must be tested **before** `survivors[-1]`, or an emptied stack raises `IndexError`.
4. Three branches in the body: `<` pops and continues, `==` pops and kills, `else` kills only.
   Write the `==` branch second so the two `pop()` calls sit next to each other and you can see
   that the difference is the extra `alive = False`.
5. `if alive: survivors.append(asteroid)` — **outside** the while.
6. `return survivors`, and point out that no reversal is needed.

The order-of-operations traps that actually break submissions here:

> **On a tie, do both things.** `pop()` **and** `alive = False`. Doing only the pop lets the
> incoming asteroid continue into asteroids it should never have met; doing only the flag
> leaves a destroyed asteroid on the stack. `[9, 1, 2, 3, -3]` catches the first bug (you get
> `[9]` instead of `[9, 1, 2]`) and `[8, -8]` catches the second (you get `[8]` instead of
> `[]`).

> **Check `survivors` before `survivors[-1]`.** The whole point of the loop is that it can
> empty the stack; `[1, 2, 3, -4]` will raise `IndexError` on the third pop if the guard is
> ordered wrong. Python's `and` short-circuits, so the fix is purely about ordering.

> **Keep `append` outside the `while`.** Appending inside the loop pushes an asteroid that is
> still mid-fight; appending unconditionally after the loop resurrects a destroyed one.

> **Compare magnitudes, not signed values.** `survivors[-1] < -asteroid` compares two positive
> sizes. Writing `survivors[-1] < asteroid` compares a positive against a negative and is
> always false, which silently turns every collision into "the incoming one dies".

> **Use `while`, not `if`.** A single `if` handles one collision per asteroid and gets
> `[10, 2, -5]` wrong — the cascade is the whole point.

> **Do not sort, and do not use `abs()` on the stored values.** The sign *is* the direction;
> discarding it loses the problem.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
asteroids = [10, 2, -5]
Expected: [10]
The cascade. One left-mover must win two consecutive fights. Catches using `if` instead of
`while` (you would get [10, -5]).
```

```text
asteroids = [8, -8]
Expected: []
Equal-size mutual destruction. Catches keeping either asteroid on a tie — the single most
common bug in this problem.
```

```text
asteroids = [9, 1, 2, 3, -3]
Expected: [9, 1, 2]
The tie in the MIDDLE of a cascade. Catches popping on equality without also killing the
incoming asteroid: that bug lets -3 keep eating and returns [9].
```

```text
asteroids = [1, 2, 3, -4]
Expected: [-4]
The stack is emptied mid-cascade and the survivor is then pushed. Catches an IndexError from
testing survivors[-1] before testing that survivors is non-empty.
```

```text
asteroids = [-2, -1, 1, 2]
Expected: [-2, -1, 1, 2]
Nothing collides at all: left-movers already to the left, right-movers already to the right.
Catches any code that compares signs without checking which asteroid is on the left.
```

```text
asteroids = [1] * 9999 + [-1000]
Expected: [-1000]
Maximum constraints and the worst cascade. Catches an O(n^2) fixpoint solution timing out,
and confirms the amortized O(n) claim in practice.
```

---

# 18. Common Interview Mistakes

- **Half-implementing the tie.** Popping the stacked asteroid on `==` but letting the incoming
  one continue (or vice versa). This is the defining bug of the problem and it survives most
  casual testing because ties are rare in hand-picked examples and ubiquitous in the hidden
  ones.
- **Using `if` instead of `while`** for the fight, handling one collision per asteroid and
  missing the cascade.
- **Reading `survivors[-1]` before checking that the stack is non-empty**, producing
  `IndexError` on any input where a left-mover clears everything.
- **Appending unconditionally after the loop**, which resurrects destroyed asteroids.
- **Treating `-` before `+` as a collision.** `[-2, 2]` is stable; they are flying apart. The
  guard must pin down *which* side is which.
- **Comparing signed values instead of magnitudes**, e.g. `survivors[-1] < asteroid` where the
  right-hand side is negative.
- **Reversing the stack at the end** out of habit from other stack problems. Here the stack is
  already in the correct order, and reversing silently fails every non-symmetric test.
- **Claiming O(n) without justifying it**, or worse, claiming O(n²) because there is a loop
  inside a loop. The amortization argument — pushed once, popped once — is short and is
  exactly what the interviewer is listening for.
- **Simulating positions and time steps.** Some candidates start tracking coordinates. The
  equal-speed rule makes all of that unnecessary; if you find yourself writing a physics loop,
  you have missed the reduction.
- **Mutating the input list in place with `del`** and then claiming O(1) extra space. The
  deletions are O(n) each, so the time claim collapses even if the space claim holds.

---

# 19. Pattern Recognition

## Main Pattern

**Elimination stack** (a "pairwise annihilation" stack): sweep once, push each element, and
let each new element repeatedly cancel elements at the top until it is either consumed or
safe. A close relative of the monotonic stack — the difference is that here the incoming
element can itself be destroyed, and can destroy its opponent simultaneously.

## What clues should make me think of it?

- The rule is about **adjacent pairs**, and resolving one pair can **create a new adjacent
  pair**. That cascade is the signature: whatever you must reconsider after a removal is
  always the element immediately before the removal point, which is LIFO access.
- Elements are processed in a **fixed order** and each one's fate depends only on elements
  **already processed**, never on ones ahead.
- A subset of the processed elements is **permanently settled** (the left-movers here) and the
  rest form a contiguous **at-risk suffix**. That shape is what makes the stack's boundary
  test — "keep going while the top is positive" — both correct and cheap.
- The obvious solution is a **fixpoint loop that restarts after every change**, and the change
  is provably local.
- The output is the survivors **in input order**, which is precisely what a stack you never
  reverse gives you.

## When should I NOT use this pattern?

- When removals are **not at the end** — if an incoming element could destroy something in the
  middle of the survivor list, a stack cannot express it and you need a linked list or an
  interval structure.
- When an element's fate depends on elements **to its right** as well. Then a single
  left-to-right sweep is not enough; you need two passes (like *Trapping Rain Water*) or a
  different decomposition.
- When destroyed elements can **come back** or when the rule is not monotone in "shrinks the
  sequence" — the amortization argument (pushed once, popped once) fails and with it the O(n)
  bound.
- When you need the **history** of collisions, not just the survivors. The stack discards what
  it pops.

## Related pattern

**Valid Parentheses** (problem 32 in this list) is the same skeleton with a simpler fight
rule: a closing bracket always annihilates a matching top and always dies doing so — the
equal-size case, and only that case. *Remove All Adjacent Duplicates in String* and *Backspace
String Compare* are the same pattern again with different annihilation rules. The monotonic
stack family (*Daily Temperatures*, *Largest Rectangle in Histogram*, *Next Greater Element*)
shares the amortized "pushed once, popped once" analysis but pops elements because they became
*irrelevant*, not because they were destroyed — worth keeping the two ideas distinct in your
head, since the invariant you state to the interviewer is different.

---

# 20. Interview Follow-Ups

**"What if asteroids moved at different speeds?"**
The entire reduction dies. A fast `+` can catch a slow `+`, so "same direction never collides"
is false, and collisions no longer happen only between neighbours in the array. You would need
a real event simulation: compute the earliest collision time for every currently adjacent pair,
push those times into a min-heap, pop the earliest event, resolve it, and push the one or two
new adjacencies it creates. O(n log n) with a heap plus a doubly linked list for neighbours.

**"What if equal sizes meant the right-mover wins?"**
One branch changes: merge the `==` case into the `>` case (`survivors[-1] >= -asteroid` →
`alive = False`, no pop). Everything else is untouched. Good moment to point out that the
three-branch structure isolates the rule, which is why it is worth writing out rather than
compressing.

**"Return which asteroids destroyed which, not just the survivors."**
Push `(value, original_index)` pairs and record `(killer_index, victim_index)` on every pop and
every death. Same complexity; the output can be Θ(n) events.

**"Can you do it with O(1) extra space?"**
Yes, if you may overwrite the input: use the input array itself as the stack with a write
pointer `top`, since the stack is never longer than the prefix consumed. `asteroids[:top]` is
the answer at the end. That is genuinely O(1) auxiliary — but say plainly that it destroys the
caller's array, and that the version above is already O(1) beyond the required output.

**"Prove your O(n) bound."**
Every asteroid is appended at most once and popped at most once, and popped asteroids are never
re-pushed, so total pops ≤ total pushes ≤ n. The inner `while` is Θ(n) in the worst single
iteration but the sum over all iterations is O(n).

**"What if the array is a stream you cannot store?"**
You cannot do better in the worst case — `[1, 2, 3, …]` has no collisions, so the answer is the
entire stream and Ω(n) memory is forced. Say that rather than inventing a streaming trick.

---

# 21. Alternative Optimal Approach

**In-place stack using the input array.**

Instead of a separate list, keep a write index `top` into `asteroids` itself. The stack is
`asteroids[:top]`, `survivors[-1]` becomes `asteroids[top - 1]`, `pop()` becomes `top -= 1`,
and `append(x)` becomes `asteroids[top] = x; top += 1`. This is safe because the stack can
never be longer than the number of elements already read, so the write pointer never overtakes
the read pointer.

- Time: **O(n)** — identical, same amortized argument.
- Space: **O(1)** genuinely auxiliary, versus O(1)-beyond-output for the version above.
- Cost: it destroys the caller's array, and `asteroids[top - 1]` is noticeably harder to read
  and to narrate than `survivors[-1]`.

Worth knowing as the answer to the "can you do it in O(1) space" follow-up. Not worth writing
first: the index arithmetic gives you two more chances to make an off-by-one error in exchange
for space you were already effectively using for the output.

There is no fundamentally different *algorithm* here — no two-pointer or divide-and-conquer
formulation that competes. The stack is the shape of the problem.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Elimination stack — one left-to-right sweep, incoming left-movers fight the stack
top until resolved
**Brute Force:** Scan for a `+ -` adjacency, delete the loser(s), restart the scan; repeat to
a fixpoint
**Brute Time:** O(n²) — up to `n` rounds, each an O(n) scan plus an O(n) list deletion; ~10⁸
steps at `n = 10^4`
**Bottleneck:** Every round re-verifies `O(n)` pairs that provably did not change, to learn one
new local fact
**Key Insight:** Same speed ⇒ only `+` immediately before `-` ever collides ⇒ a **left-mover on
the survivor list is settled forever**, and only the **right-movers** are still at risk — and an
incoming left-mover meets the **most recently added** one first. Newest attacked first, removed
from the same end you add to ⇒ **stack**
**Optimal Algorithm:** Push positives immediately; for a negative, `while` the top is positive:
pop if smaller, pop **and** die if equal, die if bigger; push only `if alive`
**Optimal Time:** O(n) amortized — each asteroid pushed ≤ once, popped ≤ once
**Optimal Space:** O(n) for the stack, which **is** the output; O(1) auxiliary
**Invariant:** After each step the stack is the exact answer for the prefix, shaped
`[negatives][positives]` — negatives final, positives the at-risk block at the top
**Main Edge Case:** Equal sizes destroy **both** — `[8, -8] → []`, and `[9,1,2,3,-3] → [9,1,2]`
**Main Coding Trap:** On `==`, `pop()` **and** set `alive = False`; and test `survivors` before
`survivors[-1]`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by problem title, by LeetCode slug (`asteroid-collision`), by the
normalised filename `045_asteroid_collision`, and by the method name `asteroidCollision`
returned nothing to audit.

If an implementation appears here later, the four things to check it against are: (a) does the
equal-size branch both `pop()` **and** mark the incoming asteroid dead, (b) does the fight use
a `while` rather than an `if` so cascades like `[10, 2, -5]` resolve fully, (c) is the
emptiness of the stack tested before `survivors[-1]` is read, and (d) is the result returned
without reversing — a stack built by appending in input order is already in the right order
here, unlike most stack problems.

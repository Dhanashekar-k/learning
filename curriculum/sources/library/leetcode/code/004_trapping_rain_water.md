# Trapping Rain Water

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/trapping-rain-water
**Topics:** Array, Two Pointers, Dynamic Programming, Stack, Monotonic Stack
**Main Pattern:** Converging two pointers driven by prefix/suffix running maxima
**CSV Position:** 4
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

`height[i]` is the height of a solid bar of width 1 standing at position `i`, with all the bars
side by side. Rain falls, water settles in the dips between bars, and any water higher than the
surrounding terrain runs off the ends. Return the total number of unit squares of water that
remain.

Details that matter:

- **The answer is a total volume, not a shape.** Nothing has to be reconstructed, so we may
  decompose the total however is convenient — and choosing the right decomposition is the entire
  problem.
- **Water at the two ends always escapes.** Positions `0` and `n - 1` can never hold water,
  because one side is open.
- **Heights are non-negative and can be zero** (zero-height bars are floor, not gaps), and
  **`n` can be 1**, for which the answer is `0`. There is no empty-input case to defend against,
  but there is a one-element case.
- Constraints: `1 <= n <= 2 * 10^4`, `0 <= height[i] <= 10^5`.

What makes it Hard is that the obvious mental model — "find the basins, then fill each one" — is
awkward to implement: basins nest, share walls, and are not locally identifiable. The problem
becomes easy the moment you stop thinking about basins.

---

# 2. What Should I Say First in an Interview?

Restate the picture, then immediately propose the reframe, because that reframe is what is being
tested. Do not start hunting for basins out loud — say why you are *not* going to.

Something you could actually say:

> "So the bars form a jagged skyline and I want the total water sitting in the dips. My instinct
> is to find the basins and fill each one, but basins nest and share walls, so that's fiddly.
> Let me flip it: instead of asking 'how much water is in this basin', ask 'how deep is the
> water directly above column `i`'. Then the answer is a sum over columns and the columns are
> independent. Water above column `i` rises until it would spill over the lower of the two
> tallest bars on either side, so it's `min(tallest to the left, tallest to the right) - height[i]`,
> where I count column `i` itself in both maxima so that value can never go negative.
> Check it on `[4,2,0,3,2,5]` at index 2: tallest left is 4, tallest right is 5, min is 4,
> height is 0, so 4 units — and 4+2+1+2 across the interior gives 9, which matches. The
> straightforward implementation is two scans per column, O(n²). Let me start there."

---

# 3. Clarifying Questions

- Can heights be zero, and does a run of zeros count as floor rather than a hole? (Yes to both,
  but confirming it shows you thought about `[3,0,0,0,3]`.)
- Is `n` ever `0`? (The constraints say `1 <= n`, so no — worth confirming rather than adding
  dead defensive code.)
- Am I allowed to modify `height` in place, or must it be preserved?
- Do you want the total volume, or the per-column depths? (The total is what is asked; per-column
  is a natural follow-up and changes the space bound.)
- Is this the 1-D version or the 2-D grid version? (They are completely different algorithms —
  see section 20.)

**Which constraints decide the algorithm:** `n <= 2 * 10^4` makes O(n²) about `4 × 10^8` inner
steps — tens of seconds in Python, so it is a baseline to explain and then discard, not a
submission. Since every bar must be read, O(n) is the target. `height[i] <= 10^5` with
`n <= 2 * 10^4` caps the answer near `2 × 10^9`, which **overflows 32-bit signed** — irrelevant
in Python but the first thing to mention in C++/Java. And `height[i] >= 0` is what makes the
inclusive-maximum formula never produce a negative term.

---

# 4. What Should I Notice?

### "compute how much water it can trap" — a total, so pick a decomposition

The answer is a sum, and you get to choose what you sum over. Two decompositions exist and they
lead to two different algorithms:

- **Vertical slices (per column).** How much water sits directly above index `i`? These are
  independent of each other given two numbers, and this is the route to the two-pointer solution.
- **Horizontal slabs (per layer).** How much water sits in one flat layer bounded by two walls?
  This is the route to the monotonic stack (section 21).

Choosing the column decomposition first is the single highest-leverage decision in the problem,
because it turns a global geometry question into `n` independent local ones.

### The per-column formula, derived rather than recalled

Fix column `i`. Water above it keeps piling up until it would run off. It runs off to the left
once its surface exceeds the tallest bar anywhere to the left, and off to the right once it
exceeds the tallest bar anywhere to the right. So the surface settles at
`min(L(i), R(i))` where

```
L(i) = max(height[0 .. i])      R(i) = max(height[i .. n-1])
```

and the water above column `i` is `min(L(i), R(i)) - height[i]`.

**Note the inclusive ranges.** Both `L(i)` and `R(i)` include `height[i]` itself, so both are
`>= height[i]`, so the term is never negative and needs no clamping. If you define them
exclusively — strictly left of `i`, strictly right of `i` — the formula is still right for
interior columns but produces negative values at the ends and at any bar taller than both
neighbours' maxima, and you must wrap it in `max(0, ...)`. Inclusive ranges make that whole
class of bug disappear. (Concretely: with exclusive maxima and no clamp, `height = [1]` returns
`-1`.)

### `L` and `R` are prefix and suffix aggregates, combined with a `min`

`L` is a running maximum from the left, `R` a running maximum from the right. Any time a formula
needs "the aggregate of everything before me" and "the aggregate of everything after me", the
first fix is **two linear passes storing prefix and suffix arrays**.

The second clue is subtler and buys the O(1) space: the formula uses only `min(L, R)`, never `L`
and `R` separately. If you only need the *smaller* of two quantities, you often do not need to
finish computing the larger one — so you can commit to a column the moment you know which side
is smaller. That is what turns the DP into converging pointers, and it is the spine of section 6.

### `n <= 2 * 10^4` with `height[i] <= 10^5`

Rules out O(n²) and warns about 32-bit overflow in a typed language. Heights are large but the
*count* is small: nothing here suggests counting sort or bucketing.

---

# 5. Brute-Force Approach

## Intuition

Apply the per-column formula literally. For each index, scan left to find the tallest bar at or
before it, scan right to find the tallest bar at or after it, take the smaller of the two, and
subtract the bar's own height. Sum over all columns. Correct by construction — it is the formula
with no optimisation at all — and it needs no extra memory.

## Algorithm

1. `total = 0`.
2. For each `i` in `0 .. n - 1`: scan `j` from `0` to `i` tracking `left_max`; scan `j` from `i`
   to `n - 1` tracking `right_max`; add `min(left_max, right_max) - height[i]` to `total`.
3. Return `total`.

## Python Code

```python
from typing import List


class Solution:
    def trap(self, height: List[int]) -> int:
        n = len(height)
        total = 0

        for i in range(n):
            left_max = 0
            for j in range(i + 1):          # tallest bar at or to the left of i
                left_max = max(left_max, height[j])

            right_max = 0
            for j in range(i, n):           # tallest bar at or to the right of i
                right_max = max(right_max, height[j])

            total += min(left_max, right_max) - height[i]

        return total
```

## Time Complexity

The outer loop runs `n` times. For a fixed `i` the left scan costs `i + 1` steps and the right
scan costs `n - i` steps, so each iteration is exactly `n + 1` steps; summing over all `i` gives
`n(n + 1)` — **O(n²)**, with no best case to hide behind. Unlike problem 003's brute force, this
one does the same work on every input. At `n = 2 × 10^4` that is about `4 × 10^8` Python loop
iterations, i.e. tens of seconds.

## Space Complexity

**O(1)** auxiliary — two integers and two loop counters. This is already better than the
prefix/suffix solution in section 21, and it is why the two-pointer solution is worth chasing: we
want O(n) time *without* giving up this O(1) space.

## Why This Approach Is Too Slow / Not Ideal

The waste is a textbook case of recomputing a running aggregate. `left_max` for index `i` is
`max(height[0..i])`, and for index `i + 1` it is just `max(previous left_max, height[i+1])` —
**one comparison**. Instead we discard the previous answer and rescan the whole prefix from index
0, so the left scans re-read the same prefix `n` times, each re-read rediscovering a value one
comparison would have given us. The right scans do the identical thing to the suffix.

Concretely for `height = [4,2,0,3,2,5]`: computing `left_max` at `i = 5` re-reads all of
`4, 2, 0, 3, 2, 5` even though `i = 4` already established that the max of the first five entries
is 4.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two running aggregates, each recomputed from scratch `n` times. The left scan computes
`L(i) = max(height[0..i])` for each `i` independently at O(i) cost, when
`L(i) = max(L(i-1), height[i])` costs O(1); the right scan does the same for
`R(i) = max(R(i+1), height[i])`.

Nothing else in the brute force is wasteful — the per-column formula is already O(1) once you
have the two maxima. So the entire optimisation problem is "how do I get `L(i)` and `R(i)`
cheaply?"

## What information do I wish I had?

> **Wish 1:** "For every `i`, I wish I could read `L(i)` and `R(i)` in O(1) instead of scanning
> for them."

That has an immediate answer: **compute them once and store them.** One forward pass fills
`left_max[i] = max(left_max[i-1], height[i])`; one backward pass fills `right_max` symmetrically;
a third pass sums the formula. **O(n) time, O(n) space.** This is the dynamic-programming
solution, it is fully correct, and in many interviews it is an acceptable stopping point. Get
here first — it is a complete answer and the natural stepping stone.

But it costs two arrays where the brute force needed none, so:

> **Wish 2:** "The formula only ever uses `min(L(i), R(i))`. Can I decide a column's water
> without ever knowing *both* numbers exactly?"

## What data structure or technique provides that?

No data structure at all — two indices and two running maxima. Here is the observation that
makes it work.

Walk one pointer `left` inward from index `0` and another pointer `right` inward from `n - 1`.
Maintain

```
left_max  == max(height[0 .. left])          right_max == max(height[right .. n-1])
```

so `left_max = L(left)` and `right_max = R(right)` exactly. Now suppose **`left_max < right_max`**.
Since `left < right`, the range `height[left .. n-1]` contains all of `height[right .. n-1]`, so

```
R(left) >= right_max > left_max = L(left)
```

which means `min(L(left), R(left)) = L(left) = left_max`. **Column `left` is fully determined
right now**, using only the running left maximum — we never need to finish the right scan for it.
Add `left_max - height[left]`, advance `left`, repeat. If instead `left_max >= right_max`, the
mirror-image argument settles column `right` using `right_max`, and `right` moves inward.

The crucial thing to notice: we never compare `L` and `R` for the *same* index. We compare a
prefix maximum with a suffix maximum taken at two different positions, and the fact that the two
ranges overlap everything in between is what makes the inequality transfer.

## What complexity does that remove?

The brute force's inner scans vanish and so do the DP's two arrays. Each iteration does a
constant amount of work and moves exactly one pointer one step closer to the other; the pointers
start `n - 1` apart, so there are at most `n - 1` iterations.

```
brute force :  O(n²) time, O(1) space
DP arrays   :  O(n)  time, O(n) space     <- the intermediate answer, and a fine one
two pointers:  O(n)  time, O(1) space     <- both at once
```

The two-pointer version is the rare optimisation that does not trade space for time: it takes the
brute force's O(1) space *and* the DP's O(n) time.

---

# 7. Optimal Approach

## Core Idea

Converge two pointers from the ends. Keep a running maximum behind each pointer. On every step,
whichever running maximum is smaller is provably the true limit for its own column, so that
column's water can be finalised immediately and its pointer moved inward.

## Why This Works

Restating section 6's argument as the load-bearing lemma:

> **Lemma.** If `left < right`, `left_max = max(height[0..left])` and
> `right_max = max(height[right..n-1])`, then:
> - if `left_max < right_max`, the water above column `left` is exactly `left_max - height[left]`;
> - otherwise the water above column `right` is exactly `right_max - height[right]`.

*Proof of the first case.* `left < right` implies `[right, n-1] ⊆ [left, n-1]`, so
`R(left) >= right_max`. Combined with `right_max > left_max`, we get `R(left) > left_max = L(left)`,
hence `min(L(left), R(left)) = L(left) = left_max`, and the per-column formula gives
`left_max - height[left]`. *The second case is the mirror image*: `left < right` implies
`[0, left] ⊆ [0, right]`, so `L(right) >= left_max >= right_max = R(right)`, hence the min is
`right_max`. ∎

Because each iteration finalises exactly one column and then removes it from the range, and
because the lemma is re-established at the top of every iteration, every column strictly between
the original ends gets finalised exactly once.

## Invariant

**At the point just after the two `max` updates inside the loop:**

- `left_max == max(height[0 .. left])` and `right_max == max(height[right .. n-1])`;
- `total` is exactly the water above every column outside the closed range `[left, right]`,
  i.e. columns `0 .. left-1` and `right+1 .. n-1`;
- `left <= right`.

The first clause is what the lemma needs. The second is what makes `total` the answer at exit.
The third is what keeps the pointers from crossing.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0`, `right = n - 1`, `left_max = 0`, `right_max = 0`, `total = 0`.
2. While `left < right`:
   1. `left_max = max(left_max, height[left])` — now `left_max == max(height[0..left])`.
   2. `right_max = max(right_max, height[right])` — now `right_max == max(height[right..n-1])`.
   3. If `left_max < right_max`: add `left_max - height[left]` to `total` and do `left += 1`.
   4. Otherwise: add `right_max - height[right]` to `total` and do `right -= 1`.
3. Return `total`.

Both `max` updates happen **before** the comparison, every iteration — that is what makes the
two running maxima mean what the lemma assumes they mean. When the loop exits, `left == right`;
section 12 shows that column holds no water, so nothing is missed by stopping there.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def trap(self, height: List[int]) -> int:
        left, right = 0, len(height) - 1
        left_max = right_max = 0
        total = 0

        while left < right:
            left_max = max(left_max, height[left])
            right_max = max(right_max, height[right])

            # Whichever running maximum is smaller is the TRUE limit for its own side,
            # because the opposite side already holds a bar at least that tall.
            if left_max < right_max:
                total += left_max - height[left]
                left += 1
            else:
                total += right_max - height[right]
                right -= 1

        return total
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Every iteration executes exactly one of the two branches, and each branch moves exactly
one pointer one step toward the other. The gap `right - left` starts at `n - 1` and shrinks by 1
per iteration, so the body runs at most `n - 1` times. The body is two `max` calls, one
comparison, one addition and one increment — all O(1). Each index is visited by exactly one
pointer, so every element is read O(1) times. No amortization is needed: unlike a
monotonic-stack solution there is no inner loop to charge.

## Space Complexity

**O(1)** auxiliary — five integer variables, no recursion, nothing proportional to `n`. This is
the whole reason to prefer it over the prefix/suffix version, which is also O(n) time but
allocates two length-`n` arrays. The accumulator can reach roughly
`2 × 10^4 × 10^5 = 2 × 10^9`, past `INT_MAX`: Python ints are arbitrary precision, but in
C++/Java use `long long` / `long`.

---

# 11. Why Is This Optimal?

Yes, in both resources, with defensible lower bounds.

**Time is Ω(n).** Any correct algorithm must read every bar. If it skipped `height[k]`, an
adversary could raise that bar from `0` to `10^5`: for an interior `k` inside a basin, that
either removes the water above `k` or raises the surrounding water level, and for `k` at an end
it can turn an open side into a wall (`[0,0,5]` traps 0, `[9,0,5]` traps 5). Either way the
answer changes and the algorithm cannot have been right for both inputs. So Ω(n) reads are
necessary, and this algorithm is O(n).

**Space is Ω(1) and we use O(1).** There is nothing to improve.

So this is genuinely asymptotically optimal, not merely "the standard interview answer". The
alternatives in section 21 match the time bound but not the space bound, so the two-pointer
version strictly dominates them on resources — their value is conceptual, not asymptotic.

---

# 12. Correctness Reasoning

**The per-column formula is right.** Consider the final resting water surface above column `i`,
at height `s >= height[i]`. If `s > L(i)`, then some water at that level has an unobstructed path
to the left edge (every bar at or left of `i` is shorter than `s`) and would have drained; same
on the right if `s > R(i)`. So `s <= min(L(i), R(i))`. Conversely, water filling up to exactly
`min(L(i), R(i))` is contained: there is a bar of at least that height on each side. So
`s = min(L(i), R(i))` and the water above `i` is `min(L(i), R(i)) - height[i]`, which is `>= 0`
because both maxima include `height[i]`.

**The invariant holds, and every column is counted exactly once.** Initially `left = 0`,
`right = n - 1`, `total = 0`, and the set of columns outside `[0, n-1]` is empty — vacuously
correct. Steps 2.1 and 2.2 re-establish `left_max == max(height[0..left])` and
`right_max == max(height[right..n-1])`, since a running maximum extended by one element is
`max(old, new)`. Steps 2.3 and 2.4 then add exactly the water above the column being dropped from
the range — correct by the lemma in section 7 — before that column leaves `[left, right]`. Each
iteration removes exactly one index and adds exactly its water, and indices are never revisited
because both pointers move monotonically.

**The column where the pointers meet is dry, so stopping at `left == right` is safe.** Let `m` be
the meeting index and suppose the last iteration moved `right` down to `m` (the other case is the
mirror image). Then `left` was already sitting at `m` and had failed to advance on that
iteration, i.e. `left_max >= right_max` held. Two sub-cases:

- If `left` never moved at all, `m = 0` and `L(0) = height[0]`, so
  `min(L(m), R(m)) = height[m]` — no water.
- If `left` did advance into `m` at some earlier step, that step required
  `L(m-1) < right_max_then`. For `left` to now be stuck we need `L(m) >= right_max_now`, and
  `right_max` only grows, so `L(m) > L(m-1)`. Since `L(m) = max(L(m-1), height[m])`, that forces
  `L(m) = height[m]`.

Either way `L(m) = height[m]`, so `min(L(m), R(m)) <= height[m]`, and since the min is also
`>= height[m]`, the water above `m` is `0`. (Empirically confirmed too: over 4000 random arrays,
the meeting column always came out dry.)

**It terminates.** `right - left` strictly decreases every iteration and the loop stops at `0`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[7]` → `0` | Exclusive maxima with no clamp give `-1`; `right = n - 1` mishandled | `left == right == 0`, the `while` never runs, `total` stays `0` |
| `n = 2` | `[5, 9]` → `0` | Off-by-one letting the loop process a boundary column | One iteration finalises one boundary column, whose running max equals its own height → adds `0` |
| Monotonic input | `[1,2,3,4,5]` and `[5,4,3,2,1]` → `0` | Adding water under a slope | On the ascending case `left_max == height[left]` each step, so every term is `0` |
| All bars equal | `[3,3,3,3]` → `0` | Using `<=` vs `<` wrongly and double-counting a column | Ties take the `else` branch; `right_max == height[right]`, so the term is `0` and no column is visited twice |
| Flat basin floor | `[3,0,0,0,3]` → `9` | Treating each dip as a separate basin, or resetting a running max inside the basin | The running maxima never reset; each zero column contributes `3` |
| Tied walls | `[3,1,3]` → `2`, `[2,1,2,1,2]` → `2` | A strict `>` comparison somewhere dropping a basin bounded by equal walls | Only `min(L, R)` matters, and equal walls give the same min either way |
| Nested basins at different levels | `[4,2,0,3,2,5]` → `9` | Filling the inner basin to the inner wall and ignoring the taller outer wall | Columns are independent: index 3 (height 3) still gets `min(4,5) - 3 = 1` |
| Maximum constraints | `n = 2·10^4`, heights up to `10^5` → up to ~`2 × 10^9` | 32-bit overflow in C++/Java; an O(n²) solution timing out | Python ints are arbitrary precision, and the loop is a single linear pass |

---

# 14. Dry Run the Optimal Solution

`height = [4, 2, 0, 3, 2, 5]` (Example 2, expected `9`). Values shown are *after* the two `max`
updates.

| left | right | `left_max` | `right_max` | branch | added | `total` |
| ---: | ----: | ---------: | ----------: | ------ | ----: | ------: |
| 0 | 5 | 4 | 5 | `4 < 5` → left | `4 - 4 = 0` | 0 |
| 1 | 5 | 4 | 5 | `4 < 5` → left | `4 - 2 = 2` | 2 |
| 2 | 5 | 4 | 5 | `4 < 5` → left | `4 - 0 = 4` | 6 |
| 3 | 5 | 4 | 5 | `4 < 5` → left | `4 - 3 = 1` | 7 |
| 4 | 5 | 4 | 5 | `4 < 5` → left | `4 - 2 = 2` | 9 |
| 5 | 5 | — | — | loop exits | — | **9** |

Every column was settled from the left side, using only `left_max = 4` — the right wall's exact
height was never needed, just the knowledge that it is at least 5. The meeting column is index 5,
whose height (5) equals `R(5)`, so it is dry.

A short case that exercises the other branch — `height = [5, 0, 2]`, expected `2`:

| left | right | `left_max` | `right_max` | branch | added | `total` |
| ---: | ----: | ---------: | ----------: | ------ | ----: | ------: |
| 0 | 2 | 5 | 2 | `5 >= 2` → right | `2 - 2 = 0` | 0 |
| 0 | 1 | 5 | 2 | `5 >= 2` → right | `2 - 0 = 2` | 2 |
| 0 | 0 | — | — | loop exits | — | **2** |

Here the pointers meet at index 0, whose height (5) equals `L(0)` — dry again.

---

# 15. How I Would Explain This While Coding

> "The reframe first: I sum water per column instead of per basin, because columns are
> independent. Water above column `i` is `min(tallest at-or-left, tallest at-or-right) - height[i]`,
> and I use *inclusive* maxima so that value is never negative and I never need a clamp.
>
> Brute force applies that literally with two scans per column: O(n²), and the waste is that both
> scans are running maxima being recomputed from scratch. The immediate fix is two prefix/suffix
> arrays — O(n) time but O(n) space, and that's a fine answer.
>
> To get the space back, notice the formula only uses the `min` of the two maxima. So I sweep two
> pointers inward carrying a running max behind each. If the left running max is the smaller one,
> then the true right max for that column is at least the right running max, which is bigger — so
> the min is the left running max, and I can finalise that column right now without ever
> finishing the right scan. Otherwise the mirror argument settles the right column. Either way
> one pointer moves inward.
>
> I update both maxima at the top of every iteration so the comparison is between two honest
> prefix and suffix maxima. Loop while `left < right`; when they meet, that column is the tallest
> thing on at least one side, so it's dry and I lose nothing by stopping. O(n) time, O(1) space,
> and in a typed language the accumulator needs 64 bits — 2·10⁴ columns times 10⁵ depth is about
> 2·10⁹."

---

# 16. How I Should Code It in an Interview

1. **State the per-column formula out loud and say "inclusive maxima" while you write it.** That
   one word removes the `max(0, ...)` clamp and the whole negative-value class of bugs.
2. **Write the prefix/suffix version first if you are unsure.** It is short, obviously correct,
   and gives you a working O(n) answer to fall back on; then say "now let me get the space down"
   and refactor. A correct O(n)/O(n) beats a fumbled O(n)/O(1).
3. **Initialize `left_max = right_max = 0`.** Heights are non-negative, so `0` is a safe identity
   for a running maximum. Do not seed with `height[0]`/`height[n-1]` unless you also adjust the
   loop bounds — mixing the two is where off-by-ones come from.
4. **Name the branch condition in words as you type it**: "if the left running max is the smaller
   one, the left column is decided". If you cannot say that sentence you have memorised the code
   rather than understood it, and one follow-up question will reveal it.

Order-of-operations traps that actually bite here:

> **Update both running maxima *before* the comparison, on every iteration.** The lemma assumes
> `left_max == max(height[0..left])` and `right_max == max(height[right..n-1])`. If you compare
> stale values, or update only the side you are about to move, the inequality you rely on no
> longer holds.

> **Add the water for the column you are about to leave, then move the pointer.** Adding
> `left_max - height[left]` after `left += 1` charges the wrong column and silently changes the
> answer on almost every input.

> **Do not subtract `height[left]` from `right_max` (or vice versa).** The whole point is that
> each side finalises *its own* column with *its own* running max. Crossing them is a
> copy-paste-shaped bug that still produces plausible-looking totals.

> **`while left < right` — and `<=` is also correct here**, because at `left == right` the taken
> branch adds `min(L(m), R(m)) - height[m]`, which section 12 shows is `0`. Knowing that saves you
> from second-guessing the boundary mid-interview. Prefer `<`: it makes "the meeting column is
> dry" an explicit claim you can defend rather than an accident you rely on.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
height = [0,1,0,2,1,0,1,3,2,1,2,1]
Expected: 6
The official example with several basins at different depths sharing walls. Catches any
"fill each basin to its nearest wall" logic, which under-counts here.
```

```text
height = [4,2,0,3,2,5]
Expected: 9
Nested basins where the outer walls (4 and 5) are taller than the inner bar (3). Catches code
that bounds each column by the *nearest* taller bar instead of the tallest one: that version
returns 5.
```

```text
height = [7]
Expected: 0
Minimum input. Catches exclusive maxima with no clamp (returns -1) and any indexing that
assumes at least two bars.
```

```text
height = [3,0,0,0,3]
Expected: 9
A flat basin floor between equal walls. Catches a running max that gets reset inside the basin,
and confirms ties between the two walls are handled.
```

```text
height = [100000] + [0]*19998 + [100000]
Expected: 1999800000
Maximum constraints in one shot. Catches 32-bit overflow in a typed language, and catches an
O(n²) solution by simply not finishing.
```

---

# 18. Common Interview Mistakes

- **Hunting for basins.** Trying to identify each pool and fill it is the natural first instinct
  and it is a trap: pools nest and share walls, and the code becomes a case analysis. Say out
  loud that you are decomposing by column instead, and why.
- **Using exclusive neighbour maxima without clamping.** `min(max(height[:i]), max(height[i+1:])) - height[i]`
  goes negative at the ends and at any peak, and the bug hides as a *too-small* total rather than
  a crash. `height = [1]` returns `-1`.
- **Filling to the nearest taller bar instead of the tallest.** On `[4,2,0,3,2,5]`, column 2
  (height 0) is bounded by 4 on the left and 5 on the right, not by its immediate neighbour 2 —
  the local dip is irrelevant. That variant returns 5 instead of 9, and 5 instead of 6 on
  Example 1.
- **Comparing `height[left]` and `height[right]` while believing you are comparing the running
  maxima.** That variant happens to be correct (the two formulations are equivalent), but only if
  you *also* place the `max` updates inside the taken branch. Mixing the two styles — comparing
  raw heights while updating both maxima up front — is where people go wrong.
- **Moving the pointer before adding the water**, which charges each column's water to its
  neighbour.
- **Claiming O(1) space for the prefix/suffix version.** It allocates two arrays of length `n`.
  If you want O(1), you must go to two pointers, and you should say which one you wrote.
- **Forgetting 64-bit accumulation** in C++/Java. `2 × 10^4 × 10^5 = 2 × 10^9 > 2^31 - 1`.
- **Presenting the monotonic-stack solution as "the" answer without mentioning its space.** It is
  O(n) space in the worst case (a strictly decreasing array pushes every index), which is worse
  than two pointers on the only axis where they differ.

---

# 19. Pattern Recognition

## Main Pattern

**Converging two pointers driven by prefix and suffix running maxima.** The generic shape: a
per-element answer depends on an aggregate of everything to its left and an aggregate of
everything to its right, and the two are combined with `min` (or `max`) so that only the extreme
one matters.

## What clues should make me think of it?

- The per-element formula reads "something about the prefix" **and** "something about the
  suffix". That alone says *prefix/suffix arrays* — a solid O(n)/O(n) answer.
- Those two quantities are combined with a `min` or a `max`, so you only ever need the smaller
  (or larger) one. That is the extra clue that upgrades it to O(1) space.
- The aggregate is **monotone under extension** (a running max never decreases), which lets a
  pointer commit to a value and never revise it.
- The interviewer asks for O(1) space after you produce the O(n)-space answer.

## When should I NOT use this pattern?

- **When the aggregate is not monotone under extension.** A running *sum* with negative numbers,
  or a distinct-count that can drop, breaks the "commit and never revise" step.
- **When you need both aggregates in full**, e.g. "for each `i`, output `L(i) * R(i)`". A `min`
  lets you skip one side; a product does not. Prefix/suffix arrays there — Product of Array
  Except Self is exactly that problem.
- **When the structure is 2-D.** Trapping Rain Water II has no left/right decomposition: water
  escapes in four directions, and the answer is a Dijkstra-style sweep from the border.

## Related pattern

**Monotonic stack** solves this same problem by the other decomposition — horizontal slabs
instead of vertical columns — and is the direct sibling of *Largest Rectangle in Histogram*.
**Container With Most Water** reuses the converging-pointer skeleton with a different
justification (move the shorter wall, because keeping it can never help). These three share a
skeleton but differ in the *exchange argument* licensing each pointer move; that is the real
takeaway.

---

# 20. Interview Follow-Ups

**"Return the water above each column, not the total."**
The output is itself O(n), so the two-pointer version's space advantage evaporates. Use the
prefix/suffix version and emit `min(left_max[i], right_max[i]) - height[i]`.

**"What if it's a 2-D grid (Trapping Rain Water II)?"**
Completely different. Water escapes in four directions, so there is no prefix/suffix
decomposition. Push the whole border into a min-heap, repeatedly pop the lowest boundary cell,
and for each unvisited neighbour add `max(0, boundary_height - neighbour_height)` and push it with
height `max(boundary_height, neighbour_height)`. O(mn log(mn)).

**"What if the bars had different widths `w[i]`?"**
The formula is unchanged per bar; only the volume scales: `w[i] * (min(L(i), R(i)) - height[i])`.
The two-pointer argument does not depend on widths at all, since it only compares heights.

**"Can you do it in one pass with O(1) space?"**
That is what the two-pointer solution already is — one pass, both pointers together covering each
index exactly once. Worth saying explicitly, because interviewers often ask it expecting you to
still be on the prefix/suffix version.

**"How would you test this?"**
Differential-test the O(1)-space version against the brute force on every array of length ≤ 7 over
heights `{0,1,2}` — that is 3 279 arrays and it covers ties, plateaus, monotone runs and nested
basins exhaustively. Then a few thousand random arrays for depth. This is exactly how the
solutions in this file were checked.

---

# 21. Alternative Optimal Approach

Two genuinely different approaches are worth knowing here — one is the stepping stone, the other
is a different way of *seeing* the problem.

## (a) Prefix and suffix maximum arrays — the DP formulation

```python
from typing import List


class PrefixSuffixSolution:
    def trap(self, height: List[int]) -> int:
        n = len(height)

        left_max = [0] * n
        left_max[0] = height[0]
        for i in range(1, n):
            left_max[i] = max(left_max[i - 1], height[i])

        right_max = [0] * n
        right_max[n - 1] = height[n - 1]
        for i in range(n - 2, -1, -1):
            right_max[i] = max(right_max[i + 1], height[i])

        return sum(min(left_max[i], right_max[i]) - height[i] for i in range(n))
```

**O(n) time, O(n) space.** Three linear passes, one comparison per element each. Write this if
you are short on time or unsure of the two-pointer argument — it is a direct transcription of the
per-column formula with memoised aggregates, so it is very hard to get wrong. Its only weakness
is the two arrays.

## (b) Monotonic stack — the horizontal-slab view

Instead of "how deep is the water above column `i`", ask "when a new bar arrives, which flat slab
of water does it seal off?". Keep a stack of indices whose heights strictly decrease. When a bar
taller than the stack top arrives, the bar just below the top is the left wall, the new bar is
the right wall, and the popped bar is the floor of one slab.

```python
from typing import List


class MonotonicStackSolution:
    def trap(self, height: List[int]) -> int:
        stack = []   # indices, heights strictly decreasing from bottom to top
        total = 0

        for i, h in enumerate(height):
            while stack and height[stack[-1]] < h:
                bottom = stack.pop()
                if not stack:
                    break            # no left wall: this dip spills out to the left
                left = stack[-1]
                width = i - left - 1
                depth = min(height[left], h) - height[bottom]
                total += width * depth
            stack.append(i)

        return total
```

**O(n) time amortized** — each index is pushed once and popped at most once, so the inner `while`
runs at most `n` times in total across the whole loop. **O(n) space** worst case: a strictly
decreasing array such as `[5,4,3,2,1]` pushes every index and pops nothing.

Two notes on the details. Using `<=` instead of `<` in the `while` is *also* correct: popping an
equal-height bar produces `depth = min(...) - height[bottom] = 0`, so it adds nothing — it just
does redundant work. And the `if not stack: break` guard is what handles a dip with no left wall.

**Which to prefer.** Two pointers, on resources: it matches the O(n) time of both and is the only
one with O(1) space. Learn the stack version anyway — it is the same machinery as *Largest
Rectangle in Histogram*, *Next Greater Element* and *Daily Temperatures*, and interviewers who
tagged this problem "Monotonic Stack" may want to see it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Converging two pointers with prefix/suffix running maxima
**Brute Force:** Per column, scan both directions for the tallest bar; add
`min(L, R) - height[i]`
**Brute Time:** O(n²) — exactly `n(n+1)` inner steps on every input, no best case
**Bottleneck:** `L` and `R` are running maxima recomputed from scratch `n` times, when each is
one comparison away from its neighbour's value
**Key Insight:** The formula only uses `min(L, R)`. Sweeping inward, if `left_max < right_max`
then `R(left) >= right_max > left_max`, so the min for column `left` *is* `left_max` — finalise
it without ever finishing the right scan
**Optimal Algorithm:** `left`/`right` converge; update both running maxima each step; the smaller
max settles its own column and its pointer advances
**Optimal Time:** O(n) — the gap shrinks by 1 per iteration
**Optimal Space:** O(1) — the only O(n)-time solution here that keeps the brute force's space
**Invariant:** `left_max == max(height[0..left])`, `right_max == max(height[right..n-1])`, and
`total` covers exactly the columns outside `[left, right]`
**Main Edge Case:** `n = 1` (`[7]` → `0`) and `[3,0,0,0,3]` → `9`; use *inclusive* maxima so no
term is ever negative
**Main Coding Trap:** Update both maxima before comparing, and add the column's water *before*
moving its pointer

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title, by LeetCode slug (`trapping-rain-water`), by
problem number (42) and by normalised filename found no implementation to audit.

If one appears later, check it on four points: (a) does it use inclusive prefix/suffix maxima (or
clamp at zero), i.e. does it return `0` rather than `-1` on `[7]`; (b) does it bound each column
by the *tallest* wall on each side rather than the nearest, i.e. does it return `9` rather than
`7` on `[4,2,0,3,2,5]`; (c) if it claims O(1) space, is it really the two-pointer version rather
than the prefix/suffix one; and (d) in a typed language, is the accumulator 64-bit, since the
answer can reach about `2 × 10^9`.

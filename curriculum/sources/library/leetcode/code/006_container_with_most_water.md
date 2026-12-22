# Container With Most Water

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/container-with-most-water
**Topics:** Array, Two Pointers, Greedy
**Main Pattern:** Converging two pointers with a greedy dominance-based discard
**CSV Position:** 6
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

The array `height` is not a landscape to be filled — it is a list of `n` vertical walls, wall
`i` standing at x-coordinate `i` with height `height[i]`. Pick exactly **two** of them. Those
two walls plus the x-axis form an open-topped box. Report the largest amount of water any such
box can hold.

The whole problem is one formula. For walls at indices `i < j`:

```
area(i, j) = (j - i) * min(height[i], height[j])
```

- The **width** is `j - i`, the horizontal distance between the two walls. It is *not*
  `j - i + 1`; we are measuring a gap, not counting lines.
- The **height** is `min(height[i], height[j])`, because water poured above the shorter wall
  spills over it. The taller wall's excess is wasted.
- **Everything between `i` and `j` is ignored.** Walls in the middle do not block, do not
  displace, do not spill. This is the single most important reading of the statement, and it is
  what separates this problem from *Trapping Rain Water*, which is about a completely different
  physical model.
- **"You may not slant the container"** rules out the interpretation where a taller far wall
  could somehow raise the water level. The min is a hard cap.

Constraints: `2 <= n <= 10^5` and `0 <= height[i] <= 10^4`. Heights may be zero, and zeros are
legal walls — a container with a zero wall simply holds nothing.

What makes it hard is that the objective is a **product of two competing factors**. Widen the
box and you may be forced onto a shorter wall; pick two tall walls and they may be adjacent, so
the width collapses. There is no monotone direction to walk in, which is why the brute force
feels unavoidable at first, and why the escape needs an argument rather than a trick.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Write the area formula down explicitly before saying anything else. Half the mistakes in
   this problem are formula mistakes, not algorithm mistakes.
2. Say out loud that the bars in between are irrelevant — it proves you have read the picture
   correctly, and it pre-empts the *Trapping Rain Water* confusion.
3. Note the two competing factors: width is maximised at the extremes, height is not.
4. Do a four-element example by hand.
5. Name the all-pairs baseline and its cost, and only then look for structure.

Something you could actually say:

> "Let me pin down the objective: for two indices `i < j` the water held is `(j - i)` times the
> minimum of the two heights, because water spills over the shorter wall. Nothing between them
> matters — this isn't the rainwater-trapping problem. Take `[1, 5, 5, 1]`: the outer pair gives
> width 3 but height 1, so 3; the inner pair gives width 1 but height 5, so 5. So the widest box
> is not automatically the best, and neither is the tallest pair. The obvious solution is to try
> every pair, which is about `n²/2` evaluations — at `n = 10^5` that's 5×10⁹, far too slow. Let
> me write that anyway, then look for pairs I can prove are never worth checking."

---

# 3. Clarifying Questions

- Can `height[i]` be zero? (Yes — and a zero wall makes any container using it hold nothing.)
- Are the walls always at consecutive integer x-coordinates `0, 1, 2, ...`, or could there be
  an explicit x array? (Here they are consecutive, which is why width is just an index
  difference.)
- Do I need to return the pair of indices, or only the amount of water?
- Are there always at least two walls? (Yes, `n >= 2`, so an answer always exists.)
- Could the same wall be used twice? (No — `i < j`, two distinct walls.)
- Should I confirm the walls in between are ignored? (Worth asking explicitly; the answer is
  yes, and getting this wrong changes the entire problem.)

**Which constraints actually decide the algorithm:** `n` up to `10^5` puts all-pairs at about
5×10⁹ evaluations, which is hopeless in any language and absurd in Python — so the target is
O(n log n) at worst and realistically O(n). Heights bounded by `10^4` and width bounded by
`10^5 - 1` cap the answer at `99999 × 10000 = 999,990,000`, which fits in a signed 32-bit
integer with room to spare; that is worth stating in a C++/Java interview and is a non-issue in
Python. Heights being allowed to be **zero** matters more than it looks: it forces the
dominance argument in section 12 to use `<=` rather than `<`, and it means a "strictly
improving" version of the algorithm would be wrong.

---

# 4. What Should I Notice?

### The objective is a product of two factors that pull in opposite directions

`area = width × limiting_height`. Width is maximised exactly once, by the pair `(0, n-1)`, and
strictly decreases as either endpoint moves inward. Limiting height has no such structure — it
can go up or down as you move. Whenever an objective factorises like this and **one factor is
monotone in a simple sweep direction**, the move is to start at the extreme of the monotone
factor and give it up only in exchange for the other factor. That is precisely why both pointers
start at the ends rather than anywhere else.

### `min(height[i], height[j])` means the shorter wall alone caps the container

The taller wall contributes nothing beyond `min`. So for the pair `(i, j)`, one of the two walls
is doing all the limiting and the other has slack. That asymmetry is the crack in the problem:
the limiting wall is the one whose future is decided, because *any* container using it is capped
by its height forever, no matter what partner it finds.

### Two walls, not a range

The answer is determined by two indices. That rules out the whole family of prefix-sum, sliding
window and monotonic-stack techniques you would reach for if the answer were a subarray. A
problem whose answer is "a best pair of endpoints" and whose brute force is a double loop over
`(i, j)` is a two-pointer candidate — the question is only whether you can justify the moves.

### Nothing is sorted, and sorting would destroy the problem

Width is defined by *positions*. Reordering the array changes every width. So this is not a
"sort then two pointers" problem like *Two Sum II* or *3Sum*; the two-pointer move rule has to be
justified by a dominance argument on the array as given, not by sortedness.

### `n` up to 10⁵, answer is a single number

The output is O(1) sized, so there is no output-size excuse for a quadratic algorithm. The
constraints are asking for a single linear sweep.

---

# 5. Brute-Force Approach

## Intuition

The answer is one pair of indices. Enumerate every pair, evaluate the formula, keep the largest.
There is nothing subtle: `i` from `0`, `j` from `i + 1` so each unordered pair is visited exactly
once and no wall is paired with itself.

## Algorithm

1. Set `best = 0`. Zero is a safe floor because every area is non-negative (heights are ≥ 0).
2. For `i` from `0` to `n - 1`:
3. &nbsp;&nbsp;For `j` from `i + 1` to `n - 1`:
4. &nbsp;&nbsp;&nbsp;&nbsp;Compute `water = (j - i) * min(height[i], height[j])`.
5. &nbsp;&nbsp;&nbsp;&nbsp;If `water > best`, set `best = water`.
6. Return `best`.

## Python Code

```python
from typing import List


class Solution:
    def maxArea(self, height: List[int]) -> int:
        n = len(height)
        best = 0
        for i in range(n):
            for j in range(i + 1, n):
                water = (j - i) * min(height[i], height[j])
                if water > best:
                    best = water
        return best
```

## Time Complexity

The outer loop runs `n` times; for a fixed `i` the inner loop runs `n - 1 - i` times. Summing
gives `(n-1) + (n-2) + ... + 1 + 0 = n(n-1)/2` pair evaluations, so the work grows like `n²/2`
— **O(n²)**. Each evaluation is a subtraction, a `min`, a multiplication and a comparison, all
O(1), so no hidden factor is lurking inside.

At `n = 10^5` that is just under **5×10⁹** iterations of a Python loop. Even at an optimistic
10⁷ iterations per second that is over eight minutes. It is not a constant-factor problem; the
exponent has to change.

## Space Complexity

**O(1)** auxiliary. Two loop counters, one running maximum, one temporary. Nothing allocated
scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is that the algorithm evaluates enormous families of pairs it could have
ruled out for free. Fix a left wall `i` of height 3, and suppose the rightmost wall is height 9.
The pair `(i, n-1)` gives `(n-1-i) × 3`. Every other pair `(i, j)` with `j < n-1` is **narrower**
and its limiting height is **at most 3**, so it is worth at most `(j-i) × 3 < (n-1-i) × 3`. The
brute force nevertheless evaluates all `n-2-i` of them, one at a time, each producing a number it
has already been beaten by.

So the wasted work is not a repeated computation (as in a hashing problem) — it is
**enumeration of provably dominated candidates**. Each evaluation tells us something about a
whole family of pairs, and the brute force throws that information away immediately.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Strictly speaking nothing is *recomputed* — every pair is evaluated once. What is being wasted
is **inference**. The brute force treats the `n(n-1)/2` pairs as unrelated, when in fact
evaluating a single pair immediately certifies that a large family of other pairs is no better.
The double loop re-discovers, index by index, a fact that one comparison already established.

Concretely: after evaluating `(i, j)` we know `min(height[i], height[j])`. Any pair that keeps
the shorter of those two walls and moves the other one *inward* is narrower and no taller. That
is a whole set of pairs eliminated by one evaluation, and the brute force eliminates none.

## What information do I wish I had?

> "When I evaluate one pair, I want to be able to point at one of its two endpoints and say:
> *this wall can never appear in a better pair than the one I just evaluated, so I can delete
> it from the problem entirely.*"

If such a rule exists, the algorithm writes itself: evaluate one pair, delete one wall, repeat.
`n` walls means at most `n - 1` evaluations, i.e. linear time.

So the question becomes: **given a pair, which endpoint is safe to delete?** Two candidates, and
only one of them survives scrutiny.

- *Delete the taller wall?* Wrong, and badly so. The taller wall has slack — it is not the
  binding constraint, and it might be the perfect partner for some much shorter wall further in.
  On Example 1, `[1,8,6,2,5,4,8,3,7]`, always advancing the pointer at the taller wall returns
  **8** instead of 49, because `height[0] = 1` never gets discarded and every subsequent pair is
  capped at height 1.
- *Delete the shorter wall?* This is the right one, and here is the reason. Say the current pair
  is `(l, r)` with `height[l] <= height[r]`. Take any other pair that still uses `l` — it must be
  `(l, j)` for some `j` strictly between `l` and `r`, since everything outside `[l, r]` is
  already gone. Compare it to `(l, r)`:
  - width: `j - l < r - l`, strictly smaller because `j < r`;
  - limiting height: `min(height[l], height[j]) <= height[l] = min(height[l], height[r])`,
    because `height[l]` is already the smaller of the current pair.

  Both factors are `<=`, so `area(l, j) <= area(l, r)`. Wall `l` cannot do better than it just
  did. Delete it.

The asymmetry is worth sitting with, because it is the entire problem: **the shorter wall's
ceiling is already known and already achieved at maximum width; the taller wall's is not.**
Keeping the shorter wall can only ever buy you narrower boxes of the same or lower height.

## What data structure or technique provides that?

No data structure at all — just **two indices converging from the ends**, `left` starting at 0
and `right` at `n - 1`, plus a running maximum.

The pointers must start at the extremes precisely because the dominance argument compares
`(l, j)` against `(l, r)` where `r` is the *widest remaining* partner for `l`. If the pointers
started anywhere inside, `(l, r)` would not be the widest pair using `l`, the strict inequality
`j - l < r - l` would fail for the pairs outside the window, and the deletion would be unsound.

The window `[left, right]` is therefore not an arbitrary bookkeeping device: it is exactly "the
set of walls not yet proven useless", and the invariant in section 7 says so.

## What complexity does that remove?

Each iteration performs one O(1) evaluation and then decreases `right - left` by exactly one.
Starting at `n - 1` and ending at `0`, that is exactly `n - 1` iterations. So the number of pair
evaluations drops from `n(n-1)/2` to `n - 1` — **O(n²) → O(n)** — while auxiliary space stays
**O(1)**, because nothing is stored beyond two indices and a maximum. Unlike most brute-force
rescues, this one costs no extra memory at all.

---

# 7. Optimal Approach

## Core Idea

Start with the widest possible container, `(0, n-1)`. Record its area. Then throw away the wall
that is limiting it — the shorter one — because section 6 proved no better container uses that
wall. Repeat on the shrunken window until the two pointers meet.

## Why This Works

Every wall gets exactly one chance to be in a container at its maximum possible remaining width,
and it is discarded only at the moment we can prove that chance was its best. Since the answer's
two walls are never both discarded before being paired together, the answer is evaluated.
Section 12 turns that sentence into a proof.

## Invariant

Let `M(l, r)` denote the maximum area over all pairs `(i, j)` with `l <= i < j <= r`, and `-∞`
when `r <= l` (no pairs left).

**At the top of every loop iteration, `max(best, M(left, right))` equals the global optimum, and
`best` equals the maximum area over the pairs evaluated so far.**

In words: the answer is either something we have already recorded, or it lies entirely inside
the surviving window. Nothing has been silently thrown away.

Two consequences to state out loud:

- When the loop ends, `left == right`, so `M(left, right) = -∞` and `best` *is* the global
  optimum.
- Because `right - left` strictly decreases every iteration, the loop terminates after exactly
  `n - 1` iterations — there is no risk of spinning, provided ties advance exactly one pointer.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0`, `right = n - 1`, `best = 0`.
2. While `left < right`:
3. &nbsp;&nbsp;Compute `width = right - left` — the gap, **not** `right - left + 1`.
4. &nbsp;&nbsp;Compute `limiting = min(height[left], height[right])`.
5. &nbsp;&nbsp;Update `best = max(best, width * limiting)`. **This happens before any pointer
   moves**; the dominance argument is only valid once the current pair has been banked.
6. &nbsp;&nbsp;If `height[left] < height[right]`, do `left += 1`; otherwise do `right -= 1`.
   The `otherwise` branch deliberately covers the tie `height[left] == height[right]`, so exactly
   one pointer always moves and the loop always makes progress.
7. Return `best`.

On a tie it does not matter which side you advance: with `height[left] == height[right]` the
dominance argument applies to both walls simultaneously, so either choice is sound. (You may
even advance both — see section 16.)

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maxArea(self, height: List[int]) -> int:
        left, right = 0, len(height) - 1
        best = 0

        while left < right:
            width = right - left
            limiting = min(height[left], height[right])
            best = max(best, width * limiting)

            # Move the pointer at the shorter line: any other pair that keeps
            # that line is strictly narrower and no taller, so it cannot win.
            if height[left] < height[right]:
                left += 1
            else:
                right -= 1

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Define the potential `right - left`. It starts at `n - 1`, and every iteration
executes exactly one of `left += 1` or `right -= 1`, so it decreases by exactly 1 per iteration.
The loop condition `left < right` fails when the potential reaches 0. Therefore the loop body
runs **exactly `n - 1` times** — not "at most", exactly — and neither pointer ever moves
backwards. Each body is a subtraction, a `min`, a multiplication, a `max` and one comparison, all
constant time on Python ints of this magnitude. Total: Θ(n).

Stated as pointer movement: `left` advances a total of at most `n - 1` steps, `right` retreats a
total of at most `n - 1` steps, and their combined movement is exactly `n - 1`.

## Space Complexity

**O(1).** Two integer indices, one running maximum, two temporaries. The input is read, never
copied; no recursion, so no stack growth. This is genuine constant space, not "O(1) if you don't
count the array".

---

# 11. Why Is This Optimal?

**Time is optimal, and there is a real lower-bound argument for it.** Consider inputs where every
height is 0 except two positions that hold 1. For such an input the only pair with non-zero area
is that pair of ones, so the answer is exactly the distance between them. Now let an adversary
answer 0 to every index the algorithm reads. Suppose the algorithm stops having read all but
three positions `p < q < s`. The adversary is still free to place the two ones at `(p, q)`,
making the answer `q - p`, or at `(p, s)`, making it `s - p` — and `q - p ≠ s - p`. Whatever
number the algorithm prints is wrong for one of those two inputs. So any correct algorithm must
read all but at most two positions: **Ω(n)** reads. Our algorithm is Θ(n), so it is optimal up to
constant factors.

**Space is optimal** in the trivial sense: O(1) auxiliary space cannot be improved on.

The one honest caveat: the algorithm returns only the *value*. If a follow-up demands the pair of
indices, you carry two extra integers — still O(1), but it is a change to the code, not something
you get for free from the returned number.

---

# 12. Correctness Reasoning

This is the section the problem is really testing. The claim to prove is that discarding the
shorter wall can never lose the optimum.

**Notation.** For `i < j`, `area(i, j) = (j - i) · min(h[i], h[j])`, where `h = height`. Let
`M(l, r) = max{ area(i, j) : l ≤ i < j ≤ r }`, with `M(l, r) = -∞` when `r ≤ l`. The global
optimum is `M(0, n-1)`. Let `best_t` be the value of `best` at the top of iteration `t`.

**Lemma (dominance).** Let `l < r` and suppose `h[l] ≤ h[r]`. Then for every `j` with
`l < j < r`, `area(l, j) ≤ area(l, r)`.

*Proof.* Two factors, compared separately.
Width: `j < r`, so `j - l < r - l`, hence `j - l ≤ r - l`.
Height: `min(h[l], h[j]) ≤ h[l]`, and since `h[l] ≤ h[r]` we have `h[l] = min(h[l], h[r])`.
So `min(h[l], h[j]) ≤ min(h[l], h[r])`.
Both factors are non-negative (widths are positive, heights are ≥ 0 by the constraints), so the
products compare in the same direction:
`area(l, j) = (j - l) · min(h[l], h[j]) ≤ (r - l) · min(h[l], h[r]) = area(l, r)`. ∎

Note where the constraint `height[i] >= 0` is used: multiplying two inequalities preserves order
only for non-negative quantities. If negative heights were allowed the lemma would be false, and
so would the algorithm. Note also that the conclusion is `≤`, not `<` — when `h[l] = 0` all these
areas are 0 and tie. That is why the algorithm records `best` with `max` and does not require
strict improvement.

**Decomposition.** For `l < r`, every pair inside `[l, r]` either uses `l` or does not:

```
M(l, r) = max( area(l, r),  max_{l < j < r} area(l, j),  M(l + 1, r) )
```

By the lemma, the middle term is `≤ area(l, r)`, so it can be dropped:

```
M(l, r) = max( area(l, r),  M(l + 1, r) )                       when h[l] ≤ h[r]
```

By the mirror-image lemma (swap the roles of the endpoints; if `h[r] ≤ h[l]` then every
`area(i, r)` with `l < i < r` is `≤ area(l, r)`):

```
M(l, r) = max( area(l, r),  M(l, r - 1) )                       when h[r] ≤ h[l]
```

**Invariant.** `max(best_t, M(left_t, right_t)) = M(0, n-1)` for every iteration `t`.

*Base case.* `t = 0`: `best_0 = 0`, `left_0 = 0`, `right_0 = n-1`, so
`max(0, M(0, n-1)) = M(0, n-1)` because all areas are ≥ 0 and `n ≥ 2` guarantees at least one
pair exists.

*Inductive step.* Assume the invariant at `t`, with `l = left_t`, `r = right_t`, `l < r`. The body
first sets `best_{t+1} = max(best_t, area(l, r))`. Then:

- If `h[l] < h[r]` the code sets `left = l + 1`. The lemma applies (`h[l] ≤ h[r]`), so
  `M(l, r) = max(area(l, r), M(l+1, r))`. Therefore
  `max(best_{t+1}, M(l+1, r)) = max(best_t, area(l, r), M(l+1, r)) = max(best_t, M(l, r)) = M(0, n-1)`.
- If `h[l] ≥ h[r]` the code sets `right = r - 1`. Now `h[r] ≤ h[l]`, so the mirror lemma applies
  and `M(l, r) = max(area(l, r), M(l, r-1))`. The same chain gives
  `max(best_{t+1}, M(l, r-1)) = M(0, n-1)`.

The tie `h[l] == h[r]` falls into the second branch and both lemmas hold there, so the choice is
sound either way. Invariant preserved. ∎

**Termination and conclusion.** `right - left` decreases by exactly 1 per iteration, so after
exactly `n - 1` iterations `left == right` and the loop exits. At that point
`M(left, right) = -∞`, so the invariant collapses to `best = M(0, n-1)`. The returned value is
the global maximum.

**Only real areas are ever recorded.** `best` is only ever updated with `area(l, r)` for the
current `l < r`, which is a genuine achievable container. So the algorithm can neither overshoot
nor undershoot: it never reports an unachievable value, and by the invariant it never misses the
best achievable one.

**Why the order of operations in the body is load-bearing.** The inductive step required
`area(l, r)` to be folded into `best` *before* the pointer moved. If you move first and evaluate
after, the pair `(0, n-1)` is never evaluated at all, and inputs whose optimum is the widest pair
— `[1, 1]`, `[5, 5, 5, 5]`, `[10000, 0, 0, 0, 10000]` — come back wrong.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 2` | `[1, 1]` → `1` | Moving the pointer before recording the area returns 0; `while left <= right` wastes an iteration | One iteration records `1 × min(1,1) = 1`, then the tie branch sets `right = 0` and the loop exits |
| Zero heights | `[0, 0, 0]` → `0` | Initialising `best = -1` or to `height[0]`, or requiring strict improvement | `best` starts at 0, every area is 0, and the `<=` in the dominance lemma is exactly what covers the ties |
| A tall wall with nothing to pair with | `[0, 10000, 0]` → `0` | Assuming the tallest wall must be in the answer | Both partners are 0, so `min` is 0; the algorithm reports 0, which is correct |
| Ties between the two ends | `[5, 1, 5]` → `10` | `if <` / `elif >` with no `else` → infinite loop on the tie | The `else` branch moves `right`, guaranteeing progress; both lemmas hold on a tie so correctness is unaffected |
| All heights equal | `[5, 5, 5, 5]` → `15` | Recording after the move; a `>` -only update that never fires | The widest pair is evaluated in the very first iteration and is the answer |
| Optimum is an interior pair, not the widest | `[1, 5, 5, 1]` → `5` | Any greedy that only ever advances `left`, which only sees pairs ending at `n-1` (gives 3) | Both pointers move, so interior pairs are reached |
| Monotone input | `[1,2,3,4,5]` → `6` | Assuming the answer always involves index 0 or `n-1` | The answer here is `(1, 4)`, found after `left` advances once |
| Maximum constraints | `n = 10^5`, all `10^4` | O(n²) times out; a 32-bit product looks risky | Exactly `n-1` iterations; the peak value `99999 × 10000 ≈ 10^9` fits in int32, and Python ints are unbounded anyway |

---

# 14. Dry Run the Optimal Solution

`height = [1, 8, 6, 2, 5, 4, 8, 3, 7]`, indices 0–8. Expected answer 49.

| iter | left | right | h[left] | h[right] | width | min | area | best after | move |
| ---: | ---: | ----: | ------: | -------: | ----: | --: | ---: | ---------: | ---- |
| 1 | 0 | 8 | 1 | 7 | 8 | 1 | 8 | 8 | `1 < 7` → left++ |
| 2 | 1 | 8 | 8 | 7 | 7 | 7 | **49** | **49** | `8 ≥ 7` → right-- |
| 3 | 1 | 7 | 8 | 3 | 6 | 3 | 18 | 49 | `8 ≥ 3` → right-- |
| 4 | 1 | 6 | 8 | 8 | 5 | 8 | 40 | 49 | tie → right-- |
| 5 | 1 | 5 | 8 | 4 | 4 | 4 | 16 | 49 | `8 ≥ 4` → right-- |
| 6 | 1 | 4 | 8 | 5 | 3 | 5 | 15 | 49 | `8 ≥ 5` → right-- |
| 7 | 1 | 3 | 8 | 2 | 2 | 2 | 4 | 49 | `8 ≥ 2` → right-- |
| 8 | 1 | 2 | 8 | 6 | 1 | 6 | 6 | 49 | `8 ≥ 6` → right-- |

`left == right == 1`, loop exits, return **49**. Exactly `n - 1 = 8` iterations, as the potential
argument in section 10 predicts.

Iteration 1 is the whole idea in miniature: wall 0 has height 1 and it was just used at the
maximum width available to it (8). Every remaining pair using wall 0 would be narrower and still
capped at height 1, so wall 0 is deleted after a single evaluation — seven pairs eliminated by
one comparison.

---

# 15. How I Would Explain This While Coding

> "Brute force is every pair, `(j - i) * min(h[i], h[j])`, which is `n²/2` evaluations and dead
> at `n = 10^5`. The way out is to notice that evaluating one pair proves a lot about other
> pairs. I'll put a pointer at each end, which is the widest container possible, and score it.
> Now one of those two walls is the shorter one, and here's the key: any *other* container using
> that shorter wall has to have its partner further in, so it's strictly narrower, and its height
> is still capped by that same short wall. Narrower and no taller means it can't be better than
> what I just scored. So the shorter wall is finished — I move that pointer inward and never look
> at it again. Every step scores one pair and eliminates one wall, so I'm done in `n - 1` steps:
> O(n) time, O(1) space. Two details I'll be careful about: I score the pair *before* I move,
> otherwise I'd never evaluate the widest container at all; and on a tie I move exactly one
> pointer, otherwise the loop can hang."

---

# 16. How I Should Code It in an Interview

1. `left, right = 0, len(height) - 1` and `best = 0` on one or two lines. Say why `best = 0` is
   safe: heights are non-negative, so no real area can be below 0.
2. `while left < right:` — strict, because a container needs two distinct walls.
3. Inside, compute `width = right - left` and `limiting = min(height[left], height[right])` as
   **named variables**. Naming them is not decoration: it is what stops you from writing
   `right - left + 1` and from typing `max` where you meant `min`.
4. `best = max(best, width * limiting)` — the update comes **before** any pointer move.
5. The move: `if height[left] < height[right]: left += 1` / `else: right -= 1`.
6. `return best`.

The traps that actually bite here, in the order people hit them:

> **Score the pair before moving the pointer.** If you move first, the pair `(0, n-1)` is never
> evaluated. `[1, 1]` returns 0 instead of 1, and so does every input whose optimum is the widest
> container. The proof in section 12 breaks at exactly this step.

> **`width = right - left`, not `right - left + 1`.** You are measuring the horizontal gap
> between two walls, not counting how many walls are in the span. The `+1` version returns 2 on
> `[1, 1]` — a wrong answer that looks plausible enough to survive a careless test.

> **`min`, not `max`.** Water spills over the shorter wall. Writing `max` gives a bigger,
> confidently wrong number on every non-flat input.

> **Handle the tie with `else`, not `elif`.** Writing
> `if h[left] < h[right]: left += 1` / `elif h[left] > h[right]: right -= 1` and stopping there
> leaves the equal case with no branch: neither pointer moves and the loop spins forever.
> `[5, 5]` hangs. Use `else` so exactly one pointer always advances.

> **Move the pointer at the *shorter* wall.** If you cannot immediately say why, do not write the
> line yet — say the dominance argument out loud first. Interviewers ask "why is it safe to throw
> that wall away?" precisely because candidates who memorised the code cannot answer it.

A legitimate micro-variant worth knowing: on an exact tie you may advance **both** pointers,
because when `h[left] == h[right]` both dominance lemmas apply simultaneously. It saves one
iteration and is not worth the extra branch in an interview — but being able to justify it is a
good sign that you actually understand the lemma rather than the code.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
height = [1,8,6,2,5,4,8,3,7]
Expected: 49
The official example. Catches "move the taller pointer", which returns 8 here because index 0's
height of 1 is never discarded.
```

```text
height = [1,1]
Expected: 1
Minimum input. Catches moving the pointer before scoring (returns 0) and catches
width = right - left + 1 (returns 2).
```

```text
height = [1,5,5,1]
Expected: 5
The optimum is the interior pair, not the widest. Catches any greedy that only advances `left`,
which never leaves the pairs ending at index n-1 and returns 3.
```

```text
height = [5,1,5]
Expected: 10
Equal heights at both ends. Catches the if/elif-with-no-else infinite loop, and confirms the
tie branch still records the widest pair first.
```

```text
height = [0,0,0,0]
Expected: 0
All zeros. Catches best initialised to -1 or to a sentinel, and catches division/strict-improvement
logic that assumes a positive answer exists.
```

```text
height = [10000,0,0,0,10000]
Expected: 40000
The widest pair is the answer and the interior is worthless. Catches scoring after the move,
and sanity-checks the magnitude of the product near the constraint ceiling.
```

---

# 18. Common Interview Mistakes

- **Moving the pointer at the taller wall.** The most common wrong greedy. It returns 8 instead
  of 49 on the official example, because the limiting wall is never removed.
- **Advancing only one pointer** (a "sliding" mental model). That only ever evaluates pairs with
  a fixed endpoint. On `[1, 5, 5, 1]` it returns 3 instead of 5.
- **`right - left + 1` for the width.** Off by one on every single pair; the error compounds with
  the height and is easy to miss on symmetric test data.
- **Using `max` of the two heights**, or trying to use the taller wall's height because "the
  container is that tall on one side". It is not — you may not slant the container.
- **Infinite loop on equal heights**, from an `if/elif` chain with no `else`.
- **Confusing this with Trapping Rain Water.** That problem sums water over every position and
  needs prefix/suffix maxima or a different two-pointer invariant; this one picks two walls and
  ignores the middle entirely. Solving the wrong problem is worse than solving this one slowly.
- **Sorting the array.** Widths are positional, so sorting destroys the objective. Any instinct
  that "two pointers means sort first" is imported from *Two Sum II* / *3Sum* and is wrong here.
- **Asserting the move rule without proving it.** The code is six lines; the proof is the answer.
  A candidate who writes the loop instantly and then cannot justify the discard has demonstrated
  recall, not reasoning — and this is a problem where interviewers ask.
- **Trying dynamic programming or a monotonic stack.** Both are reasonable instincts for
  array-maximum problems and both are a poor fit: there is no subproblem structure over prefixes
  here, and the objective is not "nearest greater element" shaped.

---

# 19. Pattern Recognition

## Main Pattern

**Converging two pointers driven by a greedy dominance argument.** Start at the extremes of the
monotone factor; at each step prove one endpoint cannot appear in a better pair, delete it, and
repeat.

## What clues should make me think of it?

- The answer is a **pair of indices**, and the brute force is a clean double loop over `i < j`.
- The objective **factorises into two terms**, one of which is maximised at the extremes and
  decays monotonically as you move inward (here: width).
- The other term is a **min or max of the two endpoints**, which means one endpoint is the binding
  constraint and the other has slack — that asymmetry is what lets you name a wall to delete.
- Positions matter, so **sorting is not allowed**, which rules out the sorted-array flavour of
  two pointers and forces you to justify the moves from the structure instead.
- `n` is large (10⁵ or more) and the output is a single number, so O(n²) is off the table and
  there is no output-size excuse.

## When should I NOT use this pattern?

- When **no endpoint can be proven dominated**. If the objective rewarded narrow containers, or
  if the height term were a sum instead of a min, the lemma collapses and both endpoints stay
  live — you would need a different technique.
- When **middle elements affect the objective**, as in *Trapping Rain Water*. There two pointers
  still work but with a totally different invariant (tracking prefix and suffix maxima), and the
  reasoning does not transfer.
- When heights could be **negative**, which would break the "multiply two inequalities" step in
  the dominance lemma.
- When you need **every** optimal pair, not just the best value. The sweep visits `n - 1` of the
  `n(n-1)/2` pairs, so it cannot enumerate ties.

## Related pattern

**Two pointers on a sorted array** (*Two Sum II*, *3Sum*) looks identical in code and is justified
completely differently: there the move is safe because the array is sorted, so one endpoint's sum
is provably too small or too large. Here nothing is sorted and the move is safe because of a
dominance inequality on a product. Recognising which justification you are relying on is what
stops you from applying the move rule where it does not hold. Also adjacent: *Trapping Rain Water*
(same picture, different physics), and *Boats to Save People* (converging pointers with a greedy
pairing argument).

---

# 20. Interview Follow-Ups

**"Return the two indices as well, not just the amount."**
Keep `best_pair = (0, 0)` alongside `best` and update both together inside the same `if`. Still
O(1) space. The only subtlety is ties: the sweep visits `n - 1` pairs, so it reports whichever
optimal pair it happens to meet first, not a canonical one — agree with the interviewer on
whether that matters.

**"Prove the move rule."**
This is the real follow-up and it is section 12. The compact version: with `h[l] ≤ h[r]`, any
pair `(l, j)` with `j < r` has width `j - l < r - l` and height
`min(h[l], h[j]) ≤ h[l] = min(h[l], h[r])`; both factors are non-negative, so
`area(l, j) ≤ area(l, r)`, which we have already recorded. Nothing is lost by deleting `l`.

**"What if the walls are at arbitrary x-coordinates given in a second array?"**
The formula becomes `(x[j] - x[i]) * min(h[i], h[j])`. Nothing else changes, as long as `x` is
strictly increasing — the dominance lemma only used `x[j] < x[r]`, not that the coordinates were
consecutive integers. If `x` were unsorted you would sort by `x` first, O(n log n).

**"What if the array is huge and streamed, one pass, no random access?"**
Two pointers needs both ends simultaneously, so a single forward stream is not enough — you
would have to buffer the whole array. There is no known sublinear-memory streaming solution;
say so rather than inventing one.

**"What if heights can be updated between queries?"**
The two-pointer sweep is single-shot and has no incremental structure. The honest answer is
recompute in O(n) per query. If updates are rare and queries frequent, cache the answer and
invalidate on update.

**"Can you find the best container using exactly three walls?"**
Ask what that even means physically — with three walls the middle one either spills or is
irrelevant. If the intended objective is `max over i<j<k` of some formula, the dominance lemma
does not generalise, so expect to fall back to O(n²) with pruning.

---

# 21. Alternative Optimal Approach

**Process the walls from tallest to shortest, tracking the extreme indices seen so far.**

The idea rests on a different observation: in the optimal pair, one wall is the shorter one and
therefore sets the height. So sort the indices by height descending and sweep. When we reach
index `i`, every index already processed has height `>= height[i]`, so pairing `i` with any of
them gives area exactly `distance × height[i]`. To maximise, pair `i` with the processed index
furthest away — which is either the smallest or the largest processed index.

```python
from typing import List


class Solution:
    def maxArea(self, height: List[int]) -> int:
        n = len(height)
        order = sorted(range(n), key=lambda i: height[i], reverse=True)

        best = 0
        lowest_index = highest_index = order[0]
        for i in order[1:]:
            widest = max(i - lowest_index, highest_index - i)
            best = max(best, widest * height[i])
            lowest_index = min(lowest_index, i)
            highest_index = max(highest_index, i)
        return best
```

- Time: **O(n log n)**, dominated by the sort; the sweep itself is O(n).
- Space: **O(n)** for the index permutation.
- Correctness sketch: every value it records is a real area (the partner is at least as tall, so
  `height[i]` really is the `min`), and for the optimal pair, the shorter wall is processed
  second, at which point the taller one is already inside `[lowest_index, highest_index]`, so the
  optimum is recorded. Ties in height are fine because the two walls are still processed in some
  order.

Why the two-pointer version is the better interview answer: it is strictly faster (O(n) vs
O(n log n)), uses O(1) space instead of O(n), and needs no sort. This alternative is worth
knowing anyway, because it is a genuinely independent proof that the answer is O(n log n)-easy —
useful if you cannot reconstruct the dominance lemma under pressure, and a good cross-check when
you want to validate the two-pointer implementation against something that shares none of its
assumptions.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Converging two pointers with a greedy dominance-based discard
**Brute Force:** Evaluate `(j - i) * min(h[i], h[j])` for all `i < j`, keep the max
**Brute Time:** O(n²) — `n(n-1)/2` pairs, ≈5×10⁹ at `n = 10^5`
**Bottleneck:** Not repeated computation but wasted inference — whole families of pairs are
provably dominated yet still enumerated one by one
**Key Insight:** With `h[l] ≤ h[r]`, every other pair using `l` is strictly narrower and capped
by the same `h[l]`, so `area(l, j) ≤ area(l, r)` — the shorter wall is finished and can be deleted
**Optimal Algorithm:** `left = 0`, `right = n-1`; score the pair, then advance the pointer at the
shorter wall; repeat until they meet
**Optimal Time:** O(n) — exactly `n - 1` iterations, since `right - left` drops by 1 each time
**Optimal Space:** O(1)
**Invariant:** `max(best, M(left, right)) == global optimum`, where `M` is the best area with both
endpoints inside the window
**Main Edge Case:** `[1, 1]` and `[5, 5, 5, 5]` — the widest pair is the answer, so it must be
scored before any pointer moves
**Main Coding Trap:** Score before moving; `width = right - left` (no `+1`); `min` not `max`;
`else` not `elif` so ties still advance a pointer

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source tree, no `.py` files, no
notebooks. Searching by title ("Container With Most Water"), by LeetCode slug
(`container-with-most-water`), by problem number (11), and by the snake-case note filename
convention returned nothing to audit.

If an implementation appears here later, check it against four things: (a) is the area recorded
*before* the pointer moves; (b) is `width` computed as `right - left` with no `+1`; (c) does the
tie case `height[left] == height[right]` advance a pointer rather than looping forever — run
`[5, 5]` to find out; and (d) does it advance the pointer at the *shorter* wall — run
`[1,8,6,2,5,4,8,3,7]` and confirm it returns 49, not 8.

# Largest Rectangle in Histogram

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/largest-rectangle-in-histogram
**Topics:** Array, Stack, Monotonic Stack, Divide and Conquer
**Main Pattern:** Monotonic increasing stack (previous-smaller / next-smaller boundaries in one pass)
**CSV Position:** 83
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given `heights`, where `heights[i]` is the height of the `i`-th bar of a histogram. Every
bar is exactly 1 unit wide and the bars are packed side by side with no gaps. We must return the
area of the largest axis-aligned rectangle that fits entirely inside the histogram.

Unpacking what "fits entirely inside" forces:

- A rectangle sits on the x-axis and covers a **contiguous** block of bars `heights[l..r]`. It
  cannot skip a bar in the middle, because skipping would mean the rectangle has a hole in it.
- Its width is therefore `r - l + 1` — an integer number of bars, never a fraction.
- Its height is capped by the **shortest** bar in that block. One short bar anywhere in `[l, r]`
  drags the whole rectangle down to its level.

So the entire problem is this one formula:

```
answer = max over all 0 <= l <= r < n  of  min(heights[l..r]) * (r - l + 1)
```

Constraints that matter:

- `1 <= len(heights) <= 10^5`. The array is never empty, so there is always at least one bar and
  the answer is always defined. But `10^5` is large enough that anything touching every pair of
  indices is dead on arrival.
- `0 <= heights[i] <= 10^4`. **Heights can be zero.** A zero bar contributes nothing itself and,
  worse, acts as a wall: no rectangle of positive height can cross it. An all-zero histogram has
  answer `0`, not `1`.
- The maximum possible answer is `10^5 * 10^4 = 10^9`, which fits in a signed 32-bit integer
  (limit ≈ 2.1×10⁹) but only just. In Python this is a non-issue; in Java or C++ it is worth
  saying out loud that `int` is still safe here.

What actually makes this hard: the two factors of the area **fight each other**. Widening the
range can only lower (never raise) the limiting height, and raising the height means narrowing
the range. There is no monotone quantity to greedily push in one direction, and no obvious
"scan and keep a running best" formulation. That tension is why the naive answer is quadratic
and why the fix requires a genuinely different way of enumerating candidates.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the geometry: contiguous block of bars, height capped by the minimum in the block.
   Write the `min(range) * width` formula on the board — it converts a picture into an
   optimisation problem you can reason about.
2. Confirm the two things that change code: can heights be zero, and does the rectangle have to
   touch the x-axis.
3. Do a tiny example by hand so both of you agree on the objective.
4. Name the O(n²) baseline and its cost against `n = 10^5` **before** optimising.

Something you could actually say:

> "Every rectangle is a contiguous run of bars, and its height is the shortest bar in that run,
> so the area is `min(heights[l..r]) * (r - l + 1)` and I want the max over all `l, r`. On
> `[2,1,5,6,2,3]` the run `[5,6]` gives `5 * 2 = 10`, and I can't do better by including the 1
> because it caps everything at height 1. The straightforward version is two nested loops with a
> running minimum, which is O(n²) — with `n` at `10^5` that's about 5×10⁹ operations, so it's
> not going to fly. Let me write that down as a baseline, then look at what it's wasting."

The one thing not to do is announce "this is the monotonic stack problem" in the first ten
seconds. Even if you know it, the interview value here is the derivation: reframing from
"enumerate ranges" to "enumerate limiting bars". Skipping that skips the whole point.

---

# 3. Clarifying Questions

- **Can a bar have height zero, and if the whole histogram is zeros, is the answer `0`?**
  (Yes to both — `0 <= heights[i]`. This decides whether a zero-height sentinel is safe.)
- **Does the rectangle have to rest on the x-axis, or can it float?**
  (It rests on the axis. If it could float, the problem would change: a floating rectangle in
  `[3, 1, 3]` could not do better anyway, but the phrasing matters for how you argue.)
- **Do I return just the area, or the rectangle's coordinates?**
  (Just the area, but ask — tracking `(l, r)` is a two-line change and a common follow-up.)
- **Is the input mine to mutate?** (Relevant because one popular way to write the sentinel is
  `heights.append(0)`, which mutates the caller's list.)
- **Does the answer fit in a 32-bit int?** (Ask in a Java/C++ interview: `10^9` fits, but the
  reflex to check is what is being tested.)

Do not ask whether the array is sorted — it isn't, and it would be a strange histogram if it
were. Do not ask whether values are negative; the constraints already say they are not, and
that fact is load-bearing for the sentinel.

**Which constraints decide the algorithm:** `n <= 10^5` is the whole story. `n²/2 ≈ 5×10^9`
range evaluations is hours in Python, so O(n²) is out. That leaves O(n log n) (divide and
conquer with a range-minimum structure) or O(n). Because the subproblem that appears —
"nearest strictly smaller bar on each side" — has a classic linear solution, O(n) is reachable,
and O(n) is what an interviewer expects here. The `heights[i] >= 0` bound is separately
important: it is what makes a **zero-height sentinel** legal, since a virtual bar of height 0 is
guaranteed to be no taller than any real bar.

---

# 4. What Should I Notice?

### "The width of each bar is 1" and the bars are adjacent

This sentence is doing real work. It says a rectangle is not an arbitrary shape you place on the
plane — it is exactly a **contiguous index range plus a height**. That collapses a geometry
problem into an array problem, and array problems have array tools.

### The rectangle's height is the minimum of a range

Once you write `min(heights[l..r]) * (r - l + 1)`, you have the signature of a whole family:
*maximise (range aggregate) × (range length)*. Whenever the aggregate is a **minimum or a
maximum**, monotonic stacks are in play, because min/max over a range is decided by a single
element, and "which element decides it" is a question a stack can answer incrementally. Compare
with a *sum* aggregate — `max(sum(l..r) * len)` — which has no such structure and needs
completely different machinery.

### The answer is always "pinned" by some bar

Take any rectangle that fits. If its height is strictly below the minimum bar in its span, you
can push its top up until it touches that minimum bar, and it still fits — with strictly more
area. So an optimal rectangle always has height exactly equal to some bar inside it. That single
observation shrinks the candidate set from ~`n²/2` ranges to **`n` candidates**: one per bar.
This is the key reframing of the problem and it is worth saying explicitly in the interview.

### "How far can this bar extend before it hits something shorter?"

Once you enumerate by bar, the remaining question for bar `k` is how wide a rectangle of height
`heights[k]` can be. It extends left until the first bar strictly shorter than `heights[k]` and
right until the first bar strictly shorter than `heights[k]`. Those two quantities have names:
**previous smaller element** and **next smaller element**. The moment you write those words, you
have named the pattern — computing nearest-smaller-on-each-side for every index in O(n) total is
exactly what a monotonic stack does.

### `n = 10^5` with a nearest-smaller subproblem

If the subproblem were an arbitrary range query you would reach for a sparse table or segment
tree and accept O(n log n). But "nearest smaller element" is strictly easier than a general range
minimum, and it admits a linear stack sweep. The constraint does not *force* O(n) — O(n log n)
would also pass — but it tells you O(n) is the target answer.

---

# 5. Brute-Force Approach

## Intuition

The formula is `max over (l, r) of min(heights[l..r]) * (r - l + 1)`, so evaluate it directly.
The only refinement worth making immediately: do not recompute the minimum from scratch for each
range. Fix the left endpoint `l` and sweep `r` rightwards, keeping a running minimum. Extending
the range by one bar can only lower the minimum, so `lowest = min(lowest, heights[right])` is a
correct incremental update and turns an O(n³) triple loop into an O(n²) double loop.

## Algorithm

1. Set `best = 0`.
2. For each left endpoint `left` from `0` to `n - 1`:
3. &nbsp;&nbsp;Set `lowest = heights[left]`.
4. &nbsp;&nbsp;For each right endpoint `right` from `left` to `n - 1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Update `lowest = min(lowest, heights[right])`.
6. &nbsp;&nbsp;&nbsp;&nbsp;Update `best = max(best, lowest * (right - left + 1))`.
7. Return `best`.

Starting `best` at `0` (not at `heights[0]` or at negative infinity) is correct because every
area is non-negative and an all-zero histogram must answer `0`.

## Python Code

```python
from typing import List


class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        n = len(heights)
        best = 0

        for left in range(n):
            lowest = heights[left]
            for right in range(left, n):
                # Extending the window right can only lower the limiting bar.
                lowest = min(lowest, heights[right])
                best = max(best, lowest * (right - left + 1))

        return best
```

## Time Complexity

The outer loop runs `n` times. For a fixed `left`, the inner loop runs `n - left` times, so the
total number of `(left, right)` pairs is `n + (n-1) + ... + 1 = n(n+1)/2`. Each pair costs one
`min`, one multiplication and one `max` — all O(1). The work therefore grows like `n²/2`, i.e.
**O(n²)**. At `n = 10^5` that is roughly `5 × 10^9` inner iterations; even at an optimistic
10⁷ Python loop iterations per second that is over an hour.

## Space Complexity

**O(1)** auxiliary. Three scalars (`best`, `lowest`, and the loop indices). Nothing allocated
scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very concrete. Fix `left = 0` and walk `right` across the array. The running
minimum is a **step function**: it stays flat for long stretches and only drops when we meet a
new all-time-low bar. Across the whole inner sweep it can drop at most as many times as there
are distinct prefix minima. Yet we evaluate an area at every single `right`, and among all the
ranges sharing the same limiting bar, **only the widest one can possibly be the answer** — every
narrower range with the same height is strictly dominated. We are computing millions of areas
that are provably not maximal.

Second, the same information is recomputed across outer iterations. When `left = 0` we discover
that the bar at index 7 is shorter than everything before it. When `left = 1`, `left = 2`, ...
we rediscover the exact same fact, because "who limits whom" is a property of the array, not of
the current window. Nothing is remembered between sweeps.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of waste, and separating them is what leads to the fix.

**Waste 1 — evaluating dominated ranges.** For a fixed limiting bar, only the *widest* range it
limits matters. If `min(heights[l..r]) = h`, then every sub-range of `[l, r]` that still contains
the same limiting bar also has minimum `h` but a smaller width, so a smaller area. The brute
force evaluates all of them anyway. The number of ranges is `Θ(n²)`; the number of ranges that
can possibly be optimal is at most `n` — one per bar.

**Waste 2 — recomputing "who blocks whom".** Whether bar `j` is shorter than bar `k` never
changes. The brute force re-derives that relationship inside every outer sweep.

Waste 1 is the important one. It says the enumeration itself is wrong, not just slow.

## What information do I wish I had?

Start from the observation in section 4 and make it precise.

> **Claim.** There is an optimal rectangle whose height equals `heights[k]` for some bar `k`
> inside its span, and which is as wide as a rectangle of that height can possibly be.

Why: take any optimal rectangle over span `[l, r]` with height `h`. Since it fits,
`h <= min(heights[l..r])`. Raising its top to exactly `min(heights[l..r])` keeps it inside the
histogram and does not decrease the area, so we may assume `h = min(heights[l..r]) = heights[k]`
for some `k` in `[l, r]`. Now widen it: as long as the bar just outside is at least `h`, extend.
Widening never decreases the area either. So we may assume the rectangle is the **maximal** run
of bars of height `>= heights[k]` containing `k`.

That converts the search into:

```
answer = max over k of  heights[k] * (width of the maximal run of bars >= heights[k] containing k)
```

and the width of that run is pinned by the first strictly shorter bar on each side:

- `left_k`  = index of the nearest bar to the **left** of `k` with height `< heights[k]`, or `-1`
- `right_k` = index of the nearest bar to the **right** of `k` with height `< heights[k]`, or `n`
- `width_k = right_k - left_k - 1`

So the wish is exactly:

> "For every index `k`, tell me the nearest strictly-shorter bar on its left and on its right —
> and give me all `2n` of those answers in linear total time."

There are now only `n` candidates instead of `n²/2`. If the wish is granted in O(n), the whole
problem is O(n).

## What data structure or technique provides that?

A **monotonic increasing stack of indices**, swept left to right once.

The mental model that makes it click: think of the stack as *the bars that are still alive* —
the ones whose right boundary has not been decided yet, because so far nothing shorter has
appeared to their right. We process bars left to right and hold them in a stack whose heights
strictly increase from bottom to top.

When a new bar of height `current` arrives at index `i`:

- Any stacked bar with height `>= current` is now **dead**. It cannot extend past `i`, because
  `i` is shorter than (or equal to) it. So the moment we pop such a bar, we have just learned its
  **right boundary: it is `i`**.
- After popping it, whatever is now on top of the stack is the nearest bar to its left that was
  *not* popped, i.e. the nearest bar strictly shorter than it. That is its **left boundary**.
  If the stack is empty, no shorter bar exists to the left, so the boundary is the virtual
  index `-1`.

That is the whole trick, and it is worth stating in exactly this form in an interview:

> **A single pop delivers both boundaries at once.** The right boundary is the index that caused
> the pop; the left boundary is the index revealed underneath it.

This is why the problem does not need two passes — although a two-pass version exists and is
easier to explain (section 21). The one-pass version works because a stack, by construction,
remembers "everything between me and the entry below me was taller than me and has already been
discarded".

Why the entry underneath really is the previous-smaller element, argued properly:

> **Gap property.** For any two adjacent stack entries `p` (below) and `q` (above), every index
> strictly between `p` and `q` in the array has height `>= heights[q]`.
>
> *Induction on pushes.* When `q` is pushed at time `i = q`, the loop has just popped, from the
> top down, some indices `j₁ > j₂ > ... > j_m` (possibly none), each with height `>= heights[q]`
> — that is the pop condition. Beneath them sits `p`. Every index strictly between `p` and `q` is
> either one of the popped `j`'s (height `>= heights[q]`, done) or lies in a gap between two
> formerly-adjacent stack entries, which by the induction hypothesis had heights `>= ` the height
> of the upper of the two, which is `>= heights[q]`. ∎

Combine the gap property with `heights[p] < heights[q]` (the stack is strictly increasing) and
you get: **`p` is the nearest index to the left of `q` with height strictly less than
`heights[q]`.** That is precisely the wish, granted.

## What complexity does that remove?

It removes the inner loop entirely, and the accounting is the interesting part because a single
iteration of the `for` loop can pop many entries — so the bound is **amortized**, not per-step.

**Every index is pushed exactly once and popped at most once.** Pushes are one per `for`
iteration: `n + 1` in total (including the sentinel). A pop removes an index permanently — it is
never re-pushed. Therefore the total number of `while`-loop body executions across the entire run
is at most `n + 1`, no matter how they are distributed across iterations.

A cleaner way to say the same thing, using a potential function: let `Φ` = the current stack
size, so `Φ >= 0` and `Φ` starts at 0. In one `for` iteration that performs `k` pops and 1 push,
the actual cost is `k + 1` and `ΔΦ = 1 - k`. The amortized cost is
`(k + 1) + (1 - k) = 2 = O(1)`. Summing over `n + 1` iterations: total actual work
`<= 2(n + 1) - Φ_final <= 2(n + 1)`. So the whole sweep is **O(n)**.

The trade: brute force used O(1) extra space; the stack can hold up to `n` indices (a strictly
increasing histogram pushes everything before anything pops). So this is
**O(n²) time / O(1) space → O(n) time / O(n) space** — the standard exchange, and here it turns
an hour into a few milliseconds.

---

# 7. Optimal Approach

## Core Idea

Sweep `i` from `0` to `n` inclusive. Keep a stack of indices whose heights strictly increase from
bottom to top. At index `i`, before pushing, repeatedly pop every stacked index whose height is
`>= heights[i]`; each pop finalises one candidate rectangle, using `i` as its right boundary and
the newly exposed stack top as its left boundary. The extra step at `i = n` uses a **virtual bar
of height 0**, which forces every surviving index to be popped and evaluated.

## Why This Works

Every bar gets popped exactly once (the sentinel guarantees this), and at the moment it is
popped, the algorithm computes `heights[k] * width_k` with `width_k` equal to the maximal run of
bars `>= heights[k]` containing `k` — the exact quantity section 6 showed we need. Since we take
the max over all `n` bars, and section 6 showed an optimal rectangle is always of this form, the
maximum found is the answer.

Two details that make the boundaries come out right:

- **Right boundary.** When `k` is popped at time `i`, `i` is the first index after `k` with
  `heights[i] <= heights[k]`. It is not necessarily the first index with `heights[i] < heights[k]`
  — the `>=` pop condition also fires on ties. That is fine, as the next bullet explains.
- **Ties.** With `>=`, an equal-height neighbour pops the earlier bar and gives it a *truncated*
  width. But the equal-height bar that survives will itself be popped later with the *full*
  width, because the gap property guarantees everything between it and its own left boundary
  (which lies past the truncated one) is at least as tall. So the widest rectangle for a plateau
  is always found by the **rightmost** bar of that plateau. Example: `[2, 2]` — index 0 is popped
  by index 1 with width 1 (area 2), then index 1 is popped by the sentinel with width 2
  (area 4). The correct 4 is reported. Using `>` instead also works, for the mirror-image
  reason: the plateau then stays intact on the stack and is drained from the top down. Both
  comparisons are correct; only the intermediate widths differ.

## Invariant

Stated precisely, and holding **at the top of every `for` iteration** (just before index `i` is
examined):

1. **Order.** `stack` holds array indices in strictly increasing order from bottom to top.
2. **Strict monotonicity of heights.** `heights[stack[0]] < heights[stack[1]] < ... <
   heights[stack[-1]]`. Strictly increasing, not merely non-decreasing — that is the direct
   consequence of popping on `>=`.
3. **Membership characterisation.** An index `j < i` is on the stack **iff**
   `heights[j] < heights[t]` for every `t` with `j < t < i`. In words: `j` is still alive iff
   nothing between `j` and the current position is short enough to block it.
4. **Gap property.** For adjacent entries `p` (below) and `q` (above), every index strictly
   between them has height `>= heights[q]`; hence `p` is `q`'s previous strictly-smaller index,
   and `-1` plays that role for the bottom entry.
5. **Progress.** `best` already equals the maximum area over every rectangle whose limiting bar
   has already been popped.

Invariant 4 is what licenses `left_boundary = stack[-1] if stack else -1` immediately after a
pop. Invariant 3 is what guarantees the popped bar's right boundary is `i`. Invariant 5 plus
"the sentinel pops everything" gives correctness at the end.

**The sentinel.** At `i = n` we use `current = 0`. Because the constraints guarantee
`heights[j] >= 0` for every real bar, the condition `heights[stack[-1]] >= 0` is true for every
remaining entry, so the stack is drained completely and every bar's rectangle is evaluated.
Without the sentinel, the bars still on the stack at the end — the increasing staircase running
to the right edge — would never be measured, and `[1, 2, 3]` would return `0`. The value `0` is
the natural sentinel precisely because heights are non-negative; if negative heights were
allowed you would need `-infinity` instead.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(heights)`. Create an empty list `stack` that will hold **indices**, not heights.
   Set `best = 0`.
2. Loop `i` from `0` through `n` **inclusive** — one extra step beyond the array.
3. Set `current = heights[i]` if `i < n`, otherwise `current = 0`. This `0` is the virtual
   sentinel bar sitting just past the right edge.
4. While the stack is non-empty **and** `heights[stack[-1]] >= current`:
   1. Pop the top index and call its height `height`.
   2. Read the new stack top as `left_boundary`; if the stack is now empty use `-1`.
   3. Compute `width = i - left_boundary - 1`. (Indices `left_boundary + 1 ... i - 1` inclusive.)
   4. Update `best = max(best, height * width)`.
5. Push `i` onto the stack. (At `i = n` this pushes an index that is out of range for `heights`,
   which is harmless because the loop terminates immediately afterwards and nothing reads it.)
6. Return `best`.

Two ordering points to be deliberate about: the pop happens **before** reading `stack[-1]` for
the left boundary, and the push happens **after** the whole `while` loop, not inside it.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        n = len(heights)
        stack = []  # indices; heights[stack[0]] < heights[stack[1]] < ...
        best = 0

        for i in range(n + 1):
            # A virtual bar of height 0 sits just past the end and flushes the stack.
            current = heights[i] if i < n else 0

            while stack and heights[stack[-1]] >= current:
                height = heights[stack.pop()]
                # Everything strictly between the new stack top and i is >= height.
                left_boundary = stack[-1] if stack else -1
                width = i - left_boundary - 1
                best = max(best, height * width)

            # Pushing the sentinel index n is harmless: the loop ends right after.
            stack.append(i)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n), amortized.** The `for` loop body runs `n + 1` times. Everything outside the `while` loop
is O(1) per iteration: one comparison to build `current`, one `append`. The `while` loop is not
O(1) per iteration — a single `i` can pop many entries — so it must be charged amortized.

Each index enters the stack exactly once (one `append` per `for` iteration) and leaves at most
once (a popped index is never re-pushed). Hence the total number of `while` body executions over
the entire run is bounded by the total number of pushes, `n + 1`. Every `while` body execution is
O(1): a `pop`, a peek, one subtraction, one multiplication, one `max`.

Total work: `(n + 1)` outer iterations × O(1), plus at most `(n + 1)` pops × O(1), giving
`<= 2(n + 1)` constant-time steps, i.e. **O(n)**. Equivalently by the potential argument in
section 6 with `Φ =` stack size: amortized cost per outer iteration is `(k + 1) + (1 - k) = 2`.

Note that "amortized" here is a worst-case guarantee, not a probabilistic one — unlike, say, hash
map operations. There is no input on which this exceeds `2(n + 1)` steps.

## Space Complexity

**O(n)** auxiliary, worst case. The stack holds indices; a strictly increasing histogram such as
`[1, 2, 3, ..., n]` never pops until the sentinel fires, so all `n` indices are resident at once.
On a strictly decreasing histogram the stack never exceeds size 2. There is no recursion, so no
call-stack cost, and no copy of the input is made — the sentinel is computed with a conditional
rather than by appending to `heights`, which also avoids mutating the caller's list.

---

# 11. Why Is This Optimal?

**Time is optimal up to constant factors, with a real lower-bound argument.** Suppose an
algorithm returns the correct answer without reading `heights[k]` for some index `k`, on an input
of `n >= 3` equal bars `heights = [1, 1, ..., 1]` (answer `n`). Since it never read position `k`,
it behaves identically on the input where `heights[k]` is changed to `0`; but that input's answer
is `max(k, n - 1 - k) <= n - 1`. The algorithm returns the same value for two inputs with
different answers, so it is wrong on one of them. Therefore every correct algorithm must read all
`n` entries, giving an **Ω(n)** lower bound. Our algorithm is O(n), so it is optimal in time.

**Space is not provably forced to be O(n).** Reading the input already costs O(n) if you count
the input, but O(n) *auxiliary* space is a genuine cost of this method. I am not aware of an
O(n)-time, O(1)-auxiliary-space algorithm for this problem, and I would not claim one exists —
the honest statement is that the monotonic stack is the standard interview-optimal solution, its
time is asymptotically optimal, and the O(n) stack is the price paid for the single pass.

The alternatives are strictly worse or equal, not better: divide and conquer around the minimum
bar is O(n log n) with a sparse table (and O(n²) if you find the minimum by scanning), and the
two-pass previous/next-smaller version is the same O(n) time but uses two extra arrays instead of
one stack.

---

# 12. Correctness Reasoning

**(a) Every reported area is achievable.** Suppose index `k` is popped at time `i` with
`left_boundary = L` (either the exposed stack top or `-1`). By invariant 3, no index in
`(k, i)` has height `<= heights[k]`, so all of them are strictly taller. By the gap property
(invariant 4), every index in `(L, k)` has height `>= heights[k]`. And `k` itself qualifies
trivially. So every bar in `[L + 1, i - 1]` has height `>= heights[k]`, and a rectangle of height
`heights[k]` and width `i - L - 1` genuinely fits inside the histogram. Hence `best` is never
larger than the true answer.

**(b) The true optimum is reported.** Let the optimal rectangle span `[l, r]` with height
`H = min(heights[l..r])` (section 6 justified assuming this form). Let `k` be the **rightmost**
index in `[l, r]` with `heights[k] = H`. Consider the moment `k` is popped, at some time `i`,
with exposed left boundary `L`:

- Every index in `(k, r]` has height `> H` (strictly, since `k` is the rightmost bar of height
  `H` and all bars in the span are `>= H`). None of them can trigger `k`'s pop, because the pop
  condition needs `heights[i] <= heights[k] = H`. Therefore `i > r`.
- Every index in `[l, k)` has height `>= H`, so none of them is `k`'s previous strictly-smaller
  element. Therefore `L < l`.

So the width computed for `k` is `i - L - 1 >= r - l + 1`, and the area computed is
`H * (i - L - 1) >= H * (r - l + 1)` = the optimum. Combined with (a), which says nothing
computed exceeds the optimum, we get equality: `best` is exactly the optimum.

Note this argument requires `k` to actually be popped — which is exactly what the sentinel
guarantees, since `current = 0 <= heights[k]` drains the stack at `i = n`.

**(c) It terminates.** The `for` loop is a bounded range. The `while` loop strictly decreases the
stack size on every iteration and the stack size is bounded below by 0, so it cannot spin.

**(d) Non-negativity.** `best` starts at `0` and only ever grows, and every candidate area is a
product of two non-negative numbers. An all-zero histogram correctly returns `0` rather than a
stale negative sentinel.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single bar (`n = 1`) | `[5]` → `5` | Loop written as `range(n)` never flushes the stack, returning `0` | The loop runs to `i = n = 1`; the sentinel pops index 0 with `left_boundary = -1`, width `1 - (-1) - 1 = 1` |
| Strictly increasing bars | `[1,2,3,4,5]` → `9` | No pop ever happens during the real bars, so without a sentinel the answer is `0` | The sentinel at `i = 5` drains all five indices, finding `3 * 3 = 9` |
| Strictly decreasing bars | `[5,4,3,2,1]` → `9` | Left boundary read as `stack[-1]` *before* popping, giving width 0 or a negative width | Pop first, then read the exposed top (or `-1` when empty) |
| Zero-height bars inside | `[2,0,2]` → `2` | Treating `0` as "no bar" and merging the two 2s into a width-3 rectangle | The zero bar pops both neighbours as a genuine wall; the best found is `2 * 1` |
| All bars zero | `[0,0,0]` → `0` | `best` initialised to `heights[0]` or to `-1`, or a `>` pop condition that never fires against a `0` sentinel | `best` starts at `0`; `>=` means a zero-height bar is still popped by the zero sentinel |
| Plateau of equal heights | `[2,2,2,2,6]` → `10` | Using `>=` and reporting only the truncated widths — the four 2s would score 1, 2, 3 and the answer would collapse to `6` | The three left 2s are popped early with truncated widths, but the rightmost 2 survives to the sentinel and is popped with the **full** width 5 (the 6 counts too, since `6 >= 2`), giving `2 * 5 = 10` |
| Best rectangle touches the right edge | `[1,2,3,4,100]` → `100` | An off-by-one that stops the sweep at `n - 1` | The extra sentinel step evaluates every bar that reaches the edge |
| Maximum constraints | `10^5` bars, all `10^4` | O(n²) timeout; 32-bit overflow in Java/C++ at `10^9` | One pass, ≤ `2(n+1)` stack operations; Python ints are unbounded, and `10^9` still fits in `int32` anyway |

---

# 14. Dry Run the Optimal Solution

`heights = [2, 1, 5, 6, 2, 3]`, `n = 6`, expected answer `10`.

| i | current | stack before | pops performed (height × width = area) | stack after | best |
| - | ------: | ------------ | ------------------------------------- | ----------- | ---: |
| 0 | 2 | `[]` | none | `[0]` | 0 |
| 1 | 1 | `[0]` | pop 0: h=2, L=−1, w=1−(−1)−1=1 → **2** | `[1]` | 2 |
| 2 | 5 | `[1]` | none (1 < 5) | `[1,2]` | 2 |
| 3 | 6 | `[1,2]` | none (5 < 6) | `[1,2,3]` | 2 |
| 4 | 2 | `[1,2,3]` | pop 3: h=6, L=2, w=4−2−1=1 → **6**<br>pop 2: h=5, L=1, w=4−1−1=2 → **10** | `[1,4]` | 10 |
| 5 | 3 | `[1,4]` | none (2 < 3) | `[1,4,5]` | 10 |
| 6 | 0 (sentinel) | `[1,4,5]` | pop 5: h=3, L=4, w=6−4−1=1 → **3**<br>pop 4: h=2, L=1, w=6−1−1=4 → **8**<br>pop 1: h=1, L=−1, w=6−(−1)−1=6 → **6** | `[6]` | 10 |

Return `10`. Three things to notice in this trace:

- Index 2 (height 5) is popped with width 2, not 1 — the exposed stack top is index 1, not index
  3, because index 3 was already removed. That is the gap property doing its job.
- Index 4 (height 2) ends up with width 4, spanning indices `2..5`, even though bars 2 and 3 are
  much taller. Correct: a height-2 rectangle fits under them.
- The stack never held more than three entries here, yet a single iteration (`i = 6`) performed
  three pops. Across the whole run there were 7 pushes and 6 pops — 13 stack operations for 6
  bars, right at the `2(n + 1) = 14` bound the amortized argument promises.

---

# 15. How I Would Explain This While Coding

> "The area of any rectangle is the shortest bar in a contiguous run times the length of that
> run. Brute force is every `(left, right)` pair with a running minimum — O(n²), too slow at
> `10^5`.
>
> The fix starts with an observation: I can always push an optimal rectangle's top up until it
> touches the shortest bar inside it, and then widen it until it hits something shorter on each
> side. So an optimal rectangle is always 'the widest run of bars at least as tall as bar `k`',
> for some `k`. That's only `n` candidates instead of `n²`, and each candidate needs two numbers:
> the nearest strictly shorter bar to the left and to the right.
>
> A stack gives me both in one pass. I keep indices with strictly increasing heights. When a new
> bar arrives that's not taller than the top of the stack, the top can't extend any further
> right — so I pop it, and the index I'm standing on is its right boundary, and whatever is now
> exposed underneath is its left boundary, because everything in between was taller and got
> discarded already. Pop first, then read the new top; if the stack is empty the left boundary is
> −1.
>
> One extra loop iteration past the end with a virtual bar of height 0 flushes anything still on
> the stack — otherwise a rising staircase like `[1,2,3]` would never be measured at all.
>
> Cost: every index is pushed once and popped at most once, so at most `2n` stack operations for
> the whole run. That's O(n) amortized, and O(n) space for the stack in the worst case."

---

# 16. How I Should Code It in an Interview

1. Write `n = len(heights)`, `stack = []`, `best = 0`. Say out loud that the stack holds
   **indices**, not heights — mixing the two is the most common source of confusion here.
2. Write `for i in range(n + 1):` and immediately explain the `+ 1` as the sentinel step, before
   the interviewer has to ask.
3. Write `current = heights[i] if i < n else 0` on its own line. Keeping the sentinel as a local
   value rather than `heights.append(0)` avoids mutating the input and avoids having to remember
   to pop it off afterwards.
4. Write the `while stack and heights[stack[-1]] >= current:` header. Say why `>=` and not `>`:
   both are correct, `>=` just resolves plateaus at the rightmost bar.
5. Inside the loop, in this exact order:
   `height = heights[stack.pop()]` → `left_boundary = stack[-1] if stack else -1` →
   `width = i - left_boundary - 1` → `best = max(best, height * width)`.
6. `stack.append(i)` **after** the while loop, at the same indentation as the while.
7. `return best`.

Order-of-operations traps, spelled out — these are the ones candidates actually hit:

> **Pop before reading the left boundary.** If you read `stack[-1]` first and then pop, you get
> the popped element itself as its own left boundary, so every width collapses to
> `i - popped_index - 1`. That silently produces a too-small answer instead of a crash:
> `[5,4,3,2,1]` returns `0` instead of `9`, and `[2,1,5,6,2,3]` returns `5` instead of `10`.

> **Push after the while loop, never inside it.** Pushing inside re-inserts indices you just
> removed and the loop never terminates.

> **The empty-stack case is `-1`, not `0`.** `-1` is the virtual "index just before the array".
> Using `0` costs you exactly one unit of width whenever the rectangle reaches the left edge, so
> `[3,3,3]` returns `6` instead of `9` — an off-by-one that passes small tests.

> **Run the loop to `n` inclusive.** `range(n)` compiles and — this is the dangerous part —
> **passes the official example**, because `[2,1,5,6,2,3]` ends on a bar that is popped by
> nothing important. It also passes `[5,4,3,2,1]` and `[2,0,2]`. It fails every histogram whose
> tail is non-decreasing: `[1,2,3,4,5]` returns `0`. This is the single most common wrong
> submission, and testing only the given example will not catch it.

Two more worth stating rather than discovering: `width = i - left_boundary - 1` is the count of
indices in the closed range `[left_boundary + 1, i - 1]`, which is `(i - 1) - (left_boundary + 1)
+ 1`. Derive it once out loud rather than guessing the `-1`. And do not try to also track the
best `(l, r)` on your first pass unless asked — add it afterwards if the follow-up comes.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
heights = [2, 1, 5, 6, 2, 3]
Expected: 10
The official example. Catches a wrong left boundary: if you read stack[-1] before popping
instead of after, index 2 gets width 1 and you return 5. Note this test does NOT catch a
missing sentinel -- it passes without one.
```

```text
heights = [1, 2, 3, 4, 5]
Expected: 9
Strictly increasing, so nothing is ever popped during the real bars. Catches a missing
sentinel / a loop written as range(n) — that version returns 0.
```

```text
heights = [3, 3, 3]
Expected: 9
All bars equal. Catches the empty-stack left boundary being 0 instead of -1 (returns 6),
and catches a >= pop condition whose plateau width is never recovered.
```

```text
heights = [2, 0, 2]
Expected: 2
A zero bar as a wall. Catches treating 0 as "skip this bar" and merging the two 2s into a
width-3 rectangle (would return 4 or 6).
```

```text
heights = [0]
Expected: 0
Single zero bar. Catches best initialised to heights[0] being fine but a > pop condition
never firing against a 0 sentinel, and catches any negative sentinel initialisation.
```

```text
heights = list(range(1, 100001))
Expected: 2500050000
Maximum length in the shape that maximises stack depth -- all 10^5 indices are resident
before the sentinel fires. (The heights here deliberately exceed the stated 10^4 cap; the
point of the test is the stack depth and the runtime, not the value bound.) Catches an
accidental O(n^2) and confirms there is no recursion-depth issue, since this solution is
iterative. Under the real cap the worst case is [10^4] * 10^5, expected 10^9.
```

---

# 18. Common Interview Mistakes

- **Forgetting the sentinel.** Every bar left on the stack when the array ends is a bar whose
  rectangle was never measured. This is the defining bug of this problem, and it only shows up on
  non-decreasing tails, which small hand-picked examples often lack.
- **Reading the left boundary before popping.** Produces widths that are too small everywhere.
  It returns a plausible-looking number, so it survives casual checking.
- **Storing heights on the stack instead of indices.** You then cannot compute a width at all,
  and candidates who go down this road usually end up adding a parallel array of widths and
  hand-merging them — a much messier, easier-to-break version of the same algorithm.
- **Using `0` for the empty-stack left boundary.** Off by one on every rectangle that touches the
  left edge.
- **`heights.append(0)` as the sentinel without removing it.** Mutates the caller's input. In an
  interview this is a "would this pass code review" question, and the conditional
  `heights[i] if i < n else 0` costs nothing.
- **Claiming the `while` loop makes it O(n²).** It does not, and being unable to explain why is
  worse than the bug. The one-line answer: each index is pushed once and popped at most once, so
  the pops total at most `n` across the whole run.
- **Jumping straight to "monotonic stack" without the derivation.** For a Hard problem the
  interviewer already assumes you may have seen it. The signal comes from the reframing —
  "enumerate limiting bars, not ranges" — and from stating the invariant, not from typing the
  known code faster.
- **Assuming the answer is always achieved by the tallest bar, or by the full-width rectangle.**
  `[2,1,5,6,2,3]` kills the first guess (the tallest bar, 6, yields only area 6 while the answer
  is 10) and `[1,2,3,4,100]` kills the second (full width gives `1 * 5 = 5`; the answer is 100).
  Neither greedy shortcut survives, which is exactly why the enumeration has to be over limiting
  bars.

---

# 19. Pattern Recognition

## Main Pattern

**Monotonic increasing stack** — computing the previous-smaller and next-smaller element for
every index in a single amortized-linear pass, then combining them into a per-element span.

## What clues should make me think of it?

- The objective is **(range min or range max) × (range length)**, or more generally an aggregate
  over a range that is *decided by one element*. The element that decides it is what you
  enumerate.
- The natural subquestion is **"how far can this element extend before something
  smaller/larger/greater blocks it?"** — nearest smaller/greater on the left or right.
- The brute force is a double loop where the inner loop maintains a **monotone running
  aggregate** (a running min that only falls, a running max that only rises). Monotone running
  aggregates are the fingerprint: they mean most inner iterations are dominated.
- `n` is large (`10^5`+) and the answer depends on local ordering relationships, not on values in
  a way that would allow sorting or binary search.

## When should I NOT use this pattern?

- When the range aggregate is a **sum** rather than a min/max. `max(sum(l..r) × length)` has no
  "one element decides the range" structure, so no stack helps; you need prefix sums plus a
  different argument.
- When the query is a **general range minimum at arbitrary endpoints**, not "nearest smaller".
  Then you want a sparse table (O(n log n) build, O(1) query) or a segment tree, because a stack
  only computes the nearest-blocker relation.
- When elements can be **inserted or removed dynamically**. A monotonic stack is built by one
  sweep in a fixed order; it does not support updates. Use a balanced BST / segment tree.
- When you need the answer for **every prefix online** and the array is streamed with deletions.
  The stack sweep assumes a single left-to-right pass over a fixed array.

## Related pattern

*Trapping Rain Water* (problem 4 in this list) is the closest sibling: same stack shape, same
"pop when the incoming bar breaks the monotone order", but it accumulates water in horizontal
slabs as it pops rather than taking a max of `height × width` — and its stack is **decreasing**,
not increasing, because water is bounded by taller bars on both sides rather than by shorter
ones. *Sum of Subarray Minimums* (LC 907) uses the exact previous-smaller/next-smaller span
computed here, but multiplies the spans together to count subarrays instead of taking a
rectangle's area. *Daily Temperatures* (LC 739) is the bare "next greater element" version with
no area computation on top — the cleanest place to first learn the mechanics.

---

# 20. Interview Follow-Ups

**"Now do the 2D version: largest rectangle of 1s in a binary matrix."**
That is *Maximal Rectangle* (LC 85). Build, row by row, a histogram where `heights[c]` is the
number of consecutive 1s ending at the current row in column `c` (reset to 0 on a 0), and run
this exact function on each row's histogram. `m` rows × O(n) per row = **O(m·n)** total. This is
the single most common follow-up and it is why this problem is worth knowing cold.

**"Return the rectangle itself, not just the area."**
When a pop produces a new best, also record `(left_boundary + 1, i - 1, height)`. No complexity
change; just remember to record at the same moment you update `best`.

**"What if I ask for the largest *square* instead?"**
The area formula becomes `min(height, width)²`, which breaks the "widen is always better"
argument, so this stack does not directly apply. On a binary matrix, the standard answer is the
DP `dp[r][c] = 1 + min(dp[r-1][c], dp[r][c-1], dp[r-1][c-1])` (LC 221) in O(m·n).

**"Can you do it without a stack?"**
Yes, divide and conquer: the minimum bar `m` in `[l, r]` either is the limiting bar of the answer
(giving `heights[m] * (r - l + 1)`) or the answer lies entirely in `[l, m-1]` or `[m+1, r]`.
With a sparse table for range minimum this is O(n log n) build plus O(n) recursion nodes; with a
linear scan to find the minimum it degrades to O(n²) on a sorted histogram. Strictly worse than
the stack, but a good answer to "show me a different angle".

**"The bars arrive as a stream — can you maintain the answer online?"**
Appending a bar on the right is exactly one iteration of this loop, so amortized O(1) per append
and the running `best` is always correct for the prefix seen so far. Deleting from the right is
*not* supported — popped bars are gone — so a deque-based or segment-tree-based structure is
needed if you want a sliding window over the histogram.

**"What if heights could be negative?"**
The problem becomes ill-posed geometrically, but if you define it algebraically the sentinel must
change from `0` to `float('-inf')` (or `min(heights) - 1`), and `best` must be initialised to
`float('-inf')` rather than `0`. Worth mentioning because it shows you know exactly which
constraint the sentinel value depends on.

---

# 21. Alternative Optimal Approach

**Two explicit passes: previous-smaller and next-smaller arrays.**

Same asymptotics, more memory, but noticeably easier to explain and to debug — and it computes
the *full* maximal width for every bar, not just for the rightmost bar of each plateau. If you
freeze up on the one-pass version under pressure, write this instead: it is much harder to get
subtly wrong.

```python
from typing import List


class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        n = len(heights)

        prev_smaller = [-1] * n
        stack = []
        for i in range(n):
            while stack and heights[stack[-1]] >= heights[i]:
                stack.pop()
            prev_smaller[i] = stack[-1] if stack else -1
            stack.append(i)

        next_smaller = [n] * n
        stack = []
        for i in range(n - 1, -1, -1):
            while stack and heights[stack[-1]] >= heights[i]:
                stack.pop()
            next_smaller[i] = stack[-1] if stack else n
            stack.append(i)

        best = 0
        for i in range(n):
            width = next_smaller[i] - prev_smaller[i] - 1
            best = max(best, heights[i] * width)

        return best
```

- Time: **O(n)** — three passes, each amortized linear by the same push-once/pop-once argument.
- Space: **O(n)**, but with a worse constant: two `n`-element arrays plus a stack, versus one
  stack.
- Popping on `>=` in **both** directions is what makes it correct for plateaus: both boundaries
  then land on strictly shorter bars, so every member of a plateau computes the same full width.
  (If you pop on `>=` one way and `>` the other, you also get a correct total — each rectangle is
  then counted exactly once, which is what LC 907 needs — but here, taking a max, the symmetric
  `>=` version is simpler to justify.)
- No sentinel is needed, because the "or `n`" / "or `-1`" defaults play that role explicitly.

The one-pass version remains the better answer to give first: half the memory, one loop, and the
"a single pop delivers both boundaries" insight is the thing the interviewer is listening for.
Mentioning that this two-pass form exists — and that it is the version you would generalise to
*Sum of Subarray Minimums* — is a good way to show you understand the pattern rather than one
memorised loop.

Also worth naming but not writing: **divide and conquer around the minimum bar**, O(n log n) with
a sparse table, described in section 20.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Monotonic increasing stack of indices; each pop yields previous-smaller and
next-smaller at once
**Brute Force:** For every left endpoint sweep right with a running minimum, area = min × width
**Brute Time:** O(n²) — `n(n+1)/2` ranges, ≈5×10⁹ at `n = 10^5`
**Bottleneck:** Almost every range is dominated — only the widest range per limiting bar can win
**Key Insight:** An optimal rectangle's height equals some bar `k` inside it, and its width is
the maximal run of bars `>= heights[k]`, bounded by the nearest strictly shorter bar on each side
**Optimal Algorithm:** Sweep `i` from `0` to `n`; while `heights[stack[-1]] >= current`, pop and
score `height × (i - newTop - 1)`; then push `i`. Virtual height-0 bar at `i = n`
**Optimal Time:** O(n) amortized — each index pushed once, popped at most once
**Optimal Space:** O(n) — strictly increasing input keeps every index on the stack
**Invariant:** Stack indices increase and their heights strictly increase; `j` is resident iff
nothing between `j` and `i` is `<= heights[j]`; the entry below `q` is `q`'s previous strictly
smaller bar
**Main Edge Case:** Strictly increasing histogram — nothing pops until the sentinel, so
`range(n)` instead of `range(n + 1)` returns `0`
**Main Coding Trap:** Pop **first**, then read `stack[-1]` as the left boundary, and use `-1`
when the stack is empty

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories, no
`.py`/`.java`/`.cpp` files and no notebooks. Searching by problem title, by the LeetCode slug
`largest-rectangle-in-histogram`, and by the normalised filename produced no implementation to
compare against.

If a solution appears here later, the five things to check it against are: (a) does the sweep run
to `n` **inclusive** with a height-0 sentinel, or otherwise drain the stack after the main loop;
(b) is the left boundary read **after** the pop, with `-1` for an empty stack; (c) does the stack
hold indices rather than heights; (d) does it handle zero-height bars as walls rather than
skipping them; and (e) does the width use `i - left_boundary - 1` rather than `i - popped_index`.
Any of those five going wrong yields a plausible-looking but too-small answer rather than a
crash, so a differential test against the O(n²) baseline on random small histograms with a small
height alphabet (lots of ties and zeros) is the fastest way to catch it.

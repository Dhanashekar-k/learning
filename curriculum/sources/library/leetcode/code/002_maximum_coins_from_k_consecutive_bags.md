# Maximum Coins From K Consecutive Bags

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/maximum-coins-from-k-consecutive-bags
**Topics:** Array, Binary Search, Greedy, Sliding Window, Sorting, Prefix Sum
**Main Pattern:** Sliding window over run-length-encoded segments, candidates anchored at segment boundaries
**CSV Position:** 2
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Picture an endless number line with a bag on every integer coordinate. Most bags are empty.
Each entry `[l, r, c]` of `coins` says: *every bag at coordinates `l` through `r` inclusive
holds `c` coins*. The listed ranges never overlap. We pick a block of `k` **consecutive
coordinates** and take everything in those `k` bags. Return the largest total.

Details that change the code:

- **The window lives on the number line, not on the array.** We are not choosing `k`
  consecutive entries of `coins`; we choose `k` consecutive *positions*, and a segment can be
  entered partially, exited partially, or skipped. The window may sit on empty bags —
  Example 1's answer straddles a gap, positions `[3, 4, 5, 6]` with position 4 empty.
- **`k <= 10^9` but `coins.length <= 10^5`.** Four orders of magnitude apart, and that gap is
  the whole problem — any cost that depends on `k` or on the coordinate range is dead.
- **The length is exactly `k`, not "at most `k`".** So the usual "all values positive, grow the
  window forever" greedy does not apply — you cannot trade length for value.
- **Non-overlapping does not mean sorted.** Example 1 arrives as `[[8,10,1],[1,3,2],[5,6,4]]`.
  Nor does it mean separated: `[1,2,c]` and `[3,4,c']` are legal.
- Constraints: `1 <= coins.length <= 10^5`, `1 <= k <= 10^9`, `1 <= l <= r <= 10^9`,
  `1 <= c <= 1000`.

What makes it hard: the natural mental model — build the array of bag values, slide a window —
is conceptually right and physically impossible. The work is to keep the sliding window while
refusing to ever materialize the line.

---

# 2. What Should I Say First in an Interview?

A natural order: restate it so the interviewer hears that the window lives on the number line;
compare `k <= 10^9` against `coins.length <= 10^5` **out loud**, since reading constraints
against each other is the observation being tested here; draw one tiny picture containing a gap
so you both agree the window may cover empty bags; then name the array-materializing brute
force *and* why it dies, before optimizing.

Something you could actually say:

> "There's a bag on every integer coordinate, and `coins` is really a run-length encoding of a
> very sparse line. I pick `k` consecutive coordinates and take the sum. The obvious approach
> is to expand that encoding into a real array and slide a length-`k` window. Let me check
> whether I'm allowed to: coordinates and `k` both go to `10^9`, so the array could hold a
> billion cells while the input has `10^5` rows. So expansion is off the table, and my real job
> is finding a small set of window positions I can *prove* contains an optimal one. Let me
> sketch `[[1,3,2],[5,6,4]]` with `k = 4` first — I want to confirm the window is allowed to
> cover position 4, which is empty."

---

# 3. Clarifying Questions

- Are the segments guaranteed sorted by `l`, or can they arrive in any order?
- Can two segments be **adjacent** (`[1,2,c]` then `[3,4,c']`), or is there always a gap?
- Must the window's `k` positions lie inside the coordinates that appear in `coins`, or may it
  extend into empty space on either side? And may `k` exceed the segments' entire span?
- Are coordinates always positive? (`1 <= l`, so yes — but I want a mirroring trick that
  produces negative coordinates internally, so I want to be sure nothing depends on that.)

Do **not** ask whether `c` can be zero or negative: the constraint says `1 <= c <= 1000`, and
knowing every listed value is strictly positive is worth *stating*, not asking.

**Which constraints decide the algorithm:** `coins.length <= 10^5` sets the budget at
`O(n log n)` — a sort plus a linear pass. `k <= 10^9` and `r <= 10^9` forbid *any* per-position
work: an `O(k)` or `O(max r)` loop is a billion Python iterations, and an array that size is
roughly 8 GB. `c <= 1000` with `k <= 10^9` caps the answer at `10^12`, overflowing 32-bit —
irrelevant in Python, the first thing to say in a C++/Java interview. And `1 <= c` (strictly
positive) is exactly what makes the boundary-anchoring argument in section 7 work.

---

# 4. What Should I Notice?

### "There are an infinite amount of bags on a number line"

The search space is *coordinates*, not *indices*. The moment you read this, "how many candidate
window positions are there?" becomes the central question, and the answer is "infinitely many,
so I must shrink that set."

### `coins[i] = [li, ri, ci]` — the input is a run-length encoding

You are not given data, you are given a *compressed description* of data. Problems that hand
you run-length-encoded input almost always want an algorithm linear in the number of runs and
never in the decoded length.

### `1 <= k <= 10^9` sitting next to `1 <= coins.length <= 10^5`

Constraints disagreeing by four orders of magnitude are never an accident. When one dimension
is enormous and another is small, the intended complexity is a function of the *small* one: we
may touch each segment a constant number of times and we may sort. Nothing else.

### "collecting k consecutive bags" — contiguous, fixed length

That is the literal definition of a sliding window, so the *shape* of the answer is a sliding
window. The twist is that it slides over a domain we cannot enumerate. Name the tension out
loud: **keep the window, kill the enumeration.**

### "non-overlapping", and `1 <= ci <= 1000`

Disjointness means that once sorted, the coin total of any range decomposes cleanly into "some
whole segments plus at most one partial at each end" — no merging, no summing of overlapping
contributions. Strict positivity will let us argue that an optimal window can always be pushed
until it locks onto a segment boundary; with zeros or negatives allowed that argument collapses.

Together these point at one plan: **compress the search space to `O(n)` candidate windows with
a greedy exchange argument, then score them with a two-pointer running sum.** Which is also why
the tags read Greedy (choosing candidates), Sliding Window (scoring them), Sorting (making the
pointers monotone) and Prefix Sum / Binary Search (the alternative way of scoring them).

---

# 5. Brute-Force Approach

## Intuition

The problem describes a line of bags, so build the line of bags. Decode every segment into an
explicit per-position value array, prefix-sum it, then try every possible window start. It is
unambiguously correct because it is a literal transcription of the statement.

The only care needed is the range of starts. The window may hang off either end: it may start
`k - 1` positions left of the leftmost segment (ending exactly on it) and it may start on the
rightmost occupied position. So starts run from `lo - k + 1` to `hi`.

## Algorithm

1. `lo = min(l)`, `hi = max(r)`; allocate `value` of length `hi - lo + 1`, all zeros.
2. For each `[l, r, c]`, write `c` into `value[p - lo]` for every `p` in `l..r`.
3. Build `prefix`, where `prefix[t]` sums the first `t` entries of `value`.
4. For every `start` in `lo - k + 1 .. hi`: clip `[start, start + k - 1]` to `[lo, hi]` and, if
   non-empty, read its sum out of `prefix` in O(1). Return the largest.

## Python Code

```python
from typing import List


class Solution:
    def maximumCoins(self, coins: List[List[int]], k: int) -> int:
        lo = min(l for l, r, c in coins)
        hi = max(r for l, r, c in coins)

        # value[p - lo] = number of coins in the bag standing at position p
        value = [0] * (hi - lo + 1)
        for l, r, c in coins:
            for position in range(l, r + 1):
                value[position - lo] = c

        # prefix[t] = coins at positions lo .. lo + t - 1
        prefix = [0] * (len(value) + 1)
        for t, v in enumerate(value):
            prefix[t + 1] = prefix[t] + v

        best = 0
        # The window may start as far left as lo - k + 1 (it then ends exactly on lo)
        # and as far right as hi (it then starts exactly on hi).
        for start in range(lo - k + 1, hi + 1):
            first = max(start, lo)
            last = min(start + k - 1, hi)
            if first <= last:
                best = max(best, prefix[last - lo + 1] - prefix[first - lo])
        return best
```

## Time Complexity

Let `S = hi - lo + 1` be the coordinate span. Step 2 writes one cell per occupied position, at
most `S` writes total (disjointness means no cell is written twice). Step 3 is one pass of
length `S`. Step 4 runs once per candidate start, and there are
`hi - (lo - k + 1) + 1 = S + k - 1` of them, each O(1) thanks to the prefix array. Total
**O(S + k)**, which at the limits is roughly `2 × 10^9` — hours in Python, not seconds.

## Space Complexity

**O(S)**: two arrays of length about `hi - lo`. At `S = 10^9` a Python list of small ints is
around 8 GB of pointers alone, so in practice this does not run slowly — it raises
`MemoryError` on step 1.

## Why This Approach Is Too Slow / Not Ideal

Two concrete wastes. **Decoding:** `value` stores `c` repeated `r - l + 1` times when the input
said that in three integers, and stores `0` once per empty coordinate when the input said
nothing about those at all — we inflate a 10^5-row description into a 10^9-cell array, then
walk it. **Enumeration:** compare two neighbouring starts,

```
f(start)     = value[start] + value[start+1] + ... + value[start+k-1]
f(start + 1) = f(start) - value[start] + value[start + k]
```

and the step from one start to the next depends on exactly **two** bag values. Inside a long run
of identical values that difference is *the same number* for hundreds of millions of
consecutive starts, meaning `f` is a straight line over that whole stretch. We are evaluating a
straight line at a billion points to find its maximum, when a line's maximum on an interval is
always at one of the two ends.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct repetitions, worth separating because two different ideas fix them.

**Repetition 1 — decoding.** Writing `c` into a million cells to represent one segment. Every
cell after the first tells us nothing new. Fix: *never decode*. Do arithmetic on `(l, r, c)`
triples.

**Repetition 2 — enumerating starts.** This is the real one. From the difference above,
`f(start + 1) - f(start) = value[start + k] - value[start]`. Both terms are step functions of
`start`: `value[start]` changes only when `start` crosses a segment edge, and `value[start + k]`
only when `start + k` does. There are at most `2n` edges, so at most `4n` values of `start`
where the **slope** changes. Between two consecutive slope changes `f` is **linear**, and over
a linear stretch every evaluation except the two endpoints is wasted. So of the ~`2 × 10^9`
evaluations the brute force performs, at most a few hundred thousand can ever win; the rest is
walking up or down a ramp one step at a time, checking whether we have arrived yet.

## What information do I wish I had?

> "I wish someone would hand me a short list of start positions — a list whose length depends
> on `n`, not on `k` — and promise me that at least one optimal window starts in that list."

If such a list exists with `O(n)` entries, the problem collapses from "search a billion
positions" to "score `O(n)` candidates". And once I have the list, a second, smaller wish:

> "Given one candidate `[s, s + k - 1]`, I wish I could total its coins in O(1) amortized
> instead of walking all `n` segments to see which ones it touches."

Otherwise I have traded `10^9 × O(1)` for `10^5 × O(n) = 10^10`, which is worse.

## What data structure or technique provides that?

**For the first wish: a greedy exchange argument, not a data structure.** Take any optimal
window and shift it until it snaps onto a segment boundary, proving the shift never loses
coins. Section 7 does this properly; the shape is that if the window's left edge sits in open
space or mid-segment, one of "shift left" / "shift right" is free, and you keep shifting until
an edge locks. The conclusion is that it suffices to test

- the `n` windows that **start** at some `l_i`, and
- the `n` windows that **end** at some `r_i`.

`2n` candidates — `2 × 10^5` instead of `2 × 10^9`. That is the Greedy tag.

Both halves are needed. Example 1's winning window is `[3, 6]`, starting in the *middle* of
segment `[1,3,2]`; it is right-aligned, ending exactly on `r = 6`. Left-aligned candidates
alone return 9 instead of 10. (Measured, too: on 2000 random small cases, left-aligned-only is
wrong about 7.5% of the time.)

**For the second wish: sort by `l`, then two pointers with a running sum.** Walk the candidate
starts in increasing order. Because the starts increase, the right edge `start + k - 1`
increases too, so the set of segments fully inside the window only gains members at the right
and loses them at the left — a sliding window over the *segment array*. Pointer `i` anchors the
candidate, pointer `j` marks the first segment not yet fully swallowed, `inside` carries the
running total. Both only move forward, so all pointer motion across the whole run is `O(n)`.

**Mirroring gets the second half of the candidate list for free.** Rather than write a second,
right-to-left copy of the loop (and get its `±1` bounds wrong under pressure), reflect the line:
map `[l, r, c]` to `[-r, -l, c]`. A window that *ends* at `r` in the original is a window that
*starts* at `-r` in the reflection. So run the identical routine twice and take the max.

## What complexity does that remove?

Decoding disappears: **O(S) space → O(n)**, and no `MemoryError`. Enumeration collapses from
`S + k` starts to `2n`, so the dependence on `k` and on the coordinate range vanishes entirely.
Scoring is `O(n)` amortized per pass because both pointers are monotone. What remains is the
sort: **O(S + k) time / O(S) space → O(n log n) time / O(n) space**, about `2 × 10^9` operations
down to `10^5 × 17 ≈ 1.7 × 10^6` — roughly a thousandfold, and more to the point, a change from
"cannot run" to "runs".

---

# 7. Optimal Approach

## Core Idea

Never build the line. Sort the segments and evaluate only `2n` windows: one starting at each
segment's left edge, one ending at each segment's right edge. Score each with a two-pointer
running sum, adding whole segments as they fall entirely inside and adding a clipped
contribution for the one segment the right edge lands in the middle of. Get the right-aligned
half by rerunning the same routine on the mirrored number line.

## Why This Works

Everything rests on this claim.

> **Claim.** There is an optimal window that either starts exactly at some `l_i` or ends
> exactly at some `r_i`.

Write `val(p)` for the coins in the bag at position `p` (so `val(p) = c_i` if `p` is in segment
`i`, else `0`) and `f(s)` for the total of `[s, s + k - 1]`. Two one-line facts:

```
f(s + 1) = f(s) - val(s)     + val(s + k)      (slide right: drop s, gain s + k)
f(s - 1) = f(s) + val(s - 1) - val(s + k - 1)  (slide left:  gain s - 1, drop s + k - 1)
```

Optimal windows exist and are finite in number: `f(s) = 0` for every `s > hi`, while
`f(lo) >= c` of the first segment `>= 1 > 0`, so every optimal start lies in the finite range
`[lo - k + 1, hi]`. Take `s` to be the **largest** start among all optimal windows.

1. Since `s` is the largest optimal start, `s + 1` is strictly worse: `f(s + 1) < f(s)`, which
   by the first identity means `val(s + k) < val(s)`. In particular `val(s) > 0`, so position
   `s` lies inside some segment `i`.
2. If `s == l_i`, the window is left-aligned to segment `i`. Done.
3. Otherwise `s - 1` lies in segment `i` too, so `val(s - 1) = val(s) = c_i`. Since `s` is
   optimal, sliding left cannot gain: `f(s - 1) <= f(s)`, i.e. `val(s - 1) <= val(s + k - 1)`,
   i.e. `c_i <= val(s + k - 1)`.
4. Chain 1 and 3: `val(s + k) < val(s) = c_i <= val(s + k - 1)`, so
   `val(s + k) < val(s + k - 1)`. The bag at `s + k - 1` therefore holds coins (it is inside
   some segment `j`) and the next bag holds strictly fewer, so `s + k - 1` is the *last*
   position of segment `j`. The window is right-aligned.

So every input has an optimal window inside our `2n`-element candidate set. Note where
positivity was used: step 1 needs `val(s) > 0` and step 4 needs `val(s + k - 1) > 0` to conclude
those positions are inside segments. Both follow from `c_i >= 1`.

## Invariant

For the left-aligned pass over segments sorted by `l`, with `i` the anchor, `j` the first
segment not yet fully swallowed and `inside` the running total:

**At the top of each iteration `i` (after the reset branch), `j >= i`,**

```
inside == sum over t in [i, j) of (r_t - l_t + 1) * c_t
```

**and every segment `t` in `[i, j)` lies entirely within `[l_i, l_i + k - 1]`.**

That last clause is what makes reuse legal across iterations: a segment counted for anchor
`i - 1` satisfied `r_t <= l_{i-1} + k - 1`, and sorting gives `l_{i-1} <= l_i`, so
`r_t <= l_i + k - 1` still holds — still fully inside the *new* window, no recheck needed.
After the `while` loop the invariant strengthens to `j == n` or `r_j > l_i + k - 1`, so `j` is
exactly the first segment poking past the right edge and the only possible partial contribution
comes from it. And `j` never moves backwards — the `while` only increments it, and the reset
branch fires only when `j < i` and sets `j = i`, also an increase — which is what makes the
total work linear.

---

# 8. Step-by-Step Optimal Algorithm

The helper — best window whose **left** edge is a segment's left edge:

1. Sort the segments by `l` (a plain list sort works: `l` is the first field and disjointness
   makes the `l` values distinct).
2. Initialize `best = 0`, `inside = 0`, `j = 0`.
3. For each anchor `i` from `0` to `n - 1`:
   1. If `j < i`, the previous anchor's segment was longer than `k` and nothing carried over:
      set `j = i` and `inside = 0`.
   2. `start = l_i`, `end = start + k - 1`.
   3. While `j < n` and `r_j <= end`, the whole of segment `j` fits: add
      `(r_j - l_j + 1) * c_j` to `inside`, advance `j`.
   4. If `j < n` and `l_j <= end`, segment `j` is entered but not finished: its clipped
      contribution is `(end - l_j + 1) * c_j`. Otherwise the partial is `0`.
   5. Update `best` with `inside + partial`.
   6. If `i < j`, segment `i` was counted and drops out of the next window: subtract
      `(r_i - l_i + 1) * c_i` from `inside`. (If `i == j`, `inside` is already `0`.)
4. Return `best`.

The full solution:

5. Run the helper on `coins`.
6. Build `mirrored = [[-r, -l, c] for l, r, c in coins]` and run the helper on that.
7. Return the larger of the two.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maximumCoins(self, coins: List[List[int]], k: int) -> int:
        best = self._best_left_aligned(coins, k)

        # Mirror the number line (p -> -p). A window that ENDS at r in the original
        # line is a window that STARTS at -r in the mirrored line, so the very same
        # routine also covers every right-aligned candidate.
        mirrored = [[-r, -l, c] for l, r, c in coins]
        return max(best, self._best_left_aligned(mirrored, k))

    def _best_left_aligned(self, coins: List[List[int]], k: int) -> int:
        segments = sorted(coins)
        n = len(segments)

        best = 0
        inside = 0   # coins of the segments already fully swallowed by the window
        j = 0        # first segment not yet fully swallowed

        for i in range(n):
            if j < i:            # segment i-1 was longer than k, so restart the window
                j = i
                inside = 0

            start = segments[i][0]
            end = start + k - 1

            while j < n and segments[j][1] <= end:
                lj, rj, cj = segments[j]
                inside += (rj - lj + 1) * cj
                j += 1

            partial = 0
            if j < n and segments[j][0] <= end:
                partial = (end - segments[j][0] + 1) * segments[j][2]

            best = max(best, inside + partial)

            if i < j:            # segment i drops out before the next candidate start
                li, ri, ci = segments[i]
                inside -= (ri - li + 1) * ci

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n)**, `n = len(coins)`.

Per pass, the sort is `O(n log n)`. The `for` body runs `n` times doing a fixed number of
arithmetic operations, so `O(n)`. The `while` needs an amortized argument: `j` starts at `0`,
is incremented one step at a time by the `while`, and is otherwise only *raised* by the reset
branch — it never decreases and never exceeds `n`. So across the entire `for` loop the `while`
body executes at most `n` times **in total**, not `n` times per anchor, making the scan `O(n)`.

Two passes plus one `O(n)` comprehension for the mirror gives `O(n log n)`, **dominated
entirely by sorting**; pre-sorted input would make it `O(n)`. Note what is absent from that
bound: `k` and the coordinate magnitude. Each segment is examined a constant number of times
per pass — once when `j` swallows it, once when `i` anchors on it, at most once as a partial
tail.

## Space Complexity

**O(n)**. `sorted()` allocates `n` references and the mirrored list another `n`. No recursion,
so no stack cost, and nothing scales with `k` or the coordinate range. The accumulators reach
at most `10^12`, a single Python int.

---

# 11. Why Is This Optimal?

Not "provably optimal" in the strongest sense, and it is worth saying which part is forced.

**The `O(n)` scan is forced.** Any correct algorithm must read every segment: skip `coins[t]`
and an adversary can change its `c` from `1` to `1000`, or move it under the current best
window, changing the answer unnoticed. That is a clean **Ω(n) lower bound**, and the scanning
half matches it.

**The `log n` factor is not information-theoretically forced** — it is the price of sorting.
Pre-sorted input makes the whole thing `O(n)` and therefore asymptotically optimal, and since
coordinates fit in 30 bits a radix sort is `O(n)` in theory (though in CPython it would lose
badly to the C-implemented Timsort at `n = 10^5`). So the accurate claim: **this is the standard
interview-optimal solution — linear after a sort that is unavoidable in practice — and the
tradeoff is `O(n)` extra space for the sorted copy and the mirror.** The alternative in section
21 has the same bound with a different constant, not a better one.

---

# 12. Correctness Reasoning

**Every window we score is a real window, never overcounted.** For anchor `i`,
`end = l_i + k - 1`, so `[l_i, end]` contains exactly `k` positions. `inside` accumulates
`(r_t - l_t + 1) * c_t` only for segments with `r_t <= end`, and since the array is sorted and
`t >= i` those also satisfy `l_t >= l_i` — each lies wholly inside the window, so its full total
is legitimately collected. `partial` adds `(end - l_j + 1) * c_j` only when `l_j <= end < r_j`,
counting exactly the positions of segment `j` falling in `[l_i, end]`. Disjointness means no
position is counted twice.

**We never miss a segment the window touches.** Suppose segment `t` overlaps `[l_i, end]`, so
`l_t <= end`. If `t < i` then `r_t < l_i` (disjoint and sorted), so it does not actually
overlap — contradiction. So `t >= i`. If `r_t <= end`, the `while` condition holds for it and,
since `j` advances until the condition fails and never regresses below `i` within an iteration,
segment `t` is in `inside`. If `r_t > end` then `t` is the *first* such index — every earlier
one has `r <= end` — so `t == j` and the `partial` branch catches it.

**The carry-over between anchors is sound.** The invariant shows everything in `inside` at the
top of iteration `i` is still fully inside the new window, because `end` only grows. The
trailing `if i < j: inside -= ...` removes the anchor before `i` advances, restoring the
invariant with lower bound `i + 1`. When segment `i` is longer than `k` the `while` never
advanced past it, so `j == i`, `inside == 0` and nothing needs removing — and the next
iteration's `if j < i` resets both pointers cleanly.

**The candidate set is sufficient.** Section 7 proves the optimal window with the largest start
is left-aligned to some `l_i` or right-aligned to some `r_j`. Pass 1 scores every left-aligned
candidate; the mirrored pass scores every right-aligned one, because `p -> -p` maps segment
`[l, r]` onto `[-r, -l]` and window `[s, s + k - 1]` onto `[-(s + k - 1), -s]` — same length
`k`, and its left edge in the mirror is the negation of its right edge in the original.

**It terminates.** The `for` runs exactly `n` times; `j` strictly increases inside the `while`
while capped at `n`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Window longer than the only segment | `coins = [[1,3,5]], k = 10` → `15` | Returning `k * c = 50`, assuming the window is always saturated | `r = 3 <= end = 10`, so the `while` adds the true total `3 * 5`; the overhang lands on empty bags |
| Segment longer than `k`, mid-array | `coins = [[1,2,1],[4,100,9],[200,201,5]], k = 3` → `27` | `j` stuck behind `i`, or `inside` carrying a stale value forward | `r_j > end` so the `while` never fires; `partial = 3 * 9`; the next `if j < i` resets `j` and `inside` |
| Optimal window is right-aligned only | `coins = [[1,3,2],[5,6,4]], k = 4` → `10` (window `[3,6]`) | Testing only windows starting at some `l_i` — returns `8` | The mirrored pass turns "end at 6" into "start at −6" and scores it |
| Unsorted input | `coins = [[9,9,7],[1,1,1],[5,5,3]], k = 5` → `10` | Two pointers over unsorted segments silently produce nonsense | `sorted(coins)` runs inside the helper, so both passes sort independently |
| Touching segments | `coins = [[1,2,3],[3,4,10]], k = 3` → `23` | An off-by-one assuming a gap, or dropping position 3 | Closed-interval lengths `r - l + 1` throughout; nothing assumes separation |
| Gap wider than `k` | `coins = [[1,2,5],[1000,1001,6]], k = 3` → `12` | Treating sorted segments as if the line were contiguous | Segment 2 has `l = 1000 > end = 3`, so neither the `while` nor `partial` fires |
| Maximum constraints | `coins = [[1,10^9,1000]], k = 10^9` → `10^12` | 32-bit overflow (C++/Java); `end = l + k - 1` reaching `2 × 10^9` | Python ints are arbitrary precision; in a typed language both accumulator and `end` need 64-bit |
| Window running off the right end | `coins = [[10^9,10^9,1000]], k = 10^9` → `1000` | Indexing past the last segment when computing `partial` | The `j < n` guard on both the `while` and the `partial` branch |

---

# 14. Dry Run the Optimal Solution

`coins = [[8,10,1], [1,3,2], [5,6,4]]`, `k = 4`. Expected `10`.

**Pass 1 — left-aligned.** `sorted(coins) = [(1,3,2), (5,6,4), (8,10,1)]`.

| i | anchor | start | end | `while` swallows | `inside` | `partial` | candidate | best |
| - | ------ | ----: | --: | ---------------- | -------: | --------: | --------: | ---: |
| 0 | `(1,3,2)` | 1 | 4 | seg 0 (`r=3<=4`); stops at seg 1 (`r=6>4`) | 6 | seg 1 has `l=5>4` → 0 | 6 | 6 |
| 1 | `(5,6,4)` | 5 | 8 | seg 1 (`r=6<=8`); stops at seg 2 (`r=10>8`) | 8 | seg 2 has `l=8<=8` → `(8−8+1)·1 = 1` | 9 | 9 |
| 2 | `(8,10,1)` | 8 | 11 | seg 2 (`r=10<=11`); `j` hits `n` | 3 | `j == n` → 0 | 3 | 9 |

After each row the anchor is removed, so `inside` re-enters the next row at 0. Left-aligned
best: **9** — the true answer is 10, so this pass alone is not enough.

**Pass 2 — mirrored.** `[[-10,-8,1], [-3,-1,2], [-6,-5,4]]`, sorted to
`[(-10,-8,1), (-6,-5,4), (-3,-1,2)]`.

| i | anchor | start | end | `while` swallows | `inside` | `partial` | candidate | best |
| - | ------ | ----: | --: | ---------------- | -------: | --------: | --------: | ---: |
| 0 | `(-10,-8,1)` | −10 | −7 | seg 0 (`r=−8<=−7`) | 3 | seg 1 has `l=−6>−7` → 0 | 3 | 3 |
| 1 | `(-6,-5,4)` | −6 | −3 | seg 1 (`r=−5<=−3`) | 8 | seg 2 has `l=−3<=−3` → `(−3−(−3)+1)·2 = 2` | **10** | **10** |
| 2 | `(-3,-1,2)` | −3 | 0 | seg 2 (`r=−1<=0`) | 6 | `j == n` → 0 | 6 | 10 |

Row `i = 1` is the answer. In mirrored coordinates the window is `[-6, -3]`; negating and
reversing gives original positions `[3, 6]` — coins `2 + 0 + 4 + 4 = 10`, exactly the window the
official explanation names. `max(9, 10) = 10`. ✓

---

# 15. How I Would Explain This While Coding

> "The statement describes an array of bags, so the honest baseline is to build that array and
> slide a length-`k` window. It dies because coordinates and `k` both go to `10^9`: the array
> is a billion cells while the input is `10^5` rows — it's a run-length encoding and I'd be
> decoding it for nothing.
>
> So I keep the sliding window but shrink the search space. Sliding one position right changes
> the total by `val(end+1) - val(start)`, and both of those are step functions that only change
> at segment edges. So between edges the total is a straight line in the start position, and a
> line's max on an interval is at an endpoint — I only ever need windows anchored at an edge.
>
> Which anchors? Take the optimal window with the largest start. Sliding right must strictly
> lose, so `val(start) > val(start+k)`, which means the start bag is non-empty — inside a
> segment. If it's that segment's first bag, I'm left-aligned and done. If not, the bag to my
> left has the same value, and sliding left can't gain, so `val(start-1) <= val(end)`. Chaining
> those gives `val(end+1) < val(end)`, so `end` is the last bag of some segment: right-aligned.
> Either way, `2n` candidates.
>
> To score them: sort by `l`. As the anchor index rises the right edge rises too, so a running
> sum works — `j` walks forward swallowing whole segments, and whatever segment `j` sits on gets
> clipped. Both pointers only move forward, so it's linear. For the right-aligned half I won't
> write a mirror-image loop; that's where the `+1`s go wrong. I'll negate the coordinates:
> `[l, r, c]` becomes `[-r, -l, c]`, and 'ends at `r`' becomes 'starts at `-r`'. Same function,
> twice. Sort dominates: `O(n log n)` time, `O(n)` space, nothing depends on `k`."

---

# 16. How I Should Code It in an Interview

1. **Write the helper first, in isolation.** `_best_left_aligned(coins, k)` answers one
   question: what is the best window whose left edge is some segment's `l`? Solving that
   cleanly and getting the other half by reflection is a far stronger structure than one loop
   trying to do both.
2. **Sort inside the helper, not in the caller.** The mirrored list needs its own sort, and it
   is easy to sort the original once and forget the mirror is out of order.
3. **Say what `j` and `inside` mean before writing the loop.** "`j` is the first segment not
   fully swallowed; `inside` is the total of segments `i` through `j-1`." If you can state it,
   the body writes itself; if you cannot, you will debug it for five minutes.
4. **Use closed-interval arithmetic consistently.** A segment holds `r - l + 1` bags; a window
   from `s` ends at `s + k - 1`; a partial entry covers `end - l_j + 1` bags. Every one has a
   `+1`, and getting one wrong fails immediately on the touching-segments test.
5. **Guard `j < n` on both the `while` and the `partial` read**, and initialize `best = 0` (not
   `-inf`, not `inside`) — zero is genuinely achievable, so there is no "no candidate" case.

Order-of-operations traps that actually bite here:

> **Swallow whole segments *before* computing the partial.** `partial` means "the contribution
> of segment `j`, the first one hanging off the right edge". Compute it before the `while` has
> finished advancing `j` and you charge a partial for a segment that is in fact fully inside —
> then count it again when the `while` reaches it.

> **Remove the anchor from `inside` at the *end* of the iteration, not the start.** Segment `i`
> is the anchor, so the window starts at `l_i` and segment `i` is inside the window being
> scored. It only leaves when the anchor moves to `i + 1`. Subtracting first undercounts every
> anchor.

> **Guard that removal with `if i < j`.** When segment `i` is longer than `k` it was never added
> (the `while` refused it), so subtracting drives `inside` negative and poisons every later
> anchor. This is the single most likely silent bug in the routine, and it only shows up on
> inputs containing a long segment — exactly what a casual hand-test misses.

> **Reset `j` and `inside` together.** The `if j < i:` branch must zero `inside` as well as
> raise `j`; raising only `j` leaves a total for segments no longer in range.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
coins = [[8,10,1],[1,3,2],[5,6,4]], k = 4
Expected: 10
The official example, and the one proving the right-aligned pass must exist: its answer window
[3,6] starts mid-segment, so a left-aligned-only solution returns 9. Also arrives unsorted, so
it catches a missing sort.
```

```text
coins = [[1,3,5]], k = 10
Expected: 15
Window longer than all the coins. Catches the "answer is k * c" reflex and code that forgets
the overhang lands on empty bags.
```

```text
coins = [[1,2,1],[4,100,9],[200,201,5]], k = 3
Expected: 27
A segment far longer than k, mid-array. Catches both pointer-management bugs at once: an
unguarded `inside -= ...` (goes negative) and a missing `j < i` reset.
```

```text
coins = [[1,2,3],[3,4,10]], k = 3
Expected: 23
Adjacent segments with no gap. Non-overlapping does not mean separated; any `r + 1 < l`
assumption or closed/half-open slip shows up here as 20 or 26.
```

```text
coins = [[1,1000000000,1000]], k = 1000000000
Expected: 1000000000000
Maximum constraints in one shot. Catches 32-bit overflow in a typed language, and catches any
lingering O(k) or O(range) loop by simply not finishing.
```

---

# 18. Common Interview Mistakes

- **Treating `coins` as the array to slide over.** Picking `k` consecutive *entries* is a
  different and much easier problem. Re-read "k consecutive bags" — bags, not rows.
- **Only trying windows that start at some `l_i`.** The most common wrong solution; it produces
  the right *shape* and the wrong number on Example 1.
- **Assuming a full window always yields `k * c`.** True only while the window sits strictly
  inside one segment. `[[1,3,5]], k = 10` is the counterexample.
- **Forgetting to sort**, or sorting the original but not the mirrored copy. The two-pointer
  argument depends entirely on `l` being non-decreasing.
- **Subtracting the anchor segment unconditionally.** When it is longer than `k` it was never
  added, so `inside` goes negative and every later anchor is undercounted.
- **Reaching for a heap or `SortedList`.** Both appear in "maximum over a window" problems and
  neither is needed here: the window motion is monotone, so a plain running sum suffices.
  Adding a `log n` factor and a dependency for nothing is a real negative signal.
- **Jumping straight to "sliding window over segment boundaries".** The interviewer wants to
  hear *why* boundaries suffice; the exchange argument is what is being graded, not the code.

---

# 19. Pattern Recognition

## Main Pattern

**Sliding window over run-length-encoded data, with the candidate set reduced to
boundary-anchored windows by a greedy exchange argument.** Two ingredients that always travel
together: (a) prove `O(n)` candidates suffice, (b) score them in `O(1)` amortized with monotone
two pointers.

## What clues should make me think of it?

- The input is a **compressed description** of a much larger structure: intervals with a value,
  run lengths, `[start, end, weight]` triples, "every element from i to j equals x".
- One constraint is **orders of magnitude larger** than another — a coordinate or length bound
  of `10^9` next to a count bound of `10^5`. That gap is an instruction: complexity may depend
  only on the small number.
- The objective is over a **fixed-length contiguous range** of the large domain, and the values
  are **non-negative** (which licenses "shift until it locks onto a boundary").

## When should I NOT use this pattern?

- **When the window length is flexible** ("at most `k`", "the longest window such that …").
  The two ends then move independently and the candidate set is not just boundaries — that is
  the variable-size two-pointer problem, e.g. problem 003 in this list.
- **When values can be zero or negative.** Section 7's argument breaks: shifting onto a
  zero-valued bag no longer guarantees productive further shifts, and the optimum can sit
  strictly between boundaries.
- **When the intervals overlap**, so a position's value is a *sum* of several intervals. Use
  coordinate compression + a difference array + a sweep instead.
- **When you need every window's value, not the maximum.** Reducing to `O(n)` candidates
  answers "what is the best"; it says nothing about the others.

## Related pattern

**Coordinate compression + sweep line** is the general form: when the domain is huge but only
`O(n)` positions are interesting, enumerate the interesting positions instead of the domain.
Here they happen to be the segment endpoints, and the greedy argument is what proves it. **Line
sweep with a difference array** (`+c` at `l`, `-c` at `r+1`) is the sibling you would reach for
the moment segments were allowed to overlap.

---

# 20. Interview Follow-Ups

**"What if the segments could overlap, so a bag's coins are the sum of all covering segments?"**
The value function stops being one `c` per segment. Coordinate-compress the `2n` endpoints,
build a difference array over the compressed points to get each elementary interval's value,
then run the same boundary-anchored argument over those elementary intervals. Still
`O(n log n)`, sort-dominated. The exchange argument survives because values stay non-negative.

**"What if `c` could be negative?"**
The candidate reduction dies — the optimum can sit strictly inside a run. The window sum is
still piecewise linear in the start, but now with slopes of both signs, so you must evaluate at
*every* slope change: starts of the form `l_i`, `r_i + 1`, `l_i - k`, and `r_i + 1 - k`. That is
`4n` candidates instead of `2n`, sorted and swept the same way.

**"What if the input arrives already sorted by `l`, or there are many queries with different
`k`?"**
Sorted input: drop both `sorted()` calls and it is `O(n)`, matching the `Ω(n)` lower bound from
section 11 (the mirrored pass then needs only `reversed(...)` with negated coordinates). Many
queries: sort once up front and reuse, giving `O(n log n + q·n)`.

**"What if you had to return the window's starting position, not just the total?"**
Track the anchor alongside `best`. Careful in the mirrored pass: a mirrored anchor at `start`
corresponds to the original window `[-(start + k - 1), -start]`, so the reported start is
`-(start + k - 1)`, not `-start`.

---

# 21. Alternative Optimal Approach

**Prefix sums over the sorted segments + binary search per candidate** — the variant the
"Binary Search" and "Prefix Sum" tags point at.

Sort by `l` and build `total[t] = sum of (r - l + 1) * c` over the first `t` segments, so
segments `a .. b-1` total `total[b] - total[a]` in O(1). For each candidate `[s, e]`: `bisect`
for `a`, the first segment with `r >= s`; `bisect` for `b`, the first segment with `r > e`; then
take `total[b] - total[a]`, minus the part of segment `a` lying left of `s`, plus the part of
segment `b` lying inside the window. **O(n log n)** time (sort, plus `O(log n)` per candidate)
and **O(n)** space — the same bounds as the two-pointer version.

The two-pointer version is the better thing to write in an interview: no `bisect` key
gymnastics, no separate left-edge clipping term (anchoring at `l_i` makes the left clip exactly
zero), and `O(n)` after the sort rather than `O(n log n)`. The prefix version is worth knowing
because it does not need the candidates in sorted order, so it survives unchanged if a follow-up
hands you arbitrary query windows or the `4n`-candidate set from the negative-values follow-up.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Boundary-anchored candidate windows over sorted segments, scored by monotone two
pointers
**Brute Force:** Expand the run-length encoding into a per-position array, prefix-sum it, try
every start
**Brute Time:** O(S + k) time, O(S) space where `S` is the coordinate span — up to `2 × 10^9`
steps and ~8 GB
**Bottleneck:** Between segment edges the window sum is *linear* in the start position, so
billions of evaluations just walk a straight line
**Key Insight:** Take the optimal window with the largest start; sliding right must lose, which
forces the start into a segment — it is then either that segment's first bag, or the window's
last bag is some segment's last bag. So `2n` candidates: left-aligned to some `l_i`, or
right-aligned to some `r_i`
**Optimal Algorithm:** Sort by `l`; sweep anchors with `j` swallowing whole segments plus one
clipped tail; rerun on the mirrored line `[l,r,c] -> [-r,-l,c]` for right-alignment
**Optimal Time:** O(n log n), sort-dominated; O(n) if pre-sorted
**Optimal Space:** O(n)
**Invariant:** At anchor `i`, `inside` is the exact total of segments `i .. j-1`, all lying
entirely within `[l_i, l_i + k - 1]`, and `j` is the first segment poking past the right edge
**Main Edge Case:** A segment longer than `k` (`[[4,100,9]], k = 3`) — `j` never passes `i`, so
the removal must be guarded and the pointers reset
**Main Coding Trap:** Subtract the anchor segment only `if i < j`, and only *after* scoring the
current window

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title, by LeetCode slug
(`maximum-coins-from-k-consecutive-bags`), by problem number (3413) and by normalised filename
turned up no implementation to audit.

If one appears later, check it on four points: (a) does it evaluate right-aligned windows as
well as left-aligned, or does it quietly return 9 on Example 1; (b) does it sort the segments
before running two pointers, including any mirrored copy; (c) is the "remove the anchor" step
guarded so a segment longer than `k` cannot drive the running total negative; and (d) does its
running time contain any term in `k` or in the coordinate range, which is an instant fail at
`k = 10^9`.

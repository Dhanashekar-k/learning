# Find K Closest Elements

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/find-k-closest-elements
**Topics:** Array, Two Pointers, Binary Search, Sliding Window, Sorting, Heap (Priority Queue)
**Main Pattern:** Binary search for the LEFT endpoint of a fixed-width window on a sorted array
**CSV Position:** 167
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an array `arr` that is **already sorted ascending**, a count `k`, and a
reference value `x`. We must return the `k` entries of `arr` that are closest to `x`, and the
returned list itself must come back in ascending order.

"Closest" is defined precisely, and the definition is the part people skim:

> `a` beats `b` if `|a - x| < |b - x|`, **or** if `|a - x| == |b - x|` and `a < b`.

So the ordering is by distance first, and **ties are broken toward the smaller value**. That
second clause is not decoration — it is the difference between returning `[1]` and `[3]` for
`arr = [1, 3], k = 1, x = 2`, and it is what forces one specific comparison operator later.

Details that matter:

- `x` is **not** required to be an element of `arr`, and it is not required to lie inside
  `[arr[0], arr[-1]]`. Example 2 uses `x = -1` against an array starting at `1`, so the answer
  is simply the leftmost block.
- `arr` may contain **duplicates** (example 2 has two `1`s), and duplicates are interchangeable
  — the output is a list of values, not indices, so equal values never need a tie-break of
  their own.
- `k` is guaranteed to satisfy `1 <= k <= len(arr)`, so there is always an answer and `k = n`
  is legal (return everything).
- Constraints: `1 <= k <= arr.length <= 10^4`, `-10^4 <= arr[i], x <= 10^4`, `arr` sorted
  ascending.

What actually makes this hard: the naive framing is "score every element and pick the best
`k`", which throws away the single most valuable thing you were given — that `arr` is sorted.
The real work of the problem is realising that sortedness turns "pick `k` scattered elements"
into "pick one contiguous block of width `k`", and then locating that block's left edge
without scanning.

---

# 2. What Should I Say First in an Interview?

A natural opening sequence:

1. Restate it, and say out loud that the input is **already sorted** — signalling you noticed
   the free structure.
2. Read the tie-break rule back to the interviewer, because it is easy to get wrong and it is
   clearly there on purpose.
3. Check the two shapes that break naive code: `x` outside the array's range, and `k == n`.
4. Give the honest baseline, then say what you want to exploit.

Something you could actually say:

> "So `arr` is sorted, and I want the `k` values nearest to `x`, returned in sorted order.
> Ties go to the smaller value — so with `[1, 3]`, `k = 1`, `x = 2`, both are distance 1 and I
> return `[1]`, not `[3]`. The dumb version is to score all `n` elements by distance and take
> the best `k`, which is O(n log n) and completely ignores that the array is sorted. But
> because it's sorted, I think the answer has to be a contiguous run of `k` elements — if I
> ever skipped an element between two chosen ones, the skipped one would be at least as close
> as one of my endpoints. If that holds, the whole problem collapses to 'which of the
> `n - k + 1` windows do I want', and I can binary search for that."

That last sentence is the answer to the problem, stated as a conjecture you are about to
justify. That is exactly the shape an interviewer wants.

---

# 3. Clarifying Questions

Genuinely open here (the statement does not settle these):

- **Is `x` guaranteed to appear in `arr`?** No — and the algorithm must not assume it does.
  Any solution that starts with "find `x`'s index" has to handle the not-found case.
- **May `x` fall outside `[arr[0], arr[-1]]`?** Yes. This is the case that breaks
  "expand outward from `x`'s position" implementations that assume both sides exist.
- **Am I allowed to mutate `arr`, or must it be left intact?** Matters if I reach for a sort.
- **Is O(n) acceptable, or do you want better than linear?** Worth asking explicitly: there is
  an O(n − k) two-pointer answer and an O(log(n − k) + k) binary-search answer, and knowing
  which one is wanted tells me how much machinery to write.
- **If several values are equal, does it matter which index I take?** No, since the output is
  values — but confirming this saves me from writing index bookkeeping I do not need.

Do **not** ask "is the array sorted" (the first word of the statement says so) or "can `k` be
zero" (the constraint says `k >= 1`). Asking those signals you did not read.

**Which constraints decide the algorithm.** `n <= 10^4` is small enough that even the
O(n log n) sort passes the judge — so the constraints are *not* what forces the good solution
here; the word "sorted" is. That is worth saying out loud, because it shows you can tell the
difference between "fast enough" and "the intended answer". The value bound `|arr[i]|, |x| <= 10^4`
means `arr[i] + arr[j]` never exceeds `2 * 10^4` in magnitude, so the signed comparison used
below has no overflow concerns even in a fixed-width language. Finally, the output has size
`k`, so nothing can beat Ω(k) — the only part open to optimisation is *locating* the answer.

---

# 4. What Should I Notice?

### "Given a **sorted** integer array"

Sortedness is never mentioned for free. It buys two distinct things here, and it is worth
separating them:

1. **The answer is contiguous.** Distance to a fixed point `x` is a V-shaped function of
   position along a sorted array: it decreases until you pass `x`, then increases. The `k`
   smallest values of a V-shaped sequence form one unbroken run. (Proved in section 6.)
2. **You can binary search.** Any monotone predicate over indices can be resolved in
   O(log n) probes.

Clue 1 is the insight; clue 2 is the tool. Most people find clue 2 first and then flounder
because they have not established clue 1.

### "the `k` closest integers" — a fixed count, not a threshold

The answer's **size is known in advance**. That is what makes a fixed-width sliding window the
right mental model instead of a grow/shrink window. There are exactly `n - k + 1` candidate
windows, indexed by their left endpoint, so the search space is one-dimensional: choose an
integer in `[0, n - k]`.

### "The result should also be sorted in ascending order"

A contiguous slice of a sorted array is already sorted, so this requirement costs nothing —
`arr[lo:lo + k]` needs no post-sort. If you had instead collected the `k` closest via a heap
keyed on distance, you *would* have to sort at the end. Small detail, but it is a hint that
the intended answer is a slice.

### The tie-break "`|a - x| == |b - x|` and `a < b`"

This tells you the comparison you write must break ties toward the **left**. In a binary
search over the left endpoint, that means the "move right" test must be **strict** — a tie
must not trigger a rightward move. One character (`>` vs `>=`) decides whether
`arr = [1, 2, 3, 4, 5], k = 2, x = 3` returns `[2, 3]` (correct) or `[3, 4]` (wrong).

### `1 <= k <= arr.length`

`k == n` is a legal input, and it makes the search range `[0, 0]` — a single candidate. Any
loop written as `while lo <= hi` or a range computed as `n - k - 1` will misbehave here. This
constraint is the reason to define the search interval as `[0, n - k]` **inclusive** and to
use a `while lo < hi` loop that is a no-op when the interval is a single point.

---

# 5. Brute-Force Approach

## Intuition

Take the definition of the problem completely literally. "The `k` closest integers" means:
find the closest one, take it out, find the closest of what remains, take it out, and repeat
`k` times. Score each candidate by exactly the pair the statement gives us — `(|a - x|, a)` —
and use tuple comparison so the tie-break is handled for free. Finally sort the `k` picks,
because they were collected in order of closeness, not order of value.

This uses nothing about the array being sorted. That is the point: it is the solution you
would write if `arr` had arrived shuffled.

## Algorithm

1. Keep a boolean array `used` of length `n`, all `False`, plus an empty list `chosen`.
2. Repeat `k` times:
   1. Scan all indices, skipping the used ones, keeping the index whose key
      `(abs(arr[i] - x), arr[i])` is smallest.
   2. Mark that index used and append its value to `chosen`.
3. Sort `chosen` ascending and return it.

## Python Code

```python
from typing import List


class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        n = len(arr)
        used = [False] * n
        chosen = []

        for _ in range(k):
            best = -1
            for i in range(n):
                if used[i]:
                    continue
                # (distance, value) is exactly the problem's ordering rule
                if best == -1 or (abs(arr[i] - x), arr[i]) < (abs(arr[best] - x), arr[best]):
                    best = i
            used[best] = True
            chosen.append(arr[best])

        chosen.sort()
        return chosen
```

## Time Complexity

The outer loop runs exactly `k` times. Each pass performs a full sweep of all `n` indices —
it does not shrink, because `used` entries are skipped but still visited. So the selection
phase costs `k * n` key comparisons, i.e. **O(n · k)**. The final `chosen.sort()` adds
O(k log k), which is dominated by `n · k` whenever `k <= n`. Total: **O(n · k)**.

With the maximum inputs `n = k = 10^4`, that is `10^8` iterations of an interpreted Python
loop, each building two tuples and calling `abs` twice. That is tens of seconds — a hard TLE.

## Space Complexity

**O(n)** auxiliary for the `used` array, plus **O(k)** for `chosen` (which is the output, so
arguably not auxiliary). No recursion.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of waste, and they are different in kind:

1. **Every one of the `k` passes re-examines all `n` elements from scratch.** Pass 2 rescans
   the same elements pass 1 already scored, recomputes the same `abs(arr[i] - x)` values, and
   learns nothing new except "one more index is used". The distances never change — they are
   a fixed function of the input — yet we recompute them `k` times.
2. **It never once compares two adjacent elements.** The array being sorted means
   `arr[i] <= arr[i+1]`, which pins down the entire relative ordering of distances, and the
   brute force asks the array to re-tell it that fact `n · k` times.

Fixing only waste #1 — score once, sort by key, take `k` — gets you to O(n log n). That is a
real improvement and it passes the judge, but it still ignores waste #2 entirely, and it is
not the answer this problem is asking for.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The brute force runs `k` independent global searches. Collapsing those into one sort gives
O(n log n), so the first-order repetition is easy to remove. The interesting question is what
remains after that, and the answer is: **we are still choosing from `C(n, k)` conceptual
subsets when the sortedness has already narrowed the field to `n - k + 1` of them.**

Let me make that precise, because it is the crux of the problem.

**Contiguity lemma.** *There is an optimal answer that is a contiguous block
`arr[i], arr[i+1], ..., arr[i+k-1]`.*

*Proof.* Suppose an optimal selection `S` is not contiguous. Then there are positions
`p < q < r` with `p, r ∈ S` and `q ∉ S`, and because `arr` is sorted,
`arr[p] <= arr[q] <= arr[r]`. Look at where `arr[q]` sits relative to `x`:

- If `arr[q] <= x`: then `arr[p] <= arr[q] <= x`, so
  `|arr[q] - x| = x - arr[q] <= x - arr[p] = |arr[p] - x|`. If those distances are equal then
  `arr[q] == arr[p]`, so the two are interchangeable values. Either way, swapping `arr[p]` out
  for `arr[q]` leaves `S` at least as good.
- If `arr[q] > x`: then `x < arr[q] <= arr[r]`, so
  `|arr[q] - x| = arr[q] - x <= arr[r] - x = |arr[r] - x|`, with equality only when
  `arr[q] == arr[r]`. Swapping `arr[r]` out for `arr[q]` leaves `S` at least as good.

Each swap strictly reduces the number of "gaps" in `S` without making it worse, and the gap
count is a non-negative integer, so repeating terminates at a contiguous, still-optimal
selection. ∎

Underneath the algebra the picture is simple: distance-to-`x` along a sorted array is
**V-shaped** — falling while you approach `x`, rising after you pass it. The `k` smallest
entries of a V-shaped sequence are always one unbroken run around the bottom of the V. You
can never want an element while rejecting one that sits between it and the bottom.

## What information do I wish I had?

> "I wish I could name the window's **left endpoint** directly, instead of discovering the
> answer element by element."

Once contiguity is established, the entire answer is a single integer `lo ∈ [0, n - k]`, and
the output is the slice `arr[lo:lo + k]`. The search space just went from "subsets" to "one
integer in a range of size `n - k + 1`". The remaining question is how to find that integer
without trying all of them.

Second wish, one level down:

> "I wish comparing two candidate windows were cheap."

Comparing two arbitrary windows means comparing `k` elements against `k` elements. But
**adjacent** windows are nearly identical: `W_i = arr[i .. i+k-1]` and
`W_{i+1} = arr[i+1 .. i+k]` share `k - 1` elements. They differ in exactly two:
`W_{i+1}` drops `arr[i]` and gains `arr[i + k]`. So comparing neighbours is a **single
two-element comparison**, not a `k`-element one.

Which neighbour wins? Ask whether the gained element beats the dropped one under the problem's
own ordering. Write the two signed gaps:

```
left_gap  = x - arr[i]         (positive when arr[i] is below x)
right_gap = arr[i + k] - x     (positive when arr[i+k] is above x)
```

Claim: `arr[i + k]` is preferable to `arr[i]` exactly when `left_gap > right_gap`. Checking
all three configurations:

- **`x` sits inside the window's span** (`arr[i] <= x <= arr[i+k]`): both gaps are the true
  distances, so `left_gap > right_gap` says "the right element is genuinely nearer". On
  `left_gap == right_gap` the distances tie, and the problem's rule prefers the smaller value,
  which is `arr[i]` — so a tie must **not** move right. Strict `>` gets that for free.
- **Both elements sit below `x`** (`arr[i] <= arr[i+k] <= x`): then `right_gap <= 0 <= left_gap`,
  so `left_gap > right_gap` holds unless `arr[i] == arr[i+k] == x`. And indeed the right
  element, being larger and still below `x`, is closer — moving right is correct. (When the
  two values are equal the swap is a no-op on the multiset, so either branch is fine.)
- **Both elements sit above `x`** (`x <= arr[i] <= arr[i+k]`): then `left_gap <= 0 <= right_gap`,
  so the test is false and we stay left. Correct: the left element is the nearer one.

So the whole comparison is `x - arr[i] > arr[i + k] - x`, with **no `abs()` anywhere**. That is
not a stylistic preference — see below.

## What data structure or technique provides that?

**Binary search on the left endpoint**, driven by that comparison. It works because the
predicate is monotone. Rearrange:

```
x - arr[i] > arr[i + k] - x      ⟺      arr[i] + arr[i + k] < 2x
```

Define `f(i) = arr[i] + arr[i + k] - 2x` for `i ∈ [0, n - k - 1]`. Since `arr` is
non-decreasing, `arr[i] <= arr[i+1]` **and** `arr[i+k] <= arr[i+1+k]`, so **`f` is
non-decreasing in `i`**. Therefore the predicate `f(i) < 0` ("shifting right improves the
window") is true on a prefix of indices and false ever after — a clean step function. Binary
search finds the boundary: the first index where shifting right stops helping.

**This is exactly why `abs()` must not appear in the comparison.** The signed form
`arr[i] + arr[i+k] < 2x` is monotone; the absolute-value form `|arr[i] - x| > |arr[i+k] - x|`
is *not*, because each term is individually V-shaped and their difference can flip back and
forth. Concretely, on `arr = [-4, -4, 1, 1, 4], k = 1, x = 3` the abs-based predicate reads
`F, T, F, T` across `i = 0..3`, a binary search over it lands on index 2, and the answer comes
back `[1]` when the correct answer is `[4]`. The two comparisons agree on every *individual*
pair; only the signed one is safe to binary search over.

## What complexity does that remove?

- The `k` full sweeps of the brute force are gone: **O(n · k) → O(log(n − k) + k)**.
- Even against the O(n log n) sort-by-distance version, we drop from touching all `n` elements
  to touching only `O(log n)` of them plus the `k` we return.
- Auxiliary space falls from O(n) to **O(1)** — no `used` array, no sorted copy, no heap. The
  answer is a slice of the input.

The `+ k` term is not removable: the output itself has `k` values.

---

# 7. Optimal Approach

## Core Idea

The answer is `arr[lo:lo + k]` for some `lo` in `[0, n - k]`. Binary search that range for the
**smallest `lo` at which shifting the window one step right no longer helps**, using the
comparison `x - arr[mid] > arr[mid + k] - x` to decide each probe.

## Why This Works

Two facts, both established in section 6, combine:

1. **Local comparison is correct.** `W_{i+1}` is at least as good as `W_i` exactly when
   `f(i) < 0`, and `W_i` is at least as good as `W_{i+1}` when `f(i) >= 0` (with the `f(i) == 0`
   case resolved toward the left by the problem's tie-break rule).
2. **Local implies global, because `f` is monotone.** Quality strictly improves as `i` grows
   while `f(i) < 0`, and strictly degrades once `f(i) > 0`. There is no second local optimum
   to fall into. So the best window is the one at the first index where `f` turns non-negative
   — or the last window, `n - k`, if `f` never does.

Binary search over a monotone predicate returns precisely that boundary.

## Invariant

**At the top of every iteration of the `while` loop, the optimal left endpoint lies in the
closed interval `[lo, hi]`.**

It holds initially because `[0, n - k]` is the full set of legal left endpoints. It is
preserved by both branches:

- If `x - arr[mid] > arr[mid + k] - x`, then `f(mid) < 0`, and by monotonicity `f(j) < 0` for
  every `j <= mid` — so every window from `lo` to `mid` is beaten by its right neighbour, and
  none of them is the answer. Setting `lo = mid + 1` discards only non-answers.
- Otherwise `f(mid) >= 0`, so `f(j) >= 0` for every `j >= mid` — every window strictly right of
  `mid` is no better than its left neighbour, so the answer is at `mid` or left of it. Setting
  `hi = mid` (**not** `mid - 1`; `mid` is still a live candidate) discards only non-answers.

The interval strictly shrinks each iteration, so the loop ends with `lo == hi`, and by the
invariant that single surviving index is the answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `lo = 0` and `hi = len(arr) - k`. These are the smallest and largest legal left
   endpoints; the interval is **inclusive on both ends**.
2. While `lo < hi`:
   1. `mid = (lo + hi) // 2`. Because `mid <= hi - 1 <= n - k - 1`, the index `mid + k` is at
      most `n - 1` — always in range, no bounds check needed.
   2. Compute the two signed gaps conceptually: `x - arr[mid]` (how far `x` is above the
      element we would drop) and `arr[mid + k] - x` (how far the element we would gain is
      above `x`).
   3. If `x - arr[mid] > arr[mid + k] - x`, the gained element strictly beats the dropped one,
      so the answer is strictly right of `mid`: set `lo = mid + 1`.
   4. Otherwise the dropped element is at least as good (including the exact-tie case, which
      the problem resolves toward the smaller value), so keep `mid` as a candidate:
      set `hi = mid`.
3. Return `arr[lo:lo + k]`. It is already ascending because it is a slice of a sorted array.

When `k == n`, step 1 gives `hi = 0`, the loop body never executes, and step 3 returns the
whole array — no special case needed.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        # Search for the LEFT endpoint of the answer window among [0, n - k].
        lo, hi = 0, len(arr) - k

        while lo < hi:
            mid = (lo + hi) // 2
            # Compare the element we would drop, arr[mid], against the element
            # we would gain, arr[mid + k]. Strict ">" means a tie keeps the
            # left window, which matches the "smaller value wins" tie-break.
            if x - arr[mid] > arr[mid + k] - x:
                lo = mid + 1
            else:
                hi = mid

        return arr[lo:lo + k]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log(n − k) + k).**

The search interval starts with `n - k + 1` candidates and at least halves every iteration:
the `lo = mid + 1` branch leaves `hi - mid` candidates and the `hi = mid` branch leaves
`mid - lo + 1`, and since `mid = (lo + hi) // 2` both are at most `⌈(hi - lo + 1) / 2⌉`. So the
loop runs `O(log(n − k + 1))` times, and each iteration is a constant amount of work — one
integer division, two subtractions, one comparison, one assignment.

The final `arr[lo:lo + k]` copies `k` elements, which is **O(k)** and unavoidable: the answer
has `k` values in it.

Worth stating the two regimes out loud, because the single formula hides them: when `k` is
tiny the runtime is dominated by the `log` term and the whole thing is essentially
instantaneous; when `k == n` the loop does nothing at all and the cost is purely the O(n) copy.

## Space Complexity

**O(1)** auxiliary. Three integers (`lo`, `hi`, `mid`) and nothing else — no `used` array, no
sorted copy, no heap, no recursion. The returned slice is O(k), but that is the output. If
you were allowed to return a view rather than a copy, even that would vanish.

---

# 11. Why Is This Optimal?

With a defensible argument, yes — for the "locate" half, and trivially for the "emit" half.

- **Ω(k) is forced by the output.** Any correct algorithm must write down `k` values, so no
  algorithm can run in less than `k` steps. Our `+ k` term matches that exactly.
- **The `log` term is the standard comparison-model cost of locating a boundary in sorted
  data.** Finding the first index where a monotone predicate flips, with only comparisons
  available, needs Ω(log m) probes over `m` candidates by the usual information-theoretic
  argument: each comparison yields one bit, and there are `m` possible answers. Here
  `m = n - k + 1`.

So `O(log(n − k) + k)` is optimal up to constants **in the comparison model**. Two honest
caveats worth voicing:

1. This is not a proof that no algorithm can beat it under stronger assumptions. If the values
   were guaranteed to be, say, a dense range of small integers, interpolation-style search
   could do better in expectation. Nothing here promises that.
2. The two-pointer alternative (section 21) is O(n − k) — worse asymptotically, but with a
   tighter constant factor and simpler code. For `n <= 10^4` both are instant, so the binary
   search wins on the interview signal it sends, not on measurable wall-clock.

---

# 12. Correctness Reasoning

**The answer is a contiguous window.** Proved as the contiguity lemma in section 6: any
non-contiguous selection can be repaired one gap at a time without getting worse, because a
skipped element lying between two chosen ones is always at least as close to `x` as one of
those two.

**The set of candidates is exactly `[0, n − k]`.** A window of width `k` starting at `i` needs
`i + k - 1 <= n - 1`, i.e. `i <= n - k`, and `i >= 0`. Both endpoints are attainable.

**Each probe's decision is sound.** Section 6 checked the comparison
`x - arr[mid] > arr[mid + k] - x` against all three positions of `x` relative to the pair, and
in every case it reports "the gained element beats the dropped one" correctly under the
problem's `(distance, then smaller value)` ordering. The one case that needs the tie-break —
equal distances on opposite sides of `x` — is handled by the comparison being **strict**, which
keeps the smaller value.

**The local rule extends to a global optimum.** `f(i) = arr[i] + arr[i + k] - 2x` is
non-decreasing because both of its `arr` terms are non-decreasing in `i`. So window quality
rises monotonically to a peak and then falls; the first `i` with `f(i) >= 0` is that peak.
There is no risk of the binary search settling into a spurious local optimum, which is the
usual reason binary-searching a "which is better" comparison is illegal.

**The loop terminates and lands on that index.** Each iteration strictly shrinks `hi - lo`
(the `lo = mid + 1` branch raises `lo` past `mid >= lo`; the `hi = mid` branch lowers `hi` to
`mid <= hi - 1`, since `mid < hi` whenever `lo < hi`). The invariant of section 7 says the
answer stays inside `[lo, hi]`, so when the interval collapses to one index, that index is the
answer.

**No index goes out of bounds.** `mid + k` is read only when `lo < hi`, which forces
`mid <= hi - 1 <= n - k - 1`, hence `mid + k <= n - 1`. And `lo + k <= (n - k) + k = n`, so the
final slice is always exactly `k` long.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k == n` (take everything) | `arr = [3, 7, 9], k = 3, x = 100` | `hi = n - k - 1 = -1` gives a negative index, or `while lo <= hi` loops forever | `hi = n - k = 0`, `lo < hi` is false immediately, returns `arr[0:3]` |
| `x` below the whole array | `arr = [10, 20, 30, 40], k = 2, x = -5` | Code that searches for `x`'s position and then expands both ways runs off the left end | The comparison is false at every probe (`x - arr[mid] < 0 < arr[mid+k] - x`), so `hi` collapses to 0 → `[10, 20]` |
| `x` above the whole array | `arr = [1, 2, 3, 4, 5], k = 2, x = 100` | `hi` initialised to `n - 1` or `n - k - 1`, making the rightmost window unreachable | `hi = n - k = 3` is a legal candidate; every probe moves right → `[4, 5]` |
| Exact distance tie | `arr = [1, 3], k = 1, x = 2` | Using `>=` instead of `>` returns `[3]` | Strict `>` leaves the tie on the `hi = mid` branch, keeping the smaller value → `[1]` |
| Duplicates, including duplicates of `x` | `arr = [2, 2, 2, 2], k = 2, x = 2` | Trying to locate a unique index for `x`, or de-duplicating | Never searches for `x` at all; every probe compares two equal values, ties go left → `[2, 2]` |
| `n == 1` | `arr = [5], k = 1, x = -10000` | Off-by-one in the initial interval | `lo = hi = 0`, loop skipped, returns `[5]` |
| Answer strictly interior, on both sides of `x` | `arr = [1..10], k = 4, x = 7` | Assuming the window is centred on `x`, or that `x` must be inside it | Binary search converges to `lo = 4` → `[5, 6, 7, 8]`, which is off-centre because the tie at distance 2 (`5` vs `9`) goes to the smaller value |
| Negative values and zero | `arr = [-10, -5, 0, 5, 10], k = 3, x = -6` | Sign errors from writing `arr[mid] - x` instead of `x - arr[mid]` | Both gaps are written as "distance in the direction of `x`", so signs stay consistent → `[-10, -5, 0]` |

---

# 14. Dry Run the Optimal Solution

`arr = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`, `k = 4`, `x = 7`. So `n = 10`, and the search interval
is `lo = 0`, `hi = n - k = 6`.

| step | lo | hi | mid | drop `arr[mid]` | gain `arr[mid+k]` | `x - arr[mid]` | `arr[mid+k] - x` | move right? | new interval |
| ---- | -: | -: | --: | --------------: | ----------------: | -------------: | ---------------: | ----------- | ------------ |
| 1 | 0 | 6 | 3 | `arr[3] = 4` | `arr[7] = 8` | `7 - 4 = 3` | `8 - 7 = 1` | `3 > 1` → **yes** | `lo = 4`, `hi = 6` |
| 2 | 4 | 6 | 5 | `arr[5] = 6` | `arr[9] = 10` | `7 - 6 = 1` | `10 - 7 = 3` | `1 > 3` → no | `lo = 4`, `hi = 5` |
| 3 | 4 | 5 | 4 | `arr[4] = 5` | `arr[8] = 9` | `7 - 5 = 2` | `9 - 7 = 2` | `2 > 2` → no (**tie**) | `lo = 4`, `hi = 4` |
| — | 4 | 4 | — | — | — | — | — | loop ends | return `arr[4:8]` |

Result: `[5, 6, 7, 8]`.

Sanity-check by hand: distances from `7` are `7→0`, `6→1`, `8→1`, `5→2`, `9→2`, `4→3`, ... The
four best are `7`, then `6` and `8`, then a tie between `5` and `9` — and the tie-break takes
the smaller, `5`. So `{5, 6, 7, 8}`, matching. Step 3 is exactly where that tie-break happened
inside the algorithm: had the comparison been `>=`, we would have moved right and returned
`[6, 7, 8, 9]`.

---

# 15. How I Would Explain This While Coding

> "First I want to convince myself the answer is contiguous, because everything else depends
> on it. Distance to `x` along a sorted array is V-shaped — it falls until you pass `x`, then
> rises — and the `k` smallest entries of a V-shaped sequence have to be one unbroken run
> around the bottom. If I ever skipped an element between two I'd chosen, that skipped element
> would be at least as close as one of my two endpoints, so I could swap it in and not be worse
> off.
>
> So the answer is `arr[lo:lo+k]` and the only unknown is `lo`, which lives in `[0, n-k]`. Now,
> how do I compare two candidate windows cheaply? Adjacent windows share `k-1` elements — going
> from `lo` to `lo+1` just drops `arr[lo]` and gains `arr[lo+k]`. So I only ever compare two
> numbers. I move right exactly when the gained element beats the dropped one, which is
> `x - arr[lo] > arr[lo+k] - x`.
>
> I'll write it signed rather than with `abs`, on purpose. Rearranged, that test is
> `arr[lo] + arr[lo+k] < 2x`, and since both terms only go up as `lo` goes up, the test is
> monotone — true for a while, then false forever. That monotonicity is the licence to binary
> search. The `abs` version compares the same two elements correctly but isn't monotone, so
> binary searching it can land on the wrong window.
>
> Standard 'find the first false' search then: `while lo < hi`, `hi = mid` on false so I don't
> throw away a live candidate, `lo = mid + 1` on true. The comparison is strict, which means a
> distance tie keeps the left window — and that's precisely the problem's tie-break rule,
> smaller value wins. Slice and return; it's already sorted."

---

# 16. How I Should Code It in an Interview

1. Write `lo, hi = 0, len(arr) - k` and **say what `hi` is**: the largest legal left endpoint,
   inclusive. Getting this line right removes three separate bugs at once.
2. Use `while lo < hi`, not `while lo <= hi`. This is a *convergence* search (shrink to one
   surviving index), not a *find-the-target* search (probe and possibly return early). Mixing
   the two templates is the classic way to write an infinite loop here.
3. On the "keep it" branch write `hi = mid`, **not** `hi = mid - 1`. `mid` is still a candidate
   — we have only proven the answer is not to its *right*.
4. Write the comparison signed: `x - arr[mid] > arr[mid + k] - x`. Resist "clarifying" it into
   `abs(arr[mid] - x) > abs(arr[mid + k] - x)`.
5. Return the slice directly. Do not sort it, do not build it element by element.

Order-of-operations and operator traps specific to this problem:

> **`hi = n - k`, not `n - k - 1` and not `n - 1`.** With `hi = n - k - 1` the rightmost window
> is unreachable, so `arr = [1,2,3,4,5], k = 2, x = 100` returns `[3, 4]` instead of `[4, 5]`.
> With `hi = n - 1` the index `arr[mid + k]` runs past the end of the array.

> **The comparison must be strict `>`.** `>=` moves right on a tie and violates the stated
> tie-break: `arr = [1,2,3,4,5], k = 2, x = 3` would return `[3, 4]` instead of `[2, 3]`.

> **Do not use `abs()` in the probe.** It looks more readable and it is wrong. On
> `arr = [-4, -4, 1, 1, 4], k = 1, x = 3` the `abs` version returns `[1]`; the correct answer is
> `[4]`. The reason is that `abs` breaks the monotonicity that binary search requires — the
> individual comparison is fine, the *search over it* is not.

A useful habit for this family: after writing any binary search whose branches are
`lo = mid + 1` / `hi = mid`, immediately check `k == n` and `k == 1` mentally. Those two hit
the empty-interval and full-width extremes and catch most boundary errors in seconds.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
arr = [1, 2, 3, 4, 5], k = 4, x = 3
Expected: [1, 2, 3, 4]
Official example 1, and it is a tie case in disguise: 1 and 5 are both distance 2 from 3,
and the smaller must win. Catches a >= in the comparison.
```

```text
arr = [1, 1, 2, 3, 4, 5], k = 4, x = -1
Expected: [1, 1, 2, 3]
Official example 2. x lies outside the array's range and there are duplicates. Catches any
"locate x's index first, then expand outward" implementation.
```

```text
arr = [1, 2, 3, 4, 5], k = 2, x = 100
Expected: [4, 5]
Answer is the very last window. Catches hi = n - k - 1, which makes that window unreachable.
```

```text
arr = [3, 7, 9], k = 3, x = 100
Expected: [3, 7, 9]
k == n. Catches a negative initial hi, a while lo <= hi infinite loop, and any code path
that assumes at least one probe happens.
```

```text
arr = [-4, -4, 1, 1, 4], k = 1, x = 3
Expected: [4]
The abs() trap. The signed comparison gets [4]; abs(arr[mid]-x) > abs(arr[mid+k]-x) gets [1]
because the predicate it defines is not monotone.
```

```text
arr = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], k = 4, x = 7
Expected: [5, 6, 7, 8]
Answer is strictly interior and deliberately NOT centred on x. Catches "centre the window on
x, then pad" heuristics.
```

---

# 18. Common Interview Mistakes

- **Using `abs()` inside the binary-search comparison.** The most seductive bug in this
  problem, because the comparison it makes is individually correct and the code reads better.
  It fails because binary search needs a monotone predicate and `|arr[i] - x|` is V-shaped.
  Counterexample: `arr = [-4, -4, 1, 1, 4], k = 1, x = 3` → `[1]` instead of `[4]`.
- **Setting `hi = n - k - 1` or `hi = n - 1`.** The first makes the last window unreachable;
  the second reads `arr[mid + k]` out of bounds.
- **`hi = mid - 1` on the keep branch.** Discards a live candidate and returns a window one
  step too far left — often only on inputs where the answer sits at the boundary, so it
  survives casual testing.
- **Using `>=` instead of `>`,** silently breaking the tie-break rule the statement went out
  of its way to define.
- **Searching for `x` first** (via `bisect_left`) and then expanding outward with two pointers.
  This can be made to work, but it needs careful handling of `x` outside the array, of `x`
  matching a duplicate run, and of running off either end — three extra failure modes for no
  asymptotic gain over the direct search for `lo`.
- **Jumping straight to `sorted(arr, key=lambda a: (abs(a - x), a))[:k]`** and stopping there.
  It is correct and it passes, but the interviewer handed you a sorted array precisely to see
  whether you would use it. Present it as the baseline, then improve it.
- **Forgetting to sort the result** when using a heap or a distance sort. The output must be
  ascending by value, and a heap gives you ascending by *distance*.
- **Claiming O(log n) for the whole function.** The slice copies `k` elements, so the honest
  bound is O(log(n − k) + k). Overclaiming a complexity you can be walked back from is worse
  than stating the true one confidently.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search for the left endpoint of a fixed-width window on a sorted array.** More
generally: *reduce the answer to a single index by proving structure (contiguity), then binary
search over that index using a monotone local comparison.*

## What clues should make me think of it?

- The input is **sorted**, and the answer is a *set* rather than a single element — that
  combination almost always means the answer is a contiguous block, and it is worth two
  minutes to prove it before writing anything.
- The answer's **width is fixed and known** (`k` given up front). A fixed width turns a
  two-dimensional search over `(left, right)` into a one-dimensional search over `left`.
- Adjacent candidates differ in **O(1) elements**, so comparing neighbours is cheap. Whenever
  a "which candidate is best" question has cheap neighbour comparisons *and* a monotone
  quality curve, binary search replaces the linear scan.
- The objective is distance to a fixed point, which along sorted data is **unimodal** (V-shaped).
  Unimodality is exactly the condition that makes hill-climbing safe and therefore makes
  binary search on the derivative valid.

## When should I NOT use this pattern?

- **When the array is not sorted.** Contiguity evaporates. Use a size-`k` max-heap keyed on
  distance for O(n log k), or `heapq.nsmallest` / quickselect for O(n) average.
- **When the quality curve is not unimodal.** If the score of window `i` can rise, fall, and
  rise again, the local comparison no longer identifies a global optimum, and binary search
  will happily converge to a false peak. This is exactly the failure the `abs()` version
  demonstrates.
- **When the window width is variable** (e.g. "the longest window whose sum is at most `S`").
  Then it is a genuine two-pointer / sliding-window problem, not a search over one index.
- **When `k` is close to `n`.** The binary search still works, but the O(k) copy dominates and
  a straightforward two-pointer shrink is just as fast and easier to get right.

## Related pattern

The **two-pointer shrink** (section 21) is the same insight with a linear search instead of a
binary one: start with the whole array and repeatedly discard whichever endpoint is worse,
using the identical comparison. Learning both is worthwhile because the comparison — "compare
the two candidates you are about to drop, not their absolute distances" — is the transferable
part.

The wider family is **binary search on a monotone predicate rather than on a value**, which is
also what drives *Koko Eating Bananas* (problem 12) and *Median of Two Sorted Arrays*
(problem 17). Problem 17 in particular is this problem's harder sibling: there too you binary
search for a *partition point* and compare only the two elements straddling the cut.

---

# 20. Interview Follow-Ups

**"What if `arr` were not sorted?"**
Contiguity is gone, so binary search is gone. Keep a max-heap of size `k` keyed on
`(distance, value)`: push each element, pop when the heap exceeds `k`. O(n log k) time, O(k)
space. Or use quickselect on the key for O(n) average, O(n²) worst case, then sort the `k`
survivors for O(n + k log k).

**"What if `arr` is enormous and only supports random access (say, on disk)?"**
The binary search is already the right answer — it touches `O(log n)` positions before the
final read of `k` contiguous entries, which is one sequential scan. The heap and sort
approaches both require reading everything.

**"What if there are many queries with different `x` but the same `arr`?"**
Nothing to precompute beyond what sortedness already gives: each query is independently
`O(log(n − k) + k)`. If `k` were also fixed across queries you could precompute the array
`f(i) = arr[i] + arr[i+k]` once and binary search that directly, which changes nothing
asymptotically but makes each query a plain `bisect_left(f, 2 * x)`.

**"What if the elements were 2-D points and `x` a query point?"**
The 1-D "sorted ⟹ contiguous" argument does not survive: there is no total order on the plane
that makes distance unimodal. That becomes *K Closest Points to Origin* — heap or quickselect
in the general case, or a k-d tree / ball tree if the point set is fixed and queried often.

**"What if you had to return the indices instead of the values?"**
Trivial here: return `range(lo, lo + k)`. This is one of the small rewards of the answer being
a contiguous window — the sort-based and heap-based solutions would both need to carry index
baggage.

**"Can you do it without the contiguity argument?"**
You can code it without *stating* the argument, but you cannot be confident it is right. The
whole solution is unsound if the answer might be non-contiguous, so an interviewer asking this
is checking whether you know why your own code works.

---

# 21. Alternative Optimal Approach

Three worth knowing, in descending order of usefulness.

**1. Two-pointer shrink — O(n − k) time, O(1) space.**

Start with the full array as the window and discard the worse endpoint until exactly `k`
remain. The comparison is the same one, applied to the current endpoints rather than to a
probe pair:

```python
from typing import List


class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        lo, hi = 0, len(arr) - 1
        while hi - lo + 1 > k:
            if x - arr[lo] > arr[hi] - x:
                lo += 1
            else:
                hi -= 1
        return arr[lo:hi + 1]
```

Correct for the same reason: whichever endpoint is worse can never belong to the answer, since
every element strictly inside the window is at least as close as it. Asymptotically worse than
the binary search when `k` is small (it does `n - k` iterations), but the loop body is three
operations, the code is four lines, and it is far harder to get the boundaries wrong. **This is
the version to write if you are short on time or unsure of your binary-search boundaries.**

**2. Heap / partial selection — O(n log k) time, O(k) space.**

```python
import heapq
from typing import List


class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        closest = heapq.nsmallest(k, arr, key=lambda a: (abs(a - x), a))
        closest.sort()
        return closest
```

Here `abs` is perfectly safe, because we are ranking elements individually rather than binary
searching over a predicate. The `sort()` at the end is mandatory: `nsmallest` returns the
elements ordered by *distance*, and the problem wants them ordered by *value*. The value of this version is that it is the *only* one of the four
that still works when `arr` is unsorted — it is the honest answer to that follow-up.

**3. Sort by the ordering key — O(n log n) time, O(n) space.**

`sorted(sorted(arr, key=lambda a: (abs(a - x), a))[:k])`. One line, obviously correct, passes
the judge at `n = 10^4`. Worth writing first as a reference implementation to test against, and
worth *saying* as your baseline — but shipping it as your final answer wastes the sortedness
the problem handed you.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search the LEFT endpoint of a width-`k` window over `[0, n − k]`
**Brute Force:** Pick the closest element `k` times, each pick a full scan
**Brute Time:** O(n · k) — `10^8` at max constraints
**Bottleneck:** Re-scoring all `n` elements on every pick, and never using the fact that `arr`
is sorted
**Key Insight:** Distance to `x` is V-shaped along sorted data, so the answer is one contiguous
window; adjacent windows differ in exactly two elements, so comparing neighbours is O(1)
**Optimal Algorithm:** `lo, hi = 0, n - k`; while `lo < hi`, `mid = (lo+hi)//2`, move right iff
`x - arr[mid] > arr[mid+k] - x`, else `hi = mid`; return `arr[lo:lo+k]`
**Optimal Time:** O(log(n − k) + k)
**Optimal Space:** O(1) auxiliary
**Invariant:** The optimal left endpoint always lies in `[lo, hi]`
**Main Edge Case:** `k == n` → `hi = 0`, loop never runs, return the whole array
**Main Coding Trap:** No `abs()` in the probe — the signed form
`arr[mid] + arr[mid+k] < 2x` is monotone and the `abs` form is not
(`[-4,-4,1,1,4], k=1, x=3` → `[1]` instead of `[4]`); and the comparison must be strict `>`
so ties keep the smaller value

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. A search by problem title, by LeetCode slug
(`find-k-closest-elements`), by problem number (658) and by normalised filename returned
nothing.

If an implementation shows up later, the four things to check it against are: (a) is `hi`
initialised to `n - k` rather than `n - k - 1` or `n - 1`; (b) is the probe comparison written
signed (`x - arr[mid] > arr[mid + k] - x`) rather than with `abs`, and is it **strict**;
(c) does the keep branch write `hi = mid` rather than `hi = mid - 1`; and (d) does it return a
plain slice rather than a re-sorted collection — a re-sort is a sign the author reached for a
heap and did not notice the answer is contiguous.

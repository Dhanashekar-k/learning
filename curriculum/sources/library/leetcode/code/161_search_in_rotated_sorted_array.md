# Search in Rotated Sorted Array

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/search-in-rotated-sorted-array
**Topics:** Array, Binary Search
**Main Pattern:** Binary search with a sorted-half case split (decide which side is ordered, then range-test the target against it)
**CSV Position:** 161
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Someone took a strictly ascending array, cut it at some position `k`, and moved the front
piece to the back. We are handed the result — never told `k` — plus a `target`, and must
return the index of `target` in the array we were handed, or `-1`.

The details that actually shape the code:

- **The values are distinct.** No duplicates anywhere. This is not decoration; it is the
  single fact that makes an O(log n) solution possible at all (see section 20).
- **O(log n) is a stated requirement**, not something we infer from the input size. With
  `n <= 5000` a plain linear scan would comfortably pass the judge. The problem is explicitly
  asking us not to do that.
- **We return the index in the rotated array**, the one we were given — not the index the
  value had before rotation.
- `k` satisfies `1 <= k < n`, and the array is "possibly" rotated, so **the un-rotated array
  is a legal input**. Our code must not assume a descent exists.
- Constraints: `1 <= n <= 5000`, `-10^4 <= nums[i], target <= 10^4`.

What makes it hard: binary search normally works because `nums[mid] < target` *proves* the
target is to the right. That proof relies on the entire array being sorted. Here it is not, so
that single comparison is no longer decisive, and a naive binary search silently walks into
the wrong half. The problem is to find a comparison that *is* decisive.

The structure to hold in your head: a left-rotated sorted array is **two ascending runs glued
together, where every value in the first run is larger than every value in the second run**.
`[4,5,6,7,0,1,2]` is `[4,5,6,7]` then `[0,1,2]`, and `4 > 2`. There is at most one place where
the array steps *down*. Everything below follows from that one sentence.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately name the shape: two sorted runs, one descent, first run
   entirely above the second.
2. Say out loud that values are distinct and that you are relying on it.
3. Point out that O(log n) is *required*, so the linear scan is a baseline to beat, not an
   answer.
4. Say what breaks in ordinary binary search, concretely, on a real example.
5. Then state the fix you are going to look for: a test that tells you which half is ordered.

Something you could actually say:

> "So this is a sorted array that's been cut and swapped — like `[4,5,6,7,0,1,2]`. That means
> it's really two ascending runs, and every number in the first run is bigger than every number
> in the second. There's exactly one step down, at the seam.
>
> The trivial answer is to scan it, O(n), and with n up to 5000 that would even pass — but the
> problem asks for O(log n), so let me think about what breaks in a normal binary search. If I
> probe the middle of `[4,5,6,7,0,1,2]` I get 7. If my target is 1, then `1 < 7` would normally
> tell me to go left — and that's wrong, 1 is on the right. So the comparison against `nums[mid]`
> alone isn't enough information.
>
> But here's the thing: wherever I cut, the seam can only be in *one* of the two halves. So the
> other half is a plain sorted array, and for a plain sorted array I can decide membership with a
> single range check. Let me build the algorithm around that."

That last paragraph is the whole interview. If you say it before writing any code, the rest is
bookkeeping.

---

# 3. Clarifying Questions

- **Is O(log n) a hard requirement, or would a linear scan be acceptable?** Worth asking
  precisely because `n <= 5000` makes the scan fast enough in practice. The answer determines
  whether you are being graded on the algorithm or on the reasoning.
- **Will `search` be called many times against the same array?** If yes, finding the seam once
  in O(log n) and caching it makes every later query a plain binary search, and the code gets
  simpler.
- **Am I allowed to modify the input array?** Relevant only because one tempting (bad) idea is
  to physically rotate the array back, which is O(n).
- **Is `-1` the required sentinel, or should I raise / return `None`?**
- **Is the rotation guaranteed to be a *left* rotation?** It does not change the algorithm — a
  right rotation produces exactly the same two-run shape — but confirming it shows you know
  the shape is what matters, not the direction.

Do **not** ask "can there be duplicates?" — the statement says the values are unique. Instead
*use* that fact out loud, because it is load-bearing.

**Which constraints actually decide the algorithm:** the O(log n) requirement rules out the
scan; **distinct values** are what make the test `nums[left] <= nums[mid]` decisive rather than
ambiguous (with duplicates, equality tells you nothing and the worst case becomes Θ(n)); and
`|nums[i]| <= 10^4` means every value fits comfortably in any integer type, so there is no
overflow story here — the only arithmetic is a midpoint, and even that is safe in Python.

---

# 4. What Should I Notice?

### "Sorted in ascending order ... possibly rotated"

This is a *near*-sorted array, and near-sorted is the signature of "binary search, but you have
to work out what the decisive comparison is". Concretely, rotating a sorted array preserves an
enormous amount of order: the array is a concatenation of two ascending runs, `nums[k..n-1]`
and `nums[0..k-1]` in original terms, and there is **at most one index where the array steps
down**. An algorithm that only reads elements one at a time is throwing that structure away.

### "You must write an algorithm with O(log n) runtime complexity"

Logarithmic time on an array means one thing: each probe must let you discard a constant
fraction of what is left. So the design question is not "how do I search this" but "what can I
learn from a *single* probe that eliminates half the array". Everything else in the solution is
downstream of that question.

### "All values of `nums` are unique"

This is the fact that makes the halving test exact. Compare `nums[left]` with `nums[mid]`:
because the first run's values all exceed the second run's values, `nums[left] > nums[mid]`
happens **if and only if** `left` and `mid` sit in different runs — that is, if and only if the
seam is inside `nums[left..mid]`. One comparison, exact answer, no ambiguity. Introduce
duplicates and `nums[left] == nums[mid]` becomes compatible with both cases, the test stops
being decisive, and O(log n) is provably lost.

### The two runs do not overlap in value

Not just "each run is sorted" — *every* element of the first run is greater than *every*
element of the second. That is what turns "which half is sorted" into "which half could contain
the target": once you know a half is sorted, membership in it is a **range test** against its
two endpoints, which is O(1). Sortedness alone would not be enough; you also need to know that
the other half's values live entirely outside that range.

### "Return the index ... or -1"

We must handle absence. That rules out any variant that assumes the target is present and just
narrows down to a position — we still have to test `nums[mid] == target` explicitly, and we
still need the loop to be able to exit with an empty window.

### `n` can be 1

A one-element array is both "sorted" and "rotated" depending on how you squint. Any loop
condition of the form `while left < right` will skip it entirely. This is the classic off-by-one
for this problem.

---

# 5. Brute-Force Approach

## Intuition

Ignore all the structure. Walk the array from index 0 and return the first index whose value
equals the target; if the walk finishes, return `-1`. This is obviously correct — it inspects
every candidate — and it is the right thing to write on the whiteboard first, because it fixes
the function signature and the sentinel before you start being clever.

## Algorithm

1. For each index `i` from `0` to `n - 1`:
2. &nbsp;&nbsp;If `nums[i] == target`, return `i`.
3. Return `-1`.

## Python Code

```python
from typing import List


class Solution:
    def search(self, nums: List[int], target: int) -> int:
        for index, value in enumerate(nums):
            if value == target:
                return index
        return -1
```

## Time Complexity

The loop body is one equality comparison, executed once per index. In the worst case — the
target is at the last index, or absent — every index is visited, giving exactly `n` comparisons.
So the work is proportional to `n`: **O(n)**. There is no early-exit structure to exploit,
because a linear scan of an array it does not understand has no way to know it has gone too far.

## Space Complexity

**O(1)**. One loop variable, no allocation.

## Why This Approach Is Too Slow / Not Ideal

At `n = 5000` this is genuinely fast — microseconds. The problem is not the wall clock; it is
that the scan **discards the sortedness entirely**.

Make the waste concrete. On `nums = [4,5,6,7,0,1,2]` with `target = 1`, the scan compares
against 4, then 5, then 6, then 7, then 0 — five comparisons that establish nothing except
"not here" — before reaching index 5. But after the very first look at index 3 (value 7) plus a
glance at the ends, we already knew `1` cannot be in `[4,5,6,7]`, because that block is
ascending and `1 < 4`. The scan re-establishes, one element at a time, a fact that one
comparison against a block endpoint settles wholesale.

Every element examined by the scan is examined **individually**, when the input structure lets us
rule out entire contiguous blocks at a time. That is exactly the gap a binary search fills, and
it is why the problem states O(log n) as a requirement.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Strictly speaking nothing is *repeated* — each element is touched once. The waste is different
in kind, and naming it correctly is the interesting part: the brute force performs `n`
comparisons that each eliminate **exactly one candidate**, when the input structure allows
comparisons that eliminate **half the remaining candidates**. It is an information problem, not
a redundancy problem.

Quantify it. There are `n + 1` possible answers (`n` indices, plus "absent"). Each `==`
comparison in the scan splits the candidate set into "this one" and "the other n", so after `t`
comparisons you have eliminated `t` candidates. To be certain you need `n` of them. A
comparison that splits the candidates roughly in half needs only about `log2(n)` of them.
For `n = 5000` that is 5000 versus 13.

## What information do I wish I had?

> "When I probe the middle element, I wish that one comparison told me which half of the window
> the target must be in — the way it does in an ordinary sorted array."

In a sorted array that wish is granted for free: `target < nums[mid]` ⟹ go left. Here it is
not, and it is worth seeing *exactly* why on a concrete case rather than hand-waving:

`nums = [4,5,6,7,0,1,2]`, `left = 0`, `right = 6`, `mid = 3`, `nums[mid] = 7`.

- `target = 1`: `1 < 7` — a plain binary search goes left, into `[4,5,6]`. Wrong; 1 is at index 5.
- `target = 5`: `5 < 7` — go left, into `[4,5,6]`. Right this time.

Same comparison, same array, opposite correct actions. So `target < nums[mid]` carries strictly
less information than we need. We need a *second* bit: **is the half I am about to keep actually
ordered?**

So refine the wish:

> "I wish I could tell, in O(1), which side of `mid` is a genuine ascending run — and then
> decide membership in that run by looking only at its two endpoints."

## What data structure or technique provides that?

No data structure. The answer is a **structural observation plus one extra comparison**, which
is why this problem is a good interview question — it tests whether you can extract a decisive
test from the shape of the input rather than reach for a container.

**Observation 1 — at least one half is sorted.** The array has at most one descent (the seam).
Cut the window at `mid`. The seam is a single position, so it lies in at most one of
`nums[left..mid]` and `nums[mid..right]`. Whichever one it misses contains no descent at all,
which for a rotated sorted array means it is a contiguous slice of one run: **fully ascending**.
So *at least one* of the two halves is always a plain sorted array. (Both are, when the array
is not rotated at all, or when the seam happens to sit exactly at `mid`.)

**Observation 2 — one comparison identifies which.** Compare `nums[left]` against `nums[mid]`.

- If `nums[left] <= nums[mid]`: `left` and `mid` are in the same run, so `nums[left..mid]` is
  ascending.
- If `nums[left] > nums[mid]`: they are in different runs — `left` in the high run, `mid` in the
  low run — so the seam is strictly inside `nums[left..mid]`, and therefore `nums[mid..right]`
  is ascending.

This is an *iff*, not a heuristic, and it is exactly where "distinct values" is spent: because
every first-run value strictly exceeds every second-run value, `nums[left] > nums[mid]`
happens precisely when they straddle the seam.

**Observation 3 — in a sorted run, membership is a range test.** If `nums[left..mid]` is
ascending, then every value it holds lies in `[nums[left], nums[mid]]`, and every value in the
*other* half lies strictly outside that interval (the rest of the high run is above `nums[mid]`;
the whole low run is below `nums[left]`). So:

`nums[left] <= target < nums[mid]` ⟺ if `target` is in this window at all, it is in the left half.

We already tested `nums[mid] == target` and returned, so the strict `<` on the right is safe.

## What complexity does that remove?

Each iteration now does a constant amount of work — one equality test, one sortedness test, one
range test — and then throws away everything on one side of `mid`, which is at least
`⌊(right - left) / 2⌋` elements. The window size therefore at least halves every iteration, so
the loop runs at most `⌊log2(n)⌋ + 1` times.

**O(n) → O(log n)**, with space still **O(1)**. Nothing was traded away; the speedup is paid for
purely by using structure the brute force ignored. For `n = 5000`, 5000 comparisons become at
most 13 — and the verification script measures exactly that: the worst probe over every rotation
of a 5000-element array takes 13 iterations, against `log2(5000) ≈ 12.3`.

---

# 7. Optimal Approach

## Core Idea

Run a binary search whose "which side do I keep" decision is made in two steps instead of one:

1. Work out which half of the current window is guaranteed ascending, using
   `nums[left] <= nums[mid]`.
2. Test whether the target lies inside that half's **value range**. If it does, keep that half.
   If it does not, the target can only be in the other half, so keep the other one.

Note the asymmetry in step 2: we range-test the half we *understand*, and use the answer to
decide about both halves. We never have to reason about the value range of the messy half — it
only ever appears as "everything else".

## Why This Works

Take the case `nums[left] <= nums[mid]` (left half ascending). Every value in `nums[left..mid]`
lies in `[nums[left], nums[mid]]`. Every value in `nums[mid+1..right]` lies strictly outside that
interval: those elements are either the remainder of the same high run (values `> nums[mid]`) or
elements of the low run (values `< nums[left]`, since the whole low run sits below the whole
high run). So the interval `[nums[left], nums[mid])` **partitions** the window by value, and a
single range test on `target` tells us which side to keep, with no ambiguity.

The mirrored case `nums[left] > nums[mid]` is the same argument reflected: `nums[mid..right]` is
ascending, its values fill `[nums[mid], nums[right]]`, and everything in `nums[left..mid-1]` is
either above `nums[right]` (high-run elements) or below `nums[mid]` (low-run elements before
`mid`). So `nums[mid] < target <= nums[right]` decides it.

## Invariant

Two invariants, both maintained at the top of every iteration:

1. **Containment.** If `target` occurs anywhere in `nums`, its index lies in `[left, right]`.
   Initially trivial (`[0, n-1]` is everything). Each branch preserves it by the partition
   argument above: we discard only indices whose values are provably `!= target`.

2. **Shape.** The window `nums[left..right]` is itself either fully ascending or two ascending
   runs with every first-run value above every second-run value — the same shape as the whole
   array. This holds because any contiguous slice of a rotated sorted array either lies inside
   one run (ascending) or straddles the seam (tail of the high run, then head of the low run),
   and slicing cannot create a new descent. This is what lets the *same* case analysis be
   applied at every level of the recursion instead of only at the top.

When the loop exits, `left > right`, so the window is empty; by invariant 1 the target is not in
the array, and `-1` is correct.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0` and `right = len(nums) - 1`.
2. While `left <= right` (inclusive — a one-element window must still be examined):
3. &nbsp;&nbsp;Compute `mid = (left + right) // 2`.
4. &nbsp;&nbsp;If `nums[mid] == target`, return `mid`. **Do this first**; every later test
   assumes `nums[mid] != target`.
5. &nbsp;&nbsp;If `nums[left] <= nums[mid]` — the left half is ascending:
6. &nbsp;&nbsp;&nbsp;&nbsp;If `nums[left] <= target < nums[mid]`, the target can only be on the
   left: set `right = mid - 1`.
7. &nbsp;&nbsp;&nbsp;&nbsp;Otherwise set `left = mid + 1`.
8. &nbsp;&nbsp;Else — the seam is inside the left half, so the right half is ascending:
9. &nbsp;&nbsp;&nbsp;&nbsp;If `nums[mid] < target <= nums[right]`, set `left = mid + 1`.
10. &nbsp;&nbsp;&nbsp;&nbsp;Otherwise set `right = mid - 1`.
11. If the loop ends, return `-1`.

Two details that are easy to get wrong and worth saying out loud as you write them:

- Step 5 uses `<=`, not `<`. When the window has one or two elements, `left == mid`, and
  `nums[left] < nums[mid]` is false — which would send you into the wrong branch. See section 13.
- The range tests always **exclude `mid`** (`< nums[mid]` on one side, `nums[mid] <` on the
  other) and always **include the far endpoint** (`nums[left] <=`, `<= nums[right]`). Excluding
  `mid` is free because step 4 already ruled it out; including the far endpoint is mandatory,
  since the target may sit exactly at `left` or at `right`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def search(self, nums: List[int], target: int) -> int:
        left, right = 0, len(nums) - 1

        while left <= right:
            mid = (left + right) // 2
            if nums[mid] == target:
                return mid

            if nums[left] <= nums[mid]:
                # nums[left..mid] is sorted, so membership there is a range test.
                if nums[left] <= target < nums[mid]:
                    right = mid - 1
                else:
                    left = mid + 1
            else:
                # The break is inside nums[left..mid], so nums[mid..right] is sorted.
                if nums[mid] < target <= nums[right]:
                    left = mid + 1
                else:
                    right = mid - 1

        return -1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log n).** Let `w = right - left + 1` be the window size. Since `left <= mid <= right`,
setting `right = mid - 1` leaves at most `⌈w/2⌉ - 1` elements and setting `left = mid + 1`
leaves at most `⌊w/2⌋` elements; either way the new window is at most `⌈w/2⌉ - 1 < w/2 + 1`.
Starting from `w = n`, the window is empty after at most `⌊log2(n)⌋ + 1` iterations.

The loop body is a fixed number of integer comparisons and array reads — at most three array
reads (`nums[mid]`, `nums[left]`, `nums[right]`) and four comparisons — so it is O(1) with a
small constant. Total: **O(log n)**, roughly 13 iterations at the maximum `n = 5000`.

This is a genuine worst case, not an average: there is no input on which the loop runs longer,
because the halving is unconditional. It does not depend on where the seam is, on the target's
value, or on whether the target is present.

## Space Complexity

**O(1).** Three integer variables, no recursion, no auxiliary array. The input is read but
never modified, so this also works on an immutable or memory-mapped array.

---

# 11. Why Is This Optimal?

**Time: yes, up to a constant factor.** The search must distinguish among `n + 1` possible
outcomes — the `n` indices plus "not present". Every comparison of `target` against one array
element yields at most a constant number of distinguishable results (`<`, `==`, `>`), so a
decision tree over comparisons needs depth at least `log3(n + 1) = Ω(log n)` to have `n + 1`
leaves. Our algorithm is `O(log n)`, so it matches the lower bound up to constants. Halving is
the best any comparison-based search can do.

**Space: trivially optimal.** O(1) auxiliary is the floor for any algorithm that must at least
hold an index.

The honest caveat: this argument lives in the comparison model. If you were allowed to exploit
the value range (`|nums[i]| <= 10^4`, so only 20001 distinct values) with a precomputed
value → index table, a *query* would be O(1) — but building the table is O(n), so it only pays
off if the same array is searched many times. For a single search, O(log n) is the end of the road.

---

# 12. Correctness Reasoning

Write the input as a rotation of a strictly increasing sequence `s`: `nums = s[k:] + s[:k]`.
Call `H = s[k:]` the **high run** and `L = s[:k]` the **low run**. Because `s` is strictly
increasing, every element of `H` is strictly greater than every element of `L`. When `k = 0`,
`L` is empty and the array is plainly sorted; the argument below degenerates gracefully.

**Claim A — the window keeps its shape.** Any contiguous slice `nums[left..right]` is either
entirely inside `H`, entirely inside `L`, or a suffix of `H` followed by a prefix of `L`. In
all three cases it is "an ascending run, optionally followed by a second ascending run whose
values are all smaller". Slicing cannot introduce a new descent, so this holds at every
iteration, and the case analysis below is valid for the *current window*, not just for the
original array.

**Claim B — the sortedness test is exact.** Suppose `left <= mid`.
If `nums[left]` and `nums[mid]` come from the same run, that run is ascending and `left <= mid`,
so `nums[left] <= nums[mid]` (with equality only when `left == mid`). If they come from
different runs then, since the high run precedes the low run, `nums[left] ∈ H` and
`nums[mid] ∈ L`, so `nums[left] > nums[mid]`. Therefore

> `nums[left] <= nums[mid]` ⟺ `left` and `mid` lie in the same run ⟺ `nums[left..mid]` is ascending.

This is where distinctness is spent: it is what forbids `nums[left] == nums[mid]` across runs.

**Claim C — each branch preserves containment.** Assume `target` occurs at some index
`t ∈ [left, right]`, and `nums[mid] != target` (step 4 already returned otherwise).

*Case 1: `nums[left] <= nums[mid]`.* By Claim B, `nums[left..mid]` is ascending, so every value
in it lies in `[nums[left], nums[mid]]`. Every value in `nums[mid+1..right]` lies outside
`[nums[left], nums[mid]]`: such an element is either still in the same run as `mid` and after it
(value `> nums[mid]`), or in the low run while `mid` is in the high run (value `< nums[left]`,
because the entire low run is below the entire high run and `nums[left] ∈ H`).
 - If `nums[left] <= target < nums[mid]`: `target` is inside the interval, so `t <= mid`; and
   `t != mid` since `nums[mid] != target`. Hence `t ∈ [left, mid-1]` and `right = mid - 1` is safe.
 - Otherwise `target` is outside `[nums[left], nums[mid]]` (the `target == nums[mid]` case having
   been excluded), so `t` is not in `[left, mid]`, hence `t ∈ [mid+1, right]` and `left = mid + 1`
   is safe.

*Case 2: `nums[left] > nums[mid]`.* By Claim B the seam is strictly inside `nums[left..mid]`, so
`mid` is in the low run and `nums[mid..right]` is entirely inside the low run: ascending, values
filling `[nums[mid], nums[right]]`. Every value in `nums[left..mid-1]` lies outside that interval
— those elements are either in the high run (value greater than every low-run value, hence
`> nums[right]`) or in the low run before `mid` (value `< nums[mid]`).
 - If `nums[mid] < target <= nums[right]`: `t ∈ [mid+1, right]`, so `left = mid + 1` is safe.
 - Otherwise `t ∉ [mid, right]`, so `t ∈ [left, mid-1]` and `right = mid - 1` is safe.

**Claim D — no false positive.** The only `return mid` is guarded by `nums[mid] == target`, and
`mid ∈ [left, right] ⊆ [0, n-1]`, so any returned index is a real index holding the target.

**Claim E — termination.** Every iteration either returns or replaces the window by one that
excludes `mid`, and `left <= mid <= right` always holds, so `right - left + 1` strictly
decreases (in fact at least halves). The loop therefore reaches `left > right` in finitely many
steps.

**Conclusion.** By Claims C and E the loop ends either by returning a correct index (Claim D) or
with an empty window, at which point containment implies `target` is absent and `-1` is correct.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[1], target = 1` and `target = 0` | `while left < right` never enters the loop, so a present target returns `-1` | `while left <= right` enters with `left = right = mid = 0`; hit returns `0`, miss sets `left = 1` and exits |
| Window of size 2, seam in the middle | `[2, 0], target = 0` | Writing `nums[left] < nums[mid]` instead of `<=`: with `left == mid == 0` the test is false, the code enters the "right half sorted" branch, tests `2 < 0 <= 0` (false) and sets `right = -1` → returns `-1` | `nums[left] <= nums[mid]` is true when `left == mid`, so the single-element half is correctly treated as sorted, `2 <= 0 < 2` fails, and `left = 1` finds the 0 |
| Not rotated at all | `[1, 3, 5, 7, 9], target = 9` | Code that assumes a seam exists, or that special-cases "find the pivot" and divides by a zero-length half | `nums[left] <= nums[mid]` is true at every step, so it degenerates into a textbook binary search |
| Target sits numerically between the two runs | `[4,5,6,7,0,1,2], target = 3` | Returning an index anyway because "3 is inside the array's min–max range" | 3 fails both range tests at every level (`4 <= 3` false; `nums[mid] < 3 <= nums[right]` false), the window empties, `-1` |
| Target is exactly at `left` or at `right` | `[4,5,6,7,0,1,2]`, targets `4` and `2` | Using `<` on the far endpoint (`nums[mid] < target < nums[right]`) drops the endpoint and returns `-1` | The far endpoint is inclusive on both sides: `nums[left] <= target` and `target <= nums[right]` |
| Seam at index 1 or at index n−1 | `[9,1,3,5,7]` and `[3,5,7,9,1]`, target `9` / `1` | Off-by-one when one run has length 1 | Nothing special-cases run length; the same two tests handle a run of one element |
| Target outside the whole value range | `[4,5,6,7,0,1,2]`, targets `-1` and `99` | An unguarded final `return nums[left]`-style lookup indexing out of range | Only `nums[mid] == target` can return; the loop exits with `left > right` and falls through to `-1` |
| Negative values | `[0, 1, 2, -3, -2, -1], target = -3` | Assuming values are non-negative and using `0` or `-1` as a sentinel *value* | All comparisons are ordinary integer comparisons; the sentinel is the returned index `-1`, never a value |

---

# 14. Dry Run the Optimal Solution

**Example 1 — a hit in the low run.** `nums = [4, 5, 6, 7, 0, 1, 2]`, `target = 0`.

| left | right | mid | nums[mid] | `nums[left] <= nums[mid]`? | range test | action |
| ---: | ----: | --: | --------: | -------------------------- | ---------- | ------ |
| 0 | 6 | 3 | 7 | `4 <= 7` → left half `[4,5,6,7]` sorted | `4 <= 0 < 7`? **no** | `left = 4` |
| 4 | 6 | 5 | 1 | `0 <= 1` → left half `[0,1]` sorted | `0 <= 0 < 1`? **yes** | `right = 4` |
| 4 | 4 | 4 | 0 | — | `nums[mid] == target` | **return 4** |

**Example 2 — the "between the runs" miss.** Same array, `target = 3`.

| left | right | mid | nums[mid] | `nums[left] <= nums[mid]`? | range test | action |
| ---: | ----: | --: | --------: | -------------------------- | ---------- | ------ |
| 0 | 6 | 3 | 7 | `4 <= 7` → left sorted | `4 <= 3 < 7`? **no** (3 < 4) | `left = 4` |
| 4 | 6 | 5 | 1 | `0 <= 1` → left sorted | `0 <= 3 < 1`? **no** | `left = 6` |
| 6 | 6 | 6 | 2 | `2 <= 2` → left sorted | `2 <= 3 < 2`? **no** | `left = 7` |
| 7 | 6 | — | — | loop condition fails | — | **return −1** |

**Example 3 — the other branch, where the *right* half is the sorted one.**
`nums = [6, 7, 0, 1, 2, 4, 5]`, `target = 5`.

| left | right | mid | nums[mid] | `nums[left] <= nums[mid]`? | range test | action |
| ---: | ----: | --: | --------: | -------------------------- | ---------- | ------ |
| 0 | 6 | 3 | 1 | `6 <= 1` **false** → right half `[1,2,4,5]` sorted | `1 < 5 <= 5`? **yes** | `left = 4` |
| 4 | 6 | 5 | 4 | `2 <= 4` → left half `[2,4]` sorted | `2 <= 5 < 4`? **no** | `left = 6` |
| 6 | 6 | 6 | 5 | — | `nums[mid] == target` | **return 6** |

---

# 15. How I Would Explain This While Coding

> "The baseline is a linear scan, O(n). To beat it I need each probe to eliminate half the
> array, and the obstacle is that `target < nums[mid]` doesn't tell me which way to go when the
> array is rotated — on `[4,5,6,7,0,1,2]` with target 1, `1 < 7` would push me left, which is
> wrong.
>
> The fix comes from the shape: this is two ascending runs, so there's exactly one step down.
> If I cut at `mid`, that step down can only be on one side, so the other side is a plain sorted
> array. I can tell which by comparing `nums[left]` with `nums[mid]` — if `nums[left] <= nums[mid]`
> they're in the same run and the left half is sorted; otherwise the step is in the left half and
> the right half is sorted.
>
> Once I know a half is sorted, checking whether the target belongs there is just a range test
> against its endpoints — and because the two runs don't overlap in value, everything in the
> other half is outside that range, so the test is decisive both ways. If the target is in the
> range I keep that half; if not, I keep the other one.
>
> Order matters: I check `nums[mid] == target` before anything else, so the range tests can use
> a strict inequality against `nums[mid]`. And I use `<=` in the sortedness test, not `<`,
> because when the window shrinks to one or two elements `left` equals `mid` — with `<` I'd
> misclassify a single-element half as unsorted. `[2, 0]` with target 0 is the input that
> catches that.
>
> The window at least halves every iteration, so it's O(log n) time and O(1) space."

---

# 16. How I Should Code It in an Interview

1. Set `left, right = 0, len(nums) - 1`. Say "inclusive bounds" out loud — it fixes the loop
   condition and both updates.
2. `while left <= right:` — **not** `<`. State why: with `<` a one-element array is never
   examined, so `search([1], 1)` returns `-1`.
3. `mid = (left + right) // 2`. In Python this cannot overflow; if you were in C++ or Java you
   would write `left + (right - left) // 2`, and saying so is a cheap point.
4. **Equality check first**, `return mid`. Everything below now assumes `nums[mid] != target`.
5. Sortedness test: `if nums[left] <= nums[mid]:`. Write the `=` deliberately and narrate it.
6. Inside that branch, the range test `if nums[left] <= target < nums[mid]:` → `right = mid - 1`,
   `else` → `left = mid + 1`.
7. The `else` branch is the mirror image with the *other* anchor: `nums[mid] < target <= nums[right]`
   → `left = mid + 1`, else `right = mid - 1`.
8. `return -1` after the loop.

Order-of-operations traps that actually bite here:

> **Test `nums[mid] == target` before the case split.** If you leave it to the end, you must
> make the range tests inclusive of `nums[mid]` on both sides, and then `target == nums[mid]`
> satisfies both branches' conditions and you can shrink the window past the answer.

> **`nums[left] <= nums[mid]`, never `<`.** Verified counterexample: `nums = [2, 0]`,
> `target = 0` returns `-1` with `<` and `1` with `<=`.

> **Keep the anchors straight.** The left branch range-tests against `nums[left]` and
> `nums[mid]`; the right branch against `nums[mid]` and `nums[right]`. Mixing them — for
> example testing `nums[left] <= target` inside the right-hand branch — produces code that
> passes the two official examples and fails on rotations you did not try.

> **Do not "simplify" the sortedness test to compare against `nums[right]` while keeping the
> range tests anchored at `nums[left]`.** Anchoring at `nums[right]` (i.e. `nums[mid] <= nums[right]`
> means the right half is sorted) is a perfectly valid alternative formulation, but then *both*
> branches must be rewritten around it. Pick one anchor and be consistent.

If you have time left, say what breaks with duplicates — it is the natural follow-up and
answering it before being asked is worth more than the code.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [4,5,6,7,0,1,2], target = 0
Expected: 4
The official example. The target is in the low run while the first probe lands in the high
run, so this catches a binary search that ignores the rotation entirely (it would go left).
```

```text
nums = [4,5,6,7,0,1,2], target = 3
Expected: -1
Target falls numerically between the two runs — above the whole low run, below the whole high
run. Catches any code that concludes "min <= target <= max, so it must be here somewhere",
and any range test with a flipped inequality.
```

```text
nums = [1], target = 1     and     nums = [1], target = 0
Expected: 0, then -1
The n = 1 boundary. Catches `while left < right`, which never enters the loop and returns -1
for both.
```

```text
nums = [2, 0], target = 0
Expected: 1
The left == mid case. Catches `nums[left] < nums[mid]` written instead of `<=`; that version
returns -1 here.
```

```text
nums = [4,5,6,7,0,1,2], target = 4    and    target = 2
Expected: 0, then 6
The two extreme endpoints. Catches a range test that excludes its far endpoint
(`nums[mid] < target < nums[right]`), which drops the last element of the sorted half.
```

```text
nums = [1,3,5,7,9,11], target = 6
Expected: -1
Not rotated at all, and the target is a gap value. Catches code that assumes a seam exists
(for example a pivot search that returns a bogus index on an unrotated array) and confirms the
algorithm degenerates cleanly to plain binary search.
```

---

# 18. Common Interview Mistakes

- **Writing `nums[left] < nums[mid]`.** The most common bug in this problem, and it survives
  both official examples. It breaks whenever the window shrinks to a size where `left == mid`.
  Concrete failure: `[2, 0]`, `target = 0` → `-1`.
- **`while left < right`.** Fails on `n = 1`, and more subtly leaves the final candidate
  untested in longer arrays whenever the window shrinks to one element with the answer in it.
- **Forgetting the `nums[mid] == target` check, or doing it after the case split.** The strict
  inequality against `nums[mid]` in both range tests is only sound because `mid` is already
  excluded.
- **Making the far endpoint exclusive**, e.g. `nums[left] < target < nums[mid]`. Then targets
  sitting exactly at `left` (or at `right` in the mirrored branch) are silently discarded.
- **Mixing anchors between the two branches.** Using `nums[left]` in the branch that established
  `nums[mid..right]` is sorted destroys the partition argument, because `nums[left]` says nothing
  about the low run's range.
- **Physically un-rotating the array first** — finding the seam and building
  `nums[k:] + nums[:k]` — then binary searching. That is O(n) time and O(n) space, worse than
  the linear scan you were trying to beat, and it also returns the *wrong index* unless you map
  it back.
- **Claiming O(log n) while calling `nums.index(target)` or `target in nums`** anywhere. Both
  are O(n) on a Python list.
- **Silently assuming the array is actually rotated.** `k` is described as `1 <= k < n`, but the
  array is "possibly" rotated, and LeetCode does pass unrotated arrays. Handle it by not
  special-casing it at all.
- **Getting the case analysis right but only for the top-level array.** The reason the same two
  tests work at every level is that a slice of a rotated sorted array has the same shape — worth
  stating, because interviewers do ask "why is that still true after you shrink the window?"

---

# 19. Pattern Recognition

## Main Pattern

**Binary search with a structural case split**: at each probe, first determine which side is in
a state you can reason about, then use that side's endpoints to decide where the answer lives.
The generalisation is *binary search on any predicate that is locally decidable* — you do not
need the array to be globally sorted, only for one comparison to be able to eliminate half of it.

## What clues should make me think of it?

- An explicit **O(log n) requirement** on an array problem. That phrase means "each probe must
  eliminate a constant fraction", and there is essentially one technique for it.
- The input is described as **sorted, then perturbed in a bounded way** — rotated, with one
  element removed, with one element changed, with exactly one duplicate. Bounded damage means
  most of the order survives, and a case split can route around the damage.
- The array has **at most one "defect"** (here, one descent). Because a defect is a single
  position, cutting at `mid` guarantees at least one side is clean — that is the reusable core
  idea, not the specific comparison.
- Uniqueness is guaranteed. That is often the hint that a comparison-based test will be *exact*
  rather than merely suggestive.

## When should I NOT use this pattern?

- **When duplicates are allowed** and you need a worst-case guarantee. `[1,1,1,1,1,0,1]` cannot
  be searched in O(log n) by any comparison-based method — the seam is invisible until you have
  looked at Θ(n) elements. LeetCode 81 is exactly this, and its honest answer is "O(log n)
  average, O(n) worst case".
- **When the array is rotated more than once / arbitrarily permuted.** Two descents already
  break the "at least one clean half" argument, and with no bound on the number of descents a
  linear scan is optimal.
- **When you need every occurrence, or a range of occurrences.** Binary search finds *a*
  position; collecting all matches is Ω(output size).
- **When the array is short and searched once.** At `n = 5000` the scan takes microseconds; the
  reason to do this properly is the stated requirement and the interview, not throughput.

## Related pattern

*Find Minimum in Rotated Sorted Array* (LeetCode 153, problem 70 in this list) is the same input
shape with the target replaced by "the seam itself". It is a useful contrast: there you compare
`nums[mid]` against `nums[right]` and never against a target at all, and the loop converges with
`left < right` and `right = mid` rather than `left <= right` and `right = mid - 1`. The two
problems compose — section 21 uses 153 as a subroutine — but the loop shapes are genuinely
different, and mixing them up (using `right = mid` in this problem, or `left <= right` in that
one) is a reliable way to write an infinite loop. *Find Peak Element* (LeetCode 162) is the
purest form of the underlying idea: binary search where nothing is sorted at all, driven only by
a local comparison that guarantees a valid answer on one side.

---

# 20. Interview Follow-Ups

**"What if duplicates are allowed?"**
This is LeetCode 81, and the answer is that O(log n) becomes impossible. The test
`nums[left] <= nums[mid]` splits into three cases and the equality case is genuinely ambiguous:
in `[1,1,1,0,1]` and `[1,0,1,1,1]` the values at `left` and `mid` are equal in both, yet the seam
is on opposite sides. The standard patch is to add `elif nums[left] == nums[mid]: left += 1`,
which discards one element instead of half — correct, but Θ(n) in the worst case (an array of
all-equal values with one different element). The lower bound is real: take the family of arrays
consisting of `n - 1` ones and a single `0`, one array per position of the `0`, plus the all-ones
array. Any algorithm that probes fewer than `n - 1` positions leaves at least two of these
indistinguishable, and they have different answers for `target = 0`. So Ω(n) probes are necessary.
The right thing to say is "average O(log n), worst case O(n), and the worst case is unavoidable".

**"Can you also return how far the array was rotated?"**
Yes — that is the index of the minimum, LeetCode 153, found in O(log n) with the
`nums[mid] > nums[right] → left = mid + 1, else right = mid` loop shown in section 21. Once you
have it, the un-rotated position of the element at index `i` is `(i + k) % n`.

**"The array is rotated right instead of left."**
Nothing changes. A right rotation by `r` is a left rotation by `n - r`, and the algorithm never
uses the rotation amount — only the two-run shape, which is identical.

**"Search is called a million times on the same array."**
Find the seam once in O(log n) and store it; each subsequent query is a plain binary search on
the virtual sorted array `nums[(i + pivot) % n]`, which is simpler and slightly faster per query.
If you can afford O(n) memory and the value range is small (`|nums[i]| <= 10^4` here, so 20001
slots), a direct value → index table makes each query O(1) after an O(n) build.

**"Do it recursively."**
Same case analysis, recursing into one side. It is O(log n) stack depth rather than O(1) space —
strictly worse here, and Python's default recursion limit makes it a liability for no gain.

**"What if the array were rotated and you also had to insert into it?"**
Then the two-run invariant is not maintained by insertion, and you want a balanced BST or a
sorted container instead — the moment the structure has to *change*, an array-based binary
search stops being the right shape of answer.

---

# 21. Alternative Optimal Approach

**Find the seam first, then run one ordinary binary search.**

Two passes instead of one. Pass 1 locates the index of the minimum (the start of the low run)
by comparing `nums[mid]` against `nums[right]`: if `nums[mid] > nums[right]` then the seam is
strictly to the right of `mid`, otherwise `mid` itself might be the minimum. Pass 2 is a
textbook binary search over the **virtual** array `virtual[i] = nums[(i + pivot) % n]`, which is
fully sorted by construction; translate the found virtual index back with the same `% n`.

```python
from typing import List


class PivotSolution:
    def search(self, nums: List[int], target: int) -> int:
        n = len(nums)

        # Pass 1: locate the smallest element (the rotation point).
        left, right = 0, n - 1
        while left < right:
            mid = (left + right) // 2
            if nums[mid] > nums[right]:
                left = mid + 1        # the minimum is strictly right of mid
            else:
                right = mid           # mid could still be the minimum

        pivot = left

        # Pass 2: ordinary binary search over the *virtual* sorted array
        # virtual[i] = nums[(i + pivot) % n].
        left, right = 0, n - 1
        while left <= right:
            mid = (left + right) // 2
            real = (mid + pivot) % n
            if nums[real] == target:
                return real
            if nums[real] < target:
                left = mid + 1
            else:
                right = mid - 1

        return -1
```

- Time: **O(log n)** — two halving loops, so about `2·log2(n)` iterations instead of `log2(n)`.
  Same asymptotics, roughly twice the comparisons.
- Space: **O(1)**.

Verified equivalent to the one-pass version on every rotation of every array of size 1–9 and on
4000 random cases.

**Why the one-pass version is the better interview answer:**

- **One loop, one set of bounds, one place to be wrong.** The two-pass version needs *two
  different loop shapes* — `while left < right` with `right = mid` for the pivot search, and
  `while left <= right` with `right = mid - 1` for the search. Using the wrong pairing in either
  loop gives an infinite loop or a dropped element, and under interview pressure candidates
  routinely cross-contaminate them.
- **The modular index mapping is an extra place to introduce an off-by-one**, and if you instead
  choose "decide which segment can hold the target, then binary search that segment's real index
  range", you get two more boundary conditions (`pivot == 0`, and target compared against
  `nums[0]`) that must each be got right.
- **Half the comparisons.** Not asymptotically relevant, but the one-pass loop reads at most
  three array elements per iteration and runs half as many iterations.
- The one-pass version also states its own justification: "at least one half is sorted" is a
  sentence you can defend, whereas "find the pivot" invites the follow-up "prove your pivot loop
  terminates", which is a separate proof obligation.

**When the two-pass version is genuinely better:** if you need the rotation amount for something
else, or if you will search the same array many times (find the pivot once, then every query is
a clean textbook binary search). It is also easier to *prove* to a skeptical interviewer,
because pass 2 is a completely standard binary search with no case analysis at all.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search with a sorted-half case split
**Brute Force:** Linear scan for the target
**Brute Time:** O(n) — every comparison eliminates exactly one candidate
**Bottleneck:** `target < nums[mid]` is not decisive because the array is not globally sorted,
so a plain binary search can discard the half that holds the answer
**Key Insight:** A rotated sorted array has exactly one descent, so cutting at `mid` leaves at
least one half fully sorted; `nums[left] <= nums[mid]` says which, and a sorted half's
membership is a range test against its endpoints
**Optimal Algorithm:** Loop `left <= right`; return on `nums[mid] == target`; if
`nums[left] <= nums[mid]` keep the left half exactly when `nums[left] <= target < nums[mid]`,
else mirror the test with `nums[mid] < target <= nums[right]`
**Optimal Time:** O(log n) — the window at least halves every iteration, ≤ 13 steps at n = 5000
**Optimal Space:** O(1)
**Invariant:** If `target` is in `nums`, its index is in `[left, right]`; and the window is
always itself a rotated sorted array (two runs, first entirely above second)
**Main Edge Case:** `[4,5,6,7,0,1,2], target = 3` — inside the array's min–max range but present
in neither run
**Main Coding Trap:** `nums[left] <= nums[mid]` with `<=`, not `<` — otherwise `[2,0]` with
target 0 returns −1

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title, by the LeetCode slug
(`search-in-rotated-sorted-array`), by problem number (33) and by normalised filename turned up
nothing to audit.

If an implementation appears here later, the five things to check it against are: (a) is the
sortedness test written with `<=` rather than `<`, (b) is the loop condition `left <= right`
rather than `left < right`, (c) is `nums[mid] == target` tested *before* the case split, (d) are
the far endpoints inclusive in both range tests (`nums[left] <=` and `<= nums[right]`), and
(e) does each branch anchor its range test to the endpoints of the half it just proved sorted,
without borrowing the other branch's anchor.

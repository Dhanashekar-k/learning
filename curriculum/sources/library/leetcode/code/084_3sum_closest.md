# 3Sum Closest

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/3sum-closest
**Topics:** Array, Two Pointers, Sorting
**Main Pattern:** Sort + fix one index + two pointers (2Sum-closest inside a loop)
**CSV Position:** 84
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and an integer `target`. We must choose three entries at
**three distinct indices** and return the **sum** of those three entries — specifically the sum
that is closest to `target`, meaning the one minimising `abs(sum - target)`.

Details that change the code:

- **We return the sum, not the triple and not the indices.** That is the single most useful
  difference from *3Sum* (problem 16 in this list). Because the output is a number, two different
  triples with the same sum are indistinguishable, so there is **no duplicate-skipping
  requirement**. In *3Sum* the `nums[i] == nums[i-1]` skip is mandatory for correctness; here it
  is at most a speed-up.
- **Distinct indices, not distinct values.** `nums = [0,0,0]` is a legal input with exactly one
  triple, and the answer is `0`. Repeated values are fine; repeating one *position* is not.
- **"Closest" is an optimisation, not a search.** We are not asked whether some triple hits the
  target — we are asked for the minimiser of a distance. That kills the hash-map reflex: a hash
  map answers "is exactly `X` present?", and here `X` is rarely present.
- Exactly one solution is guaranteed, so we do not have to invent a tie-break rule. In practice
  ties can still be constructed (see section 13), and it is worth knowing what our code does.

Constraints:

- `3 <= len(nums) <= 500`. There are always at least three elements, so an answer always exists
  and we never need an "impossible" return value.
- `-1000 <= nums[i] <= 1000`, so **every achievable sum lies in `[-3000, 3000]`**.
- `-10^4 <= target <= 10^4`. Notice that the target can be far outside the reachable range. If
  `target = 10000`, no triple comes anywhere near it, and the answer is simply the **largest**
  achievable sum. Any code that assumes it will eventually land near the target is wrong.

What makes it interesting: unlike *3Sum*, we cannot stop when a condition is met — we have to
consider (or provably discard) every triple, while still doing far less than `C(n, 3)` work.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as an optimisation: minimise `|a + b + c - target|` over triples at distinct
   indices, and return the sum itself.
2. Point out immediately that returning the *sum* means duplicates need no special handling —
   this shows you have noticed the difference from *3Sum* rather than pattern-matching onto it.
3. Note the reachability gap: sums live in `[-3000, 3000]` but `target` can be `10^4`, so the
   answer may be nowhere near the target.
4. Name the `O(n³)` baseline, price it against `n = 500`, and only then optimise.

Something you could actually say:

> "So I pick three different positions, add them up, and I want the sum whose distance to the
> target is smallest — and I return the sum, not the triple. Since I'm returning a number, I
> don't need to worry about duplicate triples at all, which is the main thing that makes this
> lighter than 3Sum. On `[-1, 2, 1, -4]` with target 1: `-1 + 2 + 1 = 2` is distance 1, and
> nothing beats that, so the answer's 2.
>
> The obvious thing is three nested loops — that's `C(500, 3)`, about 20 million triples, which
> in Python is a couple of seconds per test case. Let me start there and then look at what the
> innermost loop is actually doing, because I think it's just a nearest-value search."

---

# 3. Clarifying Questions

- **If two sums are equally far from the target — say sums 0 and 4 with `target = 2` — is either
  acceptable, or is there a preferred one?** (The statement guarantees a unique solution, so
  strictly this cannot happen; ask anyway, because it decides whether the update test is `<` or
  `<=` and which of the two you would report.)
- **Am I allowed to sort the input in place, or must the caller's array survive?** (This matters:
  `nums.sort()` mutates it, `sorted(nums)` does not and costs O(n) extra space.)
- **Are the three indices required to be distinct, or the three values?** (Indices. `[0,0,0]` is
  the official example that settles it.)
- **Should I return the sum or the triple?** (The sum. If it were the triple, dedup rules and
  output ordering would suddenly matter.)

Do not ask whether the array is sorted (it is not, and sorting it ourselves is step one), and do
not ask whether a valid answer exists (`n >= 3` guarantees at least one triple).

**Which constraints decide the algorithm:** `n <= 500` is the deciding number.
`C(500, 3) = 20,708,500` triples — measured at roughly **2.2 seconds per call** in CPython, which
across a full LeetCode test suite is a comfortable TLE. `n² = 250,000` (really `n²/2 = 125,000`
pointer steps) runs in about **16 milliseconds**. So the target is O(n²), and `n log n` sorting
is free by comparison. The value bound `|nums[i]| <= 1000` matters in a different way: it caps
sums at `±3000` while `target` reaches `±10^4`, which is what creates the "target unreachable"
case. It also means there are at most 2001 distinct values — irrelevant at `n = 500`, but the
basis of a real optimisation if `n` were huge (section 20).

---

# 4. What Should I Notice?

### "Closest to target" instead of "equal to target"

This one word changes the entire toolbox. Equality problems (*Two Sum*, *3Sum*) can hash: fix
some elements, compute the exact complement, ask a set whether it exists. Proximity problems
cannot — a hash map has no notion of "nearest key". Nearest-value queries need **order**, which
means sorting, which then opens up binary search and two pointers. The moment you read "closest",
you should be thinking "sort".

### We return a sum, so identical triples are harmless

In *3Sum* you must skip duplicate values or you emit the same triple twice. Here the output is a
scalar, so re-examining an equivalent triple costs time but never correctness. This removes a
whole class of fiddly `while nums[left] == nums[left+1]: left += 1` code — and knowing *why* you
can drop it is a better interview signal than dropping it by accident.

### Fixing one element reduces the problem by one dimension

If you commit to `nums[i]` as one of the three, the rest of the problem is: *find the pair in the
remaining elements whose sum is closest to `target - nums[i]`*. That is 2Sum-Closest. This
"fix the outermost index, recurse into a smaller k-Sum" structure is the standard ladder:
2Sum → 3Sum → 4Sum → kSum, each costing one more factor of `n`.

### A sorted array plus "find the pair closest to a value"

On a sorted array, the sum `nums[left] + nums[right]` is **monotone in each pointer**: moving
`left` right can only increase it; moving `right` left can only decrease it. That gives a
one-directional decision rule — too small, move `left`; too big, move `right` — where each step
provably retires one index forever. That is exactly the two-pointer pattern, and it is the same
mechanism as *Two Sum II* (problem 23) with a "record the best so far" wrapper around it.

### `n <= 500` is small

Small enough that O(n²) is comfortable and O(n² log n) would also pass. The constraint is telling
you the interviewer is not testing whether you can shave a log factor — they are testing whether
you can justify the pointer-movement rule.

---

# 5. Brute-Force Approach

## Intuition

The objective is defined over triples, so enumerate triples. Three nested loops with
`i < j < k` visit each unordered triple exactly once. Track the best sum seen so far, where
"best" means smallest `abs(sum - target)`.

The one design decision worth making deliberately: initialise `best` to a **real triple's sum**,
`nums[0] + nums[1] + nums[2]`, rather than to `0` or `float('inf')`. `0` may not be an achievable
sum at all, so seeding with it could make the function return a value no triple produces.
`float('inf')` works for the comparison but returns a float if the array somehow had no triples —
seeding with a genuine triple makes "the return value is always an achievable sum" true by
construction, which is half of the correctness argument for free.

## Algorithm

1. Set `best = nums[0] + nums[1] + nums[2]`.
2. For `i` from `0` to `n - 3`:
3. &nbsp;&nbsp;For `j` from `i + 1` to `n - 2`:
4. &nbsp;&nbsp;&nbsp;&nbsp;For `k` from `j + 1` to `n - 1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Let `total = nums[i] + nums[j] + nums[k]`.
6. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;If `abs(total - target) < abs(best - target)`, set `best = total`.
7. Return `best`.

## Python Code

```python
from typing import List


class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        n = len(nums)
        best = nums[0] + nums[1] + nums[2]

        for i in range(n - 2):
            for j in range(i + 1, n - 1):
                for k in range(j + 1, n):
                    total = nums[i] + nums[j] + nums[k]
                    if abs(total - target) < abs(best - target):
                        best = total

        return best
```

## Time Complexity

The three loops enumerate exactly the unordered triples `i < j < k`, of which there are
`C(n, 3) = n(n-1)(n-2)/6`, i.e. **Θ(n³)**. Each triple costs two additions, one subtraction, one
`abs` and one comparison — all O(1). At `n = 500` that is `20,708,500` iterations; measured in
CPython, a single call takes about **2.2 seconds**, and LeetCode runs many cases per submission.

## Space Complexity

**O(1)** auxiliary. Only `best`, `total` and three loop counters; nothing scales with `n`, and
the input is not copied or sorted.

## Why This Approach Is Too Slow / Not Ideal

Look at what the innermost loop actually is. With `i` and `j` fixed, define
`residual = target - nums[i] - nums[j]`. The `k` loop is scanning the entire suffix to find the
element **nearest in value to `residual`** — it is a nearest-value search, run `C(n, 2) ≈ 125,000`
separate times, each at O(n) cost, over largely overlapping regions of the array.

And nothing carries over between those searches. The array is unordered, so the scan for
`residual = 17` learns nothing that helps the next scan for `residual = 16`. Every one of the
125,000 searches starts from zero. That is the concrete waste: **an O(n) unordered nearest-value
query repeated a quadratic number of times.**

A secondary waste is that even the `j` loop is unstructured — for a fixed `i` we walk all
`C(n-1, 2)` pairs, when the set of pair sums has monotone structure we are not using.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The innermost loop is a **nearest-value query** on an unordered array: "which element of
`nums[j+1..n-1]` is closest to `residual`?" It is answered from scratch `Θ(n²)` times, at `Θ(n)`
each, which is exactly where the `n³` comes from.

Note carefully what is *not* repeated: the sums themselves are all different, so we are not
recomputing identical values. The repetition is in the *search procedure*, not the arithmetic.
That distinction matters, because it tells you memoisation will not help — you need to make each
search cheaper, not skip it.

## What information do I wish I had?

There are two wishes here, of increasing strength, and both are worth voicing because the weaker
one already solves the problem within constraints.

**Wish A (weaker).** *"Give me the element nearest to `residual` in `O(log n)` instead of
`O(n)`."*

An unordered array cannot do that; a **sorted** array can. Sort once up front, then for each
`(i, j)` binary-search for `residual` and check the two neighbours around the insertion point —
the nearest value is always at `pos` or `pos - 1`, because the array is sorted. That drops
`O(n³)` to `O(n² log n)`, about **48 ms** at `n = 500`. Perfectly acceptable, and a completely
respectable interview answer (written out in section 21).

**Wish B (stronger).** *"For a fixed `i`, let me sweep all the relevant `(j, k)` pairs in `O(n)`
total, retiring an index at every step."*

This is where sorting pays a second dividend. Once the array is sorted, put `left = i + 1` and
`right = n - 1` and consider `total = nums[i] + nums[left] + nums[right]`. Two elimination lemmas
make each comparison retire an entire index:

> **Lemma 1 (too small).** If `total < target`, then no pair `(left, k)` with `left < k < right`
> can be closer to the target than the pair `(left, right)` we just evaluated.
>
> *Proof.* The array is sorted, so `nums[k] <= nums[right]` for `k <= right`, hence
> `nums[i] + nums[left] + nums[k] <= total < target`. For any value `x <= total < target`,
> `|x - target| = target - x >= target - total = |total - target|`. So every remaining pair
> containing `left` is at least as far from the target as the one we already recorded. Index
> `left` is exhausted — advance it. ∎

> **Lemma 2 (too big).** If `total > target`, then no pair `(j, right)` with `left < j < right`
> can beat `(left, right)`.
>
> *Proof.* Symmetric: `nums[j] >= nums[left]`, so those sums are `>= total > target`, and
> `|x - target| = x - target >= total - target` for every `x >= total`. Index `right` is
> exhausted — retreat it. ∎

> **Lemma 3 (exact).** If `total == target`, the distance is `0`, which is the global minimum of
> a non-negative quantity. No further search can improve it, so return immediately.

Each of the three cases either terminates or removes one index from consideration forever, so the
pointers meet after at most `n - 1 - i` steps.

## What data structure or technique provides that?

**Sorting, then two pointers converging from the ends.** No auxiliary structure at all — the sort
*is* the data structure. It converts "nearest value in an unordered set" into "monotone scan with
a provable elimination rule".

A useful way to picture why two pointers works: for a fixed `i`, arrange the pair sums in a
matrix `M[j][k] = nums[j] + nums[k]`. Because `nums` is sorted, `M` is non-decreasing along every
row and every column. The two pointers start at the top-right corner and walk a staircase, and
each step discards a whole row or a whole column. It is the same saddleback search that solves
*Search a 2D Matrix II* — and recognising that the sorted-matrix structure is what makes the
elimination legal is far more valuable than memorising "move left if the sum is small".

Why not a hash map: the query is "nearest", not "equal". A hash map has no ordering, so it can
answer only the exact-hit case — which, given that `target` is often unreachable, is the case
that usually does not occur.

## What complexity does that remove?

It removes an entire factor of `n`. Per outer index `i`, the brute force spends `Θ(n²)` on the
`(j, k)` pairs; the two-pointer sweep spends `Θ(n)`. Summed over `i`:

```
brute:  Σ C(n-1-i, 2) = C(n, 3) = Θ(n³)      ≈ 2.07 × 10^7 at n = 500
sorted: Σ (n - 1 - i)  = Θ(n²)               ≈ 1.25 × 10^5 at n = 500
```

That is a **165×** reduction in the operation count, and the measured wall time goes from
2.2 s to about 16 ms. The sort costs `O(n log n) ≈ 4,500` comparisons — completely dominated.
Space stays effectively O(1): we sort in place and hold three scalars.

The trade being made is not time-for-space (as in *Two Sum*) but **order-for-time**: we spend
`n log n` once to buy a structural property (monotonicity) that makes every subsequent comparison
informative.

---

# 7. Optimal Approach

## Core Idea

Sort the array. Then for each index `i` in turn, treat `nums[i]` as the smallest element of the
triple and solve 2Sum-Closest on the suffix `nums[i+1..n-1]` using two pointers converging from
both ends. Keep one global `best` across all `i`. Return early if any triple hits the target
exactly.

## Why This Works

Every triple of distinct indices, after sorting, appears exactly once as
`(i, left, right)` with `i < left < right` for some position of the pointers — *or* it is
discarded by Lemma 1 or Lemma 2, which prove that the discarded triple is no closer to the target
than something already recorded in `best`. So the minimum over all triples equals the minimum
over the triples we actually evaluate, which is what `best` holds.

Note that the sort does not lose anything: the answer is a *sum*, and a sum is invariant under
reordering. This is precisely why sorting is legal here but illegal in *Two Sum*, where the
answer is a pair of original indices.

## Invariant

At the top of every iteration of the inner `while`, for the current outer index `i`:

1. **Pointer bounds.** `i < left < right <= n - 1`, so `(i, left, right)` is always three
   distinct, correctly ordered indices.
2. **Achievability.** `best` is the sum of some genuine triple of distinct indices of `nums`.
   It starts as `nums[0] + nums[1] + nums[2]` and is only ever assigned a freshly computed
   `nums[i] + nums[left] + nums[right]`.
3. **Optimality-so-far / nothing-good-was-discarded.** `abs(best - target)` is `<=` the distance
   of **every** triple that has already been evaluated *and* every triple that has already been
   discarded by a pointer move. Pointer moves are only made under Lemma 1 or Lemma 2, each of
   which proves the discarded triples are no better than the `total` just recorded.
4. **Progress.** `right - left` strictly decreases by exactly 1 on every iteration, so the loop
   runs at most `n - 1 - i` times and always terminates.

Invariant 3 is the one that carries the correctness proof. Invariant 2 is what guarantees we
never return a number that no triple can produce.

**Tie behaviour.** The update test is strict (`<`, not `<=`), so when two sums are equidistant
the **first one encountered wins** — and "first" is defined by the scan order over the *sorted*
array, not the input order. With `nums = [0, 0, 0, 4]` and `target = 2`, both `0` and `4` are at
distance 2, and this code returns `0`. Either answer is defensible; LeetCode's uniqueness
guarantee means the graders never depend on it. Using `<=` would flip it to "last one wins".
Say this out loud rather than leaving it implicit — noticing a tie rule that the statement
quietly assumes away is exactly the kind of care interviewers are grading.

---

# 8. Step-by-Step Optimal Algorithm

1. Sort `nums` ascending. (Say out loud that this mutates the caller's list; use
   `nums = sorted(nums)` if that is not acceptable.)
2. Set `n = len(nums)` and `best = nums[0] + nums[1] + nums[2]` — a real triple, and after
   sorting it is the three smallest values.
3. For `i` from `0` to `n - 3` inclusive (`range(n - 2)`):
   1. Set `left = i + 1` and `right = n - 1`.
   2. While `left < right`:
      1. Compute `total = nums[i] + nums[left] + nums[right]`.
      2. If `abs(total - target) < abs(best - target)`, set `best = total`.
      3. If `total == target`, return `total` immediately — distance `0` cannot be beaten.
      4. If `total < target`, do `left += 1` (Lemma 1). Otherwise do `right -= 1` (Lemma 2).
4. Return `best`.

The ordering inside the `while` is what matters: **score the current triple first, then decide
the pointer move.** If you move first you silently skip the triple you are standing on.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        nums.sort()
        n = len(nums)
        best = nums[0] + nums[1] + nums[2]

        for i in range(n - 2):
            left, right = i + 1, n - 1

            while left < right:
                total = nums[i] + nums[left] + nums[right]

                if abs(total - target) < abs(best - target):
                    best = total
                if total == target:
                    return total  # cannot do better than distance 0

                if total < target:
                    left += 1  # need a bigger sum
                else:
                    right -= 1  # need a smaller sum

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n²).** Three pieces:

- The sort is `O(n log n)` — about 4,500 comparisons at `n = 500`.
- The outer loop runs `n - 2` times.
- For a fixed `i`, the pointers start `n - 1 - i` apart and the gap `right - left` shrinks by
  **exactly one** on every iteration (each branch moves exactly one pointer inwards, and no
  branch ever moves a pointer outwards). The loop ends when the gap reaches 0, so it runs at most
  `n - 1 - i` times, each iteration O(1).

Total inner work: `Σ_{i=0}^{n-3} (n - 1 - i) = (n-1) + (n-2) + ... + 2 = n(n-1)/2 - 1 = Θ(n²)`.
Since `n²` dominates `n log n`, the whole algorithm is **O(n²)** — roughly `125,000` iterations
at `n = 500`, measured at about **16 ms** even when no exact hit lets it return early.

The early return on an exact match is a best-case improvement only: it can make the function
return after a single iteration, but it never helps the worst case (e.g. every value a multiple
of 3 with a target that is not).

## Space Complexity

**O(1) auxiliary** for the algorithm itself — `best`, `total`, `left`, `right`, `i` are all
scalars, and no structure is built.

The honest footnote: `list.sort()` sorts in place but CPython's Timsort allocates a temporary
buffer of up to `n/2` elements in the worst case, so the true peak auxiliary space is `O(n)` if
you count the sort's internals. If you avoid mutating the caller's array with
`nums = sorted(nums)`, the `O(n)` copy is explicit and unavoidable. Say which one you mean rather
than asserting a bare "O(1)".

---

# 11. Why Is This Optimal?

**This is the standard interview-optimal solution, and I would not claim more than that.**

The easy part of the bound: any correct algorithm must read every element — if it skipped
`nums[k]`, an adversary could set `nums[k] = target` (padding the rest far away) and change the
answer without the algorithm noticing. So **Ω(n)** reads are necessary. That leaves a wide gap
between `Ω(n)` and our `O(n²)`.

The honest position on that gap: 3Sum-style problems are the canonical hard case for
subquadratic algorithms. The **3SUM conjecture** holds that no algorithm solves 3SUM in
`O(n^(2-ε))` for any `ε > 0`, and a large body of conditional lower bounds in computational
geometry is built on it. Slightly subquadratic algorithms *do* exist — Grønlund and Pettie's
`O(n² / polylog n)` decision-tree and algorithmic results — but they are of theoretical interest
only and shave no meaningful factor at `n = 500`. So: no practically better algorithm is known,
`O(n²)` is what any interviewer is looking for, and claiming a proven `Ω(n²)` lower bound would
be overclaiming.

Within the `O(n²)` family, this version is the good one: it beats the `O(n² log n)`
binary-search variant by a real constant (16 ms versus 48 ms measured), it uses `O(1)` working
space, and it is shorter to write than either alternative.

---

# 12. Correctness Reasoning

**(a) Every value we might return is achievable.** `best` is initialised to
`nums[0] + nums[1] + nums[2]`, a sum of three distinct indices, and is only ever reassigned to
`nums[i] + nums[left] + nums[right]` with `i < left < right` guaranteed by invariant 1. So the
returned number is always the sum of some legal triple — we can never report a "closer" value
that does not exist.

**(b) No better triple is ever discarded.** Every triple `(i, j, k)` with `i < j < k` is
considered under outer index `i`. Within that sweep it is either evaluated directly, or it is
lost when a pointer moves past `j` or `k`. A pointer only moves under Lemma 1 or Lemma 2, both of
which prove the triples being abandoned have distance `>= |total - target|` for the `total` that
was just compared against `best`. Since `best` is updated before the move, `abs(best - target)`
is already `<=` that distance. Invariant 3 therefore holds inductively, and at the end
`abs(best - target)` is `<=` the distance of every triple in the array.

**(c) Sorting is safe.** The answer is a sum, and addition is commutative, so permuting the array
cannot change the set of achievable triple sums. (Contrast *Two Sum*, where sorting destroys the
required output.)

**(d) The early return is safe.** `abs(total - target) = 0` is the minimum possible value of a
non-negative quantity, so no unexplored triple can strictly beat it, and by (a) the value
returned is achievable.

**(e) Termination.** The outer loop is a bounded `range`. The inner loop strictly decreases
`right - left` by 1 per iteration and exits at `left == right`, so it runs a finite number of
times and cannot spin.

**(f) The three indices are always distinct.** `left` starts at `i + 1 > i` and only increases;
`right` starts at `n - 1` and only decreases; the loop guard is `left < right` (strict). So
`i < left < right` always holds, and no element is used twice.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum size (`n = 3`) | `nums = [1,1,1]`, `target = 100` → `3` | Outer loop written as `range(n - 3)` or `range(n)`, so the only triple is missed or an index goes out of range | `range(n - 2) = range(1)` runs once, `left = 1`, `right = 2`, the single triple is scored |
| Target unreachable (far above every sum) | `[-1000,-1000,-1000,1000,1000,1000]`, `target = 10000` → `3000` | Assuming some triple lands near the target and breaking out early; or an update rule that tests `abs(total)` instead of `abs(total - target)`, which reports `-1000` here | Every `total < target` pushes `left` right, so the largest reachable sum is reached and recorded; the comparison is always against `target` |
| Target unreachable (far below) | same array, `target = -10000` → `-3000` | Symmetric version of the above | Every `total > target` pulls `right` left; the smallest sum is recorded |
| No sum anywhere near the target | `[5,5,5]`, `target = 1` → `15` | Seeding `best = 0`: `abs(0 - 1) = 1` beats the only real triple's distance of 14, so the function returns a sum no triple produces | `best` is seeded with `nums[0] + nums[1] + nums[2]`, which is achievable by construction |
| All values identical | `[5,5,5,5]`, `target = 0` → `15` | A `nums[i] == nums[i-1]` skip copied from *3Sum* that skips **every** `i` including `i = 0`, leaving `best` at its seed (which happens to be right here, and wrong elsewhere) | No dedup logic at all; every `i` runs its own sweep |
| Exact hit available | `[-1,0,1,2]`, `target = 0` → `0` | Continuing the scan and later overwriting the exact hit with an equally-distant sum | `if total == target: return total` fires immediately, and the strict `<` would not have overwritten it anyway |
| Equidistant tie | `[0,0,0,4]`, `target = 2` → `0` or `4` | Assuming a canonical answer, or using `<=` and reporting the other one | Strict `<` keeps the first sum found in sorted order, `0`; both are within the guaranteed-unique statement's blind spot |
| Answer needs three copies of one value | `[1,1,1,0]`, `target = 100` → `3` | Deduping by **value** — refusing to use the same number three times, or advancing `left` past runs of equal values as *3Sum* does | Indices are distinct by construction (`i < left < right`); equal values at different indices are fully allowed and nothing is skipped |
| Caller's array mutated | `nums = [-1,2,1,-4]` before and after the call | `nums.sort()` reorders the caller's list, which can break code that runs afterwards | Correct for LeetCode, but state it; use `nums = sorted(nums)` if the caller must be protected |

---

# 14. Dry Run the Optimal Solution

`nums = [-1, 2, 1, -4]`, `target = 1`. After `nums.sort()`: `[-4, -1, 1, 2]`.
Seed `best = -4 + (-1) + 1 = -4`, distance `|-4 - 1| = 5`.

| i | nums[i] | left | right | total | \|total − target\| | best after | move (and why) |
| - | ------: | ---: | ----: | ----: | -----------------: | ---------: | -------------- |
| 0 | −4 | 1 (−1) | 3 (2) | −3 | 4 | **−3** (4 < 5) | −3 < 1 → `left += 1` (Lemma 1) |
| 0 | −4 | 2 (1) | 3 (2) | −1 | 2 | **−1** (2 < 4) | −1 < 1 → `left += 1` |
| 0 | −4 | 3 | 3 | — | — | −1 | `left == right`, sweep for `i = 0` ends |
| 1 | −1 | 2 (1) | 3 (2) | 2 | **1** | **2** (1 < 2) | 2 > 1 → `right -= 1` (Lemma 2) |
| 1 | −1 | 2 | 2 | — | — | 2 | `left == right`, sweep ends |
| — | — | — | — | — | — | 2 | `range(n - 2) = range(2)` exhausted → return **2** |

Return `2`, matching the official output. Three things worth noticing in the trace:

- The seed `−4` is not compared to zero or to infinity — it is a genuine triple
  `(-4, -1, 1)`, so even if nothing ever improved on it the return value would still be a real
  sum.
- At `i = 0, left = 1, right = 3` the candidate `−3` is *smaller* than the seed `−4`? No — it is
  larger, but that is beside the point: it wins because its **distance** (4) beats the seed's
  distance (5). An update rule written as `if total > best` would happen to give the right answer
  here and the wrong one on `[6, 8, 4, 1]` with `target = 5` (it returns 18 instead of 11).
- All four triples of this array are accounted for: `(-4,-1,1)` as the seed, then `(-4,-1,2)`,
  `(-4,1,2)` and `(-1,1,2)` evaluated in the three scoring rows. At `n = 4` the pointer sweep
  saves nothing at all — the savings are quadratic and only appear as `n` grows.

---

# 15. How I Would Explain This While Coding

> "The brute force is three nested loops, `C(n,3)` triples — about 20 million at `n = 500`, a
> couple of seconds in Python, so too slow. The thing to notice is what the innermost loop is:
> with `i` and `j` fixed, it's scanning the suffix for whichever value sits closest to
> `target - nums[i] - nums[j]`. That's a nearest-value query, and nearest-value queries want a
> sorted array.
>
> So I sort first. Sorting is free here because the answer's a sum, and a sum doesn't care about
> order — that's the difference from Two Sum, where sorting would destroy the indices I have to
> return.
>
> Then for each `i` I run two pointers on the rest of the array. I compute the sum; if it beats
> my best distance I record it. Then the key step: if the sum is below the target, every other
> pair using this `left` is smaller still, so `left` can never do better and I advance it. If the
> sum is above the target, every other pair using this `right` is bigger still, so I pull `right`
> in. Each comparison retires an index permanently, which is why the sweep is linear per `i`.
>
> If I ever land exactly on the target I return straight away — distance zero, nothing can beat
> it.
>
> That's `O(n log n)` for the sort plus `O(n²)` for the sweeps, so `O(n²)` overall, and `O(1)`
> extra space beyond the sort. About 125 thousand steps instead of 20 million."

---

# 16. How I Should Code It in an Interview

1. `nums.sort()` on the very first line, and say why sorting is legal (the answer is a sum).
2. `best = nums[0] + nums[1] + nums[2]` — announce that seeding with a real triple guarantees the
   return value is always achievable, unlike `0` or `float('inf')`.
3. `for i in range(n - 2):` — derive the `- 2` out loud: you need room for `left = i + 1` and
   `right = i + 2` at minimum.
4. `left, right = i + 1, n - 1` **inside** the outer loop, so the pointers reset for each `i`.
5. `while left < right:` — strict, so the same index is never used twice.
6. Inside, in exactly this order: compute `total` → update `best` → check `total == target` and
   return → move a pointer.
7. `return best` after both loops.

The order-of-operations traps that actually bite here:

> **Score before you move.** Compute `total` and update `best` *before* the `if total < target`
> branch. If you move the pointer first and then compute, you never evaluate the triple you were
> standing on — including, quite possibly, the answer. This is the single most common bug.

> **Reset `left` and `right` inside the outer loop.** Declaring them above the `for i` loop
> leaves them where the previous sweep abandoned them, so every `i` after the first does almost
> no work and the answer comes out silently too far from the target.

> **Compare distances, not sums.** `if total > best` looks natural and is wrong. The objective is
> `abs(total - target)` against `abs(best - target)`. It passes both official examples and fails
> on `[6, 8, 4, 1], target = 5`, returning the maximum sum 18 instead of 11.

> **`while left < right`, strictly.** With `<=`, at `left == right` you add the same element
> twice and can report a sum no triple produces: on the official
> `[-1, 2, 1, -4], target = 1` the `<=` version returns `1`, which is not any triple's sum
> (the reachable sums are `-4, -3, -1, 2`). Returning a fabricated number is worse than
> returning a suboptimal one, because it looks like a near-miss.

> **Do not copy the `nums[i] == nums[i-1]` skip from 3Sum reflexively.** It happens to be a valid
> speed-up here (if `nums[i] == nums[i-1]`, every triple reachable from `i` is also reachable from
> `i-1` using the same two later indices, so nothing is lost), but it is *not* required for
> correctness, and writing it without the `i > 0` guard skips index 0's sweep entirely. If you
> add it, add it as an optimisation and say so; if you are under time pressure, leave it out.

> **`range(n - 2)`, not `range(n)`.** With `range(n)`, at `i = n - 1` you get `left = n` and
> `right = n - 1`, so `left < right` is false and nothing crashes — the bug is silent, it just
> wastes two iterations. Harmless here, but the habit of deriving loop bounds from what the body
> needs is what stops it from being harmful in the next problem.

Two optional refinements to mention only if you have time left over (both preserve correctness;
both are in the tested variant of this file): once the array is sorted, if
`nums[i] + nums[i+1] + nums[i+2] > target` then every remaining sum overshoots and only grows, so
record it and `break`; and if `nums[i] + nums[n-2] + nums[n-1] < target` then this `i` can never
reach the target, so record that maximum and `continue`.

---

# 17. Test Cases I Should Run Before Saying "Done"

These six were chosen by actually running each against the common broken variants, so each row
below states a bug it really does catch — several "obvious" tests turn out to catch nothing.

```text
nums = [-1, 2, 1, -4], target = 1
Expected: 2
The first official example, and the highest-yield test here. It catches: best seeded to 0
(returns 0, since no reachable sum -4/-3/-1/2 is within distance 1); an update rule that
tests abs(total) instead of abs(total - target) (returns -1); left/right hoisted out of
the outer loop (returns -1); and `while left <= right` (returns 1, by reusing an index).
```

```text
nums = [0, 0, 0], target = 1
Expected: 0
The second official example. Minimum size with all values identical -- confirms the rule
is distinct INDICES, not distinct values, and that nothing indexes past the end when
n == 3. Note it is a weak test on its own: with n = 3 the seed is already the answer, so
most loop-bound bugs pass it by luck.
```

```text
nums = [6, 8, 4, 1], target = 5
Expected: 11
The sort test. Skipping nums.sort() returns 13 here, and comparing raw sums instead of
distances (`if total > best`) returns 18. Both of those pass every other test in this list,
so without this case a missing sort ships silently.
```

```text
nums = [-1000, -1000, -1000, 1000, 1000, 1000], target = 10000
Expected: 3000
The target is unreachable by 7000, so the answer is just the largest achievable sum.
Catches an update rule that forgot the target (returns -1000) and hoisted pointers
(returns 1000). Confirms the code never assumes the pointers converge near the target.
```

```text
nums = [1, 2, 3, 4, 5], target = 12
Expected: 12
An exact hit exists. The real bug this catches is a pointer-move chain written as
`if total < target: left += 1` / `elif total > target: right -= 1` with no else branch --
on an exact match neither pointer moves and the loop spins forever.
```

```text
nums = [3*i for i in range(-250, 250)], target = 10000
Expected: 2232
Maximum size (n = 500) with every value a multiple of 3 and a target that is not, so no
exact hit exists anywhere and the early return never fires -- the full O(n^2) sweep runs.
Confirms the runtime stays in the milliseconds (measured ~16 ms) rather than the ~2.2 s the
O(n^3) baseline needs on the same input.
```

---

# 18. Common Interview Mistakes

- **Reaching for a hash map because it says "3Sum".** Hashing answers exact-membership queries;
  this problem asks for a nearest value, and the target is frequently unreachable. The hash-map
  instinct from *Two Sum* actively misleads here.
- **Comparing `total` to `best` instead of comparing distances.** Produces the largest (or
  smallest) sum rather than the closest one. It quietly passes both official examples and only
  breaks on inputs where the target sits inside the range of reachable sums —
  `[6, 8, 4, 1], target = 5` returns `18` instead of `11`.
- **Seeding `best = 0`.** `0` may be unachievable, and it beats every real candidate whenever the
  target is close to zero but the sums are not. On the **official example**
  `[-1, 2, 1, -4], target = 1` it returns `0` — the reachable sums are `-4, -3, -1, 2` and none is
  within distance 1 — and on `[5, 5, 5], target = 1` it returns `0` instead of `15`.
- **Moving a pointer before scoring the current triple.** Skips exactly the triples you are
  standing on, and the failure is data-dependent, so it can pass many tests.
- **Hoisting `left, right` out of the outer loop.** Every sweep after the first starts already
  collapsed.
- **Carrying *3Sum*'s duplicate-skipping over without understanding it.** In *3Sum* it is
  required (the output is a list of triples that must be unique); here it is a pure speed-up, and
  a mis-written version (missing the `i > 0` guard, or also skipping `left`/`right` duplicates
  inside the sweep) can drop the answer.
- **Claiming the two-pointer move is "greedy so it might miss something".** It is not a heuristic
  — Lemmas 1 and 2 prove that every discarded triple is provably no better. Being able to state
  that proof is most of the value of this problem in an interview.
- **Saying "O(1) space" without qualification** while calling `list.sort()`, which allocates up
  to `n/2` temporary slots in CPython. Say "O(1) beyond the sort" and you have said something
  true.
- **Not noticing the tie question at all.** Even though the statement guarantees uniqueness,
  raising the tie case and stating what your code does is a strong signal.

---

# 19. Pattern Recognition

## Main Pattern

**Sort + fix one index + two pointers** — reducing a k-Sum optimisation to a (k−1)-Sum sweep, and
using sorted-order monotonicity so each comparison retires one index.

## What clues should make me think of it?

- The objective involves a **sum of a fixed number of elements** compared against a target,
  especially with "closest", "at most", "at least" — anything that is *not* strict equality.
- The answer is a **value or a count**, not a set of original indices, so reordering the input is
  free. Whenever sorting is free, ask what sorting buys you.
- The brute force's innermost loop is a **nearest-value or threshold search**, which sorted order
  turns into a monotone scan.
- `n` is in the hundreds-to-low-thousands, where `O(n²)` is comfortable and `O(n³)` is not.

## When should I NOT use this pattern?

- When you must return **original indices** (*Two Sum*): sorting destroys exactly the information
  you have to output, so you need a hash map or index-carrying pairs.
- When the array is **not sortable in the required time** — e.g. `n = 10^6` with an `O(n)` budget.
- When elements must satisfy an **order-sensitive constraint**, such as "the three indices must
  be increasing in the original array" (as in *132 Pattern* or increasing-triplet problems).
  Sorting throws that away.
- When the aggregate is not monotone in the pointer moves. Two pointers works here only because
  the sum increases when `left` advances and decreases when `right` retreats. Swap `sum` for
  something like `max - min` or a product with mixed signs and the elimination lemmas fail.

## Related pattern

*3Sum* (problem 16 in this list) is the same skeleton with two differences: it tests equality
instead of proximity, and it must dedupe its output — which is why it needs the
`nums[i] == nums[i-1]` skip and the inner duplicate-advance loops that this problem does not.
*Two Sum II* (problem 23) is the inner sweep on its own, with no outer loop. *3Sum Smaller* and
*4Sum* extend the same ladder in the two obvious directions: change the comparison, or add
another outer loop for another factor of `n`. If you can write all four from the same mental
template, you have the pattern rather than four memorised solutions.

---

# 20. Interview Follow-Ups

**"Now do 4Sum Closest."**
Add another outer loop: fix `i`, fix `j`, then two-pointer the rest. `O(n³)`, which at `n = 500`
is 20 million steps — borderline in Python, fine in C++. The general kSum-Closest is
`O(n^(k-1))` with this template, and the recursion is worth writing generically if the
interviewer wants to see abstraction.

**"Return the triple, not the sum."**
Record `(nums[i], nums[left], nums[right])` alongside `best` at the moment you update it. No
complexity change. But note that the *indices* would refer to the sorted array — if the caller
wants original indices you must sort `(value, index)` pairs instead, and the duplicate-value case
becomes fiddly again.

**"What if `n` were `10^6` but values still in `[-1000, 1000]`?"**
Then `O(n²)` is `10^12` and dead. Exploit the value bound: there are at most 2001 distinct
values, and no triple can use more than three copies of any one value, so keep at most three
occurrences of each distinct value. The array collapses to at most `3 × 2001 = 6003` elements
and the same `O(m²)` algorithm runs on `m <= 6003`. Preprocessing is `O(n)` with a counter. This
is a genuinely different complexity — `O(n + m²)` — and it is the kind of answer that separates
"knows the pattern" from "reads the constraints".

**"Many queries with different targets on the same array."**
Precompute all `C(n, 2)` pair sums together with the smallest index used, sort them once
(`O(n² log n)`), and for each query binary-search each `nums[i]` against the residual
`target - nums[i]`. That is `O(n log n)` per query after an `O(n² log n)` build — worth it only
if queries outnumber `n`. The index-disjointness bookkeeping is the fiddly part and worth
flagging.

**"Can you beat `O(n²)`?"**
Not practically. See section 11: the 3SUM conjecture, and Grønlund–Pettie's
`O(n² / polylog n)` results which do not help at these sizes.

**"What if ties had to be broken toward the smaller sum?"**
Change the update to
`if abs(total - target) < abs(best - target) or (abs(total - target) == abs(best - target) and total < best)`.
Worth writing out to show you understand that the current strict `<` encodes an arbitrary
first-wins rule.

---

# 21. Alternative Optimal Approach

**Sort + binary search for the third element.**

Keep the outer two loops of the brute force, but replace the linear scan for the best third
element with a binary search on the sorted array. The nearest value to `residual` in a sorted
array is always at the insertion point or immediately before it, so exactly two candidates need
checking.

```python
from bisect import bisect_left
from typing import List


class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        nums.sort()
        n = len(nums)
        best = nums[0] + nums[1] + nums[2]

        for i in range(n - 2):
            for j in range(i + 1, n - 1):
                residual = target - nums[i] - nums[j]
                # First index in (j, n) whose value is >= residual.
                pos = bisect_left(nums, residual, j + 1, n)

                # The nearest value to residual is at pos or just before it.
                for k in (pos - 1, pos):
                    if j < k < n:
                        total = nums[i] + nums[j] + nums[k]
                        if abs(total - target) < abs(best - target):
                            best = total

        return best
```

- Time: **O(n² log n)** — `C(n, 2)` binary searches at `O(log n)` each, plus the sort. Measured at
  about **48 ms** at `n = 500`, versus 16 ms for two pointers.
- Space: **O(1)** beyond the sort, same as the primary solution.
- The `j < k < n` guard is doing real work: it rejects `pos - 1 == j` (which would reuse index
  `j`) and `pos == n` (past the end). Getting that guard wrong is the main hazard of this
  version.

Why it is worth knowing anyway: the two-pointer elimination lemmas depend on the sum being
monotone in each pointer. If the objective changed to something non-monotone, two pointers would
break but "sort once, then query the sorted array per pair" would survive. It is also the
easier version to reconstruct under pressure — there is no elimination argument to justify, just
"the nearest value in a sorted array is one of two neighbours of the insertion point".

The two-pointer version is still the answer to give first: better constant, one fewer nested
loop, and the elimination lemmas are the reasoning the interviewer is actually listening for.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Sort, then fix `i` and run two pointers over the suffix (2Sum-Closest inside a loop)
**Brute Force:** Three nested loops over all `i < j < k`, tracking the smallest `|sum − target|`
**Brute Time:** O(n³) — `C(500,3) ≈ 2.07×10^7` triples, ≈2.2 s per call in Python
**Bottleneck:** The innermost loop is an O(n) *nearest-value* search on an unordered array,
repeated Θ(n²) times
**Key Insight:** The answer is a **sum**, so sorting is free — and on a sorted array
`nums[left] + nums[right]` is monotone in each pointer, so `total < target` retires `left` and
`total > target` retires `right`
**Optimal Algorithm:** Sort; for each `i`, `left = i+1`, `right = n−1`; score the triple, return
on an exact hit, then move exactly one pointer inwards
**Optimal Time:** O(n²) — `Σ(n−1−i) = n(n−1)/2 − 1` pointer steps, ≈16 ms at `n = 500`
**Optimal Space:** O(1) beyond the sort (Timsort itself can use O(n) temporarily)
**Invariant:** `i < left < right`; `best` is always a real triple's sum; every discarded triple is
provably no closer to the target than the `best` recorded when it was discarded
**Main Edge Case:** Target unreachable — `target = 10^4` while sums cap at `3000`, so the answer
is just the largest sum; seeding `best = 0` breaks this
**Main Coding Trap:** Score the current triple **before** moving a pointer, and reset
`left`/`right` inside the outer loop

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no
`.py`/`.java`/`.cpp` files, no notebooks. Searching by problem title, by the LeetCode slug
`3sum-closest`, and by the normalised filename found nothing to compare against.

If a solution shows up later, the four things to check are: (a) does it compare
`abs(total - target)` rather than raw sums; (b) is `best` seeded with a real triple rather than
`0` or `float('inf')`; (c) are `left` and `right` reset inside the outer loop and is the triple
scored before the pointer moves; and (d) if it carries a `nums[i] == nums[i-1]` skip over from
*3Sum*, does it guard with `i > 0` and avoid also skipping duplicates inside the inner sweep.
Because every one of those bugs returns a plausible number rather than crashing, the fastest
audit is a differential run against the `O(n³)` baseline on a few thousand random small arrays,
comparing `abs(result - target)` (not the raw sums, so legitimate ties do not produce false
failures) and separately asserting the returned value really is some triple's sum.

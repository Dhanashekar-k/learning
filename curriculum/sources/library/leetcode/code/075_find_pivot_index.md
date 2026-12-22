# Find Pivot Index

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/find-pivot-index
**Topics:** Array, Prefix Sum
**Main Pattern:** Running prefix sum against a precomputed total — `right = total - left - nums[i]`
**CSV Position:** 75
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums`, find an index `i` such that everything **strictly** to the left of
`i` sums to the same value as everything **strictly** to the right of `i`. Return the smallest such
index, or `-1` if there is none.

The wording carries three details that decide the code:

- **The element at the pivot belongs to neither side.** `nums[i]` is excluded from both sums. It
  sits on the fulcrum, not on a pan. Getting this wrong is the single most common bug in the
  problem, and it is invisible on arrays where `nums[i]` happens to be 0.
- **An empty side sums to 0.** So `i = 0` is a genuine candidate whenever `nums[1:]` sums to zero,
  and `i = n - 1` is a candidate whenever `nums[:n-1]` sums to zero. Official Example 3,
  `[2, 1, -1] → 0`, exists purely to make you handle this. There is no "the pivot must have
  elements on both sides" rule.
- **Leftmost wins.** Several indices can qualify — `[-2, 2, -2]` qualifies at 0, 1 *and* 2 — and
  only the smallest is accepted. So scan left to right and return on the first hit.

Constraints:

- `1 <= nums.length <= 10^4` — the array is never empty, so there is always at least one index to
  test.
- `-1000 <= nums[i] <= 1000` — **values may be negative or zero**. This is not decoration; it
  destroys the most tempting shortcut in the problem (section 4).

Two consequences of the value bound worth having in your pocket: the total is at most
`10^4 × 1000 = 10^7` in magnitude, so it fits in a 32-bit int with room to spare — no overflow
discussion needed even in Java or C++ — and there is no way to bucket or index by value.

(LeetCode 1991, *Find the Middle Index in Array*, is the identical problem with different flavour
text. If you have solved one you have solved the other.)

---

# 2. What Should I Say First in an Interview?

The order that works:

1. Restate it with the exclusion made explicit — "left of `i`, not including `i`; right of `i`, not
   including `i`".
2. Immediately raise the empty-side convention, because it is the part most people get wrong and
   raising it shows you read carefully.
3. Confirm "leftmost" and confirm negatives are allowed.
4. Do one example by hand, including a zero-length side.
5. Name the O(n²) baseline and say what is obviously wasteful about it before writing anything.

Something you could actually say:

> "So for each index I compare the sum of everything before it against the sum of everything after
> it, and the index itself counts for neither side. On `[1,7,3,6,5,6]`, index 3 gives me
> `1+7+3 = 11` on the left and `5+6 = 11` on the right, so that's the answer. And I want to check
> — an empty side is 0, right? So `[2,1,-1]` returns 0 because the left is empty and the right is
> `1 + (-1) = 0`. Good. Values can be negative, which I suspect matters.
>
> The direct approach is: for every index, sum the prefix and sum the suffix. That's O(n²) and at
> `n = 10^4` it's about 10⁸ additions, which is far too slow in Python. But I'm recomputing almost
> the same sum every time, so there should be a way to carry it."

---

# 3. Clarifying Questions

- Is the element at the pivot index included in either sum? (No — but say it out loud; if the
  interviewer's variant *does* include it, the identity in section 6 changes and so does the code.)
- Does an empty side count as 0, or is an index with nothing on one side disqualified? (Here: 0,
  which makes indices 0 and `n-1` legal answers.)
- If several indices work, which one do you want — leftmost, rightmost, any, or all of them?
- Can values be negative or zero? (Yes, `-1000 <= nums[i]`, and this is the fact the algorithm
  turns on.)
- Is the array guaranteed non-empty? (Yes, `1 <= nums.length`. Worth confirming, because a
  length-1 array must return 0, not -1, and that surprises people.)
- Am I allowed to modify `nums`? (Not needed here, but it tells you whether an in-place prefix
  rewrite is on the table.)

**Which constraints actually decide the algorithm:** `n <= 10^4` makes O(n²) about 10⁸ element
additions — measured at **1.7 s** in CPython for `[1] * 10000`, against **0.6 ms** for the linear
version, a factor of roughly 2700. So the size rules out the brute force decisively. The value
bound `|nums[i]| <= 1000` guarantees `|total| <= 10^7`, which is why we can compute one grand total
up front and subtract from it without any overflow anxiety. And the *sign* of the values is what
rules out every "stop early / binary search / converge two pointers" idea — see the next section.

---

# 4. What Should I Notice?

### The same prefix is being summed over and over

The question asks about `sum(nums[:i])` for every `i`. Those `n` sums are not independent:
`sum(nums[:i+1])` is `sum(nums[:i]) + nums[i]`. Any time a problem asks for a family of range sums
over a *fixed* array, the answer is a prefix sum — either materialised as an array, or carried in
a single accumulator if you only ever move one step at a time. Here we only ever move one step at
a time, so an accumulator is enough.

### The three quantities are not independent either

For every index `i`, the array is partitioned exactly three ways:

```
sum(left of i)  +  nums[i]  +  sum(right of i)  =  sum(nums)
```

That is an identity, not an algorithm — but it is the whole solution, because it says the right
side is **not a second thing to compute**. If I know the grand total (one O(n) pass) and I know the
left sum (carried as I walk), then

```
right = total - left - nums[i]
```

and the test `left == right` becomes `left == total - left - nums[i]`, or equivalently
`2 * left + nums[i] == total`. One scan, two integers, no second array. Noticing that a sum
decomposition lets you *derive* one side from the other instead of computing it is the transferable
skill in this problem.

### "Leftmost pivot index"

Return on the first hit while scanning upward, and the leftmost requirement is satisfied for free —
no candidate list, no `min()`. It also means the loop is allowed to exit early, which is worth
saying but does not improve the asymptotic cost, because `sum(nums)` has already touched every
element.

### "Left sum is 0 if there are no elements to the left"

Zero is the identity for addition, so if you initialise `left_sum = 0` *before* the loop and only
add `nums[i]` *after* testing index `i`, both boundary cases are handled by the general code. No
`if i == 0` branch, no `if i == n - 1` branch. Any solution that special-cases the ends is a
solution that has not been set up correctly.

### Negative values kill the monotone shortcut — this is the real trap

If every value were non-negative, `left_sum` would be non-decreasing in `i` and `right_sum`
non-increasing, so `left_sum - right_sum` would cross zero at most once. That licenses three
tempting things: stopping as soon as `left_sum > right_sum`, binary-searching for the crossing, and
converging two pointers from both ends. With negatives, none of it holds — `right_sum` can *grow*
as `i` advances, simply because the element leaving the right side was negative.

Here is the shortcut, written out, and the input that kills it:

```python
def monotone_early_stop(nums):
    """WRONG in general. Assumes left_sum only grows and right_sum only shrinks,
    so that once left_sum > right_sum no later index can ever balance."""
    total = sum(nums)
    left_sum = 0
    for i, x in enumerate(nums):
        right_sum = total - left_sum - x
        if left_sum == right_sum:
            return i
        if left_sum > right_sum:
            return -1
        left_sum += x
    return -1
```

On `nums = [-3, 2, 2, -3, 1]` the two sides evolve like this:

| i | left_sum | right_sum |
| -: | -------: | --------: |
| 0 | 0 | 2 |
| 1 | -3 | 0 |
| 2 | -1 | **-2** |
| 3 | 1 | 1 ← the pivot |
| 4 | -2 | 0 |

At `i = 2` the shortcut sees `left_sum (-1) > right_sum (-2)` and gives up, returning `-1`. The
correct answer is **3** — and the reason the crossing was not final is visible in the table:
`right_sum` went `2, 0, -2, 1` — it *rose* between `i = 2` and `i = 3` because the element that
left the right side was `-3`. (Smallest counterexample of all: `[0, -3]`, where the answer is 1 and
the shortcut returns -1 on the very first index.) I verified exhaustively over every array of
length ≤ 6 with values in `0..3` that the shortcut *is* correct when values are non-negative — so
this is precisely a "negatives break monotonicity" failure, not a general bug in the idea.

The takeaway to carry: **prefix sums of non-negative arrays are monotone and support binary search
and two-pointer sliding; prefix sums of arbitrary integers are not and support neither.** That one
sentence explains why *Minimum Size Subarray Sum* insists on positive values and why
*Subarray Sum Equals K* uses a hash map instead of a window.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally. For each candidate index `i`, add up everything before it, add up
everything after it, and compare. The first index where they agree is the answer; if the loop
finishes, there is none.

## Algorithm

1. For `i` from `0` to `n - 1`:
2. &nbsp;&nbsp;`left_sum = sum(nums[0 : i])` — empty slice when `i = 0`, which sums to 0.
3. &nbsp;&nbsp;`right_sum = sum(nums[i + 1 : n])` — empty slice when `i = n - 1`.
4. &nbsp;&nbsp;If they are equal, return `i`.
5. Return `-1`.

## Python Code

```python
from typing import List


class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        for i in range(len(nums)):
            left_sum = sum(nums[:i])        # elements strictly left of i
            right_sum = sum(nums[i + 1:])   # elements strictly right of i
            if left_sum == right_sum:
                return i
        return -1
```

Note that the slice bounds encode the exclusion for free: `nums[:i]` stops before `i`, and
`nums[i+1:]` starts after it. Even in the brute force, the boundary cases need no special handling
— Python's empty slices sum to 0, exactly as the problem requires.

## Time Complexity

Iteration `i` adds `i` elements for the left side and `n - 1 - i` for the right, i.e. `n - 1`
additions regardless of `i`. Over `n` iterations that is `n(n - 1)` additions, so **Θ(n²)** — and
that is the *best* case as well as the worst, because the work per iteration does not depend on the
data; only an early `return` can cut it short. With `n = 10^4` that is about 10⁸ additions.
Measured: 1.7 s for `[1] * 10000` (no pivot, so no early exit), versus 0.6 ms for the linear
solution.

## Space Complexity

**O(n) auxiliary**, and this is easy to miss. `nums[:i]` and `nums[i+1:]` are not views — they are
freshly allocated lists. Each iteration builds and discards two lists whose combined length is
`n - 1`, so the peak live memory is O(n) and the total allocation traffic across the whole run is
Θ(n²) bytes. A version using explicit index loops instead of slices would be O(1) space but exactly
as slow.

## Why This Approach Is Too Slow / Not Ideal

The redundancy is concrete and easy to name: **`sum(nums[:i])` is recomputed from index 0 every
single time**, even though the run for `i` and the run for `i + 1` differ by exactly one element.
Iteration 5000 adds up the same first 4999 numbers that iteration 4999 just added up, and then adds
one more. The right side is worse in the same way — it re-walks the entire suffix.

Across the whole run we perform Θ(n²) additions to learn only `n + 1` distinct prefix values. Every
one of those values is one addition away from the previous one.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct pieces of redundancy, and it helps to separate them because they get fixed by
different observations.

1. **Between iterations.** `sum(nums[:i])` and `sum(nums[:i+1])` share `i` of their `i + 1` terms.
   We throw away the partial result at the end of each iteration and rebuild it from scratch on the
   next. Over the run, the value we want at step `i` was already sitting in a register at step
   `i - 1`.
2. **Within an iteration.** We compute the left sum and the right sum as if they were two
   unrelated queries, when in fact they and `nums[i]` add up to a constant — the array total, which
   does not change at all as `i` moves. We are computing something we could have subtracted.

## What information do I wish I had?

Written as two wishes, because they get granted in two different ways:

> "When I step from index `i` to index `i + 1`, I wish both sums updated in O(1) instead of being
> rebuilt."

> "And I wish I only had to track *one* of the two sums, because the other one is not independent
> information."

The second wish is the sharper one and it is granted by pure arithmetic. Fix any `i`. Every element
of the array is in exactly one of three places — before `i`, at `i`, or after `i` — so

```
left(i) + nums[i] + right(i) = total          (an identity, true for every i)
```

Rearranged: `right(i) = total - left(i) - nums[i]`. The right side is a *derived* quantity. Once
`total` is known, tracking `left` alone tells me everything. And `total` is a single O(n)
computation done once, before the loop, because it does not depend on `i` at all.

That collapses the balance test into a statement about one running number:

```
left == total - left - nums[i]      ⟺      2 * left + nums[i] == total
```

The first wish is then granted by the most ordinary tool there is: an accumulator. `left(i+1)` is
`left(i) + nums[i]`, one addition per step.

## What data structure or technique provides that?

**Prefix sums** — and it is worth being precise about which flavour, because there are two and the
choice is a real decision:

- **A materialised prefix array**, `prefix[i] = sum of the first i elements`. This is the general
  tool: it answers *any* range-sum query `sum(nums[a:b]) = prefix[b] - prefix[a]` in O(1), in any
  order, any number of times. Cost: O(n) extra space.
- **A single running accumulator.** This is the specialised tool: it answers prefix queries in O(1)
  *only if you ask for them in increasing order of index and never look back*. Cost: O(1) space.

This problem visits indices `0, 1, ..., n-1` in order and never revisits one, so the accumulator is
sufficient and the array is over-provisioning. Recognising that "I need prefix sums" and "I need a
prefix array" are different claims is the piece of judgement worth taking away. (The array version
is in section 21; it is the right answer the moment the access pattern stops being a single forward
sweep.)

Notice what we did *not* need: no hash map, no sorting, no second pass over the data structure, and
crucially **no data structure at all**. Two integers.

## What complexity does that remove?

The inner loop disappears entirely:

| | brute force | optimal |
| --- | --- | --- |
| additions | `n(n - 1)` ≈ n² | `n` for the total + at most `n` in the loop |
| list allocations | `2n` slices, Θ(n²) elements copied | none |
| auxiliary space | O(n) (live slices) | O(1) (two integers) |
| measured, n = 10⁴ | 1.7 s | 0.0006 s |

**Θ(n²) → Θ(n)** in time and **O(n) → O(1)** in space. Unusually, there is no trade here — the
linear version is better on both axes, because the O(n) space in the brute force was never buying
anything; it was an artefact of using slicing to express "the elements before `i`".

---

# 7. Optimal Approach

## Core Idea

Compute `total = sum(nums)` once. Walk the array left to right carrying `left_sum`, the sum of
everything strictly before the current index. At each index, derive the right side by subtraction —
`right_sum = total - left_sum - nums[i]` — and compare. On the first match, return the index. Only
after the comparison does the current element join the left side.

## Why This Works

Correctness rests on the partition identity, which holds for every index by definition of "before,
at, after": each element is counted exactly once across the three terms. So `total - left_sum -
nums[i]` is not an approximation of the suffix sum — it *is* the suffix sum, exactly, for every `i`
including the two boundary indices where one of the parts is empty.

Given that, the test performed at index `i` is literally the problem's definition of a pivot, and
the loop performs it at every index in increasing order. So the first index at which it succeeds is
the leftmost pivot, and if it never succeeds there is no pivot.

## Invariant

**At the top of the iteration for index `i`, `left_sum == sum(nums[0 : i])` — the sum of all
elements strictly before `i` — and `total == sum(nums)` unchanged since before the loop.**

Everything the algorithm needs follows from those two clauses:

- At `i = 0` the invariant asserts `left_sum == sum([]) == 0`, which is exactly the problem's
  "left sum is 0 if there are no elements to the left". The boundary case is not handled by a
  branch; it is handled by the initialisation.
- At `i = n - 1` the derived `right_sum` is `total - sum(nums[:n-1]) - nums[n-1] == 0`, again
  matching the convention for an empty right side. Same mechanism, other end.
- The invariant is restored by `left_sum += x` placed **after** the test: entering index `i + 1`,
  `left_sum` has become `sum(nums[0:i]) + nums[i] == sum(nums[0:i+1])`. Doing that addition before
  the test would make `left_sum` include the pivot element itself, which is the wrong quantity.

---

# 8. Step-by-Step Optimal Algorithm

1. Compute `total = sum(nums)` in one pass. This value never changes.
2. Initialise `left_sum = 0`, meaning "no elements have joined the left side yet".
3. Loop over the array with both index and value: `for i, x in enumerate(nums)`.
4. Compute `right_sum = total - left_sum - x`. Subtracting `x` is what excludes the pivot element
   from the right side; omitting it silently solves a different problem.
5. If `left_sum == right_sum`, return `i` immediately. Because indices are visited in increasing
   order, this is the leftmost pivot.
6. Otherwise add `x` to `left_sum` — **after** the comparison, never before — and continue.
7. If the loop completes without returning, return `-1`.

An equivalent formulation for step 4–5 that avoids one subtraction: test
`2 * left_sum + x == total`. Same thing, one fewer operation, slightly harder to read out loud.
Either is fine; know that they are the same identity rearranged.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        total = sum(nums)
        left_sum = 0  # sum of nums[0 : i], i.e. everything strictly left of i

        for i, x in enumerate(nums):
            right_sum = total - left_sum - x
            if left_sum == right_sum:
                return i
            left_sum += x  # only now does x join the left side

        return -1
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n).** Two passes, neither nested. `sum(nums)` visits every element once. The loop visits at
most every element once more, doing a constant amount of work per index: one subtraction, one
comparison, one addition. So the total is between `n` and `2n` elementary steps.

Worth being precise about the early exit: finding the pivot at index 0 does *not* make the
algorithm sublinear, because `sum(nums)` has already read all `n` elements before the loop starts.
The bound is Θ(n) in the best case as well as the worst — which is why it is Θ, not O. Section 11
argues that no algorithm can do better, so this is not a defect.

## Space Complexity

**O(1) auxiliary.** Three integers — `total`, `left_sum`, `right_sum` — plus the loop variables.
No slicing (which would allocate), no prefix array, no recursion. The input is never modified, so
the caller's array is untouched.

---

# 11. Why Is This Optimal?

Yes, with a genuine lower-bound argument for the time and a trivial one for the space.

**Ω(n) time.** Suppose a correct algorithm returns an answer without reading `nums[j]` for some
index `j`. Then it must return the same answer on any two inputs that differ only at position `j` —
it cannot tell them apart. But such a pair with *different* answers always exists. For `j >= 1`,
compare `[0] * n` (answer 0, since both sides of index 0 are zero) against the same array with a
`1` placed at position `j` (answer `j`: every earlier index now has a non-zero right side, and at
`j` both sides are empty-or-zero). For `j = 0`, compare `[0, 1]` (answer 1) against `[2, 1]`
(answer -1). Either way the algorithm is wrong on one member of the pair. So every element must be
read, and this algorithm reads each element exactly twice.

**O(1) space is the floor**, since the algorithm must at minimum hold the index it is about to
return.

The honest caveat: this is optimal for a **single query on a static array**. It is emphatically not
the right structure if the array is going to be updated between queries — see section 20, where a
Fenwick tree replaces the running accumulator and the per-query cost becomes O(log n) with O(n)
space. "Optimal" always means "optimal for this access pattern".

---

# 12. Correctness Reasoning

**The invariant holds on entry.** Before the first iteration, `left_sum = 0 = sum(nums[0:0])`, and
`total` was just computed as `sum(nums)`.

**Each iteration preserves it.** If the invariant holds at index `i`, then `left_sum` is
`sum(nums[0:i])`. The statement `left_sum += x` executes only when we do not return, and it makes
`left_sum` equal to `sum(nums[0:i]) + nums[i] = sum(nums[0:i+1])`, which is the invariant at index
`i + 1`. `total` is never reassigned.

**The test performed is exactly the definition.** By the partition identity, at index `i`

```
right_sum = total - left_sum - nums[i]
          = sum(nums) - sum(nums[0:i]) - nums[i]
          = sum(nums[i+1:])
```

so `left_sum == right_sum` is precisely "the sum strictly left of `i` equals the sum strictly right
of `i`". No index is exempted: the derivation above never assumed `i > 0` or `i < n - 1`, and the
empty-side conventions come out as `sum([]) = 0` automatically.

**The returned index is the leftmost.** Indices are tested in increasing order and the function
returns on the first success, so no smaller pivot can have been skipped.

**`-1` is returned only when correct.** Reaching the final statement means the test failed at every
index `0 .. n-1`, which is every candidate the problem allows.

**It terminates.** A bounded `for` over `n` elements, no back-jumps, no `while`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[7]` → `0` | Returning `-1` because "there's nothing to balance"; or a loop written as `range(1, n-1)` that skips both ends | `left_sum = 0` and `right_sum = 7 - 0 - 7 = 0` → equal, returns 0. True for *any* single-element array, negative or zero included |
| Pivot at index 0, empty left side | `[2, 1, -1]` → `0` (official Example 3) | Special-casing `i = 0` as "no left neighbour, skip"; or starting the loop at 1 | The general formula applies: `left_sum` is 0 by initialisation, `right_sum = 2 - 0 - 2 = 0` |
| Pivot at the last index, empty right side | `[1, -1, 5]` → `2` | Loop bound `range(n - 1)`; assuming the pivot needs elements on both sides | At `i = 2`, `right_sum = 5 - 0 - 5 = 0` and `left_sum = 1 + (-1) = 0` |
| No pivot exists | `[1, 2, 3]` → `-1` | Falling off the end and returning `0`, `None`, or the last index tried | The `return -1` after the loop is reached only when every index failed |
| Multiple pivots — leftmost required | `[-2, 2, -2]` → `0` (indices 0, 1, 2 all qualify) | Collecting candidates and returning the last one, or scanning right-to-left | Returns on the first success while scanning upward |
| Negatives break monotonicity | `[-3, 2, 2, -3, 1]` → `3` | Any "stop once `left > right`" or binary-search shortcut returns `-1` here | The loop has no early-abort condition; it tests every index unconditionally |
| All zeros | `[0, 0, 0]` → `0` | Treating a zero total as "impossible" and short-circuiting; using `total // 2` logic | `left_sum == right_sum == 0` at index 0 |
| All equal, even count | `[2, 2, 2, 2]` → `-1` | Assuming a symmetric-looking array must have a pivot | Every index fails the test honestly, `-1` is returned |
| Maximum constraints | `[1000] * 10000` → `-1` | Overflow in a fixed-width language (there is none: `|total| <= 10^7`); or an O(n²) solution timing out | One pass for the total, one for the scan; ~10⁴ operations |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 7, 3, 6, 5, 6]`, `total = 28`

| i | x = nums[i] | left_sum (before) | right_sum = 28 − left − x | equal? | left_sum after |
| -: | ---------: | ----------------: | ------------------------: | ------ | -------------: |
| 0 | 1 | 0 | 28 − 0 − 1 = 27 | no | 1 |
| 1 | 7 | 1 | 28 − 1 − 7 = 20 | no | 8 |
| 2 | 3 | 8 | 28 − 8 − 3 = 17 | no | 11 |
| 3 | 6 | 11 | 28 − 11 − 6 = **11** | **yes** | — return 3 |

Now the negative case, which is the one worth having traced in your head — `[-3, 2, 2, -3, 1]`,
`total = -1`:

| i | x = nums[i] | left_sum (before) | right_sum = −1 − left − x | equal? | left_sum after |
| -: | ---------: | ----------------: | ------------------------: | ------ | -------------: |
| 0 | −3 | 0 | −1 − 0 − (−3) = 2 | no | −3 |
| 1 | 2 | −3 | −1 − (−3) − 2 = 0 | no | −1 |
| 2 | 2 | −1 | −1 − (−1) − 2 = −2 | no | 1 |
| 3 | −3 | 1 | −1 − 1 − (−3) = **1** | **yes** | — return 3 |

Look at the `left_sum` column in the second table: `0, −3, −1, 1` — it goes down, then up. And
`right_sum`: `2, 0, −2, 1` — down, then up. Neither is monotone, and at `i = 2` the two had already
crossed (`−1 > −2`) before meeting again at `i = 3`. That is the picture behind the section-4
warning.

---

# 15. How I Would Explain This While Coding

> "The direct reading of the problem is: for every index, sum the left part and sum the right part.
> That's quadratic, and the reason is that consecutive iterations recompute almost the same prefix
> — index `i`'s prefix and index `i+1`'s prefix differ by one element.
>
> So first fix: carry the prefix in a variable instead of recomputing it. That kills one of the two
> sums. Second fix, and this is the nicer one: I don't need to compute the right sum at all.
> Everything before `i`, plus `nums[i]`, plus everything after `i`, is the whole array — that's an
> identity. So if I compute the grand total once up front, then `right = total - left - nums[i]` by
> subtraction, in O(1).
>
> Now the loop is one pass. `left_sum` starts at 0, which is also exactly what the problem says the
> empty left side should be, so index 0 needs no special case. At each index I derive the right
> sum, compare, and return immediately on a match — returning immediately is what gives me the
> *leftmost* pivot. Then, and only then, I add the current element to `left_sum`; if I added it
> before the comparison, `left_sum` would include the pivot itself and I'd be answering a different
> question.
>
> One thing I want to say explicitly: I'm not doing any early termination based on the two sums
> crossing. That would be valid if the values were non-negative, but they can be negative here, so
> `left_sum` isn't monotone and neither is `right_sum` — the sums can cross and then meet again.
> Θ(n) time, O(1) space."

---

# 16. How I Should Code It in an Interview

1. `total = sum(nums)` **before** the loop, on its own line. Computing it inside the loop is an
   instant O(n²).
2. `left_sum = 0` with a comment naming what it holds: "sum strictly to the left of the current
   index". This single line is what makes both boundary cases work; say so.
3. `for i, x in enumerate(nums):` — you need both the index (to return) and the value (to subtract
   and to accumulate), so `enumerate` is the right loop, not `range(len(nums))`.
4. Derive `right_sum` on its own named line rather than inlining it into the `if`. It makes the
   `- x` visible, and the `- x` is the part people drop.
5. `if left_sum == right_sum: return i` — return immediately, do not collect candidates.
6. `left_sum += x` as the **last** statement in the body.
7. `return -1` after the loop.

Order-of-operations traps, stated as the interviewer will want to hear them:

> **Accumulate after the test, not before.** If `left_sum += x` runs first, then at index `i` you
> are comparing `sum(nums[0:i+1])` against the suffix — the pivot element has been put on the left
> pan. On `[1, 7, 3, 6, 5, 6]` this returns `-1` instead of `3`.

> **Subtract `nums[i]` when deriving the right side.** `right_sum = total - left_sum` is the sum of
> `nums[i:]`, which includes the pivot. That version answers "where can I cut the array into two
> contiguous halves of equal sum?" — a real but different problem (see section 20). It is
> particularly nasty because it agrees with the correct answer on every array where the pivot value
> happens to be 0.

> **Do not add an early abort.** `if left_sum > right_sum: return -1` looks like a free win and is
> wrong for negative inputs. `[-3, 2, 2, -3, 1]` is the counterexample to keep in your pocket.

> **Do not "optimise" with a parity check.** `if total % 2: return -1` is wrong twice over: the
> pivot element is excluded, so the condition is `(total - nums[i])` being even, which varies per
> index. The parity shortcut belongs to the *split-the-array* variant, not this one.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 7, 3, 6, 5, 6]
Expected: 3
The happy path with the pivot in the middle. Catches an inverted comparison and an
off-by-one in the accumulate step (accumulating before the test returns -1 here).
```

```text
nums = [2, 1, -1]
Expected: 0
Pivot at index 0 with an empty left side, and the right side sums to zero only because
of a negative. Catches loops starting at index 1, and any "left side must be non-empty"
assumption.
```

```text
nums = [1, -1, 5]
Expected: 2
Pivot at the last index with an empty right side. Catches a `range(n - 1)` loop bound and
the `right_sum = total - left_sum` variant (which gives 5, not 0, at i = 2).
```

```text
nums = [7]
Expected: 0
Minimum input size. Catches any implementation that requires elements on both sides, and
confirms the empty-side convention is handled by initialisation rather than by a branch.
```

```text
nums = [-3, 2, 2, -3, 1]
Expected: 3
Negatives make left_sum and right_sum non-monotone; the two sums cross at i = 2 and meet
again at i = 3. Catches any early-exit or binary-search shortcut, which returns -1.
```

```text
nums = [1, 2, 3]
Expected: -1
No pivot at all. Catches falling off the end of the loop and returning 0, n-1, or None.
```

---

# 18. Common Interview Mistakes

- **Adding the current element to `left_sum` before the comparison.** The pivot ends up on the left
  pan, and the algorithm silently answers a different question. This is the number-one bug here.
- **Forgetting `- nums[i]` in the right-side derivation.** Also silent, also answers a different
  question, and — worst of all — passes any test where the pivot's value is 0, so it survives
  casual testing.
- **Special-casing index 0 or index `n-1`** with `if i == 0: continue` or a `range(1, n-1)` bound.
  Both boundaries are legitimate answers; the official Example 3 exists to punish exactly this.
- **Assuming a pivot needs a non-empty side on both ends** — the same mistake in words rather than
  code.
- **Keeping `sum(nums[:i])` inside the loop** and then claiming O(n). Slicing plus summing is O(n)
  per iteration; the claim is simply false, and this is a claim interviewers check.
- **Early-terminating on `left_sum > right_sum`,** or binary-searching for the crossing point, or
  converging two pointers from both ends. All three assume monotone prefix sums, which requires
  non-negative values. (The two-pointer convergence is worse than the other two — it is broken even
  on non-negative input: on `[0, 1]` it reports `-1` where the answer is `1`.)
- **Parity shortcuts on the total.** `total` odd does not imply "no pivot"; the excluded element
  breaks the argument.
- **Returning the pivot's value instead of its index**, or returning the balanced sum. Re-read the
  return type.
- **Returning any pivot rather than the leftmost** — most commonly by scanning from the right, or
  by collecting all pivots and returning `candidates[-1]`.
- **Worrying about integer overflow.** With `n <= 10^4` and `|nums[i]| <= 1000` the total is at
  most 10⁷. Mentioning it and dismissing it in one sentence is good; building a workaround is
  noise.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix sum carried in a single accumulator, with the complementary side derived from a
precomputed total.** The signature move is `right = total - left - current`.

## What clues should make me think of it?

- The problem asks the same **range-sum question at every index** of a fixed array. That is the
  definition of a prefix-sum problem.
- The ranges asked about **partition the array** — left part, current element, right part. Whenever
  the pieces sum to a constant, one of them is free.
- Indices are visited **in order, once each**, with no revisiting. That is what lets the O(n) prefix
  array collapse into an O(1) accumulator.
- The array is **static** — no updates between queries — so precomputing a total is safe.
- The answer is a **position**, not a sum, so you need the index in hand while testing, which
  pushes you towards `enumerate` rather than a functional pipeline.

## When should I NOT use this pattern?

- When the array is **mutable between queries**. A running accumulator (and a precomputed total)
  becomes stale on the first update; use a Fenwick tree or segment tree, O(log n) per update and
  query.
- When queries arrive in **arbitrary order** or you need many arbitrary ranges — materialise the
  prefix array instead (section 21). The accumulator only works for a single forward sweep.
- When the quantity is **not invertible**. Prefix sums work because subtraction undoes addition.
  Prefix `max` does not work this way — you cannot recover `max(nums[a:b])` from two prefix maxima,
  which is why range-max needs a sparse table or segment tree.
- When the values are **non-negative and you want a subarray with a target sum** — then the
  monotone structure supports a sliding window, which is cheaper and simpler than prefix sums.
  (With negatives allowed, back to prefix sums plus a hash map.)

## Related pattern

**Running Sum of 1d Array** (LC 1480, problem 063 here) is the raw prefix-sum computation with
nothing on top. **Product of Array Except Self** (LC 238, problem 031) is the same partition idea
with multiplication, and it is instructive precisely because division is unsafe with zeros — so it
must build prefix *and* suffix products rather than deriving one from a total, which is what the
"derive by inverting the operation" trick costs you when the operation is fragile.
**Subarray Sum Equals K** (LC 560) is the natural next step: same prefix sums, but the query is
"has this prefix value been seen before?", which needs a hash map. And **Maximum Subarray**
(LC 53, problem 018) is what happens when you want the best range rather than a balanced one.

---

# 20. Interview Follow-Ups

**"Return all pivot indices, not just the leftmost."**
Delete the early `return`, append `i` to a result list, and continue. Still Θ(n) time; space becomes
O(number of pivots), which can be Θ(n) — `[0] * n` has every index as a pivot.

**"Return the rightmost pivot instead."**
Mirror image: carry `right_sum` and walk from `n-1` down to `0`, deriving
`left_sum = total - right_sum - nums[i]`. Or simply do not return early and remember the last hit.
Same complexity either way.

**"Split the array into two contiguous parts with equal sums."**
Different problem, and the difference is exactly the excluded element. There the test is
`prefix[i] == total - prefix[i]`, i.e. `2 * prefix[i] == total`, so the total genuinely must be even
— which is where the parity shortcut that is *wrong* for this problem is *right*.

**"Now the array gets updated between queries."**
The precomputed total and the running accumulator both go stale. Use a Fenwick (binary indexed)
tree: `O(n)` to build, `O(log n)` per point update, `O(log n)` per prefix query, and each pivot
query becomes O(n log n) if you must scan all indices — or keep it O(n) per query by re-deriving
the running sum, and use the tree only to maintain the total.

**"What if the array is enormous and arrives as a stream you can only read once?"**
You cannot do it in one pass: `total` requires seeing everything before you can test index 0. Two
passes over the stream, O(1) memory, is the answer — and that is a good moment to point out that
"Θ(n) time" and "one pass" are different claims.

**"Balance by product instead of by sum?"**
The identity breaks: you can only divide the total product by `nums[i]` when no element is zero,
and zeros are common in such inputs. You would build prefix and suffix product arrays instead —
which is exactly *Product of Array Except Self*, and O(n) space unless you reuse the output array.

**"What if it were a 2-D grid and you wanted a balanced row?"**
Prefix sums generalise directly: reduce each row to its sum in O(mn), then run this exact algorithm
on the `m` row sums. The pattern composes.

---

# 21. Alternative Optimal Approach

**Materialise the prefix-sum array.**

```python
from typing import List
from itertools import accumulate


class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        # prefix[i] = sum of the first i elements, so prefix[0] = 0.
        prefix = [0] + list(accumulate(nums))
        total = prefix[-1]

        for i in range(len(nums)):
            if prefix[i] == total - prefix[i + 1]:
                return i

        return -1
```

`prefix[i]` is the sum strictly left of `i`, and `total - prefix[i + 1]` is the sum strictly right
of `i` — because `prefix[i + 1]` covers everything up to *and including* `nums[i]`. The `+ 1`
asymmetry between the two subscripts *is* the exclusion of the pivot element; it is the same
identity as before, expressed with array lookups instead of an accumulator.

- **Time:** Θ(n). One pass to build the prefix array, one to scan.
- **Space:** Θ(n) for the array — strictly worse than the accumulator version.

So for *this* problem it is a step backwards, and you should not offer it as your primary answer.
It is worth writing down anyway for two reasons. First, the `[0] + accumulate(...)` idiom with the
leading zero is the standard prefix-sum scaffold, and getting comfortable with the off-by-one
(`prefix` has `n + 1` entries; `sum(nums[a:b]) == prefix[b] - prefix[a]`) pays off everywhere from
*Subarray Sum Equals K* to 2-D range queries. Second, it is the correct answer the instant the
access pattern changes: multiple queries, out-of-order indices, or a follow-up that asks for
arbitrary range sums. The accumulator is a specialisation that only works for a single forward
sweep — knowing *when* the specialisation stops being valid is the actual skill.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix sum in one accumulator + precomputed total
**Brute Force:** For every index, `sum(nums[:i])` vs `sum(nums[i+1:])`
**Brute Time:** Θ(n²) — `n − 1` additions per index, measured 1.7 s at n = 10⁴
**Bottleneck:** Each iteration rebuilds the prefix from index 0, and computes the suffix as if it
were independent information
**Key Insight:** `left + nums[i] + right == total` is an identity, so
`right = total − left − nums[i]` — one running number plus one constant determines both sides
**Optimal Algorithm:** `total = sum(nums)`; scan with `left_sum`, test
`left_sum == total − left_sum − x`, return on first hit, then `left_sum += x`
**Optimal Time:** Θ(n) — two passes, no early exit possible below linear (the `sum` reads everything)
**Optimal Space:** O(1) — three integers
**Invariant:** At index `i`, `left_sum == sum(nums[0:i])`; `total` is fixed
**Main Edge Case:** `[2, 1, -1] → 0` — an empty side sums to 0, so indices 0 and `n−1` are legal
answers; and `[-3, 2, 2, -3, 1] → 3`, where negatives make the sums cross and meet again
**Main Coding Trap:** `left_sum += x` goes **after** the comparison, and the right side must
subtract `x`. Never early-exit on `left_sum > right_sum` — that needs non-negative values

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files, no
notebooks — so there is no prior implementation of this problem to review. I searched by title
(`Find Pivot Index`), by slug (`find-pivot-index`), by normalised filename (`075_find_pivot_index`,
`find_pivot_index`, `pivotIndex`) and by both LeetCode numbers this problem carries (724 and its
duplicate 1991); nothing matched.

If an implementation appears later, four checks settle whether it is correct: (a) is the current
element added to the running left sum **after** the comparison rather than before; (b) does the
right-hand side subtract `nums[i]` — try `[1, -1, 5]`, which must return 2 and returns -1 if the
subtraction is missing; (c) does it return on the first match rather than the last, tested with
`[-2, 2, -2]`, which must return 0 and not 2; and (d) does it contain any early-exit or
binary-search shortcut over the two sums, which is invalid for negative values — `[-3, 2, 2, -3, 1]`
must return 3.

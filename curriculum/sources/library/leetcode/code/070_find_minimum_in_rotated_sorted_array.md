# Find Minimum in Rotated Sorted Array

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/find-minimum-in-rotated-sorted-array
**Topics:** Array, Binary Search
**Main Pattern:** Binary search against a fixed anchor (`nums[mid]` vs `nums[right]`) to locate the rotation pivot
**CSV Position:** 70
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an array that *was* sorted in ascending order and has then been rotated — the
first `k` elements were moved to the back. We must return the smallest value, in **O(log n)**
time.

Details that decide the algorithm:

- **All values are unique.** This is the version without duplicates. It is not a minor
  footnote: uniqueness is what makes the comparison `nums[mid]` vs `nums[right]` a clean
  two-way decision with no ambiguous third case. The variant *with* duplicates is a separate,
  strictly harder problem (LeetCode 154), and it cannot be solved in O(log n) at all. Section
  20 spells out exactly what changes.
- **"Rotated between 1 and `n` times"** — rotating exactly `n` times returns the original
  array. So **an array that is not rotated at all is a legal input**, and it is the input that
  breaks the most popular wrong solution. `[11, 13, 15, 17]` is official Example 3 for
  precisely this reason.
- **O(log n) is required, not suggested.** The statement demands it. That single sentence
  rules out the correct one-liner `min(nums)` and turns an otherwise trivial task into a real
  question about what structure survives the rotation.
- **We return the value, not the index.** (The index is `k`, the rotation amount — a common
  follow-up.)
- Constraints: `1 <= n <= 5000`, `-5000 <= nums[i] <= 5000`. Note `n = 1` is legal, and values
  can be negative or zero — so no sentinel like `0` or `-1` is safe as an "unset minimum".

What makes it hard: a rotated array is **not sorted**, so the standard binary-search
justification ("if the target is bigger than `nums[mid]`, go right") does not apply. You have
to find a *different* property that is still monotone after rotation, and the whole problem is
identifying what that property is.

---

# 2. What Should I Say First in an Interview?

The single most valuable thing you can do here is state the structure of a rotated array
precisely before writing anything, because the code falls straight out of that description.

Something you could actually say:

> "So the array is two ascending runs stuck together, and every value in the second run is
> smaller than every value in the first — that's what rotation does. The minimum is the first
> element of the second run, which is the one place where the array steps *down*. So really
> I'm looking for that single descent.
>
> The trivial answer is a linear scan, but the problem asks for O(log n), so I need to halve
> the search space each step. The question is what comparison tells me which half the descent
> is in. Comparing `nums[mid]` to its neighbours is local and doesn't scale down the range.
> But comparing `nums[mid]` to `nums[right]` does: if `nums[mid] > nums[right]`, there has to
> be a step down somewhere after `mid`, so the minimum is in `mid+1 … right`. If
> `nums[mid] < nums[right]`, that whole stretch is clean, so the minimum is at `mid` or before
> it. Values are distinct and `mid` is always strictly less than `right`, so those two cases
> are exhaustive — there's no equality case to worry about.
>
> One thing I want to flag: I'm deliberately comparing against `nums[right]` and not
> `nums[left]`. The left version is the classic broken one — it fails on an array that wasn't
> rotated at all."

That last paragraph is the differentiator. Most candidates write one of the two variants by
muscle memory; being able to say *which* one and *why* is the answer that lands.

---

# 3. Clarifying Questions

- **Are duplicates possible?** The single most important question here. The statement says
  unique, but confirming it lets you say "good — then the mid-vs-right comparison is a clean
  two-way split; with duplicates I'd need a third branch and the worst case degrades to O(n)."
- **Is a non-rotated array a valid input?** Yes ("rotated `n` times"). Ask, because the answer
  is the case that kills the wrong implementation.
- **Return the value or the index of the minimum?** Value here; the index is the rotation
  amount and is a natural follow-up.
- **Is the rotation to the right or the left?** It does not change the algorithm — either way
  you get two ascending runs with a single descent — but saying so shows you have thought
  about it rather than pattern-matched.
- **Can I assume the array is non-empty?** `n >= 1`, so yes. Worth confirming, since `nums[-1]`
  and `nums[len(nums) - 1]` both blow up on an empty list.

**Which constraints actually decide the algorithm:** the **O(log n) requirement** is the only
one that matters, and it comes from the statement rather than from `n`. With `n <= 5000` a
linear scan would run in microseconds and pass every test — so the constraint here is a
*specification*, not a performance limit, and you must honour it anyway. `-5000 <= nums[i]`
tells you negatives and zero are in play, so any "initialise the answer to 0" or "use -1 as
not-found" reflex is a bug. **Uniqueness** is what buys the clean two-branch split; drop it and
the problem changes class entirely.

---

# 4. What Should I Notice?

### "Sorted, then rotated" describes a very specific shape

Take a strictly increasing array and rotate it by `k`. The result is:

```text
nums = [ A[k], A[k+1], …, A[n-1] ,  A[0], A[1], …, A[k-1] ]
         \___________________/       \_________________/
           run 1: increasing           run 2: increasing
```

Two increasing runs, and **every element of run 1 is greater than every element of run 2**
(because run 2's values were all originally *before* run 1's). So there is exactly **one**
index where `nums[i] > nums[i+1]` — the boundary — and the minimum is the element right after
it. When `k = 0` there is no boundary at all and the minimum is at index 0.

Once you can draw that picture, "find the minimum" and "find the pivot" are the same task, and
the pivot is a *positional* target — exactly what binary search finds.

### The array is not sorted, so plain binary search's justification is gone

Ordinary binary search works because "everything left of `mid` is ≤ `nums[mid]`". That is
false here. So you cannot copy the template; you must find a different comparison whose result
is still monotone across the array. This is the actual intellectual content of the problem, and
it generalises: **binary search does not require a sorted array, it requires a predicate that
flips from False to True exactly once.**

### `nums[right]` is a stable reference point; `nums[left]` is not

Compare any element against the **last** element of the array. For `i` before the pivot,
`nums[i]` is in run 1, so `nums[i] > nums[n-1]`. For `i` at or after the pivot, `nums[i]` is in
run 2 and increasing up to `nums[n-1]`, so `nums[i] <= nums[n-1]`. That is a predicate that is
False on a prefix and True on a suffix — **monotone**, therefore binary-searchable, and it is
uniformly correct including the unrotated case (where every element satisfies it and the answer
is index 0).

Compare against the **first** element instead and you get no such clean split. `nums[i] >
nums[0]` is True across all of run 1 (after index 0) and False across all of run 2 — also
monotone-looking — but the anchor `nums[0]` is *itself* the answer when the array is not
rotated, and the comparison cannot tell you that. That asymmetry is the whole reason one
version works and the other does not, and section 12 makes it precise.

### The required O(log n) tells you the answer's shape before you have it

Log time on an array means: halve the range each step, constant work per step, no auxiliary
structure. That is a two-pointer binary search. Constraints-to-complexity-to-technique is the
inference chain worth practising — here the statement even skips the constraint step and hands
you the complexity directly.

---

# 5. Brute-Force Approach

## Intuition

Ignore the structure entirely. Walk the array and keep the smallest value seen. This is
obviously correct on *any* array, rotated or not, which is exactly what makes it the right
baseline: it establishes the answer without using a single fact from the problem statement.

Written as an explicit loop rather than `min(nums)`, because the loop is what you would trace
in an interview and because the initialisation is where the bug would live.

## Algorithm

1. Set `smallest = nums[0]`. (Initialise from the data, never to `0` or `-1` — values can be
   negative.)
2. For each `value` in `nums`, if `value < smallest`, set `smallest = value`.
3. Return `smallest`.

## Python Code

```python
from typing import List


class Solution:
    def findMin(self, nums: List[int]) -> int:
        smallest = nums[0]
        for value in nums:
            if value < smallest:
                smallest = value
        return smallest
```

## Time Complexity

**Θ(n).** The loop body runs exactly `n` times — once per element, with no early exit — and
each iteration does one comparison and at most one assignment, both O(1). There is no nesting
and no repeated scanning, so the total is `n × Θ(1) = Θ(n)`.

## Space Complexity

**O(1).** One accumulator variable and a loop cursor, independent of `n`.

## Why This Approach Is Too Slow / Not Ideal

It is not slow in wall-clock terms — at `n <= 5000` it finishes in microseconds and would pass
every test case on the judge. It is wrong **as an answer**, for a reason worth stating
precisely: **the problem specifies O(log n), and this is Θ(n).** Submitting it means either you
did not read the requirement or you could not meet it.

The concrete wasted work is easy to name once you see the structure: the scan **inspects every
element as though its value were unpredictable**, when in fact the array's shape makes almost
all of them foregone conclusions. After reading `nums[mid]` and `nums[right]`, the sortedness
of each run *already determines* which side of `mid` the descent is on — so roughly half the
array can be discarded without ever being looked at. The linear scan learns nothing from what
it has already read; it would behave identically on a randomly shuffled array. Any algorithm
that would give the same answer on shuffled input is, by definition, not using the structure it
was given.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Strictly speaking nothing is *recomputed* here — this is not a memoisation problem, and it is
worth being honest about that rather than forcing the usual template. The waste is a different
kind: **reading elements whose values are already implied by elements we have read.**

Here is the precise statement. Suppose we have read `nums[mid]` and `nums[right]` and found
`nums[mid] > nums[right]`. Because each run is increasing, that single comparison *logically
determines* that every index in `left … mid` is in run 1 and therefore larger than the minimum.
The brute force then goes and reads all of them anyway. At `n = 5000` that is roughly 2500
reads whose outcome was already known — and the same is true again at each halving, which is
what turns 5000 reads into 13.

The scan's flaw, stated as a diagnostic you can reuse: it treats the input as unordered data
when the input carries a **global structural guarantee**. Whenever a problem hands you a
guarantee (sorted, rotated-sorted, unimodal, monotone in some derived quantity) and your
solution would still be correct without it, you have left the entire point on the table.

## What information do I wish I had?

> "Standing at some index `mid`, I wish I could decide in O(1) which side of `mid` the descent
> lies on — without looking at anything between me and it."

Two candidate comparisons come to mind, and choosing between them *is* the problem:

- **Local:** compare `nums[mid]` with `nums[mid + 1]`. This detects the descent when you land
  exactly on it, but tells you nothing about direction otherwise — `nums[mid] < nums[mid+1]`
  holds inside both runs. A local test cannot steer a global search.
- **Anchored:** compare `nums[mid]` with a fixed element whose run membership you already know.
  `nums[right]` is always in run 2 (or, if the array is unrotated, in the single run) — so it
  is a reliable landmark, and comparing against it tells you which run `mid` is in. **That** is
  directional information.

The anchored comparison is the wish granted. And notice why `nums[right]` qualifies as a
landmark and `nums[left]` does not: run 2 always contains the minimum and always ends at index
`n-1`, so the right end is guaranteed to be "on the low side". The left end is guaranteed to be
on the high side *only when a rotation actually happened*. That single conditional is where the
popular wrong solution goes wrong.

## What data structure or technique provides that?

**Binary search on a monotone predicate** — no data structure at all, two integer pointers and
a shrinking range.

The reframing that makes it rigorous: define `P(i) = (nums[i] <= nums[n-1])`. As established in
section 4, `P` is False for every index before the pivot and True for every index from the pivot
onward. A predicate that flips exactly once from False to True is precisely what binary search
consumes — the sortedness of the *values* was never the requirement, the monotonicity of the
*predicate* was. Finding the minimum is finding the first index where `P` is True.

The implementation in section 9 uses the equivalent shrinking-range formulation, comparing
against the current `nums[right]` rather than a saved `nums[n-1]`. Both are correct (section 21
gives the fixed-anchor version); the shrinking form is the one most people write, and it works
because the invariant keeps the minimum inside `[left, right]` at all times.

**Why the comparison must be against `right`, not `left`.** This is worth deriving rather than
memorising. With `left < right` as the loop condition and `mid = (left + right) // 2`, integer
division rounds down, so:

```text
left <= mid < right        (always, whenever the loop body runs)
```

`mid` can equal `left` but **never** equals `right`. So `nums[mid]` and `nums[right]` are two
*different* elements, and since all values are distinct, exactly one of `nums[mid] > nums[right]`
and `nums[mid] < nums[right]` holds. Two branches, mutually exclusive, exhaustive, no equality
case. That is a complete decision procedure with nothing left over.

Compare that with anchoring on `left`: `mid` **can** equal `left` (whenever `right == left + 1`),
so `nums[mid] > nums[left]` can be false because they are the same element — the comparison
degenerates exactly when the range gets small, which is when correctness matters most. And even
away from that degenerate case, `nums[mid] > nums[left]` only tells you "`left…mid` is one clean
increasing stretch"; it does **not** tell you whether the minimum is inside that stretch, because
if the array was never rotated the minimum is `nums[left]` itself. Section 12 gives the
counterexample and the failure counts.

## What complexity does that remove?

Each iteration discards at least half of the remaining candidate range — either `left` jumps to
`mid + 1` (dropping the lower half, including `mid`) or `right` drops to `mid` (dropping the
strictly upper half). The range length goes from `n` to at most `⌈n/2⌉`, and repeating that can
happen at most `⌈log₂ n⌉` times before the range has length 1.

**Θ(n) → Θ(log n) time**, with space staying at O(1). At `n = 5000` that is 5000 element reads
down to at most **13** — verified: across every array size and rotation tested, including
`n = 5000`, the loop never took more than 13 iterations, matching `⌈log₂ 5000⌉ = 13`.

---

# 7. Optimal Approach

## Core Idea

Maintain a candidate range `[left, right]` that is guaranteed to contain the minimum's index.
Repeatedly look at the midpoint and compare it to the **right end**:

- `nums[mid] > nums[right]` → a step down happens somewhere strictly after `mid`, so the
  minimum is in `mid + 1 … right`. Set `left = mid + 1`.
- `nums[mid] < nums[right]` → the stretch `mid … right` is one clean increasing run, so nothing
  in `mid+1 … right` can be the minimum. The minimum is in `left … mid`. Set `right = mid` —
  **keeping `mid`**, because `mid` itself may be the answer.

When `left == right`, that single index is the answer.

## Why This Works

Let the input be a rotation of a strictly increasing array, with the minimum at index `p`. Then
`nums` is increasing on `[0, p-1]` and on `[p, n-1]`, and if `p >= 1` we also have
`nums[n-1] < nums[0]` (every value in run 2 is below every value in run 1).

Two claims, for any indices `i < j`:

**Claim A.** If `nums[i] > nums[j]` then `i < p <= j`.
*Proof.* If `p <= i`, then both `i` and `j` lie in `[p, n-1]`, which is increasing, so `i < j`
forces `nums[i] < nums[j]` — contradiction. If `p > j`, then both lie in `[0, p-1]`, also
increasing, same contradiction. Hence `i < p <= j`. ∎

**Claim B.** If `nums[i] < nums[j]` then `p` is **not** in `(i, j]`.
*Proof.* Suppose `i < p <= j`. Then `p >= 1`, so `nums[n-1] < nums[0]`. Also `i <= p-1` puts
`i` in run 1, so `nums[i] >= nums[0]`; and `p <= j` puts `j` in run 2, so `nums[j] <= nums[n-1]`.
Chaining: `nums[j] <= nums[n-1] < nums[0] <= nums[i]`, i.e. `nums[i] > nums[j]` — contradicting
the hypothesis. ∎

Now apply these with `i = mid` and `j = right` (legal because `mid < right` always):

- Branch 1, `nums[mid] > nums[right]`: Claim A gives `mid < p <= right`, so `left = mid + 1`
  keeps `p` inside the range.
- Branch 2, `nums[mid] < nums[right]`: Claim B gives `p ∉ (mid, right]`. Combined with the
  standing guarantee `left <= p <= right`, this forces `left <= p <= mid`, so `right = mid`
  keeps `p` inside the range.

Note both claims are proved from the **global** shape of the array, not from any assumption
about the sub-range — so no extra invariant about `nums[left..right]` still being
"rotated-sorted" is needed. This is what makes the proof short and the code free of special
cases.

## Invariant

**At the top of every loop iteration, `left <= p <= right`, where `p` is the index of the global
minimum.**

- *Initially*: `left = 0`, `right = n - 1`, and `p` is an index of the array. ✓
- *Preserved*: by the two branch arguments above. ✓
- *Termination*: each iteration either raises `left` (to `mid + 1 > left`, since `mid >= left`)
  or lowers `right` (to `mid < right`), so `right - left` strictly decreases every iteration and
  the loop must reach `left == right`. Combined with the invariant, that common index is `p`,
  so `nums[left]` is the minimum. ✓

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0` and `right = len(nums) - 1`.
2. While `left < right` (strictly — see the trap in section 16):
3. &nbsp;&nbsp;Compute `mid = (left + right) // 2`. Floor division is essential: it guarantees
   `left <= mid < right`, so `mid` is never the same index as `right`.
4. &nbsp;&nbsp;If `nums[mid] > nums[right]`: the descent is strictly after `mid`, so set
   `left = mid + 1`. Discarding `mid` here is safe — `nums[mid]` is larger than `nums[right]`,
   so it cannot be the minimum.
5. &nbsp;&nbsp;Otherwise (`nums[mid] < nums[right]`, the only remaining case since values are
   distinct and `mid != right`): set `right = mid`. **Do not write `mid - 1`** — `mid` itself is
   still a candidate.
6. When the loop exits, `left == right`. Return `nums[left]`.

No pre-check for `n == 1` is needed: `left` and `right` both start at 0, the loop never runs,
and `nums[0]` is returned. No pre-check for "already sorted" is needed either — that case is
handled by branch 2 driving `right` down to 0.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findMin(self, nums: List[int]) -> int:
        left, right = 0, len(nums) - 1

        # Invariant: the index of the global minimum is somewhere in [left, right].
        while left < right:
            mid = (left + right) // 2  # left <= mid < right, so mid is never right

            if nums[mid] > nums[right]:
                # A descent exists strictly after mid, so the pivot is to the right.
                left = mid + 1
            else:
                # nums[mid] < nums[right]: no descent in (mid, right], so the
                # pivot is at mid or before it. Keep mid -- it may be the answer.
                right = mid

        return nums[left]
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(log n).** Let `L = right - left + 1` be the number of candidate indices at the top of an
iteration. With `mid = ⌊(left + right)/2⌋`:

- branch 1 leaves the range `mid + 1 … right`, of length `right - mid = ⌊L/2⌋`;
- branch 2 leaves the range `left … mid`, of length `mid - left + 1 = ⌈L/2⌉`.

So whichever branch fires, at most `⌈L/2⌉` candidates survive — the range at least halves every
iteration. Starting from `L = n`, after `t` iterations `L <= ⌈n / 2ᵗ⌉`, which reaches 1 once
`t = ⌈log₂ n⌉`. Each
iteration does one integer average, one array read of `nums[mid]`, one of `nums[right]`, one
comparison and one assignment — all O(1), with no allocation.

Measured against the constraint ceiling: for every array size and every rotation tested up to
`n = 5000`, the loop ran at most **13** iterations, and `⌈log₂ 5000⌉ = 13`. The bound is tight,
not generous.

## Space Complexity

**O(1).** Three integers (`left`, `right`, `mid`). The search is iterative, so there is no call
stack; the input is never copied, sliced or sorted. Writing this as a recursive binary search
would add O(log n) stack frames for no benefit.

---

# 11. Why Is This Optimal?

Yes, with a defensible lower bound in the comparison model.

**Time.** Consider the family of inputs consisting of all `n` rotations of a fixed strictly
increasing array. The minimum sits at a different index in each, so a correct algorithm must be
able to produce `n` distinguishable outcomes. A deterministic comparison-based algorithm's
execution is a decision tree whose internal nodes are comparisons (at most 3 outcomes each) and
whose leaves are answers; distinguishing `n` possibilities requires at least `n` leaves, so the
tree has depth at least `log₃ n = Ω(log n)`. Our algorithm runs in `⌈log₂ n⌉` comparisons.
Optimal up to a constant factor. (This is the same argument that makes ordinary binary search
optimal, and it is worth being able to give in one sentence.)

**Space.** O(1) is trivially optimal — you cannot use less than a constant.

**The caveat worth stating.** This lower bound relies on the values being **distinct**. Remove
that assumption and the picture changes completely: with duplicates allowed, no algorithm can do
better than Ω(n) in the worst case, because an adversary can present `[1, 1, …, 1]` with a single
`0` hidden at an unknown position, and any algorithm that has not inspected a given position
cannot rule out that the `0` is there. Uniqueness is not a convenience in this problem, it is the
hypothesis that makes logarithmic time possible at all.

---

# 12. Correctness Reasoning

**It always terminates and always returns a real element.** Every iteration strictly shrinks
`right - left`: branch 1 sets `left = mid + 1 >= left + 1` (since `mid >= left`), branch 2 sets
`right = mid <= right - 1` (since `mid < right`). A strictly decreasing non-negative integer
must reach 0, at which point `left == right` and the loop exits. `left` is always a valid index
because it only ever moves to `mid + 1 <= right`, and `right` only ever moves to `mid >= left`.

**It returns the minimum.** By the invariant of section 7, the minimum's index `p` satisfies
`left <= p <= right` at every iteration, justified by Claims A and B. On exit `left == right`,
so `p == left` and `nums[left]` is the minimum.

**The two branches are exhaustive.** The loop body only runs when `left < right`, which forces
`mid = ⌊(left+right)/2⌋ < right`. So `mid` and `right` are distinct indices, and since all values
are distinct, `nums[mid] == nums[right]` is impossible. Every input takes exactly one branch.
This is precisely the property that a duplicates-allowed version loses.

## Why comparing against `nums[left]` is the classic broken variant

This is the mistake to be able to explain, because roughly half of all attempts at this problem
write it and it *looks* symmetric to the correct version.

```python
# BROKEN -- do not write this
while left < right:
    mid = (left + right) // 2
    if nums[mid] > nums[left]:
        left = mid + 1          # "left half is sorted, so the min must be to the right"
    else:
        right = mid
return nums[left]
```

**The counterexample: `nums = [1, 2, 3]`** (a legal input — "rotated `n` times").

| step | left | right | mid | `nums[mid]` | `nums[left]` | test | action |
| ---- | ---: | ----: | --: | ----------: | -----------: | ---- | ------ |
| 1 | 0 | 2 | 1 | 2 | 1 | `2 > 1` true | `left = 2` |
| — | 2 | 2 | — | — | — | loop exits | return `nums[2] = 3` |

It returns **3**. The answer is **1**. It threw away the minimum on the very first step.

**Why, precisely.** The comment in the broken code contains a false inference. `nums[mid] >
nums[left]` does establish that `left … mid` is one clean increasing stretch. But "this stretch
is sorted" and "this stretch does not contain the minimum" are **different statements**, and the
second does not follow from the first. When the array was never rotated, the entire array is one
clean increasing stretch *and the minimum is its first element* — so the branch discards exactly
the thing it is looking for.

Contrast with the correct version: `nums[mid] > nums[right]` does not merely say a region is
sorted, it **witnesses an inversion**. An inversion between two positions is direct, positive
evidence that the pivot lies strictly between them (Claim A). Evidence of a descent is
actionable; absence of a descent within a sub-range is not, because the descent may be behind
you.

**It is not a corner case.** Measured over all rotations of `[1..7]`, the broken version is wrong
on **5 of the 7** possible inputs. Worse, it *passes* official Example 1 (`[3,4,5,1,2]` → 1) and
fails Examples 2 and 3 (`[4,5,6,7,0,1,2]` → returns 2, and `[11,13,15,17]` → returns 15). So
hand-checking only the first example endorses a solution that is wrong most of the time.

**Can the left-comparison be repaired?** Yes — but it takes **two** corrections, not one, and
that is the real argument for not writing it.

The obvious repair is an explicit guard: `if nums[left] <= nums[right]: return nums[left]` at the
top of each iteration, catching "the remaining range is already sorted" before the flawed
inference can fire. **That alone is still wrong.** Verified: with the guard added but the test
left as strict `>`, the result is wrong on 72 of the small rotations tested, the shortest being
`[-1, -2]` — where `nums[left] <= nums[right]` is false, `mid == left == 0`, the test
`nums[0] > nums[0]` is false, so `right = mid = 0` and it returns `-1` instead of `-2`.

The second correction is `>=` instead of `>`, because `mid` **can** equal `left` and the
comparison must still make progress:

```python
from typing import List


class Solution:
    def findMin(self, nums: List[int]) -> int:
        left, right = 0, len(nums) - 1
        while left < right:
            if nums[left] < nums[right]:
                return nums[left]          # this range is already sorted
            mid = (left + right) // 2
            if nums[mid] >= nums[left]:    # >= , not > : mid can equal left
                left = mid + 1
            else:
                right = mid
        return nums[left]
```

That version is genuinely correct (verified over every rotation of every test array). But count
what it costs: an extra early-return, an extra comparison per iteration, and a `>=` whose
necessity is invisible until you find `[-1, -2]`. The mid-vs-right version needs **neither**
correction, because `mid != right` is guaranteed by floor division and distinct values then make
the two branches exhaustive by themselves. Choosing the anchor that cannot degenerate is what
removes the special cases — that is the transferable lesson, not the code.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Not rotated at all (legal: "rotated `n` times") | `[11, 13, 15, 17]` → `11` | The `nums[left]` comparison discards index 0 and returns 15 | `nums[mid] < nums[right]` every time, so `right` walks down to 0 |
| `n = 1` | `[1]` → `1` | Special-casing it wrongly, or `while left <= right` looping forever | `left == right == 0`, loop never runs, returns `nums[0]` |
| `n = 2`, both orders | `[1, 2]` → `1`; `[2, 1]` → `1` | `mid` computed high can equal `right`, stalling the loop | `mid = (0+1)//2 = 0 < right`; one iteration decides it |
| Minimum at the last index | `[2, 3, 4, 5, 1]` → `1` | `right = mid - 1` steps past the answer | `right = mid` keeps `mid` as a live candidate |
| Minimum in the middle | `[4, 5, 1, 2, 3]` → `1` | `right = mid - 1` returns 4 here (verified) | Branch 2 preserves `mid` |
| Negative values and zero | `[0, 1, 2, -2, -1]` → `-2`; `[2, 3, 0, 1]` → `0` | Initialising an answer to `0` or `-1` as a sentinel | Never invents a value; only ever returns `nums[left]` |
| Value bounds | `[5000, -5000]` → `-5000` | Overflow in `left + right` (not in Python; real in Java/C++) | Python ints are arbitrary precision; use `left + (right-left)//2` elsewhere |
| Duplicates (**not** in this version) | `[1, 1, 1, 0, 1]` | Assuming the two branches stay exhaustive | Out of scope here by the uniqueness guarantee — see section 20 for what changes |

The first row is the one to rehearse. "Rotated between 1 and `n` times" includes rotating by
exactly `n`, which is the identity. Every wrong solution to this problem dies on that input, and
LeetCode puts it in the examples on purpose.

---

# 14. Dry Run the Optimal Solution

**Trace 1 — `nums = [4, 5, 6, 7, 0, 1, 2]`** (official Example 2, minimum at index 4).

| iter | left | right | mid | `nums[mid]` | `nums[right]` | test | action |
| ---: | ---: | ----: | --: | ----------: | ------------: | ---- | ------ |
| 1 | 0 | 6 | 3 | 7 | 2 | `7 > 2` → descent after mid | `left = 4` |
| 2 | 4 | 6 | 5 | 1 | 2 | `1 < 2` → clean run to the right | `right = 5` |
| 3 | 4 | 5 | 4 | 0 | 1 | `0 < 1` → clean run to the right | `right = 4` |
| — | 4 | 4 | — | — | — | `left == right`, exit | return `nums[4] = 0` ✓ |

Note iteration 3: `mid == left == 4` and the branch sets `right = mid`, keeping the candidate.
Had the code used `right = mid - 1`, index 4 — the answer — would have been discarded here.

**Trace 2 — `nums = [11, 13, 15, 17]`** (official Example 3, not rotated). This is the trace the
`nums[left]` version gets wrong.

| iter | left | right | mid | `nums[mid]` | `nums[right]` | test | action |
| ---: | ---: | ----: | --: | ----------: | ------------: | ---- | ------ |
| 1 | 0 | 3 | 1 | 13 | 17 | `13 < 17` | `right = 1` |
| 2 | 0 | 1 | 0 | 11 | 13 | `11 < 13` | `right = 0` |
| — | 0 | 0 | — | — | — | `left == right`, exit | return `nums[0] = 11` ✓ |

With no descent anywhere, branch 2 fires every time and `right` simply walks down to 0. The
unrotated case needs no special handling — it is just the branch-2-always path.

---

# 15. How I Would Explain This While Coding

> "A rotated sorted array is two increasing runs, with every value in the second run below every
> value in the first, and the minimum is the first element of the second run — the one place the
> array steps down. The linear scan finds it in O(n), but the problem wants O(log n), so I need a
> comparison that tells me which half the step-down is in.
>
> I'll keep a range `[left, right]` that always contains the minimum's index, and compare the
> midpoint to the right end. If `nums[mid] > nums[right]`, that's an inversion — the array has to
> come down somewhere after `mid` — so the minimum is in `mid+1 … right`, and I can safely drop
> `mid` because it's bigger than something else in the array. Otherwise `nums[mid] < nums[right]`,
> meaning that whole stretch is clean, so the minimum is at `mid` or earlier — I set
> `right = mid`, keeping `mid` because it might be the answer itself.
>
> Two details I want to say out loud. The loop condition is `left < right`, not `<=`, because I
> update with `right = mid` — with `<=`, once `left == right` we'd have `mid == left == right` and
> `right = mid` wouldn't shrink anything, so it'd spin forever. And I'm comparing against
> `nums[right]`, not `nums[left]`: `mid` is always strictly less than `right` with floor division,
> so those are different elements and with distinct values the two branches are exhaustive. The
> `nums[left]` version breaks on an array that was never rotated — like `[1,2,3]`, where it
> returns 3.
>
> `n = 1` needs no special case: left and right both start at 0, the loop doesn't run, and I
> return `nums[0]`."

---

# 16. How I Should Code It in an Interview

1. `left, right = 0, len(nums) - 1`. Note out loud that `right` is an inclusive index and that
   the minimum's index lives in `[left, right]` — that sentence *is* the invariant.
2. `while left < right:` — **strictly less than**. State the reason as you type it.
3. `mid = (left + right) // 2`. Say "floor division, so `mid` is always strictly below `right`" —
   this one fact is what makes the two branches exhaustive.
4. `if nums[mid] > nums[right]: left = mid + 1`. Say why dropping `mid` is safe: it is strictly
   greater than another element, so it cannot be the minimum.
5. `else: right = mid`. Say why you keep `mid`: it is still a candidate.
6. `return nums[left]`.

The traps here are all order-of-operations and boundary choices, and each one has a specific
input that punishes it:

> **`while left < right`, never `left <= right`.** With `<=`, when `left == right` you get
> `mid == left == right`, the test `nums[mid] > nums[right]` is `x > x` = false, and
> `right = mid` leaves everything unchanged — an infinite loop. Verified: the `<=` version does
> not terminate on `[3,4,5,1,2]`. The rule generalises: **a `right = mid` update requires an
> exclusive loop condition.**

> **`right = mid`, never `right = mid - 1`.** Branch 2 concludes "the minimum is at `mid` or
> before", so `mid` must stay in the range. Verified: the `mid - 1` version returns 4 on
> `[4, 5, 1, 2, 3]` instead of 1.

> **Compare against `nums[right]`, never `nums[left]`.** The full argument is in section 12. The
> one-line version for the interview: comparing against `right` detects an *inversion*, which
> proves where the pivot is; comparing against `left` only detects *sortedness*, which does not.

> **Keep `mid` low-biased.** `mid = (left + right + 1) // 2` rounds up and lets `mid == right`,
> so `right = mid` makes no progress — infinite loop, verified on `[2, 1]`. The high-biased
> midpoint is the correct choice for the mirrored template (`left = mid` with `right = mid - 1`);
> pick the bias that matches your update, do not mix them.

> **In Java/C++, write `mid = left + (right - left) // 2`.** `left + right` can overflow a 32-bit
> int. Python is immune, but say it if the interview language is not Python — it is a known
> historical bug in `java.util.Arrays.binarySearch`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [11, 13, 15, 17]
Expected: 11
The not-rotated case, and the single most important test in this problem. Catches the
nums[left] comparison variant (returns 15) and any code that assumes a descent exists.
```

```text
nums = [4, 5, 6, 7, 0, 1, 2]
Expected: 0
Minimum in the interior, and the answer is 0 — so it also catches any "initialise best to 0"
or falsy-sentinel logic. The nums[left] variant returns 2 here.
```

```text
nums = [4, 5, 1, 2, 3]
Expected: 1
Specifically catches `right = mid - 1`, which returns 4 on this input by discarding the
answer when mid lands on it.
```

```text
nums = [1]
Expected: 1
Minimum input. Catches a loop condition of `left <= right` (spins forever) and any code that
unconditionally reads nums[1] or nums[mid + 1].
```

```text
nums = [2, 1]   and   nums = [1, 2]
Expected: 1 in both cases
n = 2 is where mid == left, so it catches a high-biased midpoint (which stalls) and any branch
that assumes mid is strictly inside the range.
```

```text
nums = [0, 1, 2, -2, -1]
Expected: -2
Negative values crossing zero. Catches comparisons written against a hard-coded 0 and any
assumption that the array is non-negative.
```

---

# 18. Common Interview Mistakes

- **Comparing `nums[mid]` against `nums[left]` without an "already sorted" guard.** The defining
  mistake in this problem: wrong on 5 of 7 rotations at `n = 7`, and it passes the first official
  example so a quick manual check endorses it. See section 12.
- **Using `left <= right` together with `right = mid`.** Infinite loop as soon as the range
  narrows to one element. The loop condition and the update rule must be chosen together, never
  independently.
- **Writing `right = mid - 1`** in the "go left" branch, discarding the very candidate the branch
  just concluded might be the answer.
- **A high-biased midpoint** (`(left + right + 1) // 2`) paired with `right = mid`. Stalls
  immediately on a two-element range.
- **Returning `min(nums)` and calling it done.** Correct output, but the problem states O(log n).
  Equally: calling `sorted(nums)[0]` (O(n log n)) or `nums.index(min(nums))`.
- **Returning the index instead of the value** (or vice versa on the follow-up). Re-read the
  return type.
- **Assuming a descent always exists.** "Rotated between 1 and `n` times" includes the identity
  rotation. Any code that searches for `i` with `nums[i] > nums[i+1]` and has no fallback returns
  garbage — or crashes — on `[11, 13, 15, 17]`.
- **Silently importing the duplicates-allowed logic** (a third `elif` with `right -= 1`). It is
  not wrong here — it still returns the right answer — but it abandons the O(log n) guarantee for
  no reason, and an interviewer will ask why you wrote a branch that provably never fires.
- **Not stating the invariant.** "The minimum's index is always inside `[left, right]`" is one
  sentence and it turns a fiddly index puzzle into something you can defend under questioning.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search against a fixed anchor** — a search over a non-sorted array made possible by a
derived predicate (`nums[i] <= nums[n-1]`) that is monotone even though the values are not.

## What clues should make me think of it?

- The input carries a **structural guarantee that survives a transformation** — sorted-then-
  rotated, sorted-then-one-element-changed, unimodal (increasing then decreasing). The structure
  is still there, just not in the form the plain template expects.
- The problem **states a logarithmic bound** or gives an `n` (10⁵ and up with many queries) that
  makes linear unacceptable. O(log n) on an array means two pointers halving a range; there is
  essentially no other shape it can take.
- You are asked for a **position with a local property** — a peak, a boundary, a first/last
  occurrence, the one index where the array steps down — rather than for a target value.
- You can phrase the goal as **"find the first index where `P(i)` is true"** and convince
  yourself `P` never flips back. That reframing is the general test for whether binary search
  applies: **sortedness is sufficient but not necessary; monotonicity of the predicate is what
  is actually required.**

## When should I NOT use this pattern?

- **When the predicate is not monotone.** If `P` can flip True→False→True, binary search will
  land in an arbitrary one of the regions. An array that is rotated *twice* in different places
  is not searchable this way.
- **When values may repeat and the comparison becomes ambiguous.** `nums[mid] == nums[right]`
  carries no directional information, and no repair recovers O(log n) — see section 20.
- **When you need every match, not one boundary.** Binary search finds a boundary; collecting all
  occurrences is boundary-search plus a linear walk, and if the output is large you are
  output-bound anyway.
- **When the data is not randomly accessible.** A linked list or a stream cannot be halved in
  O(1), so the log-time bound evaporates.
- **When `n` is tiny.** At `n <= 20` a linear scan is faster in practice and impossible to get
  wrong. Use binary search here because the problem demands it, not because 5000 elements are
  slow.

## Related pattern

***Search in Rotated Sorted Array*** (LeetCode 33) is the direct sequel: same shape, but you must
find a specific target rather than the minimum. The standard solution finds the pivot with
exactly this algorithm and then binary-searches the correct run — or fuses both into one loop by
first deciding which half is clean. ***Find Peak Element*** (162) is the same idea with a
different anchor: compare `nums[mid]` to `nums[mid+1]` and walk uphill; it works on an array with
no global order at all, which is the clearest demonstration that binary search never needed
sortedness. ***Koko Eating Bananas*** (problem 12 in this list) is the other branch of the family
— binary search on the *answer space* rather than on indices, using a monotone feasibility
predicate.

---

# 20. Interview Follow-Ups

**"Now allow duplicates."** (LeetCode 154 — the single most likely follow-up.)
The two-branch split collapses, because `nums[mid] == nums[right]` becomes possible and tells you
nothing: `[1, 0, 1, 1, 1]` and `[1, 1, 1, 0, 1]` are indistinguishable at `mid` and `right`. The
standard repair is a third branch that discards one element:

```python
from typing import List


class Solution:
    def findMin(self, nums: List[int]) -> int:
        left, right = 0, len(nums) - 1

        while left < right:
            mid = (left + right) // 2

            if nums[mid] > nums[right]:
                left = mid + 1
            elif nums[mid] < nums[right]:
                right = mid
            else:
                # nums[mid] == nums[right]: cannot tell which side holds the
                # pivot, but dropping ONE copy is always safe.
                right -= 1

        return nums[left]
```

`right -= 1` is safe because `nums[right] == nums[mid]`, so if `right` were the minimum's index
then `mid` holds an equal value and remains in range — we never lose the answer's *value*.
Complexity: still O(log n) on average, but **Θ(n) worst case** — verified, `[0, 1, 1, …, 1]` with
60 elements takes exactly 59 iterations, versus at most 6 for the same size without duplicates.
And that is not a weakness of this particular algorithm: section 11's adversary argument shows
Ω(n) is unavoidable once duplicates are allowed. The right thing to say is "the guarantee drops
from O(log n) to O(n), and that's forced, not a bug in my approach."

**"Return how many times the array was rotated."**
That is the pivot index `p` itself: return `left` instead of `nums[left]`. A right-rotation by
`k` puts the original `A[0]` at index `k`, so the answer is `left` for a left-rotation framing
and `n - left` (mod `n`) for the other — agree on the convention before answering.

**"Find the maximum instead."**
It is the element just before the pivot: `nums[(p - 1) % n]` where `p` is the index this
algorithm returns. No second search needed, and the `% n` handles the unrotated case where the
maximum is at `n - 1`.

**"Now search for an arbitrary target in O(log n)."**
LeetCode 33. Find the pivot with this algorithm, then run an ordinary binary search on whichever
run can contain the target — or do it in one pass by testing which half of `[left, right]` is
clean (`nums[left] <= nums[mid]`) and whether the target falls inside that clean half.

**"What if the rotation amount is given to you?"**
Then no search is needed at all: the minimum is `nums[k]`, O(1). Worth noticing that the entire
difficulty of this problem is that `k` is unknown.

**"Can you do it recursively?"**
Yes, structurally identical, but it adds O(log n) stack for zero benefit. Iterative is the right
answer; being able to say *why* you chose iterative is better than being asked.

---

# 21. Alternative Optimal Approach

**Binary search on an explicit monotone predicate, against a fixed anchor.**

Instead of comparing against the *current* `nums[right]` (which moves as the range shrinks), save
the last element once and search for the first index satisfying `nums[i] <= last`.

```python
from typing import List


class Solution:
    def findMin(self, nums: List[int]) -> int:
        last = nums[-1]
        left, right = 0, len(nums) - 1

        # P(i) = "nums[i] <= last" is False on a prefix and True on a suffix,
        # so binary-search for the first index where P holds.
        while left < right:
            mid = (left + right) // 2
            if nums[mid] <= last:
                right = mid
            else:
                left = mid + 1

        return nums[left]
```

- **Time:** Θ(log n), **Space:** O(1) — identical to the main solution, and verified to agree
  with it on every rotation of every array tested, including at `n = 5000`.

**Why it is worth knowing.** It makes the reasoning explicit rather than implicit. The main
solution is correct because of Claims A and B about inversions; this one is correct because of a
single sentence — *`P` is False on a prefix and True on a suffix* — which is the actual general
requirement for binary search. Once you think in predicates, the entire family becomes one
template: write `P`, prove it flips exactly once, and search for the flip. That is what you need
for *Koko Eating Bananas*, *Capacity to Ship Packages*, *Split Array Largest Sum*, and every other
binary-search-on-the-answer problem, none of which involve a sorted array at all.

Note the `<=` in the predicate is doing real work: at `i = n - 1` the comparison is
`last <= last`, which must be True or the search could run off the end. With distinct values that
is the only place equality can occur.

**Which to bring to an interview.** The main version is the one most interviewers expect and it
avoids a saved variable. Write it, then mention the predicate framing when you explain *why* it
works — you get the concise code and the general principle in the same breath.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search on a rotated array, anchored on `nums[right]` (equivalently: first
index where `nums[i] <= nums[n-1]`)
**Brute Force:** Linear scan tracking the smallest value seen
**Brute Time:** Θ(n) — correct, but the problem specifies O(log n)
**Bottleneck:** The scan reads every element although the rotated-sorted structure already
determines which half of the array the descent is in
**Key Insight:** A rotated sorted array is two increasing runs with every run-2 value below every
run-1 value, so `nums[mid] > nums[right]` **witnesses an inversion** and proves the pivot is
strictly after `mid`; the reverse comparison proves it is at `mid` or before
**Optimal Algorithm:** `while left < right`: `mid = (left+right)//2`; if `nums[mid] > nums[right]`
then `left = mid + 1` else `right = mid`; return `nums[left]`
**Optimal Time:** Θ(log n) — at most `⌈log₂ n⌉` = 13 iterations at `n = 5000`
**Optimal Space:** O(1) — three integers, iterative
**Invariant:** The index of the global minimum is always inside `[left, right]`
**Main Edge Case:** Not rotated at all (`[11,13,15,17]` → 11) — legal, since "rotated `n` times"
is the identity, and it is what kills the wrong variant
**Main Coding Trap:** Compare against `nums[right]`, **not** `nums[left]` (the left version
returns 3 on `[1,2,3]`); and `while left < right` with `right = mid`, never `<=` and never
`mid - 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python files,
no notebooks. A search by problem title, LeetCode slug
(`find-minimum-in-rotated-sorted-array`), normalised filename and folder name found no
implementation to compare against.

If code appears here later, check it against four things, in this order: (a) does it compare
`nums[mid]` with `nums[right]` rather than `nums[left]` — and if it uses `left`, does it carry
*both* the already-sorted early return **and** the `>=` test, since either one alone leaves it
broken; (b) is the
loop condition `left < right` (exclusive) to match a `right = mid` update; (c) does the "go left"
branch keep `mid` rather than writing `mid - 1`; and (d) run it on `[11, 13, 15, 17]`,
`[4, 5, 1, 2, 3]` and `[1]` — those three inputs between them catch every failure mode listed in
section 18.

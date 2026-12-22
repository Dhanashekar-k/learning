# Check if Array Is Sorted and Rotated

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/check-if-array-is-sorted-and-rotated
**Topics:** Array
**Main Pattern:** Circular adjacent-pair scan — count descents, accept 0 or 1
**CSV Position:** 108
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an array `nums` and must decide whether it *could* have been produced by taking
some non-decreasing array `A` and rotating it. LeetCode pins down "rotating" precisely:
rotating `A` by `x` positions yields `B` with `B[i] == A[(i + x) % len(A)]`.

The details that shape the algorithm:

- **Rotating by zero counts.** So an already-sorted array is a "yes". People lose the easy
  cases by writing a check that demands an actual rotation.
- **`A` may contain duplicates**, and the statement says so explicitly. That single sentence is
  the reason the intuitive "find where the array wraps and verify from there" approaches break.
  With duplicates there is no unique "smallest element position" to pivot on.
- **Non-decreasing, not strictly increasing.** `[2, 2, 2]` is sorted. Every comparison in the
  final solution has to be a strict `>` for a violation, never `>=`.
- The return type is a boolean. We never have to produce `x` or reconstruct `A`.
- Constraints: `1 <= len(nums) <= 100`, `1 <= nums[i] <= 100`.

What actually makes it interesting: rotation is a *circular* operation, but arrays are linear.
Every attempt to handle it linearly — find the break, check the two halves, then check the
seam — collects special cases. Thinking of `nums` as a ring from the start makes almost all of
them disappear.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately note the two easy-to-miss words: *including zero*, and
   *duplicates*.
2. Confirm non-decreasing rather than strictly increasing.
3. Reduce the question to something more checkable, out loud: `nums` is a rotation of a sorted
   array exactly when **some rotation of `nums` is itself sorted**. That reframing is what makes
   a brute force obvious.
4. Give the brute force and its cost, then attack it.

Something you could actually say:

> "So `nums` is a rotation of some sorted array. Rotation is invertible — if I can rotate a
> sorted array into `nums`, I can rotate `nums` back into a sorted array. So the question is
> just: is *any* of the `n` rotations of `nums` non-decreasing? That gives me an obvious `O(n²)`
> baseline: build each rotation and check it.
>
> Now, a rotation doesn't reorder anything. It just picks a different place to cut the ring. So
> all `n` rotations are checking the same `n` neighbour comparisons — the ones going around the
> circle — and a rotation starting at index `s` checks all of them except the one pair that got
> cut apart. So the whole thing collapses to: how many places does the ring go *down*? If it's
> zero or one, I can cut there and be sorted. If it's two or more, no single cut can fix both.
>
> Let me also flag: because duplicates are allowed, I'm deliberately not going to look for
> 'the minimum' — with `[1, 1, 2, 1]` there are three of them and only one is the right pivot."

---

# 3. Clarifying Questions

- Is a rotation by zero allowed, i.e. does an already-sorted array return true? (Statement says
  yes, but confirm — it changes the accepted answer for `[1, 2, 3]`.)
- Is the original array non-decreasing or strictly increasing? (Non-decreasing; duplicates are
  explicitly permitted.)
- Can the array be empty? (No — `len >= 1`. Worth knowing, because a circular scan on an empty
  array would need a guard.)
- Do you want the rotation amount as well, or only the boolean?
- Am I allowed to modify or sort the input in place?

**Which constraints actually decide the algorithm:** honestly, they do not force much. `n <= 100`
makes the `O(n²)` brute force about 10,000 operations, which passes instantly. There is no
timing pressure here at all, so what is being tested is whether you can find the clean
characterisation rather than whether you can hit a complexity target. The constraint that
*does* matter is `1 <= nums[i] <= 100` combined with `n` up to 100 — the value range is no
bigger than the array, so duplicate-heavy inputs are the norm, not an afterthought, and any
approach that assumes distinct values will meet them in the test set.

---

# 4. What Should I Notice?

### "Rotated some number of positions (including zero)"

The accepted set includes the un-rotated sorted array. Any check of the form "there must be
exactly one place where the array drops" is therefore wrong on `[1, 2, 3]`… except that it
isn't, once you count circularly, because the wrap from `3` back to `1` *is* a drop. That
coincidence is one of the nicer things about the circular formulation, and it is worth
noticing rather than stumbling into.

### Rotation is invertible, so the question flips

If `nums[i] == A[(i + x) % n]` for a sorted `A`, then rotating `nums` by `n - x` reproduces `A`
exactly. So:

> `nums` is a rotated sorted array **⟺** at least one of the `n` rotations of `nums` is
> non-decreasing.

That equivalence converts an existential over *unknown sorted arrays* into an existential over
*n concrete candidates*, which is what makes a brute force writable at all.

### A rotation does not reorder anything — it only chooses where to cut

Lay `nums` out on a circle. The `n` neighbour pairs `(nums[i], nums[(i+1) % n])`, wrap included,
belong to the circle, not to any particular rotation. Rotating to start at index `s` produces a
linear array whose `n - 1` internal adjacent pairs are **exactly those `n` circular pairs minus
one** — the pair `(nums[s-1], nums[s])` that the cut separated.

That is the whole problem in one sentence. Every rotation is checking the same fixed set of
comparisons, and each rotation is allowed to *ignore* exactly one of them.

### "There may be duplicates in the original array"

Read this as a warning label. It rules out the two approaches that feel natural:

- "Find the minimum and rotate so it comes first." With `[1, 1, 2, 1]` the minimum value `1`
  appears at indices 0, 1 and 3, and only index 3 is the right pivot. Pick the first occurrence
  and you get `[1, 1, 2, 1]`, unsorted, and you answer `False` — but the true answer is `True`
  (`[1,1,1,2]` rotated by 1). The mirrored bug lives in `[1, 2, 1, 1]`, where the *last*
  occurrence is the wrong one.
- "Binary search for the pivot like in *Find Minimum in Rotated Sorted Array*." Duplicates
  degrade that to `O(n)` anyway, and worse, it presumes the array *is* a rotated sorted array —
  which is the very thing we are being asked to decide. You cannot use a search that assumes
  the answer.

### `n <= 100`

No complexity pressure. The reason to find the linear solution is that it is short, has no
special cases, and generalises — not that the alternative times out. Say that honestly rather
than inventing a TLE.

---

# 5. Brute-Force Approach

## Intuition

Use the equivalence from section 4 directly: generate all `n` rotations of `nums` and ask
whether any one of them is non-decreasing.

## Algorithm

1. For each `shift` from `0` to `n - 1`:
2. &nbsp;&nbsp;Build `rotated`, where `rotated[i] = nums[(shift + i) % n]`.
3. &nbsp;&nbsp;Walk `rotated` and check that no element exceeds its successor.
4. &nbsp;&nbsp;If that check passes, return `True`.
5. Having tried every rotation without success, return `False`.

## Python Code

```python
from typing import List


class Solution:
    def check(self, nums: List[int]) -> bool:
        n = len(nums)

        for shift in range(n):
            # The array we get by starting at index `shift` and wrapping around.
            rotated = [nums[(shift + i) % n] for i in range(n)]

            is_sorted = True
            for i in range(n - 1):
                if rotated[i] > rotated[i + 1]:
                    is_sorted = False
                    break

            if is_sorted:
                return True

        return False
```

## Time Complexity

The outer loop runs `n` times. Each iteration builds a list of `n` elements (`n` modulo
operations and `n` writes) and then performs up to `n - 1` comparisons. So each iteration is
`Θ(n)` and the total is `n · Θ(n)` = **O(n²)**. The worst case is a genuine "no" answer, where
no rotation short-circuits and every one of the `n` checks runs to the end — roughly `n²`
comparisons, about 10,000 at the constraint ceiling.

## Space Complexity

**O(n)** auxiliary: the `rotated` list holds `n` elements. It is rebuilt each iteration, so the
peak is one copy, not `n` copies.

## Why This Approach Is Too Slow / Not Ideal

It passes — at `n = 100` this is milliseconds. The problem is that it is doing the *same*
comparisons over and over, and you can say exactly which ones.

There are only `n` distinct neighbour comparisons in play: the circular pairs
`(nums[i], nums[(i+1) % n])` for `i = 0 … n-1`. The rotation starting at `shift = s` evaluates
`n - 1` of them — everything except the pair `(nums[s-1], nums[s])`. So across all `n`
rotations we evaluate `n(n-1)` comparisons drawn from a pool of only `n` distinct facts. At
`n = 100` that is 9,900 comparisons re-deriving 100 facts, each one recomputed 99 times.

On top of that, the `rotated` list is pure waste: rotation never changes which pairs are
adjacent on the circle, so materialising a permuted copy just to compare neighbours produces no
information the original array did not already carry.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of waste, and it is worth separating them:

1. **The comparisons.** As counted above, `n` rotations × `n-1` comparisons each, drawn from
   only `n` distinct circular pairs. Every pair is tested `n - 1` times and gives the same
   answer every time — the values never change.
2. **The copies.** Each iteration allocates and fills an `n`-element list whose only purpose is
   to make the same neighbours adjacent again in a different order.

The second one is easy to remove (index with `%` instead of copying), and doing so drops the
space to `O(1)` but leaves the time at `O(n²)`. The first is the real bottleneck.

## What information do I wish I had?

> "I wish I knew, from a single pass, the exact **set of circular positions where the array goes
> down**. Because then checking a rotation would not require walking it at all — the rotation
> starting at `s` is sorted precisely when that set is empty or contains nothing but the cut
> position `s-1`."

That is the wish stated in a form you can act on. And once it is stated, the follow-up is
immediate: I do not even need the *set*, I only need its **size**.

- If the set is empty, every rotation is sorted — pick `s = 0`.
- If the set has exactly one element `i`, then cutting right after `i`, i.e. `s = i + 1`, hides
  that one descent inside the cut, and every other pair is fine. Sorted.
- If the set has two or more elements, then whichever `s` I choose, the cut hides at most one
  of them, so at least one descent survives *inside* the rotated array. No rotation can be
  sorted.

So the entire answer is a comparison against a single integer: **is the number of circular
descents at most 1?**

## What data structure or technique provides that?

Nothing but a counter. This problem is a good reminder that "optimise the brute force" does not
always mean "reach for a hash map" — sometimes the right move is to notice that the outer loop
was iterating over something that never mattered.

The one technique worth naming is the **circular index**: comparing `nums[i]` with
`nums[(i + 1) % n]` over `i = 0 … n-1`. Writing the loop that way rather than as
`range(n - 1)` plus a separate wrap-around check is what folds the "seam" case into the general
case and kills the special-casing that makes linear attempts at this problem so bug-prone.

## What complexity does that remove?

The outer loop disappears entirely — not "gets faster", disappears. We go from `n` passes over
the array to one, and from building a rotated copy to holding a single integer:

- **Time: O(n²) → O(n).**
- **Space: O(n) → O(1).**

And the code shrinks from twelve lines with a nested loop and a flag variable to four lines with
no flags at all — which matters, because the flag-and-break structure of the brute force is
exactly where off-by-one bugs live.

---

# 7. Optimal Approach

## Core Idea

Walk the array once, treating it as a ring. Count the positions `i` where
`nums[i] > nums[(i + 1) % n]` — call these **descents**, and note that `i = n - 1` compares the
last element back to the first, so the wrap-around is counted like any other position. Return
whether that count is at most 1.

## Why This Works

Because of the cut argument from section 6: a rotation is exactly a choice of which circular
pair to cut, and cutting removes exactly one pair from consideration. With zero descents there
is nothing to hide, with one descent there is exactly one cut that hides it, and with two or
more, one cut is not enough. Section 12 turns this into a proof in both directions.

Two facts fall out that are worth carrying:

- **Zero descents means every element is equal.** From `nums[0] <= nums[1] <= … <= nums[n-1]`
  and the wrap `nums[n-1] <= nums[0]`, the chain closes and forces equality throughout. So the
  `d = 0` case is not "already sorted" — it is the much narrower "all identical". An
  already-sorted-but-increasing array like `[1, 2, 3]` has `d = 1`, the descent being the wrap.
- **For `n <= 2` the answer is always `True`.** For `n = 1` the only circular pair compares an
  element with itself, so `d = 0`. For `n = 2` the two pairs are `(a, b)` and `(b, a)`, and at
  most one of them can be a strict descent, so `d <= 1`. This matches reality: any one- or
  two-element array is trivially some rotation of its own sorted version.

## Invariant

**After processing index `i`, `descents` holds exactly the number of positions `j` in
`0 … i` for which `nums[j] > nums[(j + 1) % n]`.**

At the end of the loop, `i = n - 1`, so `descents` is the size of the complete circular descent
set — the single number the answer depends on.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)` and initialise `descents = 0`.
2. For `i` from `0` to `n - 1` **inclusive** — note the upper limit is `n - 1`, not `n - 2`;
   the final iteration is the wrap-around comparison and it is not optional:
3. &nbsp;&nbsp;Let `nxt = nums[(i + 1) % n]`, which is `nums[0]` when `i == n - 1`.
4. &nbsp;&nbsp;If `nums[i] > nxt` — strictly greater, so equal neighbours are not a descent —
   increment `descents`.
5. Return `descents <= 1`.

No early exit is needed. You *could* bail out the moment `descents` hits 2, and it is a
legitimate micro-optimisation, but it does not change the asymptotics and it adds a branch to
narrate. Leave it out unless asked.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def check(self, nums: List[int]) -> bool:
        n = len(nums)
        descents = 0

        # Compare every element with its circular successor, so the pair
        # (nums[n - 1], nums[0]) is counted like any other.
        for i in range(n):
            if nums[i] > nums[(i + 1) % n]:
                descents += 1

        return descents <= 1
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop body executes exactly `n` times — once per index, no early exit, no nested
loop. Each body performs one addition, one modulo, two array reads, one integer comparison and
at most one increment, all constant-time on values bounded by 100. So the total is `n · O(1)`,
i.e. `Θ(n)` exactly, not merely `O(n)`: the algorithm always does the same amount of work
regardless of input, which is a small nice property to mention.

At the constraint ceiling that is 100 comparisons, against the brute force's ~9,900.

## Space Complexity

**O(1)** auxiliary. Two integers, `n` and `descents`, plus the loop variable. No copy of the
array is made, no recursion, and the input is not modified.

---

# 11. Why Is This Optimal?

Yes, asymptotically, and the lower-bound argument is concrete rather than hand-waved.

Any correct algorithm must read every element. Suppose an algorithm answers without reading
`nums[k]` for some index `k`. Start it on `nums = [1, 2, 3, 4, 5]`, for which the answer is
`True`. An adversary can now change that one unread cell and flip the answer to `False`:

| unread index `k` | edited array | circular descents | answer |
| ---------------- | ------------ | ----------------- | ------ |
| 0 | `[3, 2, 3, 4, 5]` | `3>2` and wrap `5>3` → 2 | `False` |
| 1 | `[1, 5, 3, 4, 5]` | `5>3` and wrap `5>1` → 2 | `False` |
| 2 | `[1, 2, 1, 4, 5]` | `2>1` and wrap `5>1` → 2 | `False` |
| 3 | `[1, 2, 3, 1, 5]` | `3>1` and wrap `5>1` → 2 | `False` |
| 4 | `[1, 2, 3, 4, 3]` | `4>3` and wrap `3>1` → 2 | `False` |

Since the algorithm did not look at position `k`, it cannot distinguish the original from the
edit, so it is wrong on one of them. Every index must be read, giving an **Ω(n) lower bound**,
and our algorithm is `Θ(n)`. (I checked all five of those edits in the verification script.)

Space is also as good as it gets: `O(1)` auxiliary, and you cannot do better than reading the
input. So this is optimal in both resources, with no tradeoff to name — which is unusual and
worth saying, because most "optimal" solutions buy time with memory and this one buys it with a
better characterisation.

---

# 12. Correctness Reasoning

Write `D = { i ∈ [0, n-1] : nums[i] > nums[(i+1) % n] }` for the circular descent set and
`d = |D|`, the value the loop computes. Write `R_s` for the rotation of `nums` starting at
index `s`, that is `R_s[i] = nums[(s + i) % n]`.

**Step 1 — the question is equivalent to "some `R_s` is non-decreasing".**
If `nums` is a sorted array `A` rotated by `x`, so `nums[i] = A[(i + x) % n]`, then take
`s = (n - x) % n`. Then `R_s[i] = nums[(s + i) % n] = A[(s + i + x) % n] = A[i]`, because
`s + x ≡ 0 (mod n)`. So `R_s = A`, which is non-decreasing. Conversely, if some `R_s` is
non-decreasing, set `A = R_s`; then `nums[i] = A[(i - s) % n] = A[(i + (n - s)) % n]`, so `nums`
is `A` rotated by `x = (n - s) % n`. The two statements are the same statement.

**Step 2 — `R_s` is non-decreasing ⟺ `D ⊆ {(s-1) mod n}`.**
The internal adjacent pairs of `R_s` are `(R_s[i], R_s[i+1])` for `i = 0 … n-2`, which are
`(nums[(s+i) % n], nums[(s+i+1) % n])`. As `i` runs over `0 … n-2`, the index `(s+i) % n` runs
over every residue except `(s-1) mod n`. So the pairs of `R_s` are precisely the `n` circular
pairs with the single pair at position `(s-1) mod n` removed. Therefore `R_s` has no internal
descent ⟺ no element of `D` other than possibly `(s-1) mod n` exists ⟺ `D ⊆ {(s-1) mod n}`.

**Step 3 — `d <= 1` implies `True`.**
If `d = 0` take `s = 0`: `D = ∅ ⊆ {n-1}`, so `R_0 = nums` is itself non-decreasing.
If `d = 1` with `D = {i}` take `s = (i + 1) % n`: then `(s - 1) mod n = i`, so
`D = {i} ⊆ {(s-1) mod n}`, and by Step 2 `R_s` is non-decreasing. Either way Step 1 gives
`True`.

**Step 4 — `d >= 2` implies `False`.**
Fix any `s`. The set `{(s-1) mod n}` has exactly one element, and `|D| >= 2`, so
`D ⊄ {(s-1) mod n}`. By Step 2 no `R_s` is non-decreasing, and by Step 1 the answer is `False`.

Steps 3 and 4 together give `answer ⟺ d <= 1`, which is exactly what the code returns.

**Why `>` and not `>=`.** Step 2 needs "no internal descent", and a non-decreasing array permits
equal neighbours. Counting `nums[i] >= nums[(i+1) % n]` would count `[2, 2, 2]` as three
"descents" and reject it, though it is sorted and therefore a valid rotation by zero.

**Termination.** A bounded `for` over `n` indices with no back-jumps and no mutation of `nums`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[100]` | Circular comparison against itself mis-handled, or `range(n-1)` making the loop empty and the logic untested | `nums[0] > nums[0]` is false, `d = 0`, returns `True` |
| Two elements, descending | `[2, 1]` | Assuming any drop means "no" | Pairs are `(2,1)` and `(1,2)`; only one descent, so `True` — correct, since `[1,2]` rotated by 1 is `[2,1]` |
| All values equal | `[7, 7, 7, 7]` | Using `>=` for the comparison, which counts every pair and returns `False` | Strict `>` gives `d = 0` → `True` |
| Already sorted, strictly increasing | `[1, 2, 3, 4, 5]` | Requiring `d == 0`, or requiring `d == 1`, instead of `d <= 1` | The wrap `5 > 1` is the one and only descent, `d = 1` → `True` |
| Strictly decreasing, `n >= 3` | `[3, 2, 1]` | Confusing "reverse sorted" with "rotated sorted" | `3>2` and `2>1` are two descents (wrap `1<=3` is not) → `False` |
| Duplicates straddling the rotation point | `[1, 1, 2, 1]` | Pivoting at the *first* occurrence of the minimum, which lands on index 0 and fails | Descent set is `{2}` only, `d = 1` → `True`, no pivot needed |
| Mirrored duplicate case | `[1, 2, 1, 1]` | Pivoting at the *last* occurrence of the minimum, index 3, which also fails | Descent set is `{1}`, `d = 1` → `True` |
| One internal descent plus a wrap descent | `[2, 3, 1, 5]` | Counting only `i = 0 … n-2` and forgetting the wrap → returns `True` | `3>1` and wrap `5>2` give `d = 2` → `False` |
| Maximum length input | `list(range(1, 101))` and its rotations | Off-by-one at the `n = 100` boundary | Loop is `range(n)`, so index `99` compares `nums[99]` with `nums[0]` |

---

# 14. Dry Run the Optimal Solution

`nums = [3, 4, 5, 1, 2]`, `n = 5` — the official example, answer `True`:

| i | nums[i] | nums[(i+1) % 5] | descent? | descents after |
| - | ------: | --------------: | -------- | -------------: |
| 0 | 3 | 4 | no | 0 |
| 1 | 4 | 5 | no | 0 |
| 2 | 5 | 1 | **yes** | 1 |
| 3 | 1 | 2 | no | 1 |
| 4 | 2 | 3 *(wrap)* | no | 1 |

`d = 1 <= 1` → `True`. The single descent at `i = 2` says "cut after index 2", and indeed
starting at index 3 gives `[1, 2, 3, 4, 5]`.

`nums = [2, 3, 1, 5]`, `n = 4` — the case that punishes forgetting the wrap:

| i | nums[i] | nums[(i+1) % 4] | descent? | descents after |
| - | ------: | --------------: | -------- | -------------: |
| 0 | 2 | 3 | no | 0 |
| 1 | 3 | 1 | **yes** | 1 |
| 2 | 1 | 5 | no | 1 |
| 3 | 5 | 2 *(wrap)* | **yes** | 2 |

`d = 2` → `False`. An implementation that looped only to `i = n - 2` would stop at 1 descent
and wrongly answer `True`. Sanity check by hand: the rotations are `[2,3,1,5]`, `[3,1,5,2]`,
`[1,5,2,3]`, `[5,2,3,1]` — none sorted.

---

# 15. How I Would Explain This While Coding

> "First I'll turn the question around: rotation is invertible, so instead of asking whether
> some sorted array rotates into `nums`, I'll ask whether `nums` rotates into something sorted.
> That's `n` candidates, and checking each is `O(n)`, so the baseline is `O(n²)`.
>
> But rotating doesn't change anybody's neighbours on the circle — it only decides where to cut
> the circle open. So all `n` rotations are looking at the same `n` circular neighbour pairs,
> and the rotation starting at `s` just gets to skip the one pair the cut separated. Which
> means: if the circle has no descending pair, everything is sorted already; if it has exactly
> one, I cut there and it's sorted; if it has two, one cut can only hide one of them and the
> other stays inside the array.
>
> So I count descents around the ring — `nums[i]` against `nums[(i+1) % n]`, including the wrap
> from the last element back to the first — and return whether the count is at most one. One
> pass, constant space.
>
> Two things I'll be careful about. The comparison is strictly greater-than, because the
> original array is non-decreasing so equal neighbours are fine. And the loop goes to `n`, not
> `n - 1` — the wrap-around pair is a real pair, and it's the one that makes `[2, 3, 1, 5]`
> come out false."

---

# 16. How I Should Code It in an Interview

1. Grab `n = len(nums)` first — you need it for the modulo and it makes the loop readable.
2. Initialise the counter with a name that says what it counts: `descents`, not `count`.
3. Write `for i in range(n):` and say "including the wrap-around" as you type the `n`.
4. Write the comparison as `nums[i] > nums[(i + 1) % n]` and say "strictly greater, because
   equal neighbours are legal in a non-decreasing array".
5. `return descents <= 1`.

Order-of-operations traps that actually bite here:

> **Loop to `n`, not `n - 1`.** The wrap pair `(nums[n-1], nums[0])` is what distinguishes
> `[2, 3, 1, 5]` (false) from `[3, 4, 5, 1, 2]` (true) — both have exactly one *internal*
> descent. If you write `range(n - 1)` you must add a separate `if nums[-1] > nums[0]` check
> afterwards, and forgetting it is the most common wrong answer on this problem. Folding it in
> with `% n` means there is nothing to forget.

> **`>` and not `>=`.** With `>=`, the all-equal array `[7, 7, 7]` counts three descents and you
> return `False` for an array that is literally sorted. The original array is non-decreasing;
> ties are not violations.

> **`<= 1`, not `== 1` and not `== 0`.** `== 1` rejects the all-equal array (`d = 0`); `== 0`
> rejects every genuinely rotated array. Both halves of `<= 1` correspond to a real input class,
> so state both out loud: zero descents means all elements equal, one descent means there is
> exactly one place to cut.

> **Do not sort, and do not search for a pivot.** Sorting throws away the positional information
> the question is about, and pivot-finding is where duplicates ambush you (section 18). If you
> catch yourself writing `min(nums)` or `nums.index(...)`, stop.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [3, 4, 5, 1, 2]
Expected: True
The official happy path: exactly one internal descent, no wrap descent. Catches a reversed
comparison and an off-by-one that skips the last index.
```

```text
nums = [2, 3, 1, 5]
Expected: False
One internal descent (3 > 1) AND a wrap descent (5 > 2). This is the test that fails if you
loop over range(n - 1) and forget to compare the last element back to the first.
```

```text
nums = [7, 7, 7, 7]
Expected: True
All equal, zero descents. Catches using >= instead of >, and catches returning
`descents == 1` instead of `descents <= 1`.
```

```text
nums = [1, 1, 2, 1]      and      nums = [1, 2, 1, 1]
Expected: True for both
Duplicates straddling the rotation point. Any solution that pivots on an occurrence of the
minimum gets exactly one of these wrong: the first-occurrence version fails the first array,
the last-occurrence version fails the second.
```

```text
nums = [1, 2, 3]     and     nums = [100]
Expected: True for both
Already sorted (rotation by zero, so the wrap is the only descent) and the minimum input size
(the loop's single iteration compares the element with itself). Catches requiring d == 0 and
catches a loop that never runs.
```

```text
nums = [3, 2, 1]
Expected: False
Reverse sorted. Catches any "it's sorted in some direction, so yes" reasoning; there are two
descents here and only one cut available.
```

---

# 18. Common Interview Mistakes

- **Pivoting on the minimum.** "Find the smallest element, rotate so it's first, check sorted."
  With duplicates the minimum's position is not unique and the choice matters. Using the first
  occurrence fails `[1, 1, 2, 1]` (it rotates to `[1, 1, 2, 1]`, unsorted, answering `False`
  where the truth is `True`); using the last occurrence fails `[1, 2, 1, 1]` symmetrically. Both
  failures are verified in the verification script. There is no "pick the right occurrence" rule
  that is simpler than just counting descents.
- **Counting only internal descents and forgetting the wrap.** Returns `True` for
  `[2, 3, 1, 5]`. If you insist on `range(n - 1)`, you must add "and `nums[-1] <= nums[0]` when
  a descent was found" — and get the condition exactly right, including the case where there
  were zero internal descents. The modulo version has none of that.
- **Using `>=` in the comparison.** Rejects `[7, 7, 7]`, `[1, 1, 2]` and every duplicate-bearing
  input. The original array is non-decreasing.
- **Returning `descents == 1`.** Passes all the "interesting" tests and fails the all-equal
  array, which is exactly the kind of bug that survives casual testing.
- **Binary searching for the rotation point** in the style of *Find Minimum in Rotated Sorted
  Array II*. Two problems: duplicates push it to `O(n)` worst case, so it buys nothing; and it
  assumes the input already *is* a rotated sorted array, which is the proposition under test. An
  algorithm that assumes its own conclusion will confidently return `True` for `[2, 1, 3, 4]`.
- **`return sorted(nums) == nums`.** Answers a different question — it only accepts rotation by
  zero and rejects `[3, 4, 5, 1, 2]`.
- **Claiming the brute force is too slow.** At `n <= 100` it is not. Justify the linear solution
  by the repeated comparisons it eliminates and by the special cases it avoids, not by an
  invented time limit.

---

# 19. Pattern Recognition

## Main Pattern

**Circular adjacent-pair scan with a violation budget:** express the property as "every adjacent
pair satisfies `P`", allow a bounded number of exceptions, and count violations in one pass —
using `% n` so the wrap-around pair needs no special handling.

## What clues should make me think of it?

- The word **rotated**, or any framing where the array is really a **ring**. The moment
  positions wrap, `(i + 1) % n` should be in your hands.
- The property being tested is **local**: it is defined entirely by neighbouring pairs, so no
  global structure needs building.
- The answer tolerates **at most one exception**. "At most one" almost always means "count the
  violations and compare to a constant" rather than "find the violation and handle it", because
  finding it invites tie-breaking bugs — which here is exactly what duplicates exploit.
- Small `n` with a value range no larger than `n`, hinting that duplicates are the intended
  difficulty rather than performance.

## When should I NOT use this pattern?

- When you need the **rotation amount** or need to **search inside** the rotated array. Then you
  genuinely have to locate the pivot, and you are in *Search in Rotated Sorted Array* (LC 33) /
  *Find Minimum in Rotated Sorted Array* (LC 153, and LC 154 with duplicates) territory, where
  binary search is legitimate because the input is *promised* to be a rotated sorted array.
- When the property is **not local** — for example "is this array a permutation of that one" —
  since adjacent pairs then tell you nothing.
- When the exception budget is not a small constant. Counting still works, but the interesting
  part of the problem moves elsewhere.

## Related pattern

**"At most one violation" scans in general.** *Non-decreasing Array* (LC 665) asks whether one
element can be *changed* to make the array sorted, and looks superficially identical — count the
descents, allow one. But it is genuinely harder, because after finding the descent at `i` you
must decide whether to lower `nums[i]` or raise `nums[i+1]`, which depends on `nums[i-1]`.
Comparing the two problems is a good way to see why *this* one is Easy: rotation lets you delete
a pair from consideration, whereas modification forces you to repair it.

---

# 20. Interview Follow-Ups

**"Also return the rotation amount."**
If `d = 0`, return `0` (the array is all-equal, so every rotation works and `0` is the natural
answer). If `d = 1` with the descent at index `i`, the sorted original starts at index
`s = (i + 1) % n`, so `nums` is that sorted array rotated by `x = (n - s) % n`. Same single pass,
just remember `i` instead of only counting.

**"What if the original array had to be *strictly* increasing?"**
Then duplicates are forbidden anywhere, so the condition tightens: count circular positions with
`nums[i] >= nums[(i+1) % n]` and require the count to be **exactly 1**. `[3, 3]` then correctly
fails (two non-ascents), while `[2, 3, 1]` passes. Note the count becomes `== 1` rather than
`<= 1`, because with strict increase there is always exactly one wrap-around break, even for
`n = 1`.

**"Given two arrays `A` and `B`, is `B` a rotation of `A`?"**
The descent trick does not generalise — it relies on `A` being sorted. The general tool is the
doubling trick: `B` is a rotation of `A` iff `len(A) == len(B)` and `B` appears as a contiguous
block of `A + A`. Naively that is `O(n²)`; with KMP or Z-function it is `O(n)`. This is the
approach in section 21, applied there with `A = sorted(nums)`.

**"Now search for a value in this array."**
That is LC 33 (distinct) or LC 81 (with duplicates). With duplicates, binary search cannot always
decide which half is sorted — `[1, 1, 1, 0, 1]` is the standard trap — so you shrink the
ambiguous ends one step at a time and the worst case degrades to `O(n)`.

**"What if the array arrives as a stream and you only get one pass with `O(1)` memory?"**
The solution already is that: keep the running `descents` count and the first element (needed for
the final wrap comparison). You can even answer `False` early the moment the count reaches 2.

---

# 21. Alternative Optimal Approach

**Sort a copy, then check whether `nums` is a window of the doubled sorted array.**

This is the general "is B a rotation of A" tool, specialised here by taking `A = sorted(nums)`.
It is worth carrying because it answers the follow-up above, which the descent count cannot.

```python
from typing import List


class Solution:
    def check(self, nums: List[int]) -> bool:
        n = len(nums)
        target = sorted(nums)
        doubled = target + target

        for start in range(n):
            if doubled[start:start + n] == nums:
                return True
        return False
```

- Time: **O(n²)** as written — `n` candidate start positions, each doing an `O(n)` slice and
  comparison — plus `O(n log n)` for the sort. Replacing the loop with KMP or the Z-function on
  `nums` inside `doubled` brings the matching down to `O(n)`, at which point the sort dominates
  and the whole thing is `O(n log n)`.
- Space: **O(n)** for the sorted copy and the doubled array.

So it is strictly worse than counting descents on every axis: slower, more memory, more code.
Its value is conceptual — it makes explicit that "rotation of X" means "substring of X doubled",
which is the right mental model whenever the sorted target is *not* something you can
characterise locally. Know it, mention it, do not lead with it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Circular adjacent-pair scan — count descents with a violation budget of 1
**Brute Force:** Build all `n` rotations, check each for non-decreasing order
**Brute Time:** O(n²) time, O(n) space — and it passes at `n <= 100`, so justify the rewrite by
the repeated work, not by a TLE
**Bottleneck:** All `n` rotations re-test the same `n` circular neighbour pairs; each fact is
recomputed `n - 1` times
**Key Insight:** A rotation does not reorder anything — it only chooses which circular pair to
cut. Rotation `s` sees every circular pair except the one at `s-1`, so it can hide at most one
descent.
**Optimal Algorithm:** One pass counting `nums[i] > nums[(i+1) % n]` for `i` in `range(n)`;
return `count <= 1`
**Optimal Time:** Θ(n) — exactly `n` comparisons, no early exit
**Optimal Space:** O(1)
**Invariant:** After index `i`, `descents` is the number of circular descents at positions
`0 … i`
**Main Edge Case:** `[2, 3, 1, 5]` → `False`. One internal descent *and* a wrap descent, so
forgetting the wrap flips the answer
**Main Coding Trap:** Loop to `n` (not `n-1`) so the wrap pair is counted, and compare with
strict `>` so `[7, 7, 7]` still returns `True`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by the LeetCode slug `check-if-array-is-sorted-and-rotated`,
and by the normalised filename `108_check_if_array_is_sorted_and_rotated` found nothing to
compare against.

If an implementation turns up later, four checks settle whether it is correct: (a) does the loop
cover the wrap-around pair `(nums[n-1], nums[0])`, ideally via `% n` rather than a bolted-on
extra `if`; (b) is the comparison strict `>` rather than `>=`, so all-equal arrays pass;
(c) does it return `count <= 1` rather than `count == 1`; and (d) does it avoid locating a pivot
via `min(nums)` or a binary search — run it on `[1, 1, 2, 1]` and `[1, 2, 1, 1]`, which are the
two arrays that expose pivot-based reasoning.

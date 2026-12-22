# Maximum Product of Three Numbers

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/maximum-product-of-three-numbers
**Topics:** Array, Math, Sorting
**Main Pattern:** Order statistics — track a fixed number of running extremes in one pass
**CSV Position:** 33
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums`, choose three elements at **three distinct positions** and
return the largest product you can make.

Details that decide the algorithm:

- "Three numbers" means three *positions*, not three distinct *values*. `[5, 5, 5]` is a
  legal input and the answer is `125`.
- We return the **product**, not the elements or their indices. That means we never need to
  preserve original positions, so sorting is allowed if we want it.
- Constraints: `3 <= nums.length <= 10^4` and `-1000 <= nums[i] <= 1000`.
- `n >= 3` is guaranteed, so an answer always exists and there is no "not enough elements"
  case to handle.
- **Values can be negative and can be zero.** This is the entire problem.

What makes it hard is exactly one thing: with a *sum*, the answer would trivially be the
three largest values. With a *product*, multiplying by a negative flips the ordering, so two
large-magnitude negatives multiply into a large positive. `[-100, -98, -1, 2, 3, 4]` has
three largest values `2, 3, 4` giving `24`, but `(-100) · (-98) · 4 = 39200` is far better.
Any solution that does not consider that case is wrong, and it is wrong on a large fraction
of the test set.

Two constraints that quietly remove work: because `|nums[i]| <= 1000`, the answer lies in
`[-10^9, 10^9]`, which fits comfortably in a signed 32-bit integer — so there is no overflow
question to worry about in any language, and certainly not in Python where integers are
arbitrary precision anyway.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate: pick three elements by index, maximise the product, return the number.
2. Immediately raise negatives, with a concrete example. This is the one observation the
   problem is testing, so surface it before you write any code.
3. Confirm `n >= 3` so there is no degenerate case.
4. Name the brute force and its cost, then say what you want to replace it with.

Something you could actually say:

> "So I pick three elements at distinct indices and maximise their product. The obvious
> answer is 'the three biggest numbers', and that's right when everything's positive — but
> negatives break it. Take `[-100, -98, -1, 2, 3, 4]`: the three biggest give 24, but the two
> most negative times the biggest positive gives 39200, because two negatives make a
> positive. So there are really only two shapes the answer can have: the three largest, or
> the two smallest paired with the largest.
>
> Brute force is all C(n,3) triples, which is about 1.7×10¹¹ at n = 10⁴, so that's out. I'll
> write it anyway as a reference to test against, then notice that the inner loop is really
> just asking for the max or min of what's left — which means I only ever need five numbers
> from the array: the three largest and the two smallest. I can get those in a single pass
> in O(n) time and O(1) space, no sort needed."

---

# 3. Clarifying Questions

- Can the same index be used twice? (Standard answer: no — three distinct positions.)
- Duplicated values are fine, right? `[5, 5, 5]` should give 125, not "there are only
  distinct values to choose from"?
- Do you want the product itself, or the three numbers / their indices? (Only the product
  here, which is what makes sorting legal.)
- Am I allowed to modify `nums` in place? (Matters only for the sort-based variant.)
- Are the value bounds really ±1000, or should I write it to be overflow-safe for 64-bit
  inputs? (Worth asking in a C++/Java interview; irrelevant in Python.)

**Which constraints actually decide the algorithm:** `n <= 10^4` rules the brute force out
by a wide margin — C(10⁴, 3) ≈ 1.7×10¹¹ triples is hours, not seconds. It permits anything
from O(n log n) upward, so a sort is perfectly acceptable and is the answer most candidates
give. The reason to go further is that the objective only depends on **five order
statistics**, and computing five order statistics does not require ordering all 10⁴ elements.
The value bound `|nums[i]| <= 1000` is what tells you the answer fits in 32 bits and that no
big-integer or overflow handling is needed.

---

# 4. What Should I Notice?

### "Three numbers" — a fixed, tiny `k`

The number of factors is a constant, not a function of `n`. That is a strong hint that the
answer depends only on a constant number of *extreme* elements. When an objective is built
from `max`/`min`-like quantities over a fixed-size selection, you almost never need the whole
sorted order — you need the top few and the bottom few.

### "Product", not "sum"

For a sum, greedy is unconditionally correct: the three largest win, because adding a larger
number always increases the total. For a product this fails, because multiplying by a
negative **reverses** the comparison: if `c < 0` then `a > b` implies `a·c < b·c`. Any time
you see "product" together with "may be negative", expect the answer to involve both ends of
the sorted order.

### Values can be negative

A product of three numbers is positive when it has zero or two negative factors. Two
negatives is the case people forget. And "two negatives" wants the two **most** negative
values — the ones with the biggest magnitude — which sit at the *bottom* of the sorted array.
So the candidate set is `{three largest}` and `{two smallest + one largest}`.

### Values can be zero

Zero is neither an opportunity nor a trap on its own — any triple containing it has product
`0` — but it is what makes `[-1, 0, 1]` answer `0` rather than `-1`, and it is why the
reasoning below must be phrased in terms of "non-negative" rather than "positive".

### `|nums[i]| <= 1000`, `n <= 10^4`

Small magnitudes mean `|answer| <= 10^9 < 2^31`. Nothing overflows. And `n = 10^4` is small
enough that the difference between O(n) and O(n log n) is invisible on the judge — so
proposing the single pass is a reasoning point, not a performance point, and you should say
so rather than pretending sorting would TLE.

---

# 5. Brute-Force Approach

## Intuition

The answer is one specific triple of positions. There are `C(n, 3)` of them. Enumerate every
one, multiply, keep the best. No cleverness, no assumptions about signs — which is precisely
why it is the right thing to write first: it is obviously correct, so it can serve as the
reference the optimised version is checked against.

## Algorithm

1. Seed `best` with the product of the first three elements — legal because `n >= 3` is
   guaranteed, and it avoids needing a `-infinity` sentinel that would make the return type
   a float.
2. For every `i < j < k`, compute `nums[i] * nums[j] * nums[k]`.
3. Keep the maximum.
4. Return it.

Starting `j` at `i + 1` and `k` at `j + 1` is what enforces "three distinct positions" and
also stops us from evaluating each unordered triple six times.

## Python Code

```python
from typing import List


class Solution:
    def maximumProduct(self, nums: List[int]) -> int:
        n = len(nums)
        best = nums[0] * nums[1] * nums[2]

        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    product = nums[i] * nums[j] * nums[k]
                    if product > best:
                        best = product

        return best
```

## Time Complexity

The three nested loops enumerate exactly the ordered index triples `i < j < k`, of which
there are `C(n, 3) = n(n-1)(n-2)/6`, i.e. growth like `n³/6`. Each triple costs two
multiplications and a comparison, all O(1). So **O(n³)**.

Concretely: at `n = 10^4` that is about `1.7 × 10^11` iterations. Even at an optimistic
10⁷ Python loop iterations per second, that is roughly **five hours**.

## Space Complexity

**O(1)** auxiliary — three loop counters and two integers. Nothing scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is specific and easy to name: **for every fixed pair `(i, j)`, the innermost
loop scans the whole remaining suffix looking for the third factor that maximises
`(nums[i] * nums[j]) * nums[k]`.** But `nums[i] * nums[j]` is a constant during that scan, so
the best `k` is completely determined by its sign: if the pair product is positive we want
the **largest** remaining element; if it is negative we want the **smallest**. The inner loop
is therefore re-deriving `max` or `min` of a suffix, over and over, roughly `n²/2` times, and
those maxima and minima come from the same handful of extreme elements every single time.

Worse, the two outer loops are wasteful in the same way one level up: nearly every pair
`(i, j)` is hopeless. Only pairs drawn from the extremes of the array can possibly appear in
the answer.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, at two levels.

1. **Inside the `k` loop:** a `max`/`min` of a suffix, recomputed for each of ~`n²/2` pairs.
   The result only ever comes from a couple of extreme elements of the array.
2. **Across the `i, j` loops:** the vast majority of pairs cannot be part of any optimal
   triple. If `nums[i]` is neither among the largest few nor among the smallest few, swapping
   it for a more extreme element in the same "role" never makes the product worse in the case
   where that role matters.

## What information do I wish I had?

> "I wish I could name, in O(1), the small set of elements that could possibly appear in the
> answer — so that instead of `C(n, 3)` triples I only have to check a couple of them."

## The key observation: only two candidate triples exist

Imagine the array sorted ascending as `a[0] <= a[1] <= ... <= a[n-1]`. Claim:

> **The answer is `max( a[n-1]·a[n-2]·a[n-3] , a[0]·a[1]·a[n-1] )`.**

Both expressions are genuine products of three elements at distinct positions (`n >= 3`
guarantees indices `0`, `1` and `n-3, n-2, n-1` exist, and `0, 1 < n-1`), so neither can
*overshoot* the true maximum. The work is showing one of them always *reaches* it. Split by
the sign of the best product `p*`:

- **`p* > 0`.** A positive product of three numbers has either three positive factors or
  exactly one positive and two negative factors.
  - *Three positives.* To maximise, take the three largest positive values. A positive value
    is larger than any non-positive value, so the three largest positives are the three
    largest values overall — that is `a[n-1]·a[n-2]·a[n-3]`.
  - *Two negatives, one positive.* The product is `(neg · neg) · pos`, and the two parts can
    be maximised independently because both are positive. The largest product of two
    negatives is achieved by the two with the largest magnitudes — the two most negative —
    which after sorting are `a[0]` and `a[1]`. The largest positive is `a[n-1]`. That is
    `a[0]·a[1]·a[n-1]`.
- **`p* = 0`.** Then no triple is positive and some triple contains a zero. If two negatives
  and one strictly positive value existed, their product would be positive, contradiction —
  so either `a[n-1] = 0` (every value is `<= 0`, and then `a[n-1]·a[n-2]·a[n-3] = 0` because
  its first factor is `0`), or there are fewer than two negatives (then the three largest
  values are all `>= 0`, so their product is `>= 0`, and since nothing beats `0` it equals
  `0`). Either way candidate 1 attains `0`.
- **`p* < 0`.** Every triple is negative, so there is no zero, and there cannot simultaneously
  be two negatives and one positive, nor three non-negatives. That leaves only two
  possibilities: every value is negative, or `n = 3`. If all values are negative, the
  least-negative product is the one using the three smallest magnitudes — the three values
  closest to zero — which are `a[n-1], a[n-2], a[n-3]`. If `n = 3` there is exactly one
  triple and candidate 1 *is* that triple.

In every case one of the two candidates achieves `p*`. ∎

The case analysis above is already complete, but it is worth seeing explicitly why the two
other combinations people reach for are never needed:

- `a[0]·a[1]·a[2]` (three from the bottom) is dominated by candidate 2. If `a[0]·a[1] >= 0`,
  then replacing `a[2]` with the larger `a[n-1]` cannot decrease the product — that *is*
  candidate 2. If `a[0]·a[1] < 0` the product is non-positive, and case 3 above shows
  candidate 1 already reaches the optimum whenever the optimum is non-positive.
- `a[0]·a[n-1]·a[n-2]` (one from the bottom, two from the top) is dominated by candidate 2
  whenever it is positive. It is positive only when exactly two of its factors are negative,
  which given `a[0] <= a[n-2] <= a[n-1]` means `a[0] < 0`, `a[n-2] < 0` and `a[n-1] >= 0`.
  Then `a[0]·a[n-1] <= 0`, and since `a[1] <= a[n-2] < 0` (using `1 <= n-2` for `n >= 3`),
  multiplying that non-positive quantity by the more-negative `a[1]` gives a result at least
  as large: `a[0]·a[1]·a[n-1] >= a[0]·a[n-2]·a[n-1]`. When it is not positive, case 2 or 3
  applies and candidate 1 suffices.

## What data structure or technique provides that?

Two options, and they differ in how much extra work they do for the same answer:

- **Sort.** Gives us `a[0], a[1], a[n-3], a[n-2], a[n-1]` directly. O(n log n) time. Simple,
  two lines, and completely acceptable in an interview.
- **A single pass with five running variables.** We do not actually need the array ordered —
  we need exactly five order statistics: the **three largest** and the **two smallest**. Each
  can be maintained incrementally, the way you would find a single maximum, just with a
  three-deep and a two-deep ladder instead of one slot. O(n) time, O(1) space, no mutation of
  the input.

The second is the honest answer to "can you do better than sorting", and it is short enough
to write correctly under pressure. The important thing to say out loud is *why* it works:
sorting computes a total order over 10⁴ elements when the objective reads only five of them.

## What complexity does that remove?

It removes both nested loops. `C(n, 3)` triples collapse to two candidate products, and the
`max`/`min`-of-suffix recomputation collapses to five running variables updated once per
element. **O(n³) → O(n)** time with **O(1)** space; against the sorting variant it is
**O(n log n) → O(n)** and it also stops us from mutating the caller's array.

---

# 7. Optimal Approach

## Core Idea

Make one pass. Maintain five numbers:

- `largest >= second_largest >= third_largest` — the three biggest values seen so far,
  **counting duplicates as separate elements**;
- `smallest <= second_smallest` — the two smallest values seen so far, again with
  multiplicity.

At the end, return `max(largest·second_largest·third_largest, smallest·second_smallest·largest)`.

## Why This Works

Those five variables are precisely `a[n-1], a[n-2], a[n-3], a[0], a[1]` of the sorted array,
and section 6 proved the answer is the larger of the two products built from them. We never
need the elements in between, so we never compute them.

"With multiplicity" is the load-bearing phrase. For `[5, 5, 1]` the three largest values are
`5, 5, 1` — not "the distinct values 5 and 1". If the update logic collapses duplicates, the
answer for that input becomes wrong. The strict `>` comparison on every rung is what keeps
duplicates: a value equal to `largest` fails `value > largest` and falls through to the next
rung, where it lands as `second_largest`.

## Invariant

**After processing the first `i` elements, `(largest, second_largest, third_largest)` are the
three greatest values of the multiset `nums[0..i-1]` in non-increasing order, and
`(smallest, second_smallest)` are its two least values in non-decreasing order — where
"multiset" means duplicates count as many times as they occur. Slots not yet filled hold
`-inf` (max side) or `+inf` (min side).**

The maintenance step is an insertion into a sorted three-element (or two-element) list,
dropping whichever element falls off the end. Because `n >= 3`, every one of the five
sentinels is overwritten by a real value before the return, so the returned product is a
genuine `int` and not a float.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `largest = second_largest = third_largest = float("-inf")`.
2. Initialise `smallest = second_smallest = float("inf")`.
3. For each `value` in `nums`:
   1. **Max ladder** (exactly one branch fires — this must be an `if / elif / elif` chain,
      not three separate `if`s):
      - if `value > largest`: shift everything down one slot —
        `largest, second_largest, third_largest = value, largest, second_largest`;
      - elif `value > second_largest`: `second_largest, third_largest = value, second_largest`;
      - elif `value > third_largest`: `third_largest = value`.
   2. **Min ladder**, run on the *same* `value`, independently of what the max ladder did:
      - if `value < smallest`: `smallest, second_smallest = value, smallest`;
      - elif `value < second_smallest`: `second_smallest = value`.
4. Return `max(largest * second_largest * third_largest, smallest * second_smallest * largest)`.

Step 3.2 must not sit in an `else` of step 3.1. The very first element is simultaneously the
largest and the smallest seen so far, and both ladders have to record it.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maximumProduct(self, nums: List[int]) -> int:
        largest = second_largest = third_largest = float("-inf")
        smallest = second_smallest = float("inf")

        for value in nums:
            # Strict > on each rung: an equal value falls through to the next
            # rung, so duplicates fill the three slots instead of collapsing.
            if value > largest:
                largest, second_largest, third_largest = value, largest, second_largest
            elif value > second_largest:
                second_largest, third_largest = value, second_largest
            elif value > third_largest:
                third_largest = value

            if value < smallest:
                smallest, second_smallest = value, smallest
            elif value < second_smallest:
                second_smallest = value

        return max(
            largest * second_largest * third_largest,
            smallest * second_smallest * largest,
        )
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** One pass over `nums`. Per element the max ladder does at most three comparisons and
the min ladder at most two, so at most five comparisons and one tuple assignment — a constant
that does not grow with `n`. Total work is therefore bounded by `5n` comparisons plus `n`
iterations of loop overhead. No element is revisited, there is no sort, and the two final
products are two multiplications each.

Contrast with the sorting variant, which is O(n log n) *dominated entirely by the sort* — the
five array reads afterwards are O(1). The single pass is asymptotically better, though at
`n = 10^4` both finish in well under a millisecond, so the argument for it is "it computes
only what the answer depends on", not "the sort is too slow".

## Space Complexity

**O(1)** auxiliary — five scalars, regardless of `n`. There is no recursion and no copy of the
input. The sorting variant is O(n) if you must not mutate the caller's array (you sort a copy)
or O(log n) stack for an in-place sort — another reason to prefer the pass when the interviewer
says "don't modify the input".

---

# 11. Why Is This Optimal?

Yes, in both time and space, with a real argument for each.

**Time — Ω(n).** Any correct algorithm must read every element. If it never looked at
`nums[k]`, an adversary could set `nums[k]` to `1000` or to `-1000` after the fact; with
`|other values| <= 1000` there are always inputs where that single element changes the answer
(take `nums = [1, 1, 1, ..., 1, x]`: `x = 1000` gives 1000, `x = 1` gives 1). So `n` reads are
necessary and this algorithm performs exactly `n`.

**Space — O(1) is trivially optimal**; you cannot use less than a constant.

So the single pass is optimal on both axes, and strictly better than sorting on both. The
tradeoff is not performance but code risk: the five-variable ladder has more places to make an
off-by-one-rung mistake than `nums.sort()` does, which is exactly why section 21 keeps the
sorting version as the thing to fall back on if you are fumbling the ladder in a live
interview.

---

# 12. Correctness Reasoning

**The two candidates are always legal.** The five variables equal `a[n-1], a[n-2], a[n-3]` and
`a[0], a[1]` of the sorted array (section 7's invariant at `i = n`). Since `n >= 3`, the index
sets `{n-3, n-2, n-1}` and `{0, 1, n-1}` each contain three *distinct* indices — for the
second, `0 != 1` and `n-1 >= 2`. So each candidate really is a product of three elements at
three different positions, even when their values coincide. Concretely, `[5, 5, 5]` yields
`125` from three separate copies, which is exactly what the problem asks for.

**Candidate 1 is the best triple with an even number of large values at the top, candidate 2
the best with two negatives** — proven in full in section 6 by cases on the sign of the
optimum. No third candidate is needed.

**The ladders maintain the invariant.** Consider the max ladder on a new `value`. The four
branches are exhaustive and mutually exclusive, and they implement "insert `value` into the
sorted triple, then drop the smallest of the four":
- `value > largest`: the new triple is `(value, largest, second_largest)`; `third_largest` is
  dropped, correctly, since it was the smallest of the four.
- `second_largest < value <= largest`: `value` is second, `second_largest` becomes third.
- `third_largest < value <= second_largest`: `value` becomes third.
- `value <= third_largest`: `value` is the smallest of the four and is dropped.
Each case yields the three greatest of the old three plus `value`, which is the three greatest
of `nums[0..i]` by the induction hypothesis. The min ladder is the same argument mirrored.

**Duplicates are handled by the strictness of `>`.** With `value == largest`, branch 1 fails
and branch 2 fires (or branch 3 if `second_largest` is also equal), so the equal value takes a
*separate slot* rather than overwriting the one it matches. That is what makes `[5, 5, 1]`
return `25` and `[1, 1, 1]` return `1`. Replacing any `>` with `>=` on rung 2 or 3 while
leaving rung 1 strict would still be correct here, but mixing the two inconsistently across
rungs is where the classic duplicate bug comes from — keep all three strict.

**The sentinels never reach the answer.** Both ladders fill their slots within the first three
(resp. two) iterations, and `n >= 3` is guaranteed, so all five variables hold real array
values at the return. The verification script asserts `isinstance(result, int)` on every test
case precisely to catch a surviving `float("-inf")`.

**It terminates.** A single bounded `for` loop with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Two large negatives beat the top three | `[-100, -98, -1, 2, 3, 4]` | Returning only `largest·second·third` = 24 | Candidate 2 gives `(-100)(-98)(4) = 39200` and wins the `max` |
| All values negative | `[-4, -3, -2, -1]` | Assuming "two negatives is always better" → `(-4)(-3)(-1) = -12` | Candidate 1 = the three *largest* = `(-3)(-2)(-1) = -6`, correctly the least-negative |
| Exactly `n = 3` | `[1, 2, 3]` | Off-by-one in an index-based version (`nums[-3]` vs `nums[0]`) | Both candidates evaluate to the same single triple |
| Duplicate maximum | `[5, 5, 1]` | Collapsing equal values so `second_largest` stays `-inf` | Strict `>` sends the second `5` down to the `second_largest` rung → 25 |
| All values equal | `[1, 1, 1]`, `[2, 2, 2, 2]` | Same collapse, one rung deeper | The third equal value falls to `third_largest` → 1 and 8 |
| Zeros present | `[-1, 0, 1]`, `[-5, -4, 0]` | Special-casing "positive" instead of "non-negative" | No sign branching at all — both candidates are computed and compared |
| Two negatives that are *not* worth using | `[-3, -1, 2, 3, 4]` | Hard-coding the two-negatives rule | `max(24, 12) = 24`; the `max` decides, not a heuristic |
| Constraint extremes | `[-1000, -1000, 1000]` | 32-bit overflow in C++/Java (`10^9` is fine, but `k`-factor variants are not) | Python integers are unbounded; `10^9` fits in `int32` anyway — say this out loud |

---

# 14. Dry Run the Optimal Solution

`nums = [-100, -98, -1, 2, 3, 4]`

| value | branch taken (max ladder) | largest | 2nd largest | 3rd largest | branch (min ladder) | smallest | 2nd smallest |
| ----: | ------------------------- | ------: | ----------: | ----------: | ------------------- | -------: | -----------: |
| — | initial | −inf | −inf | −inf | initial | +inf | +inf |
| −100 | `> largest` → shift | −100 | −inf | −inf | `< smallest` → shift | −100 | +inf |
| −98 | `> largest` → shift | −98 | −100 | −inf | `< second_smallest` | −100 | −98 |
| −1 | `> second_largest` | −1 | −98 | −100 | none | −100 | −98 |
| 2 | `> largest` → shift | 2 | −1 | −98 | none | −100 | −98 |
| 3 | `> largest` → shift | 3 | 2 | −1 | none | −100 | −98 |
| 4 | `> largest` → shift | 4 | 3 | 2 | none | −100 | −98 |

Final products:

- three largest: `4 · 3 · 2 = 24`
- two smallest × largest: `(−100) · (−98) · 4 = 39200`

`max(24, 39200)` → **`39200`**.

Notice rows 3–6: the min ladder does nothing at all for the last four elements, and the max
ladder's `third_largest` slot passes through `-98` and `-1` before settling. Both ladders must
still be offered every element — an `else` between them would have skipped the `-100` row's
min update.

---

# 15. How I Would Explain This While Coding

> "The brute force is all C(n,3) triples — O(n³), about 1.7×10¹¹ at the constraint limit, so
> it's only useful as a correctness reference. Looking at the inner loop, once I fix two
> elements the best third one is just the max of the rest if their product is positive, or the
> min of the rest if it's negative. So the answer never involves anything except elements at
> the extremes.
>
> Concretely, if I sort, the answer is either the top three, or the bottom two times the top
> one — the second case being two negatives multiplying to a big positive. I don't need any
> other combination: one-from-the-bottom-two-from-the-top and three-from-the-bottom are both
> dominated.
>
> But I don't actually need to sort, because I only read five positions out of the sorted
> array. I'll track the three largest and the two smallest in one pass. The one thing to be
> careful about is duplicates: for `[5,5,1]` the three largest are 5, 5, 1, so my comparisons
> have to be strict — an equal value has to fall through to the next slot rather than being
> swallowed. And the min ladder runs on every element too, not in an `else`, because the first
> element is both the max and the min so far.
>
> At the end I take the max of the two candidate products. That's O(n) time, O(1) space, and it
> doesn't mutate the input."

---

# 16. How I Should Code It in an Interview

1. Declare all five variables on two lines and say what each holds. Chained assignment
   (`largest = second_largest = third_largest = float("-inf")`) is safe here because the value
   is an immutable float — do not use that idiom for lists.
2. `for value in nums:` — you never need the index, so do not write `range(len(nums))`.
3. Write the max ladder as a single `if / elif / elif` chain. Then say why:

   > **`elif`, not three `if`s.** With three separate `if`s, a new maximum satisfies all three
   > conditions and ends up written into all three slots — `[3, 1, 2]` would leave
   > `largest = second_largest = third_largest = 3`. The chain guarantees each element is
   > inserted into exactly one slot.

4. Use the **tuple-assignment shift** for the shifting branches:
   `largest, second_largest, third_largest = value, largest, second_largest`. The right-hand
   side is fully evaluated before any assignment, so you cannot clobber `largest` before
   reading it. If you write the three assignments sequentially in the wrong order you will
   silently propagate the new value down the ladder.
5. Write the min ladder as a **separate** `if / elif` on the same `value`, at the same
   indentation level as the max ladder — not nested inside its `else`.

   > **Both ladders must see every element.** On the first iteration the element is
   > simultaneously the largest and the smallest so far. Nesting the min ladder in an `else`
   > breaks `[-100, -98, ...]` immediately, because `-100` would only ever be recorded as a
   > maximum.

6. Return the `max` of the two products. Double-check the second one ends in **`largest`**, not
   `third_largest` — pairing the two smallest with the *third* largest is the single most
   common typo in this problem and it survives most simple test cases.
7. Say out loud that `n >= 3` guarantees every sentinel is overwritten, so no `-inf` can leak
   into the result.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3, 4]
Expected: 24
The all-positive happy path. Catches a ladder that never fills third_largest,
and catches returning the wrong pair of candidates.
```

```text
nums = [-100, -98, -1, 2, 3, 4]
Expected: 39200
The two-negatives case — the entire point of the problem. Catches any solution that
returns only the product of the three largest values.
```

```text
nums = [-4, -3, -2, -1]
Expected: -6
All negative. Catches the opposite over-correction: blindly preferring two negatives
gives (-4)(-3)(-1) = -12, but the right answer uses the three LARGEST values.
```

```text
nums = [5, 5, 1]
Expected: 25
Duplicate maximum at the minimum array length. Catches >= / > confusion in the ladder
that collapses equal values into one slot, and catches n = 3 index errors.
```

```text
nums = [-1, 0, 1]
Expected: 0
Zero decides the answer. Catches sign-based branching ("if there are two negatives, use
them") which would return -1 here, and catches a -inf sentinel leaking through.
```

```text
nums = [-3, -1, 2, 3, 4]
Expected: 24
Two negatives exist but are NOT worth using: (-3)(-1)(4) = 12 < 24. Catches a solution
that special-cases "negatives present" instead of taking max() of both candidates.
```

---

# 18. Common Interview Mistakes

- **Returning the product of the three largest values.** Correct for non-negative input,
  wrong the moment two large negatives exist. This is the mistake the problem exists to catch.
- **Over-correcting: always using the two smallest.** `[-4, -3, -2, -1]` returns `-12` instead
  of `-6`. Compute both candidates and let `max` choose; do not branch on signs.
- **Sorting and then reading `nums[-3]` for the second candidate** — i.e. writing
  `nums[0] * nums[1] * nums[-3]`. Passes plenty of tests, fails whenever the top value is the
  one that matters.
- **Three separate `if`s instead of an `if/elif/elif` chain**, which writes a new maximum into
  all three slots at once.
- **Assigning the ladder shift line by line in the wrong order**
  (`third = second; second = largest; largest = value` is fine; the reverse order is not).
  Use tuple assignment and the question disappears.
- **Nesting the min ladder inside the max ladder's `else`.** The first element belongs in both.
- **Using `>=` on some rungs and `>` on others**, which either drops or duplicates equal
  values. `[5, 5, 1]` and `[1, 1, 1]` are the tests that expose it.
- **Claiming "O(n) beats the sort so it must be used"** at `n = 10^4`. Both are instant. The
  reason to prefer the pass is that it reads only what the answer depends on and leaves the
  input untouched — say that, rather than inventing a performance problem.
- **Worrying about overflow in Python.** There is none; and even in 32-bit languages
  `1000³ = 10^9 < 2^31 − 1`. Mention it and move on rather than adding a `long` cast ritual.

---

# 19. Pattern Recognition

## Main Pattern

**Order statistics maintained in a single pass** — keep a fixed-size ladder of the top-`k` and
bottom-`j` values instead of sorting.

## What clues should make me think of it?

- The objective is built from a **constant number** of elements (three here), so only a
  constant number of extremes can possibly participate.
- You are asked for a **value**, not for indices or an ordering, so you are free to ignore
  everything except the extremes.
- The word **product** with negative values allowed: the sign flip means both ends of the
  sorted order are candidates, so track *both* the largest and the smallest.
- Your first instinct is "sort and index into a few positions". That instinct is correct about
  *what* the answer is, and it is a signal that the sort itself is doing more work than the
  answer requires.

## When should I NOT use this pattern?

- When `k` grows with `n` (e.g. "maximum product of `k` numbers" for arbitrary `k`). A ladder
  of `k` variables becomes `k` comparisons per element, i.e. O(nk); sort, or use
  `heapq.nlargest`, or quickselect.
- When the selected elements must be **contiguous** — that is *Maximum Product Subarray*
  (LeetCode 152), which is a running-DP problem, not an order-statistics problem.
- When you need the **indices** of the chosen elements and duplicates exist; then you must
  carry positions alongside values, and the ladder gets fiddly enough that sorting
  `(value, index)` pairs is cleaner.
- When there are additional constraints coupling the choices (distinct values required, one
  from each of several groups, etc.). Extremes alone stop being sufficient.

## Related pattern

**Maximum Product Subarray** (LeetCode 152) is the same *idea* — track a running minimum
alongside the running maximum, because a negative factor swaps their roles — applied to
contiguous windows via DP instead of to a free choice of three elements. If you can articulate
"negatives make the minimum a candidate for the maximum", you have the transferable insight
from both problems. The `heapq.nlargest(3, nums)` / `heapq.nsmallest(2, nums)` pair is the
library-level expression of the same ladder.

---

# 20. Interview Follow-Ups

**"Maximum product of `k` numbers instead of 3."**
Sort. Then take `i` elements from the front and `k − i` from the back, for every `i` in
`0..k`, and return the best. Only `k + 1` combinations are candidates, by the same
extremes argument. O(n log n + k) time. Note the parity subtlety: an odd count of negatives
gives a negative product, so you cannot restrict `i` to even values — just try them all and
take the max, exactly as we do with two candidates here.

**"Return the three numbers, or their indices, instead of the product."**
Carry the index alongside each ladder slot (`(value, index)` tuples), or sort a list of
`(value, index)` pairs. The comparison logic is unchanged; only the payload grows.

**"Minimum product of three numbers."**
Mirror image: the candidates become `a[0]·a[1]·a[2]` (three smallest) and `a[0]·a[n-1]·a[n-2]`
(the smallest with the two largest). Deriving it from scratch is a good check that you
understood the sign argument rather than memorised two formulas.

**"What if the array arrives as a stream you can only read once?"**
The single-pass version already handles it — it is O(1) memory and never looks back. The
sorting version does not. This is the follow-up that makes the ladder worth knowing.

**"What if values were unbounded 64-bit integers?"**
Nothing changes in Python. In C++/Java the product of three `long long` values can overflow,
so you would either use `__int128` / `BigInteger`, or compare candidates in log space taking
sign into account.

**"Can you do it without any comparison-based work at all, given `|nums[i]| <= 1000`?"**
Yes — counting sort over the 2001 possible values, then read the extremes off the histogram.
O(n + V) time, O(V) space. Not better here, but it is the right answer if the same question
appeared with `n = 10^9` values streamed from disk and a tiny value range.

---

# 21. Alternative Optimal Approach

**Sort, then read five positions.**

```python
from typing import List


class Solution:
    def maximumProduct(self, nums: List[int]) -> int:
        nums.sort()
        return max(
            nums[-1] * nums[-2] * nums[-3],
            nums[0] * nums[1] * nums[-1],
        )
```

- Time: **O(n log n)**, dominated entirely by the sort; the arithmetic afterwards is O(1).
- Space: **O(n)** if you sort a copy to avoid mutating the caller's list, or O(log n) stack for
  Python's in-place Timsort on the caller's array — which does mutate it.

This is the version worth writing first in an interview if you are at all unsure of the ladder,
because it makes the *insight* (only two candidate triples exist) completely explicit and
impossible to get wrong, and it is three lines. Then say: "the sort is doing more work than I
need — I only read five positions — so I can get the same answer in one O(n) pass with five
variables", and write that. Presenting both, in that order, is a strictly better interview than
presenting either alone.

The reverse-sorted read `nums[-1] * nums[-2] * nums[-3]` is also the clearest way to *state*
the correctness argument, which is why section 6 is phrased in terms of the sorted array even
though the shipped solution never sorts.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Order statistics — three largest and two smallest, tracked in one pass
**Brute Force:** All `C(n,3)` triples, keep the best product
**Brute Time:** O(n³) — ≈1.7×10¹¹ triples at `n = 10^4`
**Bottleneck:** For a fixed pair, the inner loop just recomputes max/min of the suffix, and
almost every pair is hopeless anyway
**Key Insight:** Two negatives multiply to a positive, so the answer is either the three
largest values or the two smallest times the largest — no other combination can win
**Optimal Algorithm:** One pass maintaining `largest ≥ second ≥ third` and `smallest ≤ second`,
then `max(top three, bottom two × top one)`
**Optimal Time:** O(n)
**Optimal Space:** O(1)
**Invariant:** After `i` elements the five variables are exactly `a[n-1], a[n-2], a[n-3], a[0],
a[1]` of the sorted prefix, counting duplicates
**Main Edge Case:** `[-4, -3, -2, -1]` — all negative, so the answer is the three *largest*
(`-6`), not the two most negative
**Main Coding Trap:** `if/elif/elif` ladder with strict `>` on every rung, min ladder run
separately on the same element, and the second candidate ends in `largest` (not `third_largest`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python or
notebook files, nothing to compare against. Searches by title, by the LeetCode slug
(`maximum-product-of-three-numbers`) and by the normalised filename
`033_maximum_product_of_three_numbers` all came back empty.

If an implementation turns up later, check it against four things: (a) does it consider the
`smallest · second_smallest · largest` candidate at all, (b) does it take `max` of both
candidates rather than branching on whether negatives are present — `[-4, -3, -2, -1]` is the
test, (c) do duplicate values occupy separate ladder slots (`[5, 5, 1]` → 25), and (d) if it
sorts, does the second candidate multiply by `nums[-1]` rather than `nums[-3]`.

# Search Insert Position

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/search-insert-position
**Topics:** Array, Binary Search
**Main Pattern:** Lower-bound binary search (first index where a monotone predicate turns true)
**CSV Position:** 152
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an array that is already **sorted ascending** and contains **distinct** integers,
plus a `target`. Two cases:

- `target` is in the array → return the index where it sits.
- `target` is not in the array → return the index it *would* occupy if we inserted it and kept
  the array sorted.

Details that actually matter:

- **The array is sorted and the values are distinct.** Sorted is the licence to binary search.
  Distinct removes the "which of the equal copies do you want?" question entirely.
- **The answer can be `len(nums)`.** If `target` is bigger than everything, it belongs past the
  last element. The returned index is a *slot*, not necessarily a valid array index. This is the
  single most common source of off-by-one bugs here.
- **`O(log n)` runtime is required by the statement.** That is unusual — most problems leave the
  target complexity implicit. Here the problem is explicitly asking you to write a binary search
  with correct boundaries, not to find a clever algorithm.
- Constraints: `1 <= len(nums) <= 10^4`, `-10^4 <= nums[i], target <= 10^4`, values strictly
  ascending. The array is never empty.

What makes it hard is not the idea; it is the **boundary discipline**. Everyone knows "binary
search". Far fewer people can write one that returns the right thing when the target is absent,
smaller than everything, or larger than everything, without fumbling `mid + 1` versus `mid - 1`.

The unifying observation that makes both cases one case:

> **The answer is always "how many elements are strictly less than `target`".**

Call that count `c`. If `target` is present it must sit at index `c`, because exactly `c`
elements come before it. If it is absent, inserting it at index `c` puts it after every smaller
element and before every larger one — still sorted. So there is no "found / not found" branch to
write at all. One quantity answers both.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the problem and immediately point out that the two output cases are really one:
   the number of elements below `target`.
2. Confirm the two facts that decide the algorithm: sorted ascending, and distinct.
3. Take the tiny example the problem gives and add the two out-of-range targets yourself —
   showing you thought about `0` and `n` before writing code is worth more here than the code.
4. Name the linear scan, say what it costs, then say the statement itself rules it out.

Something you could actually say:

> "The array is sorted with no duplicates, and I need either the index of the target or the slot
> it would be inserted into. Those are the same number — it's the count of elements strictly
> smaller than the target. On `[1,3,5,6]`: target 5 gives 2 because 1 and 3 are smaller; target 2
> gives 1; target 7 gives 4, which is past the end of the array, so my return value has to be
> allowed to equal `len(nums)`. A linear scan for the first element that isn't smaller than the
> target solves it in O(n), but the problem asks for O(log n), so I want the binary-search
> version of that same scan. I'll use a half-open range and state the invariant before I write
> the loop, because the boundaries are the only thing that can go wrong here."

---

# 3. Clarifying Questions

- Is the array guaranteed sorted **ascending**? (If it could be descending, every comparison
  flips.)
- The statement says distinct — but if duplicates were possible, would you want the index of the
  **first** occurrence or the position **after the last**? (`lower_bound` vs `upper_bound`; the
  code differs by one comparison operator.)
- Is returning `len(nums)` acceptable when the target exceeds every element, or do you want a
  sentinel like `-1`?
- May I use the language's built-in binary search (`bisect` in Python), or do you want the loop
  written out?
- Can the array be empty? (Constraints say no, `len >= 1`, but the half-open template handles
  empty correctly anyway — worth saying.)

Do **not** ask "can I sort it first" — it is already sorted, and asking suggests you did not read
the one property that the whole problem hangs on.

**Which constraints actually decide the algorithm:** the explicit `O(log n)` requirement is the
binding constraint, not `n`. With `n <= 10^4` a linear scan would pass comfortably on the judge —
so if you only looked at input size you would conclude the brute force is fine and you would be
answering the wrong question. The value range `[-10^4, 10^4]` is small enough that a
bucket/counting approach is *conceivable*, but it would cost O(range) memory and O(range)
preprocessing to answer one query, which is worse than O(log n) on every axis. Distinctness is
what lets us skip the "first or last occurrence" decision.

---

# 4. What Should I Notice?

### "Sorted array of distinct integers"

Sorted input plus a search question is the strongest single signal in the entire problem set.
Sortedness means a comparison against one element tells you about **every** element on one side
of it: if `nums[mid] < target`, then everything at indices `0..mid` is also `< target`, for free,
without looking. That is what buys the halving. A linear scan throws that implication away.

### "Return the index where it would be if it were inserted in order"

This phrase is the definition of `lower_bound`. It is asking for the **boundary between two
regions**: the elements `< target` on the left, and the elements `>= target` on the right.
Whenever a problem asks for a boundary, transition point, or "first position where X becomes
true", you are looking for the flip point of a **monotone predicate**, and binary search finds
flip points.

Concretely, define `P(i) = (nums[i] >= target)`. Because the array is sorted, `P` looks like:

```
index :  0      1      2      3      4   ...  n-1
P(i)  : False  False  True   True   True ... True
```

`P` never goes back from True to False. We want the **first True**, or `n` if there is none. That
is a well-posed question with a mechanical answer.

### "O(log n) runtime complexity"

The problem states the target complexity. That removes the usual "brute force is probably fine,
n is small" argument. When a problem hands you the complexity, it is telling you which technique
it wants and grading you on the details of writing it.

### Distinct values

With duplicates, "the index of the target" would be ambiguous and I would have to ask which one.
Distinctness collapses `lower_bound` and `upper_bound - 1` into the same answer for a present
target, so one clean template covers everything. Worth stating out loud, because it is exactly
the assumption that breaks when the interviewer follows up with "now allow duplicates".

### Values fit in a tiny range

`-10^4 <= nums[i] <= 10^4` is small, and a beginner might reach for a lookup table indexed by
value. Resist it: it costs O(range) space and O(range) time to build, only to answer a single
query that binary search answers in 14 comparisons with no memory at all.

---

# 5. Brute-Force Approach

## Intuition

Forget that the array is sorted for a moment, and just implement the definition. Walk left to
right and stop at the first element that is **not smaller** than the target. That index is where
the target sits (if present) or where it should be inserted (if not). If we never stop, the
target is bigger than everything and belongs at the very end, index `len(nums)`.

Note the comparison is `>=`, not `==`. Scanning for `==` only handles the "found" case and gives
you nothing when the target is absent — you would need a second pass or a second condition. The
`>=` scan handles both cases with one test, which is exactly the property the binary search will
inherit.

## Algorithm

1. For each `index, value` in the array, left to right:
2. &nbsp;&nbsp;If `value >= target`, return `index` — this is the first slot at or after which
   everything is at least the target.
3. If the loop ends without returning, every element was smaller, so return `len(nums)`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def searchInsert(self, nums: List[int], target: int) -> int:
        for index, value in enumerate(nums):
            if value >= target:
                return index
        return len(nums)
```

## Time Complexity

**O(n).** In the worst case — the target is larger than every element — the loop runs all `n`
iterations and does one comparison each. On a favourable input (target smaller than everything)
it stops after one comparison, so the *best* case is O(1), but the worst case is what we quote.
With `n = 10^4` that is at most 10⁴ comparisons: fast in wall-clock terms, and yet still the
wrong answer to give here.

## Space Complexity

**O(1)** auxiliary. One loop index and one comparison; nothing allocated that scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

Not "too slow" in seconds — 10⁴ steps is nothing. It is wrong for a sharper reason: **it never
uses the sortedness.** The identical code would be correct on an unsorted array if the question
were "first element not smaller than target". The scan learns one element's worth of information
per comparison, when a single comparison against a middle element could have eliminated half the
array. That is the concrete waste: after testing `nums[5000] < target` and moving on, the scan
still goes on to test `nums[1]`, `nums[2]`, … `nums[4999]`, every one of which was *already
implied* to be `< target` by the sortedness.

And on the interview axis: the statement asks for O(log n). Handing back O(n) is not a slow
solution, it is a non-answer.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Strictly speaking nothing is *repeated* — the scan touches each element once. The waste is of a
different kind, and it is worth naming precisely because it is the shape of every
binary-search-derived speedup: **the scan re-derives information that a previous comparison
already established.**

Concretely, on `nums = [1, 3, 5, 6]` with `target = 7`, the scan asks:

- is `1 >= 7`? no
- is `3 >= 7`? no
- is `5 >= 7`? no
- is `6 >= 7`? no

But the array is ascending. The moment you know `6 < 7` (the *last* element), you know all four
answers. The scan is asking questions whose answers are already determined by the answer to one
better-chosen question. Each comparison it makes carries only 1 element's worth of information,
when it could carry `n/2` elements' worth.

## What information do I wish I had?

> "I wish one comparison could rule out a large block of indices at once, instead of just one."

That wish is exactly what sortedness grants and the scan declines to use:

- if `nums[mid] < target`, then for every `i <= mid`, `nums[i] <= nums[mid] < target` — **the
  whole prefix through `mid` is ruled out** as the answer;
- if `nums[mid] >= target`, then for every `i >= mid`, `nums[i] >= nums[mid] >= target` — **the
  whole suffix from `mid` onwards satisfies the predicate**, so the first satisfying index is at
  `mid` or to its left; the strict suffix after `mid` is ruled out.

Either way, **one comparison eliminates half the candidates**. Note the asymmetry that matters:
in the second case `mid` itself is *not* eliminated — it may be the answer. Getting that half-open
detail right is the whole exercise.

## What data structure or technique provides that?

No data structure — a **technique**: binary search for the flip point of the monotone predicate
`P(i) = (nums[i] >= target)`. The precondition binary search needs is monotonicity, and a sorted
array delivers it for free: once `P` is true it stays true.

It helps to notice what we are *not* doing. We are not searching for the target as a value, with
an `== target` early return and a `-1` fallback (the "textbook" binary search most people
memorise first). We are searching for a **position**: the boundary between the `< target` region
and the `>= target` region. That reframing is why the absent-target case needs no special code —
the boundary exists whether or not the target does.

Search over the **half-open range `[low, high)`**, initialised to `[0, n)`. Half-open is worth the
discipline for two specific reasons here:

- `high = n` is representable, and `n` is a legal answer (target larger than everything). With an
  inclusive `high = n - 1` you have to remember to return `low` past the end, which is exactly
  where people write `-1` by reflex and get it wrong.
- The empty range is `low == high`, a single clean loop condition, so there is no "did I check
  the last element?" ambiguity.

## What complexity does that remove?

The candidate range starts at size `n` and at least halves every iteration, so after `t`
iterations at most `n / 2^t` candidates remain. The loop stops when the range is empty, so
`t <= ceil(log2(n)) + 1`. For `n = 10^4` that is **14 comparisons instead of 10⁴** —
a factor of ~700 on this input size, and the gap widens with `n`: at `n = 10^9` it is 30
comparisons instead of a billion.

The trade costs nothing in space: **O(n) → O(log n) time, O(1) → O(1) space.** That is unusual.
Most optimisations in this list buy time with memory; binary search buys it purely with the
structure that is already in the input.

---

# 7. Optimal Approach

## Core Idea

Maintain a half-open window `[low, high)` of indices that are still candidates for the answer,
starting as the whole array `[0, n)`. Repeatedly probe the middle:

- `nums[mid] < target` → `mid` and everything before it are too small; the answer is strictly to
  the right: `low = mid + 1`.
- `nums[mid] >= target` → `mid` itself is a valid candidate (it might be the first such index),
  so keep it: `high = mid`.

Stop when `low == high`. Return `low`.

## Why This Works

The two updates are exactly the two implications of sortedness from section 6, transcribed. No
element is ever discarded unless a comparison proved it cannot be the first index satisfying
`nums[i] >= target`. Since we only ever discard non-answers, and the range shrinks to a single
point, that point must be the answer.

Note also that we never need an `== target` check. If `target` is present at index `p`, then
`nums[p] >= target` is true and `nums[p-1] < target` (distinct and sorted), so `p` *is* the flip
point and the same loop lands on it. Adding an equality early-return would be legal here but
would buy nothing except a chance to get the boundaries wrong.

## Invariant

**At the top of every iteration:**

1. every index `i < low` satisfies `nums[i] < target`;
2. every index `i >= high` satisfies `nums[i] >= target`;
3. therefore the answer — the first index whose value is `>= target`, or `n` if none is — lies in
   the closed range `[low, high]`.

Check it holds initially: `low = 0` makes (1) vacuous (no indices below 0), and `high = n` makes
(2) vacuous (no indices at or above `n`). So (3) is the trivially true statement "the answer is
somewhere in `[0, n]`".

Check each branch preserves it:

- `nums[mid] < target` → by sortedness every `i <= mid` has `nums[i] < target`, so setting
  `low = mid + 1` keeps (1) true for the enlarged prefix.
- `nums[mid] >= target` → by sortedness every `i >= mid` has `nums[i] >= target`, so setting
  `high = mid` keeps (2) true for the enlarged suffix.

**Why `low` is the answer on exit.** The loop exits when `low == high`. Substituting into the
invariant: every index below `low` has a value `< target`, and every index at or above
`low` (`= high`) has a value `>= target`. So `low` is precisely the count of elements strictly
less than `target` — and section 1 established that this count *is* the answer, in both the
present and absent cases. There is no post-processing, no `low + 1`, no `-1` check: the invariant
hands you the return value directly. That is the entire reason to write the invariant down before
the loop rather than debugging `mid ± 1` afterwards.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `low = 0` and `high = len(nums)`. Read this as the half-open range `[low, high)` of index
   slots still in play. `high` is deliberately `len(nums)`, not `len(nums) - 1`, because
   `len(nums)` is a legal answer.
2. While `low < high` (i.e. while the range is non-empty):
3. &nbsp;&nbsp;Compute `mid = low + (high - low) // 2`. Because `low < high`, this satisfies
   `low <= mid < high`, so `mid` is always a valid index inside the current range.
4. &nbsp;&nbsp;If `nums[mid] < target`: the answer is strictly right of `mid`. Set `low = mid + 1`.
5. &nbsp;&nbsp;Else (`nums[mid] >= target`): `mid` might itself be the answer, so do not discard
   it. Set `high = mid`.
6. When the loop ends, `low == high`. Return `low`.

Two details to keep straight, because they are where the bugs live:

- The two updates are **asymmetric**: `mid + 1` on one side, plain `mid` on the other. That
  asymmetry is not an accident to be tidied up — it is the difference between "mid is proven not
  to be the answer" and "mid is still a candidate".
- The loop condition is `<`, not `<=`. With half-open bounds, `low == high` means the range is
  empty and we are done. Pairing `<=` with `high = mid` is the classic infinite loop.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        low, high = 0, len(nums)          # half-open search range [low, high)

        while low < high:
            mid = low + (high - low) // 2   # never overflows, even in Java/C++
            if nums[mid] < target:
                low = mid + 1             # everything up to mid is too small
            else:
                high = mid                # mid itself may still be the answer

        return low
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log n).** Let `w = high - low` be the width of the candidate range. Initially `w = n`. In one
iteration, `mid = low + w // 2`, so:

- the `low = mid + 1` branch leaves width `high - mid - 1 = w - w//2 - 1 = ceil(w/2) - 1`;
- the `high = mid` branch leaves width `mid - low = w // 2 = floor(w/2)`.

Both are `<= ceil(w/2)`, and both are strictly less than `w` for `w >= 1`, so the range shrinks
every iteration and the loop terminates. After `t` iterations the width is at most `n / 2^t`, and
the loop stops once the width hits 0, so `t <= ceil(log2(n)) + 1`. For `n = 10^4`,
`log2(10^4) ≈ 13.3`, so **14 iterations is the worst case** — a fact the verification script
checks directly on a 10⁴-element array rather than taking on faith. Each iteration does one
integer add, one shift-equivalent divide, one array index and one comparison: all O(1).

## Space Complexity

**O(1)** auxiliary. Three integers (`low`, `high`, `mid`), no recursion, no allocation. Writing
this iteratively rather than recursively matters for exactly that reason: a recursive binary
search is also O(log n) time but costs O(log n) stack frames, and in Python it is measurably
slower.

---

# 11. Why Is This Optimal?

Yes, for comparison-based search, with a defensible lower bound.

There are `n + 1` possible answers (indices `0` through `n`). An algorithm that only compares
`target` against array elements can be modelled as a binary decision tree: each comparison has two
outcomes, and each distinct answer needs its own leaf. A binary tree with `n + 1` leaves has depth
at least `log2(n + 1)`, so some input forces at least `log2(n + 1)` comparisons. Our loop uses
`O(log n)` comparisons, so it matches the bound up to a constant.

Two honest caveats:

- The bound is about **comparison-based** algorithms. If you are allowed to exploit the *values*
  rather than just their order, you can sometimes do better on average: **interpolation search**
  guesses where the target should be by linear interpolation and runs in O(log log n) expected
  time on uniformly distributed data — but it degrades to O(n) on adversarial (e.g. exponentially
  spaced) input, so it is a trade, not a strict improvement. Worth naming in an interview; not
  worth writing here.
- Space cannot be improved below O(1), and time cannot be improved below Ω(1); no algorithm can
  answer this without at least one comparison. So the only meaningful question is the log factor,
  and that is settled by the decision-tree argument.

---

# 12. Correctness Reasoning

**Termination.** Section 10 shows the width `high - low` strictly decreases every iteration:
`low = mid + 1 > low` because `mid >= low`, and `high = mid < high` because `mid < high` (which
follows from `low < high` — the loop guard — so `mid = low + (high-low)//2 <= high - 1`). A
strictly decreasing non-negative integer must reach 0, so the loop ends.

**The invariant holds.** Established at entry and preserved by both branches, as shown in
section 7. Nothing else writes to `low` or `high`.

**The returned value is correct.** On exit `low == high`, so the invariant says: all indices
`< low` hold values `< target`, and all indices `>= low` hold values `>= target`. Therefore:

- If `target` occurs in the array, say at index `p`: `nums[p] >= target`, so `p >= low` by clause
  (1) restated (`p` cannot be `< low`); and `nums[p-1] < nums[p] = target` for `p > 0`, so
  `p <= low` by clause (2) (`p` cannot be `> low`, since index `p - 1 >= low` would require
  `nums[p-1] >= target`). Hence `p == low`. **We return the index of the target.**
- If `target` does not occur: `low` elements are strictly smaller and `n - low` are strictly
  larger. Inserting `target` at index `low` places it after all smaller elements and before all
  larger ones, so the array stays sorted. **We return the correct insertion slot.**

**Boundary cases fall out, they are not special-cased.** If `target` is smaller than everything,
the `high = mid` branch fires every time, `high` collapses to 0, and we return 0. If `target` is
larger than everything, the `low = mid + 1` branch fires every time, `low` climbs to `n`, and we
return `n`. Neither needs a guard, which is precisely the payoff of searching for a boundary
rather than for a value.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Target larger than every element | `nums = [1,3,5,6], target = 7` → `4` | Initialising `high = n - 1` and returning `-1` or `n - 1`; the answer is a slot past the end | `high = n` makes `n` reachable; the `low = mid + 1` branch drives `low` up to `n` |
| Target smaller than every element | `nums = [1,3,5,6], target = 0` → `0` | Returning `-1`, or `low - 1` after the loop | Every probe takes the `high = mid` branch until `high == low == 0` |
| Single-element array | `nums = [5]`, targets `3 / 5 / 7` → `0 / 0 / 1` | Loop that never executes, or `mid` computed outside the range | `low=0, high=1` gives `mid=0`; one comparison decides between 0 and 1 |
| Target exactly present | `nums = [1,3,5,6], target = 5` → `2` | Templates that only detect equality and return `-1` otherwise | `nums[2] >= 5` stops the boundary at 2; no equality test is needed |
| Target strictly between two neighbours | `nums = [1,3], target = 2` → `1` | Off-by-one from `high = mid - 1` in a half-open loop, returning 0 | `nums[0] = 1 < 2` pushes `low` to 1; `low == high == 1` |
| Negative values and zero | `nums = [-10,-4,-1,0,3], target = -7` → `1` | Assuming positive values, or using `abs()`/index-by-value tricks | Only `<` comparisons are used, which are sign-agnostic |
| Target equals the first or last element | `nums = [1,3,5,6]`, targets `1 / 6` → `0 / 3` | Loops that skip an endpoint, e.g. starting `low = 1` | The half-open range covers `[0, n)` inclusive of both ends |
| Maximum size | `n = 10^4` | An accidental O(n) scan inside the loop, or a linear fallback | 14 iterations at most, asserted directly in the verification script |

Duplicates are excluded by the constraints, but they are the obvious follow-up: this code returns
the **first** occurrence (`lower_bound`). Changing `<` to `<=` would return the slot **after the
last** occurrence (`upper_bound`) instead.

---

# 14. Dry Run the Optimal Solution

`nums = [1, 3, 5, 6]`, `target = 2` → expected `1` (2 belongs between 1 and 3).

| iter | low | high | mid | nums[mid] | `nums[mid] < 2`? | action | range after |
| ---- | --: | ---: | --: | --------: | ---------------- | ------ | ----------- |
| 1 | 0 | 4 | 2 | 5 | no | `high = 2` | `[0, 2)` |
| 2 | 0 | 2 | 1 | 3 | no | `high = 1` | `[0, 1)` |
| 3 | 0 | 1 | 0 | 1 | **yes** | `low = 1` | `[1, 1)` empty |
| — | 1 | 1 | — | — | — | loop ends, return `low` | **1** |

The out-of-range case, `target = 7` on the same array → expected `4`:

| iter | low | high | mid | nums[mid] | `nums[mid] < 7`? | action | range after |
| ---- | --: | ---: | --: | --------: | ---------------- | ------ | ----------- |
| 1 | 0 | 4 | 2 | 5 | yes | `low = 3` | `[3, 4)` |
| 2 | 3 | 4 | 3 | 6 | yes | `low = 4` | `[4, 4)` empty |
| — | 4 | 4 | — | — | — | loop ends, return `low` | **4** |

Notice `low` walking off the end of the array and that being exactly right. That is the case an
inclusive-bounds template gets wrong if you are not careful.

---

# 15. How I Would Explain This While Coding

> "Both output cases are the same number — the count of elements strictly below the target — so
> I'm going to search for a boundary, not for a value. I'll keep a half-open range of candidate
> slots, `low` inclusive and `high` exclusive, starting at zero and `len(nums)`. `high` starts at
> `len(nums)` rather than `len(nums) - 1` because 'past the end' is a legal answer.
>
> The invariant I'm maintaining is: everything left of `low` is strictly less than the target, and
> everything from `high` onwards is at least the target. Both are vacuously true at the start.
>
> Each round I look at the middle. If it's less than the target, then by sortedness everything up
> to and including `mid` is less than the target, so I move `low` to `mid + 1`. Otherwise `mid`
> itself could be the boundary, so I move `high` down to `mid` — not `mid - 1`, because I'm not
> allowed to throw away a candidate.
>
> When `low` meets `high`, the invariant says everything below that point is smaller and
> everything from it up is at least the target — which is the definition of the insertion index.
> So I return `low` with no post-processing. That's fourteen comparisons for ten thousand
> elements, and constant space."

---

# 16. How I Should Code It in an Interview

1. Write `low, high = 0, len(nums)` and say "half-open" out loud. Committing to a convention
   before the loop is what makes the rest mechanical.
2. Write the invariant as a one-line comment above the loop. It costs five seconds and it is what
   you will point at when the interviewer asks "why `mid` and not `mid - 1`?".
3. Loop `while low < high:` — strict inequality, matching the half-open convention.
4. `mid = low + (high - low) // 2`. In Python `(low + high) // 2` is equally safe because integers
   are arbitrary precision, but writing the subtraction form costs nothing and is the habit that
   saves you in Java/C++ where `low + high` can overflow `int`. Say that; it reads as maturity.
5. `if nums[mid] < target: low = mid + 1` — the "mid is provably not the answer" branch.
6. `else: high = mid` — the "mid may be the answer" branch.
7. `return low` after the loop. Not `low + 1`, not `-1`, not `mid`.

Order-of-operations traps that actually bite here:

> **The four choices must agree with each other**: interval convention (half-open vs inclusive),
> loop condition (`<` vs `<=`), the update on the "too big" side (`mid` vs `mid - 1`), and what
> you return. Mixing templates is the number-one failure. Half-open pairs with `<`, `high = mid`,
> and `return low`. Inclusive pairs with `<=`, `high = mid - 1`, and also `return low` — but the
> two must not be interleaved. Pick one, write it the same way every time, and never improvise
> at the whiteboard.

> **`high = mid`, never `high = mid - 1`, in the half-open form.** `mid` has only been shown to
> satisfy `nums[mid] >= target`; it has *not* been shown to be non-minimal. Discarding it can
> return an index one too large, and you will only see it on inputs where the target lands
> exactly on an element.

> **Do not add an `if nums[mid] == target: return mid` early exit "for speed".** It is correct
> here only because the values are distinct; with duplicates it returns an arbitrary occurrence
> rather than the first, so it is a habit that silently breaks the follow-up question. The saving
> is a couple of iterations at best.

> **Return `low`, not `mid`.** After the loop `mid` holds whatever the last probe was, which is
> frequently one off. `mid` is a local scratch value; `low` is the thing the invariant makes a
> promise about.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 3, 5, 6], target = 5
Expected: 2
The plain "target is present" case. Catches a loop that only handles insertion and never
lands exactly on an element, and catches a reversed comparison.
```

```text
nums = [1, 3, 5, 6], target = 2
Expected: 1
Target strictly between two elements. Catches `high = mid - 1` in a half-open loop, which
throws away the answer and returns 0.
```

```text
nums = [1, 3, 5, 6], target = 7
Expected: 4
Target past the end. Catches `high = len(nums) - 1` initialisation and any `return -1`
fallback — this is the single most commonly failed case in this problem.
```

```text
nums = [1, 3, 5, 6], target = 0
Expected: 0
Target below everything. Catches an off-by-one that returns -1, and catches a loop that
never runs because of a bad initial condition.
```

```text
nums = [5], target = 7      (and target = 3, and target = 5)
Expected: 1                 (and 0, and 0)
Minimum input size. Catches `while low <= high` paired with `high = mid`, which loops
forever on a one-element array, and catches an empty-range condition that skips the loop.
```

```text
nums = [-10, -4, -1, 0, 3], target = -7
Expected: 1
Negatives and zero. Catches any accidental abs()/sign assumption and confirms the
comparison, not the magnitude, drives the search.
```

---

# 18. Common Interview Mistakes

- **Initialising `high = len(nums) - 1` and then being unable to return `len(nums)`.** The
  inclusive template *can* return `n` — it returns `low` after `low` crosses `high` — but people
  who write it usually also write `return -1` or `return high` and break the case.
- **Returning `-1` when the target is absent.** That is the *other* binary search (LeetCode 704,
  "Binary Search"). Read the return contract; here the absent case is the interesting one.
- **`high = mid - 1` in the half-open loop.** Silently discards the correct answer when the target
  sits exactly on `nums[mid]`, giving an index one too small on some inputs and passing on others
  — the worst kind of bug.
- **`while low <= high` with `high = mid`.** Infinite loop as soon as `low == high == mid`, since
  neither bound moves. Every binary-search hang traces back to a branch that fails to shrink the
  range.
- **Returning `mid` instead of `low`.** Works on the examples where the target is present, fails
  on insertion cases.
- **Answering with a linear scan because `n <= 10^4`.** Ordinarily "the constraints allow it" is a
  fine argument; here the statement explicitly demands O(log n), so it is not.
- **Reaching for `nums.index(target)` or `in`.** Both are O(n), and `index` raises `ValueError`
  when the target is absent — which is the case the problem is actually about.
- **Not saying anything about duplicates.** The constraint guarantees distinct values, but noting
  that this template returns the *first* occurrence if duplicates appeared shows you know which of
  the two boundary searches you wrote.

---

# 19. Pattern Recognition

## Main Pattern

**Lower-bound binary search** — find the first index at which a monotone predicate flips from
false to true, using a half-open range and an explicit invariant. Equivalently: count how many
elements are strictly less than a value.

## What clues should make me think of it?

- The input is **sorted** (or can be made monotone by some derived quantity) and the question is
  about a **position**, not a value: "where would it go", "first index such that", "how many are
  below", "leftmost".
- The answer is allowed to be **one past the end** — a dead giveaway that you want a boundary
  search over `[0, n]` rather than a value search over `[0, n-1]`.
- The problem hands you the target complexity as `O(log n)`.
- Rephrasing the question as a predicate `P(i)` produces a sequence of falses followed by trues.
  If you can write that predicate and prove it never flips back, binary search applies — even
  when nothing in the problem looks like a sorted array (that generalisation is
  binary-search-on-the-answer, as in 012 *Koko Eating Bananas* and 090 *Capacity To Ship Packages*).

## When should I NOT use this pattern?

- When the predicate is **not monotone**. Binary search does not "find an element"; it finds a
  flip point, and if the predicate flips repeatedly the result is meaningless. Always articulate
  why the trues cannot come before a false.
- When the array is **unsorted** and you cannot afford the O(n log n) to sort it, or sorting would
  destroy information you need (original indices, as in 001 *Two Sum*).
- When you need **all** matching positions rather than a boundary, and there are many of them —
  the output size then dominates.
- For a **single** query on an unsorted array: sorting to enable one binary search is O(n log n)
  where a linear scan is O(n). Binary search pays off when the array is already sorted, or when
  you will run many queries against it.

## Related pattern

**079 — Find First and Last Position of Element in Sorted Array** is this exact search run twice:
once with `<` (giving the first occurrence) and once with `<=` (giving the slot after the last),
which is why duplicates are its whole point and are excluded here. **024 — Single Element in a
Sorted Array** and **070 — Find Minimum in Rotated Sorted Array** are the same skeleton with a
cleverer predicate, in which the monotone quantity is not the array value itself. Recognising
that all four are one template with different `P(i)` is more valuable than memorising four
solutions.

---

# 20. Interview Follow-Ups

**"Now allow duplicates. Return the first occurrence."**
No change at all — `nums[mid] < target` already stops at the leftmost index with
`nums[i] >= target`, which is the first occurrence when the target is present.

**"Now return the position after the last occurrence."**
Change one character: `nums[mid] <= target` instead of `<`. That makes the predicate
`P(i) = (nums[i] > target)`, whose flip point is the slot after the final copy. The count of
occurrences is then `upper_bound - lower_bound`, which is how 079 is solved.

**"Return the index of the largest element that is <= target, or -1 if none."**
Run the same lower bound and subtract one: the answer is `searchInsert(nums, target + 1) - 1`, or
directly `lower_bound(target) - 1` when the target is absent. Get this by reasoning about the
boundary, not by writing a fourth template.

**"What if the array is rotated?"**
Sortedness is broken globally but holds on each half. Compare `nums[mid]` against `nums[high-1]`
to decide which half is sorted, then check whether the target lies inside that half's range —
that is problem 070's structure. Same halving, different branch test.

**"What if the array is huge / streamed and you don't know `n`?"**
Exponential (galloping) search: probe indices `1, 2, 4, 8, …` until you overshoot the target, then
binary search inside the last bracket. O(log p) where `p` is the answer's position, and it never
reads past `2p`.

**"Can you beat O(log n)?"**
Not with comparisons (section 11). With value-based assumptions, interpolation search averages
O(log log n) on uniform data but is O(n) in the worst case. If many queries hit the same static
array and the values are bounded, an O(range) precomputed lookup table answers in O(1) — a
sensible trade only when queries vastly outnumber values.

**"Write it recursively."**
Straightforward, but say the cost out loud: O(log n) stack frames instead of O(1), plus Python
call overhead. The iterative form is strictly better here.

---

# 21. Alternative Optimal Approach

Two worth knowing, both verified alongside the main solution.

**(a) Inclusive-bounds template.** Some people find `[low, high]` more natural. It needs
`while low <= high`, `high = mid - 1`, and — the part people forget — it still returns `low`,
because when the loop ends `low` has crossed just past `high` and sits exactly on the insertion
slot.

```python
from typing import List


class SolutionInclusive:
    def searchInsert(self, nums: List[int], target: int) -> int:
        low, high = 0, len(nums) - 1      # inclusive range [low, high]

        while low <= high:
            mid = (low + high) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                low = mid + 1
            else:
                high = mid - 1

        return low                        # low has crossed high; it is the slot
```

Same O(log n) time and O(1) space. It is a little faster when the target is present (the equality
check can exit early) and a little easier to get wrong when it is absent. The early `return mid`
is safe **only because the values are distinct** — with duplicates it returns an arbitrary copy.

**(b) The library call.** In Python, `bisect.bisect_left` *is* this lower bound:

```python
import bisect
from typing import List


class SolutionBisect:
    def searchInsert(self, nums: List[int], target: int) -> int:
        return bisect.bisect_left(nums, target)
```

Correct, O(log n), and implemented in C so it is the fastest of the three in practice. In an
interview, write the loop first — the problem is testing whether you can — then mention that in
production you would call `bisect_left`, and that `bisect_right` is the `upper_bound` variant.
Knowing which of the two you need is the actual skill.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Lower-bound binary search — first index where `nums[i] >= target`
**Brute Force:** Linear scan for the first element not smaller than the target
**Brute Time:** O(n) — one comparison per element, all of them in the worst case
**Bottleneck:** Each comparison rules out one element, though sortedness lets one comparison rule
out half the array
**Key Insight:** "Index if found" and "index if inserted" are the same number — the count of
elements strictly below `target` — so search for the boundary, never for the value
**Optimal Algorithm:** Half-open `[low, high)` starting `[0, n)`; `nums[mid] < target → low =
mid + 1`, else `high = mid`; return `low`
**Optimal Time:** O(log n) — ≤ 14 iterations at `n = 10^4`
**Optimal Space:** O(1) — three integers, iterative, no stack
**Invariant:** everything left of `low` is `< target`; everything from `high` on is `>= target`;
so on exit `low == high` is the boundary itself
**Main Edge Case:** `target` larger than every element → must return `n`, which is why `high`
starts at `len(nums)`
**Main Coding Trap:** `high = mid`, not `mid - 1` — `mid` has not been ruled out; and pair
half-open bounds with `while low < high`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories and no
Python, notebook or other implementation files anywhere in it. Searching by problem title, by the
LeetCode slug `search-insert-position`, and by the normalised filename turned up nothing to
compare against.

If an implementation shows up later, the three things to check are: (a) does it return
`len(nums)` when the target exceeds every element, or does it return `-1`/`len(nums) - 1`;
(b) does the "too big" branch use `high = mid` with a half-open range, or `high = mid - 1` with an
inclusive one — and does the loop condition match the choice; and (c) is the return value `low`
rather than `mid`.

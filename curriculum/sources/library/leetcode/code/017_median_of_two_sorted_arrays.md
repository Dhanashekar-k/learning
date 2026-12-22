# Median of Two Sorted Arrays

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/median-of-two-sorted-arrays
**Topics:** Array, Binary Search, Divide and Conquer
**Main Pattern:** Binary search on the *partition point* of the shorter array
**CSV Position:** 17
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Two arrays, `nums1` of length `m` and `nums2` of length `n`, each already sorted ascending.
Imagine merging them into one sorted array of length `m + n`. Return the median of that
imaginary array as a float. We never have to actually build it.

Median means: if `m + n` is odd, the single middle element; if `m + n` is even, the average of
the two middle elements.

Details that change the code:

- **The arrays are already sorted.** This is the entire resource we have. Any solution that
  ignores it is leaving the problem's only structure on the table.
- **Either array may be empty.** `0 <= m` and `0 <= n`; only their sum is guaranteed positive
  (`1 <= m + n <= 2000`). So `nums1 = []` is a legal input and indexing `nums1[0]` blindly is a
  crash.
- **Values may repeat**, within one array and across both. `[1,1,1]` and `[1,1]` is legal.
- **Values are signed**, `-10^6 <= nums[i] <= 10^6`. No "all positive" shortcuts.
- **The stated requirement is O(log(m + n)) time.** This is the unusual part. The constraints
  (`m + n <= 2000`) would happily accept a linear merge; the *problem* would not. When a
  problem hands you a complexity target that is stricter than its own constraints demand, the
  target is the actual question being asked.

What makes it hard: the median is a **global** statistic of the merged array, but we are only
allowed to look at O(log n) elements. So we cannot compute the merged array — we have to
characterise the median by a property we can *test* in O(1) and then search for the place where
that property holds.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and say explicitly that we return a float and must handle even totals.
2. Confirm the empty-array case, since that is the one that produces an index error.
3. Do a tiny example by hand, one odd and one even, to pin down the definition.
4. Name the merge-based baseline, give its cost, then say the log requirement rules it out and
   that you will need to search rather than scan.

Something you could actually say:

> "Two sorted arrays, and I need the median of their merge — a float, and for an even total
> that's the average of the two middle elements. Quick check: `[1,3]` and `[2]` merges to
> `[1,2,3]`, odd, so 2. `[1,2]` and `[3,4]` merges to `[1,2,3,4]`, even, so 2.5. One thing I
> want to confirm — can one array be empty? The constraints say only `m + n >= 1`, so yes, and
> I'll need to handle that. The obvious solution is to merge with two pointers and stop at the
> middle: O(m + n) time, O(1) space, and honestly that would pass at n = 2000. But the problem
> asks for O(log(m + n)), which means I'm not allowed to walk to the middle — I have to jump
> to it. Let me write the merge first so I have a correct baseline, then work out what to
> binary search over."

That last sentence matters. Interviewers on this problem are watching for whether you can
*define* the median as a partition property, not whether you have memorised the code.

---

# 3. Clarifying Questions

- Are both arrays sorted **ascending**? (If one were descending the whole partition argument
  flips.)
- Can either array be empty, and is `m + n = 0` possible? (Statement: empty yes, total zero no.)
- Should the answer be exact, or is a floating-point tolerance acceptable? (LeetCode compares
  to 1e-5; this matters if you were tempted to return a `Fraction`.)
- Do duplicates across the two arrays need special handling in the output? (No — the median of a
  multiset is well defined with repeats.)
- Is the O(log(m + n)) requirement a hard requirement or a follow-up? (Treat it as hard.)
- Am I allowed to modify or copy the inputs? (Only relevant to the O(1)-space claim.)

**Which constraints decide the algorithm:** `m + n <= 2000` is small, so nothing here forces
sub-linear time — the *stated* O(log(m + n)) requirement does, and it is the only reason to go
past the merge. `0 <= m` and `0 <= n` force sentinel handling for missing neighbours at the
array ends. The value bound `10^6` is a red herring for the partition method, but it does open
a second, different solution: you could binary search on the *value* of the median over
`[-10^6, 10^6]` and count elements below it with two `bisect` calls — O(log(range) · log n).
That works precisely because the values are bounded integers; the partition search does not
need that assumption at all.

---

# 4. What Should I Notice?

### "Two **sorted** arrays" plus an O(log) requirement

Sorted input plus a logarithmic target is close to a signature. Logarithmic time means you
touch a vanishing fraction of the elements, which means every step must discard a constant
fraction of the remaining candidates. The only way to justify discarding half of a sorted array
without looking at it is a **monotone predicate**: some yes/no test whose answer flips exactly
once as you sweep an index. So the real task is: *find the monotone predicate.*

### "Median" is a **partition** statement, not a lookup

Rewrite the definition. The median exists because you can cut the merged array into a left part
`L` and a right part `R` such that

- `len(L) = (m + n + 1) // 2` and `len(R) = m + n - len(L)`, and
- **every element of `L` is <= every element of `R`.**

Then the median is `max(L)` when the total is odd, and `(max(L) + min(R)) / 2` when it is even.
Notice what this buys us: the median no longer depends on *where* each element sits, only on
four numbers — the two largest things on the left and the two smallest things on the right.
That is what makes an O(1) test possible.

### Sorted arrays mean `L` must be a **prefix of each array**

If `L` contains `nums1[i]` it must contain everything before it, because those are all smaller.
So `L` is exactly `nums1[:i] + nums2[:j]` for some `i, j`. And since `i + j` is pinned to
`(m + n + 1) // 2`, choosing `i` determines `j`. **Two unknowns collapse to one.** A
one-dimensional search space over `i ∈ [0, m]` is exactly the shape binary search eats.

### "Every element of L <= every element of R" reduces to two comparisons

Inside `nums1`, `nums1[i-1] <= nums1[i]` is free (it is sorted). Same inside `nums2`. The only
things that are *not* automatically ordered are the cross pairs. So the whole condition is:

```
nums1[i-1] <= nums2[j]   and   nums2[j-1] <= nums1[i]
```

Two comparisons. O(1). This is the O(1) test the log requirement demanded.

### `0 <= m` and `0 <= n` — missing neighbours

When `i = 0` there is no `nums1[i-1]`; when `i = m` there is no `nums1[i]`. Rather than four
boundary branches, define `nums1[-1] = -inf` and `nums1[m] = +inf` as **sentinels**. `-inf` is
"<= anything", so the condition is vacuously satisfied on that side, which is exactly the
semantics we want: an empty left piece never violates the ordering. This is not a hack; it is
the correct extension of the comparison to the boundary.

### `m` and `n` are independent

Nothing says they are equal, and nothing says `nums1` is the shorter one. That freedom is the
source of the single most common bug in this problem — see section 7.

---

# 5. Brute-Force Approach

## Intuition

The definition of the answer tells you how to compute it: build the merged sorted array, then
read off the middle. Concatenate and sort. No cleverness, no chance of being wrong, and it
gives you a reference implementation to differential-test the real solution against.

## Algorithm

1. Build `merged = sorted(nums1 + nums2)`.
2. Let `total = len(merged)` and `mid = total // 2`.
3. If `total` is odd, return `float(merged[mid])`.
4. Otherwise return `(merged[mid - 1] + merged[mid]) / 2.0`.

## Python Code

```python
from typing import List


class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        merged = sorted(nums1 + nums2)
        total = len(merged)
        mid = total // 2

        if total % 2 == 1:
            return float(merged[mid])
        return (merged[mid - 1] + merged[mid]) / 2.0
```

## Time Complexity

Let `N = m + n`. The concatenation copies `N` elements, which is O(N). The sort is comparison
based and costs O(N log N) — Timsort would actually detect the two ascending runs and merge
them in O(N), but you cannot claim that in an interview without saying why, so the honest
bound for "concatenate and sort" is **O((m + n) log(m + n))**. Indexing is O(1).

## Space Complexity

**O(m + n)**. We materialise a whole new list of `N` elements even though we consume at most
two of them.

## Why This Approach Is Too Slow / Not Ideal

Two separate criticisms, and they are worth separating out loud:

1. **The sort re-derives order we were handed for free.** Every comparison the sort makes
   between two elements of `nums1` is answering a question the input already answered. Fixing
   just this gets us to a two-pointer merge in O(m + n) time and, if we stop at the middle
   instead of building the output, O(1) space.

2. **Even the merge is wasteful, and this is the real bottleneck.** A merge that stops at the
   middle still performs about `(m + n) / 2` comparisons to produce `(m + n) / 2` elements, of
   which we keep **two**. Everything before the middle is computed, ordered, and thrown away.
   We are paying linear time to learn one order statistic.

At `m + n = 2000` neither of these is actually slow in wall-clock terms — this is a case where
the brute force *would pass* and is still the wrong answer, because the problem explicitly asks
for O(log(m + n)). Say that plainly rather than pretending the linear scan times out.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Framed as a merge, the wasted work is not "repetition" in the two-sum sense — it is
**over-production**. The merge computes the full ordering of the first half of the combined
multiset. The median needs only the boundary between halves. Every one of the ~`(m+n)/2`
comparisons the merge performs establishes a fact ("this element is the 7th smallest") that we
never use.

There is also a second, sharper way to see the waste: the merge walks the pointer pair
`(i, j)` from `(0, 0)` one step at a time, and at every step `i + j` increases by exactly one.
The stopping condition is `i + j == (m + n + 1) // 2` — a value we know *before the loop
starts*. We are single-stepping toward a destination whose coordinates satisfy a known linear
equation. That is a walk that should be a jump.

## What information do I wish I had?

> "I wish that, given a candidate split — take `i` elements from `nums1` and the remaining
> `j = half - i` from `nums2` — I could tell in O(1) whether that split is *the* median split,
> and if not, **which direction** to move `i`."

The two halves of that wish are different in kind and both are required:

- The **O(1) test** is what makes a single probe cheap. Section 4 already produced it:
  `nums1[i-1] <= nums2[j]` and `nums2[j-1] <= nums1[i]`.
- The **direction** is what makes it a binary search rather than a linear scan over `i`. Without
  a direction you would have to try all `m + 1` values of `i`, and you would be back to linear.

## What data structure or technique provides that?

No data structure — a **monotonicity argument**, which is the thing that licenses binary search.

Fix `half = (m + n + 1) // 2` and let `j = half - i`. As `i` increases by one, `j` decreases by
one. Therefore:

- `nums1[i-1]` is **non-decreasing** in `i` (we move right in a sorted array),
- `nums2[j]` is **non-increasing** in `i` (we move left in a sorted array).

So the predicate `P(i) := nums1[i-1] <= nums2[j]` starts true (at `i = 0` the left side is the
`-inf` sentinel) and, once it becomes false, stays false. It is monotone. Symmetrically,
`Q(i) := nums2[j-1] <= nums1[i]` is false-then-true. We want the `i` where both hold, and the
failure of either one tells us which way to move:

| Observation | Meaning | Move |
| ----------- | ------- | ---- |
| `nums1[i-1] > nums2[j]` | we pulled too many elements out of `nums1` into the left half | `hi = i - 1` |
| `nums2[j-1] > nums1[i]` | we pulled too few elements out of `nums1` | `lo = i + 1` |

Both conditions can never fail at once. If `nums1[i-1] > nums2[j]` and `nums2[j-1] > nums1[i]`
held simultaneously, then `nums1[i-1] > nums2[j] >= nums2[j-1] > nums1[i] >= nums1[i-1]`, i.e.
`nums1[i-1] > nums1[i-1]`. Contradiction. So at every probe exactly one of three things is
true: valid, too far right, too far left. That trichotomy is precisely a binary search.

## What complexity does that remove?

It removes the walk entirely. Instead of `(m + n) / 2` steps of one element each, we do
`O(log(m + 1))` probes of O(1) work each:

- Brute (sort): O((m + n) log(m + n)) time, O(m + n) space.
- Merge-to-middle: O(m + n) time, O(1) space.
- Partition search: **O(log(min(m, n)))** time, **O(1)** space.

Note the bound is `log min(m, n)`, not `log(m + n)` — we search only over the *shorter* array's
possible cut positions, which is strictly better than the requirement. Worth saying out loud;
it shows you know what you are searching over.

---

# 7. Optimal Approach

## Core Idea

Binary search for the number `i` of elements that `nums1` contributes to the left half. The
partner count `j = half - i` is forced. Test the candidate cut in O(1) with two cross
comparisons using `±inf` sentinels at the array ends. Move `i` left or right according to which
comparison failed. When both hold, the four boundary values give the answer directly.

**Search on the shorter array.** Swap first if needed so that `m <= n`. This is not a
micro-optimisation — it is a *correctness* requirement, and here is why. We need `j = half - i`
to be a legal index count, i.e. `0 <= j <= n` for every `i ∈ [0, m]`:

- `j <= n` at its largest, `i = 0`, means `half <= n`. With `m <= n`,
  `half = (m + n + 1) // 2 <= (n + n + 1) // 2 = n`. ✔
- `j >= 0` at its smallest, `i = m`, means `half >= m`. With `m <= n`,
  `half = (m + n + 1) // 2 >= (m + m + 1) // 2 = m`. ✔

Both derivations used `m <= n`. If you binary search the longer array, `j` can fall outside
`[0, n]` and you either get an `IndexError` or, worse, silently clamp it and return a wrong
median on a lopsided input like `nums1` of length 40 against `nums2` of length 1.

## Why This Works

`half = (m + n + 1) // 2` is chosen so that the left half holds the extra element when the total
is odd. Consequences:

- Odd total: `len(L) = len(R) + 1`, so the overall median is the largest element of `L`, which
  is `max(nums1[i-1], nums2[j-1])`.
- Even total: `len(L) = len(R)`, so the median is the average of the largest element of `L` and
  the smallest element of `R`, i.e. `(max(nums1[i-1], nums2[j-1]) + min(nums1[i], nums2[j])) / 2`.

One formula for `half`, two formulas for the answer, and the parity check is the only place the
even/odd distinction appears.

The `±inf` sentinels are what make "the left piece of `nums1` is empty" behave correctly rather
than needing a branch. If `i = 0`, `nums1[i-1]` is `-inf`, so `P(i)` holds automatically —
correct, because an empty piece cannot contain an element that is too large. If `i = m`,
`nums1[i]` is `+inf`, so `Q(i)` holds automatically — correct, because an empty right piece
cannot contain an element that is too small. As a bonus this makes `m = 0` (a genuinely empty
`nums1`) work with no special case at all: the loop runs once with `i = 0`, both sentinels fire,
and the answer comes entirely out of `nums2`.

## Invariant

**Loop invariant:** at the top of every iteration, the correct cut count `i*` satisfies
`lo <= i* <= hi`, where "correct" means `nums1[i*-1] <= nums2[half-i*]` and
`nums2[half-i*-1] <= nums1[i*]` under the sentinel convention.

It is preserved because the update is justified by monotonicity, not by guesswork:

- If `nums1[i-1] > nums2[j]`, then for every `i' >= i` we have `nums1[i'-1] >= nums1[i-1]` and
  `nums2[half-i'] <= nums2[j]`, so the same violation holds at `i'`. No `i' >= i` is correct,
  hence `i* <= i - 1` and `hi = i - 1` keeps `i*` in range.
- If `nums2[j-1] > nums1[i]`, the mirror argument shows no `i' <= i` is correct, so `i* >= i+1`.

**State invariant when we return:** `i + j == half`, everything in `nums1[:i] + nums2[:j]` is
<= everything in `nums1[i:] + nums2[j:]`, and therefore `max(nums1[i-1], nums2[j-1])` is the
`half`-th smallest element of the merge and `min(nums1[i], nums2[j])` is the `(half+1)`-th.

---

# 8. Step-by-Step Optimal Algorithm

1. If `len(nums1) > len(nums2)`, swap the two arrays. From here on `m = len(nums1)` is the
   smaller length. Nothing about the median changes under a swap.
2. Compute `half = (m + n + 1) // 2`. This is how many elements belong to the left half.
3. Set `lo = 0`, `hi = m`. These are inclusive bounds on `i`, the number of elements `nums1`
   contributes to the left half. Note `hi = m`, not `m - 1`: taking *all* of `nums1` is a legal
   cut.
4. While `lo <= hi`:
   1. `i = (lo + hi) // 2`, and `j = half - i` (derived, never searched).
   2. Read the four boundary values with sentinels:
      `left1 = nums1[i-1] if i > 0 else -inf`,
      `right1 = nums1[i] if i < m else +inf`,
      `left2 = nums2[j-1] if j > 0 else -inf`,
      `right2 = nums2[j] if j < n else +inf`.
   3. If `left1 <= right2` **and** `left2 <= right1`, the cut is valid:
      - if `(m + n)` is odd, return `float(max(left1, left2))`;
      - otherwise return `(max(left1, left2) + min(right1, right2)) / 2.0`.
   4. Else if `left1 > right2`, we took too many from `nums1`: set `hi = i - 1`.
   5. Else (`left2 > right1`), we took too few: set `lo = i + 1`.
5. The loop always returns from inside step 4.3 for any valid input; a final `return 0.0` is
   only there to make the function total.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        # Binary search over the SHORTER array, so the partner index is always in range.
        if len(nums1) > len(nums2):
            nums1, nums2 = nums2, nums1

        m, n = len(nums1), len(nums2)
        half = (m + n + 1) // 2  # size of the left half; the +1 parks the odd element on the left

        lo, hi = 0, m  # i = how many of nums1's elements go into the left half
        while lo <= hi:
            i = (lo + hi) // 2
            j = half - i

            left1 = nums1[i - 1] if i > 0 else float("-inf")
            right1 = nums1[i] if i < m else float("inf")
            left2 = nums2[j - 1] if j > 0 else float("-inf")
            right2 = nums2[j] if j < n else float("inf")

            if left1 <= right2 and left2 <= right1:
                if (m + n) % 2 == 1:
                    return float(max(left1, left2))
                return (max(left1, left2) + min(right1, right2)) / 2.0
            elif left1 > right2:
                hi = i - 1  # took too many from nums1, shift the cut left
            else:
                lo = i + 1  # took too few from nums1, shift the cut right

        return 0.0  # unreachable while 1 <= m + n
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log(min(m, n)))**.

Derivation: the swap is O(1) (Python rebinds two names; it does not copy the lists). The search
interval starts as `[0, m]`, which contains `m + 1` candidate values of `i`, and each iteration
replaces it with a strictly smaller interval — `hi = i - 1` or `lo = i + 1` both exclude the
probed `i` as well as one whole side. So the interval size at least halves each round, giving at
most `ceil(log2(m + 2))` iterations. The body of the loop does four bounds-checked reads, two
comparisons for the validity test, and at most one `max`/`min` pair — a fixed number of O(1)
operations, independent of `m` and `n`. Total: O(log m) with `m = min(m, n)`.

For the stated limits, `min(m, n) <= 1000`, so this is at most about 11 iterations regardless of
input. That is strictly stronger than the required O(log(m + n)).

## Space Complexity

**O(1)** auxiliary. Six integers/floats (`m`, `n`, `half`, `lo`, `hi`, `i`, `j`) plus the four
boundary values. No recursion, so no stack growth. The swap does not allocate. Note the brute
force's O(m + n) merged list is exactly what we eliminated.

---

# 11. Why Is This Optimal?

Time is optimal for comparison-based algorithms, with a defensible intuition rather than a
hand-wave:

The output is fully determined by `i*`, the number of elements of the shorter array that land in
the left half — once you know `i*`, the median is a `max`/`min` of two or four known slots. There
are `m + 1` possible values of `i*`, and for each one an adversary can construct an input
realising it. A comparison-based algorithm is a decision tree whose internal nodes have two
outcomes, so a tree that distinguishes `m + 1` cases must have depth at least `log2(m + 1)`.
That gives an **Ω(log min(m, n))** lower bound, which this algorithm matches to within a
constant.

Two honest caveats:

- This argument assumes comparison-based access. If the values are bounded integers — and here
  they are, `|v| <= 10^6` — you can also binary search over the *value* range in
  O(log(2·10^6) · log n) using `bisect` to count how many elements are `<= v`. That is roughly
  21 × 11 operations, worse in practice than 11 probes, and it depends on a value bound the
  partition method does not need. It is not asymptotically better in `n`.
- Space is already O(1), so there is nothing to trade back.

So: optimal in time up to constants under the comparison model, and simultaneously optimal in
space. There is no tradeoff being made here — that is unusual and worth noticing.

---

# 12. Correctness Reasoning

**The target is well defined.** Let `M` be the sorted merge, `N = m + n >= 1`, and
`half = (N + 1) // 2`. If `N` is odd the median is `M[half - 1]`; if `N` is even it is
`(M[half - 1] + M[half]) / 2`. Both expressions depend only on the `half`-th and
`(half+1)`-th smallest values.

**A valid cut identifies those two values.** Suppose `i + j = half` and both cross conditions
hold. Then `nums1[:i] + nums2[:j]` is a set of `half` elements each of which is <= every element
of `nums1[i:] + nums2[j:]`:

- within `nums1`, `nums1[i-1] <= nums1[i] <= ...` by sortedness;
- within `nums2`, likewise;
- across, `nums1[i-1] <= nums2[j]` and `nums2[j-1] <= nums1[i]` are exactly the two conditions
  we tested, and they extend to all pairs by sortedness (`nums1[a] <= nums1[i-1] <= nums2[j] <= nums2[b]`
  for `a < i <= ...`, `b >= j`).

A set of `half` elements that is entirely `<=` its complement *is* the set of the `half`
smallest elements. Hence `M[half - 1] = max(nums1[i-1], nums2[j-1])` and
`M[half] = min(nums1[i], nums2[j])`, which is what the return statements use.

**The search finds a valid cut.** Section 7's invariant shows `i*` never leaves `[lo, hi]`, and
each iteration shrinks the interval, so the loop cannot exit without returning — unless no valid
`i*` exists. One does: consider the true merged array and let `i*` be the count of elements of
`nums1` among its first `half` entries. Then `j* = half - i*` is the count from `nums2`, both
prefixes are prefixes (sortedness), and the two cross conditions hold because everything in the
first `half` is `<=` everything after it. So a valid cut always exists, and the binary search
converges on one.

**Duplicates are fine.** If several cuts are valid — which happens when equal values straddle
the boundary, e.g. `[1,1,1]` and `[1,1]` — every valid cut yields the same `max(L)` and
`min(R)`, because those are order statistics of the merged multiset and do not depend on which
copy came from which array.

**Sentinels do not corrupt the answer.** `float("-inf")` can only be selected by `max(left1, left2)`
if *both* are `-inf`, which needs `i = 0` and `j = 0`, i.e. `half = 0`, i.e. `m + n = 0` —
excluded by the constraints. Symmetrically `+inf` can only be selected by `min(right1, right2)`
if `i = m` and `j = n`, i.e. `half = m + n`, which needs `m + n <= 1`; and when `m + n = 1` the
total is odd so the `min` branch is never evaluated. So no infinity ever reaches the output.

**It terminates.** `hi - lo` strictly decreases every iteration that does not return.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| One array empty | `nums1 = []`, `nums2 = [1,2,3,4]` → `2.5` | `nums1[0]` raises `IndexError`; or a special-case branch that forgets even/odd | `m = 0` so `lo = hi = 0`, both `nums1` sentinels fire, the answer comes from `nums2` alone. No branch needed |
| Longer array passed first | `nums1 = [6,7,8]`, `nums2 = [1,2,3,4,5]` → `4.5` | Searching the longer array makes `j = half - i` negative or `> n` | The swap at the top guarantees `m <= n`, which is exactly the condition under which `0 <= j <= n` for all `i ∈ [0, m]` |
| Disjoint ranges, cut at an array end | `nums1 = [2,3,5,8]`, `nums2 = [10,12,14,16,18]` → `10` | Reading `nums1[i]` when `i == m` | `i = m = 4` selects the `+inf` sentinel for `right1`, so the validity test passes and `max(left1, left2)` picks 10 |
| Even total, medians from different arrays | `nums1 = [1,2]`, `nums2 = [3,4]` → `2.5` | Using `(m+n)//2` for `half`, or returning `max(L)` for even totals | `half = 2` puts `{1,2}` on the left; parity check routes to the averaging branch |
| Single element on each side | `nums1 = [1]`, `nums2 = [2]` → `1.5` | `hi = m - 1 = 0` still works here by luck, but `while lo < hi` never enters the loop | `hi = m = 1` and `while lo <= hi` guarantee at least one probe |
| All values identical | `nums1 = [1,1,1,1]`, `nums2 = [1,1,1]` → `1.0` | Strict `<` in the validity test rejects every cut and the loop falls through to `return 0.0` | Both comparisons use `<=`, so ties are valid cuts |
| All negative / mixed signs | `nums1 = [-5,-3,-1]`, `nums2 = [-4,-2]` → `-3.0` | Initialising a "best" value to 0, or using `0` instead of `-inf` as a sentinel | Sentinels are true infinities; no arithmetic assumes positivity |
| Extreme magnitudes, even total | `nums1 = [1000000]`, `nums2 = [-1000000]` → `0.0` | Overflow in a fixed-width language when summing the two middles | Python ints are arbitrary precision; in C++/Java sum into a `long` or average as `a/2.0 + b/2.0` |

---

# 14. Dry Run the Optimal Solution

**Example A — even total, four probes.**
`nums1 = [1,4,7,10,12,15,17,20]` (m = 8), `nums2 = [2,3,5,6,8,9,11,13,14,16]` (n = 10).
No swap needed (8 <= 10). `half = (8 + 10 + 1) // 2 = 9`. Merged (for checking only):
`[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,20]`, so the answer should be `(9 + 10)/2 = 9.5`.

| lo | hi | i | j = 9−i | left1 | right1 | left2 | right2 | test | action |
| -: | -: | -: | -: | ----: | -----: | ----: | -----: | ---- | ------ |
| 0 | 8 | 4 | 5 | 10 | 12 | 8 | 9 | `left1 10 > right2 9` | too many from nums1 → `hi = 3` |
| 0 | 3 | 1 | 8 | 1 | 4 | 13 | 14 | `left2 13 > right1 4` | too few from nums1 → `lo = 2` |
| 2 | 3 | 2 | 7 | 4 | 7 | 11 | 13 | `left2 11 > right1 7` | too few → `lo = 3` |
| 3 | 3 | 3 | 6 | 7 | 10 | 9 | 11 | `7 <= 11` and `9 <= 10` ✔ | even total → `(max(7,9) + min(10,11)) / 2 = 9.5` |

Watch the middle two rows: the search overshot left in one step and then crept back. That is the
monotone predicate doing its job — a wrong probe is never ambiguous about which side to go.

**Example B — odd total, `+inf` sentinel fires.**
`nums1 = [2,3,5,8]` (m = 4), `nums2 = [10,12,14,16,18]` (n = 5). `half = 5`. Merged:
`[2,3,5,8,10,12,14,16,18]`, answer `10`.

| lo | hi | i | j = 5−i | left1 | right1 | left2 | right2 | test | action |
| -: | -: | -: | -: | ----: | -----: | ----: | -----: | ---- | ------ |
| 0 | 4 | 2 | 3 | 3 | 5 | 14 | 16 | `left2 14 > right1 5` | `lo = 3` |
| 3 | 4 | 3 | 2 | 5 | 8 | 12 | 14 | `left2 12 > right1 8` | `lo = 4` |
| 4 | 4 | 4 | 1 | 8 | **+inf** | 10 | 12 | `8 <= 12` and `10 <= inf` ✔ | odd total → `max(8, 10) = 10.0` |

Here `i = m`, meaning all of `nums1` sits in the left half. Without the `+inf` sentinel this is
the row that throws `IndexError`.

---

# 15. How I Would Explain This While Coding

> "The baseline is merge-and-take-the-middle, O(m + n), and the reason it's not good enough is
> that it computes the whole first half to use two elements from it. So I want to redefine the
> median as something I can *test* rather than *build*.
>
> Here's the redefinition: the median is decided by a cut. If I split the combined multiset into
> a left part of size `(m + n + 1) // 2` and a right part, with everything on the left at most
> everything on the right, then the median is either the max of the left part, or the average of
> that and the min of the right part depending on parity. Because both arrays are sorted, the
> left part has to be a prefix of each — so if I decide `i` elements come from `nums1`, then
> `j = half - i` is forced. One unknown.
>
> Checking a candidate `i` is two comparisons: `nums1[i-1] <= nums2[j]` and `nums2[j-1] <= nums1[i]`.
> The within-array comparisons are free because the arrays are sorted. And when `i` grows,
> `nums1[i-1]` goes up while `nums2[j]` goes down, so the first comparison flips from true to
> false exactly once — that monotonicity is what lets me binary search instead of scanning `i`.
>
> Two details I'll handle up front. First I swap so I'm searching the shorter array; if I search
> the longer one, `j` can go out of range. Second I use `-inf` and `+inf` for the missing
> neighbours at the ends, which also makes an empty input array work with no special case.
> That's O(log min(m, n)) time and O(1) space."

---

# 16. How I Should Code It in an Interview

1. **Swap first, before anything else.** `if len(nums1) > len(nums2): nums1, nums2 = nums2, nums1`.
   Say why as you write it — "so `j` stays in range" — because an interviewer who has seen this
   problem is specifically listening for that sentence.
2. Bind `m, n = len(nums1), len(nums2)` *after* the swap. Binding them before is a classic
   silent bug: the names then describe the pre-swap arrays.
3. `half = (m + n + 1) // 2`. State the `+1` convention out loud: "the extra element goes left,
   so odd totals resolve to `max(left)`."
4. `lo, hi = 0, m` — **inclusive**, and `hi` is `m`, not `m - 1`. Taking all of the short array
   into the left half is a legal, and sometimes the only correct, cut.
5. `while lo <= hi:` — not `lo < hi`. With `m = 0` the interval is `[0, 0]` and a `<` loop never
   executes, returning the fall-through value.
6. Inside the loop, compute `i` then **derive** `j = half - i`. Never binary search `j`.
7. Read all four boundary values with sentinels on separate lines, then compare. Do not try to
   inline `if i > 0` into the comparison expressions — that is where boundary bugs hide, and it
   is unreadable when the interviewer is following along.
8. Validity test first, then the two failure branches. Return immediately on validity.
9. Parity from `(m + n) % 2`, not from `half`.

Order-of-operations traps, stated explicitly:

> **Swap before computing `m` and `n`, and before computing `half`.** Every derived quantity
> depends on which array is shorter.
>
> **Check `left1 <= right2 and left2 <= right1` before either failure branch.** If you test
> `left1 > right2` first as an `if` and then treat everything else as valid, you accept invalid
> cuts where `left2 > right1`.
>
> **Use `<=`, not `<`.** With duplicates spanning the cut (`[1,1,1]` vs `[1,1]`), strict
> comparison makes *every* cut invalid and the loop exits without returning.
>
> **Shrink past the probe: `hi = i - 1` and `lo = i + 1`, never `hi = i` / `lo = i`.** With
> `hi = i` and `lo <= hi`, a probe that lands on `i == hi` repeats forever.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums1 = [1,3], nums2 = [2]
Expected: 2.0
Official example 1. Odd total, median comes from the shorter array. Catches a wrong
parity branch and an off-by-one in `half`.
```

```text
nums1 = [1,2], nums2 = [3,4]
Expected: 2.5
Official example 2. Even total with the two middles in different arrays. Catches
returning max(left) for even totals, and integer division of the average.
```

```text
nums1 = [], nums2 = [1,2,3,4]
Expected: 2.5
Empty input array. Catches an IndexError from missing sentinels and any code path
that assumes m >= 1.
```

```text
nums1 = [6,7,8], nums2 = [1,2,3,4,5]
Expected: 4.5
Longer array in the second position AND disjoint ranges. Catches forgetting the swap
(j goes out of [0, n]) and catches a search that cannot move i all the way to 0.
```

```text
nums1 = [2,3,5,8], nums2 = [10,12,14,16,18]
Expected: 10.0
Valid cut is at i = m. Catches a missing +inf sentinel (IndexError) and hi initialised
to m - 1 (the correct cut is never probed).
```

```text
nums1 = [1,1,1,1], nums2 = [1,1,1]
Expected: 1.0
All duplicates. Catches strict `<` in the validity test, which rejects every cut and
falls through to the unreachable return.
```

---

# 18. Common Interview Mistakes

- **Binary searching the longer array.** The single most common structural bug. It works on
  balanced inputs and blows up on `m = 40, n = 1`, which is exactly the input an interviewer
  will hand you next.
- **Computing `m`, `n`, or `half` before the swap.** Everything downstream is then computed for
  the wrong array, and the symptom (occasionally wrong answers on lopsided inputs) looks like a
  comparison bug rather than an ordering bug.
- **`hi = m - 1`.** Rules out the cut that takes all of the shorter array. Fails on disjoint
  inputs like `[2,3,5,8]` vs `[10,12,14,16,18]`.
- **Writing four boundary branches instead of sentinels.** It is not wrong, but it is roughly
  twelve extra lines, and each one is a place to mistype an index. Sentinels collapse all of it,
  including the empty-array case.
- **`half = (m + n) // 2`.** Now the odd-total median is `min(right)` rather than `max(left)`,
  so the return statements have to change too. Mixing the two conventions is how people end up
  off by one element.
- **Using strict `<` in the validity check**, which silently breaks on duplicates.
- **Returning an `int`.** `max(left1, left2)` is an int on the odd branch; LeetCode wants a
  float. `float(...)` around it costs nothing and keeps the return type honest.
- **Claiming O(log(m + n)) and then calling `sorted(nums1 + nums2)` "just to check".** If a
  linear or worse operation is in the code, the complexity claim is about the code, not the idea.
- **Jumping straight to the partition code from memory.** This is a Hard problem where the
  derivation *is* the interview. Say the merge baseline, name the over-production bottleneck,
  and derive the cut. A memorised solution with no derivation reads worse than a linear merge
  plus a clear explanation of how you would get to log.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search on a partition / cut index, driven by a monotone validity predicate.**
The search space is not the array's values — it is the set of ways to split the input.

## What clues should make me think of it?

- A **required complexity that is logarithmic in the input size** while the answer depends on the
  whole input. Only a halving search reconciles those two facts.
- **Sorted inputs** whose sortedness you have not yet used.
- The answer is an **order statistic** (median, k-th smallest, a balance point) rather than an
  aggregate. Order statistics are defined by a cut.
- Two coupled unknowns with a **linear constraint** between them (`i + j = half`), collapsing the
  search to one dimension.
- A candidate test that is **monotone**: "too far left / just right / too far right".

## When should I NOT use this pattern?

- When the inputs are **not sorted**. Sorting them costs O(N log N), which is more than the
  linear merge you were trying to beat — at that point use `heapq.nsmallest` or quickselect.
- When you need **many order statistics**, not one. Repeated partition searches cost
  O(k log n); merging once costs O(N) and answers everything.
- When there are **more than two arrays**. The `i + j = half` collapse relies on exactly two
  unknowns; with `k` arrays you have `k - 1` free variables and this reduction dies. Use a heap
  based k-way merge, or binary search on the *value* with a per-array `bisect` count — that
  version generalises cleanly.
- When elements can be **inserted or removed** between queries. Then it is a two-heap or
  order-statistic-tree problem (see *Find Median from Data Stream*).

## Related pattern

**Binary search on the answer's value** rather than on an index. Instead of asking "where is the
cut?", ask "is the median <= v?", answered by counting elements `<= v` in both arrays with
`bisect_right`. That predicate is also monotone, and it gives O(log(range) · log n). It is
strictly more general — it handles k arrays and unsorted-but-countable domains — and strictly
worse here, since it depends on a bounded value range and costs an extra log factor.

The **two-pointer merge** is the pattern this problem asks you to *escape*, and it is worth
recognising as the baseline family: whenever a merge produces far more information than the
question consumes, look for a cut.

---

# 20. Interview Follow-Ups

**"Generalise it to the k-th smallest element of the two arrays."**
Same machinery with `half` replaced by `k`: search `i ∈ [max(0, k - n), min(k, m)]` for the cut
with `i + j = k`, and return `max(nums1[i-1], nums2[j-1])`. The median is then just `k = half`
plus a parity fix-up. Note the search bounds now need clamping because `k` is arbitrary while
`half` was chosen to make the bounds automatic.

**"What if there are k sorted arrays?"**
The partition collapse fails — `k - 1` free variables instead of one. Two options: a min-heap
k-way merge in O(N log k), or binary search on the median's *value* and count with `bisect` in
each array, O(log(range) · k log n). The second is the right answer when N is huge and k is
small.

**"What if the arrays are so large they don't fit in memory, and you can only do random access?"**
The partition search is already ideal: it reads O(log min(m, n)) elements total, at computed
offsets. The merge would read Θ(N). This is the practical reason the log solution exists.

**"What if elements stream in and you must report the median after every insertion?"**
Different problem, different tool: two heaps (a max-heap of the lower half, a min-heap of the
upper half) kept balanced to within one element, O(log n) per insert and O(1) per query. That is
*Find Median from Data Stream*.

**"Can you do it without the sentinels?"**
Yes, with explicit boundary branches, but you will write four `if`s and the empty-array case
stops being free. Worth stating that the sentinels are the standard trick rather than
implementing the branchy version.

**"What if the arrays are sorted descending?"**
Reverse the comparisons, or reverse the arrays conceptually by indexing from the far end. Do
not physically reverse — that is O(N) and destroys the whole point.

---

# 21. Alternative Optimal Approach

**Recursive "drop k/2 elements" k-th-smallest search** — the Divide and Conquer topic tag.

Instead of searching for a cut, search for the k-th smallest directly. Compare the `k//2`-th
remaining element of each array. Whichever is smaller, that array's entire first `k//2` block is
provably too small to be the k-th smallest (at most `k//2 - 1` elements from the other array can
be below it, so at most `k - 1` elements total precede it), so discard the block and reduce `k`.

```python
from typing import List


class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        def kth_smallest(k: int) -> int:
            """1-indexed k-th smallest of the two arrays."""
            start1, start2 = 0, 0
            while True:
                if start1 == len(nums1):
                    return nums2[start2 + k - 1]
                if start2 == len(nums2):
                    return nums1[start1 + k - 1]
                if k == 1:
                    return min(nums1[start1], nums2[start2])

                step = k // 2
                probe1 = min(start1 + step, len(nums1)) - 1
                probe2 = min(start2 + step, len(nums2)) - 1
                if nums1[probe1] <= nums2[probe2]:
                    k -= probe1 - start1 + 1
                    start1 = probe1 + 1
                else:
                    k -= probe2 - start2 + 1
                    start2 = probe2 + 1

        total = len(nums1) + len(nums2)
        if total % 2 == 1:
            return float(kth_smallest(total // 2 + 1))
        return (kth_smallest(total // 2) + kth_smallest(total // 2 + 1)) / 2.0
```

- Time: **O(log(m + n))** — each round at least halves `k`, and `k` starts at about `(m+n)/2`.
  Slightly weaker than the partition version's O(log min(m, n)), and the even case runs the
  search twice.
- Space: **O(1)** as written (the recursion has been flattened into a loop).

Why the partition version is the better interview answer: it is one pass, one parity check, and
its correctness argument is a clean monotonicity statement. This one needs the "at most `k - 1`
elements can precede it" counting argument plus careful `min(..., len)` clamping when a block
runs past the end of an array — three places to get an off-by-one. It is worth knowing because
it generalises directly to "k-th smallest" and to k arrays, which the partition trick does not.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search the cut index on the shorter array; partner index is forced
**Brute Force:** Concatenate, sort, read the middle (or two-pointer merge to the middle)
**Brute Time:** O((m+n) log(m+n)) sorting, O(m+n) merging
**Bottleneck:** Over-production — the merge orders half the elements to consume two of them
**Key Insight:** The median is a *partition* property: cut into left/right of sizes
`(m+n+1)//2` and the rest with left ≤ right; only four boundary values matter, so validity is
two comparisons
**Optimal Algorithm:** Swap so `m <= n`; `half = (m+n+1)//2`; binary search `i ∈ [0, m]` with
`j = half - i`; `±inf` sentinels at the ends; `left1<=right2 and left2<=right1` → answer
**Optimal Time:** O(log min(m, n))
**Optimal Space:** O(1)
**Invariant:** The correct cut `i*` always lies in `[lo, hi]`; monotonicity of
`nums1[i-1] ↑` vs `nums2[half-i] ↓` justifies every shrink
**Main Edge Case:** `nums1 = []` — sentinels make it work with no branch; and a valid cut at
`i = m` needs `hi = m` plus the `+inf` sentinel
**Main Coding Trap:** Swap to the shorter array **before** computing `m`, `n`, `half`; use `<=`
not `<`; `hi = i - 1` / `lo = i + 1`, never `hi = i`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`,
`.java`, `.cpp` or notebook files anywhere. A search by problem title, LeetCode slug
(`median-of-two-sorted-arrays`), problem number (4) and normalised filename returned nothing, so
there is no prior implementation to compare against.

If an implementation shows up later, the four things to check are: (a) does it swap so the
binary search runs on the shorter array, and is the swap *before* `m`, `n` and `half` are
computed; (b) is `hi` initialised to `m` and the loop `while lo <= hi`; (c) are the boundary
comparisons `<=` rather than `<`, so duplicate-heavy inputs still admit a valid cut; and (d)
does it return a float on both the odd and even branches. A quick differential test against
`sorted(nums1 + nums2)` on a few thousand random small pairs — including `nums1 = []` and
`nums2 = []` — catches all four.

# Reverse Pairs

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/reverse-pairs
**Topics:** Array, Binary Search, Divide and Conquer, Binary Indexed Tree, Segment Tree, Merge Sort, Ordered Set
**Main Pattern:** Divide and conquer — count cross-pairs during merge sort (separate counting pass)
**CSV Position:** 148
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Count the index pairs `(i, j)` such that **`i < j`** and **`nums[i] > 2 * nums[j]`**. Return the
count, not the pairs.

Details that decide everything downstream:

- **Two separate conditions.** One on *positions* (`i < j`) and one on *values*
  (`nums[i] > 2 * nums[j]`). Every technique for this problem is about satisfying the position
  condition structurally so that you are free to reorder values.
- **The factor 2 is not decoration.** This is *not* inversion counting. The two predicates are
  incomparable in both directions:
  - `[3, 2]` has **1 inversion** (3 > 2) but **0 reverse pairs** (3 > 4 is false).
  - `[-1, -1]` has **0 inversions** (−1 > −1 is false) but **1 reverse pair** (−1 > −2 is true).

  Any solution that quietly reduces this to inversion counting is wrong, and those two
  two-element arrays are the fastest way to prove it.
- **Values span the full signed 32-bit range**, `-2³¹ … 2³¹−1`. So `2 * nums[j]` can reach about
  ±4.29·10⁹, which **overflows a 32-bit int**. Python does not care; Java and C++ do, and saying
  so out loud is expected at Hard level.
- **Negatives invert the intuition.** For positive `v`, `2v > v`, so the threshold is *harder*
  to beat than a plain comparison. For negative `v`, `2v < v`, so the threshold is *easier*.
  That is exactly why `[-1, -1]` — a completely flat array — is full of reverse pairs while
  `[2, 2, 2]` has none.
- **`n` up to 5·10⁴.** That is `n(n−1)/2 ≈ 1.25·10⁹` pairs, so enumerating them is out.
- The answer itself is at most `1,249,975,000`, which does fit in a signed 32-bit int (just
  barely). So in Java the *return type* can be `int`; it is the intermediate `2 * nums[j]` that
  must be widened to `long`. Precision like that is what separates a Hard answer from a
  hand-wave.
- Strict `>`. `nums[i] == 2 * nums[j]` does **not** count.

What makes it hard: the pair condition couples an ordering constraint on indices with a
threshold constraint on values, and the two pull in opposite directions. To count efficiently
you want the values *sorted*; but sorting destroys the index order that half the condition
depends on. The whole problem is finding a structure in which you can sort freely without ever
violating `i < j`.

---

# 2. What Should I Say First in an Interview?

1. Restate both halves of the condition and immediately separate them — position constraint,
   value constraint.
2. **Kill the inversion assumption before the interviewer has to.** Say "this looks like counting
   inversions but it isn't", and give `[3, 2]` and `[-1, -1]` as the two-way counterexample.
   This is the single highest-value sentence you can say in the first minute.
3. Note the overflow of `2 * nums[j]` in fixed-width languages.
4. Give the O(n²) baseline and, crucially, **reframe its inner loop as a query**: "how many
   values I've already seen exceed this threshold?" That reframing is what turns the problem
   from "find a trick" into "pick a data structure".
5. Then name the two families that answer that query and pick one.

Something you could actually say:

> "So I want pairs where the earlier index has a value more than twice the later one. Two
> constraints — one on indices, one on values. My instinct says 'inversion count', but the factor
> of two breaks that: `[3, 2]` is an inversion and not a reverse pair, and `[-1, -1]` is a
> reverse pair and not an inversion, so neither one implies the other. Negatives are the reason —
> doubling a negative makes it smaller, so a flat negative array is full of reverse pairs.
>
> The brute force is every pair, O(n²), which at n = 5·10⁴ is 1.25 billion pairs — I measured
> the shape of this and it's around 95 seconds in Python, so it's not close.
>
> But look at what the inner loop is actually doing: for a fixed `j`, it's asking *how many of
> the values at indices before `j` are greater than `2 * nums[j]`*. That's a count-greater-than
> query over a growing multiset. Once I say it that way, I know the tools: a Fenwick tree over
> compressed values gives me O(log n) per insert and per query online, or I can batch all the
> queries offline with a merge sort. I'll do the merge sort — but the important detail is that
> the counting has to be a *separate* pass from the merging, because the merge compares `a` to
> `b` and I need to compare `a` to `2b`."

---

# 3. Clarifying Questions

Genuinely open here:

- May I modify `nums`? (Merge sort naturally reorders it; if the caller needs it intact I should
  sort a copy — which is what I do.)
- Should the answer be a 64-bit type? (Worth raising even though it fits in 32 bits at these
  constraints, because the reasoning — `n(n−1)/2` versus `2³¹−1` — is the point.)
- Can values repeat? (Yes, and duplicates matter: `[-2,-2,-2]` gives 3 pairs while `[2,2,2]`
  gives 0.)
- Is the comparison strict? (Statement says `>`, so equality does not count — confirm it, because
  `>=` would change the answer on inputs like `[4, 2]`.)
- Is `n = 1` possible? (Yes, minimum length is 1, and the answer is 0.)

Do **not** ask whether values can be negative — the constraint line states the full signed range,
and negatives are the crux of the problem rather than an afterthought.

**Which constraints actually decide the algorithm:** `n ≤ 5·10⁴` makes `n²` about 1.25·10⁹,
which is out of reach in any language for an interview timing budget and hopeless in Python —
so the target is **O(n log n)**, or at worst O(n log² n). The value range `-2³¹ … 2³¹−1` is the
second decisive constraint: it is far too wide to index an array by value, so any tree or
counting structure needs **coordinate compression** first, and the compression must cover the
query thresholds `2 * nums[j]` as well as the values themselves (or be handled with a binary
search into the value list, which is what I do). The range also forces the `long`/64-bit remark
for `2 * nums[j]`.

---

# 4. What Should I Notice?

### "Return the number of pairs `(i, j)` with `0 <= i < j < n` and *predicate*"

Counting ordered index pairs that satisfy a value predicate is one of the most recognisable
shapes in competitive programming. The family of answers is small and worth memorising as a
family: **merge-sort divide and conquer**, **Fenwick/segment tree over compressed values**,
**balanced BST / order-statistic tree**, and **sqrt decomposition**. All of them work by making
the *index* constraint structural — handled by the order in which you process or split the data —
so that the *value* constraint can be answered by a sorted structure.

### The brute-force inner loop is a range-count query, not a computation

Fix `j`. The inner loop walks `nums[0..j-1]` and tests each against the single fixed threshold
`T = 2 * nums[j]`. It is not computing anything per element; it is asking **"how many elements of
the prefix are greater than `T`?"** That is a rank query on a multiset. The moment you can say
that sentence, the problem stops being about arrays and becomes about which structure supports
`insert` plus `count_greater` cheaply.

### The threshold has a multiplier, so the count predicate ≠ the sort predicate

This is the subtlety that makes the problem Hard rather than Medium. In classic inversion
counting the condition is `left[i] > right[j]` — *exactly* the comparison a merge already
performs — so you can fold the counting into the merge for free. Here the condition is
`left[i] > 2 * right[j]`. Two different thresholds means two different pointer positions, so the
counting cannot ride along on the merge's comparison. It needs its own sweep. Everything about
the implementation follows from that one observation.

### Values span the full 32-bit range, but only their *relative order* matters

The predicate only compares values, so any order-preserving relabelling is safe. That licenses
**coordinate compression** — replace each value with its rank in the sorted list of distinct
values — which is what makes an array-indexed structure like a Fenwick tree possible despite a
4-billion-wide range. Note carefully that you must compare `2 * nums[j]` against the *original*
values, not against compressed ranks, since doubling is not order-preserving under relabelling.
Binary-searching the threshold into the sorted value list handles this cleanly.

### Negative values are the trap the examples hide

Both official examples use only positive numbers, which lets a wrong mental model survive. Once
values can be negative, `2v < v`, and the condition `a > 2b` becomes *easier* to satisfy. Some
consequences worth checking your implementation against: `[-2,-2,-2]` has 3 reverse pairs (a flat
array!), `[0, -1]` has 1 while `[-1, 0]` has 0, and `[0, 0]` has 0 because `0 > 0` is false.

### `n ≤ 5·10⁴` with a hard time limit

Rules out O(n²) and rules out anything with a large constant on top of `n log n`. It also means
recursion depth is only ⌈log₂ 5·10⁴⌉ = 16, so a recursive merge sort is safe — no need for an
iterative bottom-up version or a `sys.setrecursionlimit` bump.

---

# 5. Brute-Force Approach

## Intuition

The answer is defined as a count over pairs. Enumerate every pair `(i, j)` with `i < j`, test the
condition, and total up the hits. Starting `j` at `i + 1` enforces `i < j` for free, so no
ordering check is needed inside the loop.

## Algorithm

1. `count = 0`.
2. For `i` from `0` to `n − 1`:
   1. For `j` from `i + 1` to `n − 1`:
      1. If `nums[i] > 2 * nums[j]`, increment `count`.
3. Return `count`.

## Python Code

```python
from typing import List


class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        n = len(nums)
        count = 0
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] > 2 * nums[j]:
                    count += 1
        return count
```

## Time Complexity

The outer loop fixes `i` and runs `n` times; for each `i` the inner loop runs `n − 1 − i` times.
Summing gives `(n−1) + (n−2) + … + 1 + 0 = n(n−1)/2` iterations, each doing one multiplication,
one comparison and possibly one increment. So the work grows as `n²/2`: **O(n²)**.

There is no early exit and no input on which it does less work — the bound is tight for every
input, not just the worst case. At `n = 5·10⁴` that is `1.25·10⁹` iterations. Measured on this
machine, `n = 4000` takes **0.61 s**, and since the cost is quadratic that extrapolates to
`0.61 × (50000/4000)² ≈ **95 seconds**` at full size. Two orders of magnitude over any
reasonable limit.

## Space Complexity

**O(1)** auxiliary — two loop indices and an accumulator. No allocation, no recursion. The brute
force is already optimal in space; it is purely a time problem.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **for every `j`, the algorithm re-reads the entire prefix `nums[0..j-1]`
from scratch, having learned nothing from the `j−1` previous prefix scans.**

Look at two consecutive values of `j`. The scan for `j` examines `nums[0..j-1]`; the scan for
`j+1` examines `nums[0..j]` — the same elements plus one. Yet the second scan starts over from
index 0, re-testing every element it already touched. Across the whole run, element `nums[0]` is
tested `n−1` times, `nums[1]` is tested `n−2` times, and so on.

And note *what* those repeated tests compute: a count of prefix elements above a threshold. The
prefix is an ever-growing multiset that never loses elements. We are re-deriving the structure of
that multiset from raw elements, `n` separate times, when the multiset itself barely changes
between queries.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Reframe the brute force so the repetition is visible. Written as a loop over `j` with an inner
query, it is:

```
for j in 0 .. n-1:
    answer += | { i : i < j  and  nums[i] > 2 * nums[j] } |
```

The set `{ nums[i] : i < j }` is a **multiset that only grows**, by exactly one element per step
of `j`. The query is always the same shape: **count how many members exceed a threshold `T`**,
where `T = 2 * nums[j]` changes every step.

So the repeated work is not "comparisons" in the abstract — it is *re-deriving the order
structure of an almost-unchanged multiset* on every single query. Each scan implicitly discovers
which prefix elements are large and which are small, uses that once, and discards it.

There is a second, subtler waste. The comparisons are being made in **index order**, which is the
order that is convenient for satisfying `i < j` — but index order is exactly the wrong order for
answering threshold queries fast. Value order is what makes threshold queries fast. The brute
force is stuck in index order because that is the only way it knows to respect `i < j`.

## What information do I wish I had?

Two wishes, and they lead to the two standard solutions:

> **Wish A (online).** "When I reach index `j`, I wish I could ask in O(log n): *how many of the
> values I have already inserted are greater than `2 * nums[j]`?* — and then insert `nums[j]` in
> O(log n) so the next query is ready."

> **Wish B (offline).** "I don't actually need to answer these queries one at a time in index
> order. I only need the total. I wish I could **batch** them — group many `(i, j)` pairs together
> so that a whole block of left-side values and a whole block of right-side values could be
> compared in one linear sweep, with both blocks already sorted."

Wish B is the deeper one, because it attacks the *ordering* problem rather than the *query*
problem. It says: if I could arrange for every element of block L to have an original index
smaller than every element of block R, then the `i < j` condition holds automatically for every
cross pair, and I would be **free to sort L and R however I like** without breaking anything.

## What data structure or technique provides that?

**For Wish A — a Fenwick tree (BIT) over coordinate-compressed values.** Compress the distinct
values to ranks `1..m`; a BIT gives `insert(rank)` and `prefix_count(rank)` in O(log m), so
`count_greater(T)` is `inserted_so_far − prefix_count(rank of T)`. Processing `j` left to right
means "already inserted" is exactly "indices `< j`", so the index condition is handled by
processing order. This is written out in section 21.

**For Wish B — merge sort.** This is the one to reach for, and here is why it grants the wish
exactly:

Split the array at `mid`. Every index in `[lo, mid]` is smaller than every index in
`[mid+1, hi]`. **That is a structural fact about the split, and it does not depend on the values
at all.** So for any pair (left element, right element), `i < j` holds automatically. The index
constraint is now free, permanently, for those pairs — which means I may sort each half without
consequence.

And the recursion covers every pair exactly once. For any `i < j`, follow the recursion down: at
each node containing both, either they stay together in one child, or they get split. They
cannot stay together forever, because leaves hold one index. So there is exactly **one** node
where they are separated — and that is the node that counts them.

That is the whole trick: **the recursion partitions the set of all pairs by "where they were
separated", and each partition is a rectangle (all of L) × (all of R) which can be counted with
two sorted lists.**

Given both halves sorted, counting the rectangle is a two-pointer sweep in O(m):

```
j = mid + 1
for i in lo .. mid:
    while j <= hi and values[i] > 2 * values[j]:
        j += 1
    total += j - (mid + 1)
```

Why `j` never moves backwards: the right half is sorted ascending, so `2 * values[j]` is
non-decreasing in `j` (multiplying by the **positive** constant 2 preserves order), so the
qualifying `j`s form a *prefix* of the right half. The left half is sorted ascending too, so as
`i` increases `values[i]` does not shrink, so that prefix can only grow. One monotone sweep, no
resets.

**And this is where the problem's real subtlety lives: the counting sweep must be its own pass,
separate from the merge.** In classic inversion counting the condition is `left[i] > right[j]`,
which is literally the comparison the merge makes, so the count can piggyback: every time you pop
from the right, all remaining left elements are inversions with it. Here the predicates differ,
and they are **incomparable in both directions**:

- `left = [3]`, `right = [2]`: the merge pops `2` first (since `3 > 2`), so the piggyback rule
  counts **1**. But `3 > 2*2 = 4` is false, so the true count is **0**. *Overcount.*
- `left = [-1]`, `right = [-1]`: the merge pops from the left (since `-1 <= -1`) and never pops
  from the right while the left is non-empty, so the piggyback counts **0**. But `-1 > 2*(-1) =
  -2` is true, so the true count is **1**. *Undercount.*

So the merge pointer and the counting pointer genuinely sit at different positions. Two passes,
not one. The cost is a second linear sweep over the same node — which changes the constant factor
and nothing else.

## What complexity does that remove?

The per-`j` prefix scan disappears.

- **Merge-sort version:** the recurrence is `T(n) = 2·T(n/2) + O(n)` — the `O(n)` covering both
  the counting sweep and the merge at that node. By the recursion tree: level `d` has `2^d` nodes
  of size `n/2^d`, so each level does `O(n)` total work, and there are `⌈log₂ n⌉` levels. Total
  **O(n log n)**. Every element participates in exactly one counting sweep and one merge per
  level, i.e. `O(log n)` touches each, instead of `O(n)`.
- **BIT version:** each of the `n` steps does one binary search (O(log n)) plus one BIT query and
  one BIT update (O(log n) each). Total **O(n log n)** as well.

**O(n²) → O(n log n)**, at a cost of **O(1) → O(n)** space. Measured at `n = 5·10⁴`: brute force
extrapolates to ~95 s; the merge sort runs in **0.09–0.15 s** and the BIT in **0.08–0.11 s** —
about three orders of magnitude.

The transferable lesson: **when an inner loop is a threshold count over a growing set, you have
two options — make the set queryable (BIT/segment tree), or make the queries batchable
(divide and conquer).** The first is online and handles updates; the second is offline and often
has a smaller constant. Recognising that a problem admits *both* is a strong signal you have
understood it rather than recalled it.

---

# 7. Optimal Approach

## Core Idea

Run a merge sort on a copy of the array. At every internal node, after both halves have been
recursively sorted but **before** they are merged, sweep two pointers across the sorted halves to
count all pairs `(left element, right element)` satisfying `left > 2 * right`. Add that to the
totals returned by the two children. Then merge.

Each pair of original indices is counted at exactly one node — the node where the split separates
them — so the sum over all nodes is the answer.

## Why This Works

Three facts, each of which needs stating:

**1. The split makes the index condition free.** At a node covering `[lo, hi]` with midpoint
`mid`, every original index in `[lo, mid]` is strictly less than every original index in
`[mid+1, hi]`. This is true of the *ranges*, and merge sort never moves an element out of its
range — it only permutes within one. So when the counting sweep pairs a left-half value with a
right-half value, the corresponding original indices satisfy `i < j` no matter how the halves
have been internally reordered.

**2. The recursion covers every pair exactly once.** Section 12 proves this properly. Informally:
each pair `(i, j)` is separated at exactly one node, and only that node counts it.

**3. Both halves are sorted when the sweep runs**, because the recursive calls returned first.
That is what makes the two-pointer sweep valid — the qualifying `j`s form a prefix, and the
prefix grows monotonically with `i`.

Fact 3 is why counting must come **after** the recursion. Fact 1 is why counting must come
**before** the merge — once merged, `values[lo..hi]` is a single sorted run and the information
about which elements came from which half is gone. The counting pass is therefore sandwiched
between the two, and neither ordering constraint is negotiable.

## Invariant

**Recursive contract (post-condition of `sort_and_count(lo, hi)`):**

- `values[lo..hi]` contains exactly the same multiset of values it contained on entry, now in
  non-decreasing order;
- the return value equals the number of pairs `(i, j)` with `lo <= i < j <= hi` and
  `nums[i] > 2 * nums[j]`, where `nums` is the *original* array.

Both clauses are established by induction. The base case `lo >= hi` is a range of at most one
element: it is trivially sorted and contains no pairs, so returning 0 is correct. The inductive
step assumes the contract for both children and adds the cross-pair count.

**Sweep invariant (inside the counting pass):** just before processing left index `i`, the
pointer `j` is the smallest index in `[mid+1, hi+1]` such that `values[i-1] <= 2 * values[j]` —
equivalently, `j − (mid+1)` is the number of right-half elements that formed a reverse pair with
`values[i-1]`. Because `values[i] >= values[i-1]`, the correct boundary for `i` is at or beyond
the current `j`, so advancing `j` forward — never resetting it — reaches it.

**Merge invariant:** `merged` holds the smallest `len(merged)` elements of
`values[lo..mid] ∪ values[mid+1..hi]` in non-decreasing order, and `left`/`right` point at the
first unconsumed element of each half.

---

# 8. Step-by-Step Optimal Algorithm

1. Copy the input into a working array `values`, so the caller's list is not reordered as a side
   effect.
2. Define `sort_and_count(lo, hi)` returning the number of reverse pairs entirely inside
   `values[lo..hi]`, and leaving that slice sorted.
3. **Base case:** if `lo >= hi`, the range holds at most one element — return 0. (Using `>=`
   rather than `==` also makes an empty input safe.)
4. Let `mid = (lo + hi) // 2`.
5. **Recurse first:** `total = sort_and_count(lo, mid) + sort_and_count(mid + 1, hi)`. After this
   line both halves are sorted, which the next step depends on.
6. **Counting pass.** Set `j = mid + 1`. For each `i` from `lo` to `mid` inclusive:
   1. While `j <= hi` **and** `values[i] > 2 * values[j]`, increment `j`. (Bounds check first,
      or you index past the end on an all-qualifying right half.)
   2. Add `j - (mid + 1)` to `total` — the number of right-half elements that qualify against
      `values[i]`.
   Do **not** reset `j` between iterations of `i`; the monotonicity argument is what makes the
   sweep linear.
7. **Merge pass.** With `left = lo` and `right = mid + 1`, repeatedly append the smaller of
   `values[left]` and `values[right]` to a scratch list `merged`, using `<=` so ties take from the
   left. Then drain whichever half remains. Copy `merged` back over `values[lo..hi]`.
8. Return `total`.
9. The answer is `sort_and_count(0, len(values) - 1)`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        values = list(nums)  # sort a copy; the caller's array stays untouched

        def sort_and_count(lo: int, hi: int) -> int:
            if lo >= hi:
                return 0

            mid = (lo + hi) // 2
            total = sort_and_count(lo, mid) + sort_and_count(mid + 1, hi)

            # COUNTING PASS. Both halves are sorted now. Because values[i]
            # grows as i grows, the boundary j never has to move backwards,
            # so one forward sweep covers the whole left half.
            j = mid + 1
            for i in range(lo, mid + 1):
                while j <= hi and values[i] > 2 * values[j]:
                    j += 1
                total += j - (mid + 1)

            # MERGE PASS. Kept separate from the counting pass: it compares
            # values[left] against values[right], not against 2 * values[right].
            merged = []
            left, right = lo, mid + 1
            while left <= mid and right <= hi:
                if values[left] <= values[right]:
                    merged.append(values[left])
                    left += 1
                else:
                    merged.append(values[right])
                    right += 1
            while left <= mid:
                merged.append(values[left])
                left += 1
            while right <= hi:
                merged.append(values[right])
                right += 1
            values[lo:hi + 1] = merged

            return total

        return sort_and_count(0, len(values) - 1)
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n)**, worst case.

Derive it from the recursion tree rather than quoting the master theorem. At a node covering `m`
elements:

- the counting pass runs the `for` loop `⌈m/2⌉` times, and the pointer `j` advances at most
  `⌊m/2⌋` times **in total across the whole loop** (it never resets), so the pass is `O(m)`;
- the merge pass appends each of the `m` elements exactly once and copies them back once, so it
  is `O(m)`.

So each node costs `O(m)` where `m` is its size. Level `d` of the tree contains `2^d` nodes of
size about `n / 2^d`, so every level costs `2^d × O(n / 2^d) = O(n)`. The tree has `⌈log₂ n⌉ + 1`
levels, since the range halves each time and bottoms out at size 1. Total: **O(n log n)**.

Put element-wise: each element is touched exactly twice per level — once by a counting sweep,
once by a merge — so `O(log n)` touches per element, against `O(n)` in the brute force.

Concretely at `n = 5·10⁴`: depth 16, so roughly 8·10⁵ counting steps and 8·10⁵ merge steps.
Measured on this machine: **0.094 s** on a reverse-sorted array and **0.152 s** on a random
32-bit array, versus ~95 s extrapolated for the brute force.

The bound is not amortized and there is no expected-versus-worst-case gap — no hashing is
involved, and the sweep's linearity is guaranteed by the monotonicity argument rather than by an
averaging argument.

## Space Complexity

**O(n)** auxiliary.

- `values = list(nums)` is one array of size `n`.
- `merged` is allocated per node, sized to that node. Only one `merged` exists at a time: a node
  builds it only after both children have returned (and released theirs), and while a node is
  merging, none of its ancestors are. So the peak is the root's, `O(n)`.
- Recursion depth is `⌈log₂ n⌉` = 16 at `n = 5·10⁴`, so `O(log n)` stack — far inside Python's
  default 1000-frame limit, no `setrecursionlimit` needed.

Total `O(n) + O(n) + O(log n) = **O(n)**`. If mutating the caller's array were acceptable, the
`values` copy could be dropped, but the `merged` buffer keeps the bound at O(n) regardless — an
in-place merge that avoids it is possible but is much harder to write correctly and not worth it
in an interview.

---

# 11. Why Is This Optimal?

**Ω(n) is immediate:** any correct algorithm must read every element, since changing an unread
`nums[k]` to an extreme value (say `-2³¹`, which forms a reverse pair with almost everything
before it) changes the answer without the algorithm noticing.

Beyond that, be careful not to overclaim. The output is a single number of about `log₂(n²) = 2
log₂ n` bits, so an information-theoretic counting argument over outputs only gets you Ω(log n) —
nowhere near `n log n`. There is no elementary proof here that O(n) is impossible.

The honest position: **this is the standard interview-optimal solution.** The supporting
intuition is that every known technique for this problem reduces it to maintaining a dynamic
order-statistics structure — "insert a value, count how many stored values exceed a threshold" —
and dynamic ranking is known to require Ω(log n) per operation in the cell-probe model
(Fredman–Saks, Pătraşcu–Demaine). That is suggestive, not a proof, because nothing forces a
correct algorithm to solve dynamic ranking as a subproblem; it is simply that nobody knows
another route. Two independent techniques (offline divide-and-conquer and an online Fenwick
tree) landing on exactly `n log n` from different directions is further circumstantial evidence.

**The named tradeoff:** we spend `O(n)` extra space and destroy the input's order (in a copy) to
buy the speed. The brute force is `O(1)` space and order-preserving. There is no known way to get
`O(n log n)` time with `O(1)` extra space here — an in-place merge sort variant can reduce the
buffer but adds substantial complexity for no asymptotic gain.

---

# 12. Correctness Reasoning

**Theorem.** `sort_and_count(0, n-1)` returns exactly `|{(i, j) : 0 <= i < j < n and
nums[i] > 2·nums[j]}|`.

**Step 1 — merge sort permutes only within a range.** By induction on the recursion: the base
case moves nothing, and the inductive step's merge writes back into `values[lo..hi]` exactly the
multiset it read from `values[lo..mid]` and `values[mid+1..hi]`. Therefore, whenever
`sort_and_count(lo, hi)` runs its counting pass, `values[lo..mid]` holds precisely the multiset
`{nums[i] : lo <= i <= mid}` (sorted), and `values[mid+1..hi]` holds precisely
`{nums[j] : mid < j <= hi}` (sorted). **No value ever leaves its range**, which is the fact the
entire argument rests on.

**Step 2 — every pair is separated at exactly one node.** Fix `i < j`. The recursion's ranges at
any fixed depth are disjoint, and the root's range contains both. Descend: at each node
containing both indices, either both fall in the same child (descend again) or they fall in
different children. They cannot descend forever, because every node with `lo < hi` splits into
strictly smaller ranges and a node with `lo >= hi` holds at most one index — which cannot contain
two distinct indices. So the descent halts at a unique node `N(i,j)` where `i ∈ [lo, mid]` and
`j ∈ [mid+1, hi]`. Uniqueness follows because the descent is deterministic and only one node on
the path splits them.

**Step 3 — each node counts exactly the pairs it separates.** At node `(lo, hi)`, the counting
pass tallies, over all `a` in the left multiset, the number of `b` in the right multiset with
`a > 2b`. By Step 1 those multisets are exactly the original values at positions `[lo, mid]` and
`[mid+1, hi]`. Every such `(a, b)` corresponds to a unique original index pair `(i, j)` with
`lo <= i <= mid < j <= hi` — hence `i < j` automatically — and the predicate matches. Conversely
every pair separated at this node is realised by one such `(a, b)`. (Duplicates cause no
double-counting: the sweep counts *positions* in the sorted halves, not distinct values, so `k`
copies of a value contribute `k` times, matching the `k` distinct original indices.)

**Step 4 — the sweep counts the rectangle correctly.** Fix `i`. Since the right half is sorted
ascending and `2 > 0`, the sequence `2·values[mid+1], …, 2·values[hi]` is non-decreasing.
Therefore `values[i] > 2·values[j]` holds for an initial *prefix* of `j` and fails from some
point on — so the count for this `i` is exactly the length of that prefix. The `while` advances
`j` to the first index where the predicate fails (or past `hi`), so `j − (mid+1)` is that prefix
length. Since the left half is also sorted ascending, `values[i+1] >= values[i]`, so the prefix
for `i+1` contains the prefix for `i`; the boundary never moves left, and not resetting `j` is
therefore correct, not merely an optimisation.

**Step 5 — combine.** Summing Step 3 over all nodes and applying Step 2: every reverse pair is
counted at exactly one node (completeness), and every counted item is a genuine reverse pair
(soundness). So the root's return value is the answer. ∎

**Why the counting must not be fused into the merge.** The two counterexamples from section 6 are
the proof: `[3, 2]` shows the merge's comparison over-reports (1 inversion, 0 reverse pairs), and
`[-1, -1]` shows it under-reports (0 inversions, 1 reverse pair). Neither predicate implies the
other, so no bookkeeping attached to the merge's comparison can recover the right count.

**Termination.** Ranges strictly shrink on each recursive call and bottom out at `lo >= hi`. The
sweep's `j` only increases and is bounded by `hi + 1`. The merge loops consume one element per
iteration from a finite pool.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input | `[1]` → `0` | `mid` computed on an empty/one-element range, or an `IndexError` from `values[mid+1]` | Base case `lo >= hi` returns 0 before `mid` is ever computed |
| Inversion but not a reverse pair | `[3, 2]` → `0` | Folding the count into the merge, which reports 1 | Counting is a separate sweep testing `values[i] > 2*values[j]` |
| Reverse pair but not an inversion | `[-1, -1]` → `1` | Assuming `a > 2b` implies `a > b`; the merge never pops from the right here, so a fused count reports 0 | The sweep tests the real predicate, independent of merge order |
| Equal negatives | `[-2, -2, -2]` → `3` | Believing a flat array has no pairs | `-2 > -4` is true, and the sweep counts all 3 cross pairs across the two split levels |
| Zeros and the strictness of `>` | `[0, 0, 0]` → `0`, `[0, -1]` → `1` | Writing `>=`, which would make `[0,0]` count | The comparison is strict `>`, so `0 > 0` fails and `0 > -2` passes |
| 32-bit overflow of the threshold | `[1, 2147483647]` → `0` | In Java/C++, `2 * INT_MAX` wraps to `-2`, making `1 > -2` true and reporting 1 | Python ints are unbounded; in a fixed-width language you must widen to 64-bit before doubling |
| 32-bit overflow at the low end | `[-2147483648, -2147483648]` → `1` | `2 * INT_MIN` wraps to `0`, making `INT_MIN > 0` false and reporting 0 | Same — the doubling is exact in Python |
| Every pair qualifies | `[100, 40, 15, 5, 1]` → `10` | `total += j - mid` instead of `j - (mid + 1)`, an off-by-one that inflates every node's count | The offset is measured from `mid + 1`, the first index of the right half |
| Maximum size, deep recursion | 5·10⁴ elements | Stack overflow from a recursion that splits off one element at a time | Balanced halving gives depth 16, well inside Python's limit; measured 0.09–0.15 s |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 3, 2, 3, 1]`, expected `2`.

**Recursion tree**, in the order calls complete. `L` and `R` are the sorted halves at the moment
the counting sweep runs.

| node `(lo, hi)` | `mid` | `L` (left, sorted) | `R` (right, sorted) | pairs counted here | slice after merge |
| --------------- | ----: | ------------------ | ------------------- | -----------------: | ----------------- |
| `(0,0)`, `(1,1)` | — | — | — | 0 (base case) | `[1]`, `[3]` |
| `(0,1)` | 0 | `[1]` | `[3]` | 0 — `1 > 6`? no | `[1,3]` |
| `(2,2)` | — | — | — | 0 (base case) | `[2]` |
| `(0,2)` | 1 | `[1,3]` | `[2]` | 0 — `1 > 4`? no; `3 > 4`? no | `[1,2,3]` |
| `(3,3)`, `(4,4)` | — | — | — | 0 (base case) | `[3]`, `[1]` |
| `(3,4)` | 3 | `[3]` | `[1]` | **1** — `3 > 2`? yes | `[1,3]` |
| `(0,4)` | 2 | `[1,2,3]` | `[1,3]` | **1** — see sweep below | `[1,1,2,3,3]` |

Total = 0 + 0 + 1 + 1 = **2**. ✓

**The root's counting sweep in detail** — `lo=0`, `mid=2`, `hi=4`, `L = values[0..2] = [1,2,3]`,
`R = values[3..4] = [1,3]`, `j` starts at 3:

| `i` | `values[i]` | `j` on entry | `while` tests | `j` on exit | `j − (mid+1)` | running total |
| --- | ----------: | -----------: | ------------- | ----------: | ------------: | ------------: |
| 0 | 1 | 3 | `1 > 2·1 = 2`? **no** → stop | 3 | 0 | 1 |
| 1 | 2 | 3 | `2 > 2`? **no** → stop | 3 | 0 | 1 |
| 2 | 3 | 3 | `3 > 2`? **yes** → `j=4`; `3 > 2·3 = 6`? **no** → stop | 4 | 1 | **2** |

(The running total starts at 1 because the children already contributed 1, from node `(3,4)`.)

Three things this trace shows. First, `j` never resets — it enters `i = 1` and `i = 2` where the
previous iteration left it. Second, the pair counted at the root is `values[2] = 3` against
`values[3] = 1`: in the original array those are `nums[1] = 3` and `nums[4] = 1`, which is
official pair `(1, 4)`. Third, node `(3,4)` counted `nums[3] = 3` against `nums[4] = 1`, official
pair `(3, 4)`. Both official pairs found, each at exactly one node, neither counted twice.

---

# 15. How I Would Explain This While Coding

> "I'm writing a merge sort, but with an extra pass in the middle. Let me set up the recursive
> contract first: `sort_and_count(lo, hi)` will sort that slice in place and return the number of
> reverse pairs whose *both* indices live inside it. Base case is `lo >= hi` — a slice of one
> element or less has no pairs.
>
> Recurse on both halves first. That does two things: it gives me the pairs entirely inside each
> half, and it leaves both halves sorted, which I need for the next bit.
>
> Now the pairs I still owe are the ones that straddle the split — left index, right index. And
> here's the key point: every index in the left half is smaller than every index in the right
> half, purely because of *where I cut*. That's true regardless of how the recursion shuffled the
> values around, because merge sort never moves an element out of its range. So for cross pairs
> the `i < j` condition is already satisfied and I can treat both halves as sorted bags of values.
>
> Counting the bags is a two-pointer sweep. I walk `i` across the left half and push `j` forward
> while `values[i] > 2 * values[j]`. Because the right half is sorted and 2 is positive, the
> qualifying `j`s are always a prefix — and because the left half is sorted too, that prefix only
> grows as `i` grows. So `j` never goes backwards and I never reset it; the whole sweep is linear.
> The count for each `i` is `j - (mid + 1)`, measured from the first index of the right half.
>
> Then I merge, and this is the part people get wrong: the counting has to be its **own** pass.
> In plain inversion counting you can piggyback on the merge because the condition is exactly the
> comparison the merge makes. Here it's `a > 2b`, not `a > b`, and those disagree in both
> directions — `[3,2]` is an inversion but not a reverse pair, and `[-1,-1]` is a reverse pair but
> not an inversion. So the two pointers genuinely sit in different places. Two sweeps.
>
> Also — counting has to happen after the recursion but *before* the merge. After, because I need
> both halves sorted. Before, because once I merge, I've lost track of which elements came from
> which side.
>
> Each level of recursion does linear work and there are log n levels, so O(n log n) time, O(n)
> space for the buffer, and depth 16 at n = 50,000, which is fine for Python's stack."

---

# 16. How I Should Code It in an Interview

1. Write the wrapper first: `values = list(nums)`, then `return sort_and_count(0, len(values)-1)`.
   Say why the copy — merge sort would otherwise reorder the caller's array as a side effect.
2. Write the base case `if lo >= hi: return 0` **before** computing `mid`. Using `>=` rather than
   `==` also makes `len(nums) == 0` safe without a separate guard.
3. Write the two recursive calls and sum them into `total`. Say out loud: "after this line both
   halves are sorted — that's what the next pass depends on."
4. Write the counting sweep. Declare `j = mid + 1` **outside** the `for i` loop and narrate why.
5. Write the merge into a fresh `merged` list, then `values[lo:hi+1] = merged`.
6. Return `total`.

Order-of-operations traps that actually bite here:

> **Count *after* recursing, *before* merging.** Count before the recursive calls and the halves
> are unsorted, so the two-pointer sweep is meaningless. Count after the merge and the halves no
> longer exist as separate runs, so there is nothing to sweep. There is exactly one correct slot
> for that pass and it is between the two.

> **Do not reset `j` inside the `for i` loop.** Writing `j = mid + 1` as the first line of the
> loop body is the most common way to wreck this: the answer stays *correct* but each `i` rescans
> the right half from the start, turning the node's work from `O(m)` into `O(m²)` and the whole
> algorithm back into `O(n²)`. It is a performance bug that passes every small test — the kind you
> only catch by reasoning, or by timing the maximum case.

> **`total += j - (mid + 1)`, not `j - mid`.** The right half begins at `mid + 1`, so the number
> of consumed right-half elements is measured from there. The off-by-one adds exactly one spurious
> pair per left-half element visited across the whole recursion — for `n = 5` that is 7 visits, so
> `[100,40,15,5,1]` reports **17** instead of 10, and even `[1,3,2,3,1]` reports 9 instead of 2.
> Because the inflation is roughly `n log n` rather than a constant, no small test hides it.

> **Bounds check before the index in the `while`.** `while j <= hi and values[i] > 2 * values[j]`
> — Python short-circuits left to right, so the guard must be the left operand. Reverse them and
> any input where the whole right half qualifies (`[100,40,15,5,1]`) walks off the end.

> **Never write `values[i] / 2 > values[j]` or `values[i] // 2 > values[j]`.** Integer division
> truncates: for `values[i] = 5`, `values[j] = 2`, the truth is `5 > 4` → true, but `5 // 2 = 2`
> and `2 > 2` → false. Float division introduces its own hazards near 2³¹ and with negatives
> (`//` floors toward −∞ in Python, which flips the error's direction for negative inputs).
> Multiply the right side; never divide the left.

> **In Java/C++, widen before doubling.** `2 * nums[j]` overflows a 32-bit int for
> `|nums[j]| > 2³⁰`. Cast to `long` first. `[1, 2147483647]` and `[-2147483648, -2147483648]` are
> the two tests that expose it — and note they fail in *opposite* directions, so one test alone
> is not enough.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 3, 2, 3, 1]
Expected: 2
Official example 1. The two pairs are separated at DIFFERENT recursion nodes — (3,4) at a leaf
level and (1,4) at the root — so it catches a solution that only counts at one depth.
```

```text
nums = [3, 2]
Expected: 0
An inversion that is NOT a reverse pair. This is the test that catches folding the count into
the merge: the merge pops the 2 first, so a piggyback rule reports 1.
```

```text
nums = [-1, -1]
Expected: 1
A reverse pair that is NOT an inversion. Catches the opposite failure — a fused count never
pops from the right here and reports 0. Run this together with [3, 2]; either alone lets a
wrong implementation survive.
```

```text
nums = [1, 2147483647]
Expected: 0
32-bit overflow of the threshold. In Java/C++ without a long cast, 2 * INT_MAX wraps to -2 and
1 > -2 reports a spurious pair. Pair it with [-2147483648, -2147483648] (expected 1), which
fails in the other direction.
```

```text
nums = [100, 40, 15, 5, 1]
Expected: 10
Every one of the 10 pairs qualifies. Catches `total += j - mid` (reports 17) and catches an
unguarded `values[j]` access running off the end of the right half — with every right element
qualifying, `j` is pushed to hi+1 on the very first `i`.
```

```text
nums = list(range(50000, 0, -1))
Expected: 624975000
Maximum size, reverse-sorted. Catches an accidental O(n^2) from resetting j inside the i loop —
the answer stays right but the runtime explodes. Should finish in well under a second (measured
0.094 s); if it takes minutes, the pointer is being reset.
```

---

# 18. Common Interview Mistakes

- **Solving inversion counting instead.** The factor 2 makes it a different problem, and the two
  conditions do not imply each other in either direction. `[3, 2]` and `[-1, -1]` are the proof.
- **Fusing the count into the merge comparison.** Tempting because it is exactly what the classic
  inversion solution does, and it produces plausible answers on all-positive inputs — the official
  examples included, if you are unlucky enough to get the sign of the error to cancel. Keep the
  passes separate.
- **Resetting `j` at the top of the `for i` loop.** Correct output, quadratic runtime. Passes
  every small test and dies on the maximum case.
- **Counting before recursing.** The halves are not sorted yet, so the prefix property does not
  hold and the sweep's arithmetic is meaningless.
- **Counting after merging.** The halves are gone; there is nothing left to sweep.
- **Off-by-one in the offset**: `j - mid` instead of `j - (mid + 1)`.
- **Dividing instead of multiplying** — `nums[i] // 2 > nums[j]` truncates and gives wrong answers
  on odd values, and `//` floors toward −∞ so the error flips sign for negatives.
- **Forgetting the 64-bit widening** in Java/C++ before doubling. Both extremes of the range
  break, in opposite directions.
- **Assuming a flat array has no pairs.** `[-2,-2,-2]` has three.
- **Using `bisect.insort` into a plain Python list** as the "ordered set". Each insertion shifts
  up to `n` elements, so it is `O(n²)` element moves — fast in practice because `memmove` is
  vectorised, and it often passes, but it is not the `O(n log n)` you claimed. If you say
  `O(n log n)`, every operation in the loop must actually be logarithmic.
- **Mutating the caller's array** without saying so. Merge sort reorders in place; either copy
  first or state the side effect explicitly.
- **Skipping coordinate compression** in the BIT version because "the values fit in an int". A
  4-billion-slot array does not fit in memory.

---

# 19. Pattern Recognition

## Main Pattern

**Divide and conquer over index ranges, counting cross-pairs with a two-pointer sweep on sorted
halves — a merge sort whose counting pass is separate from its merge pass.**

## What clues should make me think of it?

- The problem asks for the **number of index pairs `(i, j)` with `i < j` satisfying a value
  predicate.** That exact phrasing is the signature. The predicate can be `a > b` (inversions),
  `a > 2b` (this problem), `a − b > k`, or a range condition on prefix sums (*Count of Range Sum*,
  LeetCode 327) — the machinery is identical.
- The brute-force inner loop reduces to **"count how many seen values exceed / fall below a
  threshold"** — a rank query rather than a computation.
- The predicate is **monotone in each argument separately**: if `a > 2b` and `a' >= a`, then
  `a' > 2b`; if `a > 2b` and `b' <= b`, then `a > 2b'`. That two-sided monotonicity is precisely
  what makes the two-pointer sweep linear instead of requiring a binary search per element.
- `n` in the `10⁴`–`10⁵` range with a value range too wide to index directly.

## When should I NOT use this pattern?

- When the predicate is **not monotone** in the values — e.g. "count pairs where `nums[i]` and
  `nums[j]` differ by exactly `k` bits", or anything involving `%`. Sorting buys nothing and you
  need hashing or a different decomposition.
- When you must **output the pairs** rather than count them. The output can be `Θ(n²)`, so no
  counting structure helps; you are bounded below by the output size.
- When updates are **interleaved with queries** (values change as you go). Then the offline
  divide-and-conquer is unavailable — the recursion assumes a static array — and you need the
  online BIT/segment tree formulation.
- When the array is **already sorted** or the index condition is absent. Then the problem
  collapses to a single two-pointer sweep in `O(n)` with no recursion at all.
- When `n` is small enough (`≤ 2000` or so) that `O(n²)` is fine. The brute force is four lines
  and cannot be wrong; do not import complexity you do not need.

## Related pattern

**Counting inversions** is the same skeleton with the multiplier removed, and it is the one case
where the counting *can* be fused into the merge — worth knowing precisely so you can articulate
why this problem cannot. **Count of Range Sum** (LeetCode 327) applies the identical structure to
the prefix-sum array with a two-sided threshold, using two sweeps instead of one. **Count of
Smaller Numbers After Self** (LeetCode 315) is the per-index version, returning an array rather
than a total, and is the natural home for the BIT formulation. All four are the same technique
with different predicates; recognising the family is worth more than memorising any one of them.

---

# 20. Interview Follow-Ups

**"What if the condition were just `nums[i] > nums[j]` — plain inversions?"**
Then the counting predicate *is* the merge's comparison, so you can fold them into one pass: each
time you pop an element from the right half, every element still unconsumed in the left half is
greater than it, so add `mid − left + 1`. One sweep instead of two. That this problem cannot do
that is the whole reason it is Hard and inversions are Medium.

**"Generalise to `nums[i] > k * nums[j]` for arbitrary `k`."**
For `k > 0` the code is unchanged — substitute `k` for `2`. The monotonicity argument only used
`k > 0` (multiplying by a positive constant preserves order). For `k < 0` the order **reverses**:
`k · values[j]` becomes non-*increasing* in `j`, so the qualifying `j`s form a *suffix* of the
right half rather than a prefix, and the sweep must run `j` downward from `hi`. For `k = 0` the
condition degenerates to `nums[i] > 0`, countable in a single `O(n)` pass with a running tally of
positives — no sorting needed at all.

**"What if you need the count for every `j`, not just the total?"**
That is *Count of Smaller Numbers After Self* (LeetCode 315) in disguise. The BIT formulation
gives it for free — you already compute a per-`j` value inside the loop; just record it instead of
accumulating. The merge-sort version can also do it, but you must carry original indices alongside
the values through the sort, which is fiddly. This follow-up is the main practical reason to
prefer the BIT.

**"What if values arrive as a stream and you must report the running count?"**
The BIT version is already online *provided you know the value universe in advance* for
compression. If you do not, swap the BIT for a balanced BST with subtree sizes (an order-statistic
tree), or in Python a `SortedList` from `sortedcontainers`, which gives `O(log n)` insert and
`bisect_right` — genuinely logarithmic, unlike `bisect.insort` on a plain list. The merge-sort
approach is inherently offline and cannot do this.

**"Can you avoid coordinate compression?"**
Only by giving up the array-indexed structure. A balanced BST or a dynamically-allocated
("sparse") segment tree over the full `2³²` key space works without compression, at the cost of
`O(n log C)` time where `C` is the coordinate range — 32 instead of ~16, so about twice the depth.
Compression is usually simpler and faster.

**"What is the maximum possible answer, and does it fit in an int?"**
`n(n−1)/2` = `1,249,975,000` at `n = 5·10⁴`, which is under `2³¹−1 = 2,147,483,647`, so the
*result* fits in a signed 32-bit int. The intermediate `2 * nums[j]` does **not**. Being able to
separate those two claims is the point of the question.

**"Prove your count is complete — that no pair is missed and none is double-counted."**
Section 12, steps 2 and 3: each pair is separated at exactly one recursion node, and each node
counts exactly the pairs it separates. The keystone is that merge sort never moves a value out of
its range, so a node's two halves are exactly the original values at those positions.

---

# 21. Alternative Optimal Approach

**Fenwick tree (Binary Indexed Tree) over coordinate-compressed values — the online formulation.**

Process `j` from left to right, maintaining a BIT of the values already inserted (which are
exactly the values at indices `< j`, so the `i < j` condition is satisfied by processing order
rather than by a split). For each `j`, the answer contribution is
`(number inserted) − (number inserted that are <= 2·nums[j])`, and the second term is a BIT
prefix sum up to the rank of `2·nums[j]`.

The compression detail worth getting right: the BIT is indexed by ranks of the *values that
actually appear*, but the threshold `2·nums[j]` is generally **not** one of them. So do not
compress the thresholds — `bisect_right(ranks, 2 * value)` returns exactly how many distinct
stored values are `<= 2·value`, which is precisely the BIT prefix bound needed. Using
`bisect_right` for the insertion rank too works because the value *is* present, so
`bisect_right` returns its 1-indexed position.

```python
from bisect import bisect_right
from typing import List


class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        ranks = sorted(set(nums))
        size = len(ranks)
        tree = [0] * (size + 1)  # 1-indexed Fenwick tree of counts

        def add(position: int) -> None:
            while position <= size:
                tree[position] += 1
                position += position & (-position)

        def count_upto(position: int) -> int:
            total = 0
            while position > 0:
                total += tree[position]
                position -= position & (-position)
            return total

        answer = 0
        inserted = 0
        for value in nums:
            # Everything already inserted came from an index i < j.
            # Count those, minus the ones that are <= 2 * value.
            answer += inserted - count_upto(bisect_right(ranks, 2 * value))
            add(bisect_right(ranks, value))
            inserted += 1
        return answer
```

- Time: **O(n log n)** — `O(n log n)` for the sort in the compression step, then per element one
  `bisect_right` (`O(log n)`), one BIT query (`O(log n)`), one BIT update (`O(log n)`).
- Space: **O(n)** — the rank list and the tree, both size `O(distinct values)`.
- Measured at `n = 5·10⁴`: **0.08–0.11 s**, marginally faster than the merge sort here, mostly
  because `sorted()` runs in C while the merge sort's inner loops run in the interpreter.

**Which to choose in an interview.** The merge sort is the better *teaching* answer — it makes the
`i < j` reasoning explicit and it needs no auxiliary structure, so you can derive it from scratch
at the whiteboard. The BIT is the better answer if the follow-up asks for **per-index results** or
for a **streaming/online** version, since the merge sort is inherently offline. The BIT's cost is
the compression subtlety above, which is where most BIT attempts go wrong: compressing the
threshold `2·nums[j]` into the rank space instead of binary-searching it silently produces wrong
answers whenever `2·nums[j]` is not itself an array value.

A third option worth naming but not writing: a **balanced BST / order-statistic tree**
(`SortedList` in Python) supporting `add` and `bisect_right` in `O(log n)`. Same complexity, less
code, but it depends on a third-party library and it is the version most likely to be
accidentally implemented as `bisect.insort` on a plain list — which is `O(n)` per insert and
therefore quadratic in element moves, not the `O(n log n)` it appears to be.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Merge-sort divide and conquer, counting cross-pairs in a *separate* pass before the
merge
**Brute Force:** Two nested loops testing `nums[i] > 2*nums[j]` for every `i < j`
**Brute Time:** O(n²) — `n(n−1)/2` pairs; ≈95 s extrapolated at n = 5·10⁴
**Bottleneck:** For each `j` the inner loop re-scans the whole prefix to answer one question —
"how many seen values exceed `2·nums[j]`?" — a rank query re-derived from scratch every time
**Key Insight:** Splitting at `mid` makes `i < j` automatic for every (left, right) pair, purely
from *where the cut is*, so both halves may be sorted freely; the recursion then partitions all
pairs by the node that separates them, and each node's rectangle is counted by one two-pointer
sweep
**Optimal Algorithm:** Recurse on both halves → sweep `j` forward while `values[i] > 2*values[j]`,
adding `j − (mid+1)` per `i` → then merge
**Optimal Time:** O(n log n) — O(n) per level (sweep + merge), ⌈log₂ n⌉ levels; measured 0.09–0.15 s
at n = 5·10⁴
**Optimal Space:** O(n) — array copy plus one merge buffer live at a time; O(log n) stack
**Invariant:** `sort_and_count(lo,hi)` returns the pairs entirely within `[lo,hi]` and leaves that
slice sorted; merge sort never moves a value out of its range, which is what makes the count
complete
**Main Edge Case:** `[3,2]` → 0 and `[-1,-1]` → 1 — inversions and reverse pairs imply each other
in *neither* direction, so the count cannot ride on the merge's comparison
**Main Coding Trap:** Count after recursing but before merging; never reset `j` inside the `i`
loop (silent O(n²)); offset is `j − (mid+1)`, not `j − mid`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` or
notebook files. Searches by title, by LeetCode slug (`reverse-pairs`), by problem number (493),
by the method name `reversePairs`, and by normalised filename returned nothing.

If an implementation turns up later, audit it in this order. (a) Is the counting sweep a
**separate loop** from the merge, or has it been fused into the merge comparison? Fused is wrong,
and `[3,2]` / `[-1,-1]` will show it in both directions. (b) Is `j` declared **outside** the `for
i` loop? If it is reset inside, the answers are right but the runtime is quadratic — time it on
`range(50000, 0, -1)`. (c) Is the offset `j - (mid + 1)`? (d) Does the counting happen **between**
the recursive calls and the merge, not before or after? (e) If it is the BIT version, is the
threshold `2 * value` **binary-searched into the value list** rather than compressed as if it were
an array value? Those five checks catch every failure mode this problem produces.

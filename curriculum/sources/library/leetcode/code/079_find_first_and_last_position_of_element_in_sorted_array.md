# Find First and Last Position of Element in Sorted Array

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array
**Topics:** Array, Binary Search
**Main Pattern:** Boundary binary search — two half-open searches, `lower_bound` and `upper_bound`
**CSV Position:** 79
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given `nums` sorted in **non-decreasing** order and a value `target`, return the index of the
first occurrence of `target` and the index of its last occurrence, as `[first, last]`. If
`target` does not appear at all, return `[-1, -1]`. The problem explicitly demands
`O(log n)` time.

Details that decide the algorithm:

- **"Non-decreasing", not "increasing".** Duplicates are allowed and are the entire point of
  the problem. If the values were strictly increasing, `first == last` whenever the target
  exists and a single ordinary binary search would finish the job. The duplicates are what
  make "find *an* occurrence" insufficient.
- **Two answers are wanted, and they are two different boundaries.** The first index where
  `target` starts, and the last index where it ends. Those are the two edges of a contiguous
  block — contiguous because the array is sorted, so equal values must sit next to each other.
- **`O(log n)` is a stated requirement, not a target you infer.** That rules out the linear
  scan outright, and — less obviously — it rules out "binary search to any occurrence, then
  walk outwards", which is `O(n)` on an array of identical values.
- **`0 <= nums.length`.** The empty array is a legal input. Almost every other binary-search
  problem starts at length 1; this one does not, and the empty case is where the
  index-out-of-range bug lives.
- Constraints: `n <= 10^5`, values and target within `±10^9`. Values are far too spread out
  for any counting or bucketing approach; the only structure available is the ordering.

What makes it hard: nothing about the *idea* — everyone knows binary search. The difficulty is
entirely in writing a binary search that converges on a **boundary between two regions**
rather than on an exact match, and doing it without an off-by-one or an infinite loop. That is
precisely what the problem is testing.

---

# 2. What Should I Say First in an Interview?

Order I would follow:

1. Restate it as "find the two edges of the block of `target`s".
2. Point out that sortedness makes the occurrences contiguous — that is why "first and last"
   is well posed and why there is nothing in between to worry about.
3. Say the linear scan is `O(n)` and the problem forbids it, then name the trap that catches
   most people: binary search plus outward expansion is still `O(n)`.
4. Name the real tool: two boundary searches, `lower_bound` and `upper_bound`.

Something you could actually say:

> "Because the array is sorted, all the copies of `target` are one contiguous block, so what
> I'm really being asked for is the two edges of that block. A linear scan finds both in
> `O(n)`, but the problem asks for `O(log n)`.
>
> The tempting middle step is to binary search for any occurrence and then walk left and right
> to the ends — but on something like a hundred thousand identical values that walk is the
> whole array, so it's `O(n)` again. The block can be huge; I have to find its edges without
> touching its interior.
>
> So I'll write two binary searches. One finds the first index whose value is `>= target` —
> that's the left edge. The other finds the first index whose value is `> target` — one past
> the right edge. If the left edge is off the end of the array, or the value sitting there
> isn't the target, the target isn't present and I return `[-1, -1]`. Both searches are
> `O(log n)`, so the whole thing is."

That framing — "I'm searching for a boundary, not for a value" — is the sentence the
interviewer is listening for.

---

# 3. Clarifying Questions

- **Can the array be empty?** The constraints say yes (`0 <= nums.length`), and it changes the
  code: the presence check has to happen before any indexing. Confirm it out loud so the
  interviewer knows you noticed.
- **Are duplicates guaranteed, or merely allowed?** Allowed. Either way the code is the same,
  but if they were *forbidden* I would say so and simplify to one search.
- **If `target` is absent, is `[-1, -1]` the only acceptable answer**, or would an insertion
  point be useful? (Here: `[-1, -1]`. Worth asking because `lower_bound` computes the
  insertion point for free, and mentioning that shows you know what the search returns.)
- **Do I have to return `first <= last`, or is any order fine?** (Ascending; and the algorithm
  produces it naturally.)
- **Is `nums` guaranteed sorted, or should I verify it?** Verifying costs `O(n)` and would
  break the required bound — worth noting explicitly rather than silently assuming.
- **Am I allowed to use the standard library (`bisect`)?** For this specific problem the
  answer is usually "write it by hand" — the boundary logic *is* the question.

**Which constraints actually decide the algorithm:** the `O(log n)` requirement is the
constraint, stated in the problem body rather than the constraints block. It eliminates both
the scan and find-then-expand, leaving only searches that never touch the interior of the
duplicate block. `n <= 10^5` on its own would not have forced this — a linear scan of `10^5`
elements is a millisecond — so the requirement is doing all the work, and reading it is part
of the test. Separately, `0 <= nums.length` makes the empty array a real case, and
`|values| <= 10^9` rules out any value-indexed structure.

---

# 4. What Should I Notice?

### "Sorted in non-decreasing order"

Sorted means every comparison you make is worth `n/2` comparisons you now do not have to
make: if `nums[mid] < target`, then *every* index up to `mid` is also `< target`, by
transitivity through the ordering. That is the entire justification for halving, and it is
worth stating in exactly those terms rather than as "binary search works on sorted arrays".

The word **non**-decreasing (rather than increasing) is a deliberate signal that duplicates
exist. Duplicates are what turn a one-line binary search into a two-boundary problem.

### "Starting and ending position"

Two indices, and because the array is sorted they bracket a contiguous run. So the answer is
an **interval**, and the natural way to describe an interval is with a half-open pair
`[first_index_of_target, first_index_after_target)`. That framing points directly at the two
standard boundary searches, and the pair `[lower_bound, upper_bound)` is exactly the block —
I verified numerically that `upper_bound(x) − lower_bound(x)` equals `nums.count(x)` on
hundreds of random arrays.

### "If target is not found, return [-1, -1]"

A search for a *boundary* always succeeds — there is always a first index whose value is
`>= target`, even if that index is `n` (past the end). So the search itself never fails, and
the "not found" decision is a **separate check** afterwards: look at the value sitting at the
boundary and see whether it is the target. Keeping those two concerns apart — "where is the
boundary" and "is the target actually there" — is what makes the code short and the reasoning
clean. Trying to make the binary search itself return `-1` is how people end up with four
nested special cases.

### "You must write an algorithm with O(log n) runtime complexity"

An explicit complexity requirement in the problem body is unusual and always means the naive
solution is both obvious and forbidden. Here it forbids two things, and the second is the one
that catches people: the linear scan, *and* the "binary search then expand outward" hybrid.
On `nums = [7] * 10^5, target = 7` I measured find-then-expand doing **100,000 steps**, against
**17 probes** for one boundary search (and 34 for both). It is not a constant-factor
difference; the hybrid is genuinely linear.

### `0 <= nums.length` and `-10^9 <= nums[i] <= 10^9`

The empty array is legal, so any code path that evaluates `nums[something]` before checking
the array is non-empty is broken on the third official example. And the value range is far too
wide to index by value — no counting array, no bucket, no direct-address table. Ordering is
the only structure on offer.

---

# 5. Brute-Force Approach

## Intuition

Ignore the sortedness entirely. Walk the array once, remembering the index of the first match
you ever saw and overwriting the index of the most recent match. At the end, those two indices
are the first and last occurrence, and if you never saw a match they are both still `-1`.

One pass is enough — you do not need a scan from the left and another from the right, because
"last match seen so far" is just an overwrite.

## Algorithm

1. Initialise `first = -1` and `last = -1`.
2. For each index `i` and value `value` in `nums`:
   - if `value != target`, continue;
   - if `first` is still `-1`, set `first = i` (this is the earliest match);
   - set `last = i` unconditionally (each new match becomes the latest).
3. Return `[first, last]`.

## Python Code

```python
from typing import List


class SolutionBruteForce:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        first = -1
        last = -1
        for i, value in enumerate(nums):
            if value == target:
                if first == -1:
                    first = i           # only the earliest match sets this
                last = i                # every match overwrites this
        return [first, last]
```

## Time Complexity

**O(n).** One `for` over `n` elements, with a constant amount of work per element: one equality
test, at most two assignments. No element is revisited and there are no back-jumps. There is
no early exit — the loop must reach the end, because a later match can always extend `last`.
Even when `target` is absent the loop runs to completion.

## Space Complexity

**O(1).** Two integer variables plus the loop bookkeeping. Nothing scales with `n`.

## Why This Approach Is Too Slow / Not Ideal

Two separate reasons, and it is worth giving both.

**It violates a stated requirement.** The problem says `O(log n)`. `O(n)` is not slow in wall
clock at `n = 10^5` — it is a fraction of a millisecond — but it is the wrong answer to the
question that was asked. Saying "it passes anyway" in an interview is a bad look, because the
requirement is the whole reason the problem exists.

**It throws away the only structure it was given.** The scan is exactly the algorithm you
would write for an unsorted array, which means it makes no use of the sortedness at all.
Concretely, the wasted work is this: after comparing `nums[i]` with `target` and finding
`nums[i] < target`, a sorted array lets you conclude that `nums[0..i]` are *all* less than
`target` — a fact about `i + 1` elements, obtained from one comparison. The linear scan
discards that conclusion and re-derives it one element at a time, spending `i` more comparisons
to learn what it already knew. That is `O(n)` comparisons doing the work of `O(log n)`.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The scan re-establishes, element by element, an ordering fact that a single comparison already
proved for a whole prefix. When it tests `nums[i] < target` and the answer is yes, every one of
`nums[0], nums[1], ..., nums[i]` is also `< target` — the array is sorted, so transitivity does
the rest. Testing them individually is redundant by definition.

Symmetrically, one comparison that comes back `nums[i] >= target` proves the same about the
entire suffix `nums[i..n-1]`.

So each comparison, in a sorted array, is capable of eliminating *half the remaining
candidates* if you aim it at the middle. The scan aims every comparison at the next element and
eliminates one.

## What information do I wish I had?

The first wish is the obvious one:

> **Wish 1:** "I wish each comparison could rule out half the array instead of one element."

That is binary search, and it gives an occurrence in `O(log n)`. But it is not enough, and the
reason is the heart of this problem. Suppose the search lands on index `j` with
`nums[j] == target`. Is `j` the first occurrence? Unknown — there could be a hundred thousand
more to its left. The natural repair is to walk outwards from `j` until the values change:

```
# THE TEMPTING INTERMEDIATE — correct, but O(n)
first = j
while first > 0 and nums[first - 1] == target:
    first -= 1
last = j
while last + 1 < len(nums) and nums[last + 1] == target:
    last += 1
```

This is correct. It is also `O(log n + k)` where `k` is the size of the duplicate block, and
`k` can be `n`. On `nums = [7] * 10^5` with `target = 7`, I instrumented it: **100,000 steps**,
against 17 probes for a single boundary search. The expansion is a linear scan wearing a
binary-search hat.

So the wish has to be sharper:

> **Wish 2:** "I wish I could find the *edge* of the duplicate block directly, without ever
> touching its interior."

And the way to get there is a change of question. Do not search for "an index where the value
equals `target`" — that predicate is true on a whole block, so it cannot single out an edge.
Search instead for a predicate that is **monotone** across the array: false, false, false, …,
true, true, true. On a sorted array, `nums[i] >= target` is exactly such a predicate: once it
becomes true it stays true. And the position where it flips *is* the first occurrence of
`target` (when `target` is present).

That is the reframing the whole problem turns on:

> **Binary search does not find a value. It finds the boundary of a monotone predicate.**
> Searching for an exact value is just the special case where the predicate happens to be true
> at exactly one place.

Two predicates give the two edges:

| predicate | pattern across the array | boundary index | meaning |
| --------- | ------------------------ | -------------- | ------- |
| `nums[i] >= target` | `F F F T T T` | `lower_bound` | first index of the block |
| `nums[i] > target`  | `F F F F F T` | `upper_bound` | first index *after* the block |

## What data structure or technique provides that?

No data structure at all — a **loop invariant**. Maintain a half-open candidate range
`[low, high)` together with the standing knowledge:

- everything in `[0, low)` is known to make the predicate **false**;
- everything in `[high, n)` is known to make it **true**.

Both are vacuously satisfied by `low = 0, high = n`, and both are preserved by probing the
middle and collapsing whichever side the answer settles. When `low == high` the two regions
meet and that index is the flip point. No special cases, no "did I find it" flag inside the
loop.

The half-open convention is what makes it painless:

- `high = n` (not `n - 1`) means "no index is yet known to be true", which is exactly the
  right starting knowledge, and it lets the answer be `n` itself when the predicate is never
  true — no separate "not found" branch.
- `while low < high` (not `<=`) means the loop stops precisely when the range is empty.
- `high = mid` (not `mid - 1`) because `mid` is a live candidate when the predicate holds
  there — it might be the very first true index.

## What complexity does that remove?

- Each iteration at least halves the interval, so the number of probes drops from `n` to
  `⌈log₂(n+1)⌉`: **O(n) → O(log n)**. At `n = 10^5` that is 17 probes per search, 34 total —
  measured, not estimated.
- The duplicate block is never traversed. The block's size drops out of the complexity
  entirely, which is exactly what find-then-expand failed to achieve.
- Space stays `O(1)`; the searches are iterative, so there is not even a recursion stack.

---

# 7. Optimal Approach

## Core Idea

Write two half-open boundary searches over the same array.

- `lower_bound(x)` returns the smallest index `i` with `nums[i] >= x`, or `n` if every value is
  smaller.
- `upper_bound(x)` returns the smallest index `i` with `nums[i] > x`, or `n` if no value is
  larger.

Then:

- `first = lower_bound(target)`. If `first == n` (the whole array is below `target`) or
  `nums[first] != target` (the boundary landed on a larger value, so `target` is absent),
  return `[-1, -1]`.
- Otherwise `last = upper_bound(target) - 1`, and return `[first, last]`.

## Why This Works

`lower_bound` is correct because `nums[i] >= x` is monotone in `i` on a non-decreasing array:
if it holds at `i` it holds at every `j > i`, since `nums[j] >= nums[i] >= x`. So the array
splits cleanly into a false prefix and a true suffix, and the search converges on the split.

Given that, `lower_bound(target)` is the first index whose value is `>= target`. If `target`
occurs anywhere, its first occurrence is precisely that index: no earlier index can hold
`target` (they are all `< target`), and the boundary itself holds a value `>= target` which,
if it is not `target`, means every value from there on is `> target` and `target` is absent.
That single comparison `nums[first] != target` is therefore a complete presence test.

`upper_bound(target)` is the first index whose value is `> target`, so `upper_bound - 1` is the
last index whose value is `<= target`. Once we know `target` is present, everything in
`[lower_bound, upper_bound)` equals `target`, so `upper_bound - 1` is the last occurrence. The
half-open block `[lower_bound(x), upper_bound(x))` is exactly the run of `x`s — I checked
`upper_bound(x) − lower_bound(x) == nums.count(x)` on 500 random arrays across every plausible
target.

## Invariant

**`lower_bound(x)`** — search range `[low, high)`, answer `a` = smallest index with
`nums[a] >= x` (or `n`):

> At the top of every iteration: **every index `i < low` satisfies `nums[i] < x`, and every
> index `i >= high` satisfies `nums[i] >= x`.** Consequently `low <= a <= high`.

Initially `low = 0, high = n` and both clauses are vacuous. Maintenance: `low < high` forces
`low <= mid < high`. If `nums[mid] < x`, sortedness gives `nums[i] <= nums[mid] < x` for all
`i <= mid`, so setting `low = mid + 1` keeps the first clause. If `nums[mid] >= x`, sortedness
gives `nums[i] >= nums[mid] >= x` for all `i >= mid`, so setting `high = mid` keeps the second.
Termination leaves `low == high`, and the invariant then pins the answer to that index.

**`upper_bound(x)`** — same range discipline, answer `b` = smallest index with `nums[b] > x`:

> At the top of every iteration: **every index `i < low` satisfies `nums[i] <= x`, and every
> index `i >= high` satisfies `nums[i] > x`.** Consequently `low <= b <= high`.

The only difference between the two functions is the comparison operator: `<` versus `<=`.
That one character is what moves the boundary from the front of the duplicate block to the
back of it, and being able to say that sentence is worth more in an interview than the code.

**Termination and the probe bound.** Let `L = high − low`. Because `low < high`, we have
`mid = low + ⌊L/2⌋` with `low <= mid < high`. The left branch leaves `L' = mid − low = ⌊L/2⌋`;
the right branch leaves `L' = high − (mid + 1) = ⌈L/2⌉ − 1`, which is also `<= ⌊L/2⌋`. So the
range at least halves on every iteration and reaches 0 after at most `⌈log₂(n+1)⌉` steps.
Measured at `n = 10^5`: exactly 17, matching `⌈log₂(100001)⌉ = 17`.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(nums)`.
2. Define `lower_bound(x)`:
   1. `low = 0`, `high = n`.
   2. While `low < high`:
      - `mid = (low + high) // 2`;
      - if `nums[mid] < x`, set `low = mid + 1` (mid and everything left of it is too small);
      - else set `high = mid` (mid is still a candidate for the first `>= x`).
   3. Return `low`.
3. Define `upper_bound(x)` identically, except the test is `nums[mid] <= x` instead of
   `nums[mid] < x`.
4. `first = lower_bound(target)`.
5. **If `first == n` or `nums[first] != target`, return `[-1, -1]`.** The two conditions must be
   in this order — `first == n` first — because Python's `or` short-circuits and `nums[n]`
   would raise. This single line also handles the empty array (`n = 0` gives `first = 0 == n`).
6. Return `[first, upper_bound(target) - 1]`.

Optional refinement worth mentioning but not worth complicating the code with: once you know
`first`, the second search can start from `low = first` rather than `0`, since the right edge
cannot be to the left of the left edge. It shaves a couple of probes; it does not change the
complexity.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        n = len(nums)

        def lower_bound(x: int) -> int:
            """First index i with nums[i] >= x; n if no such index exists."""
            low, high = 0, n            # answer lies in the half-open range [low, high]
            while low < high:
                mid = (low + high) // 2
                if nums[mid] < x:
                    low = mid + 1       # mid is too small, so is everything left of it
                else:
                    high = mid          # mid still qualifies; keep it as a candidate
            return low

        def upper_bound(x: int) -> int:
            """First index i with nums[i] > x; n if no such index exists."""
            low, high = 0, n
            while low < high:
                mid = (low + high) // 2
                if nums[mid] <= x:
                    low = mid + 1       # mid does not exceed x, look strictly right
                else:
                    high = mid          # mid qualifies; keep it as a candidate
            return low

        first = lower_bound(target)
        # Check the bound BEFORE indexing: first == n means every value is < target.
        if first == n or nums[first] != target:
            return [-1, -1]

        return [first, upper_bound(target) - 1]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log n).**

Derivation: each iteration of either search performs one integer average, one array read and
one comparison — all `O(1)` — and then at least halves the width of the candidate range
(proved in section 7: both branches leave a range of at most `⌊L/2⌋`). Starting from width `n`
and stopping at width 0, the loop runs at most `⌈log₂(n+1)⌉` times. Two searches run
back to back, so the total is at most `2⌈log₂(n+1)⌉` probes plus `O(1)` for the presence
check.

At the maximum constraint `n = 10^5`: 17 probes per search, **34 in total**. Compare with
100,000 steps for find-then-expand on the all-duplicates input, and 100,000 for the linear
scan. The duplicate block is never traversed, so the answer is independent of how many copies
of `target` exist — which is exactly the property the problem is testing.

## Space Complexity

**O(1).** Four integer variables (`low`, `high`, `mid`, and the returned boundary) per search,
and both searches are iterative loops, so there is no stack growth. A recursive formulation
would be `O(log n)` stack for no benefit; iterative is strictly better here and worth saying
so.

---

# 11. Why Is This Optimal?

Yes, for comparison-based algorithms, with a decision-tree argument.

Consider just the first half of the task: report the index of the first occurrence, or `-1`.
There are `n + 1` distinct possible answers (indices `0` through `n − 1`, plus "absent"), and
for each one there is an input that produces it. A deterministic algorithm that only compares
elements against `target` follows a path through a binary decision tree, and its answer is
determined by the leaf it reaches. A binary tree of depth `d` has at most `2^d` leaves, so
covering `n + 1` distinct answers requires `d >= log₂(n + 1)`. Hence **Ω(log n)** comparisons
are necessary, and this algorithm uses `Θ(log n)`. Optimal up to constant factors.

Space is `O(1)`, which cannot be improved.

Two honest caveats:

- The lower bound is about **comparison-based** search. If you may do arithmetic on the values
  and they happen to be near-uniformly distributed, **interpolation search** guesses the
  position by linear interpolation and averages `O(log log n)` probes — but its worst case is
  `O(n)` (try exponentially spaced values), and it needs numeric keys. It is the right answer
  to a "can you do better?" follow-up, with the caveat attached.
- If you are allowed `O(n)` preprocessing and many queries follow, a hash map from value to
  `(first, last)` answers each query in `O(1)`. That beats `O(log n)` per query but costs
  `O(n)` space and an `O(n)` build — a different trade, not a faster algorithm for the problem
  as posed.

The constant factor has a little slack (starting the second search at `first`, or deriving both
edges from one interleaved search), but nothing that changes the asymptotics.

---

# 12. Correctness Reasoning

**Each search terminates.** By the argument in section 7, `high − low` strictly decreases every
iteration and is bounded below by 0, so the loop exits after at most `⌈log₂(n+1)⌉` iterations.
It cannot spin: `low = mid + 1` is strictly greater than the old `low` (since `mid >= low`),
and `high = mid` is strictly less than the old `high` (since `mid < high`). Both facts depend
on `low < high` guaranteeing `low <= mid < high`, which is why the loop condition must be `<`
and not `<=`.

**Each search returns the right boundary.** The invariants in section 7 hold on entry and are
preserved by both branches. On exit `low == high`, so "everything before `low` is false" and
"everything from `low` on is true" together say that `low` is exactly the flip point of the
monotone predicate.

**Absence is detected correctly.** `first = lower_bound(target)` is the first index with value
`>= target`. If `first == n`, every element is `< target`, so `target` is absent. Otherwise
`nums[first] >= target`; if `nums[first] != target` then `nums[first] > target`, and since the
array is sorted every element from `first` onwards is `> target` while every element before is
`< target` — so `target` occurs nowhere. Both branches return `[-1, -1]` correctly, and there
is no third case.

**Presence gives the right pair.** If `nums[first] == target`, then `first` is the smallest
index holding `target` (everything before is strictly smaller). `upper_bound(target)` is the
smallest index holding a value `> target`; call it `b`. Every index in `[first, b)` holds a
value that is `>= target` (by `first`'s minimality) and `<= target` (by `b`'s minimality),
hence exactly `target`. So `b − 1` is the last occurrence, `b > first` (the block is non-empty
because `nums[first] == target`), and `first <= b − 1` as required.

**No out-of-range access.** The only indexing outside the loops is `nums[first]`, guarded by
`first == n` in a short-circuiting `or`. Inside the loops, `mid` satisfies `low <= mid < high
<= n`, so `nums[mid]` is always valid. On the empty array `n = 0`, both loops never execute,
`first = 0 == n`, and the function returns `[-1, -1]` without touching `nums` at all.

**Verified numerically:** exhaustively on all 495 non-decreasing arrays over `{0,1,2,3}` of
length 0 through 8, against six targets each (2,970 cases); on 600 random arrays up to length
60; and on 200 arrays deliberately constructed as one large duplicate run, where the expected
`[first, last]` is known in closed form. Both boundary invariants were also asserted directly
against a linear oracle, and against `bisect_left`/`bisect_right`, on 500 random arrays across
13 targets each.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty array | `nums = []`, `target = 0` → `[-1, -1]` | `nums[0]` or `nums[first]` evaluated before checking the length; loops written as `high = n - 1` start at `-1` | Both loops skip (`0 < 0` is false), `first = 0 == n`, and the short-circuit returns before indexing |
| Target above everything | `[1,2,3]`, `target = 99` → `[-1, -1]` | `lower_bound` returns `n`; indexing `nums[n]` raises `IndexError`. Writing the guard as `nums[first] != target or first == n` still crashes | `first == n` is tested **first** in a short-circuiting `or` |
| Target below everything | `[5,6,7]`, `target = 1` → `[-1, -1]` | Assuming a returned index of 0 means "found at 0" | `first = 0` but `nums[0] = 5 != 1`, so the value check rejects it |
| Target in a gap | `[1,3,5,7]`, `target = 4` → `[-1, -1]` | Same as above; the boundary is a real index holding a *larger* value | `first = 2`, `nums[2] = 5 != 4` → `[-1, -1]` |
| Every element is the target | `[4,4,4,4,4]`, `target = 4` → `[0, 4]` | Find-then-expand walks all `n` elements; a search that stops at any match returns `[2, 2]` | `lower_bound = 0`, `upper_bound = 5`, so `[0, 4]` in 2 × 3 probes without touching the interior |
| Single element | `[1]`, `target = 1` → `[0, 0]`; `[1]`, `target = 2` → `[-1, -1]` | Off-by-one in the initial `high`; a loop condition of `low <= high` with `high = mid` spins forever here | `low=0, high=1` → one probe → `low = 0` or `1`, then the guard decides |
| Match only at the last index | `[2,5,5,9]`, `target = 9` → `[3, 3]` | `high = n - 1` conventions that can never reach index `n − 1`; `upper_bound` returning `n − 1` instead of `n` | `upper_bound` is allowed to return `n`, so `last = n − 1` |
| Extreme values | `[-10^9, -10^9, 10^9]`, `target = -10^9` → `[0, 1]` | `(low + high)` overflow in a fixed-width language | Python ints are arbitrary precision; in Java/C++ write `low + (high - low) // 2` |

---

# 14. Dry Run the Optimal Solution

`nums = [5, 7, 7, 8, 8, 10]` (`n = 6`), `target = 8`.

**`lower_bound(8)`** — flip point of the predicate `nums[i] >= 8`, whose pattern across the
array is `F F F T T T`:

| step | low | high | mid | `nums[mid]` | `nums[mid] < 8`? | action |
| ---: | --: | ---: | --: | ----------: | ---------------- | ------ |
| 1 | 0 | 6 | 3 | 8 | no | `high = 3` |
| 2 | 0 | 3 | 1 | 7 | yes | `low = 2` |
| 3 | 2 | 3 | 2 | 7 | yes | `low = 3` |
| — | 3 | 3 | — | — | — | `low == high` → return **3** |

Guard: `first = 3`, `3 != n`, and `nums[3] == 8` — the target is present.

**`upper_bound(8)`** — flip point of `nums[i] > 8`, whose pattern is `F F F F F T`:

| step | low | high | mid | `nums[mid]` | `nums[mid] <= 8`? | action |
| ---: | --: | ---: | --: | ----------: | ----------------- | ------ |
| 1 | 0 | 6 | 3 | 8 | yes | `low = 4` |
| 2 | 4 | 6 | 5 | 10 | no | `high = 5` |
| 3 | 4 | 5 | 4 | 8 | yes | `low = 5` |
| — | 5 | 5 | — | — | — | `low == high` → return **5** |

Result: `[3, 5 - 1] = [3, 4]`. Note that both searches probed index 3 first and went in
*opposite* directions from it — that is the `<` versus `<=` difference doing its job.

**The miss case,** `target = 6`:

| step | low | high | mid | `nums[mid]` | `nums[mid] < 6`? | action |
| ---: | --: | ---: | --: | ----------: | ---------------- | ------ |
| 1 | 0 | 6 | 3 | 8 | no | `high = 3` |
| 2 | 0 | 3 | 1 | 7 | no | `high = 1` |
| 3 | 0 | 1 | 0 | 5 | yes | `low = 1` |
| — | 1 | 1 | — | — | — | return **1** |

`first = 1`, which is a perfectly valid index — but `nums[1] = 7 != 6`, so the answer is
`[-1, -1]`. This is the case that shows why the search cannot be asked to report "not found"
itself: it correctly returned the *insertion point* for 6, and only the caller knows that an
insertion point is not a match.

---

# 15. How I Would Explain This While Coding

> "Because the array is sorted, all the `target`s form one contiguous block, and I want its two
> edges. The thing I want to avoid is ever walking inside the block — if I binary search to
> some occurrence and then step outwards, an array of a hundred thousand identical values costs
> me a hundred thousand steps.
>
> So instead of searching for the value, I search for a boundary. The predicate `nums[i] >=
> target` is false-then-true across a sorted array, and the point where it flips is the first
> occurrence. The predicate `nums[i] > target` flips one past the last occurrence. Those are
> the two searches, and the only difference between them is `<` versus `<=`.
>
> I'll use a half-open range `[low, high)` starting at `[0, n)`. The invariant is that
> everything left of `low` fails the predicate and everything at or right of `high` satisfies
> it. I probe the middle; if it fails I move `low` past it, if it holds I pull `high` down to
> it — down *to* it, not past it, because a passing `mid` might itself be the first one. When
> `low` meets `high`, that's the boundary.
>
> Then the presence check outside the search: if `first` is `n`, everything was smaller than
> the target, and I have to test that before I index — otherwise I'd read off the end. If
> `nums[first]` isn't the target, the boundary landed on a bigger value and the target isn't
> there. Either way `[-1, -1]`.
>
> Two logarithmic searches, `O(log n)` total, `O(1)` space, and the size of the duplicate block
> never enters the picture."

---

# 16. How I Should Code It in an Interview

1. Write `lower_bound` first, completely, and test it mentally on a one-element array before
   writing anything else. Everything downstream depends on it being right.
2. Use the **half-open** convention consistently: `high = n`, `while low < high`, `high = mid`,
   `return low`. Say "half-open" out loud — it tells the interviewer you know there is more
   than one convention and that mixing them is the trap.
3. Write `upper_bound` by copying `lower_bound` and changing `<` to `<=`. Say why that one
   character moves the boundary from the front of the block to the back.
4. Do the presence check **outside** the searches, in the stated order.
5. Return `[first, upper_bound(target) - 1]`.

Order-of-operations traps that actually bite here:

- **`first == n` must be tested before `nums[first]`.** Writing the guard the other way round
  (`if nums[first] != target or first == n`) crashes on `[1,2,3]` with `target = 99`. Python's
  `or` short-circuits left to right; that is the only thing protecting the index.
- **`high = mid`, never `high = mid - 1`, in the half-open form.** `mid - 1` discards a live
  candidate and you lose the first occurrence when it happens to be at `mid`.
- **`while low < high`, never `low <= high`, when the update is `high = mid`.** With `<=`, the
  state `low == high == mid` with a passing predicate sets `high = mid`, which changes nothing
  — infinite loop. The two conventions are `(low < high, high = mid)` and
  `(low <= high, high = mid - 1)`; each is fine, mixing them hangs.
- **Do not try to return `-1` from inside the binary search.** The search's job is to locate a
  boundary, which always exists. Presence is a separate, one-line question. Fusing them is
  what produces the four-branch versions that never quite work.
- **If you write a "find the last occurrence" search directly** — searching for the largest `i`
  with `nums[i] <= target`, using `low = mid` — you must bias the midpoint upward with
  `mid = (low + high + 1) // 2`, or it hangs when `high == low + 1`. This is the single most
  common infinite loop in binary search. Deriving `last` from `upper_bound - 1` avoids the
  whole issue, which is why it is the version to write under pressure.
- **In Java or C++, write `low + (high - low) / 2`.** `(low + high) / 2` overflows a 32-bit
  int for large arrays. In Python it cannot happen, but saying it costs three seconds and shows
  breadth.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [5,7,7,8,8,10], target = 8
Expected: [3,4]
The official happy path with duplicates. Catches a plain binary search that stops at the
first match it sees (would return [3,3] or [4,4]) and catches an off-by-one in
upper_bound - 1.
```

```text
nums = [], target = 0
Expected: [-1,-1]
The empty array is a legal input. Catches loops initialised with high = n - 1 = -1, and
catches any evaluation of nums[first] before the length guard.
```

```text
nums = [1,2,3], target = 99
Expected: [-1,-1]
Target above every element, so lower_bound returns n. Catches the missing (or misordered)
`first == n` guard — without it this raises IndexError rather than returning an answer.
```

```text
nums = [4,4,4,4,4], target = 4
Expected: [0,4]
Every element matches. Catches find-then-expand (correct but O(n) — 100,000 steps at
n = 10^5) and catches a lower_bound that stops at the first equality instead of the edge.
```

```text
nums = [1], target = 1   and   nums = [1], target = 2
Expected: [0,0], then [-1,-1]
Single element. Catches the `while low <= high` + `high = mid` infinite loop, which hangs
precisely here, and catches initial-bound off-by-ones.
```

```text
nums = [1,3,5,7], target = 4
Expected: [-1,-1]
Target strictly between two present values. lower_bound returns 2, a perfectly valid index
holding 5. Catches treating "the search returned an index" as "the target was found".
```

---

# 18. Common Interview Mistakes

- **Binary search to any match, then expand outward.** Correct, and it feels clever, but it is
  `O(n)` when the block is large — 100,000 steps on `[7] * 10^5`. Candidates then state
  `O(log n)` and are wrong about their own code, which is worse than writing the linear scan
  and admitting it.
- **Indexing before the bound check.** `nums[lower_bound(target)]` without `first == n` first
  is an `IndexError` on every input whose target exceeds the maximum. It is the single most
  common crash in this problem.
- **Mixing the two loop conventions.** `while low <= high` paired with `high = mid` hangs;
  `while low < high` paired with `high = mid - 1` skips the answer. Pick half-open and stay in
  it.
- **Forgetting the empty array.** `high = len(nums) - 1` starts at `-1`, and depending on the
  loop condition either returns nonsense or reads `nums[-1]`, which in Python silently reads
  the *last* element rather than raising. A silent wrong answer, not a crash.
- **Writing the "last occurrence" search directly with `low = mid` and a downward-biased
  midpoint.** Infinite loop whenever `high == low + 1`. If you must write it that way, the
  midpoint has to be `(low + high + 1) // 2`.
- **Trying to make the binary search return `-1`.** It conflates two questions and produces
  code with special cases at both ends of the array.
- **Using `nums.index(target)` for `first`** and claiming `O(log n)`. `list.index` is a linear
  scan.
- **Reaching straight for `bisect_left`/`bisect_right` without being able to write them.**
  Perfectly good production code and a fine *second* answer, but an interviewer choosing this
  problem is asking for the boundary logic specifically. Write it by hand, then mention the
  library equivalent.
- **Assuming the two boundaries need two independent full searches over `[0, n)`.** They do
  not — the second can start at `first`. Minor, but noticing it shows you understand what the
  first search proved.

---

# 19. Pattern Recognition

## Main Pattern

**Boundary binary search** — locate the flip point of a monotone predicate over an index
range, using a half-open interval and an explicit invariant. `lower_bound` / `upper_bound` are
the two canonical instances.

## What clues should make me think of it?

- **A sorted (or otherwise monotone) input and a query about position**, especially "first",
  "last", "smallest index such that", "insertion point", "count of values `<= x`".
- **Duplicates explicitly permitted** — the word "non-decreasing" rather than "increasing".
  Duplicates are what turn plain binary search into boundary binary search.
- **An explicit `O(log n)` requirement.** It is almost always this pattern or a variant.
- **A brute-force scan whose comparison result would let you conclude something about a whole
  prefix or suffix.** That is the signature of monotonicity, and monotonicity is the only
  precondition binary search actually needs — the array does not have to be sorted, the
  *predicate* has to be monotone.
- The answer being a **contiguous block** whose interior you do not care about.

## When should I NOT use this pattern?

- **When the predicate is not monotone.** "Find any local maximum" or "find a value equal to
  its index in an unsorted array" cannot be halved. Binary search on a non-monotone predicate
  gives a confidently wrong answer, not a slow one.
- **When the data is not randomly accessible** — a linked list has no `nums[mid]`, so binary
  search degrades to `O(n)` pointer chasing and you may as well scan.
- **When `n` is small and the code risk is not worth it.** For `n <= 100` inside a hot loop, a
  scan is often faster in practice and always faster to get right. Say this only if the
  problem does not demand `O(log n)`; here it does.
- **When you need many queries against the same array.** Preprocess into a hash map of value →
  `(first, last)` in `O(n)` and answer in `O(1)`.

## Related pattern

**Binary search on the answer** — problems where you binary search over a *value range* rather
than an array index, with a monotone feasibility predicate. *Koko Eating Bananas* (problem 12)
is the archetype in this list: "can Koko finish at speed `k`?" is false-then-true in `k`, and
the answer is the flip point. The loop skeleton is character-for-character the same as
`lower_bound`; only the predicate and the range change. Recognising that both are "find the
boundary of a monotone predicate" collapses a dozen problems into one template.

The adjacent family is **binary search on a rotated array** (*Find Minimum in Rotated Sorted
Array*, problem 70; *Search in Rotated Sorted Array*), where the global monotonicity is broken
but each probe still identifies a sorted half — a good contrast case, because there the
invariant is about which half is sorted rather than about a predicate flipping.

---

# 20. Interview Follow-Ups

**"Count the occurrences of `target`."**
`upper_bound(target) - lower_bound(target)`, with no presence check needed — if the target is
absent the two boundaries coincide and the count is 0. This is often the cleaner framing, and
it is why the half-open pair is the right mental model.

**"Return the insertion position if the target is absent."**
That is `lower_bound(target)` unchanged — the search already computes it. This is literally
*Search Insert Position* (LeetCode 35), which is this problem with the presence check deleted.

**"What if the array were strictly increasing?"**
`first == last` whenever the target exists, so one plain binary search suffices and the second
call is wasted work. Worth saying, because it identifies duplicates as the source of the
difficulty.

**"What if the array is enormous and you cannot get its length — say, an API you can only
index into?"**
Galloping (exponential) search first: probe indices `1, 2, 4, 8, …` until you overshoot the
target or run off the end, then binary search within the last doubling interval. Total
`O(log p)` where `p` is the answer's position — better than `O(log n)` when the target is near
the front. This is exactly how `Search in a Sorted Array of Unknown Size` is solved.

**"Can you do better than `O(log n)`?"**
Not with comparisons — see the decision-tree argument in section 11. With arithmetic on
near-uniform values, interpolation search averages `O(log log n)` but degrades to `O(n)` on
adversarial spacing. With `O(n)` preprocessing and `O(n)` space, a hash map answers in `O(1)`
per query.

**"What if the values were floats?"**
The two-search solution is unaffected. But the single-helper shortcut
`lower_bound(target + 1) - 1` breaks immediately, because `target + 1` is no longer "the next
representable value above the block". That trick is integer-only, and knowing why is the point
of the question.

**"Do it recursively."**
Straightforward, but it turns `O(1)` space into `O(log n)` stack for no gain, and Python's
call overhead makes it slower. I would write the iterative version and say this.

**"Find the first and last position in a 2-D sorted matrix (rows and columns sorted)."**
Different problem — treat the matrix as a single flattened sorted array if the rows are
globally ordered (`mid` maps to `(mid // cols, mid % cols)`), giving `O(log(mn))`. If only the
rows and columns are individually sorted, binary search does not apply and you use the
staircase walk from the top-right corner in `O(m + n)`.

---

# 21. Alternative Optimal Approach

Two variants worth knowing, both `O(log n)` time and `O(1)` space.

**(a) The standard library.** Python ships both boundary searches:

```python
from bisect import bisect_left, bisect_right
from typing import List


class SolutionBisect:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        first = bisect_left(nums, target)
        if first == len(nums) or nums[first] != target:
            return [-1, -1]
        return [first, bisect_right(nums, target) - 1]
```

`bisect_left` **is** `lower_bound`: the leftmost position where `target` could be inserted
while keeping the list sorted, i.e. the first index with `nums[i] >= target`. `bisect_right`
**is** `upper_bound`: the rightmost such position, i.e. the first index with
`nums[i] > target`. The names are about *where an insertion would go*; the semantics are
identical to the hand-written pair, including returning `len(nums)` when the target exceeds
everything — so the same presence guard is still required.

This is what to write in production, and what to mention after you have written the manual
version. Writing only this in an interview for *this* problem answers the wrong question:
the boundary logic is the thing being examined.

**(b) One helper, called twice.** Since the values are integers, "first index `> target`" is
the same as "first index `>= target + 1`", so `upper_bound` can be dropped entirely:

```python
from typing import List


class SolutionSingleHelper:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        def lower_bound(x: int) -> int:
            low, high = 0, len(nums)
            while low < high:
                mid = (low + high) // 2
                if nums[mid] < x:
                    low = mid + 1
                else:
                    high = mid
            return low

        first = lower_bound(target)
        if first == len(nums) or nums[first] != target:
            return [-1, -1]
        # Integer values only: the first index > target equals the first index >= target + 1.
        return [first, lower_bound(target + 1) - 1]
```

Half the code and only one invariant to defend, which is a genuine advantage under time
pressure. The cost is that it silently assumes integer values — with floats, `target + 1` skips
over any value strictly between `target` and `target + 1`, and the answer is wrong. State that
assumption when you use it.

Which to write: the explicit `lower_bound` / `upper_bound` pair from section 9. It is the
version that generalises (to floats, to arbitrary monotone predicates, to binary search on the
answer), and writing both makes the `<` versus `<=` distinction visible on the whiteboard,
which is the thing worth demonstrating.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Boundary binary search — half-open `lower_bound` and `upper_bound`
**Brute Force:** One scan remembering the earliest and the latest matching index
**Brute Time:** O(n) — and the problem explicitly forbids it
**Bottleneck:** A scan re-proves element by element what one comparison proves for a whole
prefix; and the tempting fix (binary search + expand outward) is still O(n) on a big duplicate
block — 100,000 steps on `[7] * 10^5`
**Key Insight:** Binary search finds the boundary of a **monotone predicate**, not a value.
`nums[i] >= target` flips at the first occurrence; `nums[i] > target` flips one past the last
**Optimal Algorithm:** `first = lower_bound(target)`; if `first == n or nums[first] != target`
return `[-1,-1]`; else return `[first, upper_bound(target) - 1]`
**Optimal Time:** O(log n) — 34 probes total at n = 10⁵, independent of block size
**Optimal Space:** O(1), iterative
**Invariant:** In `[low, high)`, everything before `low` fails the predicate and everything
from `high` on satisfies it; `low == high` is the flip point
**Main Edge Case:** empty array, and `target` above every element — both make `lower_bound`
return `n`
**Main Coding Trap:** Test `first == n` **before** `nums[first]`; and keep the half-open
convention pure — `while low < high` with `high = mid`, never mixed with `high = mid - 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files,
no notebooks. Searching by title (`Find First and Last Position of Element in Sorted Array`),
by LeetCode slug (`find-first-and-last-position-of-element-in-sorted-array`), by problem number
(34) and by normalised filename found nothing to compare against.

If an implementation appears later, the four things to check it against are: (a) does it find
the boundaries directly, or does it binary search to an arbitrary match and then expand — test
it on `[7] * 10^5` and count the steps; (b) is `first == n` checked before `nums[first]` is
read; (c) is the loop convention internally consistent (`low < high` with `high = mid`, or
`low <= high` with `high = mid - 1`), since mixing them either hangs or drops the answer; and
(d) does it return `[-1, -1]` on the empty array without touching `nums`.

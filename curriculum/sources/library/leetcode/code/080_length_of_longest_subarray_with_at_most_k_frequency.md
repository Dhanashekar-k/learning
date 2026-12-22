# Length of Longest Subarray With at Most K Frequency

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/length-of-longest-subarray-with-at-most-k-frequency
**Topics:** Array, Hash Table, Sliding Window
**Main Pattern:** Variable-size sliding window (shrink-on-violation) with a frequency map
**CSV Position:** 80
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and an integer `k`. Call a contiguous stretch of the
array **good** if, counting only the elements inside that stretch, no value appears more than
`k` times. We must return the length of the longest good stretch.

The details that actually change the code:

- **Contiguous.** "Subarray", not "subsequence". We may not skip elements in the middle. That
  single word is what makes a window legal and rules out sorting, picking, or any
  subset-style search.
- **The cap is per distinct value, and it is local to the window.** A value may appear a
  thousand times in the whole array; all that matters is how many copies fall between the two
  window ends. `[5,5,5,5,5,5,5]` with `k = 4` answers `4`, not `0` and not `7`.
- **`k >= 1` and `n >= 1`.** So a single element is always a good subarray, and the answer is
  never 0. There is no "no valid answer" case to handle.
- **We return a length**, not the subarray and not the indices.
- Constraints: `1 <= len(nums) <= 10^5`, `1 <= nums[i] <= 10^9`, `1 <= k <= len(nums)`.

What makes it hard: the obvious solution asks, for every possible starting index, "how far
right can I go before some value overflows?" — and answering that from scratch means
re-counting a stretch of the array that the previous start already counted. The difficulty is
noticing that the answer to that question moves *forward* as the start moves forward, and
never backward, so the counting can be shared.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, putting weight on **contiguous** and on **per-value** frequency.
2. Confirm the two things that decide the shape of the code: are we returning a length or the
   window itself, and is the answer allowed to be a single element.
3. Do one tiny example by hand where the answer is *not* the whole array, so you have proof
   you understood the constraint.
4. Name the O(n²) baseline and its cost before optimising.

Something you could actually say:

> "So a subarray is a contiguous block, and it's good if every value inside it shows up at
> most `k` times — the counts are only within the block, not across the whole array. I want
> the longest such block's length. Quick check with `[1,2,1,2,1,2,1,2]` and `k = 1`: any
> block of length 3 has a repeat, so the answer is 2. Since `k` is at least 1, a single
> element is always good, so the answer is never 0 — nice, no empty case to worry about.
> The direct approach is to fix a start, walk right until something overflows, and try every
> start — that's O(n²). Let me write that and then look at what it recomputes."

---

# 3. Clarifying Questions

- Do you want the length only, or should I also return the start and end indices of a best
  window? (Tracking the bounds is two extra lines, but only if you know up front.)
- If several windows tie for the longest, is any of them acceptable, or do you want the
  earliest?
- Will `k` be fixed for a single call, or will the same array be queried with many different
  `k` values? That changes whether a one-pass answer is enough or whether I should precompute.
- Are the values guaranteed hashable integers, or could they be arbitrary objects with an
  expensive `__eq__`? It changes the cost model of the map.
- Is `nums` allowed to be read-only? (I do not need to modify it, but worth confirming that a
  destructive approach is off the table.)

**Which constraints decide the algorithm:** `n` up to `10^5` is the whole story. An O(n²) scan
is up to `5 × 10^9` inner steps — hours in Python, and wrong even in C++. So the target is
O(n) or at worst O(n log n), which means each element may be touched only a constant number
of times. `nums[i]` up to `10^9` rules out a counting array indexed by value; frequencies have
to live in a hash map. And `k <= n` means `k` is never so large that the constraint is
vacuous by definition — although it *can* be large enough that the whole array is good, so the
code must handle "never shrink at all".

---

# 4. What Should I Notice?

### "Subarray" — the answer is an interval, described by two endpoints

An interval is defined by a start and an end. That immediately narrows the search space from
`2^n` subsets to `n²/2` intervals, and it means candidate solutions can be enumerated by
sweeping one endpoint. Any time the object you are optimising over is an interval and the
array must not be reordered, the two-pointer / sliding-window family is the first thing to
try — long before you think about sorting or dynamic programming.

### The goodness test is *downward closed* — this is the load-bearing observation

**If a subarray is good, then every subarray of it is good.** Removing elements can only
decrease each value's count, never increase it, so a cap of the form "≤ k copies of
everything" can never be broken by shrinking.

That property is exactly what licenses a sliding window, and it is worth saying out loud
because it is the thing an interviewer is listening for. Two concrete consequences:

- For a fixed start `i`, the set of valid ends is a **prefix**: good for every end up to some
  threshold `R(i)`, then bad forever after. So the inner loop of the brute force may `break`
  the first time it fails — it never needs to look further.
- `R` is **non-decreasing**: `R(i+1) >= R(i)`, because `[i+1, R(i)]` is a subarray of the good
  window `[i, R(i)]` and is therefore good too. So as the start marches right, the best end
  never marches left.

Downward-closed + "longest" is the signature of a variable-size window. Contrast it with a
problem like "longest subarray whose sum is exactly `S`" — that predicate is *not* downward
closed, and a window there is invalid reasoning.

### Growing the window by one changes exactly one count

When the right end moves from `right - 1` to `right`, only `nums[right]`'s count changes;
every other value's count is byte-for-byte the same. So if the window was good a moment ago,
**the only value that can possibly be over the limit now is `nums[right]`**. That kills any
need to scan the map for a maximum — the validity test is a single dictionary lookup.

### Values up to `10^9`

`counts = [0] * (max_value + 1)` is impossible. It has to be a `dict` (or `defaultdict`,
or `Counter`). Nothing else in the problem cares about the magnitude of the values — they are
pure labels, never compared or added — which is another hint that hashing, not ordering, is
the right tool.

### `k >= 1`

Guarantees the answer is at least 1, so `best = 0` initialised before the loop is always
overwritten. It also means there is no degenerate "k = 0, answer is 0" branch to write.

---

# 5. Brute-Force Approach

## Intuition

The answer is an interval, so enumerate intervals. Fix the start, walk the end rightwards
keeping a running frequency map, and stop the moment some value exceeds `k` — by the
downward-closed property, every longer window from this same start is also bad, so there is
nothing left to learn. Record the best length seen, then move the start one step right and
start counting again from scratch.

## Algorithm

1. `best = 0`.
2. For each `start` from `0` to `n - 1`:
3. &nbsp;&nbsp;Create an empty frequency map `count`.
4. &nbsp;&nbsp;For each `end` from `start` to `n - 1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;Increment `count[nums[end]]`.
6. &nbsp;&nbsp;&nbsp;&nbsp;If `count[nums[end]] > k`, `break` — this start is exhausted.
7. &nbsp;&nbsp;&nbsp;&nbsp;Otherwise update `best` with `end - start + 1`.
8. Return `best`.

## Python Code

```python
from collections import defaultdict
from typing import List


class BruteForceSolution:
    def maxSubarrayLength(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = 0

        for start in range(n):
            count = defaultdict(int)
            for end in range(start, n):
                count[nums[end]] += 1
                if count[nums[end]] > k:
                    break          # every longer subarray from `start` is also invalid
                best = max(best, end - start + 1)

        return best
```

## Time Complexity

The outer loop runs `n` times. For a fixed `start`, the inner loop runs until the first
violation, which in the worst case never happens — if every value in `nums` is distinct, no
count ever reaches 2, the `break` never fires, and the inner loop runs all `n - start`
iterations. Summing gives `n + (n-1) + ... + 1 = n(n+1)/2` iterations, each doing one hash
increment and one comparison. That is **O(n²)**.

The `break` is a genuine improvement in easy cases — with `k = 1` and an array of all-equal
values, each inner loop dies after 2 steps and the whole thing is O(n) — but it is not a
worst-case improvement, and worst case is what the constraints test.

## Space Complexity

**O(n)** auxiliary. The map is rebuilt per start, but a single map can hold up to `n` distinct
keys (all-distinct input). It is O(n) *at any moment*, not cumulatively, since each start's
map is discarded before the next one is built.

## Why This Approach Is Too Slow / Not Ideal

`n = 10^5` gives roughly `5 × 10^9` inner iterations. That is not a constant-factor problem;
it is the wrong complexity class.

And the wasted work is very specific: **the map is thrown away and rebuilt from scratch for
every start.** The window for `start = 0` counts `nums[0..R(0)]`. The window for `start = 1`
then counts `nums[1..R(1)]` — and since `R(1) >= R(0)`, that second count re-visits every
single element of `nums[1..R(0)]`, all of which the first pass already counted. We are
recomputing an almost-identical multiset `n` times over, and each rebuild costs O(n).

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and they are worth separating.

**(a) The frequency map is rebuilt.** Going from `start` to `start + 1` changes the multiset
of the window by exactly one element — the one leaving on the left. Yet the brute force
discards the entire map and recounts. If the window is long, that is O(n) work to express a
change of size 1.

**(b) The right endpoint is re-walked.** `R(start)` and `R(start + 1)` are usually close
together — often identical — but the brute force rediscovers the right endpoint from
`start` every time, walking over ground the previous iteration already covered.

Both are the same underlying waste: information computed at step `start` is deleted before
step `start + 1` can use it.

## What information do I wish I had?

> "When I slide the start from `i` to `i + 1`, I wish I could *edit* my frequency map instead
> of rebuilding it — decrement one count and be done. And I wish I could resume the right
> endpoint from where the previous start left it, instead of restarting the scan."

Both wishes are granted by the same fact, and it is worth being explicit about why:

**Monotonicity.** Because goodness is downward closed, `R(i + 1) >= R(i)` — proved in one
line: `[i+1, R(i)]` sits inside the good window `[i, R(i)]`, so it is good, so the best end
reachable from `i + 1` is at least `R(i)`. Therefore the right endpoint **never moves
backwards**. Equivalently, looking at it from the other side: define `L(j)` as the smallest
start such that `[L(j), j]` is good; `L` is non-decreasing in `j` for the same reason.

That is the entire licence for a sliding window. If `R` could ever decrease, a forward-only
two-pointer sweep would skip valid windows and the whole approach would be wrong. Say this
sentence in the interview; it is the difference between "I recognised the pattern" and "I know
why the pattern applies".

## What data structure or technique provides that?

**A hash map of counts that is maintained incrementally, driven by two forward-only
pointers.** Concretely:

- `right` advances one step per outer iteration; adding `nums[right]` is one `+= 1`.
- `left` advances only when forced; removing `nums[left]` is one `-= 1`.
- The map is never rebuilt, never copied, never scanned.

There is a second, smaller insight that makes the validity check O(1) rather than O(distinct
values). After incrementing `count[nums[right]]`, **every other count is unchanged**, so if
the window was good before this step, the only possible violator is `nums[right]` itself. The
shrink loop therefore watches exactly one value:

```
while count[nums[right]] > k:   # not: while max(count.values()) > k
```

Writing `max(count.values())` would be correct but would cost O(d) per step and drag the whole
algorithm back to O(n·d) — a genuinely common way to write an "O(n) sliding window" that is
not O(n).

## What complexity does that remove?

It removes the rebuild and the re-walk together. `right` takes exactly `n` steps over the
whole run. `left` starts at 0, only ever increases, and is bounded above by `n` — so across
the *entire* run it takes at most `n` steps, no matter how it is distributed across
iterations. Total pointer movement is at most `2n`, and each step is one O(1) hash operation.

**O(n²) → O(n)**, with space unchanged at O(n). Note that the per-iteration cost is *not*
O(1) — a single iteration can drag `left` a long way — so the right word is **amortized**:
the total is O(n) because the total pointer movement is bounded, even though one iteration can
be expensive.

---

# 7. Optimal Approach

## Core Idea

Sweep `right` from left to right. Maintain a window `[left, right]` and a map holding the
exact frequency of every value inside it. After adding `nums[right]`, if that value now
appears more than `k` times, walk `left` forward — decrementing counts as elements leave —
until it appears exactly `k` times again. Then the window is good, and it is the *longest*
good window that ends at `right`, so measure it and move on.

## Why This Works

Every good subarray ends somewhere. So if, for each possible right endpoint `j`, we compute
the longest good window ending at `j`, the maximum of those `n` numbers is the answer — no
good subarray can escape, because it ends at some `j` and is contained in the longest good
window ending at `j`.

The algorithm computes exactly that quantity at each `j`, and it does so without restarting,
because `L(j)` is non-decreasing: the correct left boundary for `j` is never to the left of
the correct left boundary for `j - 1`, so resuming `left` where we left it can never overshoot
a valid window.

## Invariant

At the point where the length is recorded (immediately after the shrink loop, for the current
`right`):

1. `count[v]` equals the number of occurrences of `v` in `nums[left..right]`, for every `v`
   ever seen. (Values no longer in the window sit at count 0 rather than being deleted; that
   is harmless because nothing in this algorithm reads `len(count)`.)
2. `nums[left..right]` is good — every count is `<= k`.
3. `left` is the **smallest** index for which (2) holds. Nothing to the left of it could have
   been included.
4. `left` never decreases, and `right` never decreases.

Property 3 is the one that makes the recorded length maximal rather than merely valid;
properties 1 and 4 are what make it cheap.

Why the shrink loop restores property 2 by watching a single value: before the increment, the
window `[left, right-1]` satisfied (2). The increment changed exactly one count. So the only
possible violation is `count[nums[right]] > k`, and repairing that one count repairs the whole
window. Why it does not overshoot property 3: the loop stops the *instant* that count returns
to `k`, and the previous position of `left` was still invalid, so the stopping point is the
first valid one.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `count`, an empty map from value to its number of occurrences in the current window.
   Use `defaultdict(int)` so a missing key reads as 0.
2. Set `left = 0` and `best = 0`.
3. Loop `right` over the array indices, with `value = nums[right]`.
4. Increment `count[value]` — the element has entered the window.
5. While `count[value] > k`:
   - decrement `count[nums[left]]` — that element is leaving the window;
   - increment `left`.
   Read `nums[left]` *before* moving `left`, or you will decrement the wrong value's count.
6. The window `[left, right]` is now good. Update
   `best = max(best, right - left + 1)`.
7. After the loop, return `best`.

Two ordering rules are doing real work here: the increment in step 4 must happen before the
test in step 5 (you cannot test a count you have not updated), and the measurement in step 6
must happen after step 5 (or you will measure a window that is currently illegal).

---

# 9. Optimal Python Solution

```python
from collections import defaultdict
from typing import List


class Solution:
    def maxSubarrayLength(self, nums: List[int], k: int) -> int:
        count = defaultdict(int)   # value -> how many copies sit inside the window
        left = 0
        best = 0

        for right, value in enumerate(nums):
            count[value] += 1

            # Only `value` can be over the limit: every other count is unchanged by this step.
            while count[value] > k:
                count[nums[left]] -= 1
                left += 1

            best = max(best, right - left + 1)

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.**

Derive it from pointer movement rather than from loop nesting, because the nesting is
misleading here. `right` is advanced by the `for` statement exactly `n` times. `left` is
initialised to 0, is only ever incremented, and can never exceed `right <= n - 1`; therefore
the body of the `while` loop executes at most `n` times **in total across the entire run**,
not per iteration. Total pointer movement is bounded by `2n`.

Each individual step does a constant number of dictionary operations — one increment, one
comparison, and at most one decrement — each O(1) expected for integer keys. So the total is
O(n) expected.

The word "amortized" matters when narrating this: some iterations are expensive (in
`[8,1,1,1,1,1,1,8,8]` with `k = 2`, one iteration moves `left` twice), but they are paid for
by the iterations that move `left` not at all. The honest caveat is the usual one for hash
maps — O(1) is *expected*, not worst case; adversarial hash collisions would degrade it.

## Space Complexity

**O(d)** where `d` is the number of distinct values that have entered the window, bounded by
**O(n)** when every element is distinct. There is no recursion, so no stack cost, and the
input is not copied.

A small note worth making out loud: keys whose count falls to 0 are left in the map rather
than deleted. That is deliberate — deleting costs time and buys nothing, *because this
algorithm never asks how many distinct values are in the window*. In problems that do ask that
(Fruit Into Baskets, #29, whose loop condition is `len(count) > 2`), leaving stale zero-count
keys is a genuine bug. Knowing which of the two situations you are in is the point.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must read every element. Suppose
one skipped `nums[m]` entirely; an adversary could set `nums[m]` either to a fresh value never
seen elsewhere (extending a good window through position `m`) or to a value that already
appears `k` times on both sides of `m` (splitting it). The two cases have different answers
and are indistinguishable to an algorithm that never read position `m`. So Ω(n) reads are
necessary, and this algorithm is O(n).

**Space: not provably forced, but O(n) is the price of one pass.** Getting to O(1) extra space
would mean detecting repeated values without remembering any, and with values up to `10^9` and
no ordering available, there is no known way to do that in linear time. Sorting does not help
either — it destroys the contiguity the problem is built on. So this is the standard
interview-optimal solution: linear time, linear space, with the space being the cost of the
frequency bookkeeping.

---

# 12. Correctness Reasoning

**Everything measured is legal.** The length is recorded only after the `while` loop has
exited, and the loop's exit condition is `count[value] <= k`. Combined with invariant 1 (the
map mirrors the window exactly) and the fact that only `value`'s count moved during this
iteration, every count in the window is `<= k` at the moment of measurement. So `best` is
never set from an illegal window — the answer can never be too large.

**Nothing legal is missed.** Let `[i, j]` be any good subarray. Consider the iteration where
`right = j`. By invariant 3, `left` is the smallest index with `[left, j]` good. Since `[i, j]`
is good, `i >= left`, hence `j - i + 1 <= j - left + 1`, and that larger value is exactly what
we compare into `best` on this iteration. So `best` is at least the length of every good
subarray — the answer can never be too small.

Together: `best` equals the maximum length of a good subarray.

**The shrink loop cannot run off the end.** If `count[value] > k` then at least `k + 1 >= 2`
copies of `value` sit in `[left, right]`, so `left < right` and there is something to remove.
Each pass removes one element and strictly decreases the window, and removing the copy of
`value` at position `left` eventually brings its count down; in the worst case `left` reaches
`right`, at which point `count[value] == 1 <= k` and the loop stops. So `left <= right` always
holds and the recorded length is at least 1.

**Termination.** The outer `for` is bounded by `n`; the inner `while` strictly increases
`left`, which is bounded above by `right`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `nums = [7], k = 1` | Returning 0 because `best` was never updated | `right = 0` gives a good window of width 1, so `best = 1` |
| All values equal, `k < n` | `nums = [4,4,4,4,4,4], k = 2` | Forgetting that the window can be forced to stay tiny | Every step past the second shrinks by one, holding the width at exactly `k = 2` |
| All values distinct | `nums = [9,3,1,8,2,7], k = 1` | Shrinking on a value at exactly `k`, not above it | `count[value]` is 1, never `> 1`, so `left` stays at 0 and the answer is `n = 6` |
| A value sitting at exactly `k` | `nums = [1,1,2,2,2], k = 2` | Using `>=` instead of `>` in the shrink test | Only a *third* 2 triggers the loop; the capped-but-legal 1s never do. Answer 4 |
| Best window touches the last index | `nums = [5,5,5,1,2,3,4], k = 2` | An early `return` or `break` after the first shrink | The scan always runs to the end; `best` is a running maximum, answer 6 |
| `left` must move twice in one step | `nums = [8,1,1,1,1,1,1,8,8], k = 2` | Writing `if` instead of `while` | At `right = 3` the loop runs twice, past the 8 and past the first 1. Answer 4 |
| Values up to `10^9` | `nums = [10**9, 10**9, 1, 10**9], k = 2` | Indexing a fixed-size counting array by value | A `dict` keys on the value directly; magnitude is irrelevant. Answer 3 |
| Maximum size, all distinct | `nums = list(range(10**5)), k = 1` | O(n²) brute force times out; also, `left` overshooting | No count ever exceeds 1, the window never shrinks, answer `10^5` in one pass |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 2, 3, 1, 2, 3, 1, 2]`, `k = 2` (official example 1, answer 6)

| right | value | count after `+= 1` | shrink? | left | width | best |
| ----: | ----: | ------------------ | ------- | ---: | ----: | ---: |
| 0 | 1 | `{1:1}` | no | 0 | 1 | 1 |
| 1 | 2 | `{1:1, 2:1}` | no | 0 | 2 | 2 |
| 2 | 3 | `{1:1, 2:1, 3:1}` | no | 0 | 3 | 3 |
| 3 | 1 | `{1:2, 2:1, 3:1}` | no (2 ≤ 2) | 0 | 4 | 4 |
| 4 | 2 | `{1:2, 2:2, 3:1}` | no | 0 | 5 | 5 |
| 5 | 3 | `{1:2, 2:2, 3:2}` | no | 0 | 6 | **6** |
| 6 | 1 | `{1:3, ...}` → 3 > 2 | drop `nums[0]=1` → `{1:2,...}` | 1 | 6 | 6 |
| 7 | 2 | `{2:3, ...}` → 3 > 2 | drop `nums[1]=2` → `{2:2,...}` | 2 | 6 | 6 |

Return **6**. Notice the last two rows: the window slides without growing or shrinking in
width. That is what "the answer stopped improving" looks like from the inside.

A second, shorter trace showing why the loop must be a `while` — `nums = [1, 2, 2, 1]`,
`k = 1`, answer 2:

| right | value | count after `+= 1` | shrink | left | width | best |
| ----: | ----: | ------------------ | ------ | ---: | ----: | ---: |
| 0 | 1 | `{1:1}` | no | 0 | 1 | 1 |
| 1 | 2 | `{1:1, 2:1}` | no | 0 | 2 | 2 |
| 2 | 2 | `{1:1, 2:2}` → 2 > 1 | drop `nums[0]=1`, still 2 > 1; drop `nums[1]=2` → `{2:1}` | 2 | 1 | 2 |
| 3 | 1 | `{1:1, 2:1}` | no | 2 | 2 | 2 |

At `right = 2` the loop body ran **twice**. A version using `if` would have stopped after one
removal, left `left = 1`, and gone on to report 3 — a window containing two 2s. See section 18.

---

# 15. How I Would Explain This While Coding

> "The brute force fixes a start and walks right until a count overflows, then restarts — that
> is O(n²) and the waste is that it rebuilds the frequency map every time. The reason I can
> avoid the rebuild is that the constraint is downward closed: if a window is good, every
> sub-window of it is good, because dropping elements only lowers counts. That means the
> furthest valid right end is a non-decreasing function of the start, so neither pointer ever
> needs to move backwards, and I can keep one map and edit it.
>
> So I'll sweep `right` across the array. Each step I add `nums[right]` to the map. Now here is
> the second observation: adding one element changes exactly one count, so if the window was
> legal a moment ago, the only value that can be illegal now is the one I just added. I don't
> need to scan the map for a maximum — I look at that single count. While it's above `k`, I
> pull elements off the left, decrementing as I go, and stop the moment it's back to `k`.
> Then the window is the longest legal one ending here, so I take its width against my
> running best.
>
> It's a `while`, not an `if`, because one arrival can force several departures. And for the
> complexity — `right` moves `n` times, `left` only moves forward and is bounded by `n`, so
> total movement is at most `2n` regardless of how it's distributed. That's amortized O(n)
> time, O(n) space for the map."

---

# 16. How I Should Code It in an Interview

1. `from collections import defaultdict`, then `count = defaultdict(int)`. Say what it maps:
   value → occurrences **inside the current window**. Naming the scope prevents the classic
   confusion with global frequencies.
2. Initialise `left = 0` and `best = 0` before the loop.
3. `for right, value in enumerate(nums):` — pulling `value` out with `enumerate` means you
   write `nums[right]` once instead of four times, which is where typos live.
4. `count[value] += 1` first. Expand the window before you validate it.
5. The shrink loop, in this exact order:
   ```python
   while count[value] > k:
       count[nums[left]] -= 1
       left += 1
   ```
6. `best = max(best, right - left + 1)` — **after** the loop.
7. Return `best`.

The order-of-operations traps that actually bite here:

> **`while`, not `if`.** This is the trap for this specific problem, and it is subtle because
> the `if` version is *correct* for the closely related "at most `k` of one thing" problems
> (Max Consecutive Ones III, Longest Repeating Character Replacement), where the budget is a
> single scalar and dropping any element repays it. Here the budget is per value, and dropping
> the leftmost element may repay a completely different value's budget while the actual
> violator stays over the limit. Counterexample: `nums = [1,2,2,1], k = 1`. The `if` version
> reports **3**; the answer is **2**.

> **Shrink before you measure.** Putting `best = max(...)` above the `while` measures a window
> that is currently illegal. On `[1,2,2]` with `k = 1` that reports 3.

> **Read `nums[left]` before incrementing `left`.** Writing `left += 1` first and then
> `count[nums[left]] -= 1` decrements the count of the element that just *entered* the window
> rather than the one that left. It happens to give the right answer on some inputs, which is
> what makes it dangerous.

> **Test the single value, not the whole map.** `while max(count.values()) > k` is correct and
> is O(distinct) per step; on all-distinct input that is O(n) per step and O(n²) overall — the
> exact complexity you just claimed to have escaped.

> **Do not `del` zero-count keys "for tidiness".** It is wasted work here. It is *required* in
> the sibling problem where the loop condition reads `len(count)`. Know which one you are in.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,2,3,1,2,3,1,2], k = 2
Expected: 6
The happy path from the statement. Catches an off-by-one in `right - left + 1`
and a `best` that is initialised or updated wrongly.
```

```text
nums = [1,2,2,1], k = 1
Expected: 2
The `if`-instead-of-`while` killer. The buggy version answers 3 by leaving a window
that still holds two 2s. Nothing shorter exposes this.
```

```text
nums = [1,1,2,2,2], k = 2
Expected: 4
A value sitting at exactly k must not trigger shrinking. Catches `>=` where `>` belongs,
which would answer 2 or 3 here.
```

```text
nums = [5,5,5,5,5,5,5], k = 4
Expected: 4
Every element identical, so the window is pinned at exactly k and slides forever.
Catches a `left` that overshoots and a `best` recomputed instead of accumulated.
```

```text
nums = [7], k = 1
Expected: 1
Minimum input. Catches returning 0 from an unentered loop, and any code path that
assumes at least two elements before measuring.
```

```text
nums = list(range(100000)), k = 1
Expected: 100000
Maximum scale with no violations at all — the window never shrinks. Catches an O(n^2)
solution by timing out, and catches a shrink condition that fires when it should not.
```

---

# 18. Common Interview Mistakes

- **Using `if` instead of `while` for the shrink.** The single most damaging error here,
  because it is imported from problems where it *is* valid. In Max Consecutive Ones III the
  budget is one scalar ("number of zeros"), and evicting any element repays at most one unit,
  so a one-step slide restores legality and the window is allowed to merely slide rather than
  shrink. Here the budget is per value, and evicting `nums[left]` may repay a value that was
  not over budget at all. On `[1,2,3,3,2,1]` with `k = 1` the `if` version answers 4 while the
  truth is 3; the minimal counterexample is `[1,2,2,1], k = 1`, answering 3 instead of 2.
- **Checking `max(count.values()) > k`.** Correct, but silently quadratic. If you say "O(n)"
  and then write this, the claim is false and a good interviewer will catch it.
- **Recording the width before the window is repaired**, so an illegal window gets measured.
- **Decrementing the wrong count** by advancing `left` before reading `nums[left]`.
- **Deleting keys when their count hits zero and then using `len(count)` for something.**
  Either the delete is pointless (this problem) or its absence is a bug (the `len(count)`
  problems) — mixing the two up produces code that works on the samples and fails on the
  judge.
- **Treating "at most `k` times" as a global property of the array** rather than of the window
  — for instance, precomputing `Counter(nums)` once and consulting it inside the loop. That
  answers a different question entirely.
- **Confusing this with "at most `k` distinct values"** (LC 340). That problem's shrink
  condition is `len(count) > k` and it needs the zero-count keys deleted; this one's is
  `count[value] > k` and it does not.
- **Returning the window instead of its length**, or returning `left`/`right`. Re-read the
  return type.
- **Jumping straight to "this is a sliding window"** without stating why the window is legal.
  The downward-closure argument is the actual content of a Medium like this one; the code is
  eight lines.

---

# 19. Pattern Recognition

## Main Pattern

**Variable-size sliding window with a hash-map of frequencies, shrink-on-violation.**
The canonical shape: expand the right edge unconditionally, repair from the left with a
`while`, measure after repairing.

## What clues should make me think of it?

- The answer is a **contiguous** interval and the array must not be reordered.
- The validity predicate is **downward closed** — true for a block implies true for every
  sub-block. Phrases that signal this: "at most", "no more than", "fewer than", "contains at
  most k distinct", "sum ≤ S with non-negative values". If you can shrink your way out of
  trouble, a window works.
- You are asked for the **longest** (or the **count**) of such intervals, not for a specific
  one.
- The check that decides validity can be maintained incrementally as elements enter and leave
  — counts, sums, distinct-counts, min/max via a monotonic deque.

## When should I NOT use this pattern?

- When the predicate is **not** downward closed. "Longest subarray with sum exactly `S`", or
  any problem with negative numbers and a sum lower bound, breaks the monotonicity: shrinking
  can turn a bad window good and back again, so a forward-only `left` skips answers. Prefix
  sums plus a hash map is the tool there.
- When you need the **shortest** window satisfying an *upward*-closed predicate ("sum ≥ S").
  A window still works, but the roles flip — you shrink while still valid and record then.
  Getting this backwards is a classic bug.
- When the array may be reordered or the answer is a subsequence — sorting, greedy, or DP.
- When `k` varies per query over the same array. One pass answers one `k`; many queries want
  precomputation.

## Related pattern

**Fruit Into Baskets (#29) / Longest Substring Without Repeating Characters (#3)** are the
same machine with a different validity test: `len(count) > 2` and `count[c] > 1` respectively.
This problem sits exactly between them — indeed `k = 1` here *is* problem #3 generalised from
characters to integers. Going the other direction, **Longest Repeating Character Replacement**
and **Max Consecutive Ones III** use a scalar budget rather than a per-key one, which is why
the `if`-instead-of-`while` shortcut is legal there and illegal here. That contrast is the
most useful thing to carry away from this problem.

---

# 20. Interview Follow-Ups

**"Return the subarray itself, not just its length."**
Track the winning bounds alongside the maximum: when `right - left + 1 > best`, store
`best_left, best_right = left, right`. Return `nums[best_left:best_right + 1]`. Note the
strict `>` — it keeps the *earliest* longest window, which is usually what people mean by
"the" answer.

**"Count how many good subarrays there are, instead of the longest."**
Same loop, different accumulator: after the shrink, every subarray ending at `right` and
starting at or after `left` is good, and there are `right - left + 1` of them. So
`total += right - left + 1`. This works precisely because of downward closure — the good
starts for a fixed end form a contiguous suffix. Still O(n).

**"What if the cap were on the number of *distinct* values instead of on each value's count?"**
That is LC 340. The shrink condition becomes `while len(count) > k`, and now you **must**
`del count[v]` when a count reaches 0, otherwise `len(count)` overcounts and the window never
grows. Same skeleton, one genuinely different detail.

**"What about *exactly* `k` occurrences allowed for some value?"**
Standard trick: `exactly(k) = atMost(k) - atMost(k - 1)` when counting subarrays. It does not
transfer to "longest", though — the longest window with at most `k` and the longest with at
most `k-1` are not subtractable. For "longest with exactly", you generally need a different
formulation.

**"The values are guaranteed to be between 1 and 100. Anything change?"**
Swap the `dict` for a fixed `[0] * 101` list. Same asymptotics, meaningfully faster constant,
and now `O(1)` extra space in the formal sense since the array size no longer depends on `n`.

**"`nums` is a stream and you cannot store it."**
The window itself is a suffix of what you have seen, so you must retain the window's elements
to be able to evict them — that is inherent, not an implementation choice. You can bound
memory only if you bound the window, e.g. with a fixed-size window question instead.

**"Can you answer many different `k` values quickly?"**
The answer is monotone non-decreasing in `k`, which gives you a sanity check and lets you
binary-search for "the smallest `k` achieving length `L`". Answering all `k` from 1 to `n` by
just running the sweep `n` times is O(n²); doing better needs offline techniques and is well
past what a 45-minute interview expects — say that, rather than inventing something.

---

# 21. Alternative Optimal Approach

**Jump the left pointer directly, using per-value occurrence lists.**

Instead of walking `left` forward one element at a time, compute where it *must* be. Keep, for
each value, the list of indices where it has appeared. When `nums[right]` arrives and its
occurrence list has more than `k` entries, the window may retain only the last `k` of them, so
`left` must start strictly after the `(k+1)`-th most recent occurrence:

```python
from collections import defaultdict
from typing import List


class JumpLeftSolution:
    def maxSubarrayLength(self, nums: List[int], k: int) -> int:
        occurrences = defaultdict(list)   # value -> every index where it has appeared
        left = 0
        best = 0

        for right, value in enumerate(nums):
            occurrences[value].append(right)
            spots = occurrences[value]

            if len(spots) > k:
                # The window may keep only the last k copies of `value`, so it has to
                # start strictly after the (k+1)-th most recent one.
                left = max(left, spots[-(k + 1)] + 1)

            best = max(best, right - left + 1)

        return best
```

- **Time: O(n).** One append and one indexed read per element; the `max` keeps `left`
  monotone.
- **Space: O(n)** for the occurrence lists — strictly more than the counting version in
  practice, since it stores every index rather than one integer per distinct value.
- **Correctness:** `left = max(left, ...)` is what makes it safe. Constraints for other values
  were enforced when *their* last occurrence was processed, and since `left` only ever moves
  right, those constraints stay satisfied. Dropping the `max` and assigning directly would let
  `left` jump backwards and re-admit an earlier violation.

Why the counting version is the better interview answer: it is shorter, its space is bounded
by distinct values rather than by `n`, and its shrink loop generalises unchanged to
`len(count) > k`, prefix sums, and every other window variant. The jump version is worth
knowing because it is the same idea used in the "last seen index" solution to Longest
Substring Without Repeating Characters, and because it is the right shape when evicting an
element is expensive rather than O(1).

**A third variant to know about and reject:** the "non-shrinking window" trick — replace the
`while` with a plain `if` and return `n - left`. It is a genuinely correct and elegant
solution to Max Consecutive Ones III and Longest Repeating Character Replacement. It is
**wrong here**, for the reason given in section 18: `[1,2,2,1]` with `k = 1` returns 3 instead
of 2. Being able to say precisely *why* a familiar trick does not transfer is worth more than
knowing the trick.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Variable-size sliding window + frequency map, shrink on violation
**Brute Force:** Fix each start, extend right with a fresh count map, break on the first
overflow
**Brute Time:** O(n²) — all-distinct input never triggers the break
**Bottleneck:** The count map is rebuilt from scratch for every start, re-counting the same
elements `n` times
**Key Insight:** Goodness is downward closed (shrinking never breaks it), so the furthest
valid right end is non-decreasing in the start — both pointers can move forward only. And
adding one element changes one count, so the only possible violator is the element just added
**Optimal Algorithm:** For each `right`: `count[value] += 1`; `while count[value] > k`: drop
`nums[left]`, `left += 1`; then `best = max(best, right - left + 1)`
**Optimal Time:** O(n) amortized expected — `right` moves `n` times, `left` at most `n` times
in total
**Optimal Space:** O(distinct values) ≤ O(n)
**Invariant:** After the shrink, `left` is the smallest index with `nums[left..right]` good,
and `count` mirrors that window exactly
**Main Edge Case:** `[1,1,2,2,2], k = 2` — a value sitting at exactly `k` must not shrink
**Main Coding Trap:** `while`, not `if` — `[1,2,2,1], k = 1` answers 3 instead of 2

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by the LeetCode slug
(`length-of-longest-subarray-with-at-most-k-frequency`), by problem number 2958 and by the
normalised filename turned up nothing to audit.

If an implementation shows up here later, four things decide whether it is correct rather than
merely passing: (a) is the shrink a `while` and not an `if` — check it against
`[1,2,2,1], k = 1`; (b) is the validity test a single lookup `count[value] > k` rather than
`max(count.values())`, which would silently make it quadratic; (c) is the length recorded
after the shrink, not before; (d) is `nums[left]` read before `left` is advanced.

# Top K Frequent Elements

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/top-k-frequent-elements
**Topics:** Array, Hash Table, Divide and Conquer, Sorting, Heap (Priority Queue), Bucket Sort, Counting, Quickselect
**Main Pattern:** Count with a hash map, then bucket sort by frequency (counting sort on a bounded integer key)
**CSV Position:** 9
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums` and an integer `k`, return the `k` values that occur most often.
Return the **values**, each once, in any order.

The wording and constraints that actually change the code:

- **"You may return the answer in any order."** The output is a *set*, not a ranking. Any
  algorithm producing a total order over the distinct values does more work than asked — this
  clause is the problem quietly telling you not to sort.
- **"The answer is guaranteed to be unique."** No frequency tie straddles the k-th boundary, so
  there is no tie-break rule to design.
- **`k` is in `[1, the number of unique elements]`.** Never more than exists, so there is no
  "not enough elements" branch.
- **`1 <= nums.length <= 10^5`** and **`-10^4 <= nums[i] <= 10^4`**. The value range is the
  interesting one: only 20 001 distinct values are possible, so `u <= min(n, 20001)` even at
  maximum `n`.
- **The follow-up is part of the question:** *"Your algorithm's time complexity must be better
  than O(n log n)."* Not a bonus — it names the solution the interviewer wants and rules out the
  one most people write first.

Throughout, I will use `n = len(nums)` and `u =` the number of distinct values, with `k <= u <= n`.

What makes it hard is *not* the counting — that part is a one-liner. The difficulty is the
**selection**: pulling the top `k` out of `u` frequency-tagged values without paying for a full
ordering of all `u` of them.

---

# 2. What Should I Say First in an Interview?

1. Restate it, stressing that the output is an unordered set of *values*.
2. Split the problem out loud into its two independent phases — **count**, then **select** — and
   say that they have separate costs, so they get optimised separately.
3. Name the obvious solution (count with a hash map, sort the counts) and its cost, then
   immediately point at the follow-up that forbids it.
4. Walk a tiny example.

Something you could actually say:

> "So I need the `k` values that appear most often, and order doesn't matter, so I'm producing a
> set rather than a ranking. There are really two steps: get a frequency for every distinct
> value, then pick the top `k` of those. Counting is easy — one pass with a hash map, O(n). The
> interesting part is the second step. The obvious move is to sort the distinct values by count,
> which is O(u log u), but the follow-up explicitly asks for better than O(n log n), and it's
> also doing too much: sorting orders *all* the values when I only need to know which `k` are on
> top, and I don't even need those in order. On `[1,1,1,2,2,3]` with k=2 the counts are
> 1→3, 2→2, 3→1, so the answer is `[1,2]`. Let me start with the naive version and then attack
> the sort."

---

# 3. Clarifying Questions

- **What should happen on a tie at the `k`-th position?** LeetCode guarantees the answer is
  unique, but that guarantee is exactly the kind that disappears in production. Worth agreeing
  whether any valid set is acceptable, or whether ties break by value.
- **Is this one query, or will `k` change repeatedly over the same array?** A single query wants
  the O(n) pass below; repeated queries over a fixed array want the frequency ordering computed
  once and reused.
- **Are the values guaranteed to be small integers, or could they be arbitrary hashable objects
  (strings, tuples)?** It decides whether I can index a plain array by value or must use a dict.
- **May I use O(n) extra space?** Every approach here needs at least the frequency table, but the
  bucket array is a second O(n) allocation worth flagging.

**Which constraints actually decide the algorithm:** honestly, `n <= 10^5` does **not** force a
sub-`n log n` solution — `10^5 · log₂(10^5) ≈ 1.7 × 10^6` operations, and `u <= 20001` makes the
sort even cheaper than that. A sort-based answer passes comfortably. What forces the better
solution is the **stated follow-up**, and the general principle behind it. The constraint that
genuinely shapes the optimal algorithm is a derived one: **every frequency is an integer in
`[1, n]`** — bounded, small, and therefore usable as an array index rather than a sort key.
The value bound `[-10^4, 10^4]` is a secondary gift: it caps `u` and would let you count into a
plain 20 001-slot array instead of a dict.

---

# 4. What Should I Notice?

### "The k most frequent elements" splits into two independent phases

Phase one produces a frequency for every distinct value; phase two selects the top `k`. The costs
are separate and additive, so they get optimised separately — and recognising that is what stops
you optimising the wrong half. Almost every "top k by some statistic" problem has this shape,
and in nearly all of them phase one is easy and phase two is the real question.

### "You may return the answer in any order"

The output is a set, so producing a *total order* over the `u` distinct values — what sorting
does — computes strictly more than the question asks. You need to know which `k` sit above a
cutoff; you need neither their ranking among themselves nor the ranking of the discarded
`u - k`. That is most of a sort's output thrown away.

### The follow-up names the thing to beat

`O(n log n)` is exactly the cost of "count with a hash map, then sort by count", so the
follow-up is the interviewer pointing at that solution and saying "not that one". It also tells
you the target is `O(n)` — there is nothing between `O(n)` and `O(n log n)` that a natural
algorithm lands on here.

### A frequency is a small integer from a bounded range

This is the key observation, and it is easy to walk past. Every frequency lies in `[1, n]` —
integers, dense, with a known ceiling. Integers from a bounded range can be used as **array
addresses** instead of being fed to a comparison sort. That is counting/bucket sort, and it
sidesteps the `Ω(u log u)` comparison lower bound entirely, because the algorithm never compares
two frequencies to each other; it just writes each value into slot number `frequency`.

Note carefully that the bucketing is on **frequency**, not on value. Bucketing by value is a
different (and here also legal) trick that gets you the counts; bucketing by frequency is what
gets you the *selection* for free.

### `k <= u`, and the answer is unique

Together these delete two whole branches: no "fewer than k distinct values exist" case, and no
tie-break policy. A loop that collects until it has `k` values is guaranteed to fill up.

---

# 5. Brute-Force Approach

## Intuition

Use nothing clever. Build the list of distinct values by checking membership against what you
have already collected. For each distinct value, count its occurrences by walking the entire
array again. Then pick the largest count `k` times, retiring each winner so it cannot be chosen
twice.

## Algorithm

1. Walk `nums`; append `x` to `distinct` if `x not in distinct` (a linear scan of a plain list).
2. For each `value` in `distinct`, scan all of `nums` and count matches into `counts`.
3. Repeat `k` times: linear-scan `counts` for the largest entry, append its value to the result,
   and set that count to `-1` so it can never win again.

## Python Code

```python
from typing import List


class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        distinct = []
        for x in nums:
            if x not in distinct:  # O(len(distinct)) scan of a plain list
                distinct.append(x)

        counts = []
        for value in distinct:
            occurrences = 0
            for x in nums:  # rescan the whole array once per distinct value
                if x == value:
                    occurrences += 1
            counts.append(occurrences)

        result = []
        for _ in range(k):
            best = 0
            for i in range(len(distinct)):
                if counts[i] > counts[best]:
                    best = i
            result.append(distinct[best])
            counts[best] = -1  # retire it so it cannot be picked twice
        return result
```

## Time Complexity

Three phases, each derived separately:

- **Building `distinct`:** the `x not in distinct` test is a linear scan of a list that grows to
  length `u`, executed `n` times. That is `O(n · u)`.
- **Counting:** one full pass over `nums` per distinct value — `u` passes of `n` steps —
  `O(n · u)`.
- **Selecting:** `k` sweeps over the `u`-long `counts` array, `O(k · u)`, and `k <= u <= n` so
  this is dominated by the first two.

Total **O(n · u)**, which is `O(n²)` in the general case. Here `u <= 20001`, so the true worst
case is `10^5 × 20001 ≈ 2 × 10^9` Python-level comparisons — minutes of runtime, not seconds.

## Space Complexity

**O(u)** for `distinct` and `counts`, plus the `k`-element output. No copy of `nums` is made.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of wasted work, worth naming separately because different mechanisms remove
them.

**The counting phase re-reads the entire array once per distinct value.** A single pass already
sees every element and knows what it is — there is no reason to revisit the element holding `7`
just because we have moved on to asking about `9`. The same `n` reads happen `u` times, and the
`x not in distinct` test repeats the same failed scan for the same values over and over.

**The selection phase re-scans the whole `counts` array `k` times**, recomputing a maximum over
data that has not changed except for the single entry retired last round. Nothing learned in
sweep `i` carries into sweep `i + 1`.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**Repetition A — counting by rescanning.** `n · u` element reads to extract information that a
single `n`-element pass fully determines. The fix is immediate and everybody sees it: a hash map
from value to running count, filled in one pass. `O(n · u) → O(n)`. Take that fix and set it
aside — it is not what the problem is about.

**Repetition B — re-deriving the maximum.** With counting fixed, the whole cost is now selection
over `u` `(value, frequency)` pairs, and the naive `k`-sweeps version re-scans all `u` of them
`k` times. The obvious repair is to **sort the pairs by frequency and take the first `k`**:

```
sorted(counts.items(), key=lambda pair: -pair[1])[:k]
```

`O(u log u)`, correct, and it is what most candidates submit. It is also the thing the follow-up
forbids, and once you look at it closely it is doing far too much work: a sort computes the
**complete relative order of all `u` values**, and we then discard the order of the `k` we keep
(output order is free) *and* the entire order of the `u - k` we throw away. Of the `u log u`
comparisons, essentially none of the information they produce reaches the answer.

## What information do I wish I had?

> "I wish I could drop each distinct value straight into a slot labelled with its frequency, in
> O(1), and then read the slots from the highest label downward until I have `k` values."

That is a wish for *grouping by frequency* rather than *ordering by frequency*. Grouping is
strictly weaker than ordering, and weaker requirements admit cheaper algorithms.

There is a second, different wish that leads somewhere else and is worth having in your pocket:

> "I don't need all `u` pairs — at any moment I only need to remember the best `k` I have seen,
> and cheaply evict the weakest of those."

## What data structure or technique provides that?

**For the first wish: an array indexed by frequency — bucket sort / counting sort.**

The enabling fact is that a frequency is an integer in `[1, n]`. Bounded dense integers can be
used as *addresses*: allocate `buckets` with `n + 1` slots and do
`buckets[frequency].append(value)`. One array write per distinct value, no comparisons at all.
Reading the slots from index `n` downward then visits the values in non-increasing frequency
order for free.

This is why the `Ω(u log u)` comparison-sort lower bound does not apply: that bound governs
algorithms whose only access to the data is pairwise comparison, and here we exploit the key's
numeric value directly. Same reason radix sort beats `n log n` on fixed-width integers.

**For the second wish: a size-`k` min-heap.** Push every pair; whenever the heap exceeds `k`,
pop the smallest frequency. Each operation is `O(log k)` because the heap never holds more than
`k` items, so the total is `O(u log k)` — better than `O(u log u)` whenever `k < u`. Section 21.

**What about quickselect?** A third framing — partition the pairs around the `k`-th largest
frequency and never sort either side — at `O(u)` expected. Elegant, and the one most likely to
go wrong on a whiteboard.

## What complexity does that remove?

Bucketing removes the sort's `log` factor outright: selection drops from `O(u log u)` to
`O(n + u)`. The `n` term is real and worth stating honestly — the downward walk steps through
every frequency slot from `n` to `1` even though at most `u` of them are non-empty — but we have
already paid `O(n)` to count, so it changes nothing asymptotically.

Combined with the hash-map counting fix, the whole algorithm goes
**O(n · u) → O(n)** time, with **O(n)** space for the buckets and **O(u)** for the counter.

---

# 7. Optimal Approach

## Core Idea

Count with a hash map. Then invert the map: instead of `value → frequency`, build
`frequency → list of values`, stored as a plain array indexed by frequency. Walk that array from
the highest possible frequency down to 1, appending values to the result, and stop the moment
the result holds `k` of them.

## Why This Works

The downward walk emits values in non-increasing order of frequency. So the first `k` values it
emits are `k` values whose frequencies are the `k` largest — which is exactly the answer, and
since the output order is unconstrained, no further arrangement is needed. The walk cannot run
out early because the buckets between them hold all `u` distinct values and `k <= u`.

## Invariant

**After the fill loop:** for every `f` in `[0, n]`, `buckets[f]` contains exactly the distinct
values occurring `f` times. Every distinct value sits in exactly one bucket, so the buckets
partition the `u` values and `sum(len(b) for b in buckets) == u`.

**During the collection walk, at the moment we are about to examine frequency `f`:** `result`
contains exactly the values whose frequency is strictly greater than `f`, in some order, and
`len(result) < k`.

Two consequences:

- The values already in `result` all out-rank everything remaining, so the walk can stop at any
  point and what it holds is a correct prefix of a valid answer.
- The `len(result) == k` test must be made **after each individual append**, not after finishing
  a bucket — a single bucket can hold many values, and finishing it could overshoot `k`.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `counts = Counter(nums)`, a map from value to number of occurrences. One pass, `O(n)`.
2. Allocate `buckets` as a list of `len(nums) + 1` empty lists. The `+ 1` matters: a value can
   occur all `n` times, so index `n` must exist.
3. For each `(value, frequency)` in `counts.items()`, append `value` to `buckets[frequency]`.
   Iterate the **counter**, not `nums`, or each value gets filed once per occurrence.
4. Create an empty `result`.
5. For `frequency` from `len(nums)` down to `1` inclusive:
   - for each `value` in `buckets[frequency]`: append `value` to `result`, and if
     `len(result) == k`, return `result` immediately.
6. Return `result` (unreachable given `k <= u`, but it keeps the function total).

---

# 9. Optimal Python Solution

```python
from collections import Counter
from typing import List


class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        counts = Counter(nums)

        # buckets[f] holds every value that occurs exactly f times.
        # No frequency can exceed len(nums), so n + 1 slots is exactly enough.
        buckets = [[] for _ in range(len(nums) + 1)]
        for value, frequency in counts.items():
            buckets[frequency].append(value)

        result = []
        for frequency in range(len(nums), 0, -1):
            for value in buckets[frequency]:
                result.append(value)
                if len(result) == k:
                    return result
        return result
```

If `Counter` feels like importing the answer, the hand-rolled version is three lines and worth
being able to write: `counts = {}` then `for x in nums: counts[x] = counts.get(x, 0) + 1`.

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Adding up the phases:

- `Counter(nums)` walks the array once, doing one expected-`O(1)` hash insert or increment per
  element: `O(n)`.
- Allocating `n + 1` empty lists is `O(n)` — real work, not free, and it is the reason the bound
  is `O(n)` rather than `O(u)`.
- The fill loop runs once per distinct value with one `O(1)` list append each: `O(u)`.
- The collection walk steps through at most `n` bucket indices and, across all of them, touches
  at most `u` stored values before the early return fires: `O(n + u)`.

Total `O(n + u) = O(n)` since `u <= n`. Every bound is a hard count, nothing amortized beyond
the usual expected-`O(1)` hash operations — worth saying "expected" out loud, since adversarial
hash collisions could in principle degrade the counting pass.

## Space Complexity

**O(n)** auxiliary: the `buckets` array is `n + 1` list objects regardless of how few are used,
plus `O(u)` for the counter and `O(k)` for the output.

The `O(n)` is reducible if you care: size the bucket array to `max(counts.values()) + 1` instead
of `n + 1`, which costs one extra `O(u)` pass and gives `O(u + max_frequency)` space. That is a
real win when the data is a long tail of singletons (`u` large, max frequency small), and it is
a good thing to offer if the interviewer asks about memory.

---

# 11. Why Is This Optimal?

**In time, yes, up to constant factors.** Any correct algorithm must read every element of
`nums`: if it skipped `nums[i]`, an adversary could change that element to flip which value sits
at the `k`-th boundary without the algorithm noticing. So `Ω(n)` reads are necessary, and this
algorithm is `O(n)`.

**In space, `O(n)` is not forced** — the `max_frequency` sizing above gets to `O(u + max_freq)`,
and the heap solution runs in `O(u)` space at `O(u log k)` time. So the honest statement is:
this is the standard interview-optimal solution, it is asymptotically optimal in time, and the
tradeoff it makes is spending a full `n`-sized array to buy the removal of the log factor.

---

# 12. Correctness Reasoning

**The counter is right.** `Counter` increments once per element, so after the pass `counts[v]`
is the number of indices `i` with `nums[i] == v`, and its keys are exactly the distinct values.

**The buckets partition the distinct values.** The fill loop runs exactly once per key of
`counts` and performs exactly one append, into `buckets[counts[v]]`. So every distinct value
appears in exactly one bucket, in the slot named by its own frequency. Indexing is safe because
`1 <= counts[v] <= n` and `buckets` has indices `0 … n`.

**The walk emits in non-increasing frequency order.** The outer loop visits indices
`n, n-1, …, 1`, and by the previous paragraph every value emitted from index `f` has frequency
exactly `f`. So if value `a` is emitted before value `b`, then `counts[a] >= counts[b]`.

**The first `k` emitted are a correct answer.** Let `F` be the multiset of all `u` frequencies
and let `T` be its `k` largest members. By the previous paragraph the emitted sequence is sorted
by frequency descending, so the first `k` entries carry exactly the frequencies in `T`. Any set
of `k` distinct values whose frequency multiset equals `T` is by definition a set of `k` most
frequent elements — and under the problem's uniqueness guarantee there is only one such set, so
it is *the* answer.

**It always finds `k` values.** The buckets hold all `u` distinct values and `k <= u`, so the
walk emits at least `k` values before exhausting index 1. The early `return` therefore always
fires, and the trailing `return result` is unreachable.

**It never returns more than `k`.** The length test runs immediately after each append, so the
function returns on the append that reaches `k` rather than after finishing the bucket.

**What happens without the uniqueness guarantee.** Suppose two values tie at the boundary. The
walk still returns `k` values with the correct frequency multiset — a valid answer under "any
order" — but *which* of the tied values it picks depends on the counter's iteration order. The
algorithm stays correct in the weaker "return any valid set" sense; only the determinism is lost.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input | `nums = [1], k = 1` | Loop bounds that never reach frequency 1; empty bucket array | `buckets` has 2 slots; `buckets[1] = [1]`; the walk hits `f = 1` and returns |
| Every element identical | `nums = [5,5,5,5], k = 1` | Sizing `buckets` as `len(nums)` → `IndexError` at frequency `n` | `n + 1` slots means index 4 exists and holds `[5]` |
| `k` equals the number of distinct values | `nums = [1,2,3], k = 3` | Early-returning before collecting everything, or an off-by-one that stops at `f = 2` | The walk runs down to `f = 1` and returns on the third append |
| Negatives and zero as values | `nums = [-1,-1,0,0,0,2], k = 2` | Treating `0` as a sentinel, or indexing an array by value without an offset | Values are only ever dict keys and list payloads; only *frequencies* index arrays |
| Values at the constraint extremes | `nums = [-10000,-10000,10000], k = 1` | A value-indexed counting array sized without the `+10^4` offset | The hash map is indifferent to magnitude and sign |
| Tie above the cutoff | `nums = [2,2,3,3,4], k = 2` | Assuming one value per bucket and returning only the first | The inner loop walks every value inside `buckets[2]`, emitting both |
| Long tail of singletons | 50 000 unique values plus three heavy modes, `k = 3` | A quadratic `x not in distinct` scan; a heap sized `u` instead of `k` | Counting is one pass; the walk exits after 3 appends, never touching the tail |
| Maximum constraint size | `n = 10^5`, `k = 7` | An `O(n·u)` count (≈2×10⁹ ops) or an `O(u log u)` sort that the follow-up forbids | `O(n)` throughout; ~10⁵ hash ops plus a 10⁵-slot walk |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 1, 1, 2, 2, 3]`, `k = 2`. Here `n = 6`, so `buckets` has indices `0 … 6`.

`Counter(nums)` gives `{1: 3, 2: 2, 3: 1}`. The fill loop files each value under its own count:

```
buckets = [ [], [3], [2], [1], [], [], [] ]
index:      0    1    2    3   4   5   6
```

Then the walk, from `f = 6` down:

| f | `buckets[f]` | action | `result` after | `len(result)` |
| - | ------------ | ------ | -------------- | ------------: |
| 6 | `[]` | inner loop body never runs | `[]` | 0 |
| 5 | `[]` | nothing | `[]` | 0 |
| 4 | `[]` | nothing | `[]` | 0 |
| 3 | `[1]` | append `1`; `1 != k` so continue | `[1]` | 1 |
| 2 | `[2]` | append `2`; `2 == k` → **return** | `[1, 2]` | 2 |

Returns `[1, 2]`. Frequency 1 is never examined — the early return is what makes the walk cheap
in practice even though its worst case is `O(n)` slots.

A tie case, `nums = [2, 2, 3, 3, 4]`, `k = 2`: `counts = {2: 2, 3: 2, 4: 1}`, so
`buckets[2] = [2, 3]`. At `f = 2` the inner loop appends `2` (length 1, keep going) then `3`
(length 2, return). Both winners come out of the *same* bucket — which is exactly why the
length check must sit inside the inner loop.

---

# 15. How I Would Explain This While Coding

> "Two phases: count, then select. Counting is a single pass into a hash map, O(n), and that
> part isn't interesting. The selection is. The natural move is to sort the distinct values by
> count and take the first `k`, but that's O(u log u), which the follow-up rules out, and it's
> also more than I need — I only want to know which `k` are on top, and I don't even need them
> ordered.
>
> The thing that unlocks it is that a frequency is an integer between 1 and n. That's a bounded
> dense range, so I can use it as an array index instead of a sort key. I'll make a list of
> n + 1 empty lists — n + 1, not n, because a value could occur all n times — and file each
> distinct value into the slot named by its count. That's one array write per distinct value, no
> comparisons at all, which is why I'm allowed to beat the n log n comparison-sort bound.
>
> Then I read the slots from index n downward. Everything coming out of a higher slot is at
> least as frequent as everything from a lower one, so I just collect until I have `k` and
> return. The length check goes right after each append, not after each bucket, because one
> bucket can hold several tied values and I'd overshoot.
>
> That's O(n): one pass to count, O(n) to allocate the buckets, O(u) to fill them, and at most
> O(n) slots on the walk. Space is O(n) for the bucket array. If memory mattered I'd size the
> bucket array to the maximum frequency instead of n."

---

# 16. How I Should Code It in an Interview

1. `counts = Counter(nums)` on line one, and say what it maps: value → number of occurrences.
   Offer the `dict` + `.get(x, 0) + 1` version if the interviewer wants no imports.
2. **Allocate `len(nums) + 1` buckets.** Say the `+ 1` out loud with its reason: a value that
   occurs all `n` times needs slot `n`. This is the most common crash in this problem.
3. Build the buckets with `for value, frequency in counts.items()` — note explicitly that you
   are iterating the **counter**, not `nums`.
4. `buckets[frequency].append(value)` — file the **value**, indexed by the **frequency**. Saying
   which is the index and which is the payload keeps you from inverting them.
5. Walk with `range(len(nums), 0, -1)`: start at `n`, and the stop value `0` is exclusive so the
   loop ends at `f = 1`.
6. **Test `len(result) == k` immediately after each append and return there.**
7. Then state the complexity before the interviewer asks, and name what the `O(n)` term is
   (allocating and walking the buckets), not just the count.

Order-of-operations traps to state explicitly:

> **The length check belongs inside the inner loop, not after it.** With
> `nums = [2,2,3,3,4], k = 1`, both `2` and `3` live in `buckets[2]`; a check placed after the
> bucket finishes returns two values when one was asked for.

> **`n + 1` buckets, not `n`.** `nums = [5,5,5,5]` puts a value at frequency 4 with `n = 4`. A
> list of length 4 has no index 4 — instant `IndexError`, and it only shows up on inputs where
> one value dominates, which is exactly the input people forget to test.

> **Iterate `counts.items()`, not `nums`, when filling.** Filling from `nums` files the value
> `1` into `buckets[3]` three separate times, so the result contains duplicates.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,1,1,2,2,3], k = 2  ->  [1,2] (any order)
Happy path. Catches inverted bucket indexing (filing frequency under value) and a
walk that runs upward instead of downward.
```

```text
nums = [5,5,5,5], k = 1  ->  [5]
Max frequency equals n. Catches `[[] for _ in range(len(nums))]`, which raises
IndexError here and nowhere else.
```

```text
nums = [2,2,3,3,4], k = 1  ->  [2] or [3] — exactly one value
Two values tied in one bucket. Catches a length check placed after the inner loop,
which returns two elements.
```

```text
nums = [1,2,3], k = 3  ->  [1,2,3] (any order)
k equals the number of distinct values, all frequencies 1. Catches an early exit
firing before the last bucket, and any assumption that k < u.
```

```text
nums = 50000 distinct values + [7]*30000 + [8]*15000 + [9]*5000, k = 3  ->  [7,8,9]
Long tail at the constraint ceiling. Catches an O(n*u) count (~2e9 ops) and confirms
the walk exits after three appends instead of draining 50k singletons.
```

---

# 18. Common Interview Mistakes

- **Sorting the counts and stopping there.** `sorted(counts.items(), key=...)[:k]` is correct and
  fast enough to pass, but it is precisely what the follow-up excludes. Present it as the
  baseline you are improving on, never as the final answer.
- **Bucketing by value instead of by frequency.** Both are legal moves here, but only bucketing
  by *frequency* solves the selection problem. Bucketing by value just replaces the hash map.
- **Sizing the bucket array `len(nums)` instead of `len(nums) + 1`**, which crashes on
  `[5,5,5,5]`.
- **Checking `len(result) == k` after each bucket rather than each append**, over-returning on
  ties.
- **Filling the buckets from `nums`**, which files each value once per occurrence and produces
  duplicates in the output.
- **Returning `[frequency, ...]` instead of `[value, ...]`.** Re-read the return type: the
  problem wants the elements, not their counts.
- **Building a max-heap of all `u` pairs and popping `k` times.** That is `O(u + k log u)` with
  `heapify`, which is fine, but people usually write it as `u` pushes plus `k` pops —
  `O(u log u)` — while claiming `O(n log k)`. If you use a heap, it must be a **min**-heap
  capped at size `k`.
- **Claiming O(n) while calling `nums.count(v)` or `x in list` in a loop** — both are `O(n)`, so
  the real cost is quadratic. Every operation inside an `O(n)` loop must actually be `O(1)`.
- **Reaching straight for `Counter(nums).most_common(k)`.** It is the right production code and
  it returns the correct answer, but as an interview answer it skips the entire question. If you
  use it, say what it costs internally (`heapq.nlargest`, `O(u log k)`) and then show you can
  write the underlying algorithm.

---

# 19. Pattern Recognition

## Main Pattern

**Count with a hash map, then bucket sort on the frequency** — counting sort applied to a key
whose range is bounded by `n`.

## What clues should make me think of it?

- **Top `k` by some integer statistic** whose range is bounded by the input size — frequency,
  length, score out of 100, day-of-year.
- The output is explicitly **unordered**, so you need grouping rather than sorting.
- The problem demands **better than `O(n log n)`** — a direct instruction to stop comparing and
  start indexing.
- Two-phase shape: an easy aggregation pass, then a selection over the aggregates.

## When should I NOT use this pattern?

- **When the key range is unbounded or huge relative to `n`.** Bucketing a value in
  `[-10^9, 10^9]` would allocate two billion slots. This works only because frequencies are
  capped at `n`.
- **When you need the top `k` ranked.** Buckets group rather than rank; you would still sort the
  `k` you collected (cheap, but say so).
- **When the data is a stream and `n` is unknown**, so the bucket array cannot be sized. A
  bounded min-heap handles streams; buckets do not.
- **When `k` is close to `u`** — a plain sort is then barely worse and much easier to defend.

## Related pattern

**Bounded min-heap for top-`k`** is the sibling and shows up whenever the data arrives as a
stream (*Kth Largest Element in a Stream*, *K Closest Points to Origin*). **Quickselect** is the
other sibling: the same selection problem solved by partitioning, and the core of *Kth Largest
Element in an Array*. Further afield, the counting-sort idea — using a bounded integer key as an
address — is what makes *Sort Colors*, *H-Index* and *Maximum Gap* (bucket + pigeonhole) beat
their comparison-based baselines.

---

# 20. Interview Follow-Ups

**"What if you had to return them in ranked order?"**
Sort just the `k` collected values by frequency: `O(n + k log k)`. Still better than `O(n log n)`
for any `k` meaningfully smaller than `n`, and the buckets do the heavy lifting.

**"What if the array is a stream and you can't hold it all?"**
The bucket array needs a known `n`, so it is out. Keep a running hash map of counts plus a
size-`k` min-heap by frequency: `O(log k)` per update. If even the count map is too large,
you are in approximate-heavy-hitters territory — Count-Min Sketch or the Misra–Gries /
Space-Saving algorithm, which give bounded-error counts in sublinear space.

**"What if `nums` were strings instead of integers?"**
Nothing changes structurally. Values are only ever hash keys and list payloads here; only
*frequencies* index arrays, and frequencies are still integers in `[1, n]`. The value-indexed
counting-array shortcut would be the only casualty.

**"What if `k` is queried many times over the same fixed array?"**
Precompute once: build the counts and the buckets, then flatten the buckets top-down into a
single frequency-ordered list, `O(n)`. Every subsequent query is `O(k)` — just take a prefix.

**"Can you do it in O(u) space rather than O(n)?"**
Yes: after counting, take `top = max(counts.values())` in one `O(u)` pass and allocate
`top + 1` buckets instead of `n + 1`. Space becomes `O(u + top)`, a real saving on long-tailed
data. Alternatively use the heap solution, which is `O(u)` space at `O(u log k)` time.

---

# 21. Alternative Optimal Approach

Two genuinely useful alternatives, and it is worth being blunt about which one an interviewer
actually expects.

### Size-`k` min-heap — `O(u log k)` time, `O(u)` space

Push every `(frequency, value)` pair; whenever the heap grows past `k`, pop the smallest. The
heap therefore always holds the `k` best pairs seen so far, and its root is the weakest of them.

```python
import heapq
from collections import Counter
from typing import List


class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        counts = Counter(nums)
        min_heap = []  # (frequency, value) pairs, smallest frequency on top

        for value, frequency in counts.items():
            heapq.heappush(min_heap, (frequency, value))
            if len(min_heap) > k:
                heapq.heappop(min_heap)  # evict the least frequent so far

        return [value for frequency, value in min_heap]
```

The `log k` (not `log u`) is the whole point: the heap is capped at `k + 1` entries, so each of
the `u` push/pop pairs costs `O(log k)`. Overall `O(n + u log k)`, which does satisfy the
follow-up's "better than `O(n log n)`" for `k < n`. It also uses `O(u)` space rather than `O(n)`,
and unlike buckets it works on a stream where `n` is unknown.

Note it must be a **min**-heap capped at `k`. A max-heap of all `u` pairs also works — `heapify`
in `O(u)`, then `k` pops at `O(log u)` — but it is `O(u + k log u)` and holds everything in
memory, so it wins nothing.

### Quickselect — `O(u)` expected, `O(u²)` worst

Put the `(value, frequency)` pairs in an array and partition around a randomly chosen pivot
frequency so that everything at least as frequent as the pivot lands left of it. If the pivot
settles at index `k`, the left part is the answer; otherwise recurse into only the side holding
position `k`. Each level's work halves in expectation, so the total is `u + u/2 + u/4 + … =
O(u)` expected; unlucky pivots give `O(u²)`, which random pivot choice makes vanishingly
unlikely.

It matches bucketing in expectation, has no worst-case guarantee, and is much easier to get
wrong under pressure — off-by-ones at the partition boundary and the
`k`-th-largest-vs-`k`-th-smallest inversion are both classic. Know it exists and what it costs;
reach for it only if asked for by name.

### Which one does an interviewer actually expect?

Be blunt about this. **The heap is the answer most interviewers have in mind** — the problem is
filed under "heap" in most study lists, and a clean `O(n + u log k)` heap with a correct
explanation passes nearly everywhere. **The bucket sort is the better answer**, because it is
the only one genuinely `O(n)` and it is what the stated follow-up is fishing for.

So present both: lead with the bucket sort, then offer the heap in one sentence — "if this were
a stream where I can't size the bucket array, here it is" — and write the ten lines. That shows
you *chose* the bucket sort rather than knowing only one approach.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash-map count, then bucket sort by frequency (counting sort on a key bounded by n)
**Brute Force:** Build distinct values by list membership, count each by rescanning `nums`, then
take the max `k` times
**Brute Time:** O(n·u) — `u` full passes over `n` elements; ≈2×10⁹ ops at the constraint ceiling
**Bottleneck:** Counting rescans the array once per distinct value; then selection sorts all `u`
values when only the top `k`, unordered, are needed
**Key Insight:** A frequency is an integer in `[1, n]`, so it can be an array **index** rather
than a sort key — that dodges the Ω(u log u) comparison bound entirely
**Optimal Algorithm:** `Counter(nums)`; `buckets[freq].append(value)` over `n + 1` slots; walk
`f` from `n` down to `1` collecting values, return the instant `len(result) == k`
**Optimal Time:** O(n) — O(n) count + O(n) allocate + O(u) fill + O(n + u) walk
**Optimal Space:** O(n) for the buckets (reducible to O(u + max_freq)) plus O(u) for the counter
**Invariant:** `buckets[f]` holds exactly the values occurring `f` times, and when the walk
reaches `f`, `result` holds exactly the values with frequency `> f`
**Main Edge Case:** `[5,5,5,5], k = 1` — frequency `n` needs bucket index `n`, so allocate `n + 1`
**Main Coding Trap:** Test `len(result) == k` after **each append**, not after each bucket —
one bucket can hold several tied values

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by problem title, LeetCode slug (`top-k-frequent-elements`), numbered
filename and topic folder returned nothing to audit against.

If an implementation turns up later, check it against four things: (a) is the bucket array
`len(nums) + 1` long, or does it crash on an input where one value occupies the whole array;
(b) is the `len(result) == k` test inside the inner loop, so a tie inside one bucket cannot
over-return; (c) if it uses a heap, is it a **min**-heap capped at `k` rather than a heap of all
`u` pairs; and (d) does the stated complexity distinguish `n` from `u`, since a claim of
"O(n log k)" is only meaningful once you say which quantity the `log` is over.

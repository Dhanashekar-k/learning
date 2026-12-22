# Smallest Missing Integer Greater Than Sequential Prefix Sum

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/smallest-missing-integer-greater-than-sequential-prefix-sum
**Topics:** Array, Hash Table
**Main Pattern:** Greedy prefix scan + hash-set membership probe
**CSV Position:** 146
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Two completely separate jobs, chained by one number.

**Job 1 — find a sum.** Starting from index 0, walk forward while each element is exactly one
more than the element before it. `nums[j] == nums[j-1] + 1`, for every adjacent pair inside the
stretch. The moment that fails, stop. Add up the elements you walked over. That total is the
number we carry into job 2. A single element on its own always counts as sequential, so this
sum is never empty — the shortest possible answer to job 1 is `nums[0]` itself.

**Job 2 — find the first gap at or above that sum.** Take the sum as your starting candidate.
If that value appears anywhere in `nums`, bump the candidate by one and ask again. The first
candidate that is *not* in `nums` is the answer.

The wording details that actually change code:

- **"prefix"**, not "subarray". The stretch is anchored at index 0. It is not "the longest
  run of consecutive increasing values anywhere in the array". In `[7,1,2,3]` the longest run
  *anywhere* is `[1,2,3]`, but the answer to job 1 is `[7]` — sum 7, not 6 — because prefixes
  start at index 0 by definition. That difference propagates: the correct answer is 8 and the
  misreading returns 6. This is the single most common misread of the problem.
- **`nums[j] = nums[j-1] + 1`**, exactly plus one. Not "non-decreasing", not "increasing".
  `[2,2]` is not sequential (difference 0). `[2,4]` is not sequential (difference 2).
- **"longest"** is a red herring in terms of work. Prefixes are nested: if `nums[0..i]` is
  sequential then so is `nums[0..i-1]`, because the smaller prefix's conditions are a subset of
  the larger one's. So there is exactly one maximal sequential prefix and it ends at the first
  broken adjacency. There is nothing to maximise over.
- **"missing from `nums`"** means missing from the *whole* array, not missing from the prefix.
  In `[3,4,5,1,12,14,13]` the sum is 12, and 12, 13, 14 all live *outside* the prefix but still
  block the candidate.
- **"greater than or equal to"** the sum. The sum itself is a legal answer if it is absent.
  `[1,2,3,2,5]` returns 6, the sum itself.

Constraints: `1 <= nums.length <= 50` and `1 <= nums[i] <= 50`. Both tiny, both all-positive.

What makes it hard: nothing algorithmically — it is genuinely an easy problem. What it tests is
whether you read the definition precisely and whether you can say why the greedy walk is not
just "probably right" but forced by the nesting property above.

---

# 2. What Should I Say First in an Interview?

The order that works here:

1. Restate the two-phase structure, because saying "sum, then probe upward" out loud proves you
   parsed the sentence.
2. Immediately pin down the word *prefix* — say explicitly that the stretch starts at index 0.
   This is where candidates lose the problem, and flagging it early is cheap credibility.
3. Nail the `+1` definition with two negative examples (`[2,2]`, `[2,4]`).
4. Run example 2 by hand — it is the one where the sum is blocked by values outside the prefix,
   so it exercises the interesting half.
5. Give the O(n²) baseline and its two sources of waste before writing the linear version.

Something you could actually say:

> "Okay, so there are two phases. First I find the longest prefix — starting at index 0 — where
> each element is exactly one more than the previous, and I sum it. Then I start a candidate at
> that sum and keep incrementing while the candidate appears anywhere in the array; the first
> one that's missing is my answer. Two things I want to be precise about: it's a *prefix*, so
> the run is anchored at index 0 — a longer consecutive run later in the array is irrelevant.
> And it's exactly plus one, so `[2,2]` breaks it and `[2,4]` breaks it. Let me try
> `[3,4,5,1,12,14,13]`: 3, 4, 5 chains, then 1 breaks it, so sum is 12. Now 12 is in the array,
> 13 is, 14 is, 15 isn't — answer 15. Notice those blockers are all *outside* the prefix, so my
> membership check has to look at the whole array. The naive version re-checks every prefix
> length and does a linear scan per candidate — that's O(n²). Let me start there."

---

# 3. Clarifying Questions

Genuinely open here:

- Is a single-element prefix sequential? (The statement says yes explicitly, so this is one to
  *confirm you read* rather than ask blind — "I see the statement says `nums[0]` alone counts,
  so the sum is never zero.")
- Can I mutate `nums`? Relevant only because sorting is a tempting shortcut for the membership
  half.
- Should the answer be bounded, or can it exceed the value range? (It can — for
  `[1,2,...,50]` the sum is 1275, far above any array value.)
- Does the returned `x` need to be positive? (It is automatically: every `nums[i] >= 1`, so the
  sum is at least 1.)

Do **not** ask "is the array sorted" or "can values be negative" — the constraints answer both
(`1 <= nums[i] <= 50` forbids negatives and zero, and nothing suggests sortedness).

**Which constraints actually decide the algorithm:** `n <= 50` means literally any correct
solution passes, including O(n³). So the constraints do *not* force the optimisation — which is
exactly why an interviewer asking this wants to hear the reasoning, not the runtime. The second
constraint, `nums[i] <= 50`, is the one with real content: it caps every array value at 50, so
**any candidate above 50 is automatically missing**. That bounds the probe loop at ~51 steps
regardless of how large the sum is, and it also enables an O(1)-space variant using a fixed
52-slot boolean array instead of a hash set (see section 21).

---

# 4. What Should I Notice?

### "A prefix `nums[0..i]` is sequential"

The word *prefix* fixes the left endpoint at 0. That single word collapses what looks like a
two-dimensional search (choose a start, choose an end) into a one-dimensional one (choose an
end). You are not looking for the best window; you are looking for where one specific chain
breaks. Any time a problem says "prefix" or "suffix" rather than "subarray", the search space
is linear, not quadratic, and a single walk is usually enough.

### The nesting property makes "longest" free

If `nums[0..i]` satisfies the condition then every shorter prefix does too, because the
condition is a conjunction over adjacent pairs and a shorter prefix simply drops some of the
conjuncts. So the predicate "prefix of length L is sequential" is **monotone in L**: true for
`L = 1..k`, false for `L > k`. Monotone predicates are exactly what binary search is for — but
here evaluating the predicate at one point costs the same as evaluating the whole chain, so
the right move is simpler: walk forward until the first failure and stop. You never need to
consider a longer prefix after a break, because a break can never heal.

### "for all `1 <= j <= i`, `nums[j] = nums[j-1] + 1`"

The condition is stated on *adjacent* pairs. That means you compare each element to its
immediate neighbour, not to `nums[0] + j`. (Those two formulations happen to be equivalent
here, but coding the literal adjacency check is less error-prone and easier to defend.)
Difference of exactly 1 — so both `[5,5]` and `[5,7]` break the chain, and `[5,4]` breaks it
too since the step must be up, not down.

### "smallest integer `x` missing from `nums` such that `x >= sum`"

This is not a search over a structured space; it is a *linear probe from a known starting
point*. The only operation in the loop is "is this value in `nums`?", repeated. When the inner
operation of a loop is pure membership testing, the answer is essentially always a hash set —
that is precisely the operation a set makes O(1). No sorting, no binary search, no counting
array needed.

### `1 <= nums[i] <= 50`

Values live in a tiny fixed window. Two consequences worth saying out loud:

1. Anything strictly above 50 cannot be in `nums`, so the probe terminates after at most 51
   increments no matter how big the sum is. This is what guarantees the loop is not unbounded —
   a fact you should be able to justify rather than assume.
2. A 52-element boolean array is a perfectly good stand-in for the hash set and makes the
   auxiliary space a fixed constant.

### `n <= 50`

This tells you the problem is a *reading comprehension* test, not a performance test. Say so.
Then give the linear solution anyway, because the linear solution here is shorter than the
quadratic one — this is the rare case where the fast answer is also the simplest to write.

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the statement says, as literally as possible, with no observations applied.

For phase 1, don't assume anything about nesting: try every prefix length `1, 2, ..., n`, check
that whole prefix from scratch, and remember the sum of the longest one that passed. For phase
2, don't build any index: start at the sum and ask `candidate in nums` — a linear scan of the
list — incrementing until the scan fails to find it.

## Algorithm

1. `best_sum = 0`.
2. For `length` from `1` to `n`:
   1. Take `prefix = nums[:length]`.
   2. Walk `j` from `1` to `length - 1` checking `prefix[j] == prefix[j-1] + 1`; if any check
      fails, mark the prefix non-sequential and stop checking it.
   3. If it was sequential, set `best_sum = sum(prefix)`. (Because lengths are tried in
      increasing order, the last assignment wins, and that is the longest one.)
3. `candidate = best_sum`.
4. While `candidate` is found by a linear scan of `nums`, increment `candidate`.
5. Return `candidate`.

## Python Code

```python
from typing import List


class Solution:
    def missingInteger(self, nums: List[int]) -> int:
        n = len(nums)

        best_sum = 0
        for length in range(1, n + 1):
            prefix = nums[:length]
            is_sequential = True
            for j in range(1, length):
                if prefix[j] != prefix[j - 1] + 1:
                    is_sequential = False
                    break
            if is_sequential:
                best_sum = sum(prefix)

        candidate = best_sum
        while candidate in nums:  # `in` on a list is a linear scan
            candidate += 1
        return candidate
```

## Time Complexity

Phase 1: the outer loop runs `n` times. For length `L` the body slices `nums[:L]` (cost `L`),
runs up to `L - 1` adjacency checks, and on success calls `sum(prefix)` (cost `L`). So the cost
at length `L` is Θ(L), and the total is `1 + 2 + ... + n = n(n+1)/2`, i.e. **O(n²)**.

Phase 2: each iteration of the `while` performs `candidate in nums`, which for a Python *list*
walks the elements until it finds a match — O(n). How many iterations? The candidate only
advances when it is present in `nums`, and it never revisits a value, so the number of
advancing steps is at most the number of distinct values in `nums`, which is at most `n` (and
at most 50 here). So phase 2 is **O(n²)** as well.

Total: **O(n²)**, roughly 2500 element-touches at the maximum input size — which, to be honest,
runs in microseconds. The complexity matters for the *reasoning*, not the verdict.

## Space Complexity

**O(n)** — not O(1), and this is worth noticing. `nums[:length]` allocates a fresh list of
size `length` on every iteration of the outer loop. The peak allocation is `n`. A candidate who
says "O(1), I only use loop counters" has missed that the slice copies. Rewriting the check to
index `nums` directly instead of slicing would make phase 1 O(1) space.

## Why This Approach Is Too Slow / Not Ideal

Two concrete, nameable pieces of wasted work:

**1. Every prefix re-verifies every adjacency it shares with the previous prefix.** When you
test length 7, you re-check the pairs `(0,1), (1,2), ..., (5,6)` — six comparisons that length 6
already performed and that cannot possibly have changed. Worse, the work is not merely
redundant, it is *provably pointless*: once a prefix of length `k+1` fails, every longer prefix
contains that same broken pair and must also fail, yet the loop keeps testing lengths
`k+2 ... n` anyway. It re-derives "false" `n - k` times.

**2. Every membership test is a fresh linear walk with no memory.** Checking `12 in nums`, then
`13 in nums`, then `14 in nums` scans the same 7 elements three times. Each scan learns the
full contents of the array and then throws that knowledge away.

Both wastes have the same shape: **information computed on one iteration is discarded before the
next iteration needs it.**

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Separate the two phases, because they waste work for different reasons.

**Phase 1 repeats a monotone predicate evaluation.** Let `P(L)` = "the prefix of length `L` is
sequential". The brute force evaluates `P(1), P(2), ..., P(n)` independently, each from scratch,
at cost Θ(L). But `P` is a conjunction that only grows:

```
P(L) = (nums[1] == nums[0]+1) AND (nums[2] == nums[1]+1) AND ... AND (nums[L-1] == nums[L-2]+1)
P(L+1) = P(L) AND (nums[L] == nums[L-1]+1)
```

Every evaluation of `P(L+1)` recomputes all of `P(L)`. That is the textbook signature of an
incremental computation being done non-incrementally.

**Phase 2 repeats a membership query against an unchanging array.** The array never changes
during the probe, yet each `candidate in nums` re-reads it end to end. We are answering
"does value `v` occur in this fixed collection?" up to 51 times, from scratch, at O(n) each.

## What information do I wish I had?

For phase 1:

> "I wish that, instead of asking *is prefix `L` sequential* over and over, I could carry a
> running answer forward — one boolean I extend by a single comparison, and one running sum I
> extend by a single addition. And the moment the boolean goes false I want to stop entirely,
> because I know it can never go true again."

For phase 2:

> "I wish I could ask *is `v` in `nums`* in constant time instead of walking the list."

## What data structure or technique provides that?

**Phase 1 needs no data structure at all — it needs the monotonicity observation.** Because
`P` is monotone (true then false, never true again), the sequence `P(1), P(2), ...` has exactly
one transition point. Finding the transition point of a monotone boolean sequence when you can
step forward cheaply is just: *walk until it flips, then stop.* Maintain two accumulators as you
go — the current index and the running sum — so that when the walk stops, the sum is already
computed. No slicing, no re-summing, no second pass.

(You could technically binary-search the transition point, but evaluating `P(L)` at an arbitrary
`L` costs O(L) anyway since you must check every pair up to `L`; binary search would give
O(n log n) — strictly worse than the O(n) walk. Worth mentioning out loud precisely because it
shows you considered it and rejected it for a reason.)

**Phase 2 needs a hash set.** `set(nums)` converts the array into a structure that answers
membership by hashing the value and probing a table, rather than comparing against every
element. Build cost O(n), query cost O(1) expected. This is the same trade as any "have I seen
this?" problem: pay one linear pass up front to make an unbounded number of later queries free.

Why a set and not a dict: we only need *presence*, never a position or a count. Why not sorting
plus binary search: that would give O(n log n) build and O(log n) per query — strictly worse on
both axes, and it destroys the array order that phase 1 depends on if done in place.

## What complexity does that remove?

Phase 1 goes from Θ(n²) total adjacency checks to at most `n - 1` checks — each adjacent pair is
examined **exactly once, ever**. The `sum()` calls disappear entirely because the sum is
accumulated during the same walk.

Phase 2 goes from O(n) per query to O(1) per query. With at most 51 queries the whole probe
becomes O(1) work on top of the O(n) set construction.

Total: **O(n²) time → O(n) time**, and the space actually *drops* in practice: the brute force's
repeated slicing peaks at O(n) anyway, and the optimal's set is also O(n) — but the optimal
allocates once instead of `n` times. Under this problem's specific `nums[i] <= 50` cap the set
can be swapped for a fixed 52-slot array, making auxiliary space a true **O(1)** (section 21).

The deeper lesson, which generalises far past this problem: **a monotone predicate over a
nested family (prefixes) should never be evaluated more than once per element**, and **repeated
membership tests against a static collection should always be preceded by one indexing pass.**

---

# 7. Optimal Approach

## Core Idea

One forward walk that simultaneously (a) tests the adjacency condition and (b) accumulates the
sum, halting at the first violation. Then one hash set built from the whole array, and a short
upward probe from the accumulated sum.

Concretely: start with `prefix_sum = nums[0]` and `i = 1`. While `i` is in range and
`nums[i] == nums[i-1] + 1`, add `nums[i]` to `prefix_sum` and advance `i`. When the loop exits,
`prefix_sum` is the answer to phase 1 — no second pass required. Then `present = set(nums)` and
`while candidate in present: candidate += 1`.

## Why This Works

Phase 1 is correct because of the nesting property: the walk stops at the first index `i` where
`nums[i] != nums[i-1] + 1`, so the prefix `nums[0..i-1]` satisfies every adjacency condition
(each one was checked and passed), and the prefix `nums[0..i]` does not (the condition at `i`
failed). Any longer prefix contains the failing pair `(i-1, i)` and therefore also fails. So
`nums[0..i-1]` is the unique longest sequential prefix, and `prefix_sum` — built by adding each
element as it was accepted — equals its sum.

Phase 2 is correct because the probe examines candidates in strictly increasing order starting
at `prefix_sum` and returns the first one not in the set. Every value it skipped was verified
present in `nums`, so none of them is a valid answer, and the returned value is both `>= sum`
and absent. That is exactly the definition of "smallest missing integer at or above the sum".

Termination of the probe: every skipped candidate must be an element of `nums`, and the
candidates are distinct (they increase by 1 each time), so the number of skips cannot exceed the
number of distinct values in `nums` — at most `n`, and at most 50 under the constraints. The
loop cannot run forever.

## Invariant

**Phase 1 invariant.** Just before each test of the `while` condition:

- `nums[0..i-1]` is a sequential prefix — every adjacent pair inside it has been checked and
  satisfies `nums[j] == nums[j-1] + 1`;
- `prefix_sum == nums[0] + nums[1] + ... + nums[i-1]`;
- no prefix longer than `i` has been examined yet, and none needs to be unless the current test
  passes.

The first two clauses are established by initialisation (`i = 1`, `prefix_sum = nums[0]`, and a
one-element prefix is sequential by definition) and preserved by the body, which advances `i`
only after the adjacency test passes and adds exactly the newly-accepted element to the sum.

**Phase 2 invariant.** Just before each test of the second `while` condition:

- `candidate >= prefix_sum`;
- every integer `v` with `prefix_sum <= v < candidate` satisfies `v in nums`.

So when the condition finally fails, `candidate` is the smallest integer `>= prefix_sum` that is
absent from `nums`.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `prefix_sum = nums[0]`. The one-element prefix is sequential by definition, so
   this is always a legal starting sum. (`nums` is guaranteed non-empty, so `nums[0]` is safe.)
2. Initialise `i = 1`, the index of the next element to test.
3. While `i < len(nums)` **and** `nums[i] == nums[i-1] + 1`:
   1. Add `nums[i]` to `prefix_sum`.
   2. Increment `i`.
   Note the order of the two conditions: the bounds check must come first, or `nums[i]` will
   raise `IndexError` on an array that is sequential all the way to the end.
4. When the loop exits, `prefix_sum` holds the sum of the longest sequential prefix. Do not
   re-scan; it is already complete.
5. Build `present = set(nums)` from the **entire** array, not just the prefix.
6. Set `candidate = prefix_sum`.
7. While `candidate in present`, increment `candidate` by 1.
8. Return `candidate`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def missingInteger(self, nums: List[int]) -> int:
        # The prefix is anchored at index 0, so one greedy walk finds it.
        prefix_sum = nums[0]
        i = 1
        while i < len(nums) and nums[i] == nums[i - 1] + 1:
            prefix_sum += nums[i]
            i += 1

        present = set(nums)
        candidate = prefix_sum
        while candidate in present:
            candidate += 1
        return candidate
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)** expected.

- The prefix walk touches each index at most once — `i` only ever increases, never resets, and
  is bounded by `n`. Each step does one comparison and one addition. So at most `n - 1`
  iterations of O(1) work.
- `set(nums)` hashes each of the `n` elements once: O(n) expected.
- The probe loop performs one O(1) expected set lookup per iteration. The number of iterations
  is bounded by the number of distinct values in `nums` that are `>= prefix_sum`, plus one — at
  most `n + 1` in general, and at most 51 under `nums[i] <= 50`. So the probe is O(n) in the
  general bound and O(1) under the actual constraints.

Summing: O(n) + O(n) + O(1) = **O(n)** expected. "Expected" rather than worst case because set
construction and lookup are hash operations; with adversarial hash collisions they degrade, which
does not happen for small integers in CPython.

## Space Complexity

**O(n)** auxiliary for the hash set, which in the worst case (all values distinct) stores `n`
integers. Everything else — `prefix_sum`, `i`, `candidate` — is a constant number of scalars,
and there is no recursion, so no stack cost.

Under this problem's constraints the set holds at most 50 distinct values regardless of `n`, so
in practice the space is bounded by a constant; section 21 makes that explicit with a fixed
array and gets a genuine **O(1)**.

---

# 11. Why Is This Optimal?

**Time is asymptotically optimal, with a real lower-bound argument.** Any correct algorithm must
read every element of `nums`. Suppose an algorithm skipped index `k`. If `k` lies inside the
sequential prefix, changing `nums[k]` changes the sum and hence the answer. If `k` lies outside
the prefix, changing `nums[k]` to equal the current answer would make that answer wrong (the
value would now be present), forcing a different result. Either way the algorithm cannot be
correct while ignoring `nums[k]`. So Ω(n) reads are necessary, and this algorithm is O(n).

**Space is not forced to be O(n)** — see section 21, where the value cap lets us use a fixed-size
array. So the honest statement is: this is the standard interview-optimal solution in time, and
its O(n) space is an artefact of using a general-purpose set rather than exploiting the tiny
value range. The tradeoff is generality: the set version still works if the constraints are
loosened to arbitrary values, and the fixed-array version does not.

---

# 12. Correctness Reasoning

**The walk finds the right prefix.** Let `k` be the first index `>= 1` with
`nums[k] != nums[k-1] + 1` (or `k = n` if no such index exists). The loop advances exactly while
the adjacency test passes, so it exits with `i = k`. By the phase-1 invariant, `nums[0..k-1]` is
sequential and `prefix_sum` is its sum. For any `L > k`, the prefix `nums[0..L-1]` contains the
pair `(k-1, k)`, which violates the condition, so `P(L)` is false. Hence `nums[0..k-1]` is the
*longest* sequential prefix, and it is unique.

**The initialisation is not a special case in disguise.** `prefix_sum = nums[0]` before the loop
is exactly the statement's rule that a one-element prefix is sequential. If the very first
adjacency test fails (`nums[1] != nums[0] + 1`), the loop body never runs and `prefix_sum`
stays `nums[0]` — correct.

**The probe returns the right value.** By the phase-2 invariant, when the loop exits,
`candidate >= prefix_sum` and `candidate not in nums`, while every integer in
`[prefix_sum, candidate)` is in `nums`. So `candidate` is missing and every smaller admissible
integer is present — it is the minimum of the set `{x : x >= prefix_sum and x not in nums}`.

**Both loops terminate.** The first is bounded by `i < len(nums)` with `i` strictly increasing.
The second advances only on a hit, and each hit consumes a distinct element value from a finite
array, so at most `|set(nums)|` advances can occur.

**Building the set from the whole array, not the prefix, is essential.** Example 2's blockers
(12, 13, 14) all sit outside the prefix `[3,4,5]`. A solution that only sets up membership over
the prefix returns 12 instead of 15.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[1]` → `2` | Starting the walk at `i = 0` and reading `nums[-1]`, which silently wraps to the last element in Python | `prefix_sum` is seeded with `nums[0]` and the loop's `i < len(nums)` guard fails immediately |
| Whole array is sequential | `[1,2,3,4,5]` → `15` | `IndexError` from testing `nums[i]` before checking `i < len(nums)` | The bounds check is the *first* operand of `and`, so Python short-circuits before indexing |
| Prefix breaks at index 1 | `[5,1,2,3]` → `6` | Seeding the sum at 0 and never summing `nums[0]`, so a broken-at-index-1 array contributes nothing | `prefix_sum` starts at `nums[0] = 5`; the loop body never runs |
| Equal neighbours | `[2,2,2]` → `3` | Using `>=` or `!=` instead of `== prev + 1`, accepting a flat run | The test is exact equality with `nums[i-1] + 1`, so a difference of 0 breaks the chain |
| A strictly longer run appears later | `[7,1,2,3]` → `8` | Scanning for the maximum consecutive run over all start positions picks `[1,2,3]`, sums 6, and returns 6 | The walk is anchored at index 0, sums only `7`, and never restarts |
| Sum itself is present | `[2,3,4,9]` → `10` | Returning `prefix_sum` unconditionally without probing | The probe starts *at* the sum and only returns it if the set lookup misses |
| Several consecutive blockers | `[1,2,3,6,7,8,9]` → `10` | Incrementing only once instead of looping | The `while` keeps advancing past 6, 7, 8, 9 |
| Maximum constraints | `[1,2,…,50]` → `1275` | Assuming the answer fits in the value range, or capping the probe at 50 without returning | Sum 1275 exceeds every array value, so the first lookup misses and 1275 is returned |

---

# 14. Dry Run the Optimal Solution

`nums = [3, 4, 5, 1, 12, 14, 13]` — chosen because the blockers live outside the prefix.

**Phase 1 — the walk:**

| `i` | `nums[i-1]` | needs `nums[i] ==` | actual `nums[i]` | test | `prefix_sum` after |
| --- | ----------: | -----------------: | ---------------: | ---- | -----------------: |
| — | — | — | — | init | 3 |
| 1 | 3 | 4 | 4 | pass | 7 |
| 2 | 4 | 5 | 5 | pass | 12 |
| 3 | 5 | 6 | 1 | **fail** | 12 — loop exits |

Longest sequential prefix is `[3, 4, 5]`, sum **12**. Note the walk never looks at indices 4, 5,
6 for phase 1 — but the set will.

**Phase 2 — the probe**, with `present = {1, 3, 4, 5, 12, 13, 14}`:

| `candidate` | in `present`? | action |
| ----------: | ------------- | ------ |
| 12 | yes | `candidate = 13` |
| 13 | yes | `candidate = 14` |
| 14 | yes | `candidate = 15` |
| 15 | **no** | return **15** |

Contrast with `nums = [1,2,3,2,5]`: the walk gives `1 + 2 + 3 = 6` (index 3 holds 2, not 4, so
it breaks), `present = {1,2,3,5}`, and the very first probe of 6 misses — return 6 with no
increments at all. Both examples match the official outputs.

---

# 15. How I Would Explain This While Coding

> "I'll do this in two phases and keep them visually separate in the code, because they solve
> unrelated subproblems.
>
> Phase one: seed `prefix_sum` with `nums[0]`, since the statement says a single element counts
> as sequential. Then walk forward with an index `i`, and while `nums[i]` is exactly one more
> than `nums[i-1]`, fold it into the sum. I'm putting the bounds check `i < len(nums)` first in
> the `and` so Python short-circuits — otherwise an array that's sequential to the very end
> indexes off the edge. The reason a single walk is enough, rather than checking every prefix
> length, is that a broken pair can't heal: if `nums[i]` breaks the chain, every longer prefix
> still contains that same broken pair. So the first failure is the end of the story.
>
> Phase two: I build a set from the *whole* array — not just the prefix, because the values that
> block my candidate can live anywhere. Then I start the candidate at the sum and walk it up
> while the set says it's present. First miss is the answer. That loop can't run away: every
> step I take is because the candidate was in the array, and the candidates are all distinct, so
> I take at most as many steps as there are distinct values.
>
> One pass for the walk, one pass to build the set, at most fifty-odd constant-time lookups —
> so O(n) time, O(n) space for the set. And since values here cap at 50, I could swap the set
> for a 52-slot boolean array and make it O(1) space."

---

# 16. How I Should Code It in an Interview

1. Write `prefix_sum = nums[0]` and `i = 1` **before** the loop, and say why: the one-element
   prefix is sequential by definition, so the loop's job is only to *extend* it.
2. Write the `while` condition as `i < len(nums) and nums[i] == nums[i - 1] + 1` — bounds check
   first.
3. Inside, add then advance. Adding `nums[i]` *before* incrementing `i` is what keeps the sum
   aligned with the invariant.
4. After the loop, do **not** recompute the sum with a slice. It is already correct.
5. `present = set(nums)` — pass the full array.
6. `candidate = prefix_sum`, then the probe `while`, then `return candidate`.

Order-of-operations traps that actually bite here:

> **Bounds check before the index access.** `nums[i] == nums[i-1] + 1 and i < len(nums)` throws
> `IndexError` on `[1,2,3]`. Python's `and` short-circuits left to right, so the guard has to be
> the left operand.

> **Seed the sum, don't zero it.** Writing `prefix_sum = 0` and starting `i = 0` looks tidier
> but then the first loop test reads `nums[-1]`, which in Python is the *last* element — no
> exception, just a silently wrong answer. On `[1,2,3,2,5]` that compares `nums[0] == nums[-1]+1`,
> i.e. `1 == 6`, which fails, so you'd return the sum of an empty prefix. This is the nastiest
> bug in the problem precisely because it does not crash.

> **Build the set from `nums`, not from the prefix.** Example 2 is designed to punish this: the
> blockers 12, 13, 14 are all outside the prefix, and prefix-only membership returns 12.

> **Probe starts at the sum, not at the sum plus one.** `[1,2,3,2,5]` returns the sum itself.

> **Don't sort `nums` in place** to do membership by binary search. Phase 1 depends on the
> original order, so if you sort before walking the prefix you have destroyed the input. If you
> insist on sorting, sort a copy *after* phase 1 — but there is no reason to prefer it over a set.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3, 2, 5]
Expected: 6
Official example 1. The sum itself is the answer, so it catches a probe that starts at
prefix_sum + 1, and it catches treating the trailing 2 as continuing the chain.
```

```text
nums = [3, 4, 5, 1, 12, 14, 13]
Expected: 15
Official example 2. The three blocking values all sit OUTSIDE the prefix — this is the test
that catches building the membership set from the prefix instead of the whole array.
```

```text
nums = [1]
Expected: 2
Minimum input. Catches starting the walk at i = 0 (which reads nums[-1] and wraps), and
catches forgetting that a one-element prefix is sequential.
```

```text
nums = [1, 2, 3, 4, 5]
Expected: 15
Fully sequential array. Catches an IndexError from testing nums[i] before the bounds check,
and catches an answer capped at the maximum array value.
```

```text
nums = [7, 1, 2, 3]
Expected: 8
A STRICTLY LONGER consecutive run sits later in the array. This is the test that catches
solving "longest consecutive subarray" instead of "longest sequential prefix": that misreading
picks [1,2,3], sums 6, finds 6 absent, and returns 6 instead of 8. Note that inputs like
[3,4,5,6,1,2] do NOT catch this bug — there the anchored run is also the longest, so both
readings agree. Pick the discriminating input deliberately.
```

```text
nums = [2, 2, 2]
Expected: 3
Equal neighbours. Catches a comparison written as nums[i] >= nums[i-1] or nums[i] != nums[i-1],
either of which would accept a flat run and sum 6 instead of 2.
```

---

# 18. Common Interview Mistakes

- **Reading "prefix" as "subarray".** Searching for the longest consecutive run anywhere in the
  array is a different, harder problem, and it gives the wrong sum whenever the best run does
  not start at index 0.
- **Starting the walk at `i = 0` with `prefix_sum = 0`.** `nums[i-1]` becomes `nums[-1]` — the
  last element — so the code runs cleanly and returns garbage. Silent wrong answers are worse
  than crashes.
- **Indexing before the bounds check** in the `while` condition, which crashes on any fully
  sequential array — including the perfectly ordinary `[1,2,3]`.
- **Accepting non-strict steps.** Using `nums[i] > nums[i-1]` (increasing) or
  `nums[i] >= nums[i-1]` (non-decreasing) instead of exactly `nums[i-1] + 1`. The statement is
  explicit and `[2,2]` / `[2,4]` are the counterexamples to quote.
- **Building the membership structure from the prefix only.** The blockers are drawn from the
  whole array; example 2 exists specifically to catch this.
- **Returning `prefix_sum` directly** when it happens not to be in the array, without writing
  the probe — passes example 1 and fails example 2.
- **Using `candidate in nums` on the list inside the loop** and then claiming O(n). List
  membership is O(n), so that is O(n²) in disguise. If you say "linear", every operation in the
  loop must actually be O(1).
- **Assuming the answer is at most 50.** For `[1,2,…,50]` it is 1275. Any implementation that
  caps the probe at the value range must still return the candidate when it runs off the top.
- **Re-summing the prefix after the walk** with `sum(nums[:i])`. Harmless for correctness but it
  signals you did not notice the accumulator was already doing the job — and it is where an
  off-by-one (`nums[:i-1]`, `nums[:i+1]`) creeps in.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy single-pass scan over a monotone prefix predicate, followed by a hash-set membership
probe.** Two elementary patterns bolted together — which is exactly what makes it an Easy
problem with a real reading trap.

## What clues should make me think of it?

- The word **"prefix"** or **"suffix"** in the definition of the object being maximised. That
  anchors one endpoint and turns a window search into a single walk.
- A condition defined as a **conjunction over adjacent pairs**. Such conditions are monotone
  under prefix extension, so the maximal prefix ends at the first violation — no re-checking,
  no binary search, no DP.
- A phase whose inner loop is a bare **membership test** against a collection that never
  changes. That is a hash set, always.
- A **"smallest value not present, at or above some threshold"** phrasing. The shape is: compute
  the threshold, index the collection, probe upward. (Compare *First Missing Positive*, LeetCode
  41, where the threshold is fixed at 1 and the challenge is doing the indexing in O(1) space.)

## When should I NOT use this pattern?

- When the run is **not anchored** — "longest consecutive subarray" needs a restart-on-break
  scan that tracks a running best, and "longest consecutive *sequence* ignoring order" (problem
  25) needs a set plus start-of-run detection. Anchoring is what removes the bookkeeping here.
- When the predicate is **not monotone** under extension — e.g. "the prefix sums to a multiple
  of `k`" can be true, false, then true again. Then the early exit is invalid and you must
  examine every prefix (though usually still in one pass with a running accumulator).
- When you need the **positions** of matches rather than mere presence — use a dict, not a set.
- When the value range is enormous *and* you need O(1) space — a set costs O(n); getting to O(1)
  then requires in-place index marking, as in *First Missing Positive*.

## Related pattern

**Running-accumulator scans** generally: the phase-1 trick (extend a boolean and a sum together,
stop on the first failure) is the same machinery as counting the longest valid stretch in
*Longest Continuous Increasing Subsequence*, and it is the degenerate case of Kadane's algorithm
where the reset condition is "impossible" rather than "unprofitable". Phase 2 is the same
"index-then-query" trade used by *Two Sum* (problem 1) and *Contains Duplicate* (problem 54).

---

# 20. Interview Follow-Ups

**"What if `nums[i]` could be any 32-bit integer instead of 1…50?"**
Phase 1 is unaffected — it never uses the value range. Phase 2 loses its 51-step bound: in
principle the probe could now walk over `n` distinct blockers, so it becomes O(n) lookups, and
total time stays O(n). The fixed-array variant dies, though; you need the hash set. Worth
noting that the sum could then overflow 32 bits (up to `n × 2^31`), so in Java/C++ you would use
`long` — Python's arbitrary-precision ints make this a non-issue.

**"What if values could be negative?"**
The prefix walk is unchanged (`+1` steps work fine across zero: `[-2,-1,0,1]` is sequential).
The sum could be negative or zero, and the probe still starts there and walks up. Nothing in the
algorithm assumes positivity — but the "answer is at most 51 steps away" argument disappears.

**"Make it O(1) extra space."**
Under the stated constraints, use the fixed 52-slot boolean array in section 21 — constant by
definition. Without the value cap, you would need to destroy or restore the input: sort a
mutable copy and binary-search (O(n log n) time, O(1) extra if sorting in place is allowed and
you have already computed the prefix sum first — order matters).

**"Now find the longest sequential *subarray* anywhere, not just the prefix."**
One pass with a restart: keep `current_start`; when `nums[i] != nums[i-1] + 1`, reset the run to
start at `i`. Track the best `(length, sum)` seen. Still O(n) time, O(1) space — but you can no
longer exit early, and you need a tie-break rule if two runs share the maximum length.

**"What if there are many queries with different thresholds on the same array?"**
Build the set once, then answer each query by probing upward. Under `nums[i] <= 50` each query
is O(1). For unbounded values, precompute the sorted distinct values and, for a threshold `t`,
binary-search to `t` and walk forward over the consecutive block of present values — the walk
length is the same as before, but you skip straight to the relevant region instead of starting
from the smallest value.

**"How would you convince me the probe loop terminates?"**
Each iteration requires `candidate in nums`, and the candidates are strictly increasing, hence
distinct. So the number of iterations is bounded by the number of distinct values in `nums`,
which is finite and at most `n`. This is the kind of question where "obviously it does" is a
worse answer than one sentence of counting.

---

# 21. Alternative Optimal Approach

**Fixed-size presence array plus the value-cap shortcut — same O(n) time, but genuinely O(1)
auxiliary space.**

Since `1 <= nums[i] <= 50`, two things follow. First, any candidate above 50 cannot possibly be
in `nums`, so if the prefix sum already exceeds 50 we can return it immediately without touching
the array again. Second, presence can be recorded in a boolean array of 52 slots — a fixed
allocation independent of `n`.

```python
from typing import List


class Solution:
    def missingInteger(self, nums: List[int]) -> int:
        prefix_sum = nums[0]
        i = 1
        while i < len(nums) and nums[i] == nums[i - 1] + 1:
            prefix_sum += nums[i]
            i += 1

        # Every value is at most 50, so nothing above 50 can be in nums.
        if prefix_sum > 50:
            return prefix_sum

        present = [False] * 52
        for value in nums:
            present[value] = True

        candidate = prefix_sum
        while candidate <= 50 and present[candidate]:
            candidate += 1
        return candidate
```

- Time: **O(n)** — identical structure, with array indexing instead of hashing (a smaller
  constant factor, since there is no hash computation).
- Space: **O(1)** — 52 booleans regardless of input size.

Why the hash-set version is still the better default answer: it survives the follow-up "what if
values can be any integer" without a rewrite, and it is two lines shorter. The fixed-array
version is worth knowing because it is the correct response to "can you do it in constant
space", and because it demonstrates you actually read `1 <= nums[i] <= 50` as a *usable fact*
rather than boilerplate. Note the `candidate <= 50` guard in the probe: without it the loop
would index past the end of `present` for a sum above 50 — which is exactly why the early return
sits above it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Greedy prefix walk (stop at first break) + hash-set upward probe
**Brute Force:** Test every prefix length from scratch; probe upward with `candidate in nums`
**Brute Time:** O(n²) — Θ(L) per prefix length summed over L, plus O(n) per membership scan
**Bottleneck:** Prefix `L+1` re-verifies all of prefix `L`; each membership test re-walks the
whole list
**Key Insight:** "Sequential prefix" is a conjunction over adjacent pairs, so it is monotone —
a break can never heal, so one walk with a running sum finds the longest prefix; then a set
makes the membership probe O(1)
**Optimal Algorithm:** Seed `prefix_sum = nums[0]`, `i = 1`; extend while
`nums[i] == nums[i-1] + 1`; build `set(nums)`; probe upward from `prefix_sum`
**Optimal Time:** O(n) expected
**Optimal Space:** O(n) for the set — O(1) with a 52-slot boolean array
**Invariant:** Before each walk test, `nums[0..i-1]` is sequential and `prefix_sum` is its sum;
before each probe test, every integer in `[prefix_sum, candidate)` is present in `nums`
**Main Edge Case:** `[3,4,5,1,12,14,13]` → 15 — the blockers live *outside* the prefix, so the
set must come from the whole array
**Main Coding Trap:** Start at `i = 1` with `prefix_sum = nums[0]`; starting at `i = 0` makes
`nums[i-1]` wrap to `nums[-1]` and fails silently. Bounds check before the index access.

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.ipynb`
files, nothing to compare against. A search by problem title, by LeetCode slug
(`smallest-missing-integer-greater-than-sequential-prefix-sum`), by the method name
`missingInteger`, and by normalised filename returned nothing.

If an implementation shows up later, check it in this order: (a) does the prefix walk start at
index 0 and stop at the first broken adjacency, rather than scanning for the longest consecutive
run anywhere; (b) is the adjacency test exact equality with `nums[i-1] + 1`, not `>` or `>=`;
(c) is the membership structure built from the **entire** array rather than the prefix; and
(d) does the probe start *at* the prefix sum and loop, rather than returning the sum or adding
one. Those four checks catch every wrong answer this problem produces.

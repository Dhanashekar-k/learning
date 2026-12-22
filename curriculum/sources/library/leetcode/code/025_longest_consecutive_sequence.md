# Longest Consecutive Sequence

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/longest-consecutive-sequence
**Topics:** Array, Hash Table, Union-Find
**Main Pattern:** Hash Set + Start-of-Run Guard (amortized linear scan)
**CSV Position:** 25
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get an unsorted array of integers. We must return the **length** of the longest run of
integers that are consecutive *as values* — `x, x+1, x+2, ...` — where those values may appear
anywhere in the array, in any order.

The details that decide the algorithm:

- **Consecutive by value, not by position.** `[100, 4, 200, 1, 3, 2]` answers `4`, because the
  values `1, 2, 3, 4` are all present. Their positions (3, 5, 4, 1) are scattered and
  irrelevant. This is the single wording detail that people misread; if it meant "contiguous
  subarray" the problem would be trivial.
- **Return the length, not the sequence.** So we never have to reconstruct or store the run.
- **Duplicates are allowed and must not inflate the answer.** Example 3 is
  `[1, 0, 1, 2] → 3`: the run is `0, 1, 2`, and the second `1` adds nothing.
- **The empty array is legal.** The constraint is `0 <= nums.length`, and the answer is `0`.
  Almost every off-by-one in this problem lives in that case.
- **`You must write an algorithm that runs in O(n) time.`** Stated in the problem, which is
  what rules out the otherwise perfectly reasonable sort.
- Constraints: `0 <= nums.length <= 10^5`, `-10^9 <= nums[i] <= 10^9`.

What actually makes it hard: the natural mental model is "sort it and count runs", which is
correct, easy, and forbidden. The O(n) requirement forces you to find a way to identify runs
*without* ordering the data — and the resulting algorithm contains a nested `while` loop that
looks quadratic and is not. Being able to explain why it is not is the real content of this
problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately disambiguate "consecutive": consecutive **values**, positions
   ignored, duplicates collapse.
2. Say the sort solution out loud and price it at O(n log n) — then point at the stated O(n)
   requirement and say that is what you have to beat.
3. Check the empty case explicitly, before writing anything.
4. Name the reframing that unlocks O(n): a run is defined by its **smallest** element, and
   "is `x` present?" is a membership question.

Something you could actually say:

> "So these are consecutive integers by value, not by position — `[100, 4, 200, 1, 3, 2]`
> gives 4 because 1, 2, 3, 4 are all in there somewhere. Duplicates shouldn't count twice, and
> the empty array should give 0. The obvious approach is to sort and walk, counting runs and
> skipping repeats — that's O(n log n) and it's genuinely fine, but the problem asks for O(n),
> so sorting is out. If I can't order things, the only cheap question I have left is 'is this
> exact value present?', and a hash set answers that in O(1). Let me start with the brute force
> and see where that lands me."

---

# 3. Clarifying Questions

Only things genuinely open here:

- To confirm the reading: consecutive means values `x, x+1, x+2, ...` present anywhere in the
  array, not a contiguous subarray. (Worth one sentence — a wrong reading here loses the whole
  problem, and interviewers expect you to confirm it.)
- Should duplicates count toward the length? (`[1, 1, 2]` — is the answer 2 or 3? Standard
  answer: 2.)
- Is the empty array a valid input, and should it return 0?
- Is the O(n) requirement about expected time (hash operations) or strict worst case? Hash
  tables give expected O(1) per operation, not worst case — I want to say that rather than have
  it noticed.
- Do you want the length only, or the actual sequence? (Returning the sequence changes nothing
  asymptotically but changes the code.)
- Is there any bound on values beyond `±10^9`, and can I assume they fit in a machine word?

**Which constraints actually decide the algorithm:** the stated **O(n) requirement** is the
whole story — `n <= 10^5` means an O(n log n) sort would run in milliseconds, so the constraint
that forbids sorting is the *requirement*, not the input size. The value range `±10^9` rules out
any "index by value" bucket array or bitset: `2 * 10^9` slots is far beyond memory, so the
membership structure must be a **hash set**, not an array. Negative values are allowed, which is
another reason indexing by value is out. And `n` can be `0`, which means the answer must be
initialised to `0` and not to `1`.

---

# 4. What Should I Notice?

### "consecutive elements sequence" with an unsorted array

A set of values forms a consecutive run precisely when, for each value `x` in the run except
the smallest, `x - 1` is also in the run. That is a purely **local, membership-based**
characterisation — it never mentions ordering or position. The moment you can phrase the
property as "is this specific value present?", you are asking a question a hash set answers in
O(1), and you no longer need the data sorted.

### "You must write an algorithm that runs in O(n) time"

This explicitly forbids the sort-based answer, which is otherwise the correct instinct. Say the
sort solution anyway — an interviewer wants to see you produce a working baseline and then
notice the constraint that kills it. What O(n) demands is that each element is touched a
**constant number of times on average**, which is a strong hint that the answer will need an
amortized argument rather than an obviously-linear loop.

### Duplicates are explicitly in the examples

Example 3, `[1, 0, 1, 2] → 3`, exists to make sure you deduplicate. Converting to a `set` at
the start handles it in one step — and, less obviously, deduplication turns out to be
load-bearing for the *complexity* too, not just the correctness. Section 10 shows an input
where iterating the raw array instead of the set makes the algorithm quadratic.

### Values from `-10^9` to `10^9`

Rules out a bucket array, a bitset, or a counting sort over the value range: two billion slots
is not happening. It has to be a hash set. Also rules out any "offset by the minimum" trick,
because the span can be `2 * 10^9` even when `n` is small.

### `0 <= nums.length`

The empty array is legal. That kills `best = 1` as an initialiser, kills `max(nums)`-style
preprocessing, and means any `nums[0]` access needs a guard. Start the answer at `0`.

---

# 5. Brute-Force Approach

## Intuition

Every consecutive run present in the array starts at some value that is in the array. So try
each element as a starting point: from `value`, keep asking "is `value + 1` also here?" and
count how far you get. Take the best over all starting points.

To make this genuinely a *brute force* — the version you would write before thinking — do the
membership test the naive way, with `in` on the list itself. That is a linear scan, and it is
exactly the cost we are about to measure.

## Algorithm

1. Set `longest = 0`.
2. For each `value` in `nums`:
3. &nbsp;&nbsp;Set `length = 1` and `current = value`.
4. &nbsp;&nbsp;While `current + 1` appears somewhere in `nums`: increment `current`, increment
   `length`.
5. &nbsp;&nbsp;Update `longest = max(longest, length)`.
6. Return `longest`. (For an empty array the loop never runs and `0` is returned, which is
   correct.)

## Python Code

```python
from typing import List


class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        longest = 0

        for value in nums:
            length = 1
            current = value
            # `in` on a list is a full linear scan - that is exactly the cost
            # this brute force is meant to expose.
            while current + 1 in nums:
                current += 1
                length += 1
            longest = max(longest, length)

        return longest
```

## Time Complexity

Three nested costs. The outer loop runs `n` times. For a given starting value, the inner
`while` runs once per step of the run it walks, which can be as long as `n`. And each iteration
of that `while` executes `current + 1 in nums`, which is a **linear scan of the list**, costing
O(n).

So the worst case is `n` starts × up to `n` steps × O(n) per membership test = **O(n³)**. The
witness is easy: `nums = [1, 2, 3, ..., n]`. Starting from `1` we walk `n` steps; from `2`, `n-1`
steps; and so on — `Θ(n²)` total steps, each costing `Θ(n)` for the scan. At `n = 10^5` that is
around `10^15` operations. Not "slow"; impossible.

## Space Complexity

**O(1)** auxiliary — a handful of integers. The brute force uses no extra structure at all,
which is worth noting: like problem 23, the baseline already satisfies a space bound, and the
optimisation will have to *spend* space to buy time.

## Why This Approach Is Too Slow / Not Ideal

Two distinct, separable wastes:

1. **Every membership test rescans the whole list.** We ask "is `7` in `nums`?" by comparing 7
   against every element, and we do that from scratch every single time, having learned nothing
   from the previous 40 scans.
2. **Every run is re-walked from every one of its members.** On `[1, 2, 3, 4, 5]` we walk
   `1→2→3→4→5`, then `2→3→4→5`, then `3→4→5`, and so on. Five walks, all covering the same
   ground, all producing answers that are suffixes of the first one. Only the walk that starts
   at `1` — the smallest element of the run — could ever produce the maximum.

Those two wastes need two different fixes, and it is worth keeping them separate in your head:
the first is fixed by a data structure, the second by a *guard*. Fixing only the first still
leaves an O(n²) algorithm.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**Repetition 1 — the membership scan.** `current + 1 in nums` is a linear search for one
specific known value, executed over and over on an unchanging list. This is the same shape of
waste as problem 1's inner loop: a repeated O(n) search for a value we could have indexed once.

**Repetition 2 — re-walking runs.** This is the one that is specific to this problem and the
one that most candidates miss. Take `nums = [1, 2, 3, 4, 5]`. The walks are:

| start | steps walked | length found |
| ----: | -----------: | -----------: |
| 1 | 1→2→3→4→5 | 5 |
| 2 | 2→3→4→5 | 4 |
| 3 | 3→4→5 | 3 |
| 4 | 4→5 | 2 |
| 5 | — | 1 |

Total steps: `5 + 4 + 3 + 2 + 1 = 15`, i.e. `Θ(k²)` for a run of length `k`. And every walk
except the first produced a strictly worse answer. All of that work was not merely redundant —
it was *provably* incapable of improving the result.

## What information do I wish I had?

Two wishes, one per repetition.

> **Wish 1:** "I wish I could answer '*is the value `v` present?*' in O(1) instead of O(n)."

> **Wish 2:** "I wish I knew, before starting a walk, whether this value is the **smallest**
> element of its run — so I could skip the `k - 1` walks that are guaranteed to be dominated."

Wish 2 is the interesting one, and the beautiful part is that it is answered by exactly the
same primitive as wish 1. "Is `value` the smallest element of its run?" is equivalent to "is
`value - 1` absent from the input?" — because if `value - 1` were present, it would extend the
run downward and `value` would not be the smallest. So both wishes reduce to a single
membership query.

That reduction is the whole problem. It is worth pausing on in an interview: you do not need a
new structure for the second wish, you need to *notice that the structure you already have
answers it*.

## What data structure or technique provides that?

A **hash set** of the values — `values = set(nums)`. It grants wish 1 directly (expected O(1)
membership), and it grants wish 2 via the one-line test `value - 1 in values`.

Building the set also deduplicates for free, which handles Example 3 with no extra code, and —
as section 10 shows — is required for the linear bound, not merely convenient.

Why a set and not a map: we only ever ask *presence*, never "where" or "how many". Nothing is
associated with a value, so a `set` is exactly the right structure and a `dict` would be
carrying dead weight.

**And what about just sorting?** It is worth writing this one down, because it is the honest
baseline and the interviewer may accept it:

```python
from typing import List


class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        if not nums:
            return 0

        ordered = sorted(set(nums))
        longest = 1
        length = 1

        for i in range(1, len(ordered)):
            if ordered[i] == ordered[i - 1] + 1:
                length += 1
            else:
                length = 1
            longest = max(longest, length)

        return longest
```

O(n log n) time, O(n) space, and it is shorter to reason about than the optimal. It also
sidesteps the amortized argument entirely, which makes it a genuinely tempting answer. The one
thing wrong with it is the stated requirement — and in practice, at `n = 10^5`, Python's
`sorted` is fast enough that this version may well beat the "optimal" one in wall-clock time.
Say that; it shows you know the difference between asymptotics and performance.

## What complexity does that remove?

Applying the two fixes in order:

| version | membership cost | walks performed | total |
| ------- | --------------- | --------------- | ----- |
| brute force | O(n) per test | every element starts a walk | **O(n³)** |
| set, no guard | O(1) per test | every element starts a walk | **O(n²)** |
| set + start guard | O(1) per test | only run-starts walk | **O(n) expected** |

The middle row is the important one to say out loud, because it shows the hash set alone is
*not* enough. Swapping `nums` for a set fixes the scan but leaves `Θ(k²)` walking on a run of
length `k` — on `nums = list(range(100000))` that is about `5 * 10^9` steps, still hopeless.
The guard is what makes it linear, and section 10 proves why.

---

# 7. Optimal Approach

## Core Idea

1. Put every value into a hash set. This deduplicates and makes membership O(1).
2. For each distinct value, ask whether it is the **start** of a run: `value - 1 not in values`.
3. If it is not a start, skip it — some other iteration owns that run.
4. If it is a start, walk upward (`value + 1`, `value + 2`, ...) while each next value is in the
   set, counting as you go.
5. Return the longest count seen; `0` if there were no values at all.

## Why This Works

Partition the distinct values into **maximal consecutive blocks**: two values are in the same
block when they are joined by a chain of `±1` steps all of whose members are present. Every
distinct value belongs to exactly one such block, and every block has exactly one minimum.

- The guard `value - 1 not in values` is true **exactly** for block minima. So the set of
  values that trigger a walk is precisely the set of block minima — one per block.
- A walk from a block's minimum traverses that entire block and stops exactly at its maximum,
  because the first missing successor is by definition where the block ends. So the length it
  measures is the block's full size.
- The answer is the size of the largest block, and we measure every block exactly once, so the
  maximum over walks is the correct answer.

Nothing is missed (every block has a minimum, and every minimum triggers a walk), and nothing
is double-counted (a value that is not a minimum never starts a walk).

## Invariant

**Every distinct value belongs to exactly one maximal consecutive block, and the algorithm
performs exactly one upward walk per block — started from that block's minimum, and covering
exactly that block's members.**

Consequently, at the moment the loop finishes, `longest` holds the size of the largest maximal
block, which is the answer. And the total number of inner-`while` iterations across the entire
run equals `(number of distinct values) − (number of blocks)`, which is the amortized statement
proved in section 10.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `values = set(nums)`. This is one pass, O(n) expected, and it collapses duplicates.
2. Initialise `longest = 0`. Zero, not one — the empty input must return `0`.
3. Iterate over `values` — the **set**, not `nums`. (Section 10 explains why this is a
   complexity requirement, not a style choice.)
4. For each `value`, test `value - 1 in values`. If it is present, `continue`: this value is
   inside some run but not at its bottom, so it is not our job.
5. Otherwise `value` is the smallest member of its run. Set `length = 1` and `current = value`.
6. While `current + 1 in values`: increment `current`, increment `length`.
7. Update `longest = max(longest, length)`.
8. After the loop, return `longest`.

Two things to state as you write them: the guard is `continue`, not `break` (skipping one value
is not a reason to abandon the loop), and the walk goes strictly **upward** only — walking
downward as well would double-count and break the one-walk-per-block invariant.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        values = set(nums)
        longest = 0

        for value in values:
            # Only the smallest member of a run is allowed to walk it. If
            # value - 1 exists, this run is some other iteration's job.
            if value - 1 in values:
                continue

            length = 1
            current = value
            while current + 1 in values:
                current += 1
                length += 1

            longest = max(longest, length)

        return longest
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected**, and this is the section that has to be earned, because the code contains a
`while` nested inside a `for` and therefore *looks* quadratic.

**Step 1: the set build.** `set(nums)` performs `n` insertions, each expected O(1), so this is
expected O(n). Let `d = len(values)` be the number of distinct values; `d <= n`.

**Step 2: the guard.** The outer `for` runs exactly `d` times, and each iteration performs one
membership test `value - 1 in values`, expected O(1). So the guard costs expected O(d), which
is O(n). Nothing subtle here.

**Step 3: the inner `while` — the part that needs an argument.** Here is the exact bound, not
just a big-O.

Partition the `d` distinct values into maximal consecutive blocks `B_1, ..., B_m` with sizes
`k_1, ..., k_m`, so `k_1 + ... + k_m = d`. By the invariant of section 7:

- the inner `while` is entered **only** from a block minimum, and there are exactly `m` of
  those, one per block;
- the walk from the minimum of `B_j` performs exactly `k_j - 1` successful iterations (stepping
  from the minimum to the maximum), plus one final failed membership test that ends it.

Therefore the **total** number of inner-loop iterations over the entire run is

```
sum over j of (k_j - 1) = (k_1 + ... + k_m) - m = d - m
```

which is at most `d`, which is at most `n`. Add the `m` failed tests that terminate the walks
and the total membership work inside the `while` is `d - m + m = d` expected-O(1) operations.

So the total is expected `O(n)` for the set build, `O(d)` for the guards, and `O(d)` for all
walking combined — **O(n) expected overall**. The verification script asserts the identity
`total inner iterations == d - m` exactly, on thousands of random inputs, rather than trusting
the derivation.

**Why the guard is what makes this true — the counterfactual.** Remove `if value - 1 in
values: continue` and every value starts a walk. On a single block of size `k`, the walks cost
`(k-1) + (k-2) + ... + 0 = k(k-1)/2`. For `nums = list(range(2000))` that is `1,999,000` inner
iterations versus the guarded `1,999` — the script asserts both numbers exactly. At
`n = 10^5` the unguarded version does about `5 * 10^9` steps. The guard is not an optimisation;
it is the difference between O(n) and O(n²).

**Why iterating the set rather than `nums` is also required.** This is the subtler of the two
ways to lose the bound, and it survives code review often. Keep the guard but write
`for value in nums:` instead of `for value in values:`. The guard still correctly identifies
run-starts — but now a run-start that appears `D` times in the input triggers `D` separate
full walks of its block. Take `nums = [1] * 1000 + [1, 2, ..., 1000]`: the value `1` is a
run-start and appears 1001 times, so the block of size 1000 is walked 1001 times, for
`1001 × 999 = 999,999` inner iterations instead of `999`. That is a 1000× blow-up on an input
that is entirely legal, and the script asserts both counts. Iterating the deduplicated set caps
the number of walk-starts at one per distinct value, which is what the amortized argument
assumes.

**The honest caveat on "expected".** Every bound above is *expected*, not worst case, because
it rests on hash operations being O(1). Python's `set` of integers hashes an int to itself
(modulo the table size), so an adversary who knows the table size could in principle choose
values that all collide and degrade operations toward O(n). This does not happen with ordinary
data, and "expected O(n)" is the answer interviewers want — but saying the word "expected" is
the mark of someone who knows what a hash table actually guarantees.

## Space Complexity

**O(n).** The set holds `d <= n` distinct values. Everything else is a fixed number of integers,
and the loop is iterative so there is no stack growth. This is a real trade against the brute
force, which was O(1) space — we are buying time with memory, and the stated O(n) time
requirement is what makes that trade mandatory rather than optional.

---

# 11. Why Is This Optimal?

**Time: optimal up to constant factors, with a caveat about the model.** Ω(n) is a trivial lower
bound: any correct algorithm must read every element, since changing an unread `nums[k]` can
create or destroy a run and change the answer. Our algorithm is O(n) expected, so it matches.

The caveat worth stating: that Ω(n) argument is about *reads*, and our O(n) is *expected* over
the hash function, not worst case. The linear bound is entirely a consequence of having hashing
available. In a comparison-based or algebraic-decision-tree model — no hashing — you cannot
build an O(1) membership structure over arbitrary integers at all, and the closest relative of
the core question here ("do any two of these values differ by exactly 1?") sits right next to
element distinctness, which is `Ω(n log n)` in that model. So "O(n)" is a statement about the
machine model, not a claim that sorting is being beaten on its own terms. That distinction is
worth one sentence in an interview, and it is why the problem statement has to *say* "O(n)"
rather than leaving you to infer it from `n <= 10^5`.

**Space: not optimal, and the tradeoff is real.** O(1)-space solutions exist at O(n log n) time
(sort in place and scan). There is no known way to get O(n) time with O(1) extra space here,
because the whole method depends on O(1) membership queries over an arbitrary value set, and
that requires storing the set. This is the standard time-for-space trade, made mandatory by the
stated requirement.

---

# 12. Correctness Reasoning

**Every value is accounted for.** `values = set(nums)` contains exactly the distinct values of
`nums`. Define a graph on `values` with an edge between `x` and `x + 1` whenever both are
present; its connected components are exactly the maximal consecutive blocks. Every value lies
in exactly one component.

**Exactly one walk per block.** For a value `x`, the guard skips it iff `x - 1 in values`. The
values *not* skipped are exactly those with no present predecessor, i.e. the minimum of each
block. Each block has exactly one minimum (blocks are finite non-empty sets of integers), so the
number of walks equals the number of blocks, and each walk starts at a distinct block's minimum.

**Each walk measures its block exactly.** Starting from block minimum `x` with `length = 1`, the
loop advances while `current + 1 in values`. Since the block is `{x, x+1, ..., x+k-1}` and
`x + k` is absent (otherwise the block would extend), the loop performs exactly `k - 1`
advances and terminates with `length = k`. It cannot overshoot (it stops at the first absent
successor) and cannot stop early (every intermediate value is present by the definition of a
consecutive block).

**The maximum is correct.** `longest` is updated to the max over all block sizes, and the
answer to the problem is by definition the size of the largest maximal consecutive block.

**Duplicates cannot inflate the answer.** They are removed by `set` before any counting happens,
so a value contributes at most 1 to any length. `[1, 0, 1, 2]` becomes `{0, 1, 2}` and yields 3,
not 4.

**The empty input returns 0.** `set([])` is empty, the `for` never executes, and `longest` is
still its initial `0`. This is why the initialiser must be `0` and not `1`.

**It terminates.** The outer loop is a bounded iteration over a finite set. Each inner `while`
strictly increases `current` and is bounded above by the block's maximum, which is finite.

**Negative and extreme values need no special handling.** Only `value - 1` and `current + 1`
are computed, and Python integers are unbounded, so a value of `10^9` produces the probe
`10^9 + 1` with no overflow. (In a fixed-width language, `current + 1` at `INT_MAX` would
overflow — worth saying in a C++/Java interview.)

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty array | `[]` | Initialising `longest = 1`, or touching `nums[0]` / `max(nums)` before checking | `set([])` is empty, the loop body never runs, and `longest` stays `0` |
| Single element | `[7]` | Returning `0` because no `current + 1` was ever found | `length` starts at `1`, so a lone value scores 1 |
| All values identical | `[5, 5, 5, 5]` | Letting an equal neighbour extend the run, returning 4 | `set` collapses them to `{5}`; one walk, no successor, answer 1 |
| Duplicates inside a real run | `[1, 0, 1, 2]` (Example 3) | A sorted scan without dedup lets the repeat *break* the run (returns 2); "fixing" it by letting equal neighbours *extend* the run returns 4 | Dedup happens at `set(nums)`, before any counting, so neither error is expressible; answer is 3 |
| A run-start duplicated many times | `[1]*1000 + [1..1000]` | Iterating `nums` instead of the set — correct answer, but ~1000× the work (quadratic) | Iterating `values` caps walk-starts at one per distinct value |
| One long run, no gaps | `list(range(100000))` shuffled | Dropping the `value - 1 not in values` guard — still correct, but Θ(n²) | The guard means only the value `0` starts a walk; total inner steps = 99,999 |
| Two runs of equal length | `[10, 11, 1, 2]` | Using `>` vs `>=` incorrectly, or resetting `longest` instead of taking a max | `max(longest, length)` is order-independent; answer is 2 either way |
| Value extremes | `[10**9, -10**9]` and `[10**9 - 1, 10**9]` | Fixed-width overflow on `current + 1` in another language; assuming non-negative values | Only `±1` probes are computed; Python ints are unbounded and the set handles negatives |

---

# 14. Dry Run the Optimal Solution

`nums = [100, 4, 200, 1, 3, 2]` (official Example 1). After dedup, `values = {1, 2, 3, 4, 100,
200}`. Python iterates a set in an unspecified order; the table below uses ascending order for
readability, and the result is order-independent because every branch is decided by membership
alone.

| value | `value - 1` in set? | starts a walk? | walk performed | length | `longest` after |
| ----: | ------------------- | -------------- | -------------- | -----: | --------------: |
| 1 | `0` → no | **yes** | 1→2→3→4, then `5` absent | 4 | 4 |
| 2 | `1` → yes | no (skip) | — | — | 4 |
| 3 | `2` → yes | no (skip) | — | — | 4 |
| 4 | `3` → yes | no (skip) | — | — | 4 |
| 100 | `99` → no | **yes** | none, `101` absent | 1 | 4 |
| 200 | `199` → no | **yes** | none, `201` absent | 1 | 4 |

Result: **4**.

Read the "walk performed" column as the amortized argument in miniature. Six distinct values,
three blocks (`{1,2,3,4}`, `{100}`, `{200}`), and exactly `3 + 0 + 0 = 3` inner-loop iterations
in total — which is `d - m = 6 - 3 = 3`, precisely the formula from section 10. The three
skipped values are three walks that the unguarded version would have performed for nothing.

A second trace showing duplicates — `nums = [1, 0, 1, 2]` (Example 3), `values = {0, 1, 2}`:

| value | `value - 1` in set? | starts a walk? | walk performed | length | `longest` after |
| ----: | ------------------- | -------------- | -------------- | -----: | --------------: |
| 0 | `-1` → no | **yes** | 0→1→2, then `3` absent | 3 | 3 |
| 1 | `0` → yes | no (skip) | — | — | 3 |
| 2 | `1` → yes | no (skip) | — | — | 3 |

Result: **3**, not 4 — the duplicated `1` disappeared at the `set` call and never had a chance
to be counted twice.

---

# 15. How I Would Explain This While Coding

> "Consecutive by value, so positions don't matter and duplicates shouldn't count. The
> baseline is sort-and-scan, O(n log n), but the problem asks for O(n) so I can't sort. Without
> sorting, the only cheap question I have is 'is this exact value here?', which a hash set
> answers in O(1) — so I'll build a set first, which also deduplicates.
>
> Now the naive thing is: for every value, walk upward while the next value exists. That's
> correct but quadratic, because on a run of length k I walk it k times, once from each member,
> and every walk except the one from the bottom gives a shorter answer. So I want to walk each
> run exactly once, from its smallest element. And 'am I the smallest?' is the same kind of
> question the set already answers: I'm the smallest of my run exactly when `value - 1` isn't in
> the set.
>
> So: for each value, if `value - 1` is present, skip — someone else owns this run. Otherwise
> walk up and count. The reason this is linear even though there's a nested loop is that the
> inner loop only ever runs from a run's start, and the runs partition the distinct values — so
> across the whole execution the inner loop runs at most once per distinct value in total, not
> per outer iteration. Total is O(n) expected, O(n) space for the set. One detail: I iterate the
> set, not the original array, because a duplicated run-start would otherwise re-walk its run
> once per copy and put me back at quadratic."

---

# 16. How I Should Code It in an Interview

1. `values = set(nums)` on line one. Say what it buys: O(1) membership **and** deduplication,
   both of which the problem needs.
2. `longest = 0`. Say "zero, because the empty array must return zero" — this is the whole
   empty-input case, handled by an initialiser rather than a special case.
3. `for value in values:` — say **"the set, not `nums`"** and say why in one clause: a
   duplicated run-start would otherwise re-walk its whole run once per copy.
4. Write the guard **first**, before any counting: `if value - 1 in values: continue`. Narrate
   it as "only the bottom of a run does the walking".
5. Then `length = 1` and `current = value`, and the upward `while`.
6. `longest = max(longest, length)` after the walk, not inside it — updating inside is harmless
   but does `k` times the work for no reason.
7. `return longest`.

Order-of-operations traps that actually bite here:

> **The guard goes before the walk, and it is `continue`, not `break`.** `break` abandons the
> entire outer loop the first time you hit a non-start value. On `nums = [0, 1, 5, 6, 7]` the
> set iterates as `0, 1, 5, 6, 7`: `0` starts a walk and scores 2, then `1` is a non-start, the
> loop breaks, and the run `5, 6, 7` is never examined — the function returns 2 instead of 3.
> Skipping one value is not a reason to stop.

> **Iterate the set, not the array.** Both are correct; only one is O(n). This is the single
> most common way a "correct" submission on this problem times out, and it is invisible unless
> you have a duplicate-heavy test.

> **Walk upward only.** Adding a downward walk (`current - 1 in values`) as well is a natural
> instinct and it breaks the invariant: every value would then measure its whole block, so you
> are back to Θ(k²) — and if you keep the guard, the downward walk is dead code anyway, since a
> run-start has nothing below it.

> **Start `length` at 1, and `longest` at 0.** A lone value is a run of length 1; an empty input
> is length 0. Getting either initialiser wrong is an off-by-one on the two smallest cases.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = []
Expected: 0
The empty input. Catches `longest = 1`, and catches any `nums[0]`, `min(nums)` or `max(nums)`
preprocessing done before an emptiness check.
```

```text
nums = [1, 0, 1, 2]          (official Example 3)
Expected: 3
Duplicates inside a genuine run — and it catches the two opposite duplicate bugs at once.
A sorted scan that never deduplicates lets the repeated 1 BREAK the run and returns 2; one
that "handles" duplicates by letting an equal neighbour EXTEND the run returns 4.
```

```text
nums = [100, 4, 200, 1, 3, 2]   (official Example 1)
Expected: 4
The scattered-run case. Catches any lingering assumption that the run must be contiguous in
position, and catches a walk that stops at the first array gap.
```

```text
nums = [5, 5, 5, 5]
Expected: 1
All values identical. Isolates the overcounting half of the duplicate problem: a scan that
lets an equal neighbour extend the run returns 4 here with nothing else going on to
obscure it.
```

```text
nums = [1]*1000 + list(range(1, 1001))
Expected: 1000, and it must finish instantly
The duplicated-run-start shape. A version that iterates `nums` instead of the set gets the
right answer with ~1,000,000 inner iterations instead of 999 — right answer, wrong complexity.
Measure the iteration count, not just the output.
```

```text
nums = shuffled list(range(100000))
Expected: 100000, in well under a second
One giant run at the constraint ceiling. Catches a missing start-guard: without it this does
~5 * 10^9 inner steps. Also confirms the O(n) claim end to end.
```

---

# 18. Common Interview Mistakes

- **Reading "consecutive" as "contiguous in the array".** This turns the problem into a trivial
  scan and produces `2` on Example 1 instead of `4`. Confirm the reading before coding — it is
  the one clarification worth spending time on.
- **Dropping the `value - 1 not in values` guard.** The answer stays correct, which is what
  makes this so dangerous: it passes every small test and times out on the large ones. On a
  single run of 2,000 values it does 1,999,000 inner iterations instead of 1,999.
- **Iterating `nums` instead of `set(nums)`.** Same failure mode, subtler cause. The guard is
  present and correct, but a run-start appearing `D` times triggers `D` full walks. Reviewers
  read past this constantly.
- **Claiming O(n) without being able to prove it.** The nested `while` makes this look
  quadratic, and "trust me, it's linear" is not an answer. Be ready to say: the inner loop only
  runs from block minima, blocks partition the distinct values, so total inner iterations is
  `d - m <= n` across the whole execution.
- **Sorting and then claiming O(n).** Sorting is O(n log n) and the requirement is explicit. It
  is a fine *baseline* to present and a wrong *final answer*.
- **Walking both directions from each value.** Doubles the work and destroys the one-walk-per-
  block invariant. With the guard in place it is also pointless: run-starts have nothing below.
- **Using `break` instead of `continue` in the guard.** Abandons the outer loop entirely and
  returns whatever partial answer had been found — `[0, 1, 5, 6, 7]` gives 2 instead of 3.
- **Initialising `longest = 1`.** Wrong on the empty array, which the constraints explicitly
  allow.
- **Using a `dict` or `Counter` instead of a `set`.** Not wrong, but it stores counts nobody
  reads. If you reach for a `Counter`, ask yourself what you will do with the counts; the answer
  here is nothing.
- **Trying to index by value.** With `nums[i]` up to `±10^9`, a bucket array or bitset needs
  two billion slots. Say why it is out rather than silently not doing it.

---

# 19. Pattern Recognition

## Main Pattern

**Hash set membership + a "canonical start" guard**, giving an amortized linear scan: each
element is walked at most once *in total* because only one designated member of each group is
allowed to do the walking.

## What clues should make me think of it?

- The property you are looking for is defined by **exact value adjacency** (`x` and `x + 1`)
  rather than by position or ordering. Exact-value questions are hash-set questions.
- The problem **states an O(n) requirement** on unsorted data, which is a direct instruction
  that the sort-based answer is not wanted.
- The brute force re-derives the same group from each of its members, and there is a cheap test
  for "am I the canonical member of my group?" The canonical-start guard is the general fix, and
  it shows up far beyond this problem — spiral/boundary walks, island perimeter scans, interval
  merging from the earliest start.
- Values are unbounded or sparse, so array indexing by value is impossible.

## When should I NOT use this pattern?

- **When O(n log n) is acceptable and clarity matters.** Sort-and-scan is shorter, needs no
  amortized argument, and is often faster in practice at these input sizes.
- **When you need the runs themselves, in order, or need to answer repeated queries.** A sorted
  structure or a union-find with explicit components serves better than a one-shot scan.
- **When the data is dynamic** — values inserted and removed between queries. The scan is
  one-shot and would have to be redone from scratch; union-find or a balanced interval map is
  the right tool.
- **When adjacency is not exact** — "within 2 of each other", or "differ by at most k". A hash
  set answers only exact-membership questions; range adjacency needs sorting or an ordered
  structure.

## Related pattern

**Union-Find** (in this problem's topic tags) solves it by explicitly merging `x` with `x + 1`
and reporting the largest component — that is section 21. The hash-set version is the same
partition computed implicitly, which is why it is simpler. The canonical-start idea also
generalises: any time a brute force recomputes one group from each of its `k` members, look for
an O(1) test that nominates a single representative, and the `k`-fold redundancy disappears.

---

# 20. Interview Follow-Ups

**"Return the actual sequence, not just the length."**
Track the winning run's start alongside its length: when `length > longest`, record
`best_start = value` as well. At the end, return `list(range(best_start, best_start + longest))`.
Same complexity; the run is regenerated rather than stored, so still O(n) space overall.

**"What if you could not use extra space?"**
Sort in place and scan: O(n log n) time, O(1) extra space beyond the sort's own (Python's
`sorted` allocates; `list.sort()` is in-place but Timsort still uses O(n) in the worst case).
Point out that O(n) time and O(1) space together is not achievable by any known method here.

**"Prove the inner loop does not make this quadratic."**
The argument from section 10: the inner `while` is entered only from block minima; the blocks
partition the distinct values; the walk from block `B_j` runs `k_j - 1` times; summing gives
`d - m <= n` total inner iterations across the entire execution. This is the question the
problem is really testing, so have the two-sentence version ready.

**"What if duplicates should count — `[1, 1, 2]` is 3?"**
Then you need multiplicities: keep a `Counter` instead of a set, and when walking a run add
`counts[current]` rather than 1. The guard and the amortized argument are unchanged, because
they are about distinct values.

**"Solve it with Union-Find."**
Section 21. Worth knowing, since the topic tags list it and an interviewer may ask for it by
name.

**"What if the values arrive as a stream and you must report the answer after each insert?"**
That is a genuinely different problem — an incremental version. Keep a map from value to the
length of the block it belongs to, storing *correct* lengths only at the two **endpoints** of
each block; interior entries are allowed to go stale because they are never read. On inserting
`x` (skip it if `x` is already a key), look up `left = lengths.get(x - 1, 0)` and
`right = lengths.get(x + 1, 0)`, form `total = left + right + 1`, then write `total` to
`lengths[x]`, `lengths[x - left]` and `lengths[x + right]` — the first marks `x` as present,
the other two repair the merged block's endpoints. Track the running maximum of `total`.
O(1) expected per insert. This is the classic follow-up and it is worth having seen once.

**"How does this compare to sorting in wall-clock time at n = 10^5?"**
Often not favourably. Python's `sorted` is C-level Timsort with excellent locality; the hash-set
version does millions of interpreted-loop iterations with random memory access. Asymptotics say
one thing, constants say another — and knowing that is not a criticism of the algorithm, it is
knowing what the requirement is actually for.

---

# 21. Alternative Optimal Approach

**Union-Find (disjoint set union).** Compute the same partition explicitly: give every distinct
value its own component, union `x` with `x + 1` wherever both exist, and report the size of the
largest component.

```python
from typing import List


class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        if not nums:
            return 0

        values = set(nums)
        parent = {value: value for value in values}
        size = {value: 1 for value in values}

        def find(value: int) -> int:
            root = value
            while parent[root] != root:
                root = parent[root]
            while parent[value] != root:            # path compression
                parent[value], value = root, parent[value]
            return root

        def union(a: int, b: int) -> None:
            root_a, root_b = find(a), find(b)
            if root_a == root_b:
                return
            if size[root_a] < size[root_b]:         # union by size
                root_a, root_b = root_b, root_a
            parent[root_b] = root_a
            size[root_a] += size[root_b]

        for value in values:
            if value + 1 in parent:
                union(value, value + 1)

        return max(size[value] for value in values if parent[value] == value)
```

- Time: **O(n · α(n)) expected**, where `α` is the inverse Ackermann function — at most 4 for
  any input that fits in the universe, so effectively O(n). Path compression plus union by size
  is what buys that; either one alone gives O(n log n).
- Space: **O(n)** for the two dictionaries, which is a strictly larger constant than the single
  set of the main solution.

Why the hash-set scan is the better interview answer: it is a third of the code, its
complexity argument is a single counting sentence, and it has a smaller constant. Why union-find
is worth knowing anyway: it is in this problem's topic tags, so it is a plausible explicit
request; it makes the "these values form connected blocks" mental model concrete rather than
implicit; and it is the version that extends naturally if the problem becomes incremental or if
you later need to query which block a value belongs to.

One implementation detail worth noticing: the final line identifies roots with
`parent[value] == value` rather than by calling `find` again, because after all unions the roots
are exactly the self-parented entries, and `size` is only meaningful at roots.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash set membership + "only run-starts walk" guard (amortized linear)
**Brute Force:** For each element, walk upward testing `current + 1 in nums` on the raw list
**Brute Time:** O(n³) — `n` starts × up to `n` steps × O(n) per list membership scan
**Bottleneck:** Two separate wastes — every membership test rescans the list, and every run is
re-walked once from each of its members
**Key Insight:** A value is the start of its run exactly when `value - 1` is absent — so the
same hash set that makes membership O(1) also tells you which walks to skip
**Optimal Algorithm:** `values = set(nums)`; for each `value` in **`values`**, skip if
`value - 1 in values`; otherwise walk `current + 1` upward, counting; take the max
**Optimal Time:** O(n) expected — total inner-loop iterations across the whole run is exactly
`(distinct values) − (number of runs)`, not per outer iteration
**Optimal Space:** O(n) for the set
**Invariant:** Exactly one upward walk per maximal consecutive block, started from its minimum
**Main Edge Case:** `[]` → 0 (so `longest = 0`, never 1); and `[1]*1000 + [1..1000]`, where
iterating `nums` instead of the set silently becomes quadratic
**Main Coding Trap:** The guard must come **before** the walk and use `continue`, not `break` —
and iterate the deduplicated set, not the original array

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python or
notebook files. A search by problem title, by LeetCode slug (`longest-consecutive-sequence`)
and by normalised filename found no implementation to compare against.

If a solution appears here later, the four things to check are: (a) does it deduplicate before
counting, or does `[1, 0, 1, 2]` return 4, (b) is the `value - 1 not in values` guard present —
without it the answer is right and the complexity is quadratic, (c) does the outer loop iterate
the **set** rather than `nums`, which is the same failure with a subtler cause, and (d) does it
return `0` on the empty array. A quick way to smoke-test any candidate implementation for
complexity rather than correctness: run it on `[1]*1000 + list(range(1, 1001))` and on a
shuffled `range(100000)`, and count inner-loop iterations rather than trusting the output.

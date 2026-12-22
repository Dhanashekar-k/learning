# Intersection of Two Arrays

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/intersection-of-two-arrays
**Topics:** Array, Hash Table, Two Pointers, Binary Search, Sorting
**Main Pattern:** Hash set membership (set intersection)
**CSV Position:** 64
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given two integer arrays `nums1` and `nums2`, return the values that appear in **both** of them.

Three pieces of wording carry all the weight:

- **"Each element in the result must be unique."** The answer is a set of **distinct values**,
  not a multiset. `nums1 = [1,2,2,1]` and `nums2 = [2,2]` gives `[2]` — one `2`, even though `2`
  occurs twice on both sides. Duplicates on *either* input collapse.
- **"You may return the result in any order."** No ordering requirement at all. You never have to
  sort, and you must not write a test that asserts a specific list — the grader compares the
  result as a set. `[4,9]` and `[9,4]` are both accepted for example 2.
- **"Intersection"** is meant in the set-theoretic sense: the answer is
  `{v : v occurs in nums1 and v occurs in nums2}`. Nothing about positions, counts, or contiguity.

Constraints: `1 <= len(nums1), len(nums2) <= 1000` and `0 <= nums1[i], nums2[i] <= 1000`. Both
arrays are non-empty. The value range is small and non-negative — a detail that turns out to
matter (section 4).

The genuinely important thing to establish before coding is that **this is not LeetCode 350**.
*Intersection of Two Arrays II* is the multiset version, where a value appearing twice in both
arrays appears twice in the answer. The two problems look identical and need different
algorithms — a set for this one, a `Counter` for that one. Naming which you are solving is the
first thing to say.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately flag the distinct-versus-multiset ambiguity — it is the only place
   this problem hides a real decision.
2. Confirm that order does not matter.
3. Give the tiny example that distinguishes the two readings.
4. Name the brute force, say what its inner loop actually *is*, and then name the fix.

Something you could actually say:

> "So I need the values that appear in both arrays. Before I code — do you want distinct values,
> or should multiplicity count? With `[1,2,2,1]` and `[2,2]`, distinct gives `[2]` and multiset
> would give `[2,2]`. The statement says unique, so I'll go with the set version, but they're
> genuinely different problems.
>
> The obvious approach is: for each value in the first array, scan the second array for it. That's
> `O(n·m)`. But look at what that inner loop is — it's a membership test. 'Does this value appear
> anywhere in `nums2`?' That's exactly what a hash set answers in `O(1)`, so I'll dump one array
> into a set and stream the other one against it. `O(n + m)` time. And I'll collect the hits in a
> set too, which gives me the uniqueness requirement for free instead of checking for it."

---

# 3. Clarifying Questions

- **Distinct values, or does multiplicity matter?** The one question that changes the algorithm.
  (Here: distinct.)
- **Does the order of the result matter?** (Here: no. If it did — say, "sorted" or "in order of
  first appearance in `nums1`" — the collection step changes.)
- **Are either of the arrays sorted?** They are not, but if they were, two pointers would give
  `O(n + m)` with no extra memory and would be the better answer.
- **May I sort or otherwise mutate the inputs?** This decides whether the sorting-based
  alternative really costs `O(1)` extra space or `O(n + m)` for copies.
- **How large can they get, and can one be much larger than the other?** If one side is huge and
  the other tiny, I want the set built over the small side.
- **Is the value range bounded?** It is — `0` to `1000` — which enables a fixed-size lookup table
  whose memory does not grow with the input at all.
- **Will `nums1` be reused across many calls?** If so, build its set once and hoist it out; each
  query then costs `O(m)`.

**Which constraints actually decide the algorithm:** honestly, not the length bound. With
`n = m = 1000` the brute force does at most `10^6` comparisons and passes comfortably — claiming
it would TLE here would be wrong. You write the hash-set version because it is *simpler* and
because the `O(n·m)` shape stops working the moment the arrays reach `10^5`. The constraint that
does real work is **`0 <= value <= 1000`**: it caps the answer at 1001 entries no matter how long
the inputs are, and it makes a 1001-slot lookup table a legitimate constant-space implementation
(section 20).

---

# 4. What Should I Notice?

### "Unique elements", "any order" — this is a set, spelled out

The problem is literally asking for `set(nums1) & set(nums2)`, rendered as a list. When the
required output is *a set of values with no order and no repeats*, the data structure to reach
for is the one whose semantics already are "distinct values, unordered". Every property you would
otherwise have to enforce by hand — deduplication, no positional meaning — comes for free.

### The brute force's inner loop is a membership test, not a computation

"For each `x` in `nums1`, is `x` somewhere in `nums2`?" is a yes/no question about a single value.
That is the same shape as *Two Sum*'s inner loop, and it has the same fix: hashing turns a linear
search for one value into a constant-time probe. Recognising *membership test* as a category is
worth more than memorising either solution.

One difference from *Two Sum* is worth naming: there we needed the partner's **index**, so we
needed a map. Here we only need existence, so a **set** is enough.

### Duplicates appear on both sides and must collapse on both sides

`[1,2,2,1]` against `[2,2]`. A value can repeat in the array you scan (causing repeated lookups
of the same value) and in the array you probe (causing repeated *hits* for the same value). A
list-based accumulator has to guard against the second with `if x not in result`, which is itself
a linear scan. A set accumulator has no such problem: adding a value that is already present is a
no-op.

### "Any order" removes work, and it also breaks naive tests

Since nothing needs sorting or stabilising, you can stop as soon as you have the distinct common
values in any container. The trap is on the testing side: the most common way to "fail" this
problem on your own machine is an assertion like `assert result == [4, 9]` that gets `[9, 4]`.
Compare as sets, or sort both sides before comparing.

### Values are in `0..1000` and lengths are ≤ 1000

Two consequences. First, there are at most 1001 distinct values, so **the answer is at most 1001
long regardless of input size** — the output is bounded by the value range, not the array length.
Second, a `bytearray(1001)` is a perfectly good membership structure whose memory is a constant,
independent of `n` and `m`. That is a real alternative, not a curiosity (section 20).

### The arrays are not sorted

If they were, a merge-style two-pointer walk gives `O(n + m)` time with `O(1)` extra space —
better than hashing on memory with no time penalty. They are not, so sorting first would cost
`O(n log n + m log m)`, which is asymptotically worse than hashing. Sorted-ness is the single fact
that flips which algorithm is right, which is why it belongs in the clarifying questions.

---

# 5. Brute-Force Approach

## Intuition

Take the definition literally. For every value in `nums1`, look through `nums2` for a match. If
you find one, that value belongs in the answer — unless it is already there, since the answer must
be distinct.

## Algorithm

1. Create an empty list `result`.
2. For each `x` in `nums1`:
3. &nbsp;&nbsp;For each `y` in `nums2`:
4. &nbsp;&nbsp;&nbsp;&nbsp;If `x == y`: append `x` to `result` unless it is already in `result`,
   then `break` out of the inner loop — one match is enough to establish membership.
5. Return `result`.

## Python Code

```python
from typing import List


class Solution:
    def intersection(self, nums1: List[int], nums2: List[int]) -> List[int]:
        result = []

        for x in nums1:
            for y in nums2:
                if x == y:
                    if x not in result:          # keeps the output distinct
                        result.append(x)
                    break                        # one match is enough

        return result
```

## Time Complexity

**O(n · m)** in the dominant term. The outer loop runs `n` times; each inner scan costs up to `m`
comparisons (less when it breaks early, but a value absent from `nums2` always costs the full
`m`). On top of that, every successful match performs `x not in result`, a linear scan over the
answer so far, costing `O(k)` where `k` is the current answer size — so the true bound is
`O(n·m + n·k)`, and since `k ≤ min(n, m, 1001)` the product term dominates. Worst case at the
stated limits: `1000 × 1000 = 10^6` comparisons.

## Space Complexity

**O(k)** for the returned list, `k ≤ 1001`, and **O(1)** auxiliary. The brute force wastes no
memory at all — its entire inefficiency is in time.

## Why This Approach Is Too Slow / Not Ideal

Again, the honest version first: **at `n = m = 1000` this passes.** `10^6` comparisons is a
fraction of a second, and asserting a timeout that would not happen is a bad habit.

The real objections:

1. **The same question is asked and re-answered.** "Does the value `7` occur in `nums2`?" has one
   answer for the whole run, but the brute force recomputes it from scratch for every occurrence
   of `7` in `nums1`. Feed it `nums1 = [1] * 1000` and it performs a thousand identical scans of
   `nums2`, each one `O(m)`, to learn a single bit of information.
2. **The deduplication is a second hidden linear search**, nested inside the first. `x not in
   result` re-walks the answer on every hit. It is easy to overlook this when quoting the
   complexity, and it is exactly the kind of hidden `O(k)` that turns a claimed `O(n + m)` into
   something else.
3. **The shape does not survive scale.** `O(n·m)` at `n = m = 10^5` is `10^10`. The version worth
   knowing is the one that still works when the constraints are raised, and the whole point of an
   Easy problem in an interview is which habits it reveals.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct repetitions, and it is worth separating them because they have the same fix applied
twice.

**Repetition 1 — the membership question.** The inner loop answers *"does value `v` occur
somewhere in `nums2`?"*. That answer is a property of `nums2` and `v` alone; it never changes
during the run. Yet it is recomputed once per element of `nums1`, at `O(m)` each. If `nums1` holds
`d` distinct values across `n` positions, the algorithm performs `n` scans to learn `d` facts, and
`n - d` of those scans are pure duplication.

**Repetition 2 — the "have I already recorded this?" question.** `x not in result` is a linear
search through the answers accumulated so far, run again on every hit, rediscovering what previous
iterations already established.

Both are **linear searches for one specific value**. That is the signature of a hash-based fix.

## What information do I wish I had?

> "I wish I could ask, in `O(1)`: *does this value occur anywhere in the other array?* — and
> separately, in `O(1)`: *have I already put this value in my answer?*"

Note what is *not* in the wish. I do not want a position, a count, or an ordering. I want a pure
yes/no on presence, twice. The narrowness of the wish is what tells you a **set** suffices where
*Two Sum* needed a **map**.

## What data structure or technique provides that?

A hash set, used in two roles:

- **`seen = set(one array)`** — built in a single pass, answers "is `v` present?" in `O(1)`
  expected by hashing `v` and probing a table, rather than comparing against every stored element.
  Constructing it also silently deduplicates that array, so repeated values cost nothing.
- **`common = set()`** — collects the hits. Adding a value already present is a no-op, so the
  uniqueness requirement is *enforced by the data structure* rather than checked by code. This is
  strictly better than an `if x not in result` guard: it is `O(1)` instead of `O(k)`, and it
  cannot be forgotten.

One refinement that costs one line and is worth stating: **hash the smaller array and stream the
larger one.** Both orders are correct — intersection is symmetric — but the set's size determines
peak memory, so hashing the smaller side makes the space bound `O(min(n, m))` instead of `O(n)`.
When one array is tiny and the other is enormous, this is the difference between a solution that
fits in memory and one that does not.

## What complexity does that remove?

The inner loop disappears entirely, and so does the dedupe scan:

| | Brute force | Optimal |
| --- | --- | --- |
| Per element of the streamed array | `O(m)` scan | `O(1)` expected probe |
| Per hit | `O(k)` dedupe scan | `O(1)` expected insert |
| Total time | `O(n·m + n·k)` | `O(n + m)` expected |
| Auxiliary space | `O(1)` | `O(min(n, m))` |

**`O(n·m) → O(n + m)`**, paid for with `O(min(n, m))` memory. That is the standard time-for-space
trade, and here the space bought is capped twice over — by the smaller array's length and by the
1001 possible values.

---

# 7. Optimal Approach

## Core Idea

Put every value of the smaller array into a hash set. Walk the larger array once; every value
that the set contains is a common value, so drop it into a second set. Return that second set as
a list.

## Why This Works

A value `v` belongs in the answer exactly when `v` occurs in `nums1` **and** `v` occurs in
`nums2`. The first condition is decided by membership in `seen`; the second is decided by the fact
that we only ever test values encountered while iterating the other array. So a value reaches
`common` if and only if both conditions hold — which is the definition of the intersection.

Uniqueness comes from `common` being a set, and the unspecified output order is exactly what a set
provides, so nothing has to be arranged afterwards.

## Invariant

**After the loop has processed the first `k` elements of the streamed array, `common` contains
exactly the distinct values that occur both in the hashed array and among those first `k`
elements.**

Two supporting facts make that invariant hold:

- **`seen` is read-only for the entire loop.** It is fully built before the first probe, so a
  probe can never miss a value that appears later in the hashed array. This is why the
  construction must complete before the scan begins, and why you cannot interleave the two passes.
- **`common` only grows, and only by values that passed the probe.** Nothing is ever removed, so a
  value once found stays found, and no value enters without evidence.

At the end, `k` is the full length of the streamed array, so `common` is exactly the intersection.

---

# 8. Step-by-Step Optimal Algorithm

1. If `nums1` is longer than `nums2`, swap the two local names so that `nums1` refers to the
   shorter array. This changes nothing about the answer — intersection is symmetric — and it caps
   the memory at `O(min(n, m))`. It rebinds local names only; the caller's lists are untouched.
2. Build `seen = set(nums1)` in one pass. This both provides `O(1)` membership testing and
   deduplicates the smaller array.
3. Create an empty set `common`.
4. For each value `x` in `nums2`: if `x` is in `seen`, add `x` to `common`.
5. Return `list(common)`.

The ordering constraint is in steps 2 and 4: **the set must be fully built before any probe
happens.** Interleaving the two passes — probing while still inserting — would miss any pair whose
match lies later in the hashed array.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def intersection(self, nums1: List[int], nums2: List[int]) -> List[int]:
        if len(nums1) > len(nums2):
            nums1, nums2 = nums2, nums1          # hash the smaller side

        seen = set(nums1)
        common = set()

        for x in nums2:
            if x in seen:
                common.add(x)

        return list(common)
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n + m) expected.** Building `seen` walks the smaller array once, hashing and inserting each
value at `O(1)` expected cost. The loop runs once per element of the larger array, performing one
`O(1)` expected membership test and at most one `O(1)` expected insert. `list(common)` is `O(k)`
where `k = |answer| ≤ min(n, m)`. Summing: `Θ(n + m)`.

"Expected", not worst case — hash tables degrade when keys collide, and an adversary choosing keys
can in principle push a table to `O(n)` per operation and the algorithm to `O(n·m)`. For small
non-negative integers in `0..1000`, where Python hashes an `int` to itself and the table is sized
to keep the load factor low, this does not happen in practice. Saying "expected" out loud is the
precise version; it is also the honest counterweight to the sorting-based alternative, whose
`O((n + m) log)` bound is a *guarantee* rather than an average.

## Space Complexity

**O(min(n, m)) auxiliary.** `seen` holds at most one entry per distinct value of the shorter
array — the swap in step 1 is what makes it `min` rather than `|nums1|`. `common` and the returned
list hold at most `k ≤ min(n, m)` entries.

Under this problem's specific constraints there is a second, tighter bound: there are only 1001
possible values, so neither set can ever exceed 1001 entries no matter how long the inputs are. So
the real footprint is `O(min(n, m, 1001))` — which is what makes the bounded-table variant in
section 20 a genuinely constant-space solution here.

---

# 11. Why Is This Optimal?

**Time is optimal, with a defensible lower bound.** Any correct algorithm must read every element
of both arrays. Suppose an algorithm answers without inspecting `nums1[k]`. An adversary sets
`nums1[k]` to a value that occurs in `nums2` and nowhere else in `nums1`; the correct answer gains
an element, but the algorithm — which never read that position — must produce the same output for
both inputs and is therefore wrong on one. The symmetric argument covers `nums2`. So `Ω(n + m)`
reads are necessary, and this algorithm is `Θ(n + m)` expected.

**Space is a choice, not a requirement — and here the constraints allow better.** Be honest about
this rather than claiming the hash set is optimal in both dimensions:

- Sorting both arrays in place and merging (section 21) gives `O(1)` extra space at
  `O(n log n + m log m)` time. So `O(min(n, m))` memory is not forced.
- More pointedly, because values are confined to `0..1000`, a `bytearray(1001)` lookup table
  (section 20) achieves `O(n + m)` time **and** genuinely constant space. Under the stated
  constraints, that variant dominates the hash set on both axes.

So the accurate claim is: the hash-set solution is **time-optimal and the right general answer**
— the one that does not depend on the value range and keeps working when the values become
arbitrary 64-bit integers or strings. The bounded-table version is better *for these exact
constraints*, and noticing that is a point in your favour, not a contradiction.

---

# 12. Correctness Reasoning

**Soundness — every value returned is genuinely common.** A value enters `common` only inside the
`if x in seen` branch. `x in seen` means `x` occurs in the hashed array; `x` came from iterating
the streamed array, so it occurs there too. Hence every element of `common` occurs in both inputs.

**Completeness — no common value is missed.** Let `v` occur in both arrays. Since `seen` is built
from the entirety of one array before the loop begins, `v ∈ seen`. Since `v` occurs in the other
array, the loop reaches an index holding `v`; at that iteration the membership test succeeds and
`v` is added. So every common value is present in the output.

**Distinctness.** `common` is a set: `add` on a value already present is a no-op. Therefore
`list(common)` contains no repeated value, satisfying "each element in the result must be unique"
without any explicit check. Duplicates in the *hashed* array are absorbed by `set(...)`
construction; duplicates in the *streamed* array are absorbed by repeated `add` calls being
idempotent.

**The swap does not change the answer.** `A ∩ B = B ∩ A`, so which side is hashed and which is
streamed is immaterial to the result — it affects only peak memory. And in Python,
`nums1, nums2 = nums2, nums1` rebinds two local names; it does not mutate the list objects, so the
caller's arrays are unaffected.

**Order is unconstrained.** Iteration order over a Python set is an implementation detail, and the
problem explicitly permits any order, so no ordering obligation is violated.

**Termination.** `set(nums1)` is a bounded pass over a finite list, and the main loop is a bounded
`for` over a finite list. Neither can loop.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| No common values | `[1,2,3]`, `[4,5,6] → []` | Returning `None`, or code that assumes at least one hit before converting the result | `common` stays empty and `list(set())` is `[]` |
| Duplicates on both sides | `[1,2,2,1]`, `[2,2] → [2]` | Emitting `[2,2]` — that is LeetCode 350's answer, not this problem's | `common` is a set, so the second hit on `2` is a no-op |
| The value `0` | `[0]`, `[0] → [0]` | Truthiness-based presence checks (`if seen.get(x):`, `filter(None, ...)`, using `0` as a "not found" sentinel) silently drop a legal value | Presence is tested with `x in seen`, which is a containment test, not a truth test |
| Minimum sizes | `[7]`, `[8] → []`; `[7]`, `[7] → [7]` | Loop bounds assuming two or more elements; an off-by-one on a single-element scan | No length assumptions anywhere; both passes handle length 1 |
| Wildly asymmetric sizes | `[999]` against `list(range(1000))` | Hashing the larger side wastes memory; worse, a swap that changes which array is *iterated* but not which is *hashed* returns one array's whole value set | The swap makes the shorter array the hashed one, and correctness is symmetric in the two arrays |
| One array contained in the other | `[5,6]`, `[1,2,3,4,5,6,7] → [5,6]` | A merge-style loop that stops when the shorter side is exhausted and misses later matches | Both passes are independent full scans |
| Result order | `[4,9,5]`, `[9,4,9,8,4] → [9,4]` or `[4,9]` | A local test asserting list equality fails spuriously; sorting the result "to be safe" wastes `O(k log k)` and hides the misunderstanding | Any order is accepted; compare as sets when testing |
| Maximum constraints | 1000 × 1000, values `0..1000` | Brute force does `10^6` comparisons — it passes here, so a timeout-based justification for the set version is simply false | About 2000 hash operations; the answer is capped at 1001 entries by the value range |

---

# 14. Dry Run the Optimal Solution

`nums1 = [4, 9, 5]`, `nums2 = [9, 4, 9, 8, 4]` (the second official example).

**Setup.** `len(nums1) = 3` is not greater than `len(nums2) = 5`, so no swap happens; the shorter
array is already the one being hashed. `seen = {4, 9, 5}` — one pass, three inserts.

| step | `x` from `nums2` | `x in seen`? | `common` before | `common` after |
| ---- | ---------------: | ------------ | --------------- | -------------- |
| 1 | 9 | yes | `{}` | `{9}` |
| 2 | 4 | yes | `{9}` | `{9, 4}` |
| 3 | 9 | yes | `{9, 4}` | `{9, 4}` — already present, `add` is a no-op |
| 4 | 8 | no | `{9, 4}` | `{9, 4}` |
| 5 | 4 | yes | `{9, 4}` | `{9, 4}` — second no-op |

Return `list({9, 4})`, which is `[9, 4]` or `[4, 9]` — both accepted.

Steps 3 and 5 are the interesting ones: they are the repeated hits that a list-based accumulator
would have to guard against with an `O(k)` scan, and that the set absorbs for free. Note also that
`5` sits in `seen` and never appears in the output, because it was never encountered in `nums2`
— membership in the set is a necessary condition, not a sufficient one.

---

# 15. How I Would Explain This While Coding

> "The brute force is: for every value in the first array, scan the second array for a match. That
> inner loop isn't computing anything — it's a membership test, 'is this value present?' — and
> that's the signal to hash.
>
> So I'll build a set from one array. That's one pass, and it also collapses that array's
> duplicates, which I want anyway since the answer has to be distinct. Then I walk the other array
> and keep whatever the set contains.
>
> I'm collecting the hits into a second set rather than a list, because a value can hit more than
> once — `[2,2]` probing against a set containing `2` gives me two hits for one answer element.
> With a set that's automatically idempotent; with a list I'd need an `x not in result` check on
> every hit, and that check is a linear scan, which quietly puts an `O(k)` back inside my loop.
>
> One line of tidying: I swap so the set is built over the shorter array. Intersection is
> symmetric so it doesn't affect the answer, but it means my memory is bounded by the smaller
> input rather than whichever one happened to be first.
>
> That's `O(n + m)` expected time and `O(min(n, m))` space. And I'll return `list(common)`, not
> the set, because the signature says list."

---

# 16. How I Should Code It in an Interview

1. **Ask distinct-versus-multiset before writing anything**, and say which problem you are
   solving. Writing LC 350's solution to LC 349's statement is the most expensive mistake
   available here and it is a reading error, not a coding one.
2. **Swap so the smaller array gets hashed**, and say why in one sentence. It is one line and it
   is the difference between `O(n)` and `O(min(n, m))` memory.
3. **Build the set completely before you probe.** `seen = set(nums1)` on its own line. Do not try
   to fuse the two passes into one loop — a probe issued before the set is finished can miss a
   match that lies later in the hashed array.
4. **Iterate the array you did *not* hash.** After a swap this is the easiest place to slip: if
   you hash `nums1` and then also iterate `nums1`, every probe succeeds and you return
   `set(nums1)` — which looks completely plausible on symmetric test cases like `[1,2] / [1,2]`
   and is wrong everywhere else. Test with lopsided inputs specifically to catch this.
5. **Collect into a set, not a list.** That is what makes the output distinct. If you insist on a
   list, you owe an `if x not in result` guard, and you must then stop claiming `O(n + m)`.
6. **Return `list(common)`.** The signature says `List[int]`; some test harnesses will not accept
   a `set`.
7. **Do not sort the result.** "Any order" means any order; sorting is `O(k log k)` of wasted work
   and signals you did not trust the statement.

The order-of-operations trap, stated plainly:

> **Build the whole set first, then probe with the other array — and probe with the *other* one.**
> Both halves of that sentence are places people slip, and neither failure raises an exception.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums1 = [1, 2, 2, 1], nums2 = [2, 2]
Expected: [2]
The distinctness case. Catches a multiset solution (which returns [2, 2]) and catches a
list-based accumulator missing its dedupe guard.
```

```text
nums1 = [4, 9, 5], nums2 = [9, 4, 9, 8, 4]
Expected: {4, 9} in any order
Repeated hits on values already recorded. Also the test to write carefully: asserting
result == [4, 9] can fail on a correct solution -- compare sorted(result) or set(result).
```

```text
nums1 = [1, 2, 3], nums2 = [4, 5, 6]
Expected: []
Empty intersection. Catches code that assumes at least one match, and catches returning None
instead of an empty list.
```

```text
nums1 = [0], nums2 = [0]
Expected: [0]
Zero is a legal value. Catches any truthiness-based presence check -- `if seen.get(x):`,
`filter(None, ...)`, or 0 used as a "not found" sentinel -- all of which return [].
```

```text
nums1 = list(range(1000)), nums2 = [999]
Expected: [999]
Lopsided sizes with the big array first. Catches a swap bug that hashes and then iterates the
same array, which would return all 1000 values instead of one.
```

---

# 18. Common Interview Mistakes

- **Solving LeetCode 350 instead.** Returning `[2, 2]` for `[1,2,2,1] / [2,2]` is the multiset
  answer. Re-read "each element in the result must be unique" before coding.
- **Hashing one array and then iterating that same array.** Every probe succeeds and you return
  that array's distinct values. It survives every symmetric test case, which is what makes it
  dangerous.
- **Accumulating into a list with `if x not in result`** and still quoting `O(n + m)`. The guard
  is a linear scan of the answer, so the real bound has an `O(n·k)` term. Use a set, or quote the
  honest complexity.
- **Writing `if x in nums2` inside a loop.** `in` on a *list* is a linear scan, so this is the
  brute force wearing the optimal solution's clothes — `O(n·m)` while sounding like `O(n)`. `in`
  is `O(1)` on a set and `O(m)` on a list, and the syntax is identical, which is exactly why this
  slips through.
- **Returning a `set`** where the signature says `List[int]`.
- **Sorting the result** without being asked, or worse, sorting it to make a brittle
  order-dependent test pass.
- **Testing with `assert result == [4, 9]`.** Correct solutions fail this. Compare as sets.
- **Treating `0` as absent** via `dict.get` truthiness or a `0` sentinel. `0` is inside the legal
  value range.
- **Jumping to two pointers without checking whether the arrays are sorted.** They are not; two
  pointers on unsorted input silently returns wrong answers rather than crashing.
- **Reaching for `set(nums1) & set(nums2)` and slipping to `|` or `-` under pressure.** The
  one-liner is correct and is what you would ship — but write the explicit loop in the interview,
  where there is something to narrate and one fewer operator to get wrong.

---

# 19. Pattern Recognition

## Main Pattern

**Hash set membership** — convert a repeated "is this value present?" linear search into an
`O(1)` probe, and use the set's own semantics to enforce distinctness.

## What clues should make me think of it?

- The brute force's inner loop is a **yes/no membership test on a value**, not a computation.
- The required output is **a set of values**: unique, unordered, positions irrelevant.
- **Duplicates must collapse.** Sets do that structurally; lists need explicit guards.
- The same lookup question is asked **many times against a fixed collection** — build the lookup
  structure once, query it repeatedly.
- The values are **not** conveniently small integers you could index an array by (here they are,
  which is why the bounded-table alternative exists — but hashing is the answer when they are not).

## When should I NOT use this pattern?

- **When you need counts, not presence.** Multiset intersection (LC 350), "elements appearing at
  least twice", "most frequent" — those need a `Counter`, and a set throws away exactly the
  information they need.
- **When the inputs are already sorted.** A two-pointer merge is `O(n + m)` with `O(1)` extra
  space, beating the set on memory at no cost in time.
- **When memory is the binding constraint** and mutation is allowed — sort in place and merge.
- **When the value range is small and known**, as here: a fixed-size lookup table is faster and
  uses constant memory.
- **When you need the result in order of first appearance.** A set discards that; you would
  iterate in order and use the set only as a filter, appending to a list.

## Related pattern

*Two Sum* (problem 001) is the same reflex with a **map** instead of a set, because it needs the
partner's index rather than just its existence — "do I need a position or only a yes/no?" is the
question that picks between them. *Longest Consecutive Sequence* (problem 025) uses set membership
to probe for neighbours in `O(1)`, turning an `O(n log n)` sort into `O(n)`. *Contains Duplicate*
is the degenerate single-array version: build the set and compare sizes.

---

# 20. Interview Follow-Ups

**"What if duplicates should count?"** — *Intersection of Two Arrays II (LC 350)*.
Now the answer is a multiset: a value appearing `a` times in one array and `b` times in the other
appears `min(a, b)` times. Build a `Counter` of the smaller array, then walk the larger one
decrementing: emit `x` and decrement its count whenever the count is still positive. `O(n + m)`
time, `O(min(n, m))` space. Note the structural difference — the set solution deliberately
discards multiplicity, so it cannot be patched into this; you swap the data structure.

**"What if both arrays are already sorted?"**
Two pointers, no hashing, no extra memory — see section 21. This is the case where the alternative
is strictly better, which is why "are they sorted?" is worth asking up front.

**"`nums2` is enormous and lives on disk; `nums1` fits in memory."**
This is precisely why the swap exists. Hash the small array once, then **stream** the large one
past it, keeping only the hits. Memory stays `O(|nums1|)` and the huge array is read exactly once,
sequentially — the classic hash-join build/probe split.

**"Both arrays are too large for memory."**
Two standard answers. Either external-sort both and run the two-pointer merge with buffered reads,
or hash-partition both by `hash(v) % k` into `k` buckets, so that equal values always land in the
same bucket pair, and intersect one bucket pair at a time in memory. The second is how distributed
joins work.

**"Intersect `k` arrays."**
Start from the smallest array's value set and intersect it against each remaining array in turn,
shrinking the working set as you go — total work `O(total elements)`, and it terminates early once
the working set empties. Alternatively count, but **deduplicate each array first**: a value
repeated inside a single array would otherwise inflate its count and look as if it appeared in
more arrays than it did.

**"The values are only `0..1000`. Can you use that?"**
Yes — and it gives genuinely constant space:

```python
from typing import List


class Solution:
    def intersection(self, nums1: List[int], nums2: List[int]) -> List[int]:
        LIMIT = 1001                             # values are 0 .. 1000
        state = bytearray(LIMIT)                 # 0 = unseen, 1 = in nums1, 2 = reported

        for x in nums1:
            state[x] = 1

        result = []
        for x in nums2:
            if state[x] == 1:
                state[x] = 2                     # never report the same value twice
                result.append(x)

        return result
```

The three-state marker is what enforces distinctness: promoting `1` to `2` on the first hit means
later hits on the same value fail the `== 1` test. Time `O(n + m)`, space `O(1)` — 1001 bytes,
fixed, no matter how large the inputs get. It is faster than hashing in practice too (an array
index beats a hash probe). The catch is that it lives or dies on the value bound; the moment
values become arbitrary integers or strings, it is unimplementable and you are back to the set.

**"You will be asked about many different `nums2` against a fixed `nums1`."**
Build `set(nums1)` once, outside the query function, and reuse it. Each query then costs `O(m)`
with no rebuild — the same preprocessing-once idea as the prefix-sum family.

**"Return the intersection sorted."**
`sorted(common)` is `O(k log k)` with `k ≤ 1001`, so trivially cheap. With the bounded-table
variant you get sorted output for free: iterate `0..1000` and emit every value marked as reported,
in ascending order, with no sort at all.

---

# 21. Alternative Optimal Approach

**Sort both arrays, then merge with two pointers.**

```python
from typing import List


class Solution:
    def intersection(self, nums1: List[int], nums2: List[int]) -> List[int]:
        first = sorted(nums1)
        second = sorted(nums2)

        result = []
        i, j = 0, 0
        while i < len(first) and j < len(second):
            if first[i] < second[j]:
                i += 1
            elif first[i] > second[j]:
                j += 1
            else:
                # equal: record it once, then step past this value on both sides
                if not result or result[-1] != first[i]:
                    result.append(first[i])
                i += 1
                j += 1

        return result
```

The distinctness guard is `result[-1] != first[i]`: because both arrays are sorted, equal values
arrive consecutively, so checking only the **last** appended element is enough — no set, no `O(k)`
scan. That is the sorted-input version of the same deduplication idea.

- **Time: `O(n log n + m log m)`**, dominated entirely by the two sorts; the merge itself is
  `O(n + m)` because each iteration advances at least one pointer and neither ever moves backwards,
  so total pointer movement is bounded by `n + m`.
- **Space: `O(n + m)`** as written, because `sorted()` copies. Sorting the inputs **in place** with
  `nums1.sort()` drops that to `O(log n)` for CPython's sort bookkeeping — effectively `O(1)` — but
  it destroys the caller's arrays, so ask first.

**When this beats the hash set — honestly:**

- **The inputs are already sorted.** Then there are no sorts to pay for, the whole thing is
  `O(n + m)` time with `O(1)` extra space, and it is strictly better than hashing on memory with
  no time penalty. This is the case worth remembering.
- **Memory is tight** and mutating the inputs is permitted. `O(1)` extra beats `O(min(n, m))`, and
  the extra `log` factor in time is usually an acceptable price.
- **You need a worst-case guarantee.** Sorting is `O((n + m) log)` deterministically; hashing is
  `O(n + m)` only in expectation.
- **You want sorted output anyway** — you get it for free.

**When the hash set wins:** unsorted inputs of any real size, where `O(n + m)` genuinely beats
`O(n log n + m log m)`, and where an extra `min(n, m)` of memory is affordable. That is the common
case, which is why it is the primary answer.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hash set membership — set intersection
**Brute Force:** For each value in `nums1`, linear-scan `nums2`; dedupe with `x not in result`
**Brute Time:** O(n·m) plus an O(k) dedupe scan per hit (`10^6` at the limits — it does pass)
**Bottleneck:** The inner loop is a repeated linear search answering one unchanging yes/no
question, and the dedupe check is a second linear search nested inside it
**Key Insight:** "Does this value occur in the other array?" is a membership test — hash one array
and probe with the other; collect hits in a **set** so uniqueness is structural, not checked
**Optimal Algorithm:** Swap so the smaller array is hashed → `seen = set(nums1)` → for each `x` in
`nums2`, if `x in seen` add it to `common` → return `list(common)`
**Optimal Time:** O(n + m) expected
**Optimal Space:** O(min(n, m)), and never more than 1001 entries given the value range
**Invariant:** After `k` streamed elements, `common` holds exactly the distinct values common to
the hashed array and those first `k`; `seen` is fully built before the first probe and never changes
**Main Edge Case:** Duplicates on both sides (`[1,2,2,1] / [2,2] → [2]`) — this is LC 349, not
LC 350; and the result order is arbitrary, so test with sets
**Main Coding Trap:** After the swap, iterate the array you did **not** hash — hashing and
iterating the same array returns its whole distinct value set and passes every symmetric test

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`/
`.cpp` files, no notebooks. Searching by title, by LeetCode slug (`intersection-of-two-arrays`),
by problem number (349) and by normalised filename found nothing to audit.

If an implementation appears here later, the four things to check it against are: (a) does it
return **distinct** values, or has it silently solved LC 350; (b) does it hash one array and
iterate the *other*, rather than probing the array it just built the set from; (c) does the
collection step use a set (or a sorted-order `result[-1]` guard), rather than an `if x not in
result` list scan that invalidates an `O(n + m)` claim; and (d) do its tests compare results as
sets, since any output order is legal and an order-sensitive assertion will flag correct code as
broken.

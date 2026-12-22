# Set Mismatch

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/set-mismatch
**Topics:** Array, Hash Table, Math, Bit Manipulation, Sorting
**Main Pattern:** Counting / value-as-index (using the array itself as a perfect hash)
**CSV Position:** 128
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Someone started with the numbers `1, 2, ..., n` — each exactly once — and then one of the
entries got clobbered by a copy of another entry. We are handed the damaged array `nums` and
must report two things: the value that now appears **twice**, and the value that no longer
appears **at all**. Return them as `[duplicate, missing]`.

Details that actually drive the algorithm:

- **`n` is `len(nums)`.** The problem never gives you `n` separately. So the value universe
  is exactly `[1, n]` and it has the same size as the array. Values and indices are the same
  set of numbers, shifted by one. That single fact is the whole problem.
- **Exactly one duplicate and exactly one missing**, and they are different values. A value
  cannot be "duplicated to itself" — that would leave the array unchanged and there would be
  nothing to report.
- **The return order is fixed**: duplicate first, missing second. `[1,2,2,4]` returns
  `[2,3]`, not `[3,2]`. Easy marks to lose.
- **The array is not sorted.** `[3,2,3,4,6,5]` is a perfectly legal input.
- Constraints: `2 <= len(nums) <= 10^4` and `1 <= nums[i] <= 10^4`. The second bound is a
  loose global cap; the *structure* of the problem pins every value into `[1, n]`, which is
  much stronger and much more useful.

What makes this interesting is not the logic — a child could find the repeated number by
counting. What is being tested is whether you notice the value/index bijection, and whether
you can talk sensibly about the space/mutation trade-off it opens up.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and say explicitly that `n = len(nums)` and that the values live in `[1, n]`.
   Say it out loud — it is the observation the rest of the solution hangs off.
2. Confirm the guarantee: exactly one repeated, exactly one absent, and the two are distinct.
3. Confirm the output order.
4. Ask the one question that changes the code: **am I allowed to modify the input?**
5. Give the counting solution and its cost before reaching for anything clever.

Something you could actually say:

> "So the array should have been a permutation of 1 through n, where n is just the length.
> One value got overwritten with a copy of another, so exactly one value shows up twice and
> exactly one is gone, and I return the duplicate first and the missing one second.
> Take `[1,2,2,4]`: n is 4, so I should be seeing 1,2,3,4. I see two 2s and no 3, so the
> answer is `[2,3]`.
> The obvious version is: for every value from 1 to n, count how many times it appears —
> that's O(n²). But because the values are bounded by n, I can get all n counts in one pass
> with a size-(n+1) array instead. Before I write that — am I allowed to scribble on `nums`?
> If I am, there's a version that needs no extra array at all."

That last question is not a stalling tactic. It genuinely selects between two different
solutions, and asking it is most of the signal this problem carries.

---

# 3. Clarifying Questions

- Is `n` always `len(nums)`, or could the array be a partial view of a larger range?
- Are values guaranteed to lie inside `[1, n]`, or could a corrupted entry be out of range?
  (This matters a lot: the in-place trick indexes *by value*, so an out-of-range value
  crashes it with an `IndexError`.)
- Am I allowed to modify `nums`? Does the caller need it intact afterwards?
- Is exactly one duplicate and exactly one missing guaranteed, or should I handle a clean
  permutation (no error at all)?
- Which order does the output go in — duplicate first or missing first?
- Is the array sorted, or can I assume nothing about the order?

**Which constraints actually decide the algorithm:** `n <= 10^4` makes the O(n²) count-each-
value brute force roughly 10⁸ element comparisons in the worst case — far too slow in Python
and the wrong thing to hand in regardless. The decisive constraint is that **values are in
`[1, n]`**: it means a plain list of `n + 1` counters is enough, so this is *not* a
"hash map because the values could be 10⁹" problem — that reflex is wrong here. And because
values and indices coincide, `nums` itself can be used as the counter array if mutation is
allowed, which drops auxiliary space to O(1).

---

# 4. What Should I Notice?

### "originally contains all the numbers from 1 to n"

Values form a permutation of `1..n`, and `n` is the array length. So value `v` has a natural
home: index `v - 1`. Whenever a problem hands you values that are a permutation (or near-
permutation) of the index range, three tools immediately become available that are normally
unavailable:

- a **counting array** indexed by value (no hashing, no dictionary overhead),
- **in-place marking**, where you record "I have seen value `v`" by defacing slot `v - 1`,
- **algebraic identities**, because you know exactly what the correct sum, sum of squares,
  or XOR *should* have been.

Compare with *Two Sum*, where values reach 10⁹ and none of these work. The bound on the
values is doing real work here.

### "one number got duplicated ... which results in ... loss of another"

The damaged multiset differs from `{1, ..., n}` by exactly one insertion and one deletion.
That is a two-unknown problem: find `d` (added) and `m` (removed). Two unknowns is a
standing hint that an algebraic route needs **two independent equations** — which is exactly
why the classic math solution uses both the sum and the sum of squares, and why one equation
alone (`sum(nums) - n(n+1)/2 = d - m`) is not enough.

### `2 <= n <= 10^4`

Small. An O(n log n) sort would pass comfortably, and even O(n²) would "work" on the smaller
cases. So the constraints do not force cleverness — which means the interviewer is judging
your *reasoning*, not whether the code is fast enough. Give the linear answer anyway.

### Nothing in the statement says "in place" or "O(1) space"

So `O(n)` auxiliary space is allowed by default. Do not contort the first solution to avoid
it. But do notice that the value/index bijection makes O(1) reachable, and offer it — that
is the natural follow-up and you want to be the one who raises it.

### The output is a pair, in a specified order

`[duplicate, missing]`. Both the brute force and every optimal variant must be careful here,
and the sum-based version in particular is easy to get backwards because `d - m` can be
negative.

---

# 5. Brute-Force Approach

## Intuition

We know exactly which values *should* be present: `1` through `n`. So take each candidate
value in turn and count how many times it actually occurs. A count of `2` names the
duplicate; a count of `0` names the missing value. Everything else counts `1` and is
irrelevant.

No cleverness at all — it is the definition of the problem translated directly into loops.

## Algorithm

1. Let `n = len(nums)`. Initialise `duplicate = -1`, `missing = -1`.
2. For each `value` from `1` to `n`:
3. &nbsp;&nbsp;Walk the whole array and count occurrences of `value`.
4. &nbsp;&nbsp;If the count is `2`, record it as the duplicate.
5. &nbsp;&nbsp;If the count is `0`, record it as the missing value.
6. Return `[duplicate, missing]`.

## Python Code

```python
from typing import List


class Solution:
    def findErrorNums(self, nums: List[int]) -> List[int]:
        n = len(nums)
        duplicate = -1
        missing = -1

        for value in range(1, n + 1):
            occurrences = 0
            for x in nums:
                if x == value:
                    occurrences += 1
            if occurrences == 2:
                duplicate = value
            elif occurrences == 0:
                missing = value

        return [duplicate, missing]
```

## Time Complexity

The outer loop runs exactly `n` times, once per candidate value. For each candidate the inner
loop walks all `n` entries, doing one comparison each. That is `n × n = n²` comparisons, with
no early exit — even after both answers are found the loops keep going. So **O(n²)**. At
`n = 10^4` that is 10⁸ Python-level comparisons: on the order of tens of seconds.

## Space Complexity

**O(1)** auxiliary. Two integers and a loop counter. The two-element result list is output,
not working space. This is the one thing the brute force does well, and it is worth naming,
because the first "optimal" solution will *give this up* and we will then spend section 21
buying it back.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific: **each of the `n` scans reads every element of the array,
but each element can only ever answer one of those `n` questions.** When the scan for
`value = 3` reads `nums[7] == 9`, that read contributes nothing — it is not a 3. We are
re-reading all `n` elements `n` times in order to extract `n` facts that a single pass could
have extracted all at once, because each element belongs to exactly one count.

Put differently: we are computing a histogram, one bucket at a time, by rescanning the input
for every bucket.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The array traversal itself. There are `n` traversals and `n` elements, so `n²` reads, but the
information content of the input is only `n` numbers. Each element `x` increments exactly one
conceptual counter — the counter for value `x`. The brute force organises the loops the wrong
way round: it iterates *counters on the outside, elements on the inside*, so every element is
visited once per counter. Flip the loops — elements outside, counter lookup inside — and each
element is visited once, total.

That "flip the loop nesting so the input is read once" move is the same move behind
*Group Anagrams*, *Top K Frequent Elements* and every other counting problem. Recognise it as
a move, not as a trick specific to this problem.

## What information do I wish I had?

> "I wish that after touching each element exactly once I already knew, for every value
> `v` in `1..n`, how many times `v` appears."

That is a **frequency table**. Once I have it, the answer is a single scan over the table:
the index holding `2` is the duplicate, the index holding `0` is the missing value.

## What data structure or technique provides that?

A `dict`/`Counter` would work, but here it is overkill, and saying why is the point:

- the keys are **integers in a known, contiguous, small range** `[1, n]`,
- so a **plain Python list of length `n + 1`, indexed directly by value**, is a perfect hash
  with no collisions, no hashing cost, and better constants.

Use `counts[v]` where a weaker problem would need `counts.get(v, 0)`. The bounded value range
is what earns that.

Now push once more. The counting array is `n + 1` integers — the same size as the input.
Is a *separate* array really necessary?

> "I wish I could store the 'I have seen value `v`' flag inside the input itself."

And we can, because of the bijection: slot `v - 1` belongs to value `v` and nothing else.
The values are all positive, so the **sign bit of `nums[v - 1]` is unused storage** — free
space we already own. Flip it to mean "seen". If we ever try to flip a slot that is already
negative, the value that owns that slot is the duplicate; whichever slot stays positive at
the end names the missing value. That is O(1) auxiliary space, at the cost of temporarily
mutating the caller's array.

There is a third route that needs neither extra space nor mutation. We know what the sum
*should* have been (`n(n+1)/2`) and what the sum of squares *should* have been
(`n(n+1)(2n+1)/6`). Two knowns, two unknowns:

```
sum(nums) - n(n+1)/2                 =  d - m
sum(x² for x in nums) - n(n+1)(2n+1)/6 =  d² - m²  =  (d - m)(d + m)
```

Divide the second by the first to get `d + m`, and now `d` and `m` fall out. This is why
noticing "two unknowns" in section 4 mattered: one equation was never going to be enough.

## What complexity does that remove?

The counting version removes the outer loop entirely: `n` traversals become 1 traversal plus
one `n`-step sweep over the table. **O(n²) → O(n)**, paying **O(1) → O(n)** space.

The marking and algebra versions then remove the extra array as well, getting back to
**O(n) time with O(1) auxiliary space** — marking by borrowing the input's sign bits, algebra
by replacing storage with arithmetic. Note that neither can beat O(n) time, because you must
read every element (section 11).

---

# 7. Optimal Approach

## Core Idea

Build the histogram of `nums` in one pass using a list indexed by value, then read the two
anomalies straight out of it. Exactly one bucket in `1..n` holds `2` (the duplicate) and
exactly one holds `0` (the missing value); every other bucket holds `1`.

## Why This Works

The corruption is precisely "one value's count went from 1 to 2, another's went from 1 to
0". Nothing else changed, and total count is preserved (`n` entries in, `n` entries out). So
the histogram of the damaged array is completely determined: it is the all-ones histogram
with one bucket bumped to 2 and one dropped to 0. Reading those two buckets *is* reading the
answer — there is no inference step to get wrong.

Indexing by value is safe because the statement pins every entry into `[1, n]`, so
`counts[x]` is always in bounds for a list of length `n + 1`. (If an interviewer says values
might be out of range, this line is the one that breaks, and the fix is a `dict` — worth
saying out loud.)

## Invariant

**After the counting loop, for every `v` in `[1, n]`, `counts[v]` equals the exact number of
occurrences of `v` in `nums`.**

Two consequences follow immediately from the problem's guarantee, and they are what let the
second loop be so blunt:

- Exactly one index in `[1, n]` holds `2`, and exactly one holds `0`. There is no ambiguity
  to resolve and no tie to break, so `duplicate` and `missing` are each assigned exactly once.
- `counts[0]` is never touched, because no entry can be `0`. Allocating `n + 1` slots and
  ignoring slot `0` keeps the indexing `counts[v]` rather than `counts[v - 1]`, which is one
  fewer off-by-one to get wrong under pressure.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `n = len(nums)`.
2. Allocate `counts = [0] * (n + 1)`. Slot `0` is deliberately unused so that value `v` maps
   to index `v` with no arithmetic.
3. For each `x` in `nums`, do `counts[x] += 1`. One pass, no branches.
4. Initialise `duplicate = -1` and `missing = -1`.
5. For `value` from `1` to `n`:
   - if `counts[value] == 2`, set `duplicate = value`;
   - else if `counts[value] == 0`, set `missing = value`.
6. Return `[duplicate, missing]` — duplicate first.

Do not try to fuse steps 3 and 5 into one loop. You cannot know a value is *missing* until
the whole array has been read, so the second sweep is genuinely necessary. (You *could*
detect the duplicate during step 3, when a counter goes from 1 to 2, but keeping both
detections in the same place makes the code easier to narrate and reason about.)

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findErrorNums(self, nums: List[int]) -> List[int]:
        n = len(nums)
        # counts[v] = how many times the value v appears. Index 0 is unused.
        counts = [0] * (n + 1)
        for x in nums:
            counts[x] += 1

        duplicate = -1
        missing = -1
        for value in range(1, n + 1):
            if counts[value] == 2:
                duplicate = value
            elif counts[value] == 0:
                missing = value

        return [duplicate, missing]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Two sequential loops, never nested. The first runs `len(nums) = n` times and does
one list index and one increment per iteration — both O(1), because indexing a Python list
is a pointer offset, not a hash or a search. The second runs `n` times with two comparisons
per iteration. Total work is `2n` constant-cost steps, so O(n). No operation inside either
loop can grow with `n`, which is the thing to check before claiming linear.

## Space Complexity

**O(n)** auxiliary: the `counts` list has `n + 1` integer slots. For `n = 10^4` that is a
list of ten thousand small ints — trivial in practice, but it is honestly O(n) and should be
reported as such rather than waved away.

No recursion, so no stack cost. The two-element output list is not counted.

---

# 11. Why Is This Optimal?

**In time, yes, with a real argument.** Suppose an algorithm returns an answer without
reading some index `i`. Take any input where the algorithm is correct, then modify `nums[i]`:
concretely, if the duplicated value is `d` and it occupies indices `p` and `q`, an adversary
can move one copy to a different position, or change *which* value is duplicated, altering
the correct answer while leaving every index the algorithm read unchanged. The algorithm
must return the same thing, so it is now wrong. Hence every index must be read, giving an
**Ω(n) lower bound**, and this solution is O(n).

**In space, no — and I should say so rather than overclaim.** The O(n) counting array is a
convenience, not a necessity. Section 21 gives two solutions that are O(n) time with O(1)
auxiliary space: one borrows the sign bits of the input (mutating it), one uses sum and
sum-of-squares identities (not mutating it). Strictly speaking the algebraic version
dominates the counting version on both axes.

So the accurate claim is: **this is the standard interview-optimal solution** — time-optimal,
simplest to write correctly under pressure, does not touch the caller's data — and the
trade-off is `O(n)` auxiliary space that two other approaches can eliminate.

---

# 12. Correctness Reasoning

**The histogram is exact.** The counting loop increments `counts[x]` once for each element
`x`, and touches nothing else. Every `x` satisfies `1 <= x <= n`, so no increment is lost or
misplaced and no index is out of range. After the loop, `counts[v]` is the true frequency of
`v` for all `v` in `[1, n]`, and `sum(counts) == n`.

**The two anomalies are exactly the answer.** The undamaged array was a permutation, so
every value had frequency 1. The damage replaced one occurrence of `m` with an extra copy of
`d`, where `d != m`. So `counts[d] = 2`, `counts[m] = 0`, and `counts[v] = 1` for all other
`v`. The second loop reports precisely the indices holding 2 and 0.

**Both variables are always assigned.** Because exactly one bucket holds 2 and exactly one
holds 0, the `if` fires exactly once and the `elif` fires exactly once over the whole sweep.
The `-1` sentinels never survive on valid input; they exist so the function is total and so a
malformed input fails loudly as `-1` rather than silently as `0` or `None`.

**Order is right.** `duplicate` is written from the `== 2` branch and `missing` from the
`== 0` branch, and the return list is built in that order. This is checkable by eye, which is
exactly why the counting version is the safe one to write first — the sum-based version's
sign handling is not checkable by eye.

**It terminates.** Two bounded `for` loops, no back-jumps, no recursion.

**A note on `== 2` versus `>= 2`.** Under the stated guarantee they are interchangeable,
since no value can appear three times. I keep `== 2` because it documents the guarantee and
because if the guarantee were ever violated, `== 2` fails visibly (returns `-1`) instead of
quietly reporting one of several duplicates.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum size, missing is the largest value | `[1,1]` → `[1,2]` | Loop written as `range(1, n)` so value `n` is never checked | `range(1, n + 1)` includes `n`; `counts[2] == 0` is found |
| Minimum size, missing is the smallest value | `[2,2]` → `[2,1]` | Starting the sweep at `value = 2`, or indexing `counts[v-1]` inconsistently | Sweep starts at `1`; `counts[1] == 0` is found |
| Missing value is `1` in a longer array | `[3,2,3,4,6,5]` → `[3,1]` | Sizing `counts` as `[0] * n` and overflowing on value `n` | `counts` has `n + 1` slots, so `counts[6]` is in range |
| Duplicate and missing are adjacent values | `[1,3,3,4]` → `[3,2]` | Guessing the missing value from the duplicate's neighbours | Nothing is inferred; both come straight from the histogram |
| Sorted input, duplicate at the very end | `[2,3,4,5,5]` → `[5,1]` | A scan that only compares neighbours and stops at the first anomaly | The histogram is order-independent |
| Reverse-sorted input | `[5,5,4,3,2]` → `[5,1]` | Assuming ascending order when detecting adjacent equal pairs | Order never enters the logic |
| Output order | `[1,2,2,4]` → `[2,3]` not `[3,2]` | Returning `[missing, duplicate]` | The return list is built duplicate-first from separate branches |
| Maximum constraint | `n = 10^4`, values shuffled | O(n²) timing out; recursion limits | Two flat loops of `n` steps each, no recursion |

---

# 14. Dry Run the Optimal Solution

`nums = [3, 2, 3, 4, 6, 5]`, so `n = 6` and the values should have been `1..6`.

**Counting pass** (`counts` has 7 slots, index 0 unused):

| step | `x` | action | `counts[1..6]` after |
| ---- | --: | ------ | -------------------- |
| 1 | 3 | `counts[3] += 1` | `0 0 1 0 0 0` |
| 2 | 2 | `counts[2] += 1` | `0 1 1 0 0 0` |
| 3 | 3 | `counts[3] += 1` | `0 1 2 0 0 0` |
| 4 | 4 | `counts[4] += 1` | `0 1 2 1 0 0` |
| 5 | 6 | `counts[6] += 1` | `0 1 2 1 0 1` |
| 6 | 5 | `counts[5] += 1` | `0 1 2 1 1 1` |

**Reporting pass:**

| `value` | `counts[value]` | branch | `duplicate` | `missing` |
| ------: | --------------: | ------ | ----------: | --------: |
| 1 | 0 | `== 0` | −1 | **1** |
| 2 | 1 | neither | −1 | 1 |
| 3 | 2 | `== 2` | **3** | 1 |
| 4 | 1 | neither | 3 | 1 |
| 5 | 1 | neither | 3 | 1 |
| 6 | 1 | neither | 3 | 1 |

Return `[3, 1]`. Note that the missing value was discovered *before* the duplicate — the
sweep order is by value, not by importance, which is exactly why both variables are tracked
independently instead of being returned from inside the loop.

---

# 15. How I Would Explain This While Coding

> "The key fact is that `n` is just the array length and the values are a permutation of
> `1..n` with one swap-out, so values and indices are the same universe. That means I can
> count with a plain list instead of a dictionary — `counts = [0] * (n + 1)`, and I leave
> slot zero unused so that value `v` lives at index `v` and I don't have to remember a
> minus-one anywhere.
>
> First loop, one pass: `counts[x] += 1`. Now I have the whole histogram. Because the array
> was a permutation before the damage, every bucket should be 1; the damage made exactly one
> bucket 2 and exactly one bucket 0. So the second loop just walks `1` to `n` and reads those
> two off. I keep them in separate variables and return duplicate first — that's the order the
> problem asks for.
>
> That's O(n) time and O(n) space. Time can't be beaten, because if I skipped any index an
> adversary could change it and flip the answer. The space *can* be beaten though — if you're
> happy for me to modify the input, I can use the sign bit of `nums[v-1]` as the 'seen v'
> flag and do it in O(1) extra space; or if I can't touch the input, I can compare the actual
> sum and sum of squares against the formulas for `1..n` and solve two equations for the two
> unknowns. Want me to write either of those?"

---

# 16. How I Should Code It in an Interview

1. Compute `n = len(nums)` first and say "n is the length — that's what makes the value range
   `1..n`". One sentence, and the whole solution is motivated.
2. Allocate `counts = [0] * (n + 1)`, **not** `[0] * n`. Say why: value `n` must be
   representable. This is the number-one bug in this problem.
3. Count in a bare `for x in nums:` loop — no `enumerate`, because positions are irrelevant
   in this pass.
4. Sweep `for value in range(1, n + 1)`, not `range(n)`. Two off-by-ones live in this line:
   starting at 1 (skip the unused slot) and ending at `n` inclusive.
5. Use `if ... elif ...`, not two independent `if`s — a bucket cannot be both 2 and 0, and
   `elif` makes that explicit.
6. Build the result as `[duplicate, missing]` and re-read the problem statement once to
   confirm that order before you say "done".

Order-of-operations traps specific to this problem:

> **Do not fuse the two loops.** "Missing" is a property of the *entire* array — you cannot
> conclude that value `v` is absent until every element has been read. If you try to report
> inside the counting loop, you will either report too early or need a second pass anyway.

> **Do not use `nums.count(value)` inside a loop over values.** It reads like the optimal
> solution but `list.count` is O(n), so you have silently rewritten the O(n²) brute force
> while claiming O(n). If you say "linear", every operation inside the loop must actually be
> O(1).

> **If you go for the in-place version, take `abs()` before using a value as an index.**
> Once you start negating slots, `x` may already be negative when you read it, and
> `nums[x - 1]` with a negative `x` silently indexes from the end of the list — no crash,
> just a wrong answer. `index = abs(x) - 1` is the fix, and it is the single line that
> version lives or dies on.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 2, 4]
Expected: [2, 3]
The official happy path. Catches a reversed return order ([3, 2]) and confirms the
missing value is derived from the value range, not from the array contents.
```

```text
nums = [1, 1]
Expected: [1, 2]
Minimum length, and the missing value is n itself. Catches `[0] * n` sizing and
`range(1, n)` in the reporting sweep - both of which never look at value n.
```

```text
nums = [2, 2]
Expected: [2, 1]
Minimum length with the missing value at the bottom of the range. Catches a sweep that
starts at value 2, or a solution that assumes 1 is always present.
```

```text
nums = [3, 2, 3, 4, 6, 5]
Expected: [3, 1]
Unsorted, with the missing value found before the duplicate during the sweep. Catches
returning early from inside the reporting loop, and catches any neighbour-comparison
approach that assumes sorted input.
```

```text
nums = [2, 3, 4, 5, 5]
Expected: [5, 1]
Sorted, duplicate sits at the last index and equals n. Catches an off-by-one at the top
of the counts array (IndexError) and off-by-one at the end of the sweep.
```

```text
nums = shuffled 1..10000 with value 10000 replaced by a second 7
Expected: [7, 10000]
Maximum constraint. Catches an accidental O(n^2) (list.count / nums.index) that passes
every small test above but takes tens of seconds here.
```

---

# 18. Common Interview Mistakes

- **Allocating `counts = [0] * n`.** Value `n` then has no slot and you get an `IndexError`
  on inputs like `[1,1]` (where the duplicated value 1 is fine but nothing catches value 2).
  Always `n + 1` when you index a list *by value* over `1..n`.
- **Sweeping `range(n)` instead of `range(1, n + 1)`** and reporting `missing = i` instead of
  `i + 1` inconsistently. Pick one convention — unused slot 0, index by value — and stick to
  it throughout.
- **Returning the pair backwards.** `[missing, duplicate]` is the single most common wrong
  answer on this problem, and it is not an algorithm error at all.
- **Reaching for a `Counter`/`dict` reflexively** and never noticing that the values are
  bounded by `n`. It still passes, but you have missed the observation the problem exists to
  test, and you have given up the route to the O(1)-space follow-up.
- **Calling `nums.count(v)` or `v in nums` inside a loop over `v`** and then claiming O(n).
  That is O(n²) wearing a disguise.
- **Trying to derive the missing value from the duplicate**, e.g. assuming they are adjacent
  or that the missing value is `duplicate ± 1`. `[1,3,3,4]` gives `[3,2]` and `[2,3,4,5,5]`
  gives `[5,1]` — there is no relationship between them.
- **In the in-place version, forgetting `abs()`** when converting a value to an index, or
  forgetting to restore the array afterwards when the caller still needs it.
- **In the algebraic version, mishandling the sign of `d - m`.** It is negative whenever the
  missing value is larger than the duplicate (e.g. `[1,1]` gives `d - m = -1`). Any solution
  that assumes a positive difference breaks on half of all inputs.
- **Sorting because "it makes the duplicate adjacent"** without mentioning the O(n log n)
  cost or the fact that it destroys the caller's ordering. It works, but it is strictly worse
  than counting and you should say so if you offer it.

---

# 19. Pattern Recognition

## Main Pattern

**Counting with value-as-index** — using a plain array (or the input array itself) as a
perfect hash because the values are a permutation of, or bounded by, the index range.

## What clues should make me think of it?

- The statement says the values are **`1..n`**, or "a permutation of", or bounds `nums[i]` by
  `n` or by a small constant. Anything that ties the *value* range to the *index* range.
- The question is about **presence, absence, or multiplicity** of values — duplicates,
  missing numbers, first missing positive, "which numbers appear twice" — rather than about
  order or arithmetic on positions.
- There is an explicit or implied **O(1) extra space** requirement. If values are bounded by
  `n`, the input array is the only scratch space you need, and the sign bit (or adding `n+1`
  to entries, or swapping elements into place) is your storage.

## When should I NOT use this pattern?

- When values are **unbounded or sparse** (`-10^9 <= nums[i] <= 10^9`). A counting array of
  that size is impossible; use a hash map, and accept the O(n) space.
- When values can be **outside `[1, n]`**, even occasionally. Index-by-value crashes or
  corrupts memory. *First Missing Positive* deals with exactly this by explicitly ignoring
  out-of-range entries before marking.
- When you must **not modify the input** and space is tight. Then look for an algebraic or
  bit-based identity instead of marking.
- When the answer depends on **order or adjacency** rather than multiplicity — a histogram
  throws positional information away, which is a feature here and a bug elsewhere.

## Related pattern

The closest relatives all live on the same "values are `1..n`" observation:

- **Missing Number (268)** — one unknown, so a single equation is enough: `sum(1..n) -
  sum(nums)`, or a single XOR fold.
- **Find All Numbers Disappeared in an Array (448)** and **Find All Duplicates in an Array
  (442)** — the same sign-flipping marking trick, generalised to reporting every anomaly
  instead of exactly one of each.
- **First Missing Positive (41)** — the hard version, where values are arbitrary integers and
  you must filter out-of-range entries before you can index by value.
- **Find the Duplicate Number (287)** — the same setup but with the *stronger* constraints of
  read-only input and O(1) space, which rules out marking entirely and forces Floyd's
  cycle-finding on the functional graph `i -> nums[i]`. Worth knowing as the answer to
  "what if I said you may not modify the array?"

---

# 20. Interview Follow-Ups

**"Can you do it in O(1) extra space?"**
Two different answers, and offering both is strong. (a) Sign marking: for each `x`, look at
slot `abs(x) - 1`; if it is already negative, `abs(x)` is the duplicate, otherwise negate it.
Then the one slot still positive names the missing value. (b) The sum / sum-of-squares
algebra. Both are in section 21 with code.

**"What if I also forbid you from modifying the input?"**
Marking is out; the algebra still works, and so does a XOR-based route: XOR every element of
`nums` together with every value in `1..n`. Correct values cancel (they appear once on each
side), the duplicate appears three times in total so it survives once, and the missing value
appears once, so the fold equals `d XOR m`. That is non-zero because `d != m`; take any set
bit of it, partition both `nums` and `1..n` by that bit, and each half folds to one of the
two values. A final scan decides which of the two actually occurs in `nums` — that one is the
duplicate. O(n) time, O(1) space, no mutation, no arithmetic overflow.

**"What if two values were duplicated and two were missing?"**
The counting solution needs a one-word change (collect into lists instead of scalars) and is
still O(n). The marking trick still works. The algebra collapses: you would need four
independent power sums and the resulting system is a nightmare, and the XOR partition breaks
because a single bit no longer separates four values. This is the strongest practical
argument for the counting version being the right *default* — it is the one that generalises.

**"What if `nums` arrives as a stream you can only read once?"**
Counting still works — it is already a single pass followed by a sweep over the counters,
which are not part of the stream. Sorting is impossible, and marking is impossible because
there is no array to mark.

**"What if `n` were 10^9 and you couldn't allocate `n` counters?"**
The algebraic and XOR versions use O(1) space and a single streaming pass, so they are the
only survivors. Mention that in a fixed-width language the sum of squares reaches
`n³/3 ≈ 3×10^26` and overflows 64 bits, so you would need big integers or a modular
formulation — in Python this is a non-issue, which is worth stating explicitly rather than
letting it look like you never considered it.

**"Why is `counts` a list rather than a `Counter`?"**
Because the keys are contiguous small integers. A list index is a pointer offset; a dict
lookup hashes and probes. Same asymptotics, meaningfully better constants, and no
`KeyError`/`get(v, 0)` handling. If the value range were unknown or sparse, the answer flips.

---

# 21. Alternative Optimal Approach

Two genuinely useful ones, both **O(n) time with O(1) auxiliary space**.

## (a) In-place sign marking — O(1) space, mutates the input

Because value `v` owns index `v - 1` and every value is positive, the sign bit of each slot
is free storage. Walk the array; for each value, negate its home slot. A slot that is already
negative means its owner has been seen twice.

```python
from typing import List


class Solution:
    def findErrorNums(self, nums: List[int]) -> List[int]:
        duplicate = -1
        for x in nums:
            index = abs(x) - 1
            if nums[index] < 0:
                # Slot already flipped, so abs(x) is the value seen twice.
                duplicate = abs(x)
            else:
                nums[index] = -nums[index]

        missing = -1
        for i in range(len(nums)):
            if nums[i] > 0:
                missing = i + 1
            nums[i] = abs(nums[i])  # restore the input we borrowed

        return [duplicate, missing]
```

- **Time:** O(n) — two passes, O(1) work each step.
- **Space:** O(1) auxiliary. The storage is stolen from the input's unused sign bits.
- **Cost:** it mutates `nums`. The second loop restores it, so the caller sees the original
  array on return, but the array *is* modified during execution — which matters if the caller
  is concurrent, if the array is shared, or if it is conceptually immutable. Say this out
  loud rather than pretending the trick is free.
- **The one line to get right:** `index = abs(x) - 1`. Without `abs`, a value you already
  negated is used as a negative index, which in Python wraps around to the end of the list
  and produces a wrong answer with no exception.

## (b) Sum and sum of squares — O(1) space, no mutation

Let `d` be the duplicate and `m` the missing value. Comparing the damaged array against the
formulas for `1..n`:

```
S = sum(nums) - n(n+1)/2                    = d - m
Q = sum(x*x) - n(n+1)(2n+1)/6               = d² - m² = (d - m)(d + m)
```

`S != 0` because `d != m`, so `Q / S = d + m`. With the sum and the difference of two numbers
you recover both: `d = (S + Q/S) / 2`, `m = (Q/S) - d`.

```python
from typing import List


class Solution:
    def findErrorNums(self, nums: List[int]) -> List[int]:
        n = len(nums)
        expected_sum = n * (n + 1) // 2
        expected_square_sum = n * (n + 1) * (2 * n + 1) // 6

        actual_sum = sum(nums)
        actual_square_sum = sum(x * x for x in nums)

        diff = actual_sum - expected_sum                       # d - m
        square_diff = actual_square_sum - expected_square_sum  # d^2 - m^2

        total = square_diff // diff                            # d + m
        duplicate = (diff + total) // 2
        missing = total - duplicate
        return [duplicate, missing]
```

- **Time:** O(n) — two folds over the array (or one, if you accumulate both sums together).
- **Space:** O(1). Strictly better than the counting solution on space, with no mutation.
- **Why it is still not my default answer:** the division `square_diff // diff` is only
  exact because `square_diff` is an exact multiple of `diff`; `diff` is frequently negative
  (any input where the missing value exceeds the duplicate, e.g. `[1,1]` where
  `diff = -1`), and Python's floor division happens to be safe here only *because* the
  division is exact. In C++/Java you must also worry about `sum(x²)` reaching about `n³/3`,
  which overflows 32-bit immediately and 64-bit for large `n`. It is elegant, it is easy to
  get subtly wrong, and it does not generalise past one duplicate and one missing.

## (c) Sort and scan — dominated, but worth naming

Sorting makes the duplicate adjacent and the missing value visible as a gap: O(n log n) time,
and it destroys the input's order. Mention it as the "obvious middle option" and then discard
it — it is slower than counting and mutates like marking, so it loses on both axes.

**Which to give:** lead with counting (section 9). Offer (a) when asked for O(1) space and
mutation is allowed, (b) when it is not. The fact that you know *both* and can name the
trade-off between them is the point.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Counting with value-as-index; values are a permutation of `1..n`, so value `v` owns index `v-1`
**Brute Force:** For each value `1..n`, scan the whole array and count occurrences
**Brute Time:** O(n²) — `n` scans of `n` elements, no early exit
**Bottleneck:** The loops are nested the wrong way round: counters outside, elements inside, so every element is re-read once per counter
**Key Insight:** `n = len(nums)` and values live in `[1, n]`, so one pass into a size-`n+1` list gives all `n` frequencies at once; exactly one bucket is 2 and one is 0
**Optimal Algorithm:** Count into `[0] * (n + 1)`, then sweep `1..n`: bucket `== 2` is the duplicate, bucket `== 0` is the missing value
**Optimal Time:** O(n)
**Optimal Space:** O(n) — reducible to O(1) by sign-marking the input, or by sum + sum-of-squares algebra
**Invariant:** After the counting pass, `counts[v]` is the exact frequency of `v` for every `v` in `[1, n]`
**Main Edge Case:** `[1,1]` and `[2,2]` — the missing value sits at the very top or very bottom of the range, so `[0] * n` and `range(1, n)` both break
**Main Coding Trap:** Size the counter list `n + 1`, sweep `range(1, n + 1)`, and return `[duplicate, missing]` in that order

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`/`.java`
/`.cpp` files, no notebooks. A search by problem title, by LeetCode slug (`set-mismatch`), by
problem number (645) and by normalised filename returned nothing.

If an implementation turns up later, the four things to check it against are: (a) is the
counter list sized `n + 1` rather than `n`, (b) does the reporting sweep cover `1` through `n`
inclusive, (c) is the return order `[duplicate, missing]`, and (d) if it uses the in-place
marking trick, does it take `abs()` before converting a value into an index and does it
document that the input is mutated.

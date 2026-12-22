# Kids With the Greatest Number of Candies

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/kids-with-the-greatest-number-of-candies
**Topics:** Array
**Main Pattern:** Hoist a loop-invariant aggregate — compute `max` once, then one comparison per element
**CSV Position:** 118
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

`n` kids each hold some candies. You hold `extraCandies` more. For each kid separately, answer
one yes/no question: *if I gave this kid **all** of my extra candies, would they then have the
greatest number of candies in the class?* Return those answers as a boolean list, in the same
order as the input.

The wording carries three decisions and nothing else:

- **"Note that multiple kids can have the greatest number of candies."** Ties count. So the test
  is `>=`, not `>`. This sentence exists purely to tell you that, and skipping it fails the very
  first example.
- **"after giving the ith kid all the extraCandies"** — each row is an **independent
  hypothetical**. The extras are not a budget being spread across kids and they are not
  cumulative: when you evaluate kid 3, kids 0–2 hold their original counts. Nothing in the array
  is actually modified.
- The comparison is against **all** the kids, including the kid being tested. That turns out to
  be harmless (section 12 proves it), but it is what the statement says.

Constraints: `2 <= n <= 100`, `1 <= candies[i] <= 100`, `1 <= extraCandies <= 50`.

Everything is small and strictly positive, so the usual edge-case families — empty input, zeros,
negatives, overflow — are all ruled out by the constraints. Be honest about that in an interview
rather than reciting edge cases that cannot occur.

This problem is genuinely trivial, and it is worth saying why it is still worth ten minutes: the
only thinking in it is noticing that the thing every kid is compared against is the *same value
every time*, so it belongs outside the loop. That is the smallest possible instance of a habit
that matters enormously in harder problems.

---

# 2. What Should I Say First in an Interview?

Restate it, confirm the tie rule, confirm the independence of the rows, then give both solutions
quickly. Do not stretch an easy problem out — an interviewer reads slowness here as uncertainty.

Something you could actually say:

> "For each kid I'm asking a separate what-if: give *this* kid all the extras, leave everyone
> else alone, and check whether they'd then be at the top. Ties count as being at the top, so
> it's greater-than-or-equal. The literal reading is a double loop — for each kid, check nobody
> beats them — but the inner loop is really just computing the class maximum, and that maximum
> is the same for all `n` kids because the array never changes. So I'll take the maximum once and
> then it's one comparison per kid: linear time, and the return value is just a list of booleans
> in input order."

---

# 3. Clarifying Questions

- Do ties count as "the greatest"? *(Yes, the note says so — but ask, because the answer is the
  whole problem.)*
- Does each kid get **all** the extra candies, or do I split them between kids?
- Are the rows independent — does kid 0 keep their extras while I evaluate kid 1? *(No, each
  row is a fresh hypothetical.)*
- Should the maximum I compare against include the kid I'm testing, or only the others?
- Do you want a list of booleans matching the input order and length?

**Which constraints decide the algorithm:** honestly, none of them do. With `n <= 100` even the
`O(n²)` double loop is 10⁴ comparisons and passes instantly, so there is no complexity pressure
to point at. What decides the code is a structural fact, not a constraint: the comparison target
does not depend on the kid, so it is computed once. The constraints do settle what *not* to
worry about — `candies[i] >= 1` and `extraCandies >= 1` mean no zeros, no negatives, and no empty
array, and `n >= 2` means there is always at least one other kid to compare against.

---

# 4. What Should I Notice?

### "the greatest number of candies among all the kids"

The thing each kid is measured against is a property of the **whole array**, not of the kid. It
is therefore identical for every row of the answer. Anything that does not depend on the loop
variable belongs outside the loop — that single observation is the entire optimisation, and
recognising it is the reason this problem is asked.

### "Note that multiple kids can have the greatest number of candies"

A sentence added to the statement to force `>=`. On example 1, `candies = [2,3,5,1,3]` with
`extraCandies = 3`, kid 0 reaches exactly `5`, which ties the leader — and the expected output
says `true`. A `>` comparison returns `false` there and fails the first sample.

### "after giving the ith kid all the extraCandies"

Each answer is computed against the *original* array. Nobody ever loses candies, and the extras
are not consumed. That also means the array is never mutated, which is what makes the maximum a
genuine constant for the whole run — a version that actually adds the extras into the array as
it goes gets later rows wrong, because the earlier kids keep their bonuses.

### The return type is a boolean array

`candies[i] + extraCandies >= most` already evaluates to a Python `bool`. There is nothing to
convert, and wrapping it in `int()` changes the declared return type for no reason.

### All values are positive and the input is tiny

So the interesting tests are not the usual ones. There is no empty array, no zero, no negative
and no overflow to probe. What *is* worth testing: an exact tie at the bar, a maximum that
appears more than once, and a maximum sitting at the very end of the array.

---

# 5. Brute-Force Approach

## Intuition

Translate the definition word for word. For each kid, form their boosted count, then scan the
whole class and check that nobody has strictly more. If someone does, that kid is not among the
greatest.

## Algorithm

1. For each index `i` from `0` to `n - 1`:
   1. `boosted = candies[i] + extraCandies`.
   2. Assume `is_greatest = True`.
   3. Scan every index `j`: if `candies[j] > boosted`, set `is_greatest = False` and stop.
   4. Append `is_greatest` to the result.
2. Return the result list.

Note the inner loop must scan **all** kids, not just the ones after `i`. Comparing forward only
misses earlier competitors — on `[100, 1]` with one extra candy it wrongly reports `[True, True]`
because kid 1 is compared against nobody.

## Python Code

```python
from typing import List


class Solution:
    def kidsWithCandies(self, candies: List[int], extraCandies: int) -> List[bool]:
        n = len(candies)
        result = []
        for i in range(n):
            boosted = candies[i] + extraCandies
            is_greatest = True
            for j in range(n):
                if candies[j] > boosted:  # someone strictly beats this kid
                    is_greatest = False
                    break
            result.append(is_greatest)
        return result
```

## Time Complexity

The outer loop runs `n` times. The inner loop runs up to `n` times per outer step — it breaks
early when a competitor is found, but in the worst case (every kid qualifies, so no `break` ever
fires) it runs all `n` iterations. That gives `n × n = n²` comparisons: **O(n²)**. At the
constraint limit, `100 × 100 = 10^4` comparisons.

## Space Complexity

**O(1)** auxiliary — two loop variables and a flag. The returned list of `n` booleans is output,
not working space.

## Why This Approach Is Too Slow / Not Ideal

It is **not** too slow. Ten thousand comparisons is microseconds, and claiming a TLE here would
be wrong in front of anyone who read the constraints.

The problem with it is that it re-derives the same fact `n` times. Look at what the inner loop
actually computes: "does any element exceed `boosted`?" — which is exactly "is `boosted` less
than the array maximum?". The array is never modified, so the maximum is one fixed number, and
the code recomputes it from scratch for every kid. **The wasted work is `n − 1` redundant scans
of an unchanging array to establish a single constant.**

At `n = 100` that costs nothing. The reason to fix it anyway is that this is precisely the habit
that separates an O(n) solution from an O(n²) one in problems where `n` is 10⁵ — and an easy
problem is where the interviewer checks whether the habit is there.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The inner loop, in full, `n` times, over an array that does not change between iterations. Every
one of those scans reaches the same conclusion about the same numbers.

More precisely: `for all j: candies[j] <= boosted` is equivalent to `max(candies) <= boosted`,
because the maximum is itself one of the `candies[j]` and it dominates every other. So the inner
loop is a **linear-scan implementation of `max`**, re-executed once per kid, with the only
difference between runs being the threshold it is compared against.

## What information do I wish I had?

> "I wish I knew the largest candy count in the class *before* I start writing answers."

That is the whole wish. It is not a wish for a clever structure — it is a wish for one number,
available up front.

## What data structure or technique provides that?

No data structure. A single pass: `most = max(candies)`, computed **before** the loop.

This is loop-invariant hoisting in its purest form. The test for it is mechanical: does the
expression mention the loop variable? `max(candies)` does not mention `i`, so it cannot change
across iterations, so it can be evaluated once. The reduction from "nobody beats me" to
"I reach the maximum" is what exposes the invariant in the first place — before that rewrite, the
inner loop *looks* like it depends on `i` because the threshold does.

There is a real trap in the hoisting, and it is worth naming now: writing the answer as a
comprehension does **not** hoist anything by itself.

```python
[c + extraCandies >= max(candies) for c in candies]   # still O(n^2)
```

That line is correct and looks like a one-liner improvement, but `max(candies)` is re-evaluated
once per element — the array is walked `n + 1` times in total (once for the comprehension, `n`
times for the repeated `max`), versus twice when the maximum is bound to a name first. A tidy
one-liner is not the same thing as removing the work.

## What complexity does that remove?

The inner loop disappears entirely: `n` scans of length `n` become one scan of length `n` plus
`n` constant-time comparisons. **O(n²) → O(n)**, with auxiliary space unchanged at O(1).

In wall-clock terms at `n = 100` this changes nothing measurable, and it is better to say so than
to oversell it. What it changes is the shape of the code: the answer for each kid is now a single
comparison against a precomputed bar, which is also the version that generalises to `n = 10^6`
without any further thought.

---

# 7. Optimal Approach

## Core Idea

Compute the class maximum once. Then each kid's answer is a single comparison: does their count
plus all the extras reach that bar?

## Why This Works

"Kid `i` has the greatest number of candies" means no kid has strictly more. Since the largest
count in the class is `most = max(candies)`, and every count is `<= most`, the condition
"`candies[i] + extraCandies >= candies[j]` for every `j`" holds if and only if it holds for the
single hardest case `j` = the kid holding `most`. So the whole inner loop collapses into
`candies[i] + extraCandies >= most`.

Ties are handled by `>=`: reaching the bar exactly is enough, which is what "multiple kids can
have the greatest number of candies" means.

## Invariant

`most` holds the largest value in `candies` and stays constant for the entire loop, because no
kid's count is ever modified — the extra candies are hypothetical and are added only inside the
comparison. That is what makes it legal to compute `most` before the loop rather than maintaining
it during the loop.

---

# 8. Step-by-Step Optimal Algorithm

1. Compute `most = max(candies)` in one pass over the array. Bind it to a name — this is the
   step being tested.
2. Build the result by walking the array once more: for each `candy`, the answer is
   `candy + extraCandies >= most`.
3. Return that list. It has the same length and order as the input, and its elements are
   booleans.

Two passes, and both are necessary: the first kid's answer depends on the last kid's count, so no
answer can be finalised before the whole array has been read.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def kidsWithCandies(self, candies: List[int], extraCandies: int) -> List[bool]:
        most = max(candies)  # the bar every kid is measured against, computed once
        return [candy + extraCandies >= most for candy in candies]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** `max(candies)` performs `n - 1` comparisons in one pass. The comprehension performs `n`
additions and `n` comparisons in a second pass. Total work is about `3n` elementary operations
with no nesting, so the running time grows linearly in `n`.

Two passes is the minimum here, not an artefact of the code: the answer for kid 0 depends on the
maximum, which cannot be known until the last element has been read. Any single-pass version
would have to buffer the array and answer at the end — which is two passes wearing a disguise. A
one-pass version that maintains a *running* maximum and emits answers as it goes is simply wrong:
on `[1, 1, 9]` with one extra candy it reports `[True, True, True]` instead of
`[False, False, True]`, because the first two kids are judged before the 9 has been seen.

## Space Complexity

**O(1)** auxiliary — a single integer, `most`. The output list of `n` booleans is required by the
problem, so it is not counted as working space; if it were, the total would be O(n) and no
algorithm could do better, because the answer itself has `n` entries.

---

# 11. Why Is This Optimal?

**Yes, with a straightforward lower-bound argument on both sides.**

*Reading:* an algorithm that skips `candies[k]` can be defeated by an adversary who sets that
entry to 1 in one instance and 100 in another. Those two arrays can have different answers for
the other kids (the maximum changes), yet the algorithm behaves identically on both, so it is
wrong on one. Every element must be read: Ω(n).

*Writing:* the output has exactly `n` booleans, so Ω(n) again.

The algorithm is O(n) on both counts, so it is optimal up to constant factors, and its constant
is essentially 2 passes with no allocation beyond the required output.

---

# 12. Correctness Reasoning

**The reduction is exact.** For any `i`, `candies[i] + extraCandies >= candies[j]` for all `j` if
and only if `candies[i] + extraCandies >= max_j candies[j]`. The forward direction takes `j` to
be an index achieving the maximum; the reverse direction follows because every `candies[j]` is at
most the maximum. So the single comparison is equivalent to the full scan, not merely a heuristic
for it.

**Including the kid in their own maximum is harmless.** The definition compares kid `i` against
all kids, `i` included, and the code compares against a maximum that contains `candies[i]`. That
never causes a false negative, because `extraCandies >= 1 > 0` gives
`candies[i] + extraCandies > candies[i]`, so kid `i` always clears their own bar. Comparing
instead against the maximum over the *other* kids produces identical answers — verified
exhaustively for every array of length 2–4 over values 1–5 with every `extraCandies` in 1–3, and
on 600 random full-size inputs. This equivalence is a consequence of `extraCandies` being
non-negative; it would break if candies could be taken away (see section 20).

**Ties are answered correctly.** `>=` accepts a kid who exactly reaches the maximum, which the
statement explicitly calls "the greatest number of candies".

**Order and length are preserved.** The comprehension iterates in input order and yields one
element per kid, so `result[i]` corresponds to `candies[i]`.

**The input is not mutated.** The extras are added inside the comparison only, so the maximum
computed at the start remains valid for every subsequent row.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| A kid lands exactly on the bar | `[2,3,5,1,3]`, `3` → `[T,T,T,F,T]` | Using `>` instead of `>=`, which reports kid 0 as `false` | `>=` accepts an exact tie, which is what "multiple kids can have the greatest" means |
| Minimum input, `n = 2` | `[100,1]`, `1` → `[T,F]` | An inner loop over `range(i+1, n)` only, so the last kid is compared against nobody and always passes | The maximum covers the whole array regardless of position |
| The maximum sits at the last index | `[1,1,9]`, `1` → `[F,F,T]` | Maintaining a running maximum in one pass, judging early kids against a prefix | `max` is computed over the whole array before any answer is produced |
| The maximum appears more than once | `[12,1,12]`, `10` → `[T,F,T]` | Assuming a unique winner, e.g. via `candies.index(max(candies))` | Every kid is compared against the value, not against a position |
| Everyone already tied at the top | `[7,7,7,7]`, `1` → all `true` | Believing at least one kid must be `false` | Nobody is strictly greater than anybody, so all four clear the bar |
| The extras lift the whole class | `[100,51,60]`, `50` → all `true` | Boundary slips when `candies[i] + extra` equals the maximum exactly (`51 + 50 = 101 >= 100`) | The single `>=` comparison has no boundary special case |
| One kid falls exactly one candy short | `[49,100]`, `50` → `[F,T]` vs `[50,100]`, `50` → `[T,T]` | Off-by-one in the comparison direction | `49 + 50 = 99 < 100` and `50 + 50 = 100 >= 100` come out of the same expression |
| Handing out extras for real | mutating `candies[i] += extraCandies` inside the loop | The bonuses accumulate, so later kids are judged against inflated rivals — `[2,3,5,1,3]`, `3` yields `[T,T,T,F,F]` | The extras only ever appear inside the comparison; the array is untouched |

---

# 14. Dry Run the Optimal Solution

`candies = [2, 3, 5, 1, 3]`, `extraCandies = 3`. First pass: `most = max(candies) = 5`.

| i | `candies[i]` | boosted = `candies[i] + 3` | boosted >= 5? | result[i] |
| - | -----------: | -------------------------: | ------------- | --------- |
| 0 | 2 | 5 | 5 >= 5 → **yes, exactly on the bar** | `True` |
| 1 | 3 | 6 | yes | `True` |
| 2 | 5 | 8 | yes (the leader clears their own bar) | `True` |
| 3 | 1 | 4 | no | `False` |
| 4 | 3 | 6 | yes | `True` |

Output `[True, True, True, False, True]`, matching the official example. Row 0 is the row that
matters: it is the tie, and it is exactly where a `>` comparison would produce `False`.

---

# 15. How I Would Explain This While Coding

> "The literal reading is a nested loop — for each kid, check that nobody beats their boosted
> count. But that inner loop is just asking whether they reach the class maximum, and the class
> maximum doesn't depend on which kid I'm looking at, so I'll compute it once before the loop
> instead of `n` times inside it.
>
> Then each kid is one comparison: their candies plus all the extras, greater than *or equal to*
> the maximum. Equal counts, because the problem says several kids can share the top spot.
>
> I'm comparing each kid against a maximum that includes their own count, which is fine — the
> extras are positive, so nobody ever fails against their own value. And I'm not modifying the
> array; the extras exist only inside the comparison, so the maximum stays valid for every kid.
> That's two linear passes and a constant amount of extra memory."

---

# 16. How I Should Code It in an Interview

1. Write `most = max(candies)` on its own line, before anything else, and say why: it does not
   depend on the kid.
2. Then the comprehension, comparing `candy + extraCandies >= most`.
3. Say "greater than or equal" out loud as you type it, and point at the tie in the first
   example.

The traps, in the order candidates actually hit them:

> - **Do not put `max(candies)` inside the comprehension.**
>   `[c + extraCandies >= max(candies) for c in candies]` is correct and quadratic: the array is
>   traversed `n + 1` times instead of twice. A one-liner is not automatically an optimisation —
>   the fix is binding the maximum to a name.
> - **`>=`, not `>`.** The tie is the point of the problem; `>` fails the first official example.
> - **Do not mutate `candies`.** Writing `candies[i] += extraCandies` makes the bonuses
>   cumulative, so later kids are compared against rivals who already received them. On
>   `[2,3,5,1,3]` with 3 extras that returns `[T,T,T,F,F]` — one wrong entry, at the end, which is
>   exactly the kind of bug a quick eyeball misses.
> - **Compute the maximum over the whole array before producing any answer.** A running maximum
>   inside a single pass judges the early kids against a prefix.
> - **Return booleans in input order**, one per kid. `candy + extraCandies >= most` is already a
>   `bool`; no `int()`, no filtering, no reordering.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
candies = [2, 3, 5, 1, 3], extraCandies = 3
Expected: [true, true, true, false, true]
Kid 0 ties the maximum exactly. Catches `>` instead of `>=`, and catches a mutating loop, which
returns [true, true, true, false, false].
```

```text
candies = [4, 2, 1, 1, 2], extraCandies = 1
Expected: [true, false, false, false, false]
A single clear leader and extras too small to lift anyone else. Catches an over-permissive
comparison or a comparison against the minimum.
```

```text
candies = [1, 1, 9], extraCandies = 1
Expected: [false, false, true]
The maximum is at the very end. Catches a one-pass running-maximum version, which reports
[true, true, true].
```

```text
candies = [100, 1], extraCandies = 1
Expected: [true, false]
Minimum-size input. Catches an inner loop over only the later kids, which reports [true, true]
because the last kid is compared against nobody.
```

```text
candies = [12, 1, 12], extraCandies = 10
Expected: [true, false, true]
A duplicated maximum. Catches any "find the index of the winner" approach that assumes the top
spot is unique.
```

---

# 18. Common Interview Mistakes

- **Using `>` instead of `>=`.** The single most likely wrong answer, and it fails example 1.
- **Calling `max(candies)` inside the loop or the comprehension**, then claiming O(n). The claim
  is what makes it a mistake — every operation inside the loop has to be O(1) for the analysis to
  hold.
- **Actually adding the extras into the array** rather than only inside the comparison, making
  the bonuses cumulative across kids.
- **Emitting answers during a single pass with a running maximum**, which judges early kids
  against a prefix of the array.
- **Comparing forward only** (`for j in range(i + 1, n)`) in the brute force, so the last kid is
  never challenged.
- **Overcomplicating it** — sorting to find the maximum, building a counting array over the value
  range, or reaching for a heap. All are correct, all are strictly more work than one `max`, and
  reaching for them on an easy problem reads as poor judgement.
- **Reciting irrelevant edge cases.** Empty arrays, zeros and negatives are excluded by the
  constraints; listing them signals a memorised checklist rather than reading the problem.
- **Rushing so much that the tie is not mentioned.** On an easy problem the interviewer is
  listening for which details you noticed, not watching how fast you type.

---

# 19. Pattern Recognition

## Main Pattern

**Precompute a loop-invariant aggregate.** The predicate for each element compares it against a
property of the entire array; that property is computed once, before the loop, and each element
then costs O(1).

## What clues should make me think of it?

- The inner loop of the naive solution computes something that **does not mention the outer loop
  variable** — the mechanical test for a loop invariant.
- The condition is "this element versus the whole collection" (the maximum, the minimum, the
  sum, the count of something) rather than "this element versus that specific other element".
- The collection is **not modified** while the answers are being produced, so the aggregate
  cannot go stale.

## When should I NOT use this pattern?

- When the array **changes** as you iterate. Then the aggregate must be maintained incrementally
  — a running maximum, a prefix sum, a heap — and computing it once up front is wrong.
- When the aggregate must **exclude the current element** and that exclusion actually changes
  answers. Then a single global value is not enough and you need prefix/suffix aggregates, or the
  top-two values. Here the exclusion provably does not change anything (section 12), which is why
  one number suffices.
- When the aggregate is over a **moving range** rather than the whole array — that is a sliding
  window, and it needs a monotonic deque or a heap, not a single precomputed constant.

## Related pattern

**Product of Array Except Self** (problem 31) is the same shape with the exclusion mattering:
there you genuinely may not include the current element, so a single global product fails and you
build prefix and suffix products instead. Reading the two problems side by side is the clearest
way to see when "compute one aggregate up front" is enough and when it is not. The prefix-sum
family and the "compare every element against a global threshold" family are the wider versions
of the same habit.

---

# 20. Interview Follow-Ups

**"What if kid `i` must be compared against the other kids only?"**
Compute the largest and second-largest values in one pass. For a kid who is *not* the unique
holder of the maximum, compare against the maximum; for the unique holder, compare against the
second largest. Still O(n) time, O(1) space. As shown in section 12, it produces identical
answers to the simple version *here* — the two only diverge once `extraCandies` can be negative.

**"What if `extraCandies` could be negative — I'm taking candies away?"**
The shortcut breaks, and this is the follow-up that checks whether you understood *why* it
worked. With a negative delta a kid can drop below their own original count, so a maximum that
includes their own value would wrongly reject them. You would need the exclude-self version
above.

**"What if the extras are a shared budget to be distributed among the kids?"**
A different problem entirely: maximise how many kids can be brought to the top, which is a
greedy question — sort by deficit from the maximum and buy the cheapest lifts first while the
budget lasts.

**"Candies get updated and queries interleave."**
Maintain the maximum under updates. Since values are bounded by 100, the cheapest structure is a
count array of size 101 plus a pointer to the highest occupied bucket: O(1) per update, O(1) per
query. Without a bounded range, a heap with lazy deletion or a multiset gives O(log n).

**"The candies arrive as a stream and you must answer as each kid arrives."**
Impossible to answer finally, for the reason in section 10: a later kid can invalidate an earlier
answer. You must buffer and answer at the end — which is the two-pass structure made explicit.

**"n is a billion, spread across machines."**
The maximum is a trivially parallel reduction (each shard reports its local maximum, take the
maximum of those), and the second pass is embarrassingly parallel once the single scalar has been
broadcast.

---

# 21. Alternative Optimal Approach

No alternative worth learning here — the answer is "compute the maximum once", and every
variation (sorting to find it, a heap, a counting array over the value range) does strictly more
work for the same O(n) result; the only genuinely different algorithm, prefix/suffix maxima, is
needed solely for the exclude-self variant in section 20.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Hoist a loop-invariant aggregate out of the loop
**Brute Force:** For each kid, scan the whole class to check nobody beats their boosted count
**Brute Time:** O(n²) — n scans of n elements, about 10⁴ comparisons at the limit
**Bottleneck:** The inner loop is a re-implementation of `max` over an array that never changes,
run once per kid
**Key Insight:** "Nobody beats me" is the same as "I reach the class maximum", and that maximum
does not depend on the kid — so compute it once
**Optimal Algorithm:** `most = max(candies)`, then
`[candy + extraCandies >= most for candy in candies]`
**Optimal Time:** O(n) — two passes, and two is the minimum since kid 0's answer depends on the
last element
**Optimal Space:** O(1) auxiliary, plus the required n-element output
**Invariant:** `most` is the largest count in the class and stays constant, because the extras
are never actually added to the array
**Main Edge Case:** A kid landing exactly on the bar — `[2,3,5,1,3]` with 3 extras, kid 0
**Main Coding Trap:** `max(candies)` inside the comprehension (silently quadratic), and `>`
instead of `>=`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by LeetCode slug
(`kids-with-the-greatest-number-of-candies`) and by normalised filename found nothing to compare
against.

If an implementation appears later, three checks settle it: (a) is the comparison `>=` rather
than `>`, (b) is the maximum bound to a variable outside the loop rather than recomputed inside
it, and (c) does the code leave `candies` unmodified, so that the bonuses do not accumulate
across kids.

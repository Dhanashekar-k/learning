# Two Sum II - Input Array Is Sorted

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/two-sum-ii-input-array-is-sorted
**Topics:** Array, Two Pointers, Binary Search
**Main Pattern:** Two Pointers (converging from both ends of a sorted array)
**CSV Position:** 23
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an array `numbers` that is already **sorted in non-decreasing order**, plus an
integer `target`. We must find the two positions whose values add up to `target` and report
those positions.

The details that change the code:

- **The array is sorted, and we are told so.** That is not decoration. Sortedness is a piece
  of structure the algorithm is expected to exploit; if we ignore it we are solving a harder
  problem than the one we were given.
- **The answer must be 1-indexed.** LeetCode's array is 0-indexed like any Python list, but
  the required output is `[index1, index2]` where `1 <= index1 < index2 <= numbers.length`.
  Every return statement needs `+ 1` on both positions. This is the single most common reason
  a correct algorithm fails the judge on this problem.
- **`Your solution must use only constant extra space.`** This is a hard requirement written
  into the statement, not a follow-up. It is what makes the problem *different* from problem 1
  rather than a rerun of it.
- **Non-decreasing, not strictly increasing.** Duplicates are allowed: `[1, 1]` with
  `target = 2` is a legal input and the answer is `[1, 2]`.
- **Exactly one solution is guaranteed**, and the same element may not be used twice. So we
  never tie-break, never report "not found", and never pair a position with itself.
- Constraints: `2 <= numbers.length <= 3 * 10^4`, `-1000 <= numbers[i] <= 1000`,
  `-1000 <= target <= 1000`.

What actually makes it interesting: the hash-map reflex from *Two Sum* (problem 1 in this
list) is **explicitly banned** by the space requirement, and the input hands us an ordering we
did not have there. So the exercise is to notice that ordering buys you the ability to
*discard* candidates rather than *remember* them — memory of what you have seen is exactly the
thing you are not allowed to keep.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, calling out the two constraints that are doing the work: the array is sorted,
   and extra space must be O(1).
2. Say the 1-indexing out loud immediately, so it does not ambush you at the end.
3. Work one tiny example by hand, ideally one where the answer is *not* the first pair.
4. Name the brute force, name its cost, and say why the sortedness means you expect to beat it
   without any extra memory.

Something you could actually say:

> "The array is already sorted and I need the two positions that sum to the target — positions
> returned one-based, so I'll have to add one to both at the end. And the statement says
> constant extra space, which rules out the dictionary I'd normally reach for on Two Sum. So
> the two facts I have are: order is free, memory is not. Let me take `[2, 3, 4]` with target
> 6 — that's 2 and 4, positions 1 and 3. Baseline is checking all pairs, O(n²). But if the
> array is sorted, comparing a candidate sum against the target tells me a *direction*, not
> just yes/no, and a direction is enough to throw away a whole element per step. Let me build
> that up from the brute force."

The last sentence is the one that matters. It shows you have registered that a sorted input
turns an equality test into an ordering test, which is what makes elimination possible.

---

# 3. Clarifying Questions

Only things the statement genuinely leaves open:

- Does "constant extra space" mean auxiliary space only, or does it also forbid mutating
  `numbers` in place? (I do not need to mutate it, but I want the rule stated.)
- Is `numbers` a real array with O(1) random access, or something I can only stream? Two
  pointers need to read from both ends cheaply.
- If the "exactly one solution" guarantee were dropped, what should I return — an empty list,
  `None`, or `[-1, -1]`?
- Should the two returned indices always be ascending? (I will return them ascending; I want
  agreement rather than an assumption.)
- Values are bounded by 1000 in magnitude — is that a real property of the data, or an
  artifact of the test generator I should not lean on?

Do **not** ask whether the array is sorted. The statement says so in the title. Asking makes
it look like you did not read the input contract, which is the whole point of this variant.

**Which constraints actually decide the algorithm:** `n` up to `3 * 10^4` puts the brute force
at roughly `4.5 * 10^8` pair checks — comfortably too slow in Python, so O(n²) is off the
table. The explicit **O(1) extra space** rule is what removes the hash map *and* the
"sort `(value, index)` pairs" fallback, because both allocate Θ(n). The sortedness is what
makes an O(n) constant-space walk possible at all. The value range `[-1000, 1000]` is
interesting for a different reason: with up to 30,000 elements drawn from only 2001 possible
values, a maximum-size input is necessarily **duplicate-heavy** — roughly 15 copies of the
average value — so any solution must be robust to long runs of equal values.

---

# 4. What Should I Notice?

### "sorted in non-decreasing order" — stated in the title

Sortedness converts a yes/no test into a *signed* test. In an unsorted array, learning that
`numbers[i] + numbers[j] != target` tells you nothing about any other pair. In a sorted array,
learning that `numbers[i] + numbers[j] < target` tells you that `numbers[i]` paired with
**every** index from `i` to `j` also falls short, because everything in that range is `<=
numbers[j]`. One comparison eliminates a whole set of pairs. That is the definition of a
prunable search, and prunable searches over a sorted array are the home turf of two pointers
and binary search — the two techniques the topic tags list.

### "Your solution must use only constant extra space"

This is the line that picks the algorithm. It kills:

- a `dict` from value to index (Θ(n)),
- a `set` of seen values (Θ(n)),
- an array of `(value, index)` pairs (Θ(n)),
- and, arguably, a 2001-slot counting array over the value range — that is technically O(1)
  because 2001 does not depend on `n`, but it is exactly the kind of "constant" an interviewer
  may push back on, and it does not generalise if the value range widens.

What is left that costs nothing: a couple of integer variables holding positions. So the
algorithm has to be *position-based*, which means the information it uses must come from the
array's order, not from a record of what it has already seen.

### "Return the indices ... added by one"

The answer is positional, so — as in problem 1 — we cannot reorder the array. Here that costs
nothing, because it already arrives in the order we want. The 1-indexing is the trap: write
the algorithm in 0-based terms, and convert **once**, at the return statement.

### "The tests are generated such that there is exactly one solution"

This removes work you might otherwise write. There is no duplicate-triplet bookkeeping like in
*3Sum* (problem 16) and no "which of several answers do I prefer" rule. The moment a pair
matches, you return, so there is nothing to deduplicate.

Worth being precise about *why* the 3Sum-style duplicate skipping is unnecessary rather than
just saying it is, because the reason is the same elimination argument the algorithm runs on.
When `numbers[left] + numbers[right] < target`, the conclusion is not merely "index `left` is
dead" but "**the value** `numbers[left]` is dead" — every copy of it, wherever it sits, pairs
too low. So skipping the whole equal block would be *correct*. It is simply pointless: the
loop already discards those copies one at a time, in O(1) each, and the total number of
iterations is bounded by `n` either way. Skipping adds code, adds off-by-one risk, and buys
nothing asymptotically.

The second guarantee — that there is a solution at all — is doing quieter work. It is why the
loop provably exits through the `return` rather than by exhausting the window, and it is why a
sloppy `while left <= right` never actually misbehaves on judge inputs. Relax that guarantee
and the sloppy guard breaks immediately (section 13).

### `n` up to 3·10⁴ but values only within ±1000

Two consequences. First, the sums stay tiny (`|sum| <= 2000`), so there is no overflow story to
tell even in a fixed-width language — say that and move on. Second, a full-size input has an
enormous number of duplicates, so "does my pointer behave sensibly when it walks through
twenty identical values?" is a real test case, not a theoretical one.

---

# 5. Brute-Force Approach

## Intuition

Forget for a moment that the array is sorted and that space is restricted. The answer is a
pair of positions, so enumerate every pair of positions and test it. Starting the inner index
at `i + 1` does two jobs at once: it prevents an element from being paired with itself, and it
stops us from examining `(i, j)` and `(j, i)` as separate candidates.

This baseline is worth writing even though you know it is wrong for the constraints, because
it is the thing whose wasted work you are about to measure.

## Algorithm

1. Let `n = len(numbers)`.
2. For `i` from `0` to `n - 1`:
3. &nbsp;&nbsp;For `j` from `i + 1` to `n - 1`:
4. &nbsp;&nbsp;&nbsp;&nbsp;If `numbers[i] + numbers[j] == target`, return `[i + 1, j + 1]`.
5. Return `[]` — unreachable given the guarantee, but it keeps the function total and
   testable.

## Python Code

```python
from typing import List


class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        n = len(numbers)
        for i in range(n):
            for j in range(i + 1, n):
                if numbers[i] + numbers[j] == target:
                    # The problem is 1-indexed, so shift both positions by one.
                    return [i + 1, j + 1]
        return []
```

## Time Complexity

The outer loop fixes `i` and runs `n` times. For a fixed `i`, the inner loop runs `n - 1 - i`
times. Summing over `i = 0 .. n - 1` gives `(n-1) + (n-2) + ... + 1 + 0 = n(n-1)/2` pairs, and
each pair costs one addition and one comparison. So the work grows like `n²/2`, i.e. **O(n²)**.
At the constraint ceiling `n = 3 * 10^4` that is about `4.5 * 10^8` iterations of an
interpreted loop — tens of seconds, not milliseconds.

## Space Complexity

**O(1)** auxiliary: two loop counters and the two-element result list. Notice that the brute
force actually *satisfies* the space requirement. It fails only on time. That is unusual and
worth saying out loud, because it means the optimisation we are looking for must buy time
**without spending space** — which immediately rules out the hash-map trade that solved
problem 1.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **the inner loop re-scans the same suffix, and it throws away the ordering
information it just paid for.** When `i = 0` we walk `numbers[1..n-1]`; when `i = 1` we walk
`numbers[2..n-1]` — nearly the same elements again. Worse, on each individual comparison we
compute `numbers[i] + numbers[j]` and then discard everything about the result except "not
equal". In a sorted array that comparison also told us whether we were **too low or too high**,
and we deliberately threw that away. The brute force is not merely repetitive; it is
*deliberately ignoring the one property the problem went out of its way to give us.*

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct kinds of waste, and separating them is what makes the derivation clean.

**Waste 1 — re-scanning.** For each `i` the inner loop performs a fresh linear search over the
suffix. Across all `i` that is Θ(n²) element visits, most of them revisits.

**Waste 2 — discarded comparison outcomes.** Every failed pair test yields a three-way result
(`<`, `=`, `>`) and we keep only one bit of it. On a sorted array the sign is the valuable
part. Consider `numbers = [1, 2, 4, 8, 16]`, `target = 12`. The pair `(0, 4)` gives `1 + 16 =
17 > 12`. Because the array is sorted, `numbers[4] = 16` is the largest value present, so for
**any** partner `k`, `numbers[k] + 16 >= 1 + 16 = 17 > 12`. Index 4 cannot be in the answer at
all. One test, one element permanently eliminated. The brute force learned that and then went
on to test `(1, 4)`, `(2, 4)`, `(3, 4)` anyway.

## What information do I wish I had?

> "When I test a pair and it misses, I wish the miss told me **which of the two endpoints is
> definitely useless**, so I can drop it and never look at it again."

Note what this wish is *not*. In problem 1 the wish was "has value `X` already appeared, and
where?" — a memory question, answered by storing things. Here the wish is an **elimination**
question, answered by deduction from order. That difference is why the two problems have
different optimal solutions despite identical-looking statements, and it is why the O(1) space
rule is satisfiable here and not there.

For the wish to be grantable, the pair we test has to be positioned so that a miss *does*
condemn an endpoint. That only works at the extremes:

- If we test the **smallest remaining** value against the **largest remaining** value and the
  sum is too small, then the smallest value paired with anything still available is also too
  small (everything available is `<=` the largest). The smallest value is dead.
- Symmetrically, if the sum is too large, the largest remaining value is dead.

Testing an interior pair gives no such conclusion: a miss there leaves both endpoints alive.
So the wish forces the pair we probe to be `(leftmost alive, rightmost alive)`.

## What data structure or technique provides that?

No data structure at all — **two integer pointers**, `left` and `right`, marking the ends of
the still-alive window `numbers[left .. right]`. Each iteration probes the extreme pair, and
the sign of `current - target` decides which pointer advances inward.

That the answer is "two integers, not a container" is exactly what satisfies the O(1) space
requirement. This is the point where the sorted input pays for itself: the ordering *is* the
data structure. We do not have to build an index of what we have seen, because position
already encodes value ordering, and value ordering is all the elimination argument needs.

Worth contrasting explicitly with problem 1, whose file is `001_two_sum.md`: there the array
was unsorted, so position told us nothing about value, and the only way to answer a question
about "the rest of the array" in O(1) was to have previously **recorded** it in a `dict`. Here
position tells us everything about relative value, so we can answer questions about the rest
of the array by **arithmetic on the ends**, and the dict becomes both unnecessary and illegal.
Same equation, opposite technique, because the input contract is different.

The other tool the topic tags mention — **binary search** — grants a weaker version of the
wish: for each `i`, binary search the suffix for `target - numbers[i]`. That also uses O(1)
space and gets O(n log n). It is a legitimate answer and it is section 21, but it still pays
`log n` per element because it re-derives the search window from scratch every time, whereas
the two-pointer walk never revisits ground.

## What complexity does that remove?

It removes the inner loop entirely, and replaces it with *shared progress*. In the brute force
the total number of element visits was `Θ(n²)`. With two pointers, each iteration retires
exactly one element from the window — `right - left` strictly decreases by 1 every time we do
not return. The window starts at width `n - 1` and the loop stops when it reaches 0, so there
are at most `n - 1` iterations, each doing O(1) work.

**O(n²) time / O(1) space → O(n) time / O(1) space.** Unlike the classic hash-map speedup,
nothing is traded away: this is a strict improvement, paid for entirely by the sortedness that
was handed to us for free.

---

# 7. Optimal Approach

## Core Idea

Keep a window `numbers[left .. right]` of positions that could still be part of the answer.
Repeatedly add the two endpoint values:

- equal to `target` → that is the answer, return `[left + 1, right + 1]`;
- less than `target` → the smallest available value is too small to ever reach `target`, so
  `left += 1`;
- greater than `target` → the largest available value is too big, so `right -= 1`.

Stop when `left` meets `right`, since a window of width 0 holds no pair.

## Why This Works

The two moves are justified by sortedness, and it is worth stating both proofs in one line
each, because saying them is what distinguishes "I remember this trick" from "I derived it".

- **Sum too small.** For any `j` with `left < j <= right`, non-decreasing order gives
  `numbers[j] <= numbers[right]`, hence
  `numbers[left] + numbers[j] <= numbers[left] + numbers[right] < target`. So no pair using
  `left` and a partner inside the window can reach `target`. Since every partner outside the
  window was already discarded for its own reason, `left` is dead everywhere and can be
  dropped.
- **Sum too large.** Symmetrically, for any `i` with `left <= i < right`,
  `numbers[i] + numbers[right] >= numbers[left] + numbers[right] > target`, so `right` is dead.

Neither move can discard a position that belongs to the unique answer, which is the whole
correctness story.

## Invariant

**At the top of every iteration, `0 <= left < right <= n - 1`, and if any pair summing to
`target` exists in the whole array, then at least one such pair `(i, j)` satisfies
`left <= i < j <= right`.**

In words: the answer is never outside the window. The window only ever shrinks, and every
shrink is accompanied by a proof (above) that the removed endpoint participates in no valid
pair inside the window. Since the guarantee says a valid pair exists, and the window is
initially the entire array, the invariant plus termination forces the loop to hit the equality
branch before the window empties.

Two things follow for free:

- `left < right` is a strict inequality maintained by the loop condition, so the two indices we
  return are always distinct — an element is structurally incapable of pairing with itself,
  with no `i != j` guard anywhere.
- Duplicate values need no special handling. If `numbers[left] == numbers[left + 1]` and we
  discard `left`, the copy at `left + 1` is still in the window with an identical value, so
  nothing that the discarded position could have achieved has been lost.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `left = 0` and `right = len(numbers) - 1`. These are 0-based; the conversion to 1-based
   happens once, at the return.
2. While `left < right` — strictly less, so the window always contains at least two positions:
3. &nbsp;&nbsp;Compute `current = numbers[left] + numbers[right]`.
4. &nbsp;&nbsp;If `current == target`, return `[left + 1, right + 1]`.
5. &nbsp;&nbsp;Else if `current < target`, do `left += 1`. (The sum is too small; the only way
   to increase it using the current window is to raise the smaller addend.)
6. &nbsp;&nbsp;Else, do `right -= 1`. (The sum is too large; lower the larger addend.)
7. If the loop exits, return `[]`. Unreachable under the problem's guarantee, but a function
   that always returns something is far easier to test.

The two things to keep straight while writing this: exactly **one** pointer moves per
iteration, and the direction is decided by comparing the *sum* to the target, not by comparing
the two values to each other.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        left, right = 0, len(numbers) - 1

        while left < right:
            current = numbers[left] + numbers[right]
            if current == target:
                # Convert the two 0-based positions to the 1-based answer.
                return [left + 1, right + 1]
            if current < target:
                left += 1      # smallest value in the window is too small to help
            else:
                right -= 1     # largest value in the window is too big to help

        return []
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The quantity `right - left` starts at `n - 1` and the loop continues only while it
is at least 1. Every iteration that does not return decrements it by exactly one — `left += 1`
and `right -= 1` each shrink the gap by 1, and no branch ever moves a pointer backwards. So the
number of iterations is at most `n - 1`. The body is one addition, at most two integer
comparisons and one increment, all O(1). Total: at most `n - 1` constant-cost steps, i.e.
**Θ(n) in the worst case and O(n) always**.

Said differently in terms of element visits: every index is read at most twice over the entire
run (once when `left` reaches it, once when `right` reaches it), and typically once. Compare
that with the brute force's `n(n-1)/2` reads.

There is nothing amortized about this bound — it is a direct decreasing-measure argument, not
a charging argument.

## Space Complexity

**O(1) auxiliary**, and this is a hard requirement of the problem rather than a nicety. We
hold exactly three integers (`left`, `right`, `current`) regardless of `n`. The input is not
copied and not mutated. There is no recursion, so no stack growth. The returned two-element
list is output, not auxiliary storage.

---

# 11. Why Is This Optimal?

**Time: yes, with a lower-bound argument.** Any correct algorithm must read Ω(n) entries in the
worst case, even though the array is sorted and random access is free. Here is a concrete
adversary family for even `n`:

- Base array `numbers[i] = 4i` for `i = 0 .. n - 1` — strictly increasing, so a legal input.
- Target `target = 4(n - 1) + 1`. Every pair of base values sums to a multiple of 4, so the
  base array has no solution.
- Now modify exactly one position `p` to `numbers[p] = 4p + 1`. Since `4(p-1) < 4p + 1 <
  4(p+1)`, the array stays sorted. A pair `(p, q)` now sums to `4(p + q) + 1`, which equals
  `target` exactly when `q = n - 1 - p`; and `p != q` because `n - 1` is odd. So each choice of
  `p` yields a valid input with exactly one solution, namely `(p, n - 1 - p)`.

An algorithm that has read fewer than `n/2` positions, all of which came back as `4i`, cannot
know which unread position was modified. If it commits to an answer `(p', n - 1 - p')` without
having read `p'`, the adversary declares the modified index to be a different unread position
and the answer is wrong. Hence Ω(n) reads are necessary, and our O(n) algorithm matches it up
to constants. (Note that binary search's O(log n) does not apply: binary search answers "is
this *value* present", where the array's order pins down the whole structure. Here the
adversary hides one perturbed element that order alone cannot reveal.)

**Space: yes, trivially.** The problem mandates O(1) extra space and we use O(1) extra space.
You cannot do better than constant.

So this is optimal on both axes simultaneously, which is not something you can say about
problem 1 — there, linear time genuinely costs linear space.

---

# 12. Correctness Reasoning

**It terminates.** Define the measure `m = right - left`. Initially `m = n - 1 >= 1`. Each
iteration either returns or decreases `m` by exactly 1, and the loop guard requires `m >= 1`.
A strictly decreasing non-negative integer measure cannot decrease forever, so the loop runs at
most `n - 1` times.

**It never returns a wrong pair.** The only `return` inside the loop fires when
`numbers[left] + numbers[right] == target`, and the loop guard guarantees `left < right` at
that moment. Therefore `1 <= left + 1 < right + 1 <= n`, the two 1-based indices are distinct
and ascending, and the values at those positions sum to `target`. Every condition the problem
imposes on a valid answer is checked, not assumed.

**It never misses the answer.** Take the invariant of section 7 and induct. Initially
`left = 0`, `right = n - 1`, so the window is the entire array and the invariant holds
trivially. Suppose it holds at the top of an iteration and we do not return. Let `(i, j)` be a
valid pair with `left <= i < j <= right`.

- Case `current < target`: if `i` were `left`, then `numbers[left] + numbers[j] <=
  numbers[left] + numbers[right] = current < target` (using `j <= right` and non-decreasing
  order), contradicting `numbers[i] + numbers[j] = target`. So `i > left`, and the pair still
  lies in `[left + 1, right]`, which is the new window.
- Case `current > target`: if `j` were `right`, then `numbers[i] + numbers[right] >=
  numbers[left] + numbers[right] = current > target` (using `i >= left`), again a
  contradiction. So `j < right`, and the pair lies in `[left, right - 1]`.

The invariant therefore survives every iteration. Since the problem guarantees a valid pair
exists, and the loop can only exit normally when the window contains no pair at all, the loop
must exit through the `return` — the `return []` at the bottom is genuinely unreachable on
valid input.

**Duplicates are handled by the same argument.** Nothing above assumed distinct values; only
`numbers[a] <= numbers[b]` for `a <= b` was used, which is exactly "non-decreasing".

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum length, `n = 2` | `[-1, 0], target = -1` | Initialising `right = len(numbers)` — IndexError on the very first read | `right = n - 1`; the single window `(0, 1)` is probed once and returns `[1, 2]` |
| 1-indexed output | `[2, 7, 11, 15], target = 9` | Returning `[0, 1]` — algorithm right, answer rejected | The `+ 1` conversion lives at the single `return` inside the loop |
| Two equal values *are* the answer | `[1, 1], target = 2` | Reading "may not use the same element twice" as "the two **values** must differ" and rejecting the pair | Nothing ever compares the two values to each other; only the *positions* must differ, which `left < right` already guarantees |
| Answer sits at the two extremes | `[1, 2, 3, 4, 9], target = 10` | An early `break`, or a loop that stops before probing the outermost pair | The very first probe is `(0, n-1)`, so it returns on iteration 1 |
| Answer is interior, both pointers must move | `[1, 2, 4, 8, 16], target = 12` | Moving **both** pointers on a mismatch — this input then returns `[]` | One pointer per iteration; direction from the sign of `current - target`. Converges on `(2, 3)` in four steps |
| No solution at all (guarantee relaxed) | `[3, 5], target = 6` | `while left <= right` collapses the window onto index 0 and returns `[1, 1]`, using one element twice | Strict `left < right` empties the window and falls through to `return []` |
| All negatives / negative target | `[-5, -3, -1, 0, 2], target = -8` | Assuming values are positive, or that sums grow with index magnitude | Comparisons against `target` are sign-agnostic; only relative order matters |
| Maximum size, duplicate-heavy | 30,000 elements drawn from only 2001 distinct values | Any hidden O(n²) (e.g. `numbers.index`) or a `dict` that violates the space rule | At most `n - 1` iterations; three integer variables total; long equal runs are walked one position at a time |

A note on row six, because it is the subtle one. On any input that actually satisfies the
"exactly one solution" guarantee, `while left <= right` behaves **identically** to
`while left < right` — the invariant of section 7 forces a return before the window can shrink
to a single position, so the degenerate step is never reached. It is a *latent* bug: harmless
against the judge, wrong the instant an interviewer says "now suppose there might be no
answer". That is exactly the kind of thing worth writing correctly the first time rather than
relying on the guarantee to hide.

---

# 14. Dry Run the Optimal Solution

`numbers = [1, 2, 4, 8, 16]`, `target = 12`. Chosen because the answer is interior, so both
pointers have to move — a first-pair-answer trace proves nothing.

| iter | left | right | numbers[left] | numbers[right] | current | vs target | action |
| ---: | ---: | ----: | ------------: | -------------: | ------: | --------- | ------ |
| 1 | 0 | 4 | 1 | 16 | 17 | `>` 12 | 16 is too big for any partner → `right = 3` |
| 2 | 0 | 3 | 1 | 8 | 9 | `<` 12 | 1 is too small even against the max → `left = 1` |
| 3 | 1 | 3 | 2 | 8 | 10 | `<` 12 | same reasoning → `left = 2` |
| 4 | 2 | 3 | 4 | 8 | 12 | `=` 12 | return `[2 + 1, 3 + 1] = [3, 4]` |

A second, tiny trace showing duplicates need nothing special — `numbers = [1, 1, 4]`,
`target = 2`:

| iter | left | right | current | vs target | action |
| ---: | ---: | ----: | ------: | --------- | ------ |
| 1 | 0 | 2 | `1 + 4 = 5` | `>` 2 | `right = 1` |
| 2 | 0 | 1 | `1 + 1 = 2` | `=` 2 | return `[1, 2]` |

Two things this second trace demonstrates. First, duplicates need no special treatment: `right`
walks straight into the duplicate block and the pair is found normally. Second, it is a
counterexample to the "move both pointers" shortcut — that version would jump from `(0, 2)`
straight to `(1, 1)`, exit the loop, and return `[]`.

---

# 15. How I Would Explain This While Coding

> "Brute force is every pair, O(n²), and it satisfies the space rule already — so what I need
> is speed without memory, which is unusual. The lever is that the array is sorted. If I take
> the smallest live value and the largest live value and their sum is under the target, then
> the smallest one is hopeless: every partner still available is at most the largest, so it
> can never get there. Same in reverse if the sum is over. So one comparison always kills one
> element. I'll hold two indices, `left` at the start and `right` at the end, and shrink
> inward. If the sum matches I return; if it's low I move `left` up; if it's high I move
> `right` down. Each iteration retires an element, so at most n−1 iterations, O(n) time, and
> the only state is two integers, so O(1) space — which is what the problem demanded. Last
> thing: the answer is one-based, so I return `left + 1` and `right + 1`. I'm doing that
> conversion only at the return statement so the loop logic stays in ordinary 0-based terms."

---

# 16. How I Should Code It in an Interview

1. Initialise `left, right = 0, len(numbers) - 1` on one line. Say "`n - 1`, not `n`" as you
   write it — `right = len(numbers)` is an immediate IndexError on the first read.
2. Write `while left < right:` and say why it is strict: it is the only thing preventing an
   element from pairing with itself, and it replaces the `i != j` guard you would otherwise
   need. (It also survives the "what if there's no answer?" follow-up unchanged — see below.)
3. Name the sum: `current = numbers[left] + numbers[right]`. Naming it means you compare the
   same expression in all three branches instead of retyping it and getting one wrong.
4. Handle the three branches in the order **equal, less, greater**. Checking equality first
   means the return path is unmistakable and you never fall into a pointer move on a hit.
5. Convert to 1-based **at the return only**: `return [left + 1, right + 1]`.
6. `return []` after the loop.

Order-of-operations traps that actually bite here:

> **Move exactly one pointer per iteration.** A mismatch justifies discarding exactly one
> endpoint, never both. On `numbers = [1, 2, 4, 8, 100], target = 9` (unique answer `[1, 4]`),
> a `left += 1; right -= 1` version probes `(0, 4)` → `101 > 9`, jumps to `(1, 3)` → `10 > 9`,
> jumps to `(2, 2)`, exits, and returns `[]`. It never tested `(0, 3)`, which was the answer.
> The correct version moves only `right`, lands on `(0, 3)`, and returns.

> **Do the `+ 1` once, at the return.** Candidates who convert early (`left = 1`,
> `right = n`) then have to write `numbers[left - 1]` everywhere and get one of the reads
> wrong. Keep the loop 0-based; keep the conversion at the boundary.

> **Write the guard strict, even though loose would pass.** `while left <= right` gives the
> same answers on every judge input, because the guarantee stops the window from ever reaching
> width 0. Then the interviewer removes the guarantee, and `[3, 5], target = 6` returns
> `[1, 1]`. Getting the guard right costs one character and removes a whole class of
> follow-up embarrassment.

> **Do not reach for a `dict`.** Even if you write a correct O(n)-time hash solution, it fails
> the stated space requirement. If you catch yourself typing `seen = {}`, stop and re-read the
> constraint out loud.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
numbers = [2, 7, 11, 15], target = 9
Expected: [1, 2]
The happy path, and the cheapest way to catch a 0-indexed return: a correct algorithm
that forgets the +1 conversion outputs [0, 1] here.
```

```text
numbers = [-1, 0], target = -1
Expected: [1, 2]
Minimum length AND negative values in one test. Catches `right = len(numbers)` (immediate
IndexError) and any assumption that values are positive.
```

```text
numbers = [1, 2, 4, 8, 16], target = 12
Expected: [3, 4]
Interior answer requiring one `right` move and two `left` moves. Catches a reversed
comparison (moving `right` when the sum is too small) and, most usefully, catches moving
BOTH pointers on a mismatch — that variant walks (0,4) -> (1,3) -> (2,2) and returns [].
```

```text
numbers = [1, 1], target = 2
Expected: [1, 2]
Two equal values that ARE the answer. Catches misreading "may not use the same element
twice" as "the two values must differ" and adding a bogus numbers[left] != numbers[right]
guard.
```

```text
numbers = [3, 5], target = 6      (deliberately outside the "one solution" guarantee)
Expected: []
The latent-bug test. A `while left <= right` version shrinks to left == right == 0, adds
3 + 3 = 6, and returns [1, 1] — one element used twice. The strict guard returns [].
```

```text
numbers = [1] + [4]*20 + [9], target = 10
Expected: [1, 22]
The answer spans a long run of identical values, which is what a 30,000-element input
drawn from only 2001 distinct values actually looks like. Confirms the pointers step one
position at a time and reach the far end correctly.
```

```text
numbers = sorted(random ints in [-1000, 1000]), len = 30000, answer near the centre
Expected: a valid pair, returned in well under a second
Catches an accidental O(n²) (e.g. a `numbers.index()` call inside the loop) and any hash map
that would violate the constant-space requirement.
```

---

# 18. Common Interview Mistakes

- **Returning 0-based indices.** The algorithm is right, the submission is wrong. This is the
  most common failure on this specific problem, precisely because the two-pointer logic feels
  finished the moment the sum matches.
- **Writing `while left <= right`.** With `<=`, the window can shrink to a single position and
  that position gets added to itself. It is invisible against the judge — the guarantee means
  the loop always returns first — but on `[3, 5], target = 6` it returns `[1, 1]`, using one
  element twice. Write it strict and be able to say why.
- **Moving both pointers on a mismatch.** Each mismatch condemns exactly one endpoint, never
  both. Concretely: `numbers = [1, 2, 4, 8, 16]`, `target = 12`, whose only answer is `[3, 4]`.
  The both-pointers version probes `(0, 4)` → `17 > 12`, jumps to `(1, 3)` → `10 < 12`, jumps
  to `(2, 2)`, exits, and returns `[]`. It never tested the answer.
- **Confusing "same element" with "same value".** The statement forbids reusing one *element*.
  Two different positions holding the same number are perfectly legal, so `[1, 1]` with
  `target = 2` must return `[1, 2]`. An added `numbers[left] != numbers[right]` guard breaks it.
- **Using a hash map anyway.** It passes the judge's correctness check and fails the stated
  requirement. In an interview, an explicit constraint you ignored is worse than a slower
  solution you justified.
- **Sorting the array "to be safe".** It is already sorted; a redundant `numbers.sort()` costs
  O(n log n) and, in a variant where the input were unsorted, would silently destroy the
  indices you have to return.
- **Adding 3Sum's duplicate-skipping and then defending it as necessary.** It is neither wrong
  nor useful here (section 4 explains why it is safe: elimination condemns the whole *value*,
  not just the index). Being able to say "correct but pointless, and here is why" is a much
  better answer than either adding it uncritically or claiming it breaks things.
- **Binary searching from index 0** in the section-21 variant. Searching the whole array for
  `target - numbers[i]` can find `i` itself when `2 * numbers[i] == target`. On
  `numbers = [3, 4, 4, 9]`, `target = 8` — a perfectly legal input whose answer is `[2, 3]` —
  the unbounded search returns `[2, 2]`. The search must start at `i + 1`.
- **Claiming O(1) space while calling `numbers.index(...)`.** The space claim would survive but
  the time claim would not: `list.index` is a linear scan, putting you back at O(n²).
- **Not saying why the pointer moves are valid.** "It's the standard two-pointer" is a memory
  claim. "A miss at the extremes proves one endpoint is dead, because everything available is
  between them" is a reasoning claim, and it is the one being assessed.

---

# 19. Pattern Recognition

## Main Pattern

**Two pointers converging from both ends of a sorted array**, using the sign of the comparison
to eliminate one endpoint per step.

## What clues should make me think of it?

- The input is **sorted** (or trivially sortable) and the objective is **monotone** in each
  index: increasing `left` can only increase the sum, decreasing `right` can only decrease it.
  That monotonicity is what licenses the elimination; without it the pattern is invalid.
- The brute force is "all pairs" and each failed test yields a **direction**, not just a
  rejection.
- The problem states an **O(1) extra space** requirement, which rules out remembering things
  and therefore points at position-based algorithms.
- You are asked for a pair (or a partition point) rather than an arbitrary subset.

## When should I NOT use this pattern?

- **The array is unsorted and the answer is positional.** Sorting destroys the indices, and
  carrying `(value, index)` pairs costs Θ(n) space and O(n log n) time — that is problem 1's
  territory, and the hash map wins there.
- **The comparison is not monotone in both pointers.** For example, "find two numbers whose
  *product* is `target`" with negative values present: moving `left` right does not reliably
  increase the product, so the elimination argument collapses and the pattern silently returns
  wrong answers.
- **You need every qualifying pair and the output is quadratic.** No pointer scheme beats the
  output size.
- **Random access is unavailable** (linked list, stream). You cannot cheaply read from the
  right end. `Two Sum IV — Input is a BST` is exactly this situation, and it is why the
  accepted answers there are an in-order traversal into an array or a BST iterator pair.

## Related pattern

The same skeleton, wrapped in a loop, is **3Sum** (problem 16): fix one anchor, two-pointer the
remaining suffix, O(n²). It also underlies *Container With Most Water* (problem 6), where the
eliminated endpoint is the shorter wall rather than the smaller number — same argument shape,
different monotonicity. The sibling technique on the same input is **binary search**, which is
section 21 here and the right tool when one side of the problem is much smaller than the other.

---

# 20. Interview Follow-Ups

**"What if the array were not sorted?"**
That is problem 1. With no space constraint, a single-pass hash map from value to index gives
expected O(n) time and O(n) space, and it works precisely because it can *remember* rather than
*eliminate*. If a space constraint were also imposed on an unsorted array, you would have to
sort `(value, index)` pairs first — O(n log n) time and Θ(n) space for the pairs, so the
constraint effectively cannot be met.

**"What if there were several valid pairs and you had to return all of them?"**
Drop the early return. On a match, record `[left + 1, right + 1]`, then move **both** pointers
inward and skip equal values on both sides — now the duplicate-skipping is genuinely required,
because otherwise the same value pair is emitted repeatedly. Still O(n) time, output-sized
result.

**"Count the pairs with sum strictly less than `target`."**
Two pointers again, but when `numbers[left] + numbers[right] < target` you may add
`right - left` to the counter in one shot: every index between `left + 1` and `right` also
pairs with `left` under the target. Then `left += 1`. Otherwise `right -= 1`. O(n).

**"What if `target` had no solution?"**
Nothing changes structurally — the loop exits and `return []` fires after at most `n - 1`
iterations. The guarantee is a convenience, not a load-bearing assumption of the algorithm.

**"Values are within ±1000. Can you exploit that?"**
You could count occurrences into a 2001-slot array and then, for each value `v`, look up
`target - v`, which is O(n + R) time and O(R) space where `R = 2001`. Since `R` is a constant
it is arguably O(1) space — but it is a constant of 2001 integers, it depends on a value range
the interviewer may widen at will, and it returns *values* rather than *positions*, so you
would need extra bookkeeping to recover indices. Mention it as an observation, do not offer it
as the answer.

**"Same problem, but the numbers arrive as a sorted stream you can only read forward."**
Two pointers need a right end you can read cheaply, so they do not apply. Read into a
`collections.deque` or, if memory is the binding constraint, do a two-pass approach with a
merge-style walk over two forward cursors — or accept O(n log n) by binary searching a
materialised array.

**"Three numbers instead of two, still sorted, still O(1) space."**
Fix the first index in an outer loop and run this exact two-pointer over the suffix: O(n²)
time, O(1) space. That generalisation is why this problem is worth internalising even though
it is short.

---

# 21. Alternative Optimal Approach

**Binary search for the complement.** For each index `i`, the partner value is pinned to
`target - numbers[i]`, and the array is sorted, so you can binary search the suffix
`numbers[i+1 .. n-1]` for it.

```python
import bisect
from typing import List


class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        n = len(numbers)

        for i in range(n):
            complement = target - numbers[i]
            # Search only the suffix strictly after i, so an element is never
            # paired with itself and each pair is considered once.
            j = bisect.bisect_left(numbers, complement, i + 1, n)
            if j < n and numbers[j] == complement:
                return [i + 1, j + 1]

        return []
```

- Time: **O(n log n)** — `n` binary searches of O(log n) each. Strictly worse than the
  two-pointer walk, because each search re-derives its window from scratch instead of inheriting
  the previous step's progress.
- Space: **O(1)** — `bisect_left`'s `lo`/`hi` arguments search a slice *by index*, so no copy is
  made. Writing `numbers[i+1:]` instead would allocate a Θ(n) slice per iteration and blow both
  the space requirement and the time bound.

Why it is worth knowing anyway: it is the right answer when the two sides are asymmetric — if
you had a short array of `m` queries against a long sorted array of `n` values, per-query
binary search costs O(m log n) while a two-pointer merge costs O(m + n). It is also the honest
answer to "the topic tags say Binary Search — where does that come in?", and it is the same
`bisect_left`-with-bounds idiom you will reuse constantly.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two pointers converging from both ends of a sorted array
**Brute Force:** Test every pair with two nested loops
**Brute Time:** O(n²) — `n(n-1)/2` pairs; already O(1) space, so time is the only problem
**Bottleneck:** Every failed comparison reveals a *direction* on a sorted array, and the brute
force throws that direction away
**Key Insight:** If `min + max < target` the minimum is dead (nothing left is bigger than the
max); if `min + max > target` the maximum is dead. One comparison retires one element.
**Optimal Algorithm:** `left = 0`, `right = n - 1`; on `<` move `left` up, on `>` move `right`
down, on `=` return `[left + 1, right + 1]`
**Optimal Time:** O(n) — `right - left` starts at `n - 1` and strictly decreases every iteration
**Optimal Space:** O(1) — three integers, as the statement demands
**Invariant:** If a valid pair exists, one lies inside `numbers[left .. right]`
**Main Edge Case:** `[1, 1], target = 2` — two equal values at two different positions is a
legal answer ("same element" ≠ "same value")
**Main Coding Trap:** Return **1-indexed** (`left + 1`, `right + 1`), keep the guard strict
(`left < right`), and move exactly **one** pointer per mismatch

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python or
notebook files. A search by problem title, by LeetCode slug (`two-sum-ii-input-array-is-sorted`)
and by normalised filename turned up no implementation to compare against.

If a solution shows up here later, the four things to check are: (a) does it return **1-based**
indices, (b) is the loop guard `left < right` rather than `left <= right`, (c) does it allocate
any container that grows with `n` — a `dict`, a `set`, or a `numbers[i+1:]` slice inside a loop
— which would break the stated constant-space requirement, and (d) does it move exactly one
pointer per mismatch.

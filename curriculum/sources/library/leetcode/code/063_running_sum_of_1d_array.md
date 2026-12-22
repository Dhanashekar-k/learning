# Running Sum of 1d Array

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/running-sum-of-1d-array
**Topics:** Array, Prefix Sum
**Main Pattern:** Prefix sum (single running accumulator)
**CSV Position:** 63
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given an integer array `nums`, return an array of the same length where entry `i` is the sum of
`nums[0]` through `nums[i]` inclusive.

That is the whole problem. There is no hidden condition, no tie-break, no "return the indices"
twist. `[1, 2, 3, 4]` becomes `[1, 3, 6, 10]`.

The constraints are equally undemanding: `1 <= len(nums) <= 1000` and
`-10^6 <= nums[i] <= 10^6`. The array is never empty, and even a quadratic solution finishes
instantly at this size.

**This note is not going to pretend otherwise.** The problem is a warm-up, and the honest reason
to work through it carefully is not that it is hard — it is that the array you are being asked to
build has a name, **the prefix-sum array**, and it is one of the two or three most reusable
objects in array problems. Here it is the answer. In *Range Sum Query*, *Subarray Sum Equals K*,
*Pivot Index*, *Corporate Flight Bookings* and the 2D matrix-sum problems it is the *tool*, and
building it is step zero. Learning the recurrence and the indexing conventions on a problem where
nothing else can go wrong is the cheapest possible time to learn them.

Two details do genuinely matter:

- **Values can be negative.** So the running sum is *not* monotonically increasing, can hit zero,
  can go negative, and can come back up. Any reasoning that assumes the output is sorted is
  wrong. (This turns out to matter enormously two problems later — see section 20.)
- **The signature returns a list.** Whether you are allowed to overwrite `nums` in place is
  genuinely open, and it is the only real design decision in the problem.

---

# 2. What Should I Say First in an Interview?

Do not perform difficulty here. Restating it, asking the one real question, and writing the
linear version takes about ninety seconds, and stretching that out looks worse than finishing.

A natural order:

1. Restate it in one sentence and give a two-element example so you both agree on the indexing
   (is `result[0]` equal to `nums[0]`, or is there a leading zero? Here: `nums[0]`).
2. Note that consecutive outputs differ by one term, so this is one pass with an accumulator.
3. Ask whether you may mutate `nums`.
4. Mention the naive `O(n²)` version only to name the thing you are avoiding, not as a proposal.

Something you could actually say:

> "So output `i` is the sum of everything up to and including index `i`. `[1,2,3,4]` gives
> `[1,3,6,10]`. The thing to notice is that output `i` is just output `i-1` plus `nums[i]`, so I
> never need to re-add anything — I carry a running total and append it as I go. That's one pass,
> `O(n)` time, one extra variable.
>
> The one decision is whether I return a new array or overwrite `nums` in place. In place is
> `O(1)` extra memory beyond the output, but it destroys the caller's input. Unless you want the
> in-place version, I'll build a new list — it's the safer default and the output has to be `n`
> long either way, so the asymptotic space is the same."

---

# 3. Clarifying Questions

- **May I modify `nums` in place, or does the caller still need the original values?** This is
  the only question with real consequences, and the answer changes which of the two solutions in
  this note is correct.
- **Must the returned list be a distinct object**, or is returning `nums` itself acceptable? Some
  callers check identity, most do not.
- **Can values be negative?** (They can: `-10^6` to `10^6`.) Confirming this out loud stops you
  from assuming a sorted output.
- **In a fixed-width language, what integer type should I use?** With `n = 1000` and
  `|nums[i]| ≤ 10^6`, the extreme total is `10^9`, which fits in a signed 32-bit int
  (max `2,147,483,647`) — but with only a factor of two to spare. If `n` grew to `10^5` the same
  values would overflow. Worth stating even though Python makes it moot.
- **Is this feeding something else?** If the real goal is answering many `sum(l..r)` queries, I
  would build the array with a leading zero instead (see section 20) — a different convention for
  the same object.

**Which constraints actually decide the algorithm:** almost none of them, and it is worth being
honest about that. `n ≤ 1000` means the `O(n²)` brute force does about 500,000 additions and
passes comfortably — the constraints do **not** force the linear solution. You still write the
linear one, because it is *shorter* and because writing the quadratic one signals that you did
not see the recurrence sitting in the problem statement. The value range matters only for
overflow talk in other languages, and the sign of the values matters for what you must not
assume.

---

# 4. What Should I Notice?

### The definition is already a recurrence

Write the definition twice, for `i` and for `i-1`:

```text
result[i]     = nums[0] + nums[1] + ... + nums[i-1] + nums[i]
result[i-1]   = nums[0] + nums[1] + ... + nums[i-1]
```

Everything but the last term is shared. Subtracting gives
`result[i] = result[i-1] + nums[i]`, with the base case `result[0] = nums[0]`.

That single line is the whole solution. The general habit worth taking from it: **when
consecutive outputs of a problem overlap in all but a constant number of terms, compute them
incrementally instead of independently.** The same reflex produces the sliding-window rolling
sum, the running maximum, and the difference array.

### The output has `n` entries, so `O(n)` is a floor, not a target

You must emit `n` numbers, so no algorithm can be sub-linear and `Θ(n)` output space is
unavoidable. This is one of the rare problems where you know the answer's complexity before you
have thought about the algorithm — which is exactly why the only remaining question is about
*constants* and *memory ownership*, not about asymptotics.

### Negative values mean the output is not sorted

`[5, -5, 5, -5]` produces `[5, 0, 5, 0]`. The running sum wanders. This kills three tempting
shortcuts: you cannot binary search the result, you cannot assume `result[i] >= result[i-1]`, and
you cannot use "the total only grows" to prune anything.

Store this observation — it is the reason a whole family of later problems needs a hash map
rather than a sliding window. Prefix sums of a **non-negative** array are sorted, which is what
makes two-pointer window shrinking valid; prefix sums of an array **with negatives** are not, and
that is precisely why *Subarray Sum Equals K* cannot be solved with a window.

### "Return the running sum" — the word *return*

The signature hands back a list. It does not say "modify `nums`". LeetCode accepts either, so the
statement leaves the mutation contract genuinely undecided, which makes it a fair thing to ask
about rather than a gotcha.

---

# 5. Brute-Force Approach

## Intuition

Take the definition completely literally. For each output index `i`, start a fresh total at zero
and add up `nums[0]` through `nums[i]`. No memory between iterations, no cleverness.

## Algorithm

1. Create an empty list `result`.
2. For `i` from `0` to `n - 1`:
3. &nbsp;&nbsp;Set `total = 0`.
4. &nbsp;&nbsp;For `j` from `0` to `i`: add `nums[j]` to `total`.
5. &nbsp;&nbsp;Append `total` to `result`.
6. Return `result`.

## Python Code

```python
from typing import List


class Solution:
    def runningSum(self, nums: List[int]) -> List[int]:
        n = len(nums)
        result = []

        for i in range(n):
            total = 0
            for j in range(i + 1):
                total += nums[j]
            result.append(total)

        return result
```

## Time Complexity

**O(n²).** The inner loop runs `i + 1` times for outer index `i`, so the total number of
additions is `1 + 2 + ... + n = n(n+1)/2`. At the maximum `n = 1000` that is `500,500`
additions — versus `1000` for the linear version, a constant-factor blow-up of about 500×.

## Space Complexity

**O(n)** for the returned list, **O(1)** auxiliary beyond it. Note that the brute force does not
waste any *space* — the entire inefficiency is in time.

## Why This Approach Is Too Slow / Not Ideal

The honest statement first: **at these constraints it is not too slow.** 500,000 Python-level
additions run in a few hundredths of a second and LeetCode accepts it. Saying "TLE" here would be
a lie, and interviewers notice when you assert a failure that would not happen.

The real objections are two:

1. **It recomputes a value it just produced.** Computing `result[i]` re-adds `nums[0..i-1]`,
   which is exactly `result[i-1]`, sitting in the output list one slot back, computed one
   iteration ago and then ignored. Counting per element: `nums[0]` is added `n` times, `nums[1]`
   is added `n-1` times, and generally `nums[k]` is added `n-k` times, where **once** would do.
2. **The pattern does not survive a size increase.** The immediate follow-up to this problem —
   answering many range-sum queries — comes with `n` up to `10^5`, where `n(n+1)/2` is `5×10^9`
   and the same code is hopeless. Writing the quadratic version here is choosing a habit that
   breaks the moment the problem stops being a warm-up.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Precisely one thing: **the prefix that was just computed.** The inner loop for output `i` walks
`nums[0..i]`; the inner loop for output `i-1` walked `nums[0..i-1]`. The second is a strict
prefix of the first — every addition except the last one is a repeat of work finished on the
previous iteration.

Quantified: `n(n+1)/2` additions are performed where `n` distinct sums are needed, and each of
those sums differs from its predecessor by a single term. The redundancy factor is about `n/2`.

## What information do I wish I had?

> "When I am about to produce output `i`, I wish I still had the sum I produced for output
> `i-1`."

Notice how small that wish is. It is not "I wish I had a lookup table", not "I wish I had a
sorted structure" — it is **one integer**, carried from the previous iteration to this one. Most
optimisations in array problems are exactly this modest, and recognising when the wish is small
is what stops you from over-engineering.

## What data structure or technique provides that?

A single accumulator variable, updated once per element. That is the entire technique, and its
name is the **prefix sum** (or *running total*, or *cumulative sum*).

There are two equivalent ways to hold the previous prefix, and they are worth distinguishing
because both appear in real code:

- **Keep it in a local variable.** `total += x; result.append(total)`. One register, no indexed
  reads.
- **Read it back out of the output.** `result[i] = result[i-1] + nums[i]`. No extra variable, but
  every step pays for an indexed load, and the loop must start at `i = 1` after seeding
  `result[0]`.

Both are `O(1)` per element. The local-variable form is marginally faster and has no seeding
special case, so it is the one to write.

## What complexity does that remove?

It removes the inner loop entirely. Work per output index drops from `Θ(i)` to `Θ(1)`, and the
total drops from `n(n+1)/2` additions to `n`:

**O(n²) → O(n).**

Space is unchanged — `Θ(n)` for the output either way, plus `O(1)` auxiliary. This is one of the
rare optimisations that costs nothing at all: no extra memory, no extra code, and the resulting
program is *shorter* than the one it replaces.

---

# 7. Optimal Approach

## Core Idea

Walk the array once, carrying a single `total`. At each element, add it to `total` and record the
new `total` as the next output.

## Why This Works

It is a direct evaluation of the recurrence `result[i] = result[i-1] + nums[i]` in index order,
so each value is available exactly when it is needed. Initialising `total = 0` makes the base
case fall out for free: the first iteration computes `0 + nums[0] = nums[0]`, which is precisely
`result[0]`, with no special-casing of index 0.

## Invariant

**After the iteration that consumes `nums[i]`, `total` equals `nums[0] + ... + nums[i]`, and
`result` holds exactly `i + 1` entries — the correct running sums for indices `0` through `i`, in
order.**

Two things follow immediately from that invariant. First, `len(result) == len(nums)` when the
loop ends, because exactly one append happens per element. Second, `result[-1]` is the sum of the
whole array, which is a handy free by-product (and the thing *Pivot Index* needs).

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty list `result`.
2. Set `total = 0`.
3. For each value `x` in `nums`, in order:
4. &nbsp;&nbsp;Add `x` to `total`.
5. &nbsp;&nbsp;Append the **updated** `total` to `result`.
6. Return `result`.

The only ordering that matters is steps 4 and 5: **add first, then append.** Appending before
adding records the previous prefix and shifts the entire output one position to the right —
`[1,2,3,4]` would come out as `[0,1,3,6]`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def runningSum(self, nums: List[int]) -> List[int]:
        result = []
        total = 0

        for x in nums:
            total += x
            result.append(total)

        return result
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop runs exactly `n` times. Each iteration does one integer addition and one
`list.append`. Appending to a Python list is `O(1)` **amortised**, not worst case: the list
occasionally outgrows its backing array and reallocates, copying the existing elements. Because
the capacity grows geometrically, the copies performed over `n` appends sum to `O(n)` total, so
the per-append average is `O(1)`. Total: `Θ(n)` with a constant of one addition per element.

If you want to avoid the amortisation argument entirely, preallocate with
`result = [0] * len(nums)` and assign by index; every step is then worst-case `O(1)`. It is not
faster in practice, but it is a cleaner thing to claim.

## Space Complexity

**O(n)** total, **O(1) auxiliary.** The returned list must hold `n` integers — that is required
*output*, not working memory, and no algorithm can avoid it. The only genuine scratch space is
`total` and the loop variable: two machine words, independent of `n`.

Being precise about the output/auxiliary split matters here, because it is what makes the
"in-place saves space" claim in section 21 much weaker than it first sounds.

---

# 11. Why Is This Optimal?

Yes, and the lower bound is unusually easy to defend from two directions at once.

**Reads.** Any correct algorithm must read every element. If it never looked at `nums[k]`, an
adversary could change `nums[k]` by one; every output from index `k` onwards would change, and
the algorithm — having produced its answer without reading that value — would be wrong on one of
the two inputs. So `Ω(n)` reads are necessary.

**Writes.** The output has `n` entries, all of which can differ, so `Ω(n)` writes are necessary
regardless of how the reads are done.

The algorithm performs exactly `n` reads, `n` additions and `n` writes, so it is `Θ(n)` and
within a small constant factor of the floor.

You can even pin the constant. Producing the final output alone means summing `n` numbers, and
each addition combines two quantities into one — reducing the count of unsummed terms by exactly
one — so at least `n - 1` additions are necessary. This algorithm performs `n` (the first being
the trivial `0 + nums[0]`). It is therefore within one addition of the information-theoretic
minimum, which is as close to "provably optimal" as an interview answer gets.

---

# 12. Correctness Reasoning

**By induction on the loop, using the section-7 invariant.**

*Base case.* Before the loop, `total = 0` and `result = []`. Vacuously, `result` holds the
correct running sums for the empty prefix.

*Inductive step.* Suppose that before the iteration consuming `nums[i]`, `total` equals
`nums[0] + ... + nums[i-1]` (which is `0` when `i = 0`, matching the empty sum) and `result` holds
the correct first `i` running sums. The iteration executes `total += nums[i]`, so afterwards
`total = nums[0] + ... + nums[i]`, which is the definition of `result[i]`. It then appends that
value, extending `result` to `i + 1` correct entries. The invariant is restored.

*Termination.* The loop is a bounded `for` over a finite list with no back-jumps or mutation of
the iterated sequence, so it performs exactly `n` iterations and stops.

*Conclusion.* On exit, `i = n - 1` was the last index processed, so `result` contains `n` correct
entries in order. The output length matches the input length because the append is unconditional
— there is no branch on the value of `x`, which is exactly what keeps zeros and negatives from
being skipped.

*No mutation.* `nums` is only read (`for x in nums`), never assigned into, so the caller's array
is untouched — a property the section-21 variant deliberately gives up.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element (minimum input) | `[5] → [5]` | A loop starting at index 1 that never writes index 0; an in-place form reading `nums[i-1]` at `i = 0`, which in Python silently wraps to `nums[-1]` | `total = 0` seeds the base case, and the loop runs once producing `0 + 5` |
| All negative | `[-1,-2,-3] → [-1,-3,-6]` | Assuming the running sum increases; reaching for `max()` or `abs()` | Plain accumulation; nothing clamps or compares |
| Running sum returns to zero | `[5,-5,5,-5] → [5,0,5,0]` | Treating a `0` prefix as "nothing to record" — e.g. `if total: result.append(total)` | The append is unconditional, so zeros are emitted like any other value |
| All zeros | `[0,0,0] → [0,0,0]` | The same truthiness bug, plus any code that filters falsy values | Same — unconditional append, `n` entries out for `n` in |
| Final total below an earlier prefix | `[10,-20,5] → [10,-10,-5]` | Code that tracks a running *maximum* instead of a running *sum* | The accumulator is never compared against anything |
| Caller reuses `nums` afterwards | any input | An in-place implementation silently overwrites the caller's data | This version allocates a fresh list and only reads `nums` |
| Maximum constraints | 1000 values of `10^6` → last entry `10^9` | 32-bit overflow in C++/Java once `n` or the value range grows; `10^9` fits, but barely | Python integers are arbitrary precision; in a fixed-width language declare the accumulator as 64-bit |

---

# 14. Dry Run the Optimal Solution

`nums = [3, 1, 2, 10, 1]` (the third official example).

| step | `x` | `total` before | `total` after | `result` after |
| ---- | --: | -------------: | ------------: | -------------- |
| 1 | 3 | 0 | 3 | `[3]` |
| 2 | 1 | 3 | 4 | `[3, 4]` |
| 3 | 2 | 4 | 6 | `[3, 4, 6]` |
| 4 | 10 | 6 | 16 | `[3, 4, 6, 16]` |
| 5 | 1 | 16 | 17 | `[3, 4, 6, 16, 17]` |

Five iterations, five appends, output length equals input length. Note step 1: `total` starts at
`0`, so the base case needs no special handling — and note that the value appended on each row is
the *post*-addition total, which is the ordering trap from section 8.

A second trace that exercises the sign behaviour, `nums = [5, -5, 5, -5]`:

| step | `x` | `total` before | `total` after | `result` after |
| ---- | --: | -------------: | ------------: | -------------- |
| 1 | 5 | 0 | 5 | `[5]` |
| 2 | -5 | 5 | 0 | `[5, 0]` |
| 3 | 5 | 0 | 5 | `[5, 0, 5]` |
| 4 | -5 | 5 | 0 | `[5, 0, 5, 0]` |

The output is neither sorted nor distinct, and a `0` appears twice — both facts that a
truthiness-based filter would destroy.

---

# 15. How I Would Explain This While Coding

> "Output `i` is output `i-1` plus `nums[i]` — the two prefixes overlap in everything except the
> last term — so I don't need nested loops. I'll keep one running total, start it at zero so
> index 0 needs no special case, and for each element add it to the total and push the total onto
> the result.
>
> The order matters: I add *then* append. If I appended first I'd be recording the prefix that
> ends one element earlier and the whole output would be shifted.
>
> I'm building a new list rather than writing back into `nums`, because I don't know whether the
> caller still wants their input. It doesn't cost anything asymptotically — I have to return `n`
> numbers regardless — so the only thing in-place would save is one allocation. If you'd prefer
> in-place I'll change it, it's a one-line loop starting at index 1.
>
> One pass, `O(n)` time, `O(1)` beyond the output. And since I have to touch every element and
> emit every element, `O(n)` is the floor."

---

# 16. How I Should Code It in an Interview

1. **Say the recurrence out loud before typing it**: `result[i] = result[i-1] + nums[i]`. That
   one sentence is the entire content of the problem, and stating it is what distinguishes
   "I know the answer" from "I recognised the title".
2. **Initialise `total = 0`, not `nums[0]`.** Seeding with `nums[0]` forces you to handle index 0
   separately and to guard `n == 1`. Zero is the identity for addition — let it do the work.
3. **Iterate over values, not indices** (`for x in nums`). You do not need `i` for anything, and
   not having it removes every opportunity for an off-by-one.
4. **Add before you append.** This is the one order-of-operations trap in the problem:
   `total += x` then `result.append(total)`. Reversed, `[1,2,3,4]` yields `[0,1,3,6]` — the right
   values, all shifted one slot.
5. **If you write the in-place variant instead, start the loop at index 1.** Starting at 0 makes
   the first iteration read `nums[-1]`, and in Python that does **not** raise — it silently wraps
   to the last element and produces a plausible-looking wrong answer. That is the nastiest
   failure available in this problem precisely because it does not crash.
6. **State your mutation contract as you write it.** One sentence — "I'm returning a new list so
   your input is untouched" — pre-empts the follow-up and shows you were thinking about the
   caller, not just the grader.
7. Do not reach for `itertools.accumulate` as your first answer. Mention it afterwards as what
   you would ship; write the loop in the interview so there is something to narrate.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3, 4]
Expected: [1, 3, 6, 10]
The happy path. Catches append-before-add, which produces [0, 1, 3, 6] -- correct values,
shifted by one position.
```

```text
nums = [5]
Expected: [5]
Minimum input. Catches a loop that starts at index 1 without seeding result[0], and catches
the in-place form's nums[-1] wraparound, which would return [10] instead of [5].
```

```text
nums = [-1, -2, -3]
Expected: [-1, -3, -6]
All negative. Catches any max()/abs() reasoning and any assumption that the output increases.
```

```text
nums = [5, -5, 5, -5]
Expected: [5, 0, 5, 0]
Zeros inside the output, produced from non-zero inputs. Catches a conditional append such as
`if total:` and any code that filters falsy values, which would return [5, 5] with the wrong
length.
```

```text
nums = [1, 2, 3, 4]  -- then inspect nums after the call
Expected: nums is still [1, 2, 3, 4]
Catches accidental in-place mutation when the contract was "return a new array". Also worth
running against the in-place variant with the opposite expectation.
```

---

# 18. Common Interview Mistakes

- **Appending before adding.** The single most common bug here; it produces a correctly-shaped
  array of the right values shifted one slot, which is easy to miss when eyeballing the output.
- **Starting the in-place loop at index 0**, so `nums[0] += nums[-1]` wraps to the last element.
  Python does not error on a negative index, so this yields a silently wrong answer.
- **Seeding `total = nums[0]` and then also adding `nums[0]` in the loop**, double-counting the
  first element.
- **Calling `sum(nums[:i+1])` inside a loop and claiming `O(n)`.** The slice allocates an `i`-length
  list and `sum` walks it, so each iteration is `Θ(i)` in both time and transient memory — this
  is the `O(n²)` brute force with extra garbage collection.
- **Writing the `O(n²)` version because `n ≤ 1000`.** It passes, and it still costs you the
  question — the interviewer is checking whether you saw the recurrence, not whether you can beat
  a time limit.
- **Mutating `nums` without saying so.** In an interview this reads as not having considered the
  caller; in production it is a real bug when the caller needs the original values afterwards.
- **Assuming the running sum is non-decreasing.** True only when every value is non-negative. The
  habit of checking that assumption is worth far more than this problem is.
- **Reaching straight for `itertools.accumulate`** and then being unable to write the loop when
  asked. Know both; lead with the loop.
- **In C++/Java: using a 32-bit accumulator.** Fine at these exact constraints (`10^9` fits) and
  broken the moment `n` or the value range grows. Use 64-bit by default.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix sums** — precompute cumulative aggregates in one pass so that later questions about
ranges become constant-time arithmetic. In this problem the prefix array *is* the answer; in most
problems it is the scaffolding.

## What clues should make me think of it?

- Output `i` depends on **all inputs up to `i`**, and consecutive outputs overlap in all but a
  constant number of terms.
- The brute force has an inner loop that **re-sums a range** you already summed.
- You are asked about **subarray sums**, **range queries**, **averages over windows**, or
  **"how many subarrays satisfy ..."**.
- The problem promises **many queries against a static array** — the classic sign that you should
  pay `O(n)` once to make each query `O(1)`.

## When should I NOT use this pattern?

- **When the array changes between queries.** A prefix-sum array is static: one update to
  `nums[k]` invalidates every prefix from `k` onward, costing `O(n)` to repair. With interleaved
  updates and queries you want a **Fenwick tree / BIT** or a segment tree, at `O(log n)` each.
- **When the aggregate has no inverse.** The trick works because `sum(l..r) = P[r+1] - P[l]` —
  subtraction *undoes* the prefix. That is available for sums, for XOR (its own inverse), and for
  products of guaranteed-non-zero values. It is **not** available for `max`, `min` or `gcd`; for
  those, use a sparse table or a segment tree instead of trying to subtract.
- **When you need exactly one range sum.** Building the whole prefix array is `O(n)` to answer a
  question that a direct loop answers in `O(r - l)`.
- **In fixed-width languages where the cumulative total overflows** even though individual
  elements do not. Prefix sums are the classic place `int` silently becomes wrong.

## Related pattern

The **difference array** is the exact inverse of this operation: to apply many range updates
cheaply, record `diff[l] += v` and `diff[r+1] -= v`, then take one running sum at the end to
materialise the final array — `O(1)` per update instead of `O(r - l)`. Anything you can do with
prefix sums in one dimension extends to **2D prefix sums** via inclusion–exclusion, and
*Product of Array Except Self* (problem 031 in this list) is the same idea with multiplication
and a suffix pass added.

---

# 20. Interview Follow-Ups

This is the section that makes the problem worth doing. Every follow-up below is a real LeetCode
problem that starts by building the array you just built.

**"Now answer many queries of the form `sumRange(l, r)`."** — *Range Sum Query – Immutable
(LC 303)*.
Build the prefix array with a **leading zero**: `P[0] = 0` and `P[i+1] = P[i] + nums[i]`, so `P`
has length `n + 1`. Then `sum(l..r) = P[r+1] - P[l]` with no special case for `l = 0`. This
sentinel convention is the single most useful upgrade to the version in this problem — the
`l = 0` branch is where almost everyone's first attempt breaks. Cost: `O(n)` once, then `O(1)`
per query.

**"Count the subarrays whose sum equals `k`."** — *Subarray Sum Equals K (LC 560)*.
A subarray `(i..j)` sums to `k` exactly when `P[j+1] - P[i] = k`, i.e. `P[i] = P[j+1] - k`. So
scan once, maintaining a hash map from prefix value → how many times it has occurred, and at each
step add the count of `P - k`. `O(n)` time.
Now the payoff from section 4: **a sliding window cannot solve this** when negatives are allowed,
because shrinking a window is only valid if removing an element can never increase the sum — that
is, only when the prefix sums are monotonic. Negatives break the monotonicity, and the hash map
is what replaces it.

**"Find the longest subarray summing to `k`."**
Same machinery, but store the **first** index at which each prefix value appeared, so that
subtracting indices gives the longest rather than an arbitrary interval.

**"Do it in two dimensions."** — *Range Sum Query 2D (LC 304)*.
`P[r][c]` = sum of the rectangle from the origin to `(r-1, c-1)`. Any rectangle then comes from
inclusion–exclusion:
`P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]` — four lookups, `O(1)` per query.

**"I need range *updates*, not range queries."** — *Corporate Flight Bookings (LC 1109)*,
*Range Addition (LC 370)*.
Flip the pattern: keep a difference array, apply `diff[l] += v` / `diff[r+1] -= v` per update in
`O(1)`, then run exactly the loop from this problem once at the end to turn the differences back
into values.

**"The array gets updated between queries."**
Prefix sums are the wrong tool — one update costs `O(n)` to repair. Use a Fenwick tree: `O(log n)`
point update, `O(log n)` prefix query, and it is essentially a prefix-sum array with the
partial sums arranged in a tree so that updates touch only `log n` of them.

**"Find the index where the left sum equals the right sum."** — *Pivot Index (LC 724)*.
Take `total = result[-1]` from this very problem, then sweep: at index `i` the left sum is
`result[i] - nums[i]` and the right sum is `total - result[i]`. One extra pass, `O(1)` memory.

**"What if the values stream in and you cannot store them?"**
The running total is already `O(1)` memory — this loop *is* the streaming algorithm. What you
lose is random access to earlier prefixes, which is exactly what the LC 560 hash map needs, so
subarray-sum queries become impossible without storage.

---

# 21. Alternative Optimal Approach

**In-place accumulation**, when the caller has told you the input is theirs to lose.

```python
from typing import List


class Solution:
    def runningSum(self, nums: List[int]) -> List[int]:
        for i in range(1, len(nums)):
            nums[i] += nums[i - 1]
        return nums
```

- Time: **O(n)** — `n - 1` additions, one fewer than the accumulator version, since index 0 is
  already correct and needs no work at all.
- Space: **O(1)** total, because the output *is* the input. No new list is allocated.
- Handles `n = 1` correctly for free: `range(1, 1)` is empty and the untouched single element is
  already its own running sum.

**How much does in-place actually save?** Less than it looks. The returned array is `n` long in
both versions, so the asymptotic total space is `Θ(n)` either way — the in-place version saves
*one allocation and one copy*, a constant factor, not a complexity class. Which one is correct
depends entirely on ownership:

| | New array (section 9) | In place (here) |
| --- | --- | --- |
| Caller's `nums` afterwards | unchanged | destroyed |
| Allocations | one list of size `n` | none |
| Auxiliary space | `O(1)` plus the `O(n)` output | `O(1)`, no output allocation |
| Safe if `nums` is shared / reused | yes | no |
| Loop starts at | index 0, `total = 0` | index **1** — starting at 0 reads `nums[-1]` |

Default to the new array unless told otherwise: destroying a caller's data to save one allocation
is a bad trade, and the version that cannot corrupt anything is the one you want to have written
when the requirements change.

**And the one-liner**, for completeness: `list(itertools.accumulate(nums))` is exactly this
algorithm implemented in C, and is what you would write in production. It also generalises —
`accumulate(nums, func)` gives running products, running maxima, or any associative fold. Say
this *after* writing the loop, never instead of it; an interviewer cannot grade a library call.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix sum — one running accumulator
**Brute Force:** For each `i`, re-add `nums[0..i]` from scratch with a nested loop
**Brute Time:** O(n²) — `n(n+1)/2` additions (500,500 at `n = 1000`; it does pass here)
**Bottleneck:** Every prefix re-derives the prefix computed on the previous iteration
**Key Insight:** `result[i] = result[i-1] + nums[i]` — consecutive outputs differ by one term, so
carry a single integer instead of recomputing
**Optimal Algorithm:** `total = 0`; for each `x`: `total += x`, then append `total`
**Optimal Time:** O(n), one addition per element
**Optimal Space:** O(n) output, O(1) auxiliary
**Invariant:** After consuming `nums[i]`, `total == sum(nums[0..i])` and `result` holds exactly
`i + 1` correct entries
**Main Edge Case:** Negatives and zeros in the output (`[5,-5,5,-5] → [5,0,5,0]`) — the result is
not sorted and must not be filtered on truthiness
**Main Coding Trap:** Add **then** append (appending first shifts the whole output); in the
in-place form, start the loop at index **1** or `nums[-1]` silently wraps

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title, by LeetCode slug (`running-sum-of-1d-array`), by problem number
(1480) and by normalised filename returned nothing.

If an implementation shows up later, the three things to check are: (a) does it add before it
appends, or is the output shifted by one; (b) if it accumulates in place, does the loop start at
index 1 rather than 0 (index 0 reads `nums[-1]` without raising); and (c) does it mutate `nums`,
and is that documented — the file should say which contract it is implementing rather than
leaving the caller to find out.

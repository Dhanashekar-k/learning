# Maximum Sum Circular Subarray

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/maximum-sum-circular-subarray
**Topics:** Array, Divide and Conquer, Dynamic Programming, Queue, Monotonic Queue
**Main Pattern:** Kadane twice (max and min) plus complementation to handle the wrap
**CSV Position:** 61
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` that is to be read as a **circle**: after index `n - 1`
comes index `0` again. We must find the largest possible sum of a **non-empty** run of
consecutive elements on that circle, and return that sum.

The details that actually change the code:

- **Non-empty.** This is the load-bearing word in the whole problem. Without it the answer would
  simply be `max(0, best)` and there would be no special case. With it, "take nothing, score
  zero" is illegal, and that is exactly what breaks the natural formula on all-negative input.
- **Each element of the buffer at most once.** The run may not lap the circle. Formally, the
  chosen index set has size at most `n`. You cannot go around twice to collect a positive total
  repeatedly.
- **Consecutive on the circle.** So a valid selection is either an ordinary contiguous block
  `nums[i..j]`, or a suffix `nums[i..n-1]` glued to a prefix `nums[0..j]`.
- Values may be **negative**, zero, or positive. That is why Kadane is needed at all, and why
  the whole array might not be the best choice.
- Constraints: `1 <= n <= 3·10^4`, `-3·10^4 <= nums[i] <= 3·10^4`.

What makes it hard is that there are two structurally different shapes of answer, and the
technique that handles the first (Kadane) is blind to the second. Bolting on a special case for
the wrap without a clean reduction is where most attempts fall apart — and the reduction, once
you find it, has a hole in it that the "non-empty" requirement punches.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it and draw the circle. Immediately observe that a valid selection is one of exactly
   two shapes.
2. Say the word "non-empty" out loud and note that you expect it to matter.
3. Name the non-wrapping case as *Maximum Subarray*, which you already know is Kadane in `O(n)`.
4. Say you will look for a way to turn the wrapping case into the non-wrapping one, rather than
   inventing a second algorithm.
5. Only then write code.

Something you could actually say:

> "The array is a circle, so any candidate is a run of at most `n` consecutive positions. If I
> cut the circle between index `n − 1` and index `0`, every candidate either avoids that cut —
> in which case it's an ordinary subarray and plain Kadane finds the best one — or it crosses
> the cut, in which case it's a suffix plus a prefix.
>
> For the second shape, here's the thing I want to check: if my chosen arc crosses the cut, then
> the arc I *didn't* choose does not cross it. So the elements I leave out form an ordinary
> contiguous block. That means maximising a wrapping sum is the same as minimising an ordinary
> subarray sum and subtracting it from the total. Minimum subarray is Kadane with the
> comparisons flipped, so I get both cases from one pass.
>
> The thing I want to be careful about is that the problem says non-empty. If the minimum
> subarray turns out to be the whole array, then the 'complement' is empty, and my formula would
> report a sum of zero for a selection that isn't allowed. I'll need to check when that can
> happen."

Saying that last paragraph before you write the code is the difference between a clean pass and
a debugging session on the all-negative test case.

---

# 3. Clarifying Questions

- **Must the subarray be non-empty?** The statement says yes, and confirming it out loud sets up
  the special case rather than discovering it later.
- Can an element be used twice — that is, can the run go around more than once? (No, and it is
  worth noting *why* that restriction has to exist: with a positive total, unlimited laps would
  make the answer unbounded.)
- Can all values be negative? (Yes — Example 3 is `[-3,-2,-3]`.)
- Do you want the sum, or also the starting and ending indices?
- Is `n = 1` a legal input?
- Am I allowed to modify or allocate a copy of `nums`? (Relevant only for the doubled-array
  variant in section 21.)

**Which constraints actually decide the algorithm.** `n <= 3·10^4` is the deciding number: the
straightforward `O(n²)` enumeration is `9·10^8` additions, which in CPython is on the order of
ten minutes — not "a bit slow", genuinely out. That forces `O(n)` or `O(n log n)`. The value
range being **negative on both sides** is what rules out simpler ideas like "take everything
except the smallest element" and is the reason Kadane exists at all. Finally,
`|sum| <= 3·10^4 · 3·10^4 = 9·10^8` fits in a signed 32-bit integer, and even the prefix sums of
a doubled array reach only `1.8·10^9`, still below `2^31 − 1 ≈ 2.147·10^9` — so there is no
overflow here, though the headroom is under a factor of 2 and in Java I would still use `long`.

---

# 4. What Should I Notice?

### "Circular" means exactly two shapes of answer, not infinitely many

Cut the circle at the seam between index `n - 1` and index `0`. Every candidate either avoids
that seam or crosses it. If it avoids it, its index set is an ordinary interval `[i, j]` with
`i <= j`. If it crosses it, it must contain both `n - 1` and `0`, so it is a suffix plus a
prefix. There is no third shape. That immediately turns "solve a circular problem" into "solve
two linear problems and take the max", which is the standard move for anything circular — the
same reduction that makes *House Robber II* work.

### Case 1 is a problem I have already solved

"Maximum sum of a non-empty contiguous subarray" is *Maximum Subarray* (problem 18 in this
list), and Kadane solves it in `O(n)` time and `O(1)` space. So half the problem costs nothing
new. Recognising that immediately is worth saying, because it focuses all the remaining effort
on the wrap.

### The complement of a wrapping arc is a non-wrapping arc

This is the observation the whole solution hangs on, and it is purely geometric. On a circle,
choosing an arc also chooses its complementary arc. If the arc you take crosses the seam, then
the seam is *inside* your arc, so it is not inside the complement — the complement is an
uncut, ordinary block. Therefore

```text
max over wrapping arcs of sum   =   total − (min over ordinary blocks of sum)
```

Maximising one side is minimising the other. And "minimum sum contiguous subarray" is Kadane
with every `max` swapped for `min` — the same algorithm, no new technique to learn. This is the
kind of observation to look for whenever an objective and its complement both live in the same
family: optimise whichever side is easier.

### "Non-empty" is not decoration — it is where the bug lives

The complement identity has a precondition: the complement must be non-empty, i.e. the wrapping
arc must be a *proper* arc. If the minimum ordinary block turns out to be the whole array, its
"complement" is the empty selection with sum 0 — a value the formula will happily report and the
problem forbids. Anticipating this before coding is the difference between a clean solve and a
wrong answer on `[-3,-2,-3]`.

### The value range is symmetric around zero

Negative values on both sides mean there is no monotonicity to exploit, no prefix-sum-is-
increasing argument, and no "just take everything" shortcut. It also means the answer itself can
be negative, which is a good reminder not to initialise any running maximum to `0`.

---

# 5. Brute-Force Approach

## Intuition

A candidate is fully described by a starting index and a length. There are `n` starting indices
and `n` legal lengths (1 through `n`, since we may not lap). Enumerate all `n²` of them, sum
each, keep the best. Use modular indexing so the wrap needs no special handling at all, and
extend the running sum by one element as the length grows rather than re-summing from scratch.

## Algorithm

1. Initialise `best` to `nums[0]` — never to `0`, since the answer may be negative.
2. For each `start` in `0 … n-1`:
   - Set `running = 0`.
   - For each `length` in `1 … n`:
     - Add `nums[(start + length - 1) % n]` to `running`.
     - Update `best` with `running`.
3. Return `best`.

## Python Code

```python
from typing import List


class BruteForceSolution:
    def maxSubarraySumCircular(self, nums: List[int]) -> int:
        n = len(nums)
        best = nums[0]

        for start in range(n):
            running = 0
            for length in range(1, n + 1):
                running += nums[(start + length - 1) % n]
                best = max(best, running)

        return best
```

## Time Complexity

The outer loop runs `n` times and the inner loop runs `n` times, so the body executes exactly
`n²` times. Each execution is one modulo, one array read, one addition and one comparison — all
`O(1)`. So the total is **`Θ(n²)`**, and it is a tight `Θ`, not just an `O`: the loops have fixed
bounds and there is no early exit.

At `n = 3·10^4` that is `9·10^8` iterations of a Python inner loop. Benchmarking Python at
roughly `10^7` such iterations per second puts this at about a minute and a half — and that is
generous. Even a C++ version at `10^9` simple operations per second would be around one second,
which is borderline against a typical limit.

Worth naming the version that is even worse: if you recompute each candidate's sum from scratch
with `sum(...)` instead of extending the running total, you get `Θ(n³) = 2.7·10^13`, which is
not a computation. The incremental running sum is already an optimisation — noticing that is a
small but real signal that you are thinking about where the work goes.

## Space Complexity

**`O(1)`** auxiliary — four scalars. Nothing is allocated per iteration and `nums` is not
copied.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **every element is added into roughly `n` different running sums.** The
block `nums[3..900]` is summed once while scanning from start 3, and then `nums[4..900]` is
summed independently from start 4 even though it differs from the first by exactly one term.
Nothing learned at start `i` is carried to start `i + 1`.

Look at it from the other end and the waste is even sharper. Fix an ending position `j`. The
enumeration computes the sums of *all* subarrays ending at `j`, one per start, and then throws
away everything but their contribution to the running maximum. But those sums are related by a
single recurrence: the best subarray ending at `j` either extends the best one ending at
`j - 1`, or starts fresh at `j`. The enumeration rediscovers, in `O(n)` work per ending
position, something that one comparison could have told it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct redundancies, and they map onto the two halves of the final solution.

**Redundancy 1 — overlapping sums.** For a fixed ending index `j`, the brute force computes the
sums of the `n` different subarrays that end at `j`, each essentially from scratch. Those `n`
numbers are not independent: writing `S(i, j)` for the sum of `nums[i..j]`, we have
`S(i, j) = S(i, j-1) + nums[j]`. So the whole column of sums ending at `j` is the column ending
at `j - 1` shifted by one addition. The enumeration spends `O(n)` per column recovering
information that a single number could summarise.

**Redundancy 2 — the wrap is enumerated as if it were a new problem.** The modular indexing is
elegant, but it means every wrapping candidate is summed element by element, with no
acknowledgement that it is just "everything except some middle block". Each wrapping candidate's
sum and its complement's sum are two ways of describing the same partition, and the brute force
computes both, separately, for every partition.

## What information do I wish I had?

**Wish 1:** *"For each ending index `j`, I wish I knew the largest sum of any subarray that ends
exactly at `j` — in `O(1)` from the answer for `j - 1`."*

If I had that, the best non-wrapping subarray is just the max over `j` of that quantity, and the
whole inner loop disappears.

**Wish 2:** *"For the wrapping case, I wish I could describe a wrapping arc without ever
touching it — using only quantities I can compute with the tool from Wish 1."*

Wish 2 is granted by the complement observation from section 4. A wrapping arc `T` and the block
`C` it leaves behind partition the array, so `sum(T) + sum(C) = total`. Since `C` is an ordinary
non-wrapping block, and I can find the *minimum* ordinary block sum with the same machinery as
the maximum, I get

```text
best wrapping sum = total − (minimum ordinary block sum)
```

without ever enumerating a wrapping arc.

## What data structure or technique provides that?

**Kadane's algorithm, run twice in a single pass — once maximising, once minimising — plus the
running total.**

Kadane grants Wish 1 with one recurrence. Let `best_ending_here` be the largest sum of a
subarray ending at the current index. When we move to element `x`, the best subarray ending at
`x` either extends the previous one or begins at `x`:

```text
best_ending_here = max(best_ending_here + x, x)
```

That is `O(1)` per element and it collapses the entire inner loop into one comparison. Mirroring
it with `min` gives the smallest sum of a subarray ending here, which is exactly what Wish 2
needs. Both recurrences read the same `x`, so they run in the same loop, and the running `total`
comes along for free.

No data structure at all is required — three running scalars and a total. That is worth pointing
out, because the "obvious" alternative for the wrap (double the array and slide a length-capped
window) does need a monotonic deque and `O(n)` memory. See section 21.

## What complexity does that remove?

It removes the inner loop entirely:

```text
Θ(n²) additions  →  Θ(n)
O(1) space       →  O(1) space   (unchanged)
```

At `n = 3·10^4` that is `9·10^8` operations down to about `3·10^4` loop iterations — a factor of
30,000, and it turns a ninety-second computation into a few milliseconds.

**But the reduction comes with a debt.** The complement identity assumed the complement is
non-empty. Before shipping, we have to work out exactly when it isn't and what to do then —
which is section 12, and which is the part of this problem that separates people who derived the
solution from people who remembered it.

---

# 7. Optimal Approach

## Core Idea

One pass computes three things: the total, the maximum non-wrapping subarray sum
(`best_sum`), and the minimum non-wrapping subarray sum (`worst_sum`). Then:

```text
if best_sum < 0:                 # every element is negative
    answer = best_sum
else:
    answer = max(best_sum, total − worst_sum)
```

The first branch of the `max` covers non-wrapping answers; the second covers wrapping ones. The
guard removes the one illegal candidate the formula can manufacture.

## Why This Works

Three claims, each proved fully in section 12:

1. **Every candidate is non-wrapping or wrapping, and nothing else.** Cutting the circle at the
   seam gives exactly these two classes.
2. **Wrapping candidates are exactly the complements of non-wrapping blocks.** If an arc crosses
   the seam, the arc it leaves behind does not — so `sum(wrap) = total − sum(some ordinary
   block)`, and maximising the left side is minimising the right.
3. **The only way the formula can lie is by proposing the empty selection, and that happens
   exactly when every element is negative.** `total − worst_sum` is illegal precisely when the
   minimising block is the entire array, in which case the formula's value is `0`; and `0` can
   only exceed the true answer when the true answer is negative, which happens if and only if
   every element is negative, which is detected by `best_sum < 0`.

## Invariant

**After processing the first `k` elements:**

- `total` is the sum of `nums[0..k-1]`.
- `best_ending_here` is the maximum sum over all **non-empty** subarrays ending exactly at index
  `k - 1`.
- `worst_ending_here` is the minimum sum over all non-empty subarrays ending exactly at index
  `k - 1`.
- `best_sum` is the maximum, and `worst_sum` the minimum, over all non-empty subarrays contained
  in `nums[0..k-1]` — that is, over every ending position seen so far.

The "non-empty" qualifier in the first two lines is enforced by the initialisation:
`best_ending_here` starts at `0` and the first update computes `max(0 + x, x) = x`, so the very
first quantity considered is the single element `nums[0]`, never the empty subarray. The same
holds for the minimum. Seeding `best_sum` and `worst_sum` with `nums[0]` rather than `0` keeps
that guarantee at the outer level too.

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `total = 0`, `best_ending_here = 0`, `worst_ending_here = 0`, and both
   `best_sum` and `worst_sum` to `nums[0]`.
2. For each element `x` of `nums`:
   - `total += x`.
   - `best_ending_here = max(best_ending_here + x, x)` — extend the previous best run, or start
     a new run at `x`, whichever is larger.
   - `best_sum = max(best_sum, best_ending_here)`.
   - `worst_ending_here = min(worst_ending_here + x, x)` — the mirror image.
   - `worst_sum = min(worst_sum, worst_ending_here)`.
3. **After the loop finishes** (the formula needs the *full* total, so this cannot go inside):
   if `best_sum < 0`, every element is negative; return `best_sum`, which is then the largest
   single element.
4. Otherwise return `max(best_sum, total - worst_sum)`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def maxSubarraySumCircular(self, nums: List[int]) -> int:
        total = 0
        best_ending_here = 0
        worst_ending_here = 0
        best_sum = nums[0]
        worst_sum = nums[0]

        for x in nums:
            total += x

            # Kadane for the maximum non-wrapping subarray.
            best_ending_here = max(best_ending_here + x, x)
            best_sum = max(best_sum, best_ending_here)

            # Kadane with the signs flipped: minimum non-wrapping subarray.
            worst_ending_here = min(worst_ending_here + x, x)
            worst_sum = min(worst_sum, worst_ending_here)

        # If every element is negative, the minimum subarray is the whole
        # array, so total - worst_sum is 0 - the empty subarray, which is
        # not allowed. Fall back to the best single element.
        if best_sum < 0:
            return best_sum

        return max(best_sum, total - worst_sum)
```

---

# 10. Optimal Complexity

## Time Complexity

**`Θ(n)`.**

Derived by counting: the loop body runs exactly once per element — `n` iterations, no nesting, no
early exit, no back-tracking. Each iteration performs one addition into `total`, two additions,
two `max` calls and two `min` calls, all on machine-sized integers: a fixed constant of work
independent of `n` and independent of the values. After the loop there is one comparison, one
subtraction and one `max`. So the total is `c·n + O(1)` with a small constant `c`, i.e. `Θ(n)`.
Each element is read exactly once.

At `n = 3·10^4` this is 30,000 iterations — microseconds. The verification script asserts a full
`3·10^4`-element run completes in well under a second, alongside the `9·10^8`-operation brute
force which is why the brute force is not run at that size at all.

## Space Complexity

**`O(1)` auxiliary.** Five integer variables, and that is the complete list: `total`,
`best_ending_here`, `worst_ending_here`, `best_sum`, `worst_sum`. No array is allocated, `nums`
is not copied or doubled, and there is no recursion. This is a genuine advantage over the
deque-based alternative in section 21, which needs `O(n)` for the doubled prefix sums and the
window.

The returned integer is `O(1)` as well; there is no output-size term to worry about.

---

# 11. Why Is This Optimal?

**Yes, on both axes, and each half has an argument.**

**Time.** Any correct algorithm must read every element. Suppose one produced the right answer
without reading `nums[k]`. Run it on two inputs that agree everywhere except at position `k`,
where one holds `+3·10^4` and the other `−3·10^4`, with the remaining `n − 1` elements all zero.
The first input's answer is `3·10^4` (the single element `k`); the second's is `0` if `n >= 2`
(any single zero) and `−3·10^4` if `n = 1`. Either way the answers differ, yet the algorithm
never inspected the only cell that differs, so it returns the same number for both —
contradiction. Hence `Ω(n)` reads are necessary and our `Θ(n)` algorithm is optimal up to
constant factors.

**Space.** `O(1)` auxiliary space cannot be improved on, since some constant amount of working
storage is unavoidable. Note this is a strictly stronger position than the alternative solutions:
the doubled-array deque method and any prefix-sum-array method are also `Θ(n)` in time but pay
`Θ(n)` in space.

The honest caveat is about *generality* rather than optimality. This algorithm is optimal for
exactly the question asked. It does not extend to "maximum circular subarray of length at most
`k`", because the complement of a length-capped arc is not itself length-capped — the deque
method does extend, and that is the reason to know it.

---

# 12. Correctness Reasoning

This is the section the problem is really about. Four steps.

### Step 1 — Every candidate has exactly one of two shapes

A candidate is a start `s ∈ [0, n-1]` and a length `L ∈ [1, n]`, occupying indices
`s, s+1, …, s+L-1` taken modulo `n`. Say it **wraps** if `s + L - 1 >= n`.

- If it does not wrap, its index set is the ordinary interval `[s, s+L-1]` with
  `s + L - 1 <= n - 1`. It is precisely a non-wrapping subarray.
- If it does wrap, the index set is `{s, …, n-1} ∪ {0, …, s+L-1-n}`. It contains both `n - 1`
  and `0`.

No candidate is in both classes and none is outside them, so the maximum over all candidates is
the larger of the two class maxima.

### Step 2 — A wrapping arc's complement is a non-wrapping subarray

Let `T` be a wrapping candidate with `L < n` (the case `L = n` is handled in Step 3). Write
`e = s + L - 1 - n`, the last index taken from the prefix; wrapping with `L < n` means
`0 <= e < s - 1 <= n - 2`. The complement is

```text
C = {0, 1, …, n-1} \ T = {e+1, e+2, …, s-1}
```

Three facts about `C`, and each one matters:

- **`C` is contiguous** — it is the single index range `[e+1, s-1]`.
- **`C` is non-empty** — because `|C| = n - L >= 1` exactly when `L < n`.
- **`C` does not wrap** — indeed it contains neither `0` nor `n - 1`, since both of those belong
  to `T`. Geometrically: the seam lies inside `T`, so it cannot also lie inside the complement.

Therefore `C` is a legal non-empty non-wrapping subarray, so `sum(C) >= worst_sum` by definition
of `worst_sum`, and

```text
sum(T) = total − sum(C) <= total − worst_sum
```

So no wrapping candidate with `L < n` exceeds `total − worst_sum`.

### Step 3 — The full-array candidate is already covered

If `L = n`, the candidate is the whole circle and its sum is `total`. But the whole array is also
an ordinary non-wrapping subarray `nums[0..n-1]`, so `best_sum >= total` by definition. The
`max` picks it up through the non-wrapping branch and we never need the complement identity for
it. (This is why Step 2 was allowed to assume `L < n`.)

Combining Steps 1–3: **the true answer is at most `max(best_sum, total − worst_sum)`.** The
formula never underestimates.

### Step 4 — When can the formula overestimate, and why the guard is exactly right

Now the other direction. Is every value the formula can produce actually achievable?

- `best_sum` is by definition the sum of a real non-empty non-wrapping subarray. Always legal.
- `total − worst_sum`: let `M` be a minimising non-empty non-wrapping subarray, so
  `sum(M) = worst_sum`.
  - **If `M` is a proper subarray** (`M` is not all of `nums`), its complement is a non-empty set
    of consecutive positions on the circle — possibly wrapping, possibly not, and either is a
    legal candidate — with sum `total − worst_sum`. Achievable. (Note this includes the harmless
    case where `M` is a prefix or a suffix, so that the complement does *not* wrap: for
    `[-2, 5, -1]`, `M = [-2]`, and `total − worst_sum = 2 − (−2) = 4`, realised by the ordinary
    subarray `[5, -1]`. The formula attributes it to the "wrapping" branch, but the value is
    real, so nothing breaks.)
  - **If `M` is the whole array**, its complement is empty and `total − worst_sum = 0`. The empty
    selection is forbidden, so this value may not be achievable at all. **This is the only hole.**

So the formula can overstate the answer only by proposing the value `0` when nothing achieves it.
And `0` overstates the true answer only when the true answer is negative — that is, when **every
non-empty subarray has a negative sum**, which is the same as **every element being negative**
(a single-element subarray is always available, so one non-negative element would give a
non-negative candidate; and conversely if all elements are negative every sum of them is).

"Every element is negative" is detected exactly by `best_sum < 0`:

- If some `nums[i] >= 0`, then the subarray `[nums[i]]` gives `best_sum >= 0`.
- If every `nums[i] < 0`, every subarray sum is negative, so `best_sum < 0`.

And in that case the answer is simply the largest single element — extending any run with another
negative number only makes it smaller — which is precisely what Kadane's `best_sum` computes.

**Therefore:** when `best_sum >= 0`, the true answer is at least `best_sum >= 0`, so the spurious
`0` can never win the `max` and the formula is safe. When `best_sum < 0`, we bypass the formula
entirely and return `best_sum`. Every case is covered and nothing correct is discarded.

### The concrete failure, for the record

`nums = [-3, -2, -3]`. Then `best_sum = −2`, `total = −8`, and `worst_sum = −8` (the minimising
subarray is the whole array). The unguarded formula gives `max(−2, −8 − (−8)) = max(−2, 0) = 0`
— the empty subarray, which is illegal. The correct answer is `−2`. The verification script
asserts that the unguarded version returns `0` here and that the guarded one returns `−2`.

### Why the guard must test `best_sum`, not `total`

A tempting shortcut is `if total < 0: return best_sum`. It is wrong. For `nums = [3, -9, 3]` the
total is `−3 < 0`, so that guard returns `best_sum = 3` — but the true answer is `6`, achieved by
the wrapping arc `[3, 3]` (`total − worst_sum = −3 − (−9) = 6`). Verified in the script. A
negative total says nothing about whether a *wrapping* answer beats a non-wrapping one.

(An equivalent correct guard is `if worst_sum == total`, which tests the empty-complement
condition directly. It passes 600 randomised differential cases in the verification script, but
it is more fragile to read and does not generalise, so `best_sum < 0` is the formulation to
learn.)

### Termination

A single bounded `for` loop over `n` elements with no back-jumps, followed by straight-line
arithmetic.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| All elements negative | `[-3,-2,-3]` → `-2` | The unguarded formula returns `0`, i.e. the forbidden empty subarray | `best_sum = -2 < 0`, so the guard fires and returns the largest single element |
| `n = 1`, negative | `[-5]` → `-5` | Initialising a running maximum to `0`, or the wrap formula giving `-5 - (-5) = 0` | `best_sum` is seeded from `nums[0]`, and the guard catches the negative case |
| Negative total but a wrapping answer | `[3,-9,3]` → `6` | Guarding on `total < 0` instead of `best_sum < 0`, which returns `3` | The guard tests `best_sum = 3 >= 0`, so the wrap branch stays live: `-3 - (-9) = 6` |
| All positive | `[1,2,3,4]` → `10` | Using only the wrap formula, which gives `10 - 1 = 9` | `best_sum = 10` (the whole array is a legal non-wrapping subarray) wins the `max` |
| Answer does not wrap | `[1,-2,3,-2]` → `3` | Assuming a circular problem must have a wrapping answer | `best_sum = 3` beats `total - worst_sum = 0 - (-2) = 2` |
| Answer wraps | `[5,-3,5]` → `10` | Running plain Kadane and stopping, which gives `7` | `total - worst_sum = 7 - (-3) = 10` beats `best_sum = 7` |
| Zeros mixed with negatives | `[-1,0,-1]` → `0` | An over-eager guard such as "if the total is negative" or "if no element is positive" | `best_sum = 0` is not `< 0`, so no guard; the formula gives `max(0, -2 - (-2)) = 0` |
| Minimum block touches an end | `[-2,5,-1]` → `5` | Believing `total - worst_sum` must denote a *wrapping* arc, and adding a bogus correction | Its complement `[5,-1]` is an ordinary subarray summing to 4 — a real, legal value, just not the winner |
| Maximum size | `n = 3·10^4` | `O(n²)` enumeration times out; int overflow in fixed-width languages | One pass of 30,000 iterations; `|sum| <= 9·10^8` fits in int32 with room, though `long` is safer in Java |

---

# 14. Dry Run the Optimal Solution

**Trace 1 — the wrapping case.** `nums = [5, -3, 5]`, expected `10`.

| i | x | `total` | `best_ending_here` | `best_sum` | `worst_ending_here` | `worst_sum` |
| - | -: | ------: | -----------------: | ---------: | ------------------: | ----------: |
| — | — | 0 | 0 | 5 (seed) | 0 | 5 (seed) |
| 0 | 5 | 5 | `max(0+5, 5) = 5` | 5 | `min(0+5, 5) = 5` | 5 |
| 1 | −3 | 2 | `max(5-3, -3) = 2` | 5 | `min(5-3, -3) = -3` | −3 |
| 2 | 5 | 7 | `max(2+5, 5) = 7` | 7 | `min(-3+5, 5) = 2` | −3 |

`best_sum = 7` is not negative, so no guard. Answer `= max(7, 7 − (−3)) = max(7, 10) = 10`.

Reading it back: `best_sum = 7` is the whole array `[5, -3, 5]`. `worst_sum = -3` is the block
`[-3]`, and removing it from the circle leaves the arc `{2, 0}` — i.e. `5` then `5` across the
seam — worth `10`. The complement identity in action.

**Trace 2 — the guard.** `nums = [-3, -2, -3]`, expected `-2`.

| i | x | `total` | `best_ending_here` | `best_sum` | `worst_ending_here` | `worst_sum` |
| - | -: | ------: | -----------------: | ---------: | ------------------: | ----------: |
| 0 | −3 | −3 | `max(0-3, -3) = -3` | −3 | `min(0-3, -3) = -3` | −3 |
| 1 | −2 | −5 | `max(-3-2, -2) = -2` | −2 | `min(-3-2, -2) = -5` | −5 |
| 2 | −3 | −8 | `max(-2-3, -3) = -3` | −2 | `min(-5-3, -3) = -8` | −8 |

`best_sum = -2 < 0`, so the guard fires and we return `−2`. Note what would have happened
otherwise: `worst_sum = -8 = total`, so `total − worst_sum = 0`, and `max(-2, 0) = 0` — the empty
subarray. The two traces side by side are the whole problem: the same three lines of arithmetic,
and one comparison deciding whether the wrap branch is even meaningful.

---

# 15. How I Would Explain This While Coding

> "I'll cut the circle between the last element and the first. Then every candidate either
> avoids that cut or crosses it. The ones that avoid it are ordinary subarrays, so Kadane
> handles them: I keep `best_ending_here`, which is the best subarray ending at the current
> index, and it's either the previous one extended or a fresh start at this element.
>
> For the ones that cross the cut, here's the trick. If my arc contains the cut, then the piece
> I'm leaving out doesn't — it's an ordinary contiguous block, sitting strictly between the two
> ends. So the best wrapping arc is the total minus the *smallest* ordinary block. Smallest
> block is Kadane with `min` instead of `max`, so I run both in the same loop and accumulate the
> total there too.
>
> Then the catch. If the smallest block turns out to be the entire array, the complement is
> empty and my formula reports zero, which is the empty subarray — and the problem says
> non-empty. That happens exactly when every element is negative, and I can detect it cheaply:
> the maximum subarray sum is negative if and only if every element is negative. So if
> `best_sum < 0`, I return `best_sum`, which is the largest single element. Otherwise the true
> answer is at least zero, so the spurious zero can't win the max and the formula is safe.
>
> One pass, five integers, `O(n)` time and `O(1)` space. And I want to make sure the formula
> comes after the loop, because it needs the complete total."

---

# 16. How I Should Code It in an Interview

1. Declare all five variables on their own lines and say what each one holds. Two of them come in
   `max`/`min` pairs; naming them symmetrically (`best_*` / `worst_*`) makes the mirror obvious
   and stops you from mixing up which is which mid-loop.
2. **Seed `best_sum` and `worst_sum` with `nums[0]`, not `0`.** State why: the answer can be
   negative, and seeding at `0` silently reports `0` for all-negative input — which is the exact
   bug the guard exists to prevent, reintroduced one line earlier.
3. Accumulate `total` inside the same loop. One pass, not three.
4. Write the two Kadane updates as `max(running + x, x)` and `min(running + x, x)` — the "extend
   or restart" form. Do not write the equivalent `running = max(running, 0) + x` variant unless
   you can explain it; the two forms differ in whether they can represent the empty prefix, and
   getting that wrong is how the non-empty guarantee gets lost.
5. **Put the guard and the formula after the loop**, in that order.
6. Return `max(best_sum, total - worst_sum)`.

Order-of-operations traps that actually bite here:

> **The formula must come after the loop, because it needs the *full* total.** If you compute
> `total - worst_sum` inside the loop you are subtracting a complete minimum from a partial sum,
> and the result is meaningless — but it will look right on short all-positive tests.
>
> **Guard on `best_sum < 0`, never on `total < 0`.** `[3, -9, 3]` has a negative total and a
> wrapping answer of 6; the total-based guard returns 3. The condition you actually mean is
> "every element is negative", and `best_sum < 0` is exactly that.
>
> **Check the guard before the `max`, not after.** Applying the guard to the already-maxed value
> is too late — the `0` has already won.
>
> **Update `best_sum` after `best_ending_here`, not before.** Recording the global best from the
> stale running value drops the subarray ending at the current index, which loses single-element
> answers — precisely the ones that matter in the all-negative case.
>
> **If you double the array instead, cap the window length at `n`.** Running plain Kadane on
> `nums + nums` with no cap lets elements be reused: on `[5, -1, 5]` it returns 18 (the entire
> doubled array) where the answer is 10. Verified in the script.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,-2,3,-2]
Expected: 3
The answer does not wrap. Catches a solution that only computes total - worst_sum, which gives
2 here, and confirms best_sum is actually in the max.
```

```text
nums = [5,-3,5]
Expected: 10
The answer wraps. Catches plain Kadane with no circular handling at all, which returns 7.
```

```text
nums = [-3,-2,-3]
Expected: -2
The all-negative case. Catches a missing guard: without it the formula returns 0, the forbidden
empty subarray. This is the single most important test in the set.
```

```text
nums = [3,-9,3]
Expected: 6
Negative total, wrapping answer. Catches a guard written as "if total < 0", which returns 3.
The only test that separates the correct guard from the plausible wrong one.
```

```text
nums = [1,2,3,4]
Expected: 10
All positive. Catches a solution that trusts total - worst_sum alone, which gives 9 by wrongly
discarding the single smallest element.
```

```text
nums = [-5]
Expected: -5
Single negative element. Catches initialising best_sum to 0, and catches an off-by-one that
skips the only element.
```

---

# 18. Common Interview Mistakes

- **Running plain Kadane and stopping.** Solves half the problem and fails on `[5,-3,5]`. It is
  the most common first submission.
- **Forgetting the all-negative guard.** The formula reports `0` — a subarray that does not exist
  — on `[-3,-2,-3]`. This is the intended trap of the problem and it is in the official examples,
  so it will be tested.
- **Guarding on `total < 0`.** Plausible, compact, and wrong on `[3,-9,3]`. If you find yourself
  writing a guard, be able to state the condition it is meant to detect ("every element is
  negative") and check that your expression detects exactly that.
- **Using only `total - worst_sum` and dropping `best_sum`.** Fails on any all-positive array:
  `[1,2,3,4]` gives 9 instead of 10, because the complement of the smallest element is not the
  whole array.
- **Initialising `best_sum` to `0`.** Silently correct on every test with a positive element and
  silently wrong on every all-negative test — the worst kind of bug.
- **Doubling the array and running unbounded Kadane.** Without the length cap, elements get
  reused: `[5,-1,5]` doubled returns 18 instead of 10. If you take the doubling route you *must*
  bound the window, which is where the monotonic deque comes in (section 21).
- **Trying to patch the wrap with an ad-hoc "if the best subarray touches both ends" test.**
  There is no clean way to make that correct, and it usually degenerates into case analysis with
  a hole in it. The complement reduction exists precisely so you do not need case analysis.
- **Claiming `O(n)` while calling `sum(nums)` inside the loop**, or making three separate passes
  and calling it one. Three passes is still `O(n)` and perfectly acceptable — just do not
  describe it as a single pass if it is not.
- **Worrying about overflow without checking.** `|sum| <= 9·10^8` fits in a signed 32-bit
  integer; even doubled prefix sums reach only `1.8·10^9 < 2^31 − 1`. The right answer is "it
  fits, but with less than a factor of two of headroom, so I would use `long` in Java" — not a
  vague "I'd worry about overflow".

---

# 19. Pattern Recognition

## Main Pattern

**Circular array → split into "does not wrap" and "wraps"; solve the wrap by complementation.**

The general recipe: cut the circle at an arbitrary seam. Solve the linear version directly. Then
observe that a wrapping selection is the complement of a linear selection, so optimising over
wrapping selections is optimising the *opposite* objective over linear ones. Finally, check
whether the complement can be empty — that is where the special case always hides.

## What clues should make me think of it?

- The word **circular**, or a statement like "the next element of `nums[i]` is `nums[(i+1) % n]`".
- An explicit restriction that each element may be used **at most once**, which is the problem
  telling you that laps are forbidden and therefore that exactly two shapes exist.
- The objective is a **sum**, so that a selection and its complement are linked by the identity
  `sum(A) + sum(complement) = total`. This is what makes complementation available.
- You already know a linear algorithm for the same objective, and you can see it covers only one
  of the two shapes.

## When should I NOT use this pattern?

- **When the objective is not additive.** For a maximum *product* circular subarray, there is no
  `total` to subtract from — `product(A) · product(complement) = product(all)` only works when
  nothing is zero and does not survive the max/min reasoning. You would double the array or do
  explicit case analysis instead.
- **When there is a length constraint** such as "at most `k` elements". The complement of a
  length-`≤ k` arc has length `>= n − k`, so the complement problem is a different problem. Use
  the doubled-array sliding window instead (section 21), which handles length caps natively.
- **When the run may lap the circle more than once.** Then a positive total makes the answer
  unbounded, and the problem is either ill-posed or asking something else.
- **When you need the actual indices and the wrap makes them awkward.** They are recoverable
  (see section 20), but if index reporting is the main deliverable, the doubled-array method
  gives them to you more directly.

## Related pattern

*Maximum Subarray* (problem 18 in this list) is literally the subroutine here, run twice. *House
Robber II* is the same circular-to-linear reduction with a different linear core — there the two
cases are "exclude the first house" and "exclude the last" rather than "wraps" and "does not",
but the move is identical: turn one circular problem into a constant number of linear ones.
*Sliding Window Maximum* (problem 38) supplies the monotonic deque that the alternative solution
in section 21 needs, which is a good reminder that "max over a window of bounded length" is its
own reusable primitive.

---

# 20. Interview Follow-Ups

**"Prove that the complement of a wrapping subarray is contiguous."**
Section 12, Step 2: a wrapping arc contains both index `0` and index `n - 1`, so the seam lies
inside it; the remaining indices form the single range `[e+1, s-1]`, which touches neither end
and therefore does not wrap. The verification script checks this structurally by enumerating
every wrapping selection on 40 random arrays and confirming the complement is a contiguous range
avoiding both endpoints.

**"Why exactly does the all-negative case break the formula?"**
Because `total − worst_sum` silently assumes the minimising block is a *proper* subarray. When
every element is negative, the minimising block is the whole array, its complement is empty, and
the formula's value is `0` — a sum only the forbidden empty subarray achieves. It only matters
when the true answer is negative, which is exactly the all-negative case, which is exactly
`best_sum < 0`.

**"What if the empty subarray were allowed?"**
The problem becomes strictly easier and the guard disappears entirely:
`answer = max(0, best_sum, total − worst_sum)`. Worth saying, because it isolates precisely how
much complexity the word "non-empty" adds.

**"Return the start and end indices, not just the sum."**
Track the start index in each Kadane (reset it whenever the running value restarts at `x`) and
record the best/worst window whenever the global best/worst updates. If the winner is
`best_sum`, report that window directly. If it is `total − worst_sum`, report the complement of
the minimum window: start at `end_min + 1` and end at `start_min - 1`, both modulo `n`.

**"Maximum sum circular subarray of length at most `k`?"**
The complement trick dies — a short arc's complement is a long block, so the two objectives no
longer pair up. Use the doubled-array prefix sums with a monotonic deque and cap the window at
`k` instead of `n` (section 21). One line changes.

**"Minimum sum circular subarray?"**
Symmetric. `min(worst_sum, total − best_sum)`, with the mirrored guard: if every element is
positive, `total − best_sum` would be `0` (the empty complement), so guard on `worst_sum > 0` and
return `worst_sum`.

**"Can you do it in one pass and `O(1)` space?"**
That is what this solution does. Contrast it with the deque approach, which is also linear time
but needs `O(n)` space — a useful comparison to volunteer.

**"What if the array were huge and streamed?"**
Kadane is streamable, but `total` and the wrap branch require seeing the whole array before
answering, so a single answer needs one full pass regardless. There is no online version that
reports the current answer after each element without extra structure.

---

# 21. Alternative Optimal Approach

**Prefix sums over the doubled array plus a monotonic deque (sliding-window minimum).**

The idea is a completely different reduction, and it is worth knowing because it generalises
where the complement trick does not.

Any circular subarray of length at most `n` is a contiguous window of `nums + nums` of length at
most `n`. Build prefix sums `prefix[0..2n]` over that doubled array; then the sum of the window
ending at `right` and starting at `left` is `prefix[right] - prefix[left]`. To maximise it for a
fixed `right`, minimise `prefix[left]` over the legal range `right - n <= left <= right - 1`.
That is a sliding-window minimum over a window of width `n`, which a monotonic deque answers in
`O(1)` amortised per step.

```python
from collections import deque
from typing import List


class DequeSolution:
    def maxSubarraySumCircular(self, nums: List[int]) -> int:
        n = len(nums)

        # prefix[k] = sum of the first k elements of nums written twice.
        prefix = [0] * (2 * n + 1)
        for i in range(2 * n):
            prefix[i + 1] = prefix[i] + nums[i % n]

        best = nums[0]
        candidates = deque([0])  # prefix indices, prefix values increasing

        for right in range(1, 2 * n + 1):
            # A subarray may not use more than n elements.
            while candidates and candidates[0] < right - n:
                candidates.popleft()
            best = max(best, prefix[right] - prefix[candidates[0]])
            while candidates and prefix[candidates[-1]] >= prefix[right]:
                candidates.pop()
            candidates.append(right)

        return best
```

- Time: **`Θ(n)`**. The loop runs `2n` times; each index is pushed once and popped at most once
  across the entire run, so the total deque work is `O(n)` amortised — the standard monotonic-
  deque argument.
- Space: **`Θ(n)`** for `prefix` (length `2n + 1`) and up to `n` indices in the deque.

Two things it does *better*: **it needs no all-negative special case** — every value it considers
is `prefix[right] - prefix[left]` with `left < right`, i.e. a genuinely non-empty window, so the
empty subarray is structurally unrepresentable. And it generalises immediately to "length at most
`k`" by changing `right - n` to `right - k`.

Two things it does worse: `Θ(n)` space instead of `Θ(1)`, and roughly four times the code, with
a deque whose two `while` loops are easy to get backwards under pressure. The deque is never
empty when it is read — index `right - 1` is always appended on the previous iteration and always
satisfies `right - 1 >= right - n` for `n >= 1` — but proving that to yourself mid-interview costs
time the Kadane version does not.

**Which to present:** lead with the two-Kadane solution; it is shorter, `O(1)` space, and the
complement insight is the thing the problem is testing. Offer this one when asked about length
caps, or when asked whether the special case can be avoided.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Circular → split into wrap / no-wrap; solve the wrap by complementation, with Kadane
run twice
**Brute Force:** All `n` starts × all `n` lengths with modular indexing and a running sum
**Brute Time:** `Θ(n²)` — `9·10^8` operations at `n = 3·10^4`, roughly ninety seconds in Python
**Bottleneck:** Every element is added into ~`n` different running sums; nothing learned at start
`i` carries to start `i + 1`
**Key Insight:** If an arc crosses the seam, its complement does not — so the best wrapping sum is
`total − (minimum ordinary subarray sum)`, and minimum-subarray is Kadane with `min` for `max`
**Optimal Algorithm:** One pass computing `total`, `best_sum` (max Kadane) and `worst_sum` (min
Kadane); return `best_sum` if `best_sum < 0`, else `max(best_sum, total − worst_sum)`
**Optimal Time:** `Θ(n)` — one pass, constant work per element
**Optimal Space:** `O(1)` — five integers, no array doubling
**Invariant:** After `k` elements, `best_ending_here` / `worst_ending_here` are the max / min sums
over non-empty subarrays ending at index `k − 1`, and `best_sum` / `worst_sum` are those extremes
over all endings so far
**Main Edge Case:** All elements negative — `worst_sum` is then the whole array, `total −
worst_sum` is `0`, and `0` is the forbidden empty subarray; `[-3,-2,-3]` must return `−2`
**Main Coding Trap:** Guard on `best_sum < 0`, never `total < 0` — `[3,-9,3]` has a negative total
and a wrapping answer of `6`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title (*Maximum Sum Circular Subarray*), by LeetCode
slug (`maximum-sum-circular-subarray`), by problem number (918) and by normalised filename found
nothing.

If an implementation appears here later, the four things to check it against are: (a) does it
consider both `best_sum` and `total - worst_sum`, or only one of them — verify with `[1,2,3,4]`
returning 10 (kills wrap-only) and `[5,-3,5]` returning 10 (kills Kadane-only); (b) is there an
all-negative guard at all, and is it `best_sum < 0` rather than `total < 0` — verify with
`[-3,-2,-3]` returning `-2` and `[3,-9,3]` returning `6`, the two inputs that separate the correct
guard from both the missing one and the plausible wrong one; (c) are `best_sum` and `worst_sum`
seeded from `nums[0]` rather than `0`, which `[-5]` returning `-5` will expose; (d) if it doubles
the array instead, is the window length capped at `n` — verify with `[5,-1,5]` returning 10 and
not 18.

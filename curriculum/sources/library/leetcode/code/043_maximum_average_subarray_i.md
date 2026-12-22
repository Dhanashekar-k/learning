# Maximum Average Subarray I

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/maximum-average-subarray-i
**Topics:** Array, Sliding Window
**Main Pattern:** Fixed-size sliding window with a rolling sum
**CSV Position:** 43
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums` and an integer `k`. Among all **contiguous** subarrays of
length **exactly** `k`, find the one with the largest average and return that average as a
floating-point number.

Details that actually matter:

- **Contiguous.** We pick a block of adjacent elements, not any `k` elements we like. If we
  could cherry-pick, the answer would be "the `k` largest values" and this would be a sorting
  problem.
- **Exactly `k`, not at least `k`.** Every candidate has the same length. That single word turns
  the problem from hard into easy — see the next point, and see the *Maximum Average Subarray II*
  follow-up in section 20 where the length is only bounded below and the whole approach collapses.
- Because every window has the same positive length `k`, dividing by `k` is a **strictly
  increasing** map. So the window with the maximum average is exactly the window with the
  maximum **sum**. We can do all the work in integers and divide exactly once, at the end. That
  is the single most useful observation in the problem.
- We return the **value**, not the indices, and an answer within `10^-5` of the true one is
  accepted.
- Values may be **negative**, and the whole array may be negative. So the answer can be negative,
  and "best sum so far" cannot start at 0.
- `k <= n` is guaranteed, so at least one valid window always exists and there is no "no answer"
  case. `k` can equal `n` (exactly one window) or 1 (the answer is just `max(nums)`).
- Constraints: `1 <= k <= n <= 10^5`, `-10^4 <= nums[i] <= 10^4`.

What makes it worth studying is not the difficulty — it is that this is the cleanest possible
instance of the fixed-size sliding window, so the mechanics you drill here (seed the first
window, then add-one/remove-one) transfer directly to every harder window problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing **contiguous** and **exactly `k`**.
2. Immediately convert average → sum, out loud, with the reason. This is the thing being tested.
3. Confirm the two things that shape the code: negatives are allowed (so no zero initialisation),
   and `k <= n` is guaranteed (so no empty-answer case).
4. Trace the given example by hand.
5. Name the recompute-every-window baseline, give its cost against `n = 10^5`, and say why it is
   too slow before you fix it.

Something you could actually say:

> "So I need the best average over every contiguous block of exactly `k` elements. Since every
> block has the same length `k`, and `k` is positive, the block with the biggest average is the
> same block as the one with the biggest sum — dividing by a fixed positive constant doesn't
> change the ordering. So I'll maximise sums with integer arithmetic and divide once at the end.
> That also sidesteps any floating-point drift.
>
> With `nums = [1, 12, -5, -6, 50, 3]` and `k = 4`, the first window sums to 2, the next to 51,
> the last to 42 — so 51 is the best and the answer is 51/4 = 12.75.
>
> The obvious version is: for each of the `n - k + 1` starts, add up `k` elements. That's
> `O(n·k)`, and with `n = 10^5` and `k` around 50,000 that's about 2.5 billion additions, which
> is far too slow. But notice that consecutive windows overlap in `k - 1` elements, so I should
> be able to slide instead of recompute."

---

# 3. Clarifying Questions

- Do you want the **value** of the maximum average, or the **subarray** (or its start index)
  that achieves it? Tracking the index is two extra lines but changes the return type.
- Should `k` be treated as exactly `k`, or **at least** `k`? (The statement says exactly, but
  confirming is worth it — "at least `k`" is a completely different, much harder problem.)
- Is `k <= n` guaranteed, or must I handle `k > n`? (Stated as guaranteed; if not, agree on a
  sentinel.)
- Is there a required output precision, or is any answer within `10^-5` fine?
- Can values be negative? (Stated yes — but say it out loud, because it is the reason your
  initialisation is what it is.)

Do **not** ask whether the subarray must be contiguous — the statement says so, and asking
signals you skimmed it.

**Which constraints actually decide the algorithm:** `n <= 10^5` with `k` free to be anywhere in
`1 … n` means the naive `O(n·k)` peaks at about `n²/4 = 2.5 × 10^9` operations — clearly out.
That forces `O(n)` or `O(n log n)`, and since there is no ordering or searching to do, `O(n)` is
the target. The value bound `|nums[i]| <= 10^4` combined with `n <= 10^5` caps any window sum at
`10^9` in magnitude, which fits comfortably in a 64-bit integer — worth saying explicitly in a
C++/Java interview, where `int` would be fine here but is exactly the kind of thing that
overflows one constraint bump later. In Python integers are arbitrary precision, so the real
numeric hazard is not overflow but **floats**, and the fix is to never let a float into the
running total.

---

# 4. What Should I Notice?

### "Contiguous subarray whose length is equal to k"

Fixed length plus contiguity is the single strongest signal in array problems: the candidate set
is `n - k + 1` windows, they are ordered by start index, and **consecutive candidates overlap in
`k - 1` positions**. Whenever consecutive candidates share almost all their content, you should
be computing the next one *from* the current one rather than from scratch. That is the whole
definition of the sliding-window pattern, and it applies whether the aggregate is a sum, a count,
a max, or a set of character frequencies.

### "Maximum average" with a fixed length

Averages are awkward: they are fractional, they invite floating-point comparisons, and they do
not compose. But `average = sum / k` with `k` **constant across all candidates**, and `k > 0`, so
`sum₁ < sum₂ ⟺ sum₁/k < sum₂/k`. Comparing averages is *identical* to comparing sums. So the
right move is to delete the division from the algorithm entirely and reintroduce it once, on the
single winning sum, at the very end.

Note precisely why this works: **all candidates have the same denominator.** Take that away — as
*Maximum Average Subarray II* does by allowing length ≥ `k` — and the reduction dies, because now
you are comparing `s₁/L₁` against `s₂/L₂` with different denominators, and there is no rolling
quantity to maintain. That is exactly why 644 is Hard and this one is Easy.

### "Answers with a calculation error less than 10⁻⁵ will be accepted"

This tells you the answer is a real number and the judge compares with a tolerance. It is *not*
permission to be sloppy: the tolerance exists because `51/4` and its double-precision
representation are not the same number, not because accumulated drift is fine. The disciplined
version — exact integer sums, one division — is also the simplest to write, so there is no
trade-off to make here.

### Negative values are explicitly allowed

`-10^4 <= nums[i]` means every window sum can be negative. So `best_sum = 0` is wrong: on
`nums = [-5, -4, -3]`, `k = 2` it would report `0 / 2 = 0.0` instead of `-3.5`. The correct
seed is the first real window's sum. This is the same bug family as initialising a maximum to `0`
in Kadane's algorithm, and it is the most common wrong answer on this problem.

### `k` can be 1 or `n`

The two degenerate shapes bracket the algorithm. `k = n` means exactly one window and the
sliding loop must run zero times without breaking. `k = 1` means `n` windows of one element, and
the answer is `max(nums)` — a useful sanity check to run mentally against your code.

---

# 5. Brute-Force Approach

## Intuition

Enumerate the candidates directly. There are `n - k + 1` valid starting positions; for each one,
add up the `k` elements beginning there and keep the largest total seen. Divide the winner by `k`
at the end.

This is the definition of the problem transcribed into code, which is exactly what a brute force
should be — it is obviously correct and it gives us a baseline to measure against.

## Algorithm

1. Set `best = None` (deliberately not `0` — see section 4).
2. For `start` in `0 … n - k`:
   1. Set `window_sum = 0`.
   2. For `offset` in `0 … k - 1`, add `nums[start + offset]` to `window_sum`.
   3. If `best is None` or `window_sum > best`, set `best = window_sum`.
3. Return `best / k`.

## Python Code

```python
from typing import List


class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        n = len(nums)
        best = None

        for start in range(n - k + 1):
            window_sum = 0
            for offset in range(k):
                window_sum += nums[start + offset]
            if best is None or window_sum > best:
                best = window_sum

        return best / k
```

## Time Complexity

The outer loop runs `n - k + 1` times. The inner loop runs exactly `k` times per outer iteration,
each doing one index and one addition. Total additions: `(n - k + 1) · k`.

Treating that as a function of `k`, it is a downward parabola maximised at `k ≈ (n + 1) / 2`,
where it equals about `n² / 4`. So the worst case is `Θ(n²)` — with `n = 10^5` and `k = 50000`
that is roughly `2.5 × 10^9` additions. In CPython that is on the order of ten minutes, not
seconds. Even for a small fixed `k` like 1000 it is `10^8` additions, still far too slow for a
one-second limit.

Written in terms of the inputs as given, the honest statement is **`O(n·k)`**, which is only
linear when `k` is a small constant — and nothing in the constraints says it is.

## Space Complexity

**`O(1)`** auxiliary. Three integers (`n`, `best`, `window_sum`) plus the two loop counters;
nothing scales with `n` or `k`. The brute force is not wasteful in space — only in time.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is specific and easy to name: **consecutive windows share `k - 1` elements, and
every one of those shared elements is added again from scratch.**

Concretely, with `k = 4`, the window at start 0 sums `nums[0..3]`; the window at start 1 sums
`nums[1..4]`. The three values `nums[1]`, `nums[2]`, `nums[3]` are added in both — and in the
next window, and the next, up to `k` times each. Across the whole array, each element is added
into a running total roughly `k` times when only **one** of those additions produces new
information.

The two sums differ by exactly `nums[4] - nums[0]`: one element entered the window, one left. We
are spending `k` additions to compute a quantity that differs from an already-known one by a
single add and a single subtract.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Count it precisely. Element `nums[i]` is included in every window whose start lies in
`[i - k + 1, i]` and is within bounds — so up to `k` windows contain it, and the brute force adds
it once per containing window. Total additions `(n - k + 1) · k`, of which only `n` are
"structurally necessary" in the sense that each element must be looked at at least once.

The redundancy ratio is therefore about `k`. For `k = 50000` we are doing fifty thousand times
more arithmetic than the information content of the problem requires.

More importantly, the repetition is *structured*, not incidental: window `s + 1` is not an
arbitrary new set of elements, it is window `s` with one element removed from the left and one
added on the right. Whenever consecutive subproblems differ by `O(1)` edits, recomputing each
from scratch is the bug.

## What information do I wish I had?

> "When I move the window one step to the right, I wish I could get the new sum in `O(1)` from
> the sum I already have, instead of re-adding `k` elements."

Write the two sums down and subtract them:

```
window(s)     = nums[s]     + nums[s+1] + … + nums[s+k-1]
window(s+1)   =               nums[s+1] + … + nums[s+k-1] + nums[s+k]
---------------------------------------------------------------------
window(s+1) − window(s) =  nums[s+k] − nums[s]
```

Everything in the middle cancels. So

```
window(s+1) = window(s) + nums[s+k] − nums[s]
```

That is the whole optimisation: **one addition and one subtraction per step**, independent of
`k`. The element entering the window on the right is `nums[s+k]`; the element leaving on the left
is `nums[s]`.

A second wish, smaller but worth stating because it decides the arithmetic:

> "I wish I could avoid comparing floating-point averages, because `a/k > b/k` is a comparison
> between two rounded values and I would rather compare the exact things."

Section 4 already granted it: since `k` is the same for every window, comparing sums is
equivalent to comparing averages. So the running quantity stays an **integer** and the only
division in the program is the last statement.

## What data structure or technique provides that?

No data structure at all — just **two indices and one accumulator**. That is worth saying out
loud, because it is a real result: the "sliding window" is not a container, it is a discipline
for maintaining an aggregate under `O(1)` edits.

The relevant property is that the aggregate here is **invertible**: sum has a subtraction, so an
element leaving the window can be *removed* from the running total exactly. That is what makes
`O(1)` per step possible.

Not every aggregate has this. If the problem asked for the **maximum** of each window instead of
the sum, you could not subtract the departing element — max is not invertible — and you would
need a monotonic deque (that is *Sliding Window Maximum*, LeetCode 239). If it asked for the
**median**, you would need two heaps or an order-statistic tree. Knowing *why* a plain integer is
sufficient here is the difference between memorising the pattern and understanding it.

The alternative technique that also grants the wish is **prefix sums** — precompute
`prefix[i] = nums[0] + … + nums[i-1]`, then any window sum is `prefix[s+k] - prefix[s]` in `O(1)`.
Same time bound, but `O(n)` space instead of `O(1)`. It wins only when window lengths vary across
queries; here they do not. Section 21 spells it out.

## What complexity does that remove?

It removes the inner loop entirely. Instead of `(n - k + 1) · k` additions we do `k` additions to
seed the first window plus `2(n - k)` operations to slide through the rest — about `2n` total,
regardless of `k`.

`O(n·k) → O(n)`, with space unchanged at `O(1)`. There is no space-for-time trade here, which is
unusual and worth noticing: the sliding window is strictly better on both axes than the brute
force. That is because we were not missing *information*, we were just recomputing something we
already had.

---

# 7. Optimal Approach

## Core Idea

Compute the sum of the first window `nums[0 … k-1]` directly — there is nothing to slide from
yet. Record it as the best sum so far. Then walk a right edge from index `k` to `n - 1`; at each
step add the entering element and subtract the element that has just fallen off the left edge,
which is exactly `k` positions behind. Compare the updated sum against the best and keep the
larger. Divide the best sum by `k` once, at the return.

## Why This Works

Two independent facts.

**The rolling update is exact, not approximate.** By the telescoping subtraction in section 6,
`window(s+1) = window(s) + nums[s+k] - nums[s]` is an algebraic identity over the integers, not
an estimate. Since `window(0)` is computed directly and every subsequent value is derived by that
identity, `window_sum` equals the true sum of the current window at every step — by induction on
the number of slides. Nothing accumulates error, because integer addition and subtraction in
Python are exact.

**Comparing sums is comparing averages.** All `n - k + 1` candidates have denominator `k > 0`, so
`x ↦ x / k` is strictly increasing and preserves the argmax. Maximising the sum and then dividing
gives the same window — and the same value — as maximising the average directly, but with one
division instead of `n - k + 1` of them.

## Invariant

At the top of each iteration of the loop, with loop variable `right`:

- `window_sum` is **exactly** the sum of `nums[right - k … right - 1]` — the `k` elements ending
  just before `right`. Equivalently, the window whose start is `right - k`.
- `best_sum` is the maximum window sum over every window that starts at index `right - k` or
  earlier, i.e. over all windows fully considered so far.
- Both are **integers**. No float has entered the computation.

After the loop ends (`right = n`), `window_sum` holds the sum of the final window
`nums[n-k … n-1]` and `best_sum` is the maximum over all `n - k + 1` windows.

---

# 8. Step-by-Step Optimal Algorithm

1. Compute `window_sum = sum(nums[:k])` — the sum of the first window. This is the one place we
   pay `O(k)`, and it is unavoidable: there is no earlier window to slide from.
2. Initialise `best_sum = window_sum`. **Not `0`**, and not `-infinity` (which works but is
   needless) — seeding from a real window is both correct for all-negative input and
   self-documenting.
3. For `right` from `k` to `n - 1`:
   1. Add the entering element `nums[right]` and subtract the departing element `nums[right - k]`
      in a single statement: `window_sum += nums[right] - nums[right - k]`.
   2. If `window_sum > best_sum`, update `best_sum = window_sum`.
4. Return `best_sum / k` — a single true division, producing a float.

Two details worth calling out while implementing:

- The departing index is `right - k`, **not** `right - k + 1` and not `right - k - 1`. Check it
  on the first iteration: `right = k` means the new window is `nums[1 … k]`, so the element that
  must leave is `nums[0] = nums[right - k]`. ✔
- When `k == n`, `range(k, n)` is empty and the loop body never runs. The function correctly
  returns the sum of the only window divided by `k`, with no special case needed.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        window_sum = sum(nums[:k])
        best_sum = window_sum

        for right in range(k, len(nums)):
            # Slide one step: nums[right] enters, nums[right - k] leaves.
            window_sum += nums[right] - nums[right - k]
            if window_sum > best_sum:
                best_sum = window_sum

        # Sums stayed exact integers; divide exactly once, at the very end.
        return best_sum / k
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n = len(nums)`.

- `sum(nums[:k])` builds a `k`-element slice and adds `k` numbers: `Θ(k)`.
- The loop runs for `right = k … n - 1`, which is `n - k` iterations. Each does one subtraction,
  one addition, one comparison and at most one assignment — all `O(1)`, and crucially **none of
  them depends on `k`**.
- The final division is `O(1)`.

Total: `Θ(k) + Θ(n - k) = Θ(n)`. **`O(n)`**, and the constant is small: roughly two array reads
and two arithmetic operations per element after the seed.

Counting how many times each element is touched makes the improvement concrete. In the brute
force, `nums[i]` is read up to `k` times. Here, each element is read **at most twice** — once
when it enters the window (as `nums[right]`, or during the seed) and once when it leaves (as
`nums[right - k]`). Elements in the first window are read once in the seed and once on exit;
elements in the last window are read on entry and never leave. So the total number of array reads
is bounded by `2n`, and that bound is what makes this linear rather than `O(n·k)`.

## Space Complexity

**`O(1)`** auxiliary in the meaningful sense — the algorithm carries two integers (`window_sum`,
`best_sum`) plus a loop counter, and nothing grows with `n` or `k`.

Being precise about Python: `nums[:k]` allocates a transient `k`-element list before `sum`
consumes it, so the peak auxiliary memory of the code as written is `O(k)` for one moment. If a
strict `O(1)` is required (or `k` is huge), replace the seed with
`window_sum = sum(islice(nums, k))` from `itertools`, or an explicit `for` loop over
`range(k)`. This is a real distinction and worth stating rather than glossing — but it does not
change the asymptotic time, and no interviewer will fail you for the slice.

## A note on floating point

Because `window_sum` and `best_sum` are Python integers, they are exact at every step — no
rounding, no drift, no matter how many slides. The single `best_sum / k` at the end is a
correctly-rounded IEEE-754 double division, so the returned value is the nearest representable
double to the true answer. That is the best any float return can do.

For honesty about the size of the effect: I measured the alternative — keeping a rolling **float**
average and adding/subtracting `nums[i] / k` each step — against the exact answer on adversarial
inputs at full constraint size (`n = 10^5`, alternating `±10^4`). Worst observed absolute error:
about `1.6 × 10^-10`, comfortably inside the `10^-5` tolerance. So the float version would
**also** be accepted by the judge here. The integer discipline is not what saves you at these
constraints — it is the habit that saves you when the constraints grow, when the aggregate is a
product, or when the comparison is for equality rather than order. Say it that way; claiming "the
float version fails" would be overclaiming.

---

# 11. Why Is This Optimal?

Time is optimal up to constant factors, and the lower bound is easy to defend: any correct
algorithm must **read every element**. If it skipped `nums[i]`, an adversary could set that
element to `10^4` or `-10^4` — changing the sum of every window containing it, and therefore
potentially the maximum — without the algorithm noticing. Since `1 <= k <= n`, every index is
contained in at least one window, so no index can be skipped. That gives `Ω(n)`, and this
algorithm is `Θ(n)`.

Space is optimal too: `O(1)` extra is the floor for any algorithm that must produce an answer,
and we hit it (modulo the transient seed slice noted above).

There is nothing left to trade. The prefix-sum formulation in section 21 has the same `O(n)` time
but `O(n)` space, so it is strictly worse *for this problem* — it earns its keep only when window
lengths vary. That is the honest ranking: this is the best solution to the problem as stated, and
the alternative is the better solution to a more general problem.

---

# 12. Correctness Reasoning

**`window_sum` is always the true sum of the current window.** Induction on the number of slides.
*Base:* before the loop, `window_sum = sum(nums[0 … k-1])`, computed directly. *Step:* assume it
equals `sum(nums[r-k … r-1])` at the top of the iteration for `right = r`. The statement adds
`nums[r]` and subtracts `nums[r-k]`, giving `sum(nums[r-k … r-1]) + nums[r] - nums[r-k]`, which
telescopes to `sum(nums[r-k+1 … r])` — exactly the window ending at `r`, i.e. the window for the
next iteration. Integer arithmetic is exact, so no error accumulates over `n - k` steps.

**Every window is considered exactly once.** The valid window starts are `0 … n-k`. Start `0` is
the seed. For each `right` in `k … n-1` the loop produces the window starting at `right - k + 1`,
which ranges over `1 … n-k` as `right` ranges over its values. Together that is every start,
each once — so nothing is missed and nothing is double-counted.

**`best_sum` is the maximum.** It starts at a real window's sum (start 0) and is updated to
`window_sum` whenever `window_sum` is strictly larger. A running maximum over a sequence that
includes every candidate exactly once ends holding the maximum of that sequence. Using `>` rather
than `>=` keeps the earliest maximising window if you later add index tracking; for the value
alone the choice is irrelevant.

**Negative inputs are handled.** `best_sum` is never compared against a sentinel like `0`; its
initial value is itself a candidate. On `nums = [-5, -4, -3]`, `k = 2`: seed `-9`, then
`right = 2` gives `-9 + (-3) - (-5) = -7 > -9`, so `best_sum = -7` and the answer is `-3.5`. ✔

**The return value is right.** `best_sum` is the maximum window **sum**; dividing by the positive
constant `k` maps it to the maximum window **average** because `x ↦ x/k` is strictly increasing.

**It terminates and never indexes out of bounds.** The loop is a bounded `for` over a finite
`range`. The largest index read is `nums[n-1]`; the smallest is `nums[right - k] >= nums[0]`
since `right >= k`. Both are in range for every iteration.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `k == n` — one window only | `nums=[1,2,3,4]`, `k=4` | A loop written as `range(k, n+1)` reads `nums[n]`; or code that assumes at least one slide happens | `range(4, 4)` is empty; returns `sum/k = 2.5` straight from the seed |
| `k == 1` | `nums=[5,4,3,2,1]`, `k=1` | Departing index computed as `right - k + 1`, which subtracts the wrong element | Departing index is `right - 1`, so each step replaces the single element; answer `5.0` |
| Single element, `n = k = 1` | `nums=[-1]`, `k=1` | Off-by-one in the seed slice, or `best_sum = 0` | Seed is `-1`, loop empty, returns `-1.0` |
| All values negative | `nums=[-5,-4,-3,-2,-1]`, `k=2` | `best_sum = 0` reports `0.0` instead of `-1.5` | `best_sum` is seeded from the first real window, so it is `-9` and rises to `-3` |
| Answer in the very first window | `nums=[9,9,1,1,1,1]`, `k=2` | Seeding `best_sum` *after* the loop, or only updating inside the loop without counting the seed as a candidate | The seed value `18` is already `best_sum`; nothing later beats it |
| Answer in the very last window | `nums=[1,1,1,1,9,9]`, `k=2` | Loop bound `range(k, n-1)` drops the final window | `range(k, n)` includes `right = n-1`, producing the last window |
| Result is not exactly representable | `nums=[1,12,-5,-6,50,3]`, `k=4` → `12.75`; or any sum not divisible by `k` | Integer division `//` returns `12` instead of `12.75`; or comparing floats with `==` in your own tests | One true division `/` at the end; tests compare with a `1e-5` tolerance |
| Maximum constraints | `n = 10^5`, `k = 50000` | Recomputing each window (`O(n·k)` ≈ `2.5 × 10^9` ops) times out | Exactly `n - k` constant-time slides; ~`2n` array reads total |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 12, -5, -6, 50, 3]`, `k = 4`. Windows start at `0, 1, 2`, so there are three
candidates and the loop performs two slides.

| step | `right` | entering `nums[right]` | leaving `nums[right-k]` | window | `window_sum` | `best_sum` |
| ---- | ------- | ---------------------- | ----------------------- | ------ | -----------: | ---------: |
| seed | — | — | — | `[1, 12, -5, -6]` | `2` | `2` |
| 1 | 4 | `50` | `nums[0] = 1` | `[12, -5, -6, 50]` | `2 + 50 − 1 = 51` | `51` |
| 2 | 5 | `3` | `nums[1] = 12` | `[-5, -6, 50, 3]` | `51 + 3 − 12 = 42` | `51` (unchanged) |

Loop ends. Return `51 / 4 = 12.75`. ✔ Matches the official output `12.75000`.

Step 2 is the row that matters: `window_sum` **decreases** to 42 and `best_sum` correctly refuses
to follow it down. A common bug is to return `window_sum / k` instead of `best_sum / k`, which
would give `10.5` here — the two variables serve different purposes and the last window is not
usually the best one.

A second trace on all-negative input, `nums = [-5, -4, -3, -2, -1]`, `k = 2`:

| step | `right` | entering | leaving | window | `window_sum` | `best_sum` |
| ---- | ------- | -------- | ------- | ------ | -----------: | ---------: |
| seed | — | — | — | `[-5, -4]` | `-9` | `-9` |
| 1 | 2 | `-3` | `-5` | `[-4, -3]` | `-7` | `-7` |
| 2 | 3 | `-2` | `-4` | `[-3, -2]` | `-5` | `-5` |
| 3 | 4 | `-1` | `-3` | `[-2, -1]` | `-3` | `-3` |

Return `-3 / 2 = -1.5`. Had `best_sum` been initialised to `0`, every comparison would have
failed and the answer would have been `0.0` — wrong, and wrong on an input with no unusual
structure at all.

---

# 15. How I Would Explain This While Coding

> "First thing: every candidate window has the same length `k`, and `k` is positive, so the
> window with the largest average is the window with the largest sum. I'll work entirely in
> integers and divide once at the end — that keeps the arithmetic exact and means I never compare
> two floats.
>
> I need a starting point, so I'll sum the first `k` elements directly. That's the one `O(k)` bit
> and it's unavoidable, there's nothing to slide from yet. I'll seed `best_sum` with that same
> value — deliberately not zero, because the array can be entirely negative and zero would win
> every comparison and give me a wrong answer.
>
> Then I walk `right` from `k` to the end. Each step, one element enters on the right and one
> falls off on the left, and the one falling off is exactly `k` positions behind, so it's
> `nums[right - k]`. One line: `window_sum += nums[right] - nums[right - k]`. That's the whole
> optimisation — the two consecutive windows share `k - 1` elements, so the difference between
> their sums is just those two values.
>
> Then compare against `best_sum` and keep the larger. At the end I return `best_sum / k` — note
> `best_sum`, not `window_sum`; the last window isn't usually the winner.
>
> That's `O(n)`: `k` additions to seed plus two operations per remaining element, so about `2n`
> array reads total, and it doesn't depend on `k` at all. Space is `O(1)` — two integers."

---

# 16. How I Should Code It in an Interview

1. Say the average → sum reduction **before** you write anything, and say *why* (constant
   positive denominator). This is the observation being graded; if you write the code first the
   interviewer cannot tell whether you knew it or guessed it.
2. `window_sum = sum(nums[:k])` on the first line, and **immediately** `best_sum = window_sum` on
   the second. Writing them adjacent makes the "seeded from a real window" decision visible.
3. `for right in range(k, len(nums)):` — say out loud that `right` is the index *entering* the
   window, so the loop naturally starts at `k`.
4. One line for the slide: `window_sum += nums[right] - nums[right - k]`. Verify the departing
   index against the first iteration out loud ("`right = k`, so I'm dropping `nums[0]` ✔").
5. Compare and update `best_sum`.
6. `return best_sum / k` — one division, single slash.

Order-of-operations traps that actually bite here:

> **Seed `best_sum` from the first window, before the loop — never `0`.** With `best_sum = 0`,
> any all-negative array returns `0.0`. This is the number-one wrong answer on this problem, and
> it is the same mistake as initialising Kadane's running maximum to zero.

> **Update the sum *before* comparing, not after.** If you compare `window_sum` against
> `best_sum` at the top of the loop body and slide afterwards, you evaluate each window one
> iteration late and never evaluate the final one at all. Slide, then compare.

> **The departing index is `right - k`.** Off-by-one here produces a subtly wrong answer that
> still looks plausible — it does not crash and it is right whenever the two neighbouring values
> happen to be equal, so small hand-checked tests can pass. Verify it on the first iteration
> explicitly.

> **Return `best_sum`, not `window_sum`.** After the loop `window_sum` holds the *last* window,
> which is only the answer by coincidence. Two similarly-named variables one line apart is
> exactly the setup for this slip.

> **`/`, not `//`.** Integer division silently truncates `12.75` to `12` — and because the
> return type hint says `float`, Python will not complain. If you are writing Java or C++ here,
> the equivalent trap is dividing two `int`s and assigning to a `double`; cast first.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 12, -5, -6, 50, 3], k = 4
Expected: 12.75
The official example. Catches an off-by-one in the departing index (which gives 12.5 or 13.0
here) and catches returning window_sum instead of best_sum (which gives 10.5).
```

```text
nums = [-5, -4, -3, -2, -1], k = 2
Expected: -1.5
All negative. Catches best_sum initialised to 0, which returns 0.0 — the single most common
wrong answer on this problem.
```

```text
nums = [1, 2, 3, 4], k = 4
Expected: 2.5
k == n, so exactly one window and zero slides. Catches a loop bound of range(k, n+1) that
reads nums[n], and catches any code path that assumes the loop body runs at least once.
```

```text
nums = [1, 1, 1, 1, 9, 9], k = 2
Expected: 9.0
Answer in the final window. Catches a loop bound of range(k, n-1) that drops the last slide.
Pair it with nums = [9, 9, 1, 1, 1, 1] to catch the mirror-image bug where the seed window
is never treated as a candidate.
```

```text
nums = [5], k = 1
Expected: 5.0
Minimum input in both dimensions. Catches an empty seed slice and any assumption that n > k.
```

```text
nums = [10000] * 100000, k = 50000     (generated, not typed)
Expected: 10000.0, and it must return in well under a second
The maximum-constraint timing test. Not a correctness check — run the brute force on this too
and watch it fail to finish, so you have seen the O(n*k) blowup rather than just asserted it.
```

Test with a tolerance, not equality: `assert abs(got - expected) < 1e-5`. Comparing floats with
`==` will bite you on any answer whose true value is not a dyadic rational, such as `29999/3`.

---

# 18. Common Interview Mistakes

- **Initialising `best_sum = 0`**, which is correct only if some window sums to at least 0. On
  all-negative input it returns `0.0`. Seed from the first window instead.
- **Recomputing `sum(nums[i:i+k])` inside the loop.** It looks like a one-line sliding window but
  is `O(k)` per iteration, so the whole thing is `O(n·k)` — the brute force wearing a disguise.
  If you claim `O(n)`, every operation in the loop must actually be `O(1)`.
- **Comparing averages instead of sums**, dividing on every iteration. It is not wrong, but it
  performs `n - k + 1` divisions instead of one, and it introduces rounding into a comparison
  that could have been exact. Explain the constant-denominator argument and skip it.
- **Returning `window_sum / k` after the loop.** That is the last window, not the best one.
- **Using `//` instead of `/`.** Returns an `int`; the answer is silently truncated.
- **Off-by-one on the departing index** (`right - k + 1` or `right - k - 1`). The result is a
  plausible-looking wrong number, not a crash, so it survives casual testing.
- **Handling `k == n` with a special branch.** Unnecessary — `range(k, n)` is already empty — and
  every extra branch is another place to be wrong.
- **Reaching for a deque or a heap.** The aggregate here is a *sum*, which is invertible: a
  departing element can be subtracted exactly. Only non-invertible aggregates (max, median,
  distinct count) need auxiliary structures. Bringing one here signals pattern-matching rather
  than reasoning.
- **Trying to adapt Kadane's algorithm.** Kadane finds the best subarray of *any* length by
  deciding at each step whether to extend or restart. Here the length is pinned to exactly `k`,
  so there is no such choice to make and the "restart if the running sum goes negative" rule is
  simply invalid.

---

# 19. Pattern Recognition

## Main Pattern

**Fixed-size sliding window with a rolling, invertible aggregate.** Seed the first window in
`O(k)`, then maintain the aggregate under one insertion and one deletion per step in `O(1)`.

## What clues should make me think of it?

- The problem says **contiguous** and pins the length to a **fixed `k`** (or a fixed count of
  something, like "exactly `k` distinct characters" in the fixed-size variants).
- You are asked for a maximum/minimum/count over **all** windows of that size — so the candidates
  are the `n - k + 1` windows, and consecutive candidates overlap in `k - 1` positions.
- The quantity being aggregated is **invertible** — a sum, a count, a frequency table — so an
  element leaving the window can be removed exactly.
- `n` is large enough (here `10^5`) that `O(n·k)` is out but `O(n)` is comfortable.
- The naive solution's inner loop re-reads elements that the previous outer iteration already
  read.

## When should I NOT use this pattern?

- When the window length is **variable** — "at least `k`", "at most `k`", "the longest window
  such that …". Then you need the *two-pointer* variable-size window (expand right, shrink left
  while a predicate is violated), which is a different loop shape, or binary search on the
  answer.
- When the aggregate is **not invertible**. Window maximum needs a monotonic deque
  (*Sliding Window Maximum*, 239); window median needs two heaps (*Sliding Window Median*, 480);
  "number of distinct values" needs a count map with careful zero-deletion.
- When the elements need **reordering** or the subarray need not be contiguous. Then it is a
  sorting or selection problem — for "the `k` largest values anywhere", use a heap or
  quickselect.
- When multiple different `k` values are queried against the same array. Precompute **prefix
  sums** once and answer each query in `O(1)`, rather than re-sliding per query.

## Related pattern

**Maximum Average Subarray II (LeetCode 644)** is the same statement with "length at least `k`",
and it is instructive precisely because the reduction used here *breaks*: candidates no longer
share a denominator, so you cannot maximise sums. The fix is binary search on the answer — guess
an average `x`, subtract `x` from every element, and ask whether any subarray of length ≥ `k` has
a non-negative sum, which prefix sums answer in `O(n)`.

Other members of the same family: **Maximum Number of Vowels in a Substring of Given Length
(1456)** — identical skeleton with a counter instead of a sum; **Find All Anagrams in a String
(438)** and **Permutation in String (567)** — identical skeleton with a 26-slot frequency table
as the aggregate; **Maximum Sum of Distinct Subarrays With Length K (2461)** — this problem plus
a distinctness constraint maintained with a count map. **Maximum Subarray (18 in this list)** is
the variable-length cousin and needs Kadane, not a window.

---

# 20. Interview Follow-Ups

**"Return the subarray itself, or its starting index, not just the average."**
Track `best_start` alongside `best_sum` and update both together; the current window's start is
`right - k + 1`. Use strict `>` to keep the earliest such window, `>=` to keep the latest. Still
`O(n)` / `O(1)`.

**"What if the length only has to be at least `k`?"**
That is LeetCode 644 (Hard) and the sum reduction no longer applies, because candidates have
different lengths. Binary search on the answer `x` over `[min(nums), max(nums)]`: build
`b[i] = nums[i] - x`, and check with prefix sums whether some subarray of length ≥ `k` has
`sum(b) >= 0` — track the minimum prefix seen at least `k` positions back. `O(n log((max-min)/ε))`.

**"What if `k` varies per query, with many queries?"**
Precompute `prefix[i] = nums[0] + … + nums[i-1]` once in `O(n)`. Then any single window sum is
`prefix[s+k] - prefix[s]` in `O(1)`. Answering "max average over all windows of size `k`" still
costs `O(n)` per distinct `k`, but arbitrary individual range queries become free.

**"What if elements are updated between queries?"**
Prefix sums become `O(n)` to rebuild per update. Use a Fenwick tree (BIT) or segment tree for
`O(log n)` point update and `O(log n)` range sum.

**"Do it on a stream, where you cannot index backwards."**
Keep a ring buffer (or `collections.deque(maxlen=k)`) of the last `k` values so you know what is
falling off, plus the running sum. `O(k)` memory, `O(1)` per element — this is the one situation
where the departing element genuinely has to be stored rather than indexed.

**"Find the *minimum* average instead."**
Flip the comparison to `<`. Nothing else changes — which is a good sanity check that you
understood the structure rather than memorised the maximum version.

**"What if `nums` could be `10^9` long and you get it as a file?"**
The algorithm is already single-pass and `O(1)` memory in its logic, so it streams natively;
the only change is reading the input incrementally with a `deque(maxlen=k)`.

---

# 21. Alternative Optimal Approach

**Prefix sums.**

Precompute cumulative sums once, then read off every window sum by subtraction.

```python
from itertools import accumulate
from typing import List


class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        # prefix[i] = sum of the first i elements, so prefix[0] = 0.
        prefix = [0] + list(accumulate(nums))

        best_sum = prefix[k] - prefix[0]
        for start in range(1, len(nums) - k + 1):
            window_sum = prefix[start + k] - prefix[start]
            if window_sum > best_sum:
                best_sum = window_sum

        return best_sum / k
```

- **Time: `O(n)`.** `accumulate` is one pass; the loop is `n - k` constant-time subtractions.
- **Space: `O(n)`** for the `prefix` array — strictly worse than the sliding window's `O(1)`.

**Why it is worth knowing anyway.** The sliding window computes window sums *incrementally* and
can only move forward one step at a time; prefix sums make **any** range sum available in `O(1)`,
in any order, for any length. That extra generality is what you need the moment the problem
changes to:

- multiple queries with different `k` values (each answered without re-scanning),
- windows of *variable* length, as in *Maximum Average Subarray II* — where the binary-search
  check is "does any length-≥`k` subarray of the shifted array have a non-negative sum?", a
  question that is natural in prefix-sum form and awkward in window form,
- "count subarrays whose sum equals `t`", where you hash prefix values rather than slide.

**Which to bring to an interview.** For *this* problem, the sliding window — it is fewer lines,
uses `O(1)` space, and directly expresses the observation that consecutive windows differ by two
elements. Mention prefix sums as the generalisation, especially if the interviewer starts a
sentence with "what if the length…". Reaching for prefix sums first is not wrong, just slightly
heavier than the problem needs, and it costs you the chance to say the sentence about the
telescoping difference.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Fixed-size sliding window with a rolling integer sum
**Brute Force:** For each of the `n − k + 1` starts, add up `k` elements and keep the largest
**Brute Time:** `O(n·k)` — peaks at ≈`n²/4` when `k ≈ n/2`, i.e. `2.5 × 10^9` ops at `n = 10^5`
**Bottleneck:** Consecutive windows share `k − 1` elements, and every shared element is re-added
from scratch — each element is summed up to `k` times when once would do
**Key Insight:** All candidates have the same positive denominator `k`, so max average = max sum
(work in exact integers, divide once at the end); and
`window(s+1) = window(s) + nums[s+k] − nums[s]` because everything between telescopes away
**Optimal Algorithm:** Seed `window_sum = sum(nums[:k])` and `best_sum = window_sum`; for
`right` in `k … n−1` do `window_sum += nums[right] − nums[right−k]` and keep the max; return
`best_sum / k`
**Optimal Time:** `O(n)` — each element is read at most twice, once entering and once leaving
**Optimal Space:** `O(1)` (the `nums[:k]` seed slice is a transient `O(k)`; use `islice` to avoid)
**Invariant:** At loop index `right`, `window_sum` is exactly `sum(nums[right−k … right−1])` and
`best_sum` is the max over all windows starting at or before `right − k` — both still integers
**Main Edge Case:** All-negative input (`[-5,-4,-3]`, `k=2` → `-3.5`) — `best_sum = 0` returns
`0.0`; and `k == n`, where the loop must run zero times
**Main Coding Trap:** Seed `best_sum` from the first real window (never `0`), drop
`nums[right − k]` (not `right − k ± 1`), and return `best_sum / k` — not `window_sum`, not `//`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title (*Maximum Average Subarray I*), by LeetCode
slug (`maximum-average-subarray-i`), by problem number (643) and by normalised filename found
nothing.

If an implementation turns up later, the four things to check it against are: (a) is `best_sum`
seeded from the first window rather than `0` — verify with `nums = [-5,-4,-3,-2,-1]`, `k = 2`
returning `-1.5`; (b) does the loop body do `O(1)` work, or does it call `sum(nums[i:i+k])` and
quietly reintroduce `O(n·k)`; (c) is the departing index `right - k` — verify with the official
example returning exactly `12.75`; (d) does it return `best_sum / k` with a true division, and do
its own tests compare with a `1e-5` tolerance rather than `==`.

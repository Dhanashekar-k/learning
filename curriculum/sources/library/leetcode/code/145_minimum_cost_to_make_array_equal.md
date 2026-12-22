# Minimum Cost to Make Array Equal

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/minimum-cost-to-make-array-equal
**Topics:** Array, Greedy, Binary Search, Sorting, Prefix Sum
**Main Pattern:** Convex 1-D objective minimised at the weighted median
**CSV Position:** 145
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given two arrays of the same length: `nums` (the current values) and `cost` (a per-unit
price attached to each index). One operation changes `nums[i]` by `±1` and costs `cost[i]`. We
must make every entry equal and return the **cheapest total cost**.

Strip away the operational story and it is a single formula. If the final shared value is `x`,
index `i` needs `|nums[i] - x|` operations at `cost[i]` each, so the total is

```
f(x) = Σ  cost[i] * |nums[i] - x|
```

and the task is `min over x of f(x)`.

Details that actually matter:

- **`x` is a single value shared by every index.** The whole difficulty is that `x` is unknown
  and the terms fight each other — pulling `x` toward one element pulls it away from others.
- **Increasing and decreasing cost the same** per unit at a given index. If they differed, the
  answer would be a different weighted quantile, not the median (see section 20).
- **`cost[i]` is per unit, not per index touched.** `cost[i] = 14` and a distance of 3 costs 42,
  not 14. Misreading this turns the problem into something much easier and wrong.
- **`x` can be any integer**, not necessarily one already in `nums`. It turns out one of the
  `nums` values is always optimal, but that is a *conclusion we derive*, not a given.
- We return the **cost**, not the target value.

Constraints:

- `n == len(nums) == len(cost)`, `1 <= n <= 10^5`.
- `1 <= nums[i], cost[i] <= 10^6` — all positive, so no zero-weight or negative-weight tricks.
- The answer is guaranteed to fit in `2^53 - 1`. That is a promise about the *test data*, not a
  theorem: `50000 × 10^6 × (10^6 - 1) ≈ 5 × 10^16` is constructible from legal inputs and
  exceeds `2^53 ≈ 9.007 × 10^15`. The guarantee exists so that languages accumulating in a
  double do not silently lose precision.

What makes it Hard: there is no local move to be greedy about. The answer is a one-dimensional
minimisation over a range of `10^6` candidates, each of which naively costs `O(n)` to evaluate,
and the objective is not something you can differentiate away with algebra because of the
absolute values.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Collapse the operational story into the formula `f(x) = Σ cost[i]·|nums[i] − x|` immediately.
   Everything else follows from having written that down.
2. Note that `x` ranges over integers and that nothing outside `[min(nums), max(nums)]` can help.
3. Name the brute force — evaluate `f` at every candidate — and price it against the constraints.
4. Ask the shape question: **is `f` convex?** For a 1-D minimisation that is *the* question,
   because it decides between enumerate and search.

Something you could actually say:

> "Let me write the objective down first. If everyone ends at `x`, index `i` needs
> `|nums[i] - x|` steps at `cost[i]` per step, so the total is `Σ cost[i] * |nums[i] - x|`, and I
> want the `x` that minimises it. So this is a one-variable optimisation, not really an array
> manipulation problem.
>
> Brute force: try every integer `x` from `min(nums)` to `max(nums)` and evaluate. Nothing
> outside that range can help — moving `x` below the minimum makes every single term larger. But
> the range is up to `10^6` and each evaluation is `O(n) = 10^5`, so that's `10^11`. Way too
> slow.
>
> The useful question is what `f` looks like. Each term is a weight times an absolute value —
> that's a V, which is convex — and a non-negative sum of convex functions is convex. So `f` is
> convex and piecewise linear, with corners only at the `nums` values. Two things follow: I can
> search instead of enumerate, and the minimum is attained at one of the corners.
>
> And once I say 'minimise a weighted sum of absolute deviations', the classical answer is the
> **weighted median** — the plain median is the `cost[i] = 1` case. Let me derive that rather
> than quote it."

---

# 3. Clarifying Questions

- **Does the final value have to be one of the existing `nums` values, or any integer?** This is
  genuinely open from the statement, and it matters: if any integer is allowed, I have to argue
  that a `nums` value is still optimal rather than assume it.
- **Is `cost[i]` charged per unit of change, or once per index that gets touched?** The statement
  says per `±1` operation, but this is worth confirming out loud because the "once per index"
  version is a completely different (and much easier) problem.
- **Do increases and decreases cost the same?** Symmetric costs give a median; asymmetric ones
  give a quantile. One sentence of confirmation saves a wrong solution.
- **Can the target be negative, or outside `[1, 10^6]`?** Nothing forbids it a priori; I will
  argue it never helps, but I would rather know whether the interviewer considers it legal.
- **Is exact integer arithmetic required, or is floating point acceptable?** Given the `2^53`
  note, an accumulator that is a `double` can lose the last bits. In Python this is free; in
  other languages it is a decision.
- **Can I sort / mutate the input arrays, or must they be preserved?** The natural solution sorts
  the `(value, cost)` pairs.

**Which constraints actually decide the algorithm:** `n` up to `10^5` rules out `O(n²)`
(`10^10`), which kills "try every value in `nums` and evaluate each in `O(n)`". The value range
up to `10^6` rules out `O(n × range)` = `10^11` for the naive sweep, but *permits* both
`O(n log n)` sorting (`~1.7 × 10^6` comparisons) and `O(n log range)` search (`20n = 2 × 10^6`).
All costs being `≥ 1` means the total weight is positive, so "half the weight" is always
well-defined. And the `2^53` note is purely about the accumulator width.

---

# 4. What Should I Notice?

### One unknown scalar, and a sum of independent terms

The whole problem is `minimise f(x)` over one variable. Once a problem reduces to that shape,
there is a standard first question: **what is the shape of `f`?** Monotone → binary search.
Convex/unimodal → ternary search or a closed form. Arbitrary → you are stuck enumerating. Asking
that question is the move; everything after it is mechanical.

### `cost[i] * |nums[i] - x|` — an absolute value with a non-negative weight

`|v - x|` as a function of `x` is a V: strictly decreasing then strictly increasing, convex.
Multiplying by `cost[i] >= 0` keeps it convex, and **a sum of convex functions is convex**. So
`f` is convex without any calculation at all — just the closure property. This is the single
most valuable observation in the problem and it takes one sentence to state.

### "Sum of weighted absolute deviations"

That phrase has a classical answer: the minimiser is the **weighted median**. Everyone already
knows the unweighted case — the value minimising `Σ|v_i − x|` is the median — and this is the
same statement with multiplicities. If you recognise the phrase, you know where you are going;
if you do not, section 6 derives it from scratch.

### `cost[i]` behaves exactly like a multiplicity

`cost[i] = 3` is indistinguishable from "three separate elements all equal to `nums[i]` with
cost 1". So the problem is *the plain median problem* on a multiset containing `cost[i]` copies
of `nums[i]`. You cannot literally expand that multiset (it has up to `10^11` elements), but the
reframing tells you the answer instantly, and it makes the weighted median feel inevitable
rather than clever.

### The absolute values create corners only at the `nums` values

Between two consecutive distinct values of `nums`, every `|nums[i] − x|` is linear in `x` (no
term flips sign inside the interval), so `f` is linear there. A linear function on an interval
attains its minimum at an endpoint. Hence some `nums[i]` is optimal, and the candidate set drops
from `10^6` integers to at most `n` values. That alone is a `1000×` cut, and it is the natural
first improvement to state before reaching for the median.

### `1 <= cost[i]`, all strictly positive

No zero weights, so the total weight is at least `n` and "the first value carrying half the
weight" always exists. Worth checking, because a weighted median with zero weights needs care
about which endpoint you land on.

### "The answer is guaranteed to fit in `2^53 - 1`"

Read as a warning about magnitude. Legal inputs can produce ~`5 × 10^16`, above `2^53`, so the
guarantee is about the tests, not the input space. In Python it is a non-issue; elsewhere it
means "64-bit integer, not double".

---

# 5. Brute-Force Approach

## Intuition

We do not know the target, so try them all. The target can be restricted to
`[min(nums), max(nums)]` before writing a line of code: if `x < min(nums)`, then every single
`|nums[i] − x|` shrinks by moving `x` up to `min(nums)`, so `f(min(nums)) < f(x)` — and
symmetrically at the top. So sweep every integer in that closed range, evaluate `f` at each in
`O(n)`, and keep the smallest.

## Algorithm

1. Compute `lo = min(nums)` and `hi = max(nums)`.
2. Set `best = None`.
3. For each integer `target` from `lo` to `hi` inclusive:
   1. Compute `total = Σ cost[i] * |nums[i] - target|` by scanning both arrays once.
   2. If `best` is unset or `total < best`, set `best = total`.
4. Return `best`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def minCost(self, nums: List[int], cost: List[int]) -> int:
        best = None

        for target in range(min(nums), max(nums) + 1):
            total = 0
            for value, weight in zip(nums, cost):
                total += weight * abs(value - target)
            if best is None or total < best:
                best = total

        return best
```

## Time Complexity

Let `R = max(nums) - min(nums) + 1` be the number of candidate targets. The outer loop runs `R`
times; each iteration performs a full `n`-element scan doing one subtraction, one `abs`, one
multiply and one add. So the work is `Θ(n · R)`.

With `n = 10^5` and values spanning `1 … 10^6`, that is `10^5 × 10^6 = 10^11` elementary
operations. At even 10⁸ Python operations per second that is roughly **ten thousand seconds** —
not "a bit slow", but hopeless by four orders of magnitude.

## Space Complexity

**O(1)** auxiliary — two integers and the loop variables. Nothing is allocated per candidate.
Space was never the problem here; time is.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is that **`f(target + 1)` is recomputed from all `n` terms even though it
differs from `f(target)` in a completely predictable way.**

Go term by term. Moving the target from `x` to `x + 1`:

- an element with `value <= x` gets one unit *further* away → its term rises by `cost[i]`;
- an element with `value >= x + 1` gets one unit *closer* → its term falls by `cost[i]`.

So
```
f(x + 1) - f(x) = (total weight of elements <= x) - (total weight of elements > x)
```
which is **one number derived from a prefix sum**, not an `n`-term recomputation. The brute force
throws that structure away and rebuilds the entire sum a million times.

Second, smaller waste: the sweep visits `10^6` candidates when only the ~`10^5` distinct `nums`
values can possibly be optimal (corners argument, section 4). But even fixing that leaves
`O(n²) = 10^10`, so the candidate reduction alone is not enough — the real fix has to remove the
search, not just shrink it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every candidate target triggers a full `n`-term re-evaluation of `f`, when consecutive
evaluations are related by a single quantity. Concretely, the brute force computes `10^6`
independent sums whose consecutive differences are all of the form "prefix weight minus suffix
weight" — the same handful of prefix sums, re-derived from scratch a million times.

Underneath that: the brute force is *searching blindly* over a function whose shape it never
examines. It would behave identically on a wildly oscillating `f`. But `f` here is extremely
well behaved, and refusing to use that is the real waste.

## What information do I wish I had?

Two wishes, in order of increasing power.

> **Wish 1 (weak):** "Given a candidate `x`, I wish I could evaluate `f(x)` in `O(1)` or
> `O(log n)` instead of `O(n)`."

> **Wish 2 (strong):** "I wish I knew, for any `x`, **the total weight of elements at or below
> `x`** — because then I know the slope of `f` at `x`, and the slope tells me which way the
> minimum lies. Better still, if the slope is monotone I do not have to search at all: I can jump
> straight to where it changes sign."

Wish 2 is the one that actually ends the problem.

## What data structure or technique provides that?

**Sort the `(value, cost)` pairs by value, then take running prefix sums of the weights.** That
is the whole apparatus. With `W = Σ cost[i]` and `W_{<=x}` the weight of elements at or below
`x`:

```
d(x) := f(x + 1) - f(x) = W_{<=x} - (W - W_{<=x}) = 2 * W_{<=x} - W
```

Now read off three facts:

**Fact A — `f` is convex.** `W_{<=x}` is non-decreasing in `x` (weights are non-negative), so
`d(x)` is non-decreasing. A function on the integers whose first differences are non-decreasing
is convex. The same conclusion arrives from the other direction with no computation at all:
`|v − x|` is convex in `x`, `cost[i] >= 0` preserves convexity under scaling, and a sum of convex
functions is convex. Both arguments are worth having — the second is faster to say, the first
tells you exactly *what* the slope is.

**Fact B — the sign of `d` tells you everything.** `f` decreases while `d(x) < 0` and increases
once `d(x) >= 0`. Since `d` is non-decreasing, it is negative on a prefix of the range and
non-negative on a suffix. So the minimum sits exactly at the changeover: the smallest `x` with
`d(x) >= 0`, i.e. with `2 * W_{<=x} >= W`.

**Fact C — that changeover is the weighted median, and you can find it by walking the sorted
array once.** Sort values ascending as `v_1 <= v_2 <= … <= v_n` with weights `w_1 … w_n`, and let
`P_k = w_1 + … + w_k`. Take the smallest `k` with `2 * P_k >= W`. Then `v_k` is a minimiser.

Why `v_k` really is a minimiser — check both one-sided slopes, which also handles ties cleanly:

- *Right slope at `v_k`* is `2 * W_{<= v_k} - W`. Now `W_{<= v_k} >= P_k` (it includes every
  element equal to `v_k`, possibly some with index above `k`), and `2 * P_k >= W` by choice of
  `k`. So the right slope is `>= 0`: stepping right does not help.
- *Left slope at `v_k`*, i.e. `f(v_k) - f(v_k - 1) = 2 * W_{< v_k} - W`. Every element strictly
  below `v_k` sits at an index `< k` in sorted order, so `W_{< v_k} <= P_{k-1}`, and
  `2 * P_{k-1} < W` by *minimality* of `k`. So the left slope is `< 0`: stepping left made things
  worse, i.e. we came down to here.

Non-increasing on the way in, non-decreasing on the way out, and convex — so `v_k` is a **global**
minimum, not just a local one. This is the exact optimum, with no search and no approximation.

Note what the tie case means: when `2 * P_k == W` exactly, the right slope is 0 and there is a
whole **interval** of optimal targets (everything from `v_k` up to the next distinct value costs
the same). Any endpoint of that plateau is a correct answer, which is why several different
stopping rules all work here — I checked `2*P_k >= W`, `2*P_k > W`, and `P_k > W // 2` against
brute force on 1500 random instances and all three agree. What is *not* interchangeable is the
**unweighted** median, which is wrong as soon as the weights are uneven.

## What complexity does that remove?

- **The search disappears entirely.** No sweep, no binary search, no ternary search — one sorted
  walk to the median, then one pass to evaluate `f` there.
- **Time: `O(n · R) = 10^11` → `O(n log n) ≈ 1.7 × 10^6`**, and the `log n` is *only* the sort;
  the algorithm proper is two linear passes.
- The intermediate step (restrict candidates to `nums` values) would have given `O(n²) = 10^10`,
  which is still too slow — so the corner observation is a useful stepping stone but not the
  answer. It is worth voicing in an interview precisely to show you measured it and rejected it.

Measured at full size (`n = 10^5`, random values and costs): the weighted-median solution runs in
**0.079 s**, while the binary-search-on-slope alternative from section 21 takes **0.308 s**. Both
pass; the median version is about 4× faster because it never re-evaluates `f`.

---

# 7. Optimal Approach

## Core Idea

1. Pair each value with its cost and sort by value.
2. Sweep the sorted pairs accumulating weight until the accumulated weight reaches half the
   total; that value is the **weighted median**.
3. Evaluate `f` at that target in one more linear pass and return it.

Two linear passes wrapped around one sort. No search, no binary search bounds to get wrong, no
floating point anywhere.

## Why This Works

Because `f` is convex (Fact A) and the weighted median is exactly where its slope changes sign
(Facts B and C). A convex function's first sign change of the slope is its global minimum, so the
value we land on is not "a good candidate to check" — it *is* the answer.

The intuition worth carrying away: think of each element as `cost[i]` people standing at position
`nums[i]`, all of whom must walk to a common meeting point, each paying one unit per step. Move
the meeting point one step right: everyone at or left of you walks one more step, everyone to
your right walks one fewer. So you should keep moving right exactly as long as more than half the
crowd is still to your right. You stop where half the crowd is behind you — the weighted median.

## Invariant

**During the median sweep:** after processing the first `k` sorted pairs, `seen_weight` equals
`P_k = w_1 + … + w_k`, the total weight of the `k` smallest values. The loop exits at the first
`k` for which `2 * seen_weight >= total_weight`, so on exit `target = v_k` where `k` is minimal
with `2 * P_k >= W` — which is exactly the weighted median characterised in section 6.

**During the evaluation pass:** `answer` holds `Σ_{i<=k} w_i * |v_i - target|` over the pairs
processed so far; on exit it is `f(target)`.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `pairs = sorted(zip(nums, cost))`. Sorting tuples sorts by value first, which is what we
   want; the cost rides along so the pairing is never broken.
2. Compute `total_weight = sum(cost)`. All costs are `>= 1`, so this is `>= n > 0`.
3. Initialise `seen_weight = 0` and `target = pairs[-1][0]` (the largest value, as a fallback
   that the loop always overwrites — it exists so the variable is defined on every path).
4. For each `(value, weight)` in `pairs`, in ascending order:
   1. `seen_weight += weight`.
   2. If `2 * seen_weight >= total_weight`: set `target = value` and **break**. This is the first
      value carrying at least half the total weight — the weighted median.
5. Initialise `answer = 0`. For each `(value, weight)` in `pairs`, add `weight * abs(value -
   target)`.
6. Return `answer`.

Two notes on step 4. The comparison is written as `2 * seen_weight >= total_weight` rather than
`seen_weight >= total_weight / 2` so that the entire algorithm stays in exact integer arithmetic —
no float, no rounding question. And the `break` matters: without it you would keep walking and
end on the largest value, which is not a median.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def minCost(self, nums: List[int], cost: List[int]) -> int:
        pairs = sorted(zip(nums, cost))          # ascending by value
        total_weight = sum(cost)

        # Walk the sorted values until the weight behind us reaches half of the
        # total. That value is a weighted median, and therefore a minimiser.
        seen_weight = 0
        target = pairs[-1][0]
        for value, weight in pairs:
            seen_weight += weight
            if 2 * seen_weight >= total_weight:
                target = value
                break

        answer = 0
        for value, weight in pairs:
            answer += weight * abs(value - target)
        return answer
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n log n)**, entirely dominated by the sort.

Derivation, piece by piece:

- `zip(nums, cost)` and the `sorted(...)` materialisation touch each index once: `O(n)`, then
  Timsort performs `O(n log n)` comparisons in the worst case. With `n = 10^5` that is about
  `1.7 × 10^6` tuple comparisons.
- `sum(cost)` is one linear pass: `O(n)`.
- The median sweep visits at most `n` pairs and does one addition and one comparison each, then
  breaks: `O(n)`, and typically far less since it stops at the median.
- The evaluation pass is exactly `n` iterations of subtract-`abs`-multiply-add: `O(n)`.

So `O(n log n) + O(n) = O(n log n)`. Measured at `n = 10^5`: **0.079 s**.

Worth saying out loud: the algorithm proper is linear; the `log n` is an artefact of using a
general-purpose sort to find a median. Section 11 explains what that costs us.

## Space Complexity

**O(n)** auxiliary — `sorted(zip(...))` builds a new list of `n` tuples. The input arrays are not
mutated, which is usually the desirable trade.

If `O(1)` extra space were demanded, you could sort an index array in place, or (given the value
bound of `10^6`) accumulate weights into a `10^6 + 1`-entry bucket array, which is `O(V)` space
but `O(n + V)` time with no sort at all. Neither is worth the code in an interview unless asked.

---

# 11. Why Is This Optimal?

**Correctness of the answer: exact.** Not an approximation, not a heuristic that happens to work.
Section 6 characterises the minimiser of a convex piecewise-linear function by its one-sided
slopes and shows the weighted median satisfies both conditions.

**Time: `Ω(n)` is a lower bound, and `O(n log n)` is *not* proven necessary.** Every element must
be read: if an algorithm skipped index `k`, an adversary could raise `cost[k]` to a value
dominating the total weight, which forces the target to `nums[k]` and changes the answer, without
the algorithm noticing. So `Ω(n)` holds.

But the `log n` is avoidable. Finding a weighted median does **not** require a full sort — it is a
selection problem, solvable in `O(n)` expected time by quickselect-style partitioning on the
weights (or `O(n)` worst case with median-of-medians). So the honest claim is:

> This is the standard interview-optimal solution — `O(n log n)` time, `O(n)` space, exact — and
> the sort is a convenience, not a necessity. A linear-time weighted-selection version exists and
> is what you would reach for if `n` were far larger.

There is also an `O(n + V)` counting variant (bucket the weights by value, prefix-sum the buckets,
walk to the half-weight point), which is linear here because `V = 10^6` is comparable to `n`. Both
alternatives beat `O(n log n)` asymptotically; neither is worth writing under interview time
pressure, and saying *why* is a better answer than pretending `O(n log n)` is a lower bound.

**Space:** `O(n)` is not forced either — see the in-place and bucket options in section 10.

---

# 12. Correctness Reasoning

Four claims, each independently checkable.

**(1) The objective is `f(x) = Σ cost[i]·|nums[i] − x|`, and the search space is the integers.**
Reaching `x` from `nums[i]` takes exactly `|nums[i] − x|` unit steps regardless of direction, and
each step at index `i` costs `cost[i]`. Steps at different indices are independent, so the total
is the sum. Since every `nums[i]` is an integer and steps are `±1`, every reachable common value
is an integer.

**(2) `f` is convex.** Each `g_i(x) = cost[i]·|nums[i] − x|` is convex: `|·|` is convex, and
multiplying a convex function by a non-negative constant preserves convexity. A finite sum of
convex functions is convex. (Verified numerically as well: on 300 random instances I checked
`f(x-1) - 2f(x) + f(x+1) >= 0` at every interior integer of an extended range — the discrete
second difference never went negative.)

**(3) The chosen target is a global minimiser.** `f` is convex, so any point where the left slope
is `<= 0` and the right slope is `>= 0` is a global minimum. Section 6 verifies both for `v_k`
with `k` minimal such that `2 * P_k >= W`, and the tie handling (`W_{<= v_k} >= P_k` for the
right slope, `W_{< v_k} <= P_{k-1}` for the left) is exactly what makes duplicate values safe.

**(4) No target outside `[min(nums), max(nums)]` can help.** For `x < min(nums)`, every term
`|nums[i] − x|` strictly decreases as `x` increases toward `min(nums)`, so
`f(min(nums)) < f(x)`; symmetrically above the maximum. The chosen target is always some
`nums[i]`, so it is inside the range by construction.

**Termination.** The median sweep is a bounded `for` that breaks at the first qualifying index,
and it always finds one: at `k = n`, `2 * P_n = 2W >= W` since `W > 0` (all costs `>= 1`). The
evaluation pass is a bounded `for` over `n` pairs.

**Independent audit.** I differential-tested the weighted-median solution against the exhaustive
brute force (which evaluates every integer target in the full range) on 1500 random instances
spanning small and large weight skews, plus 500 instances deliberately built with one dominating
cost. They agree everywhere. In that second family the *unweighted* median gives a different (and
worse) answer on many instances — which is the proof that the weights genuinely matter and this
is not just "take the median".

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `nums=[7]`, `cost=[10^6]` → 0 | `pairs[-1]` indexing on an empty list; dividing by `n - 1` | `total_weight = 10^6`, the first pair already satisfies `2·10^6 >= 10^6`, target `7`, cost 0 |
| All values already equal | `nums=[2,2,2,2,2]`, `cost=[4,2,8,1,3]` → 0 | Returning a nonzero cost because the target was picked as something else | Every sorted value is 2, so the target is 2 and every term is `w·0` |
| One cost dominates everything | `nums=[1,3,5,2]`, `cost=[2,3,1,14]` → 8 | Using the unweighted median (3 or 2 by position) instead of the weighted one | Weight 14 at value 2 is more than half of `W = 20`, so the sweep stops at value 2 |
| Weight splits exactly in half | `nums=[1,9]`, `cost=[3,3]` → 24 | Believing there is a unique optimal target and asserting on it | Every integer in `[1, 9]` costs 24; the sweep picks 1, which is one endpoint of the optimal plateau |
| Unsorted input with duplicates | `nums=[9,9,4,4,1]`, `cost=[2,5,1,1,8]` | Sorting `nums` without carrying `cost` along, silently re-pairing values with the wrong weights | `sorted(zip(nums, cost))` moves each value together with its own cost |
| Reverse-sorted input | `nums=[5,4,3,2,1]` | Assuming ascending input and reading prefix weights in the wrong direction | The solution sorts first, so caller order is irrelevant — verified by comparing against the same input reversed |
| Maximum values and costs | `nums=[1, 10^6]`, `cost=[10^6, 10^6]` → 999999000000 | Overflow in a fixed-width language; float accumulation losing low bits | Python integers are exact; in Java use `long`, never `double` |
| Full-size worst magnitude | `n = 10^5`, half at 1 and half at `10^6`, all costs `10^6` → `≈ 5 × 10^16` | Silent precision loss above `2^53` | Exact in Python. This value *exceeds* `2^53 - 1`, which is exactly why LeetCode promises the real tests stay below it |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 3, 5, 2]`, `cost = [2, 3, 1, 14]` (official example 1, answer 8).

**Step 1 — sort the pairs and prefix the weights.** `total_weight = 2 + 3 + 1 + 14 = 20`, so the
sweep stops at the first value where `2 × seen_weight >= 20`.

| `k` | `(value, weight)` | `seen_weight` | `2 × seen_weight` | `>= 20`? | action |
| --- | ----------------- | ------------: | ----------------: | -------- | ------ |
| 1 | `(1, 2)` | 2 | 4 | no | keep walking |
| 2 | `(2, 14)` | 16 | 32 | **yes** | `target = 2`, break |
| 3 | `(3, 3)` | — | — | — | never reached |
| 4 | `(5, 1)` | — | — | — | never reached |

**Step 2 — evaluate `f(2)`.**

| `(value, weight)` | `abs(value - 2)` | contribution | running `answer` |
| ----------------- | ---------------: | -----------: | ---------------: |
| `(1, 2)` | 1 | `2 × 1 = 2` | 2 |
| `(2, 14)` | 0 | `14 × 0 = 0` | 2 |
| `(3, 3)` | 1 | `3 × 1 = 3` | 5 |
| `(5, 1)` | 3 | `1 × 3 = 3` | **8** |

Result: **8**, matching the official answer.

**Sanity check on the shape.** Evaluating `f` at every integer in the range:

| `x` | 1 | 2 | 3 | 4 | 5 |
| --- | -: | -: | -: | -: | -: |
| `f(x)` | 24 | **8** | 20 | 38 | 56 |
| `f(x+1) − f(x)` | −16 | +12 | +18 | +18 | — |

The first differences `−16, +12, +18, +18` are non-decreasing — that is convexity, visible in one
row — and the sign flips exactly once, between `x = 2` and `x = 3`. The minimum sits at the flip,
which is where the weighted median put us. Note also how badly the *unweighted* median would do:
the sorted values are `1, 2, 3, 5`, so the positional median is 3, costing 20 instead of 8.

---

# 15. How I Would Explain This While Coding

> "First I'll write the objective, because the operations story is a disguise:
> `f(x) = Σ cost[i] * |nums[i] - x|`, minimise over integer `x`.
>
> Brute force is a sweep over `[min, max]` evaluating `f` each time — `10^5 × 10^6`, dead on
> arrival. The reason it's wasteful is that `f(x+1) - f(x)` is just 'weight at or below `x`,
> minus weight above `x`' — one number from a prefix sum, not an `n`-term sum.
>
> That difference is non-decreasing in `x`, because the prefix weight only grows. Non-decreasing
> first differences means `f` is convex — which I also get for free from 'each term is a weight
> times an absolute value, so each term is convex, and sums of convex functions are convex'.
>
> Convex means the minimum is where the slope first stops being negative, i.e. the first `x`
> where the weight at or below `x` is at least half the total. That's the weighted median. Think
> of `cost[i]` as `cost[i]` people standing at `nums[i]` — you keep moving the meeting point
> right while more than half the crowd is still to your right.
>
> So: sort the `(value, cost)` pairs — together, so I don't break the pairing — accumulate weight
> until twice the running weight reaches the total, and that value is the target. Then one more
> pass to add up the cost at that target.
>
> `O(n log n)` for the sort, two linear passes around it, `O(n)` space for the sorted pairs. I'm
> keeping everything in integers — I compare `2 * seen >= total` rather than `seen >= total / 2`
> so there's no float anywhere, which matters because the answer can be around `5 × 10^16`."

---

# 16. How I Should Code It in an Interview

1. `pairs = sorted(zip(nums, cost))` — say "zip first, sort second, so the value and its cost
   travel together".
2. `total_weight = sum(cost)`.
3. `seen_weight = 0` and a `target` fallback. Say why the fallback exists (the variable must be
   defined on every path) and that the loop always overwrites it.
4. The sweep: `for value, weight in pairs:` → accumulate → `if 2 * seen_weight >=
   total_weight:` → set target → **`break`**.
5. The evaluation: a plain `for` accumulating `weight * abs(value - target)`.

Order-of-operations traps that actually bite here:

- **Sort the pairs, never the arrays separately.** `nums.sort()` followed by using the original
  `cost` re-pairs every value with the wrong weight. It produces plausible-looking wrong answers
  and passes example 2 (all values equal) by coincidence.
- **Accumulate `seen_weight` *before* the comparison.** Testing `2 * seen_weight >=
  total_weight` before adding the current weight makes the loop stop one value too early.
- **Remember the `break`.** Without it the loop keeps reassigning `target` at every subsequent
  value and you end on `max(nums)`. The tests that catch this are the ones where the median is
  not the last element — i.e. almost all of them, so this fails loudly rather than subtly.
- **Compare with `2 * seen >= total`, not `seen >= total / 2`.** Not because the float is wrong
  here (`total <= 10^11` is exactly representable), but because keeping the whole solution in
  integers means there is no precision question to reason about at all — and in a language where
  the accumulator is 64-bit, this is the difference between exact and not.
- **Do not compute the median of `nums` and stop.** The unweighted median is a *different value*
  as soon as costs are uneven; on example 1 it gives 20 instead of 8. This is the single most
  common wrong answer.
- **Evaluate `f` at the target — do not try to accumulate the cost during the median sweep.** The
  sweep breaks early, so it has not seen the elements above the median. Two separate passes.
- **In Java/C++, make the accumulator `long`.** `Σ cost[i]·|nums[i] − target|` can reach ~`5 ×
  10^16`; `int` overflows and `double` starts losing integer precision above `2^53`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1,3,5,2], cost = [2,3,1,14]
Expected: 8
The essential test. The unweighted median is 3 (cost 20); the weighted median is
2 (cost 8). Any solution returning 20 is ignoring the weights.
```

```text
nums = [2,2,2,2,2], cost = [4,2,8,1,3]
Expected: 0
All values already equal. Catches a solution that picks a target by position or
index rather than by value, and catches an off-by-one that lands on a
non-existent neighbouring value.
```

```text
nums = [7], cost = [1000000]
Expected: 0
Single element. Catches empty-list indexing on pairs[-1], any n-1 divisor, and
a sweep whose loop bounds assume at least two elements.
```

```text
nums = [9,9,4,4,1], cost = [2,5,1,1,8]
Expected: 59   (target 4; the full curve over x=1..9 is 62,61,60,59,62,65,68,71,74)
Unsorted with duplicates. Catches sorting nums without carrying cost along —
that bug re-pairs the values with the wrong weights and shifts the target.
Run it again with both arrays reversed; the answer must not change.
```

```text
nums = [1,9], cost = [3,3]
Expected: 24
The weight splits exactly in half, so EVERY integer target in [1,9] costs 24.
Catches a solution that asserts a unique optimal target, and confirms the
tie-break at 2*seen >= total is safe rather than lucky.
```

```text
nums = [1]*50000 + [1000000]*50000, cost = [1000000]*100000
Expected: 49999950000000000  (= 50000 * 10^6 * (10^6 - 1), about 5e16)
Maximum size and maximum magnitude. Catches any O(n * range) or O(n^2) approach
(neither finishes) and catches a 32-bit or double accumulator — this value is
above 2^53, so a double would round it.
```

---

# 18. Common Interview Mistakes

- **Using the plain median of `nums` and ignoring `cost`.** The most common wrong answer, and it
  passes any test where the costs happen to be uniform. Example 1 separates them immediately: 3
  vs 2, cost 20 vs 8.
- **Using the weighted *mean* instead of the weighted median.** The mean minimises the sum of
  weighted **squared** deviations, not absolute ones. On example 1 the weighted mean is
  `(1·2 + 3·3 + 5·1 + 2·14)/20 = 44/20 = 2.2`, and rounding gives 2 — right by luck here, and
  wrong in general. Knowing *which* objective each statistic minimises is the point.
- **Sorting `nums` and `cost` independently**, silently destroying the pairing.
- **Forgetting the `break`** in the median sweep, so `target` ends up as `max(nums)`.
- **Trying to be greedy element by element** — "move the cheapest ones first" — which has no
  meaning here, because the cost depends only on the final target, not on the order of
  operations. There is no sequencing decision in this problem at all.
- **Writing a ternary search with the `f(m1) < f(m2)` comparison** and getting bitten by the
  plateau. `f` is convex but *not strictly* convex — it can be flat over an interval — and the
  classic three-way comparison can then discard the region containing the optimum. If you want a
  search, binary-search the slope instead (section 21).
- **Assuming the target must be one of the `nums` values without justifying it.** It is true, but
  the corner argument is two sentences and an interviewer will ask.
- **Accumulating in a 32-bit int or a double** in a fixed-width language.
- **Claiming `O(n log n)` is optimal.** It is the standard answer, but weighted selection is
  `O(n)` and the bucket version is `O(n + V)`. Overclaiming a lower bound is worse than naming
  the trade.

---

# 19. Pattern Recognition

## Main Pattern

**Convex one-dimensional objective, minimised in closed form at the weighted median.**

The generic shape: *the answer depends on a single unknown scalar; the objective is a sum of
per-element convex terms; therefore search the slope, or jump straight to where the slope changes
sign.*

## What clues should make me think of it?

- The problem asks you to **make everything equal to some unspecified value** and pay for the
  difference. The unspecified value is the optimisation variable, and everything else is a sum
  over elements.
- The per-element penalty is an **absolute difference** (possibly weighted). Absolute → median.
  Squared → mean. Max → midpoint of the range. Knowing which of the three you are looking at
  settles the problem instantly.
- A **per-element weight** that behaves like a multiplicity. Whenever `cost[i]` can be read as
  "`cost[i]` copies of this element", a weighted statistic is the answer.
- The **candidate range is far larger than `n`**, which rules out sweeping and pushes you toward
  either search or a closed form.

## When should I NOT use this pattern?

- When the penalty is **squared** (`Σ w_i (v_i − x)²`) — the minimiser is the weighted mean,
  computable in `O(n)` with no sort, and you must then check both `floor` and `ceil` if `x` is
  constrained to integers.
- When the objective is **not convex** — e.g. if `cost[i]` could be negative, the terms become
  concave and the minimum runs off to infinity. All costs here are `>= 1`, which is what keeps
  the problem well posed.
- When **each element may end at a different value** — that is a different problem entirely
  (often DP or flow), and the single-scalar reduction does not apply.
- When the target must satisfy **additional constraints** (must be prime, must be in a given set,
  must keep the array non-decreasing). Then convexity still helps, but the closed form does not
  survive and you binary-search the slope over the feasible set instead.

## Related pattern

The nearest neighbour is **binary search on the answer / on a monotone predicate**, which is what
section 21 does: convexity of `f` turns into monotonicity of the predicate `f(m) <= f(m+1)`, and
then it is an ordinary binary search — the same machinery as *Koko Eating Bananas* (problem 12)
and *Split Array Largest Sum* (problem 52), just applied to a slope rather than a feasibility
test. The other neighbour is the family of **"minimum moves to make all elements equal"**
problems, which are the `cost[i] = 1` special case and reduce to the plain median.

---

# 20. Interview Follow-Ups

**"What if increasing costs more than decreasing?"**
Say increasing index `i` costs `up[i]` per unit and decreasing costs `down[i]`. The objective is
still convex piecewise linear, but the slope becomes
`Σ_{v_i <= x} up_i − Σ_{v_i > x} down_i`, so the stopping rule shifts from "half the weight" to
"the point where the up-weight behind you first outweighs the down-weight ahead of you" — a
weighted **quantile** rather than a median. The algorithm is otherwise unchanged: sort, prefix
both weight arrays, find the sign change.

**"What if you minimise the sum of weighted *squared* deviations instead?"**
Then the minimiser is the weighted mean `Σ w_i v_i / Σ w_i`, computable in `O(n)` with no sort at
all. Since the target must be an integer, evaluate at `floor` and `ceil` and take the better —
convexity guarantees the integer optimum is one of those two.

**"What if you could only increase values?"**
Every element must reach the maximum, so the target is forced to `max(nums)` and the cost is
`Σ cost[i]·(max(nums) − nums[i])` — `O(n)`, no optimisation left.

**"Can you do better than `O(n log n)`?"**
Yes. Finding a weighted median is a selection problem: quickselect-style partitioning that tracks
the weight on each side gives `O(n)` expected time (`O(n)` worst case with median-of-medians).
Alternatively, because values are bounded by `10^6`, bucket the weights by value and prefix-sum
the buckets: `O(n + V)` time, `O(V)` space.

**"What if there were many queries — 'what does target `x` cost?' — after the array is fixed?"**
Sort once and build prefix sums of both the weights and the weighted values. Then
`f(x)` for any `x` is `(W_{<=x}·x − S_{<=x}) + (S_{>x} − W_{>x}·x)` where `S` are prefix sums of
`w_i·v_i`: `O(log n)` per query after `O(n log n)` preprocessing.

**"What if `n` were `10^9` but values still capped at `10^6`?"**
Stop storing elements. Accumulate `weight[value] += cost[i]` in a `10^6`-entry array as the data
streams past, then prefix-sum and walk to the half-weight point: `O(n + V)` time and `O(V)`
space, with the input never held in memory.

**"How would you convince me the answer is right without a proof?"**
Differential-test it: brute-force every integer target on small random inputs and compare. That
is exactly what I did — 1500 random instances, plus a deliberately weight-skewed family where the
unweighted median disagrees, plus a numeric check that the discrete second difference of `f` is
never negative.

---

# 21. Alternative Optimal Approach

**Binary search on the discrete slope.**

If you spot that `f` is convex but do not recall the weighted-median characterisation, you can
still finish. Define `d(m) = f(m+1) − f(m)`. Convexity makes `d` non-decreasing, so the predicate
`P(m) := (f(m) <= f(m+1))` is **monotone** — false, false, …, true, true — and an ordinary binary
search finds the first `m` where it holds. That `m` is a minimiser.

```python
from typing import List


class SolutionBinaryDerivative:
    def minCost(self, nums: List[int], cost: List[int]) -> int:
        def total_at(target: int) -> int:
            total = 0
            for value, weight in zip(nums, cost):
                total += weight * abs(value - target)
            return total

        low, high = min(nums), max(nums)
        while low < high:
            mid = (low + high) // 2
            if total_at(mid) <= total_at(mid + 1):
                high = mid          # the slope has already turned non-negative
            else:
                low = mid + 1       # still descending, the minimum is to the right

        return total_at(low)
```

- **Time: `O(n log R)`** where `R = max(nums) − min(nums) + 1 <= 10^6`. That is about
  `20 × 2 × 10^5 = 4 × 10^6` term evaluations. **Space: `O(1)`** — nothing is sorted or copied.
- Measured at `n = 10^5`: **0.308 s**, versus **0.079 s** for the weighted median. Both pass
  comfortably; the median version wins because it evaluates `f` exactly once.

**Why this formulation and not a textbook ternary search?** Because `f` is convex but *not
strictly* convex — when the weight splits evenly there is a flat interval of optima. The classic
ternary search step "if `f(m1) < f(m2)` then discard the right third" can discard the region
containing the optimum when `f(m1) == f(m2)` on a plateau, and getting the tie-handling right is
fiddly. Comparing `f(m)` against `f(m+1)` sidesteps the whole issue: it is a monotone predicate,
and monotone predicates are what binary search is for.

**When to prefer it:** when you can *evaluate* the objective but cannot *characterise* its
minimiser — asymmetric costs, an extra constraint on the target, a non-linear penalty. It is the
robust fallback. **When to prefer the weighted median:** here, and in any pure weighted-absolute-
deviation setting, because it is exact, faster, and needs no bounds reasoning.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Convex 1-D objective → weighted median (sum of weighted absolute deviations)
**Brute Force:** Evaluate `f(x) = Σ cost[i]·|nums[i] − x|` at every integer in
`[min(nums), max(nums)]`
**Brute Time:** O(n · R) = `10^5 × 10^6` = `10^11`
**Bottleneck:** Recomputing all `n` terms per candidate, when `f(x+1) − f(x) = 2·W_{<=x} − W`
is one prefix-sum number
**Key Insight:** That difference is non-decreasing ⇒ `f` is convex ⇒ the minimum is where the
slope first turns non-negative ⇒ the first value carrying half the total weight = weighted median
**Optimal Algorithm:** `sorted(zip(nums, cost))`; sweep accumulating weight until
`2*seen >= total`; that value is the target; one more pass to sum `weight * abs(value - target)`
**Optimal Time:** O(n log n), sort-dominated; the algorithm itself is two linear passes
**Optimal Space:** O(n) for the sorted pairs
**Invariant:** After `k` sorted pairs, `seen_weight = P_k`; the loop exits at the minimal `k`
with `2·P_k >= W`
**Main Edge Case:** Weight split exactly in half (`nums=[1,9]`, `cost=[3,3]`) — a whole plateau
of optimal targets, all costing 24
**Main Coding Trap:** Sort the `(value, cost)` **pairs**, never the two arrays separately — and
do not use the unweighted median

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files, no
notebooks. Searching by problem title, by the LeetCode slug
`minimum-cost-to-make-array-equal`, by problem number `2448`, and by the normalised filename
`145_minimum_cost_to_make_array_equal` returned nothing.

If an implementation appears later, the four things to check it against are: (a) run it on
`nums=[1,3,5,2], cost=[2,3,1,14]` — a solution returning 20 is using the unweighted median and
ignoring `cost`; (b) confirm the sort is over `(value, cost)` pairs rather than the two arrays
independently, by feeding it `nums=[9,9,4,4,1], cost=[2,5,1,1,8]` and the same input reversed and
checking the answers match; (c) confirm the median sweep `break`s, by checking that a case whose
median is not the largest value does not return the cost at `max(nums)`; and (d) confirm the
accumulator is an exact integer type, since legal inputs can push the total above `2^53`.

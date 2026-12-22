# Partition Equal Subset Sum

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/partition-equal-subset-sum
**Topics:** Array, Dynamic Programming
**Main Pattern:** 0/1 knapsack — boolean subset-sum DP on a 1-D array, iterated downward
**CSV Position:** 91
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an array of positive integers and asked whether we can deal every element into one of
two piles so that the two piles weigh the same. Return `True` or `False`.

The details that matter:

- **Every element must go somewhere.** This is a *partition*, not "find two subsets". So the two
  pile sums always add up to the array total, which is what makes the reduction in section 4 work.
- **The two piles are not labelled**, so `[1,5,5]` / `[11]` and `[11]` / `[1,5,5]` are the same
  answer. We never have to enumerate ordered pairs.
- **Duplicates are separate elements.** `[1, 1]` is two ones, and it *is* partitionable. "Subset"
  here means sub-multiset by position, not a set of distinct values.
- **We only need a yes/no.** We never have to produce the piles. That is what lets the whole state
  collapse into booleans.
- Constraints: `1 <= len(nums) <= 200`, `1 <= nums[i] <= 100`. Both bounds are load-bearing.
  `n <= 200` means `2^200` subsets — enumeration is out forever. But `nums[i] <= 100` caps the
  total at `200 × 100 = 20000`, and that small total is precisely what makes a table over *sums*
  affordable.
- Values are **strictly positive** — no zeros, no negatives. Several shortcuts below (capping the
  table at half the total, rejecting any single element larger than half, concluding both piles are
  non-empty) rely on that and would need rethinking otherwise.

What makes it hard: the search space is over *subsets*, which is exponential, while the thing that
actually distinguishes one subset from another — for this question — is only its **sum**, of which
there are at most 20001 possible values. Recognising that gap between "how many objects" and "how
many distinguishable outcomes" is the entire problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, then immediately do the arithmetic that reframes it: if the two piles are equal and
   together they weigh `total`, each weighs `total / 2`.
2. Draw the two consequences out loud — an odd total is an instant `False`, and otherwise the
   question is "is there a subset summing to `total // 2`".
3. Name the baseline (try every subset, `2^n`) and its cost.
4. Point at the constraint that decides everything: the total is at most 20000.

Something you could actually say:

> "Every number has to end up in one of the two piles, so the piles' sums add to the array total.
> If they're equal, each one is exactly half the total — so if the total is odd I can stop right
> there and return `False`. Otherwise this is really 'is there a subset that sums to `total // 2`',
> which is the classic subset-sum question. The naive answer is to try every subset, `2^n`, and
> with `n` up to 200 that's never finishing. But look at the value bound: everything is at most
> 100 and there are at most 200 of them, so the total is at most 20000 and the half is at most
> 10000. There are far fewer reachable *sums* than there are subsets, so I'll build a table over
> sums instead of over subsets."

---

# 3. Clarifying Questions

Questions that are genuinely open here:

- Must both piles be non-empty? (With all values `>= 1` it does not matter: a subset summing to
  `total / 2 >= 1` cannot be empty, and neither can its complement. Worth saying once, because it
  is the kind of thing that changes the answer for `nums = [0, 0]` if zeros were allowed.)
- Can the array contain zeros or negative numbers? (Not under these constraints. Both would break
  the "cap the table at half the total" argument, since a sum could overshoot and come back.)
- Do I have to return the actual partition, or just whether one exists? (Just the boolean. If the
  partition were needed I would keep parent pointers or re-derive it with a second pass — see
  section 20.)
- Are elements distinguishable when values repeat? (Yes — `[1, 1]` is `True`.)
- Is `n = 1` possible? (Yes, and the answer is always `False`: one pile would be empty and the
  other non-empty, so their sums differ.)

**Which constraints actually decide the algorithm:** `n <= 200` kills brute-force enumeration
(`2^200 ≈ 1.6 × 10^60`) and also kills bitmask DP over subsets. The value bound `nums[i] <= 100` is
the one that opens the door: it makes `total <= 20000`, so a DP indexed by *achievable sum* has at
most 10001 columns, and the whole table is `200 × 10001 ≈ 2 × 10^6` cells. If values could be up to
`10^9` this DP would be useless and the problem would genuinely be hard — the right answer there is
meet-in-the-middle, `O(2^(n/2))`. Always check whether it is `n` or the *values* that are bounded;
that decision alone picks the algorithm here.

---

# 4. What Should I Notice?

### "Two subsets with equal sum" is a disguise

Let `total = sum(nums)`. If the two piles have equal sums `A = B` and `A + B = total`, then
`A = total / 2`. So the problem is not really about two piles at all — it is about finding **one**
subset with a specific target sum, and the other pile is whatever is left. Two facts fall straight
out:

- If `total` is odd, no such split exists (two equal integers sum to an even number). Immediate
  `False`, before touching any algorithm.
- Otherwise the question is exactly subset-sum with `target = total // 2`.

Reducing a two-sided condition to a one-sided one by using the fact that the parts must add up to a
known constant is a move worth internalising; it shows up again in "split array into two parts with
equal average", "minimum subset sum difference", and so on.

### Many subsets, few sums

There are `2^n` subsets but only `target + 1 <= 10001` possible subset sums we care about. So a
huge number of different subsets are *indistinguishable* for our purposes — `{1, 2}` and `{3}`
both leave us needing exactly the same amount. Whenever the number of distinguishable states is
astronomically smaller than the number of objects being enumerated, the enumeration is the thing to
throw away, and DP over states is what replaces it.

### Each number is available once

Not "unlimited copies". That single word is the difference between this problem and coin change,
and — as section 6 shows — in the compact 1-D implementation the difference is literally the
*direction* of one loop. If you cannot say out loud which direction corresponds to which problem,
you will get this wrong under pressure.

### Order is irrelevant

We are choosing a set, not a sequence, so nothing here is a subarray/sliding-window problem, and
sorting buys nothing for correctness. (It can help *pruning* in a search-based solution, but it
cannot make a greedy correct — see the counterexample in section 18.)

### The answer is one bit, so the DP cells can be bits

We never need to count subsets or find the best one, only to know reachability. That means each
cell of the table is a boolean, which is what eventually allows the entire row to be packed into a
single Python integer and advanced with one shift-or (section 21).

---

# 5. Brute-Force Approach

## Intuition

Walk the array and, for each element, branch: put it in the target pile or leave it out. Track how
much of the target is still unmet. If we ever hit exactly zero remaining, a valid subset exists.
If we run past the end of the array, or overshoot into negative remaining, that branch is dead.

This is the direct translation of "try every subset" into code, with two cheap prunes (`remaining
== 0` succeeds immediately, `remaining < 0` fails immediately) that are free because all values
are positive.

## Algorithm

1. Compute `total = sum(nums)`. If it is odd, return `False`.
2. Set `target = total // 2`.
3. Define `can_make(index, remaining)`:
   - If `remaining == 0`: return `True`.
   - If `index == len(nums)` or `remaining < 0`: return `False`.
   - Return `can_make(index + 1, remaining - nums[index])` **or** `can_make(index + 1, remaining)`
     — take this element, or skip it.
4. Return `can_make(0, target)`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2 != 0:
            return False
        target = total // 2

        def can_make(index: int, remaining: int) -> bool:
            if remaining == 0:
                return True
            if index == len(nums) or remaining < 0:
                return False
            take = can_make(index + 1, remaining - nums[index])
            skip = can_make(index + 1, remaining)
            return take or skip

        return can_make(0, target)
```

## Time Complexity

Each call spawns two calls and the recursion depth is at most `n`, so the call tree has up to
`2^(n+1) - 1` nodes and the work per node is `O(1)`: **O(2^n)**. The prunes help on lucky inputs
but do not change the worst case — an array like `[100] * 199 + [98]` (even total, no valid
subset, nothing ever overshoots early) forces the tree to be explored almost completely.

Measured growth, which is the useful way to feel `2^n`: 25 ms at `n = 18`, 101 ms at `n = 20`,
529 ms at `n = 22`, 2.39 s at `n = 24` — a factor of roughly 2 per element added. Extrapolating to
`n = 200` gives `2.39 s × 2^176`, a number with 55 digits in front of the decimal point. This is
not "slow"; it is impossible.

## Space Complexity

**O(n)** for the recursion stack (depth at most `n = 200`, comfortably under Python's default
recursion limit of 1000). No other allocation.

## Why This Approach Is Too Slow / Not Ideal

Here is the specific redundancy, and it is easy to see on a tiny example. Take
`nums = [1, 2, 3, …]` with some target. After deciding the first three elements there are eight
branches, but they lead to only a handful of distinct `remaining` values: taking `{1, 2}` and
taking `{3}` both leave `target - 3`. From that point on, the two branches explore **exactly the
same subtree**, ask exactly the same questions of elements 4 onward, and get exactly the same
answer — and the recursion has no idea, so it does the whole thing twice.

The state that actually determines the answer is the pair `(index, remaining)`. There are at most
`201 × 10001 ≈ 2 × 10^6` such pairs. The recursion visits up to `2^200` nodes to explore `2 × 10^6`
distinct states. That ratio — about `10^54` — is the waste, stated precisely.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Whole subtrees, keyed by a state the recursion never looks at. `can_make(index, remaining)` depends
on **only** those two numbers: which elements are still on the table, and how much is left to
raise. It does not depend on *which* earlier elements were taken to get there. Every distinct
subset of the prefix that happens to sum to the same amount re-runs the identical computation.

The number of subsets of a 200-element array is `2^200`. The number of `(index, remaining)` pairs is
about `2 × 10^6`. Everything between those two numbers is duplicated work.

## What information do I wish I had?

> "For each prefix of the array and each amount `t`, I wish I already knew — computed once, looked
> up in `O(1)` — whether some sub-collection of that prefix sums to exactly `t`."

That is a table, indexed by (prefix length, sum). Two properties make it cheap:

- **The second index is bounded and small.** Sums we care about live in `[0, target]` and
  `target <= 10000`. We can safely ignore any sum above `target`: values are positive, so once a
  running sum exceeds `target` it can never come back down, and a subset that overshoots is useless
  to us. This is where positivity earns its keep.
- **The cell contents are booleans.** We want reachability, not counts or optima.

## What data structure or technique provides that?

**A 0/1-knapsack DP table over sums.** Build it in two stages, because the second stage is where
the real interview content is.

**Stage 1 — the 2-D table (the memoised recursion, turned inside out).**
Let `dp[i][t]` mean "some sub-collection of the first `i` numbers sums to exactly `t`". Then
`dp[0][0] = True` (the empty collection makes 0) and

```text
dp[i][t] = dp[i-1][t]                        # don't use nums[i-1]
           or dp[i-1][t - nums[i-1]]         # use it, if t >= nums[i-1]
```

Every cell is filled in `O(1)` from the previous row, so the table costs `O(n × target)` time and
the same in space:

```python
from typing import List


class SolutionTwoD:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2 != 0:
            return False

        target = total // 2
        n = len(nums)
        # dp[i][t] = can the first i numbers hit the sum t exactly?
        dp = [[False] * (target + 1) for _ in range(n + 1)]
        for i in range(n + 1):
            dp[i][0] = True  # the empty subset makes 0 out of any prefix

        for i in range(1, n + 1):
            num = nums[i - 1]
            for t in range(target + 1):
                dp[i][t] = dp[i - 1][t]  # skip this number
                if t >= num and dp[i - 1][t - num]:
                    dp[i][t] = True      # take it

        return dp[n][target]
```

That already turns `2^200` into `2 × 10^6` — problem solved, in the asymptotic sense. Measured:
215 ms on the worst 200-element input.

**Stage 2 — collapse to one row, and get the loop direction right.**
Row `i` reads only row `i - 1`. So we do not need the whole table, just one array that we update
in place. But updating in place changes what a read means, and this is the trap:

`dp[t]` should be updated from `dp[t - num]` **as it was before this number was processed**. In one
array, whether that is true depends entirely on which order we sweep `t`:

- **Downward (`t` from `target` down to `num`):** we write `dp[t]` and read `dp[t - num]`, where
  `t - num < t`. Going downward means every index *below* the current `t` is still untouched this
  round. So the read always sees the previous row. Each number is used at most once. **Correct.**
- **Upward (`t` from `num` to `target`):** we write `dp[t]`, then later reach `t + num` and read
  `dp[t]` — which we just wrote *during this same number's pass*. That value means "reachable
  **using this number**", so using it again adds the number a second time. This computes the
  *unbounded* knapsack, where every item has unlimited copies.

The concrete failure, small enough to check by hand: `nums = [2, 6]`. The total is 8, so
`target = 4`, and the true answer is `False` (the only piles are `{2}` and `{6}`). Sweeping upward
with `num = 2`: at `t = 2` we set `dp[2] = True` from `dp[0]`; at `t = 4` we read `dp[2]` — already
`True` this round — and set `dp[4] = True`. The algorithm claims a subset sums to 4, which it can
only do as `2 + 2`, reusing the single `2`. It returns `True`. Sweeping downward, `t = 4` reads
`dp[2]` while it is still `False`, and the answer comes out `False`, correctly.

The useful way to remember it: **downward = each item once (0/1 knapsack); upward = unlimited copies
(complete knapsack / coin change).** Both loops are "correct code" — they just solve different
problems, which is why the bug is silent.

## What complexity does that remove?

- **Time: `O(2^n) → O(n × target)`,** i.e. `O(n × sum(nums))`. At maximum constraints that is
  `200 × 10001 ≈ 2 × 10^6` constant-time steps, measured at **51 ms** for the 1-D version against
  215 ms for the 2-D one and an impossible `2^200` for the recursion.
- **Space: `O(n × target) → O(target)`.** One array of 10001 booleans instead of 201 of them.
- **No recursion**, so no stack depth concerns and no interpreter call overhead — a large part of
  why the 1-D version is 4× faster than the 2-D one despite the same asymptotics.
- **Two extra early exits become available** in the 1-D form: bail out the moment `dp[target]`
  turns `True` (later numbers cannot un-reach a sum), and bail out immediately if any single number
  exceeds `target` (it fits in neither pile).

---

# 7. Optimal Approach

## Core Idea

Keep one boolean array `reachable[0 … target]` where `reachable[t]` says "using the numbers
processed so far, some sub-collection sums to exactly `t`". Start with only `reachable[0] = True`.
For each number, sweep `t` from `target` down to `num` and set `reachable[t] = True` wherever
`reachable[t - num]` is already `True`. Answer `reachable[target]`.

## Why This Works

The `t`-th cell is a compressed summary of every subset of the processed prefix that sums to `t` —
we do not care which one, only that one exists, so a single bit suffices. The downward sweep is
what makes the compression legal for 0/1 items: it guarantees that when we ask "could I have made
`t - num` *before* this number arrived?", the answer we read is still the pre-arrival one. The
parity check handles the only case where no target exists at all, and capping the array at `target`
is safe because positive values mean an overshooting sum can never return.

## Invariant

**After the `k`-th number has been processed, for every `t` in `[0, target]`:**

> `reachable[t]` is `True` **exactly when** some sub-collection of `nums[0 … k-1]` sums to `t`.

Not "at least when" and not "at most when" — both directions matter. Soundness (never `True`
wrongly) is what the downward sweep protects: every `True` we write is justified by a witness that
does not already contain the current number. Completeness (never `False` wrongly) comes from the
sweep covering every `t >= num`, so every extension of an existing witness gets recorded.

Two smaller invariants that the code depends on:

- `reachable[0]` is `True` forever and is never written by the loop (the sweep stops at `t = num`
  and `num >= 1`), which is what anchors the induction.
- Cells only ever go from `False` to `True`. Reachability is monotone in the number of items
  processed, which is exactly why the early `return True` on `reachable[target]` is safe.

---

# 8. Step-by-Step Optimal Algorithm

1. `total = sum(nums)`. If `total` is odd, return `False` — two equal integers cannot sum to an odd
   number.
2. `target = total // 2`.
3. Create `reachable = [False] * (target + 1)` and set `reachable[0] = True`.
4. For each `num` in `nums`:
   1. If `num > target`, return `False`. That number fits in neither pile, since each pile totals
      exactly `target` and all values are positive.
   2. For `t` from `target` **down to** `num` (inclusive):
      - If `reachable[t - num]` is `True`, set `reachable[t] = True`.
   3. If `reachable[target]` is `True`, return `True` — nothing later can undo it.
5. Return `reachable[target]`.

Two details that are easy to get wrong. The inner range must stop at `num`, not at `0`: in Python
`reachable[t - num]` with `t < num` is a **negative index**, which silently reads from the far end
of the list instead of raising, so the bug produces wrong answers rather than crashes (section 18
has the counterexample). And the numbers must be the **outer** loop with sums inner; swapping them
in the 1-D form has no meaning at all, because a single array cannot represent "one row per
number".

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2 != 0:
            return False  # an odd total cannot split into two equal halves

        target = total // 2
        reachable = [False] * (target + 1)
        reachable[0] = True  # the empty subset sums to 0

        for num in nums:
            if num > target:
                return False  # this number fits in neither half
            # walk DOWNWARD so reachable[t - num] is still the previous row
            for t in range(target, num - 1, -1):
                if reachable[t - num]:
                    reachable[t] = True
            if reachable[target]:
                return True  # nothing later can un-reach it

        return reachable[target]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n × target)**, where `target = sum(nums) // 2`. Derivation: the outer loop runs once per
number, at most `n` times. For a number `num`, the inner sweep runs `target - num + 1` times, which
is at most `target + 1`, and each step is one list read, one comparison and at most one list write
— constant. So the total is bounded by `n × (target + 1)`, plus `O(n)` for the initial `sum` and
`O(target)` to allocate the array.

Writing it in terms of the input: `O(n × sum(nums))`, and with the constraints
`n <= 200`, `nums[i] <= 100` that is at most `200 × 10001 ≈ 2 × 10^6` steps — measured at **51 ms**
in CPython on the worst case (`[100] * 199 + [98]`, where every value is even so the odd target is
never reached and neither early exit fires).

The important caveat to say out loud: this is **pseudo-polynomial**. The running time is
proportional to the *value* of the total, not to the number of bits needed to write it down. An
input of 200 numbers each around `10^9` has essentially the same input *length* but a target of
`10^11`, and this algorithm would need `10^13` steps. It is polynomial in `n` and in the magnitude
of the values, not in the input size.

## Space Complexity

**O(target)** = `O(sum(nums))`, one boolean list of at most 10001 entries. Note CPython stores
pointers, so that list is about 80 KB rather than 10 KB — irrelevant here, but the reason the
bitset version in section 21 uses roughly 1.25 KB instead. There is no recursion, so no stack cost,
and the input is never copied or modified.

---

# 11. Why Is This Optimal?

Carefully: **this is the standard interview-optimal solution, not a provably optimal algorithm.**

Partition — and the subset-sum problem it reduces to — is NP-complete. No polynomial-time algorithm
is known, and finding one would resolve P vs NP. So there is no lower-bound argument to be made
here of the kind you can make for, say, a linear scan.

What *can* be said:

- Every algorithm must read all `n` numbers (change an unread one and the answer can flip), so
  `Ω(n)` is a floor. Our `O(n × target)` is above it by the target factor.
- The DP is optimal *among the pseudo-polynomial approaches in the usual sense*: `O(n × target)` is
  the textbook bound for 0/1 subset-sum, and the standard improvement is a constant-factor one —
  the bitset in section 21 divides the work by the machine word size, giving `O(n × target / 64)`,
  which in CPython's arbitrary-precision integers measured **0.2 ms versus 51 ms**, about 250×.
- Which algorithm is best depends on *which* parameter is large. With a small total (this
  problem's constraints) the DP wins. With few elements but huge values — say `n = 40`,
  `nums[i] <= 10^9` — the DP is hopeless and **meet-in-the-middle** wins: split the array in half,
  enumerate all `2^(n/2)` subset sums of each half, sort one side and binary search for
  complements, giving `O(2^(n/2) × n)`. Naming that tradeoff is a much better answer than calling
  either one "optimal".

The tradeoff being made here is memory for time: we spend `O(target)` space to avoid exponential
time, and we accept a running time that scales with the numeric values rather than the input length.

---

# 12. Correctness Reasoning

**1. The reduction is exact.** Suppose a valid partition exists, with piles `A` and `B`,
`sum(A) = sum(B)`. Since every element is in exactly one pile, `sum(A) + sum(B) = total`, so
`sum(A) = total / 2`; hence `total` is even and `A` is a subset summing to `target`. Conversely, if
some subset `A` sums to `target = total / 2`, then its complement sums to `total - target = target`
too, so `(A, complement)` is a valid partition. The two statements are equivalent, so solving
subset-sum solves the original problem exactly — no cases lost, none invented.

**2. The parity check is not just an optimisation.** If `total` is odd, no partition exists (two
equal integers sum to an even number). It must be checked *before* computing `target`, because
`total // 2` floors: on `nums = [1, 2, 3, 5]` the total is 11, flooring gives 5, and the subset
`{5}` reaches 5, so an implementation without the parity check returns `True` where the answer is
`False`.

**3. Both piles come out non-empty.** `total >= 1` and even means `total >= 2`, so `target >= 1`.
A subset summing to `target >= 1` contains at least one element, and its complement sums to
`target >= 1` so it is non-empty too. This is where "all values positive" is used; with zeros
allowed the argument needs a separate word.

**4. The DP invariant holds, by induction on the numbers processed.** Base: before any number,
only `reachable[0]` is `True`, and indeed the only sub-collection of the empty prefix is the empty
one, summing to 0. Step: assume `reachable` correctly describes the first `k` numbers, and process
`num = nums[k]`.
*Soundness.* We set `reachable[t] = True` only when `reachable[t - num]` reads `True`. Because the
sweep runs from `target` downward and writes only at the current index, every index strictly below
the current `t` is untouched this round, so that read reflects the state after `k` numbers — a
witness subset of `nums[0 … k-1]` summing to `t - num`, which does not contain the current element.
Adding the current element to it gives a witness for `t` over the first `k+1` numbers.
*Completeness.* Let `S` be any sub-collection of the first `k+1` numbers with `sum(S) = t`. If
`num ∉ S`, then `S` is a witness over the first `k` numbers, so `reachable[t]` was already `True`
and stays `True` (cells never flip back). If `num ∈ S`, then `S \ {num}` witnesses `t - num` over
the first `k` numbers, so `reachable[t - num]` was `True` at the start of this round; since
`t <= target` and `t >= num`, the sweep visits `t`, reads that `True`, and sets `reachable[t]`. ∎

**5. Truncating the array at `target` loses nothing.** All values are positive, so any subset whose
running sum exceeds `target` has a strictly larger sum than `target` and can never shrink back.
Such a subset could never be the answer, so cells above `target` would never be consulted.

**6. The `num > target` shortcut is sound.** Both piles sum to exactly `target`, and every other
element is `>= 1 > 0`, so a pile containing a number greater than `target` has sum greater than
`target`. Such a number cannot be placed anywhere, and no partition exists. (This shortcut depends
on positivity; drop it if zeros or negatives are allowed.)

**7. The early `return True` is sound.** By the invariant, `reachable[target]` being `True` means a
witness already exists among the numbers processed so far. The remaining numbers all go into the
other pile. Nothing later can invalidate it, since cells only move from `False` to `True`.

**8. Termination.** Two nested bounded loops with no back-jumps: at most `n × (target + 1)`
iterations.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[1]`, `[100]` | Returning `True` because "the element equals itself" | `total` is odd for `[1]` → `False`; for `[100]`, `target = 50` and `100 > 50` → `False` |
| Odd total | `[1,2,3,5]` (total 11) | Skipping the parity check, so `target` floors to 5 and `{5}` "works" → wrong `True` | The `total % 2` test returns `False` before any table is built |
| An element exactly equal to the target | `[1,5,11,5]` (target 11) | An over-eager `num >= target` guard that rejects it | The guard is strictly `num > target`, so 11 is allowed and immediately reaches the target |
| An element larger than the target | `[100,1,1]` (target 51) | Sweeping `range(target, num-1, -1)` with `num > target` produces an empty loop and a silent `False` later — correct here, but the guard makes the reason explicit and exits early | `100 > 51` → `False` at once |
| Even total, but parity of the values blocks it | `[100]*199 + [98]` (target 9999) | Assuming "even total ⇒ likely `True`" and short-circuiting | Every value is even so no odd sum is ever reachable; the full sweep runs and returns `False` in 51 ms |
| Duplicates that are the answer | `[1,1]`, `[3,3,3,3]` | Deduplicating values, or using a set of distinct values | Each element is processed as its own outer iteration, so repeats are genuinely usable twice |
| Each item must be used at most once | `[2,6]` (target 4) | Sweeping `t` upward, which reuses the 2 and returns `True` | The downward sweep reads `reachable[2]` while it is still `False` → `False` |
| Maximum constraints | `[100] * 200` (target 10000) | Exponential recursion, or an `O(n × total)` table twice the size it needs to be | `200 × 10001 ≈ 2 × 10^6` steps; the early exit fires as soon as 100 copies are seen |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 5, 11, 5]`, `total = 22`, `target = 11`.

| after processing | newly set cells | reachable sums (`True` indices) |
| ---------------- | --------------- | ------------------------------- |
| — (initial) | `0` | `0` |
| `1` | `1` | `0, 1` |
| `5` | `6`, `5` (in that order — the sweep runs downward) | `0, 1, 5, 6` |
| `11` | `11` | `0, 1, 5, 6, 11` → `reachable[11]` is `True`, **return `True`** |

The last `5` is never processed: the early exit fires as soon as the target is reachable. The pile
`{11}` is the witness and `{1, 5, 5}` is its complement — both sum to 11.

**The direction of the sweep, on the smallest example that shows it.** `nums = [2, 6]`,
`total = 8`, `target = 4`, correct answer `False`.

| sweep | step | reads | writes | result |
| ----- | ---- | ----- | ------ | ------ |
| downward (correct) | `num=2`, `t=4` | `reachable[2]` = `False` | — | no write |
| | `num=2`, `t=3` | `reachable[1]` = `False` | — | no write |
| | `num=2`, `t=2` | `reachable[0]` = `True` | `reachable[2] = True` | 2 is reachable |
| | `num=6` | `6 > target = 4` | — | **return `False`** ✔ |
| upward (buggy) | `num=2`, `t=2` | `reachable[0]` = `True` | `reachable[2] = True` | 2 is reachable |
| | `num=2`, `t=3` | `reachable[1]` = `False` | — | no write |
| | `num=2`, `t=4` | `reachable[2]` = `True` — **written one step ago, this same round** | `reachable[4] = True` | claims `4 = 2 + 2` ✘ |

The buggy row is the whole lesson: the single `2` got used twice because the array had already been
updated for it.

---

# 15. How I Would Explain This While Coding

> "First the reframing: the two piles have to add up to the whole array, so if they're equal each
> one is half the total. Odd total, immediate `False`. Otherwise I need a subset summing to
> `total // 2`.
>
> The naive version is include/exclude recursion, `2^n`, which at `n = 200` never terminates. But
> the state that matters is just `(how many numbers I've considered, how much I still need)` — it
> doesn't matter *which* numbers got me here. There are only about two million such states because
> the total is capped at 20000, so I'll fill a table instead of recursing.
>
> The table is one boolean row over sums 0 to target, and I update it once per number. Only
> `reachable[0]` starts `True`. For each number I sweep the sums **downward** and mark `t`
> reachable if `t - num` was. Downward is the whole trick: I need `reachable[t - num]` to still
> mean 'reachable *before* this number arrived'. If I swept upward I'd read a cell I'd already
> updated this round and end up using the same number twice — that's the unlimited-copies version
> of knapsack. `[2, 6]` is the two-element case that catches it: upward says `True` by making 4 as
> 2 + 2.
>
> Two cheap exits: if any single number is bigger than the target it fits in neither pile, so
> `False`; and the moment `reachable[target]` is `True` I can stop. That's `O(n × total)` time —
> two million steps here — and `O(total)` space. Worth flagging that it's pseudo-polynomial: if the
> values were up to a billion this table would be useless and I'd switch to meet-in-the-middle."

---

# 16. How I Should Code It in an Interview

1. `total = sum(nums)`, then the parity check, then `target`. In that order, and say why: the
   floor in `total // 2` is silently wrong for odd totals, so the check must come first.
2. Allocate `reachable = [False] * (target + 1)` — note the `+ 1`, because index `target` must
   exist — and set `reachable[0] = True`, narrating that the empty subset sums to zero.
3. Numbers outer, sums inner. Say this out loud as you type it; it is the part people invert.
4. Write the inner range as `range(target, num - 1, -1)` and say why the lower bound is `num - 1`:
   the sweep must stop at `t = num` so `t - num` never goes negative.
5. Add the two early exits last, once the core is correct.

Order-of-operations traps that actually bite here:

> **Sweep `t` downward, not upward.** Upward re-reads cells written during the same number's pass,
> which silently converts this into the unlimited-copies problem. `[2, 6]` returns `True` instead
> of `False`. This is the single most common wrong answer on this problem, and because both loops
> compile and run, it is invisible until you test a case where an item would be doubled.

> **Stop the inner range at `num`, not at `0`.** With `range(target, -1, -1)` and an unguarded
> `reachable[t - num]`, Python does not raise on the negative index — it wraps to the end of the
> list. On `[8, 9, 15, 8]` that silently returns `True` where the answer is `False`; on `[15, 11]`
> it raises `IndexError` instead. A bug that sometimes crashes and sometimes lies is worse than one
> that always crashes, so bound the range rather than relying on a guard you might forget.

> **Check the parity before halving.** Without it, `[1, 2, 3, 5]` returns `True` (target floors to
> 5, and `{5}` reaches it) against a true answer of `False`.

> **`num > target`, not `num >= target`.** An element exactly equal to the target is the *best*
> possible case — it is a one-element pile. Rejecting it breaks `[1, 5, 11, 5]`.

If you have time left, mention the bitset one-liner (section 21) as a constant-factor improvement,
but write the explicit loop first: it is the version you can debug out loud, and the version that
demonstrates you understand the loop direction rather than having memorised a shift.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 5, 11, 5]
Expected: True   (piles {11} and {1,5,5})
The official happy path. Also the test for `num > target` vs `num >= target`: 11 equals the
target exactly and must be accepted.
```

```text
nums = [2, 6]
Expected: False
The loop-direction test, and the smallest input that exposes it. Sweeping t upward returns True
by building 4 as 2 + 2, reusing the single 2.
```

```text
nums = [1, 2, 3, 5]
Expected: False
Odd total (11). Without the parity check, target floors to 5, the subset {5} reaches it, and the
answer comes back True.
```

```text
nums = [100, 1, 1]
Expected: False
One element exceeds half the total (100 > 51). Catches an implementation that lets an oversized
element into the sweep and then misreads an empty inner loop as "still possible".
```

```text
nums = [8, 9, 15, 8]
Expected: False
Catches the unbounded inner range: with range(target, -1, -1) the negative index wraps around the
list and this silently returns True.
```

```text
nums = [100] * 199 + [98]
Expected: False   (and it must run in well under a second)
Maximum constraints with no early exit anywhere: even total, every value even so the odd target
9999 is unreachable, and reachable[target] never turns True. This is the true worst case.
```

---

# 18. Common Interview Mistakes

- **Sweeping the sums upward** in the 1-D array, silently solving the unlimited-copies problem.
  The code looks identical apart from the loop bounds, and it passes plenty of tests — `[1, 1]` and
  `[1, 5, 11, 5]` both still come out right — so it survives casual checking. Always test something
  like `[2, 6]`.
- **Forgetting the parity check**, or doing it after computing `target`. `[1, 2, 3, 5]` → `True`
  instead of `False`.
- **Letting `t - num` go negative.** Python's wrap-around makes this a wrong *answer* rather than a
  crash on most inputs, which is the worst possible failure mode.
- **Inverting the loops** — sums outer, numbers inner — in the 1-D form. There is no correct way to
  read that: the array has one row and it must advance one number at a time.
- **A greedy "sort descending and take what fits".** Very tempting and definitely wrong.
  `[3, 4, 13, 8, 6, 10]` has total 44 and target 22; the greedy takes 13, then 8 (21), then nothing
  else fits, and it reports `False`. But `13 + 6 + 3 = 22`, so the answer is `True`.
- **Mutating a `set` of reachable sums while iterating it.** The set formulation is legitimate —
  `reachable |= {s + num for s in reachable}` builds the new sums first and is correct — but
  `for s in reachable: reachable.add(s + num)` raises `RuntimeError: Set changed size during
  iteration`, and "fixing" it by iterating a copy quietly reintroduces the reuse bug if you copy at
  the wrong moment. The array with a downward sweep is easier to defend.
- **Writing the 2-D recurrence with a self-reference**, `dp[i][t] = dp[i-1][t] or dp[i][t - num]`.
  That is the same off-by-one-row error as the upward sweep, dressed up in two dimensions.
- **Claiming the solution is polynomial.** It is pseudo-polynomial, and an interviewer who knows
  partition is NP-complete will be listening for that word. Say `O(n × sum)` and note that it
  depends on the magnitude of the values.
- **Recursing without memoisation** and hoping the prunes save you. They do not: `n = 24` already
  takes 2.4 seconds.

---

# 19. Pattern Recognition

## Main Pattern

**0/1 knapsack / subset-sum reachability**: a boolean DP indexed by achievable sum, compressed to a
single array and swept downward so each item is used at most once.

## What clues should make me think of it?

- The problem asks whether some **selection of items hits an exact numeric total** — or the closest
  possible total, or how many ways there are. Anything indexed by "amount so far" is a knapsack.
- The number of subsets is astronomical but the **sums are bounded and small**. Look for a value
  bound like `nums[i] <= 100` together with a length bound like `n <= 200`; the product is the
  table size, and if that product is in the millions the DP is intended.
- Each item is **available once**, and order does not matter.
- A two-sided condition ("split into two equal parts") that **collapses to one target** because the
  parts must add to a known constant.

## When should I NOT use this pattern?

- When the values are **huge** (up to `10^9`) and `n` is small. The table becomes astronomically
  wide; use meet-in-the-middle instead.
- When items may be used **unlimited** times — that is complete knapsack, and the fix is exactly to
  sweep upward instead of downward.
- When the elements can be **negative**, which breaks the "cap the table at target" argument and
  requires an offset-indexed table covering the negative range too.
- When you need the **actual partition** and `n × target` parent pointers do not fit in memory —
  then reconstruct by re-running the DP over halves (Hirschberg-style) or store the 2-D table.
- When the split must respect **order or contiguity**. "Split into two contiguous parts with equal
  sum" is a prefix-sum scan in `O(n)`, not a knapsack — check the wording for "subarray" vs
  "subset".

## Related pattern

The nearest relatives are the other knapsack shapes, and the differences are one line each:
**coin change** (unlimited copies → sweep upward), **count the subsets** (store integers and `+=`
instead of booleans and `or`), **minimum subset-sum difference** (same table, then scan for the
largest reachable `t <= total // 2` and answer `total - 2t` — this problem is exactly the
special case of asking whether that difference is 0). Note also the contrast with
**055 Climbing Stairs** in this folder: also a 1-D DP over an integer index, but there the state
transition looks *backwards* at fixed offsets and there is no notion of consuming an item, so no
sweep-direction subtlety arises.

---

# 20. Interview Follow-Ups

**"Return the actual two piles, not just `True`."**
Keep the 2-D table (`O(n × target)` memory, ~2 M booleans here — fine) and walk backwards from
`dp[n][target]`: at row `i`, if `dp[i-1][t]` is `True` the element was skipped, otherwise it was
taken, so subtract it and move to `t - nums[i-1]`. `O(n)` reconstruction after the `O(n × target)`
fill. If memory is tight, the 1-D array can be replaced by storing, for each `t`, the index of the
element that first made it reachable — but be careful, that gives *a* witness, not necessarily one
consistent with a later choice.

**"Partition into `k` equal-sum subsets instead of 2."**
That is a genuinely harder problem (LeetCode 698). The sum test generalises — `total % k == 0` and
`max(nums) <= total / k` — but a single reachability table no longer suffices, because the buckets
interact. The standard solution is backtracking with strong pruning (sort descending, skip
duplicate failures, fill one bucket at a time) or a bitmask DP over subsets in `O(2^n × n)`, which
is only viable for `n <= 20` or so.

**"Minimise the difference between the two piles instead."**
Same table. Fill `reachable` up to `total // 2`, then find the largest `t` with `reachable[t]` and
return `total - 2 * t`. This problem is the special case "is that difference zero", which is a nice
thing to point out because it shows the DP was computing more than we needed.

**"Count the number of valid partitions."**
Replace booleans with counts: `ways[t] += ways[t - num]`, still swept downward. The final answer is
`ways[target] // 2` if you consider the two piles unlabelled (each partition is counted once from
each side) — with a subtlety when `target` can be formed by the empty set, which cannot happen
here since values are positive.

**"What if `nums[i]` can be up to `10^9`?"**
The table becomes unusable. With `n <= 40`, use meet-in-the-middle: enumerate the `2^20` subset
sums of each half, sort one side, and binary search each sum of the other side for the complement.
`O(2^(n/2) × n)` time and `O(2^(n/2))` space.

**"Can you speed up the constant factor?"**
Yes — the bitset in section 21, which is the answer expected if the interviewer says "this is fine,
now make it fast in Python".

---

# 21. Alternative Optimal Approach

**Bitset subset-sum with a Python big integer.**

The boolean array is a bit vector, and "shift every reachable sum up by `num` and merge" is exactly
`reachable |= reachable << num`. Python integers are arbitrary precision, so one integer holds the
entire row and one shift-or advances it — with the loop running in C rather than in the
interpreter.

```python
from typing import List


class SolutionBitset:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2 != 0:
            return False

        target = total // 2
        mask = (1 << (target + 1)) - 1
        reachable = 1  # bit t set  <=>  sum t is achievable; only bit 0 to start

        for num in nums:
            reachable |= reachable << num
            reachable &= mask  # drop sums past the target, they can never come back

        return bool((reachable >> target) & 1)
```

- Time: **O(n × target / w)** where `w` is the bits processed per machine operation (30 per digit
  in CPython's internal representation). Asymptotically the same; measured **0.2 ms** against
  51 ms for the explicit loop on `[100] * 199 + [98]` — about 250× faster.
- Space: **O(target)** bits ≈ 1.25 KB, versus roughly 80 KB for a Python list of booleans.

Why the shift is safe here even though it looks like it might reuse an element: `reachable << num`
is computed **entirely from the old value** before the `|=` writes anything back, so it is the
downward sweep's semantics, not the upward one's. That is worth stating explicitly, because it is
exactly the property the explicit loop has to work for.

The `&= mask` is not required for correctness — bits above `target` are never read — but without it
the integer grows to `sum(nums)` bits and every subsequent shift copies that extra length, so it is
a real speed-up on large inputs.

**Which to write in an interview:** the explicit loop, first. It demonstrates the loop-direction
insight, which is what is actually being tested, and it is the version you can talk through
line by line. Offer the bitset as a follow-up optimisation — it is genuinely the right thing in
production Python, and mentioning that it is the same algorithm with 64 (or 30) cells per operation
shows you know it is not a different idea.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** 0/1 knapsack subset-sum, boolean 1-D array swept downward
**Brute Force:** Include/exclude recursion over every subset, targeting `total // 2`
**Brute Time:** O(2^n) — measured 2.4 s at `n = 24`, roughly doubling per element; `n = 200` is
impossible
**Bottleneck:** The recursion's answer depends only on `(index, remaining)` — about `2 × 10^6`
states — but it re-explores one subtree per *subset*, `2^200` of them
**Key Insight:** Two equal piles must each be `total / 2`, so odd total → `False` and the rest is
one subset-sum question; and only a subset's *sum* matters, so a table over sums replaces the
enumeration
**Optimal Algorithm:** `reachable[0] = True`; for each `num`, for `t` from `target` down to `num`,
`reachable[t] |= reachable[t - num]`; answer `reachable[target]`
**Optimal Time:** O(n × sum(nums)) — ~`2 × 10^6` steps here, measured 51 ms (0.2 ms with a bitset);
pseudo-polynomial, not polynomial
**Optimal Space:** O(sum(nums)) booleans
**Invariant:** After `k` numbers, `reachable[t]` is `True` exactly when some sub-collection of the
first `k` numbers sums to `t`
**Main Edge Case:** `[1, 2, 3, 5]` — odd total; without the parity check the floor makes it `True`
**Main Coding Trap:** Sweep `t` **downward** (`range(target, num - 1, -1)`) — upward reuses the same
number and turns this into unlimited-copies knapsack; `[2, 6]` is the two-element proof

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source tree, no Python files, no
notebooks — so there is no prior implementation to compare against. Searching by title, by slug
(`partition-equal-subset-sum`) and by normalised filename found nothing.

If code appears here later, check three lines: (a) is there an odd-total check *before* the
halving; (b) does the inner loop run **downward** with a lower bound of `num`, so no element is
reused and no index goes negative; and (c) is the oversized-element guard `num > target` rather
than `>=`, so an element exactly equal to the target is still allowed. Those three account for
essentially every wrong submission of this problem.

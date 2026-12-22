# House Robber

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/house-robber
**Topics:** Array, Dynamic Programming
**Main Pattern:** Linear DP — "take it or skip it" over a prefix, carried in two rolling scalars
**CSV Position:** 92
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Houses sit in a **straight line**. `nums[i]` is the money in house `i`, and the index order *is*
the street order. We choose a set of houses to rob and must never choose two that are next to
each other. Return the largest total we can take.

Details that actually change the code:

- **"Adjacent" means adjacent in the array** — indices `i` and `i + 1`. Nothing about equal
  values, nothing about distance 2. Houses `i` and `i + 2` are perfectly legal together, and so
  are `i` and `i + 3`.
- **It is a line, not a circle.** House `0` and house `n - 1` are not neighbours. (That is
  *House Robber II*, and the difference is not cosmetic — it changes the answer on `[2, 3, 2]`
  from 4 to 3.)
- **We return a single number**, the total, not the list of houses robbed.
- **Values are non-negative:** `0 <= nums[i] <= 400`. So there is never a reason to skip a house
  because it is worthless. The *only* reason to skip is the adjacency rule. This is worth
  noticing because it makes the running best **non-decreasing** as we move along the street.
- Constraints: `1 <= len(nums) <= 100`. At least one house always exists, so "rob nothing" is
  never the only option, and the answer is at least `max(nums)`.
- Maximum possible answer is `400 × 50 = 20000` — small enough that overflow is a non-issue in
  any language.

What makes it hard is not the rule; it is that the obvious greedy readings are all wrong.
"Take the richest house" fails on `[2, 3, 2]` (3 versus the correct 4). "Take every other house,
picking the better parity" fails on `[2, 1, 1, 2]` (3 versus the correct 4, which needs houses 0
and 3 — **two houses skipped in a row**). Once you accept that the optimal set can leave gaps of
any size, you are forced into an approach that actually considers both choices at each house.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, pinning down that "adjacent" is index adjacency and that the street is a line.
2. Kill the greedy ideas out loud with a two-line counterexample — this is the fastest way to
   show you are not pattern-matching.
3. Point out that each house is a binary choice whose legality depends only on the previous
   house. That single sentence is the whole DP.
4. Name the exponential recursion as the baseline and say you will measure it before fixing it.

Something you could actually say:

> "Every house is take-or-skip, and the only thing stopping me from taking house `i` is having
> taken house `i - 1`. Before I write anything I want to rule out the greedy readings. If I
> always grab the richest house left, `[2, 3, 2]` gives me 3, but taking both 2s gives 4. If I
> take alternating houses and pick the better parity, `[2, 1, 1, 2]` gives me 3, but taking the
> two ends gives 4 — and notice that answer skips *two* houses in a row, so the optimum isn't a
> tidy alternating pattern.
>
> So I'll write the honest recursion: at each house, either rob it and jump two ahead, or skip it
> and move one ahead, and take the max. That's correct, and I expect it's exponential — let me
> pin down exactly how exponential, because that tells me what to fix."

---

# 3. Clarifying Questions

- **Is the street a line or a loop?** The single most important question here, because the loop
  version needs a genuinely different top level.
- Can `nums[i]` be negative? (Not under these constraints — but if it could, I want to confirm
  that robbing nothing is allowed, so the answer floors at 0.)
- Do you want just the total, or the actual houses I robbed? (Reconstruction costs an extra
  array; see section 21.)
- Is "adjacent" strictly `i` and `i + 1`, or is there a wider exclusion radius like "no two
  within 2 houses"? (The recurrence changes by one index; section 20.)
- Is `nums` guaranteed non-empty?
- Am I allowed to mutate `nums`? (I do not need to, but it is worth asking before you reach for
  an in-place DP table.)

**Which constraints actually decide the algorithm.** `n <= 100` is remarkably small — every
polynomial algorithm you can think of passes comfortably, so the constraint is *not* what rules
out the baseline. What rules it out is the recursion's shape: the natural take-or-skip recursion
satisfies `T(n) = T(n-1) + T(n-2)`, which is Fibonacci growth, so at `n = 100` it makes about
`1.85 × 10^21` calls. The constraint that matters for the *code* is `n >= 1`: the single-house
case is exactly where an array-based DP written as `dp[0], dp[1] = nums[0], max(nums[0], nums[1])`
throws `IndexError`. Values bounded by 400 confirm there is no overflow story and, more usefully,
that every value is non-negative.

---

# 4. What Should I Notice?

### The forbidden relation reaches exactly one house

To decide house `i`, the only thing I need to know about everything to my left is: **was house
`i - 1` taken?** Not house `i - 2`, not the count of houses taken, not which ones. A constraint
whose reach is one step is the definition of a DP whose state is one step wide, and that is what
makes an `O(1)`-memory solution possible at all. Whenever a problem's rule couples only
neighbours, start counting how few numbers you need to carry forward.

### Take-or-skip at every position, with a maximum to compute

Two things co-occur here: each element is an independent binary decision, and we want an
optimum rather than a count or an enumeration. That combination — binary choice per position,
local legality constraint, optimise a sum — is the signature of one-dimensional DP. If the
question had asked *how many* legal ways there are to rob, the same structure would give the
Fibonacci counting recurrence instead of a `max`.

### Greedy fails in two different ways, and both counterexamples are tiny

- **Richest-first:** `[2, 3, 2]` → grabbing 3 blocks both neighbours and scores 3; the optimum
  takes both 2s for **4**. Taking a big house can cost you *two* houses, so local value is not a
  safe ranking.
- **Best parity:** `[2, 1, 1, 2]` → even indices sum to 3, odd indices sum to 3, but the optimum
  is houses 0 and 3 for **4**. The optimal set is not an alternating pattern; it can and does
  leave two consecutive houses untouched.

Having both ready means you can dismiss greedy in fifteen seconds instead of arguing about it.

### The number of *legal* selections is already exponential

There are `2^n` subsets, but most are illegal. The count of subsets of a line with no two
adjacent elements is `Fib(n + 2)` — about `1.618^n`. So "enumerate the legal sets" is exponential
even after the constraint prunes it. That number, `φ^n`, is exactly the cost we will measure for
the brute force, and it is not a coincidence: the recursion enumerates precisely those sets.

### Non-negative values make the running best monotone

Since no value hurts, the best total over houses `0..i` can never be worse than the best over
`0..i-1` — the same selection is still available. So the answer is the value at the *end* of the
scan, not a max over everything computed. That is one fewer variable to carry, and it is a fact
you should say out loud rather than silently assume.

### `n <= 100` tells you the fix must be structural, not a micro-optimisation

At `n = 100` the exponential recursion is not "slow", it is `10^21` calls — no constant factor
saves it. Meanwhile literally any polynomial algorithm passes. So the entire task is turning an
exponential recursion into a polynomial one, and the interviewer is watching *how* you do it.

---

# 5. Brute-Force Approach

## Intuition

Transcribe the rules directly. Standing at house `i`, there are exactly two things I can do:

- **Rob it.** Collect `nums[i]`, and house `i + 1` is now off-limits, so continue from `i + 2`.
- **Skip it.** Collect nothing, and continue from `i + 1` with no restriction.

Take whichever gives more. Running off the end of the array yields 0. This needs no insight and
that is exactly why it is the right starting point — it is obviously correct, so any later
solution can be checked against it.

## Algorithm

1. Define `best_from(i)` = the maximum obtainable using only houses `i, i+1, ..., n-1`.
2. If `i >= n`, return 0 — no houses left.
3. Otherwise return `max(nums[i] + best_from(i + 2), best_from(i + 1))`.
4. The answer is `best_from(0)`.

## Python Code

```python
from typing import List


class Solution:
    def rob(self, nums: List[int]) -> int:
        def best_from(i: int) -> int:
            """Maximum money obtainable from houses i, i+1, ..., n-1."""
            if i >= len(nums):
                return 0
            # Rob house i, which puts house i+1 out of reach, or skip it.
            return max(nums[i] + best_from(i + 2), best_from(i + 1))

        return best_from(0)
```

## Time Complexity

Let `C(n)` be the number of calls made on an array of length `n`. Each call does `O(1)` work and
spawns one call on a suffix of length `n - 1` and one on a suffix of length `n - 2`:

```text
C(n) = C(n - 1) + C(n - 2) + 1,     C(0) = C(-1) = 1
```

That is the **Fibonacci recurrence**, and solving it gives `C(n) = 2·Fib(n + 2) - 1`, so
`C(n) = Θ(φ^n)` with `φ = (1 + √5)/2 ≈ 1.618`. The verification script counts calls for
`n = 1 … 25` and gets exactly `3, 5, 9, 15, 25, 41, …, 392835`, with the ratio of consecutive
terms measuring **1.61803** — the golden ratio, as derived.

At the constraint ceiling `n = 100` that is `1.85 × 10^21` calls. This is not a time-limit
near-miss; it would not finish in the lifetime of the universe.

## Space Complexity

**`O(n)`** for the recursion stack. The deepest chain is all-skips: `best_from(0)` →
`best_from(1)` → … → `best_from(n)`, so `n + 1` frames. At `n = 100` that is comfortably inside
Python's 1000-frame default, so — unlike deeper recursive problems — this one will not raise
`RecursionError`; it will simply never terminate.

## Why This Approach Is Too Slow / Not Ideal

The waste is easy to point at precisely. **`best_from(i)` depends on nothing but `i`.** There are
only `n + 1` distinct subproblems in the entire computation, and yet at `n = 25` the recursion
makes 392,835 calls — an average of roughly 15,000 recomputations of each one.

The duplication has a specific cause: the two branches **re-converge**. From house `i`, "rob and
jump to `i + 2`" and "skip to `i + 1`, then rob or skip again" both land on `i + 2` and
`i + 3`. So `best_from(2)` is computed twice for one call of `best_from(0)`, `best_from(3)` three
times, `best_from(4)` five times — the Fibonacci numbers again, now counting *how often each
subproblem is re-solved* rather than total calls. Nothing is remembered between the branches.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Whole subproblems, identified by a single integer. `best_from(7)` returns the same number every
time it is called, because its answer is a pure function of the suffix `nums[7:]` — which never
changes. The recursion re-derives that number once per path that reaches index 7, and the number
of such paths grows like `φ^i`.

Put the two counts side by side, because the gap is the entire problem:

```text
distinct subproblems at n = 25 :        26
calls actually made at n = 25  :   392,835
```

Every one of those 392,835 calls produces one of only 26 possible answers. That ratio *is* the
inefficiency, and closing it is the whole exercise.

## What information do I wish I had?

> **Wish 1:** "I wish that once I had computed `best_from(i)`, I never had to compute it again."

That is memoisation, and here the memo key question — which is subtle in tree and graph DP — is
trivially answered: the subproblem is identified by a single integer index in `0..n`, so the memo
is just a list of length `n + 1`. Wrapping the brute force in `@lru_cache` or an explicit array
turns `Θ(φ^n)` into `Θ(n)` immediately, and it is a perfectly respectable answer.

But there is a second wish that produces a strictly better solution, and it comes from asking
*why* the recursion goes backwards:

> **Wish 2:** "I wish I could build the answer forwards, one house at a time, so that when I
> reach house `i` everything I need is already sitting in front of me."

Flipping the direction is the move. Define the subproblem over a **prefix** instead of a suffix:

```text
dp[i] = the maximum obtainable using only houses 0 .. i
```

Now think about house `i` itself. Either it is in the optimal selection for that prefix, or it is
not:

- **Not in it.** Then the selection is a legal selection of houses `0..i-1`, and the best such is
  `dp[i - 1]`.
- **In it.** Then house `i - 1` is *not* in it. Here is the step worth slowing down for: the
  legal selections of `0..i-1` that **exclude** house `i - 1` are exactly the legal selections of
  `0..i-2`. Every selection of `0..i-2` is a selection of `0..i-1` that omits `i - 1`, and every
  selection of `0..i-1` omitting `i - 1` is a selection of `0..i-2`. The two sets are identical,
  so their maxima are equal, and the best is `nums[i] + dp[i - 2]`.

So:

```text
dp[i] = max(dp[i - 1], nums[i] + dp[i - 2])
```

That little lemma about the two families of selections is what lets a *one-dimensional* table
work. Without it you would reach for a two-state DP — "best ending here with house `i` taken" and
"best with it not taken" — which is also correct, but carries a second number for no gain on a
line. (It is not wasted knowledge: that two-state shape is exactly what you *do* need once the
houses form a tree, because a tree node has several children and "the prefix before me" stops
being a single thing. See section 20.)

## What data structure or technique provides that?

A **one-dimensional DP table filled left to right** — and then an observation that removes the
table entirely.

Look at the recurrence's read pattern: computing `dp[i]` touches `dp[i - 1]` and `dp[i - 2]` and
nothing else. Once `dp[i]` is written, `dp[i - 2]` is never read again. So the table is a sliding
window of width two, and a window of width two is just **two scalars**:

```text
best_one_back  =  dp[i - 1]   (best over houses 0 .. i-1)
best_two_back  =  dp[i - 2]   (best over houses 0 .. i-2)
```

Both start at 0, representing empty prefixes — which is also what makes the `i = 0` and `i = 1`
cases need no special handling at all: for the first house, `max(0, nums[0] + 0) = nums[0]`, and
for the second, `max(nums[0], nums[1] + 0) = max(nums[0], nums[1])`. The awkward
initialisation that array-based versions need simply does not arise.

## What complexity does that remove?

Memoising removes the re-solving: every subproblem is computed once, so `Θ(φ^n) → Θ(n)`.
Reversing the direction additionally removes the recursion, and the sliding-window observation
removes the table:

```text
time   Θ(φ^n)  →  Θ(n)          (1.85 × 10^21 calls → 100 loop iterations at n = 100)
space  O(n) stack + O(n) memo  →  O(1)
```

The `O(1)` space is not a micro-optimisation to mention in passing — it is the difference between
"I know the DP" and "I understand what the DP is actually reading", and it is the single thing
interviewers most often follow up on for this problem.

---

# 7. Optimal Approach

## Core Idea

Walk the street once, left to right, carrying two numbers: the best achievable over everything
strictly before the current house, and the best achievable over everything before *that*. At each
house, the new best is either the old best (skip this house) or this house's money plus the best
from two back (rob it). Shift the pair forward and continue. The final "best so far" is the
answer.

## Why This Works

Every legal selection either contains the last house or does not, and those two families are
exhaustive and disjoint. The recurrence evaluates the best of each family in `O(1)` given the
answers for the two shorter prefixes, and by the lemma in section 6 the "contains house `i`"
family is measured correctly by `dp[i - 2]` rather than needing a separate constrained state.
Because we fill left to right, both numbers the recurrence reads are already final when it runs.

The non-negativity of the values gives one extra guarantee for free: `dp` is non-decreasing, so
the last value computed is the global maximum and no running `max` is needed. (The algorithm
would still be correct without non-negativity — `dp[i] >= dp[i-1]` holds structurally because
`dp[i]` takes a `max` that includes `dp[i-1]` as an option.)

## Invariant

**At the top of the iteration that processes house `i`:**

> `best_one_back` holds the maximum money obtainable from houses `0 … i-1` under the adjacency
> rule, and `best_two_back` holds the maximum obtainable from houses `0 … i-2`. Both allow the
> empty selection, so both are 0 before the loop begins, standing for the empty prefixes.

Two things follow directly, and they are the two places bugs live:

- The value added to `nums[i]` must be `best_two_back`, never `best_one_back` — `best_one_back`
  may already include house `i - 1`, and adding `nums[i]` to it would break the only rule the
  problem has.
- The shift at the end of the body must happen **after** the new value is computed, otherwise
  `best_two_back` gets overwritten with `dp[i - 1]` and the recurrence quietly becomes
  `dp[i] = nums[i] + dp[i - 1]`, i.e. "rob every house".

---

# 8. Step-by-Step Optimal Algorithm

1. Set `best_two_back = 0` and `best_one_back = 0`. These stand for the best over the two empty
   prefixes that sit before the street starts.
2. Iterate over the houses in order, taking the money at each one as `money`.
3. Compute `best_here = max(best_one_back, money + best_two_back)`:
   - `best_one_back` is the "skip this house" option — keep whatever the best was.
   - `money + best_two_back` is the "rob this house" option — the previous house is barred, so
     build on the total from two houses back.
4. Shift the window: `best_two_back = best_one_back`, then `best_one_back = best_here`. Order
   matters, and it matters in that order.
5. After the loop, return `best_one_back` — it now holds the best over the whole street.

No length checks anywhere: `n = 1` falls out as `max(0, nums[0] + 0)`, and an empty array
returns 0.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def rob(self, nums: List[int]) -> int:
        best_two_back = 0  # best total obtainable from houses 0 .. i-2
        best_one_back = 0  # best total obtainable from houses 0 .. i-1

        for money in nums:
            # Skip this house and keep what we had, or rob it - which bars the
            # previous house, so it builds on the total from two houses back.
            best_here = max(best_one_back, money + best_two_back)
            best_two_back = best_one_back
            best_one_back = best_here

        return best_one_back
```

---

# 10. Optimal Complexity

## Time Complexity

**`Θ(n)`.** The loop body runs exactly once per house — no early exits, no nested loops, no
back-jumps. Each body performs one addition, one comparison (inside `max`), and three
assignments, all on machine-sized integers, so each iteration is `O(1)` with a very small
constant. Total: `n` iterations of constant work, `Θ(n)`.

This is a genuine worst case, not an expected bound — there is no hashing, no sorting, and no
data-dependent branching that could degrade. At `n = 100` it is 100 iterations; the verification
script also runs it on a 1,000,000-element array to confirm the linear scaling is real.

## Space Complexity

**`O(1)` auxiliary.** Exactly three integers exist at any moment — `best_two_back`,
`best_one_back`, `best_here` — regardless of `n`. Nothing is allocated inside the loop, there is
no recursion, and the input is not copied. This is strictly better than both the memoised
recursion (`O(n)` memo plus `O(n)` stack) and the DP-array version (`O(n)` table).

---

# 11. Why Is This Optimal?

**Time is optimal, with a real lower-bound argument.** Any correct algorithm must read every
entry of `nums`. Suppose one returned the right answer without ever reading `nums[k]`. Run it on
two inputs that are all zeros except at position `k`: in the first, `nums[k] = 0` and the answer
is 0; in the second, `nums[k] = 400` and the answer is 400 (house `k` alone is a legal
selection). The algorithm never inspects the one cell that differs, so it must return the same
number for both — contradiction. Hence `Ω(n)` reads are necessary, and this algorithm is
`Θ(n)`, so it is optimal up to constant factors.

**Space is optimal too, which is unusual and worth saying.** `O(1)` auxiliary memory cannot be
improved on — you cannot use less than a constant. So this is one of the rare problems where you
can defensibly claim optimality on *both* axes rather than trading one for the other. Contrast
with *Two Sum*, where linear time is bought with linear space.

The only caveat: this is optimal for the problem *as asked*, which is to return a number. If the
follow-up asks which houses were robbed, `O(1)` space is no longer achievable by this method —
reconstruction needs the table (section 21), or a second pass with a different technique.

---

# 12. Correctness Reasoning

**By induction on the prefix length.** Define `dp[i]` as the true maximum over all legal
selections drawn from houses `0..i`, with `dp[-1] = dp[-2] = 0` for the empty prefixes.

*Base.* Before the loop, `best_one_back = best_two_back = 0`, which correctly equals `dp[-1]` and
`dp[-2]`: with no houses available the only legal selection is the empty one, worth 0.

*Step.* Assume when the loop reaches house `i` that `best_one_back = dp[i-1]` and
`best_two_back = dp[i-2]`. Partition the legal selections of `0..i`:

- **Those excluding house `i`.** They are exactly the legal selections of `0..i-1`, so the best
  is `dp[i-1]`.
- **Those including house `i`.** They must exclude house `i-1` (the adjacency rule), and removing
  house `i` from such a selection leaves precisely a legal selection of `0..i-2` — and
  conversely, any legal selection of `0..i-2` plus house `i` is legal, because the only new edge
  it could violate is `i-1 … i`, and `i-1` is absent. The correspondence is a bijection that adds
  exactly `nums[i]`, so the best in this family is `nums[i] + dp[i-2]`.

Every legal selection falls into exactly one family, so
`dp[i] = max(dp[i-1], nums[i] + dp[i-2])`, which is what `best_here` computes. The shift then
re-establishes the invariant for `i + 1`.

*Conclusion.* After the last iteration, `best_one_back = dp[n-1]`, the maximum over the whole
street.

**Why the greedy alternatives are not merely unproven but false.** A greedy needs an exchange
argument: "any optimal solution can be transformed into mine without loss". Richest-first has
none, because taking one house removes *two* candidates from consideration, so a locally larger
choice can destroy strictly more value than it gains — `[2, 3, 2]` is the minimal witness (3 vs
4). Parity-alternation fails for a different reason: it assumes the optimum never leaves a gap of
two, and `[2, 1, 1, 2]` breaks that (both parity sums are 3; the optimum is 4). Both are checked
against the DP in the verification script.

**Why the recurrence must add `best_two_back` and not `max(best_one_back, best_two_back)`.**
Since `dp` is non-decreasing, that `max` is always `best_one_back`, so the mistake reduces to
`dp[i] = nums[i] + dp[i-1]`, which is the sum of the whole array — it robs every house and
respects nothing. On `[2, 1, 1, 2]` it returns 6; on official Example 1 it returns 7 instead of 4.

**Termination.** A single bounded `for` loop over `n` elements with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single house | `[5]` → `5` | `IndexError` from `dp[1] = max(nums[0], nums[1])`; or returning 0 because "we start by skipping" | Both scalars start at 0, so `best_here = max(0, 5 + 0) = 5` with no length check |
| Two houses | `[2, 1]` → `2`, `[1, 2]` → `2` | Returning `nums[0] + nums[1]`; forgetting the second iteration | Second iteration computes `max(2, 1 + 0)`, correctly refusing to add both |
| Richest house is a trap | `[2, 3, 2]` → `4` | Greedy "take the largest", which returns 3 | The DP compares `skip` against `rob` at every house rather than ranking values |
| Optimum needs a double skip | `[2, 1, 1, 2]` → `4` | Alternating-parity reasoning, which returns 3 | `dp[3] = max(dp[2], 2 + dp[1])` picks houses 0 and 3 automatically |
| All values equal | `[5, 5, 5]` → `10`, `[5, 5, 5, 5]` → `10` | Off-by-one on odd length (taking only the middle) | Odd length takes both ends; the recurrence never assumes a parity pattern |
| All zeros | `[0, 0, 0, 0]` → `0` | Using `-1` or `None` as an "unset" sentinel, which then leaks into the sum | Only arithmetic and `max`; 0 is an ordinary value, never a sentinel |
| Answer lands on the last house | `[1, 3, 1, 3, 100]` → `103` | Returning `best_two_back`, or returning a value captured before the loop ends | The answer is read after the loop from `best_one_back`, which is `dp[n-1]` |
| Maximum constraints | `[400] * 100` → `20000` | Believing the brute force "will probably pass because n is only 100" | 100 iterations; the exponential version would need `1.85 × 10^21` calls |

---

# 14. Dry Run the Optimal Solution

`nums = [2, 7, 9, 3, 1]` (official Example 2), expected `12`.

| i | money | `best_two_back` (= dp[i−2]) | `best_one_back` (= dp[i−1]) | skip = one_back | rob = money + two_back | `best_here` |
| - | ----: | --------------------------: | --------------------------: | --------------: | ---------------------: | ----------: |
| 0 | 2 | 0 | 0 | 0 | 2 + 0 = **2** | 2 |
| 1 | 7 | 0 | 2 | 2 | 7 + 0 = **7** | 7 |
| 2 | 9 | 2 | 7 | 7 | 9 + 2 = **11** | 11 |
| 3 | 3 | 7 | 11 | **11** | 3 + 7 = 10 | 11 |
| 4 | 1 | 11 | 11 | 11 | 1 + 11 = **12** | 12 |

Return `best_one_back = 12`, matching the expected output (houses 0, 2 and 4: `2 + 9 + 1`).

Row 3 is the one to stare at: robbing house 3 (worth 3) would only reach 10, so the row keeps the
old best of 11 unchanged — and because it *did*, house 4 is free to be robbed on top of
`best_two_back = 11` in the next row. That is the mechanism by which the algorithm discovers a
two-house gap without ever explicitly looking for one.

---

# 15. How I Would Explain This While Coding

> "The honest baseline is a recursion: at each house, rob it and jump two ahead, or skip it and
> move one ahead, take the max. It's obviously correct, and it satisfies `T(n) = T(n-1) + T(n-2)`
> — Fibonacci, so about `1.6^n`. At `n = 100` that's `10^21` calls. But notice the answer depends
> only on the index, and there are only `n + 1` indices, so I'm re-solving the same handful of
> subproblems astronomically often.
>
> I'll flip the recursion around and build forwards over prefixes instead of suffixes. Let `dp[i]`
> be the best I can do using only houses up to `i`. Either house `i` is in the optimal set or it
> isn't. If it isn't, that's just `dp[i-1]`. If it is, house `i-1` is barred, and the selections
> of the prefix that exclude house `i-1` are exactly the selections of the prefix ending at
> `i-2` — so it's `nums[i] + dp[i-2]`. That gives me
> `dp[i] = max(dp[i-1], nums[i] + dp[i-2])`.
>
> And then the useful bit: that recurrence only ever reads two cells back, so I don't need the
> array at all — two scalars that I shift each step. Both start at zero for the empty prefixes,
> which is also why I need no special case for one or two houses. One pass, `O(n)` time, `O(1)`
> space.
>
> The one thing I have to be careful about is the update order: compute the new value first, then
> shift. If I shift first I overwrite `dp[i-2]` with `dp[i-1]` and end up computing
> `nums[i] + dp[i-1]`, which just sums the array — it robs every house and returns 7 on
> `[1,2,3,1]` instead of 4."

---

# 16. How I Should Code It in an Interview

1. **Name the two variables after what they hold, not after their position in the loop.**
   `best_one_back` / `best_two_back` (or `prev` / `prev2` if you prefer terse) with a comment
   saying "best over houses `0..i-1`" and "`0..i-2`". Half the bugs in this problem are people
   losing track of which variable is which.
2. **Initialise both to 0 and iterate over values, not indices.** `for money in nums:` avoids
   every off-by-one available in `range(2, n)` and removes the need to handle `n == 1` or
   `n == 2` separately. If you find yourself writing `if len(nums) == 1: return nums[0]`, your
   initialisation is wrong.
3. **Write the `max` with the skip option first**, `max(best_one_back, money + best_two_back)`,
   and narrate it as you type: "skip, or take plus two-back".
4. **Compute into a temporary (`best_here`), then shift.** Never assign into `best_two_back`
   before `best_here` exists.
5. **Return `best_one_back`**, not `best_here` (which is out of scope if the array were empty)
   and not `best_two_back`.
6. If asked for `O(n)` space instead, the array version is three more lines — but then you *do*
   need the `n == 1` guard, and you should say why.

Order-of-operations traps, stated explicitly:

> **Compute the new value before shifting the window.** Writing
> `best_two_back = best_one_back` first and then
> `best_one_back = max(best_one_back, money + best_two_back)` makes the second term
> `money + dp[i-1]`, so the algorithm robs every house. It returns `sum(nums)` on every
> non-negative input — including 7 on official Example 1, where the answer is 4. The
> verification script pins this on 200 random arrays.
>
> **The rob branch adds `best_two_back`, never `max(best_one_back, best_two_back)`.** The whole
> point of carrying two numbers is that the rob branch is *forced* onto the older one. Since the
> sequence is non-decreasing, that `max` is always `best_one_back`, which is the same bug in
> different clothes.
>
> **Two houses are adjacent by index, not by value.** If you start comparing `nums[i]` with
> `nums[i-1]`, you have misread the problem.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 2, 3, 1]
Expected: 4   (houses 0 and 2)
Official Example 1, and the cheapest catch for the shift-before-compute bug, which
returns sum(nums) = 7 here.
```

```text
nums = [2, 3, 2]
Expected: 4   (both 2s)
The greedy trap. Any "take the richest remaining house" solution returns 3.
```

```text
nums = [2, 1, 1, 2]
Expected: 4   (houses 0 and 3)
The double-skip case. Even-index sum is 3 and odd-index sum is 3, so every
alternating-parity solution returns 3. This is the test that proves the optimum can
leave two consecutive houses alone.
```

```text
nums = [5]
Expected: 5
Single house. Catches an array-based DP that indexes nums[1] during initialisation
(IndexError), and any implementation that starts by skipping house 0.
```

```text
nums = [1, 3, 1, 3, 100]
Expected: 103   (houses 1 and 4)
The answer is finalised on the very last house and requires a gap of two before it.
Catches returning best_two_back, and catches a loop that stops one iteration early.
```

---

# 18. Common Interview Mistakes

- **Shifting the rolling variables before computing the new value.** The most common
  implementation bug here; it silently returns `sum(nums)` and fails official Example 1.
- **Adding `nums[i]` to `dp[i-1]`** — either by writing the recurrence that way or by reaching
  it accidentally through the shift bug. It violates the problem's only rule.
- **Initialising an array DP as `dp[0], dp[1] = nums[0], max(nums[0], nums[1])` without an
  `n == 1` guard.** `IndexError` on the single-house input, which is a legal input under
  `1 <= nums.length`.
- **Proposing a greedy and not testing it.** "Take the biggest, remove its neighbours, repeat"
  sounds plausible and dies on `[2, 3, 2]`. Have the counterexample ready rather than being
  handed it.
- **Assuming the optimum alternates.** `[2, 1, 1, 2]` needs a gap of two. Any parity-based
  argument is wrong.
- **Taking a running `max` over all `dp` values "to be safe".** Harmless but it advertises that
  you have not noticed `dp` is non-decreasing — and an interviewer will ask you to justify it.
- **Solving the circular version by accident** (treating `nums[0]` and `nums[n-1]` as adjacent).
  That is *House Robber II*; on `[2, 3, 2]` it returns 3, not 4.
- **Claiming the recursion is `O(n)` because "there are only n houses".** It is `Θ(φ^n)` until
  you memoise. If you say linear, be ready to show each subproblem is solved once.
- **Stopping at the memoised recursion** when asked for the best solution. It is correct and
  linear, but `O(n)` space and an `O(n)` stack when `O(1)` is available with less code.

---

# 19. Pattern Recognition

## Main Pattern

**Linear "take it or skip it" DP with a constant-width rolling state** — equivalently, maximum
weight independent set on a path graph.

## What clues should make me think of it?

- Each position is an **independent binary decision** (take/skip, buy/don't, paint red/blue) and
  the answer is an **optimum over the whole sequence**.
- The legality rule couples only **neighbouring positions** — "no two adjacent", "no two
  consecutive", "can't do X twice in a row". The width of that coupling is the width of your DP
  state.
- A greedy reading exists and can be knocked over with a length-3 or length-4 counterexample.
  When greedy *almost* works, DP usually does.
- The recurrence, once written, reads only a fixed number of earlier cells — that is your cue
  that the table can collapse to scalars.

## When should I NOT use this pattern?

- **When the choices are not local.** If taking element `i` affects things arbitrarily far away
  (e.g. "no two chosen elements may share a divisor"), there is no constant-width state and this
  shape does not apply.
- **When the structure is a cycle rather than a path.** The first and last decisions become
  coupled and the recurrence alone is not enough — you have to break the cycle explicitly
  (*House Robber II*: run the line version twice).
- **When the underlying graph is general.** Maximum-weight independent set is NP-hard on
  arbitrary graphs; paths and trees are the tractable special cases, and the reason is that
  removing one vertex leaves independent subproblems.
- **When you also need a count of items chosen, or a budget.** Then the state gains a dimension —
  `dp[i][k]` — and the `O(1)` space argument disappears.

## Related pattern

*Climbing Stairs* (problem 55 in this list) has the **identical** recurrence shape,
`f(i) = f(i-1) + f(i-2)`, with `+` instead of `max` — counting paths instead of maximising a
sum. Recognising that the same skeleton serves both is the transferable idea: the structure comes
from "each step reaches back one or two", not from the objective.

*Best Time to Buy and Sell Stock* (10) and *Maximum Subarray* (18) share the discipline rather
than the recurrence: one left-to-right pass carrying a constant amount of state, where the trick
is choosing *what* to carry.

*Delete and Earn* is this exact problem in disguise — bucket the values by magnitude, and
"deleting value `v` also deletes `v-1` and `v+1`" becomes "houses `v-1` and `v+1` are adjacent to
house `v`", so you run this algorithm over the bucketed sums.

---

# 20. Interview Follow-Ups

**"Now the houses are in a circle."**
That is *House Robber II*. House `0` and house `n-1` become neighbours, so at most one of them
can be robbed. Run the linear solution twice — once on `nums[:-1]` (first house allowed, last
forbidden) and once on `nums[1:]` (last allowed, first forbidden) — and take the larger. Both
runs cover every legal circular selection because any such selection omits at least one of the
two ends. Special-case `n == 1`, where both slices are empty and the answer is `nums[0]`. Still
`O(n)` time and `O(1)` space.

**"Now the houses form a binary tree."**
That is *House Robber III* (problem 60 in this list, where it is worked through in full). The
translation is mechanical once you see it: a line is a tree in which every node has exactly one
child, and "the prefix before me" generalises to "each of my children". Because a node has more
than one child, the collapse we used in section 6 — replacing "best over `0..i-1` excluding
house `i-1`" with "best over `0..i-2`" — no longer has a single prefix to point at, so each node
must report **two** numbers to its parent rather than one. The recurrences you end up with are
the two branches of this file's `max`, summed over children instead of taken from one predecessor.

**"Which houses did you rob?"**
Keep the full `dp` array (section 21), then walk backwards from `i = n-1`: if
`dp[i] == dp[i-1]` house `i` was skipped, so move to `i-1`; otherwise it was robbed, so record it
and move to `i-2`. `O(n)` time, and `O(n)` space — which is the price of reconstruction, and the
honest reason the `O(1)` version cannot answer this question.

**"No two robbed houses may be within `k` of each other."**
The constraint's reach becomes `k`, so the recurrence reaches back `k + 1`:
`dp[i] = max(dp[i-1], nums[i] + dp[i-k-1])`. Still `O(n)` time, but now `O(k)` space because the
sliding window is `k + 1` wide — a clean illustration that state width follows constraint reach.

**"What if values could be negative?"**
Nothing changes. The skip branch always keeps the previous best, and both scalars start at 0, so
"rob nothing" is permanently on the table and the answer floors at 0. Verified against brute
force on random arrays with values in `[-8, 8]`.

**"What if you can rob at most `k` houses?"**
The state gains a dimension: `dp[i][j]` = best using houses `0..i` with at most `j` robbed, giving
`dp[i][j] = max(dp[i-1][j], nums[i] + dp[i-2][j-1])`. `O(nk)` time, `O(k)` space with rolling
rows.

**"The houses arrive one at a time and you must answer after each."**
The rolling version already is that algorithm — it is online by construction. After processing
`i` houses, `best_one_back` is the answer for the street seen so far, in `O(1)` per arrival and
`O(1)` total memory.

---

# 21. Alternative Optimal Approach

**Explicit DP array — same `Θ(n)` time, `O(n)` space.**

Worth knowing for two reasons: it is the version you extend when the follow-up asks *which*
houses were robbed, and it is easier to debug on a whiteboard because you can print the whole
table.

```python
from typing import List


class Solution:
    def rob(self, nums: List[int]) -> int:
        n = len(nums)
        if n == 1:
            return nums[0]

        best = [0] * n
        best[0] = nums[0]
        best[1] = max(nums[0], nums[1])

        for i in range(2, n):
            best[i] = max(best[i - 1], nums[i] + best[i - 2])

        return best[-1]
```

- **Time:** `Θ(n)` — one pass, `O(1)` per cell, identical to the rolling version.
- **Space:** `O(n)` for the table.
- **Note the cost of the array form:** it needs an explicit `n == 1` guard, because `best[1]` is
  written before the loop. That guard is precisely what the rolling version's "both scalars start
  at 0" removes. If you write this version and forget the guard, the single-house input —
  which is legal under `1 <= nums.length` — raises `IndexError`.

A third option is the brute-force recursion with `@lru_cache(None)` (or an explicit memo list) on
the index. It is `Θ(n)` too, and it is the fastest thing to write if you are short on time and
have already written the recursion. Its costs are an `O(n)` memo, an `O(n)` call stack, and an
answer that looks like a patch rather than an understanding of the recurrence.

**Which to present:** lead with the rolling two-scalar version — it is shorter, it needs no
length guard, and its `O(1)` space is the thing being probed. Offer the array version the moment
reconstruction comes up.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Linear take-or-skip DP; sliding window of width 2 collapsed into two scalars
**Brute Force:** `best_from(i) = max(nums[i] + best_from(i+2), best_from(i+1))`, answer
`best_from(0)`
**Brute Time:** `Θ(φ^n)` — `C(n) = C(n-1) + C(n-2) + 1`, measured ratio 1.61803, `1.85 × 10^21`
calls at `n = 100`
**Bottleneck:** `best_from(i)` depends only on `i`, so only `n + 1` distinct answers exist, yet
the two branches re-converge and re-solve each one exponentially often (392,835 calls for 26
subproblems at `n = 25`)
**Key Insight:** Flip to prefixes — `dp[i] = max(dp[i-1], nums[i] + dp[i-2])`, because the legal
selections of `0..i-1` that exclude house `i-1` are *exactly* the legal selections of `0..i-2`.
Then notice the recurrence reads only two cells back, so no table is needed
**Optimal Algorithm:** One pass; `best_here = max(best_one_back, money + best_two_back)`, then
shift the pair forward; answer is `best_one_back`
**Optimal Time:** `Θ(n)` — exactly `n` constant-work iterations, worst case not amortized
**Optimal Space:** `O(1)` — three integers, independent of `n`
**Invariant:** Before house `i`, `best_one_back = dp[i-1]` and `best_two_back = dp[i-2]`, both
allowing the empty selection (hence both 0 at the start)
**Main Edge Case:** `[2, 1, 1, 2]` → 4, which needs a gap of *two* and kills every
alternating-parity idea; and `[5]`, which kills array DPs that write `dp[1]` unguarded
**Main Coding Trap:** Compute `best_here` **before** shifting the window — shifting first turns
the recurrence into `nums[i] + dp[i-1]`, which robs every house and returns `sum(nums)`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by title (*House Robber*), by LeetCode slug (`house-robber`), by problem
number (198) and by normalised filename (`house_robber`, `092_*`) found no implementation.

If one appears later, check it in this order: (a) does the rob branch add the value from **two**
steps back rather than one — run `[1, 2, 3, 1]` and confirm it returns 4 and not 7, which is what
both the shift-order bug and the `nums[i] + dp[i-1]` recurrence produce; (b) does it handle a
single-element array without an `IndexError`, which is where array-based DPs that pre-fill
`dp[1]` fail; (c) does it return the last computed value rather than a stale rolling variable —
`[1, 3, 1, 3, 100]` should be 103; and (d) if it claims `O(1)` space, confirm no `dp` list is
allocated, and if it claims `O(n)` time, confirm the recursion is actually memoised rather than
plain.

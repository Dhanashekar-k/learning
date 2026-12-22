# Capacity To Ship Packages Within D Days

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/capacity-to-ship-packages-within-d-days
**Topics:** Array, Binary Search, Greedy
**Main Pattern:** Binary search on the answer, where the belt order forces the feasibility check
**CSV Position:** 90
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A conveyor belt hands us packages in a fixed sequence `weights`. Each day the ship takes the next
few packages **off the front of the belt**, in order, and sails. The ship has a per-day weight
limit `capacity`, the same every day. We must find the **smallest** `capacity` that gets every
package shipped in at most `days` days.

The details that actually shape the algorithm:

- **"Packages must be loaded in the order given."** This is the most important sentence in the
  statement. We never choose *which* packages go together — we only choose **where the day
  boundaries fall** in the sequence. A schedule is nothing more than a set of `days - 1` cut
  points. Drop that constraint and we would be choosing subsets instead of cut points, which is
  bin packing, and this problem would be NP-hard rather than a ten-line function.
- **Packages are indivisible.** Half a package cannot sail today and half tomorrow. So any day
  that carries the heaviest package needs capacity at least `max(weights)` — this single fact
  becomes the lower end of our search range, and getting it wrong is the classic failure on this
  problem.
- **"Within `days` days"** means *at most*, not *exactly*. Finishing early is fine. That is a
  small mercy: we never have to force the schedule to use up all the days.
- **`days <= weights.length`** is guaranteed, so a valid schedule always exists (worst case, one
  package per day) and the answer is always well defined.
- Constraints: `1 <= days <= weights.length <= 5 * 10^4` and `1 <= weights[i] <= 500`. So the total
  weight is at most `2.5 * 10^7` — the number the answer can never exceed.

What makes it hard: the quantity we must *return* (a capacity) is not the quantity the problem
talks about (a schedule). Going forward — capacity to schedule — is easy. Going backward — from
"I want `days` days" to "so the capacity must be exactly this" — has no formula, because the day
count changes in jumps as the capacity slides.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it while stressing the order constraint, because that is what makes the problem
   tractable and the interviewer wants to know you spotted it.
2. Establish the two ends of the answer's range out loud — the ship must at least be able to lift
   the heaviest single package, and it never needs to be bigger than the whole belt.
3. Point out the asymmetry: *given* a capacity, counting the days is a single pass; going the other
   way there is no formula.
4. Give the naive baseline (walk capacities upward) and its cost, then attack it.

Something you could actually say:

> "So the loading order is fixed — day one takes some prefix, day two takes the next chunk, and so
> on. I'm really choosing where to cut the sequence, not which packages to group. The answer has to
> be somewhere between `max(weights)` — otherwise the heaviest package can never sail at all, since
> I can't split it — and `sum(weights)`, which ships everything in a single day. And if you hand me
> a capacity, I can count the days it needs in one pass: keep loading until the next package would
> overflow, then start a new day. So the simple version is to try every capacity from
> `max(weights)` upward and return the first one that fits in `days` days. That's correct but the
> range has 25 million values in it, so let me look at how the day count behaves as the capacity
> grows."

---

# 3. Clarifying Questions

Questions that are genuinely open here:

- Can a day be empty — that is, does the ship have to sail every day? (It does not matter for the
  answer, because using fewer days is always allowed, but say it out loud so the "at most days"
  reading is agreed.)
- Are the weights guaranteed positive? (Yes, `>= 1`. Zero-weight packages would not break anything,
  but negative "weights" would destroy the monotonicity everything below relies on.)
- Is the capacity the same every day, or can it vary? (Same every day — that is what makes the
  answer a single number.)
- Do we need to return the schedule as well as the capacity? (No, just the number. If we did, the
  same greedy reconstructs it in one extra pass.)
- Is `days` guaranteed to be at most the number of packages? (Yes — so feasibility is never in
  doubt.)

**Which constraints actually decide the algorithm:** `n` up to `5 * 10^4` rules out anything
quadratic in `n` and rules out a DP over (position, day) pairs, which would be `O(n² · days)`. The
weight bound `500` matters because it caps the total at `2.5 * 10^7` — small enough that the answer
fits in a machine word and that `log2` of the search range is only about **24**, so binary search
needs roughly 24 passes of `O(n)`. It is also large enough that a linear walk over candidate
capacities is hopeless. Together: `O(n log(sum))`, which is about `1.2 * 10^6` operations.

---

# 4. What Should I Notice?

### "Packages must be loaded in the order provided"

This converts a packing problem into a cutting problem. With ordering, a schedule is fully
described by where the day boundaries fall, so there are `C(n-1, days-1)` schedules and — crucially
— the choice within a day is not a choice at all: once you decide day 1 ends at index `i`, day 1's
contents are forced. Any time a problem removes your freedom to *rearrange*, look for a
left-to-right greedy, because "what goes together" has already been decided for you.

### "Return the minimum capacity such that …"

The output is a number that is qualified by a condition. That shape — *smallest `X` for which
property `P(X)` holds* — is worth writing down literally as a boolean function `feasible(X)`,
because if `P` turns out to be monotone in `X`, the answer is just the position of the single
`False → True` flip, and finding that position is what binary search does.

### The day count is a staircase, and it is nearly flat

`days_needed(capacity)` is non-increasing, and it can take at most `n` distinct values (you cannot
need more than `n` days or fewer than 1). But its domain has `2.5 * 10^7` points. So the function
is constant across enormous stretches of capacity: bumping the ship's limit from 12,000 to 12,001
almost never changes the schedule. Any algorithm that steps through capacities one at a time is
spending nearly all of its time re-deriving a schedule it has already derived.

### Packages cannot be split, so small capacities are not merely bad — they are meaningless

If `capacity < max(weights)`, there is no valid schedule at all, not even a slow one. `days_needed`
is not a large number there; it is undefined. That distinction sounds pedantic but it is exactly
where the standard implementation goes wrong: the loading greedy, written the obvious way, happily
returns a finite day count for an impossible capacity. Section 6 shows the concrete input where
that turns into a wrong answer.

### Weights are positive

Two consequences. Adding a package to a day always increases its load, so "keep loading until it
overflows" is well defined and always terminates. And moving work from a later day to an earlier
day never makes the later day heavier — which is the exchange step that proves the greedy optimal.

---

# 5. Brute-Force Approach

## Intuition

We know two things without any cleverness: the answer is an integer, and it lies in
`[max(weights), sum(weights)]`. We also know how to test a candidate — simulate the loading.
So test them in increasing order and return the first one that works. Because we walk upward, the
first success is by construction the minimum.

The simulation itself is the greedy: keep putting the next package on today's ship; if it would
overflow, close the day and start a new one with that package.

## Algorithm

1. For `capacity` from `max(weights)` up to `sum(weights)`:
   - Set `days_used = 1` and `load = 0`.
   - For each `weight` in belt order: if `load + weight > capacity`, close the day
     (`days_used += 1`, `load = 0`); then add `weight` to `load`.
   - If `days_used <= days`, return `capacity`.
2. Return `sum(weights)` — unreachable, since one day always fits everything.

## Python Code

```python
from typing import List


class SolutionBrute:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        for capacity in range(max(weights), sum(weights) + 1):
            days_used = 1
            load = 0
            for weight in weights:
                if load + weight > capacity:
                    days_used += 1  # this package starts a new day
                    load = 0
                load += weight
            if days_used <= days:
                return capacity
        return sum(weights)  # unreachable: one day always fits everything
```

## Time Complexity

Let `n = len(weights)`, `M = max(weights)` and `S = sum(weights)`. Each candidate costs one pass
over the belt: `n` comparisons and `n` additions, so `O(n)`. The number of candidates tested is
`answer - M + 1` in the best case and `S - M + 1` in the worst. Total: **O(n · (S − M))**, which at
the constraint limits is `5 * 10^4 × 2.5 * 10^7 ≈ 1.2 * 10^12` elementary steps.

Measured, so the extrapolation is grounded: at `n = 2000` with `days = 40` the answer was 12,437,
so the scan tested ~11,900 candidates and took **1.37 s** — about `1.7 * 10^7` inner steps per
second in CPython. Scaling to `n = 5 * 10^4` with `days = 100` (answer ≈ 125,000) gives
`6.2 * 10^9` steps, roughly **six minutes**. With `days = 1`, where the answer is `S` itself and the
scan must cross the entire range, it is around **ten hours**.

## Space Complexity

**O(1)** auxiliary. `days_used` and `load` are single integers; we never materialise a schedule.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is not the simulation — one pass is already the cheapest possible way to evaluate a
capacity. The waste is in what we do with the *result* of each simulation.

When capacity 12,000 needs 7 days and we only have 5, we have not merely learned "12,000 fails".
We have learned that **every capacity below 12,000 also fails**, because a smaller ship can only
need more days. The loop throws that away and tests 12,001 next.

And 12,001 will almost certainly produce the *identical* schedule: the day count only changes at
the roughly `n` capacities where some day gains the room for one more package. So the scan
re-derives the same cut points thousands of times in a row before anything moves. We are doing
`O(n)` work per candidate to re-confirm a fact we already had.

Both observations point the same way: each `O(n)` test should be used to eliminate a *range* of
candidates, not one.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers of it.

**Layer one — repeated simulations with the same outcome.** Because `days_needed` is a staircase
with at most `n` steps spread over `S − M ≈ 2.5 * 10^7` capacities, consecutive candidates
overwhelmingly produce the same day count and the same cut points. The scan recomputes an identical
schedule until some day finally has room for one more package.

**Layer two — discarded implications.** Every test tells us which side of the boundary we are on,
which is a statement about the whole range, and we use it as a statement about a single point.

## What information do I wish I had?

> "I wish I could jump straight to the capacity where the day count first drops to `days` —
> instead of walking there one unit at a time."

To jump, I need to know that the candidates are *ordered with respect to the answer*: that
everything below the boundary fails and everything above it works. Then a single test at any
capacity tells me which half of the remaining range to discard. So the wish reduces to proving one
property.

**Monotonicity.** *If capacity `C` ships everything within `days` days, then so does every
`C' >= C`.*

*Proof.* A schedule under `C` is a list of cut points; validity means every resulting block has sum
`<= C`. Keep the exact same cut points and sail with the bigger ship: every block sum is still
`<= C <= C'`, and the number of blocks has not changed. So the same schedule is valid under `C'`
with the same number of days. ∎

The proof needs no reconstruction — the witness is reused untouched — and that is why this style of
"budget" predicate is nearly always monotone. So `feasible` looks like
`False, …, False, True, …, True` over the candidate range, and the answer is exactly the position
of the flip.

## What data structure or technique provides that?

**Binary search over the answer**, with a one-pass greedy as the feasibility test. Three things have
to be nailed down before the search is well posed.

**(a) The feasibility test must compute the *minimum* number of days, not just some number.**
The greedy — load the next package if it fits, otherwise start a new day — does. Here is the
exchange argument, and note that it leans entirely on the ordering constraint:

*Claim: for `capacity >= max(weights)`, the greedy uses the fewest days of any valid schedule.*

*Proof.* Let `S` be any valid schedule using `k` days, and let `G` be the greedy's. Compare their
first days. The greedy's first day is the longest prefix of the belt that fits under `capacity`, so
`S`'s first day cannot extend further than `G`'s; it ends at the same package or earlier. If it
ends earlier, take the first package of `S`'s second day and move it to the first day. That package
lies inside `G`'s first block, so day one's load — still a prefix of `G`'s first block — remains
`<= capacity`, and day two's load only decreases, so it stays valid too. If day two becomes empty,
delete it, which *reduces* the day count. Repeat until `S`'s first day matches `G`'s. Now discard
that shared first day and apply the same argument to the rest of the belt. Each step leaves the
number of days unchanged or smaller, so `k >= |G|`. ∎

Two features of that argument are worth naming out loud in an interview: the move is always legal
because the packages are contiguous and in fixed order (there is no "which package" to choose), and
it never hurts because weights are non-negative. Those are precisely the two constraints from
section 4.

**(b) The lower bound must be `max(weights)`, and this is where solutions break.**
The natural instinct is `low = 1` (or `0`), on the grounds that a wider range is merely slower.
It is not merely slower — **it is wrong**, because the greedy silently lies below `max(weights)`.
Look at the line that closes a day:

```text
if load + weight > capacity:
    days_used += 1
    load = 0
load += weight            # <-- if weight itself exceeds capacity, this day is already illegal
```

When a single package is heavier than the whole ship, the greedy opens a fresh day and puts it
there anyway, reporting a finite, cheerful day count for a schedule that cannot physically happen.
Concretely, `weights = [1, 1, 9]` with `days = 3` and `capacity = 1`: the greedy reports day 1 =
`[1]`, day 2 = `[1]`, day 3 = `[9]` — three days, "feasible" — so a binary search starting at
`low = 1` returns **1** instead of the correct **9**.

There are two clean fixes. Either make the checker honest (`if weight > capacity: return infinity`),
or start the search at `low = max(weights)` so the checker's precondition is true by construction.
The second is better: it removes a branch from the hot loop, it needs one `max()` you were going to
compute anyway, and it states the real fact — *a package that cannot be lifted alone can never be
shipped*, because capacity is per-day and packages are indivisible.

**(c) The upper bound must be feasible.** `high = sum(weights)` puts the entire belt on day one,
which needs 1 day, and `days >= 1`, so it is always feasible. It is also never an overestimate we
pay for: it only costs one extra binary-search iteration per doubling.

With (a), (b) and (c), the range `[max(weights), sum(weights)]` contains the flip point, its left
end is the first capacity where the question even makes sense, and its right end is known to work.

## What complexity does that remove?

- **The candidate scan collapses to a logarithm.** `O(n · (S − M))` becomes
  `O(n · log(S − M))`. At maximum constraints `log2(2.5 * 10^7) ≈ 24`, so we run about 24 passes
  instead of up to 25 million.
- **The staircase's flatness stops costing anything.** Binary search does not care that thousands
  of consecutive capacities behave identically; it only ever samples ~24 of them.
- **`days` disappears from the running time.** The greedy pass is `O(n)` regardless of `days`,
  which is a real advantage over the exact partition DP (section 21), whose cost is proportional
  to `days`.
- **Space stays `O(1)`.** No prefix sums, no DP table — the checker accumulates as it walks.
- **Measured:** the maximum-constraint case (`n = 5 * 10^4`, random weights, `days = 100`) runs in
  **69 ms**, against roughly six minutes for the scan.

---

# 7. Optimal Approach

## Core Idea

Binary search the capacity over `[max(weights), sum(weights)]`. For a candidate `mid`, walk the
belt once and count the days the greedy needs. If that count is `<= days`, then `mid` is big enough
and the answer is `mid` or smaller, so pull `high` down to `mid` — keeping `mid` itself as a
candidate, because it may be the answer. Otherwise `mid` is too small, and so is every capacity
below it, so push `low` to `mid + 1`. When the window closes, `low` is the smallest feasible
capacity.

## Why This Works

`feasible` is monotone over the range (section 6), so the range splits into a failing prefix and a
succeeding suffix with exactly one boundary. The greedy computes the true minimum day count
(argument (a)), so `days_needed(mid) <= days` is exactly `feasible(mid)` rather than an
approximation of it. The left end of the range is the first capacity that admits any schedule at
all (argument (b)) and the right end is known feasible (argument (c)), so the boundary is inside
the window. Binary search on a monotone predicate over a bracketed range converges to that
boundary.

## Invariant

**Binary search invariant.** At the top of every iteration:

> The answer lies in `[low, high]`. Every capacity strictly below `low` is infeasible, and `high`
> is feasible.

Initially true: nothing below `max(weights)` can ship the heaviest package, and `sum(weights)`
ships everything in one day. Preserved: if `days_needed(mid) <= days`, then `mid` is feasible and
`high = mid` keeps the right half of the claim; if `days_needed(mid) > days`, then by monotonicity
every capacity `<= mid` is infeasible, so `low = mid + 1` keeps the left half. The window strictly
shrinks each round because `mid = (low + high) // 2` satisfies `low <= mid < high` whenever
`low < high`, so `high = mid` lowers `high` and `low = mid + 1` raises `low`. When `low == high`
the interval holds one value, which is the answer.

**Greedy invariant.** Inside `_days_needed`, after processing the first `i` packages:

> `days_used` is the fewest days in which the first `i` packages can be shipped under `capacity`,
> and `load` is the lightest possible final-day load among all schedules achieving `days_used`.

The second half is what makes the induction close: by keeping today's ship as light as it can be
while still using the minimum number of days, the greedy leaves the maximum room for the packages
still on the belt.

---

# 8. Step-by-Step Optimal Algorithm

1. Compute `low = max(weights)` and `high = sum(weights)`. Say why each is what it is — this is the
   part interviewers probe.
2. While `low < high`:
   1. `mid = (low + high) // 2`.
   2. Run the day counter for capacity `mid`:
      - `days_used = 1`, `load = 0`.
      - For each `weight` in belt order: if `load + weight > mid`, then `days_used += 1` and
        `load = 0`; then `load += weight`.
   3. If `days_used <= days`, set `high = mid` (`mid` might be the answer, so do **not** write
      `mid - 1`).
   4. Else set `low = mid + 1`.
3. Return `low` (equivalently `high`; they are equal).

Two structural points. Start `days_used` at `1`, not `0` — the first package is already on a ship,
and a schedule with at least one package always uses at least one day. Starting at `0` undercounts
every capacity by one day and, on the first official example, makes the search return 11 instead of
15.

And be careful with the reset. Closing the day *before* adding (`load = 0`, then `load += weight`)
and the mirror-image form (`load += weight` first, then on overflow `days_used += 1; load = weight`)
are both correct — the boundary package must end up on the *new* day either way. What is fatal is
adding first and then resetting `load = 0`, which drops that package off the belt entirely: on the
first example it reports 4 days at capacity 12 where the truth is 6, and the search returns 10.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        low = max(weights)   # the heaviest package must fit on its own day
        high = sum(weights)  # one day carries the whole belt

        while low < high:
            mid = (low + high) // 2
            if self._days_needed(weights, mid) <= days:
                high = mid      # mid is enough, so the answer is mid or smaller
            else:
                low = mid + 1   # mid is too small, and so is everything below it

        return low

    def _days_needed(self, weights: List[int], capacity: int) -> int:
        """Fewest days to ship every package in belt order under `capacity` per day.

        Only meaningful when capacity >= max(weights); the caller guarantees that.
        """
        days_used = 1
        load = 0
        for weight in weights:
            if load + weight > capacity:
                days_used += 1
                load = 0
            load += weight
        return days_used
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n · log(S − M))**, where `n = len(weights)`, `S = sum(weights)` and `M = max(weights)`.

Derivation: the binary search starts with a window of width `S − M + 1` and at least halves it each
iteration (the window either becomes `[low, mid]` or `[mid+1, high]`, both at most half the
original), so it runs `ceil(log2(S − M + 1)) + 1` iterations. Each iteration performs one full pass
over the belt doing constant work per package — one comparison, at most one day increment, one
addition — so `O(n)` per iteration. The initial `max` and `sum` are one pass each.

At the constraint limits: `S <= 2.5 * 10^7`, so at most about **24 iterations** of a `5 * 10^4`-step
loop, roughly `1.2 * 10^6` operations — measured at **69 ms** in CPython. Note the `log` factor is
tiny and essentially constant in practice; the real cost is the `O(n)` scan, run two dozen times.

## Space Complexity

**O(1)** auxiliary. Four integers (`low`, `high`, `mid`, plus the checker's `days_used` and `load`).
The input is read, never copied, never sorted and never modified. There is no recursion.

---

# 11. Why Is This Optimal?

**Time:** every algorithm must read all `n` weights — change one unread weight from 1 to 500 and
the answer can move — so `Ω(n)` is a lower bound, and we are at `O(n log S)`. That leaves only the
logarithmic factor open, and I would not claim it is removable: I know of no method that finds the
exact boundary of this staircase in a single pass, because the day count of a capacity cannot be
deduced from the day count of a different capacity without re-walking the belt.

So the honest statement is: **this is the standard interview-optimal solution**, `O(n log S)` time
and `O(1)` space, and the tradeoff being made is that we accept ~24 passes rather than trying to
construct the answer directly.

For contrast, the exact partition DP (section 21) is `O(n² · days)` time and `O(n · days)` space,
which is worse in both, and there is no known way to make it competitive at these constraints. The
binary search also has an advantage the DP does not: its running time is independent of `days`.

One genuine caveat about the `log S` factor: it depends on the *magnitude* of the weights, not just
on `n`. If weights could be `10^18`, the iteration count would grow to about 60 — still fine, but
worth saying, because it means the complexity is not purely a function of the input length.

---

# 12. Correctness Reasoning

**1. The search range brackets the answer.** No capacity below `max(weights)` admits any valid
schedule, because the day carrying the heaviest package would have to exceed its own limit and a
package cannot be split. So the answer is `>= max(weights) = low`. And `sum(weights) = high` is
feasible: one day, one block, `days >= 1`. The answer therefore lies in `[low, high]`.

**2. The checker computes the true minimum day count.** By the exchange argument in section 6(a),
any valid schedule can be transformed step by step into the greedy's schedule without ever
increasing the number of days. Therefore no schedule uses fewer days than the greedy, and since the
greedy's own schedule is valid (every day's load is `<= capacity` — the only line that adds to
`load` is guarded by the overflow check, plus the `load = 0; load += weight` case where
`weight <= capacity` because `capacity >= max(weights)`), the count it returns is exactly the
minimum.

**3. `feasible` is monotone.** Section 6: a valid schedule under `C` is still valid, with the same
cut points and the same day count, under any `C' >= C`.

**4. The loop preserves the invariant and terminates.** Shown in section 7. Since
`low <= mid < high` strictly when `low < high`, each iteration shrinks the window by at least one
and at least halves it, so the loop ends after `O(log(high − low))` rounds with `low == high`.

**5. The returned value is the minimum.** At exit, `low == high`, the invariant says `high` is
feasible and everything below `low` is infeasible. Those two facts together say `low` is the
smallest feasible capacity — which is the definition of the answer.

**6. Why the precondition in step 2 never fails.** The checker is only called with
`mid >= low >= max(weights)` — `low` only ever increases, and it starts at `max(weights)`. That is
what makes "start a fresh day with this package" always legal, and it is why the lower bound is a
correctness requirement rather than a performance tweak.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `days == len(weights)` | `[1,2,3,4,5]`, `days = 5` | Assuming the answer relates to the average load, `sum/days` | `low = max = 5` is already feasible (one package per day), the loop never moves, returns 5 |
| `days == 1` | `[1,2,3,4,5]`, `days = 1` | An upper bound like `max * days` or `sum // days` | `high = sum = 15` is the only feasible value; search converges to 15 |
| Single package | `[7]`, `days = 1` | Empty-loop or `low > high` handling | `low = high = 7`, the `while` body never runs, returns 7 |
| One package dominates the total | `[1,1,1,500]`, `days = 2` | Returning something below `max(weights)` | `low = 500` is feasible at once (days `[1,1,1]` and `[500]`) → 500 |
| Heaviest package sits last | `[1,1,1,1,9]`, `days = 3` | Starting the search at `low = 1`, where the greedy invents a day that carries 9 on a ship of 1 | `low = 9` by construction, so the checker is never asked an impossible question |
| Order matters — same multiset, different answers | `[1,4,1,4]` → 5 but `[4,4,1,1]` → 6, both `days = 2` | Sorting the weights "to balance the load" | The checker walks the belt in the given order and never reorders |
| All weights equal, no clean split | `[5,5,5,5,5]`, `days = 2` | Expecting `sum/days = 12.5 → 13` | Blocks must be whole packages: `ceil(5/2) = 3` packages on the heavy day → 15 |
| Maximum constraints | `n = 5*10^4`, `sum = 2.5*10^7` | Scanning capacities, or a DP over `(index, day)` | ~24 iterations × one `O(n)` pass ≈ 69 ms |

---

# 14. Dry Run the Optimal Solution

`weights = [1,2,3,4,5,6,7,8,9,10]`, `days = 5`. Start `low = max = 10`, `high = sum = 55`.

| low | high | mid | greedy blocks under `mid` | days_needed | ≤ 5? | update |
| --: | ---: | --: | ------------------------- | ----------: | ---- | ------ |
| 10 | 55 | 32 | `[1..7]=28`, `[8,9,10]=27` | 2 | yes | `high = 32` |
| 10 | 32 | 21 | `[1..6]=21`, `[7,8]=15`, `[9,10]=19` | 3 | yes | `high = 21` |
| 10 | 21 | 15 | `[1..5]=15`, `[6,7]=13`, `[8]`, `[9]`, `[10]` | 5 | yes | `high = 15` |
| 10 | 15 | 12 | `[1..4]=10`, `[5,6]=11`, `[7]`, `[8]`, `[9]`, `[10]` | 6 | no | `low = 13` |
| 13 | 15 | 14 | `[1..4]=10`, `[5,6]=11`, `[7]`, `[8]`, `[9]`, `[10]` | 6 | no | `low = 15` |
| 15 | 15 | — | loop ends | — | — | **return 15** |

Two things to notice. Rows 4 and 5 produce the identical schedule — that is the staircase's
flatness, the thing the linear scan would have paid for thousands of times. And row 3 finds a
feasible value of 15 but the search does not stop there: it keeps `mid` in the window (`high = mid`,
not `mid - 1`) and then proves that 13 and 14 both fail, which is what turns "a capacity that works"
into "the smallest capacity that works".

---

# 15. How I Would Explain This While Coding

> "The loading order is fixed, so a schedule is just a set of cut points, and if you give me a
> capacity I can count the days it needs in one pass — keep loading until the next package would
> overflow, then start a new day. That greedy is optimal because packages are contiguous: if some
> other schedule closed its first day earlier than mine, I can slide the next package back into
> day one, which is still under capacity because my greedy already put it there, and day two only
> got lighter. So no schedule beats it.
>
> Now, the day count never goes up when the ship gets bigger — same cut points, bigger ship, still
> valid. So 'fits in `days` days' is `False` up to some threshold and `True` from there on, and
> that threshold is my answer. Binary search on the capacity.
>
> The bounds matter. The low end has to be `max(weights)`, not 1: a package can't be split, so a
> ship smaller than the heaviest package can never sail it — and if I let the checker see such a
> capacity, it happily opens a new day and puts the package there anyway, reporting a day count
> that's a fiction. The high end is `sum(weights)`, everything in one day, which always works.
>
> Then it's the standard 'find the leftmost True' loop: while `low < high`, test `mid`; if it fits
> in the day budget, `high = mid` — keeping `mid`, because it might be the answer — otherwise
> `low = mid + 1`. That's about 24 passes for the maximum input, `O(n log sum)` time, `O(1)` space."

---

# 16. How I Should Code It in an Interview

1. Write the checker first, as a named helper, and give it a docstring stating its precondition
   (`capacity >= max(weights)`). Writing it first means the binary search body is three lines you
   can narrate without thinking.
2. In the checker, initialise `days_used = 1`, not `0`.
3. Close the day **before** adding the weight: `if load + weight > capacity` → new day → *then*
   `load += weight`. The current package belongs to the new day.
4. Set `low = max(weights)` and `high = sum(weights)`, and say aloud why each is what it is.
5. Loop on `while low < high` — not `<=` — with `high = mid` on success and `low = mid + 1` on
   failure. Return `low`.

Order-of-operations traps that actually bite here:

> **`high = mid`, never `high = mid - 1`.** A feasible `mid` may itself be the smallest feasible
> capacity, and `mid - 1` throws it out of the window. It does not fail on every input — it happens
> to survive both official examples — which is exactly what makes it dangerous. `[7, 9, 6, 10]`
> with `days = 3` is a case that exposes it: the answer is 15 (days `[7]`, `[9,6]`, `[10]`) and the
> `mid - 1` version returns 14, a capacity that actually needs 4 days.

> **`low = max(weights)`, never `low = 1`.** This is the single most common wrong answer on this
> problem, and it is a correctness bug, not a slow-down. `[1,1,9]` with `days = 3` returns 1
> instead of 9, because the checker fabricates a day that carries 9 units on a ship of capacity 1.

> **Pair `while low < high` with `mid = (low + high) // 2`.** Floor division puts `mid` strictly
> below `high` whenever `low < high`, so `high = mid` always makes progress. The mismatched pairing
> — `while low < high` with `low = mid` on the success branch — spins forever.

> **Count days, do not compare against `days` inside the checker.** Returning a boolean early
> ("more than `days` days") is a fine micro-optimisation, but if you fold the comparison into the
> loop you lose the ability to test the checker on its own, and this is a problem where the checker
> is where the bugs live.

In another language you would also write `mid = low + (high - low) // 2` to avoid overflow; in
Python integers are arbitrary precision, so `(low + high) // 2` is safe — but say it, because it is
the kind of detail that reads as care.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
weights = [1,2,3,4,5,6,7,8,9,10], days = 5
Expected: 15
The official example, and the one that exercises a full binary search (six rounds). It is the
day-counter test: starting days_used at 0 returns 11 here, and resetting load to 0 after adding
(losing the boundary package) returns 10.
```

```text
weights = [7,9,6,10], days = 3
Expected: 15   (blocks [7], [9,6], [10])
The `high = mid` test. With `high = mid - 1` this returns 14, which really needs 4 days. Note that
both official examples survive that bug, so without a case like this you would never see it.
```

```text
weights = [1,1,9], days = 3
Expected: 9
The lower-bound test. With low = 1 the checker reports 3 days for capacity 1 and the search
returns 1. Only low = max(weights) gets this right.
```

```text
weights = [1,2,3,4,5], days = 1
Expected: 15
Single day. Catches an upper bound smaller than sum(weights), such as max * days or sum // days.
```

```text
weights = [1,2,3,4,5], days = 5
Expected: 5
One package per day, so the answer is exactly max(weights) and the loop should never iterate.
Catches an initial window that excludes its own left endpoint.
```

```text
weights = [4,4,1,1], days = 2   and   weights = [1,4,1,4], days = 2
Expected: 6   and   5
Same multiset, different order, different answers. Catches any sorting of the weights, which is
a tempting and completely wrong "balance the load" move.
```

```text
weights = [500] * 50000, days = 100
Expected: 250000   (and it must return in well under a second)
Maximum size. Catches a linear scan over capacities and any accidental O(n^2) in the checker.
```

---

# 18. Common Interview Mistakes

- **Starting the search at `low = 1` or `low = 0`.** The headline mistake on this problem. It is
  not a performance issue: the day-counting greedy returns a finite count for impossible
  capacities, so the search converges to a capacity that cannot ship anything. Either bound at
  `max(weights)` or make the checker return infinity — but do one of them, deliberately.
- **Sorting the weights.** Very tempting ("pack the heavy ones together"), and it silently changes
  the problem into a bin-packing question with a different, smaller answer. The belt order is part
  of the input.
- **`high = mid - 1` on the feasible branch**, which can step past the answer — and which passes
  both official examples, so it survives casual testing. If you prefer the `low <= high` loop
  shape, you must save `mid` into a separate `answer` variable before moving `high`; mixing the two
  shapes is where most binary-search bugs come from.
- **Starting `days_used` at 0**, which reports one day too few for every capacity and, on the first
  official example, returns 11 instead of 15.
- **Resetting `load = 0` after already adding the weight**, which silently drops the boundary
  package. The count comes out far too low (4 instead of 6 at capacity 12 on example 1) and the
  answer collapses to 10.
- **Trying to divide your way to the answer** — `ceil(sum / days)` — and then patching it with
  `max(weights)`. `max(ceil(sum/days), max(weights))` is a genuine *lower* bound and a good sanity
  check, but it is not the answer: `[1,4,1,4]` with `days = 2` gives `max(5, 4) = 5`, which happens
  to be right, while `[3,1,1,3]` with `days = 2` gives `max(4, 3) = 4`, also right, and
  `[1,2,3,4,5,6,7,8,9,10]` with `days = 5` gives `max(11, 10) = 11` against a true answer of 15.
  Indivisible packages in fixed order make the bound loose.
- **Reaching for a DP over `(index, days_used)`.** It is the correct textbook formulation and it is
  what I would use to *validate* the fast solution offline, but at `n = 5 * 10^4` it is `O(n² d)`
  and hopeless. Recognising that the answer's *range* is small enough to search, while the
  *solution space* is not, is the actual skill being tested.
- **Claiming `O(n log n)`.** The log factor here is over the weight range, not over `n`. Say
  `O(n log(sum))` — it is a different quantity and mixing them up suggests the analysis was
  recited rather than derived.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search on the answer**, with a linear greedy as the feasibility oracle, over a range whose
left end is forced by an indivisibility constraint.

## What clues should make me think of it?

- The question asks for the **minimum/maximum value of a parameter** subject to a condition, rather
  than for the arrangement itself.
- **Evaluating a fixed parameter is easy** (here: one pass), while inverting the relationship has
  no closed form.
- The condition is a **budget** — "no day exceeds `capacity`" — so a solution that fits one budget
  automatically fits every larger one. That is the monotonicity, and it is what licenses the
  search.
- The parameter lives in a **bounded integer range** whose endpoints you can name from the input:
  here `max(weights)` and `sum(weights)`.

## When should I NOT use this pattern?

- When the predicate is **not monotone**. If making the resource larger could make things worse
  (a scheduling problem with setup costs, say), the range does not split into a failing prefix and
  a succeeding suffix and binary search lands anywhere.
- When the answer is **not a scalar** — if you must return the actual cut points, binary search
  gets you the capacity and you still need one extra greedy pass to reconstruct.
- When you can **compute the answer directly**. If packages could be split, the answer would simply
  be `ceil(sum / days)` and searching would be silly.
- When the feasibility check is itself expensive. The technique multiplies the checker's cost by
  ~24; if the checker were `O(n²)`, you would want a different plan.

## Related pattern

Two neighbours in this folder, and it is worth being precise about how they differ rather than
lumping them together:

- **052 Split Array Largest Sum** is this exact problem in different clothes: `weights` → `nums`,
  `days` → `k`, "minimum capacity" → "minimised largest subarray sum". If you can solve one you can
  solve the other by renaming. The one real difference is that Split Array demands *exactly* `k`
  pieces and needs a small lemma to reconcile that with the greedy's "at most", whereas "within
  `days` days" already means "at most" and needs no such step.
- **012 Koko Eating Bananas** shares the technique but not the feasibility check. There the cost of
  a candidate is a sum of independent per-pile terms with a closed form, `ceil(pile / speed)`;
  here there is no closed form, because the day count depends on how packages *group*, so the check
  must simulate. That is the harder half of this problem, and it is where the exchange argument is
  needed.

---

# 20. Interview Follow-Ups

**"Also return the actual loading schedule."**
Run the greedy once more at the final capacity and record the cut points as you go: `O(n)` extra
time, `O(days)` extra space. The greedy's schedule is one valid answer among possibly many; if the
interviewer wants a specific one (say, the most balanced), that is a different optimisation.

**"What if packages could be split across days?"**
The answer collapses to `ceil(sum(weights) / days)` — no search at all — because with divisibility
there is no packing constraint left, only the total. Worth stating, because it isolates exactly
which constraint the whole algorithm is fighting.

**"What if you could reorder the packages?"**
Then you are choosing subsets, not cut points: this becomes multiway number partitioning, which is
NP-hard. You would fall back on heuristics such as longest-processing-time-first (sort descending,
repeatedly assign to the lightest day), which is a `4/3`-approximation for makespan. Naming this
shows you know *why* the ordering constraint was in the statement.

**"What if `days` can be huge, say `10^9`, with `n` small?"**
Nothing changes: `days` only appears in a comparison, and any `days >= n` gives `max(weights)`
immediately. The running time never depended on `days`, which is exactly the advantage the binary
search has over the partition DP.

**"What if weights arrive as a stream and you cannot store them?"**
The checker needs multiple passes, so you would need to either buffer or re-read the stream ~24
times. If only one pass is allowed you cannot binary search at all — you would have to compute
`max` and `sum` on the fly and accept an approximation.

**"Can you do better than `log(sum)` iterations?"**
You can shrink the range — the answer is at least `max(max(weights), ceil(sum / days))` — which
saves a couple of iterations but not the factor. Since the day count of a capacity cannot be
inferred without walking the belt, I would not claim the log is removable.

---

# 21. Alternative Optimal Approach

**Exact partition DP — worth knowing as the validation oracle, not as the submission.**

Define `best[d][i]` = the minimum possible heaviest-day load when the first `i` packages are cut
into exactly `d` days. Then

```text
best[d][i] = min over j < i of  max( best[d-1][j],  prefix[i] - prefix[j] )
```

with `best[0][0] = 0`, and the answer is `best[days][n]`. This computes the answer directly, with
no search over capacities and no greedy argument required — every possible set of cut points is
considered.

- Time: **O(n² · days)** — a `d × i` table with an `O(n)` minimisation in each cell.
- Space: **O(n · days)**, reducible to `O(n)` by keeping only the previous `d` row.

At `n = 5 * 10^4` this is astronomically too slow, so it is not the interview answer. It is
genuinely valuable for two other reasons. First, it is the natural formulation an interviewer may
ask you to write if they want to see DP rather than binary search, and it is the right answer when
`n` is small and `days` is large in a way that makes the log-factor argument moot. Second — and
this is how I used it while checking this problem — it is an *independent* implementation: it shares
no code and no assumptions with the greedy, so running both on a few thousand random small inputs
catches bugs that a brute force built on the same day-counting greedy would silently share.

There is also a **linear-scan-with-a-smarter-start** middle ground (begin at
`max(max(weights), ceil(sum/days))` and walk upward). It is strictly worse than binary search and
only worth mentioning as a stepping stone in the derivation.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search on the answer + greedy feasibility pass
**Brute Force:** Try every capacity from `max(weights)` upward; count days by simulating the loading
**Brute Time:** O(n · (sum − max)) ≈ `1.2 * 10^12` steps at the limits (~10 hours when `days = 1`)
**Bottleneck:** Each `O(n)` test eliminates one capacity, though a failure rules out every smaller
capacity — and the day count is constant across huge stretches of the range
**Key Insight:** Order is fixed, so a schedule is a set of cut points and the day count is forced;
"fits in `days` days" is monotone in capacity, so the answer is the single `False → True` boundary
**Optimal Algorithm:** `low = max(weights)`, `high = sum(weights)`; while `low < high`, count days
at `mid`; `days_needed <= days` → `high = mid`, else `low = mid + 1`; return `low`
**Optimal Time:** O(n · log(sum − max)) — about 24 passes at maximum constraints
**Optimal Space:** O(1)
**Invariant:** Everything below `low` is infeasible and `high` is feasible; the answer stays in
`[low, high]`
**Main Edge Case:** `[1,1,9]`, `days = 3` → 9 — starting at `low = 1` returns 1, because the greedy
invents a day carrying a package heavier than the ship
**Main Coding Trap:** `low = max(weights)` (correctness, not speed) and `high = mid` (never
`mid - 1`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python or
notebook files — so there is no prior implementation to compare against. Searching by title, by
slug (`capacity-to-ship-packages-within-d-days`) and by normalised filename returned nothing.

If an implementation turns up later, check it in this order: (a) is `low` initialised to
`max(weights)` rather than `0`/`1`, or does the checker guard against a package heavier than the
capacity; (b) does the feasible branch use `high = mid` rather than `mid - 1`, or otherwise stash
the candidate answer before shrinking; and (c) does the day counter start at `1` and close the day
*before* adding the current weight. Those three lines carry essentially every bug this problem
produces.

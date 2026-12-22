# Koko Eating Bananas

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/koko-eating-bananas
**Topics:** Array, Binary Search
**Main Pattern:** Binary Search on the Answer (monotone predicate / parametric search)
**CSV Position:** 12
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

There are `n` piles of bananas and `h` hours available. Before starting, Koko commits to one
constant integer speed `k` (bananas per hour) and cannot change it. Each hour she picks **one**
pile and eats up to `k` bananas from it; if that pile has fewer than `k` bananas left she
finishes it and then sits idle for the rest of the hour. We must return the **smallest** `k`
that lets her clear every pile within `h` hours.

Details that actually change the algorithm:

- **One pile per hour, and leftover time in an hour is wasted.** This is the single most
  load-bearing sentence in the statement. It means a pile of size `p` takes exactly
  `ceil(p / k)` hours *on its own*, and the total is `sum of ceil(p_i / k)` — **not**
  `ceil(sum(p_i) / k)`. Those two formulas give different answers (see section 18), and
  confusing them is the most common wrong solution here.
- **`k` is a positive integer.** So the answer space is a set of integers, which is what makes
  a discrete binary search legal.
- **The order of the piles is irrelevant.** Each pile's cost depends only on its own size and
  `k`, and the costs add. Nothing here is a sequence problem, so sorting buys nothing.
- **A solution always exists.** The constraints guarantee `piles.length <= h`, and at speed
  `k = max(piles)` every pile falls in exactly one hour, so `k = max(piles)` costs exactly
  `n <= h` hours. We never have to return "impossible", and we get a free upper bound.
- Constraints: `1 <= piles.length <= 10^4`, `piles.length <= h <= 10^9`,
  `1 <= piles[i] <= 10^9`.

What makes it hard is that we are not searching *inside* the input. We are searching over the
**space of possible answers** — every integer from 1 to 10⁹ — and there is no formula that
computes the right `k` directly. All we can do is **test** a candidate `k`. The problem is
therefore about turning "I can test any candidate cheaply" into "I can find the best candidate
cheaply".

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the rules, and specifically pin down the one-pile-per-hour rule, because it decides
   the cost function.
2. Write down the cost function explicitly before doing anything else:
   `hours(k) = sum of ceil(p / k)`. Everything follows from it.
3. Note the answer's range: at least 1, at most `max(piles)` — and say why the top of the range
   is guaranteed to work.
4. Name the linear scan over speeds and price it.
5. Point out that the scan is throwing away information, and that the information it throws
   away is monotonicity.

Something you could actually say:

> "Koko fixes one speed up front, and each hour she works on a single pile — she can't finish
> one pile and start the next in the same hour. So a pile of size `p` costs `ceil(p / k)` hours
> by itself, and the total is the sum of those ceilings. Let me sanity-check with
> `[3, 6, 7, 11]` at speed 4: that's 1 + 2 + 2 + 3 = 8 hours, which fits `h = 8`, and at speed
> 3 it's 1 + 2 + 3 + 4 = 10, which doesn't — so 4 looks right.
>
> The answer is at least 1, and at most `max(piles)`, because at that speed every pile takes
> exactly one hour and the problem guarantees `h` is at least the number of piles. So I could
> just try 1, 2, 3, … until one fits — but `max(piles)` can be 10⁹, so that's up to 10⁹ trials
> at 10⁴ work each. What I actually want is to exploit the fact that going faster can never
> make things take longer."

---

# 3. Clarifying Questions

- Can Koko eat from two different piles in the same hour if she finishes the first one early?
  (No — and this is the question to ask, because it defines the cost function.)
- Must `k` be an integer, or can it be fractional?
- Is `h` always at least the number of piles, so an answer is guaranteed to exist?
- Can a pile be empty (size 0)? (Constraints say no, but the answer changes what your loop must
  tolerate — a 0 pile would contribute 0 hours, not 1.)
- Should I return the speed, or the number of hours actually used at that speed?

Do **not** ask whether the piles are sorted, or whether she must eat them in order — neither
matters, since the total is a sum and addition commutes. Saying *why* it does not matter is
worth more than asking.

**Which constraints decide the algorithm:** `piles[i]` up to `10^9` sets the size of the search
space — the answer can be anywhere in `[1, 10^9]`, so anything that walks candidate speeds one
at a time is dead. `piles.length` up to `10^4` is small, which means an O(n) feasibility test
per candidate is cheap; combined with `log2(10^9) ≈ 30`, a binary search costs about
`30 × 10^4 = 3 × 10^5` operations. And `piles.length <= h` is what guarantees feasibility at
`max(piles)`, which is what makes the upper bound of the search safe.

One more constraint reading, for non-Python interviews: `hours(1)` can be
`10^4 × 10^9 = 10^13`, which overflows a 32-bit signed integer. In Python this is a non-issue,
but saying "in Java I'd accumulate into a `long`" is a cheap point.

---

# 4. What Should I Notice?

### "Return the **minimum** `k` such that …"

The thing being returned is a *number satisfying a condition*, not a subarray, index, or
arrangement. Whenever a problem's output is "the smallest/largest value for which some property
holds", the property itself becomes the object of study — you should immediately try to write
the property as a boolean function of the candidate and ask whether it is monotone.

### The cost of a candidate is easy; the best candidate is not

Given `k`, computing `hours(k)` is a trivial O(n) loop. Given `h`, there is no closed form for
the smallest valid `k`, because `sum of ceil(p_i / k)` is a staircase function with `n` separate
sets of jump points and no clean inverse. **Cheap to verify, hard to construct** is the
signature of search-on-the-answer.

### The answer lives in a small, known, integer range

`k >= 1` because she must eat something; `k <= max(piles)` because beyond that speed nothing
changes — the largest pile already takes one hour and no pile can take less than one. So the
candidate set is `{1, 2, …, max(piles)}`, a finite ordered list. That "finite and ordered" is
exactly what binary search needs a handle on.

### Faster can never hurt

Eating faster cannot make any pile take more hours. That is obvious in words, and it is the
entire licence for binary search — section 6 makes it precise.

### The ceiling, not the division

`ceil(p / k)`, from the wasted-remainder rule. Two consequences: the cost function is a step
function (so many different `k` values share the same cost, and the answer is the left edge of
a step), and you must compute the ceiling with integer arithmetic, not floats.

---

# 5. Brute-Force Approach

## Intuition

We know the answer is an integer in `[1, max(piles)]`, and we know how to test any candidate.
So test them in increasing order and return the first one that fits. Since we scan upwards, the
first success is by construction the minimum.

## Algorithm

1. For `speed` from `1` to `max(piles)`:
2. &nbsp;&nbsp;Compute `hours = sum of ceil(pile / speed)` over all piles.
3. &nbsp;&nbsp;If `hours <= h`, return `speed`.
4. Return `max(piles)` — unreachable, since `max(piles)` always fits, but it keeps the function
   total.

## Python Code

```python
from typing import List


class SolutionBrute:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        for speed in range(1, max(piles) + 1):
            hours = 0
            for pile in piles:
                hours += (pile + speed - 1) // speed   # ceil(pile / speed)
            if hours <= h:
                return speed
        return max(piles)   # unreachable: h >= len(piles) makes max(piles) feasible
```

## Time Complexity

Let `n = len(piles)` and `M = max(piles)`. The outer loop runs once per candidate speed, up to
`M` times. Each iteration walks all `n` piles doing one integer division and one addition, so
one candidate costs O(n). Total: **O(n · M)**.

At the constraint limits that is `10^4 × 10^9 = 10^13` divisions — around a hundred thousand
seconds of Python at best. Even the *good* case is bad: whenever the answer is large (say the
piles are big and `h` is barely above `n`), the loop grinds through almost the whole range.

## Space Complexity

**O(1)** auxiliary. `hours` is accumulated in a running integer rather than a list, so nothing
scales with `n` or `M`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work has a very specific shape here, and naming it precisely is what leads to the
fix. When we test `speed = 5` and find it too slow, we learn something far stronger than
"5 fails": we learn that **1, 2, 3 and 4 must fail too**, because they are all slower and
slower can only take longer. The loop discards that implication and dutifully tests `speed = 6`
next, having eliminated exactly one candidate out of a billion with an O(n) computation.

Put differently: each O(n) test yields one full bit-worth of information about the whole range,
and we spend it eliminating a single value. The fix is not to make the test faster — it is
already optimal at O(n) — but to make each test eliminate *half* the remaining range.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Strictly speaking nothing is *recomputed* — each candidate is tested once. The waste is of a
different kind: **each test produces a conclusion about many candidates and we act on only
one of them.** Testing `k` and finding it infeasible proves every speed below `k` infeasible;
testing `k` and finding it feasible proves every speed above `k` feasible. The linear scan
throws both implications away.

That is worth internalising as a category. Some brute forces are slow because they redo
arithmetic (Two Sum); this one is slow because it under-uses the result of each step.

## What information do I wish I had?

> "After testing one speed, I want to eliminate *half* of the remaining candidates, not one."

For that to be possible, the candidates must be ordered in a way that a single test can split.
So the real wish is:

> "I wish the sequence `feasible(1), feasible(2), …, feasible(M)` were sorted — all the
> failures first, then all the successes, with exactly one crossing point."

If that holds, one test at the midpoint tells me which half the crossing point is in, and I can
throw the other half away without ever touching it.

## What data structure or technique provides that?

**Binary search on the answer** — not on the array, on the space of candidate speeds. No data
structure is needed at all; what is needed is a *proof* that the candidate space is sorted with
respect to feasibility. That proof is below, and it is the part an interviewer is actually
grading.

### Deriving the monotone predicate

Define, for a candidate speed `k >= 1`:

```
hours(k)    = sum over piles of ceil(p / k)
feasible(k) = (hours(k) <= h)
```

**Claim: `hours` is non-increasing in `k`.**
Take any single pile `p` and any `k1 < k2`. Then `p / k1 >= p / k2` as real numbers, and the
ceiling function is non-decreasing, so `ceil(p / k1) >= ceil(p / k2)`. That holds for every
pile independently, and summing a family of inequalities that all point the same way preserves
the direction. Hence `hours(k1) >= hours(k2)`.

**Corollary: `feasible` is monotone — once true, always true.**
If `feasible(k)` holds and `k' > k`, then `hours(k') <= hours(k) <= h`, so `feasible(k')`
holds. Contrapositive: if `feasible(k)` is false then `feasible(k')` is false for every
`k' < k`.

So the boolean vector over the candidate range has exactly the shape

```
k:          1  2  3  4  5  6  7  8  9 10 11
feasible:   F  F  F  T  T  T  T  T  T  T  T
                    ^
                    the answer: the first True
```

It is a **sorted array of booleans that we never have to build**. That is precisely the object
binary search consumes, and "the smallest `k` with `feasible(k)`" is precisely the
`bisect_left`-style boundary query.

Two conditions had to hold, and both were earned rather than assumed:

1. **A cheap decision procedure.** `feasible(k)` is O(n). (If the check were exponential,
   halving the range would not save us.)
2. **Monotonicity.** Proved above from the monotonicity of `ceil`. Without it, a midpoint test
   tells you nothing about either half — this is the condition people skip, and it is the
   condition that fails in the near-identical-looking variants in section 19.

### What are the bounds, and why are they safe?

- **Low = 1.** Speed 0 is not a legal speed, and it would also divide by zero.
- **High = max(piles).** This is not just an arbitrary large number: it is *provably feasible*,
  because at that speed every pile finishes within its first hour, so `hours(max(piles)) = n`,
  and the constraints guarantee `n <= h`. Having a provably feasible upper bound means the
  search can never run off the end and never has to report failure.

Using `high = 10**9` would also be correct but wastes a couple of iterations; using
`high = sum(piles)` is correct but sloppier; using `high = h` is **wrong**, because `h` may be
smaller than a single pile.

## What complexity does that remove?

Each iteration performs one O(n) feasibility test and discards half the candidate interval.
Starting from a range of width `M`, the number of iterations is `ceil(log2(M))` — about **30**
when `M = 10^9`. So:

**O(n · M) → O(n · log M)**, i.e. `10^13` operations down to roughly `3 × 10^5`. Space is
unchanged at O(1); this optimisation costs nothing but the reasoning.

---

# 7. Optimal Approach

## Core Idea

Binary search the *answer*, not the input. Keep a half-open bracket `[low, high]` that is known
to contain the smallest feasible speed. Test the midpoint. If it is feasible, the answer is at
or below it, so pull `high` down to `mid` — keeping `mid` in play, because it may itself be the
answer. If it is infeasible, the answer is strictly above it, so push `low` to `mid + 1`.
Stop when the bracket collapses to one value.

## Why This Works

Every step is justified by the monotonicity proved in section 6, and by nothing else. When
`feasible(mid)` is true, monotonicity says every speed above `mid` is also feasible, so none of
them can be the *minimum* feasible speed unless `mid` itself is excluded — which it is not, so
we keep `mid` and drop everything above it. When `feasible(mid)` is false, monotonicity says
every speed below `mid` is also infeasible, so we drop `mid` and everything below it in one
move. Each test removes about half the remaining candidates and never removes the answer.

## Invariant

**The smallest feasible speed always lies in the closed interval `[low, high]`.**

Stated in its two useful halves:

- **Every speed strictly below `low` has been proven infeasible.** True initially (nothing is
  below 1), and re-established by the `low = mid + 1` branch, which fires only after
  `feasible(mid)` came back false — and by monotonicity that condemns everything `<= mid`.
- **`high` is feasible.** True initially, because `high = max(piles)` costs exactly `n <= h`
  hours. Re-established by the `high = mid` branch, which fires only when `feasible(mid)` is
  true.

Together these force the answer into `[low, high]`. A secondary invariant carries termination:
because `low < high` on entry to the body and `mid = (low + high) // 2` **floors**, we always
get `low <= mid < high`, so `high = mid` strictly decreases `high` and `low = mid + 1` strictly
increases `low`. The interval shrinks every single iteration and the loop cannot hang.

---

# 8. Step-by-Step Optimal Algorithm

1. Write a helper `hours_needed(speed)` that returns `sum of (pile + speed - 1) // speed` over
   all piles. Use integer arithmetic — no `math.ceil` on a float division.
2. Set `low = 1`.
3. Set `high = max(piles)`, and note out loud that this value is known-feasible.
4. While `low < high`:
5. &nbsp;&nbsp;`mid = (low + high) // 2` — floor division, which guarantees `mid < high`.
6. &nbsp;&nbsp;If `hours_needed(mid) <= h`: set `high = mid`. (`mid` stays a candidate.)
7. &nbsp;&nbsp;Else: set `low = mid + 1`. (`mid` is eliminated along with everything below it.)
8. When the loop exits, `low == high`. Return `low`.

There is deliberately **no** `best` variable and **no** `return mid` inside the loop. The
answer is whatever the bracket collapses to, and the invariant is what makes that safe.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        def hours_needed(speed: int) -> int:
            total = 0
            for pile in piles:
                total += (pile + speed - 1) // speed   # integer ceiling, no floats
            return total

        low, high = 1, max(piles)      # high is feasible: it costs exactly len(piles) hours

        while low < high:
            mid = (low + high) // 2
            if hours_needed(mid) <= h:
                high = mid             # mid works, so the answer is mid or smaller
            else:
                low = mid + 1          # mid is too slow, so the answer is strictly bigger

        return low
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n · log M)** where `n = len(piles)` and `M = max(piles)`.

- `hours_needed` touches each of the `n` piles exactly once and does one addition, one
  subtraction and one integer division per pile — all constant-time on machine-word integers.
  So one feasibility test is Θ(n). It is not amortised or expected: it is exact.
- The loop's interval starts with width `M - 1 + 1 = M` and at least halves each iteration
  (rounding aside), so it runs at most `ceil(log2 M)` times. For `M = 10^9` that is 30.
- Multiplying: `30 × 10^4 = 3 × 10^5` divisions in the worst case, a few milliseconds.

Note that `n` and `M` are independent: the log factor comes from the *value range*, not the
array length. This is the tell-tale complexity signature of binary-search-on-answer — you will
see `O(n log(range))` rather than `O(n log n)`.

## Space Complexity

**O(1)** auxiliary. Four integers (`low`, `high`, `mid`, `total`) plus the loop variable. The
helper accumulates a running sum rather than materialising a list of per-pile hours, and there
is no recursion, so no stack growth. Notably we never build the boolean array we conceptually
binary-search over — it exists only in the argument.

---

# 11. Why Is This Optimal?

**A lower bound of Ω(n) is easy to defend.** Any correct algorithm must read every pile: if it
skipped `piles[j]`, an adversary could raise that pile to `10^9` and change the answer without
the algorithm noticing. So Θ(n) work is unavoidable, and we are within a `log M` factor of it.

**The log factor is not proven necessary, so do not claim this is asymptotically optimal.**
This is the standard interview-optimal solution and the one to give, but the honest statement
is: no better bound than `O(n log M)` is known for this problem, and the log is the price of
having no closed-form inverse for `sum of ceil(p_i / k)`. If the piles could be shared across
hours the answer *would* have a closed form (see section 20) and the whole log would vanish —
which is a nice way to show you understand where the cost is coming from.

**Space is optimal.** O(1) auxiliary is the floor for any algorithm that must produce a single
integer, and we hit it.

Worth mentioning as a constant-factor refinement: `hours_needed` can bail out early once the
running total exceeds `h`, which often cuts the infeasible tests short. It does not change the
asymptotics, and it is not worth writing unless asked.

---

# 12. Correctness Reasoning

**The cost model is right.** At speed `k`, a pile of `p` bananas is worked on in whole hours,
`k` bananas at a time, and no other pile may share those hours. After `t` hours on that pile
`max(0, p - t·k)` bananas remain, so the pile is finished at the smallest `t` with `t·k >= p`,
which is `t = ceil(p / k)`. Because hours are never shared, the total over all piles is the
plain sum of these values. (The verification script checks this identity against a literal
hour-by-hour simulation on 300 random inputs, rather than taking it on faith.)

**The predicate is monotone.** Proved in section 6 from the monotonicity of `ceil`, pile by
pile, then summed.

**The bracket always contains the answer.** By the invariant in section 7: everything below
`low` is refuted, and `high` is a witness that a feasible speed exists at or below it. Both
branches of the `if` preserve this, and the initial state satisfies it because
`feasible(max(piles))` is guaranteed by `piles.length <= h`.

**The loop terminates.** With `low < high` and floor division, `low <= mid < high`. The
`high = mid` branch therefore strictly decreases `high`, and the `low = mid + 1` branch strictly
increases `low` (since `mid >= low`). The non-negative quantity `high - low` strictly decreases
each pass, so the loop performs finitely many iterations and exits with `low == high`.

**The returned value is the minimum feasible speed.** At exit the interval is the single value
`low = high`. The invariant's second half says `high` is feasible, so `low` is feasible. Its
first half says every speed strictly below `low` is infeasible. A feasible value with no smaller
feasible value below it is by definition the minimum. Note this argument never assumes the loop
"found" the answer at a particular iteration — the answer is squeezed out by the bracket, which
is why no `best` variable is needed.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `h == len(piles)` (tightest possible) | `[3,6,7,11], h = 4` → `11` | Search range that excludes `max(piles)`, e.g. `high = max(piles) - 1` or `high = h` | `high` starts at `max(piles)`, which is exactly the answer here; the loop simply never lowers it |
| Enormous `h` — answer is 1 | `[1,1,1], h = 10^9` → `1` | Starting `low = 0`, giving `mid = 0` and a `ZeroDivisionError` on the first test | `low = 1`, so speed 0 is never even considered |
| Single pile | `[10^9], h = 2` → `500000000` | Off-by-one in the ceiling: `p // k` gives 2 hours only if you round up correctly | `(10^9 + 5·10^8 - 1) // 5·10^8 = 2 <= 2`, and speed `5·10^8 - 1` needs 3 hours |
| One giant pile among tiny ones | `[1,1,1,10^9], h = 5` → `500000000` | Assuming the answer only depends on `max(piles)`; the three 1-piles still burn an hour each | The sum of ceilings charges 1 hour per small pile, leaving only 2 hours for the big one |
| Sum-of-ceilings vs one big pile | `[1,9], h = 3` → `5` | `ceil(sum/k)` would accept `k = 4` (`ceil(10/4) = 3`), but the true cost of `k = 4` is `1 + 3 = 4` hours | Costs are summed per pile, so the one-pile-per-hour rule is respected |
| All piles equal | `[5,5,5,5], h = 8` → `3` | Assuming the answer divides the pile size evenly; here `ceil(5/3) = 2` and `4 × 2 = 8` | Ceilings are computed per pile, so a non-divisor speed is evaluated correctly |
| Minimum input | `[1], h = 1` → `1` | Loop that requires at least two candidates, or `while low <= high` with `high = mid` (infinite loop) | `low == high == 1` on entry, the loop body never runs, and `low` is returned |
| Very large hour totals | `hours(1)` up to `10^4 × 10^9 = 10^13` | 32-bit overflow in Java/C++ turning a huge total negative and making speed 1 look feasible | Python integers are unbounded; in a typed language accumulate into a 64-bit `long` |

---

# 14. Dry Run the Optimal Solution

`piles = [3, 6, 7, 11]`, `h = 8`. First, the predicate over the whole candidate range — the
table we binary search but never build:

| k | 1 | 2 | 3 | **4** | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| - | - | - | - | - | - | - | - | - | - | -- | -- |
| `hours(k)` | 27 | 15 | 10 | **8** | 8 | 6 | 5 | 5 | 5 | 5 | 4 |
| `<= 8`? | F | F | F | **T** | T | T | T | T | T | T | T |

One rising edge, no falls — exactly the monotone shape section 6 proved. The answer is the
first `T`, at `k = 4`. Now the search:

| iter | low | high | mid | `hours(mid)` | `<= 8`? | new bracket |
| ---- | --: | ---: | --: | -----------: | ------- | ----------- |
| start | 1 | 11 | – | – | – | `[1, 11]` |
| 1 | 1 | 11 | 6 | `1+1+2+2 = 6` | T | `high = 6` → `[1, 6]` |
| 2 | 1 | 6 | 3 | `1+2+3+4 = 10` | F | `low = 4` → `[4, 6]` |
| 3 | 4 | 6 | 5 | `1+2+2+3 = 8` | T | `high = 5` → `[4, 5]` |
| 4 | 4 | 5 | 4 | `1+2+2+3 = 8` | T | `high = 4` → `[4, 4]` |
| exit | 4 | 4 | – | – | – | `low == high`, return **4** |

Four O(n) tests instead of four out of eleven — and on the real constraint range, thirty tests
instead of a billion. Note iteration 4: `mid` equals `low`, feasible, and `high` collapses onto
it. That is the case that would spin forever under `while low <= high` with `high = mid`, which
is why the template pairs `low < high` with `high = mid`.

---

# 15. How I Would Explain This While Coding

> "First I'll write the cost function, because everything depends on getting it right: total
> hours at speed `k` is the sum over piles of `ceil(pile / k)`, summed per pile rather than one
> ceiling over the total — she can't start a second pile in the same hour. I'll compute the
> ceiling as `(pile + speed - 1) // speed` so I never touch floating point.
>
> Now, the brute force is to try speeds 1, 2, 3 upward and return the first that fits, which is
> up to a billion O(n) tests. But look at what a single test tells me: if speed 5 is too slow,
> then 4, 3, 2 and 1 are all too slow as well, because a smaller speed can only take longer —
> `ceil` is monotone, so `hours` is non-increasing in `k`. That means the vector of pass/fail
> over the speed range is all fails then all passes, one crossing point. A sorted boolean array
> is exactly what binary search eats.
>
> So: `low = 1`, and `high = max(piles)` — and that upper bound is guaranteed to work, because
> at that speed every pile takes one hour and the problem promises `h >= len(piles)`. Then the
> standard boundary search: while `low < high`, test the midpoint; if it fits, `high = mid`,
> keeping mid because it might be the answer; if it doesn't, `low = mid + 1`. The bracket always
> contains the answer, it shrinks every iteration, and when it collapses `low` *is* the answer —
> so I don't need a separate best-so-far variable. That's O(n log(max pile)), roughly thirty
> passes over ten thousand piles."

---

# 16. How I Should Code It in an Interview

1. **Write `hours_needed` first, as a named inner function.** It makes the binary search body
   read like the argument you just gave, and it is the piece most likely to be wrong.
2. **Compute the ceiling with integers**: `(pile + speed - 1) // speed`, or `-(-pile // speed)`.
   Say why: floats lose exactness at nine-digit magnitudes, and `math.ceil(p / k)` is a real
   source of wrong answers in this family of problems.
3. **Set `low = 1` and `high = max(piles)`, and justify `high` out loud.** That one sentence is
   what turns the code from "a binary search" into "a binary search I can prove terminates
   correctly".
4. **Use one template and stick to it**: `while low < high` paired with `high = mid` /
   `low = mid + 1`, returning `low`.
5. **Return `low`, not `mid`.** `mid` is a local probe, not the answer.

Order-of-operations traps that actually bite here:

> **`low` must start at 1, not 0.** With `low = 0` the very first `mid` can be 0 and
> `hours_needed(0)` divides by zero. This is not hypothetical — it is the standard crash on this
> problem.

> **Do not mix binary-search templates.** `while low < high` goes with `high = mid` and
> `low = mid + 1`. `while low <= high` goes with `high = mid - 1`, `low = mid + 1`, and an
> explicit `best` variable. Pairing `while low <= high` with `high = mid` gives an infinite loop
> the moment `low == high == mid`; pairing `while low < high` with `high = mid - 1` can skip
> over the answer. Pick one and write it the same way every time.

> **The floor in `mid = (low + high) // 2` is load-bearing.** It guarantees `mid < high` when
> `low < high`, which is what makes the `high = mid` branch strictly shrink the interval. If you
> "improved" it to a ceiling midpoint while keeping `high = mid`, the loop would hang.

> **Sum the ceilings; do not ceil the sum.** Write `total += ceil(pile / speed)` inside the
> loop, never `ceil(total / speed)` after it. Section 18 has the counterexample.

> **Do not shrink using `h`.** `high = h` is a tempting-looking bound and is wrong whenever a
> single pile exceeds `h` — e.g. `[10^9], h = 2`, where the answer is far above `h`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
piles = [3, 6, 7, 11], h = 8
Expected: 4
The happy path, with the answer strictly inside the range. Catches an off-by-one that
returns 5 (the next feasible speed) or 3 (the last infeasible one).
```

```text
piles = [30, 11, 23, 4, 20], h = 5
Expected: 30
h equals the number of piles, so only max(piles) works and the answer sits at the very top
of the search range. Catches high = max(piles) - 1, high = h, or any bound that excludes it.
```

```text
piles = [1, 9], h = 3
Expected: 5
The sum-of-ceilings test. A solution that computes ceil(sum(piles) / k) returns 4 here,
because ceil(10/4) = 3 <= 3 — but the real cost of speed 4 is ceil(1/4) + ceil(9/4) = 4.
```

```text
piles = [1, 1, 1, 1000000000], h = 5
Expected: 500000000
Tiny piles each still consume a whole hour, leaving only 2 hours for the giant pile. Catches
"the answer only depends on max(piles)", and stresses integer ceiling at 10^9 magnitude.
```

```text
piles = [1, 1, 1], h = 1000000000
Expected: 1
The answer is at the very bottom of the range. Catches low = 0 (ZeroDivisionError on the
first probe) and catches a loop that never tests the lowest candidate.
```

```text
piles = [1], h = 1
Expected: 1
Minimum-size input where low == high before the loop even starts. Catches a do-while-shaped
loop, and catches `while low <= high` paired with `high = mid`, which hangs here.
```

---

# 18. Common Interview Mistakes

- **Using `ceil(sum(piles) / k)` instead of `sum(ceil(p / k))`.** Concrete counterexample:
  `piles = [1, 9], h = 3`. The one-big-pile model says `ceil(10 / 4) = 3 <= 3`, so it returns
  4. But at speed 4 the real schedule is 1 hour for the pile of 1 (three bananas of capacity
  wasted) plus 3 hours for the pile of 9 — 4 hours, over budget. The correct answer is 5. If you
  cannot produce a counterexample like this on demand, you have not really understood the
  one-pile-per-hour rule.
- **`low = 0`.** Immediate `ZeroDivisionError`, and 0 was never a legal speed anyway.
- **`math.ceil(pile / speed)` on floats.** Works for the samples, and is a precision landmine at
  `10^9` magnitudes (and an outright wrong-answer generator once values reach `10^15+` in
  related problems). Use integer arithmetic.
- **Mixing binary-search templates**, giving either an infinite loop or an off-by-one. This is
  by far the most common *implementation* failure on this problem, as opposed to an algorithm
  failure — and telling those two apart quickly is the skill.
- **`high = h`.** Looks plausible ("she can't need more speed than hours"), and breaks whenever
  one pile is bigger than `h`.
- **Binary searching without arguing monotonicity.** If you cannot say why the predicate never
  flips back, you do not know that your binary search is valid — you are pattern-matching. Say
  the `ceil` argument out loud; it takes ten seconds.
- **Claiming O(log n).** The complexity is O(n log M): every probe costs a full pass over the
  piles. Getting this wrong suggests you think the array is what is being searched.
- **Sorting the piles first.** Harmless but pointless — the cost is a sum, so order is
  irrelevant. It also signals that you have not noticed *why* order is irrelevant.
- **Forgetting 64-bit accumulation in Java/C++.** `hours(1)` reaches `10^13`.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search on the answer** (also called parametric search, or binary search over a monotone
predicate). You do not search the input array; you search the space of possible outputs, using a
cheap feasibility check as the comparator.

## What clues should make me think of it?

- The question asks for a **minimum or maximum value such that a condition holds** — "minimum
  speed", "minimum capacity", "maximum distance", "smallest largest sum".
- **Verification is much easier than construction**: given a candidate answer you can score it
  in O(n) or O(n log n), but there is no formula that produces it directly.
- The candidate answers form a **bounded range of integers** with an obvious lower and upper
  bound you can name — and, ideally, an upper bound you can *prove* feasible.
- The condition is **monotone in the candidate**: relaxing the answer never makes the condition
  harder. Test this explicitly before writing any code — it is the whole licence.
- A complexity signature of `O(n log(max value))` in the constraints — `n` small, values up to
  `10^9`.

## When should I NOT use this pattern?

- **When the predicate is not monotone.** "Find `k` such that the total is *exactly* `h` hours"
  is not monotone — feasibility can be true at `k = 4`, false at `k = 5`, true again at `k = 7`.
  A midpoint probe then tells you nothing about either side.
- **When a closed form exists.** If Koko could switch piles mid-hour, the answer is just
  `ceil(sum(piles) / h)` in O(n), and binary searching would be an embarrassing overcomplication.
  Always spend ten seconds looking for the formula first.
- **When the answer space is continuous** and no precision is specified — you then need a
  tolerance (`while high - low > 1e-9`) and a discussion of how many iterations that implies.
- **When the check is expensive relative to the range.** If a single feasibility test costs more
  than scanning all candidates, the halving buys nothing.

## Related pattern

**Capacity To Ship Packages Within D Days (1011)** is the same algorithm with a different check:
the feasibility test is a greedy packing simulation rather than a sum of ceilings, and the lower
bound is `max(weights)` rather than 1 because a package cannot be split. **Split Array Largest
Sum (410)** and **Minimum Number of Days to Make m Bouquets (1482)** are the same shape again.
Learning one of these properly means learning all of them, because the only thing that changes
is the body of the `feasible` function — which is exactly why deriving the predicate, rather
than memorising the loop, is the transferable skill.

---

# 20. Interview Follow-Ups

**"What if Koko can move to the next pile within the same hour?"**
Then the hour count is `ceil(sum(piles) / k)`, and the minimum `k` has a closed form:
`k = ceil(sum(piles) / h)`. O(n) time, no search at all. This is the cleanest way to show what
the one-pile-per-hour rule actually costs you — it is the reason the log factor exists.

**"What if `k` may be a real number?"**
`hours(k)` is still a step function, so it only changes value at the breakpoints `p_i / j` for
integer `j`. The infimum of the feasible set is attained at one of those breakpoints, so you
binary search the same predicate over that candidate set instead of over the integers. The
structure is unchanged; only the candidate set is.

**"What if `h` could be smaller than the number of piles?"**
Then no speed works, and the current upper bound is no longer provably feasible. Add one check
before the loop: if `hours_needed(max(piles)) > h`, return `-1`. Without that, the search
silently returns `max(piles)`, which does not actually fit.

**"Return the number of hours she actually spends at the optimal speed."**
`hours_needed(answer)` — one more O(n) pass. It will typically be strictly less than `h`,
because the cost function is a staircase and the answer sits at the left edge of a step.

**"There are 10⁶ piles and the check is too slow."**
The check is already Θ(n) and cannot be beaten asymptotically, but you can (a) early-exit once
the running total exceeds `h`, and (b) collapse duplicate pile sizes with a `Counter`, so the
loop iterates over distinct sizes weighted by their counts. Both are constant-factor wins.

**"How would you find the *maximum* speed that still takes at least `h` hours?"**
The predicate flips direction, so the boolean vector becomes T…T F…F and you are looking for the
last `T`. Keep `while low < high` but use the ceiling midpoint `mid = (low + high + 1) // 2`
with `low = mid` / `high = mid - 1`. Knowing both halves of the template — and why the midpoint
rounding has to flip with it — is what the follow-up is testing.

---

# 21. Alternative Optimal Approach

**The inclusive-bounds template with an explicit best-so-far.**

```python
from typing import List


class SolutionInclusive:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        def hours_needed(speed: int) -> int:
            return sum((pile + speed - 1) // speed for pile in piles)

        low, high = 1, max(piles)
        best = high                    # known-feasible fallback

        while low <= high:
            mid = (low + high) // 2
            if hours_needed(mid) <= h:
                best = mid
                high = mid - 1
            else:
                low = mid + 1

        return best
```

Identical complexity — **O(n log M)** time, **O(1)** space — and identical answers. The
difference is philosophical and worth knowing:

- The `low < high` version returns a value the bracket *converged* on; its correctness rests
  entirely on the invariant, and it is shorter, but a bracket-update slip returns a plausible
  wrong number silently.
- This version only ever returns a speed it explicitly *tested and accepted*, so a bracket slip
  degrades into "we missed a better answer" rather than "we returned an unverified one". Some
  people find that easier to reason about under pressure, and the `best = high` initialisation
  doubles as a place to put the "no answer exists" sentinel if the guarantee is lifted.

Use whichever you can write without thinking, but never blend them. As a footnote, Python 3.10+
also gives you a library one-liner —
`bisect_left(range(1, max(piles) + 1), True, key=lambda k: hours_needed(k) <= h) + 1` — which is
cute, hides the interesting reasoning, and is the wrong thing to hand an interviewer who asked
about binary search.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search on the answer over a monotone feasibility predicate
**Brute Force:** Try every speed `k = 1, 2, 3, …` and return the first that fits within `h`
**Brute Time:** O(n · M) where `M = max(piles)` — up to `10^13` operations
**Bottleneck:** Each O(n) test proves something about *half the range* but is used to eliminate one candidate
**Key Insight:** `hours(k) = Σ ceil(p/k)` is non-increasing in `k` (because `ceil` is monotone), so `feasible(k)` is F…F T…T — a sorted boolean array we never have to build
**Optimal Algorithm:** `low = 1`, `high = max(piles)` (provably feasible since `n <= h`); while `low < high`, probe `mid`; feasible → `high = mid`, else `low = mid + 1`; return `low`
**Optimal Time:** O(n log M) ≈ 30 passes × 10⁴ piles
**Optimal Space:** O(1)
**Invariant:** Everything below `low` is proven infeasible and `high` is proven feasible, so the answer stays inside `[low, high]`, which strictly shrinks each pass
**Main Edge Case:** `h == len(piles)` forces the answer to `max(piles)` — the top of the range must be included
**Main Coding Trap:** `low = 1` not 0 (division by zero); sum the ceilings rather than ceiling the sum; never mix `low < high`/`high = mid` with `low <= high`/`high = mid - 1`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository at `/Users/shekar/Desktop/leetcode` contains only the problem-list CSV files —
no source directories, no Python/Java/C++ files, no notebooks. Searching by title
(`Koko Eating Bananas`), by slug (`koko-eating-bananas`), by problem number (`875`) and by
normalised filename (`koko_eating_bananas`, `875_koko`) found nothing to audit.

If an implementation appears here later, the four things to check it against are: (a) does the
cost function sum per-pile ceilings rather than ceiling the total, (b) is the ceiling computed
with integer arithmetic rather than `math.ceil` on a float division, (c) does the search start
at `low = 1` with `high = max(piles)` (not `h`, not `max(piles) - 1`), and (d) is the loop
template internally consistent — `low < high` with `high = mid` and a `return low`, or
`low <= high` with `high = mid - 1` and an explicit `best`, never a mixture of the two.

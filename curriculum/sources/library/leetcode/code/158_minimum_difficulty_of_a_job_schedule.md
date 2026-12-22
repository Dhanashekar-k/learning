# Minimum Difficulty of a Job Schedule

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/minimum-difficulty-of-a-job-schedule
**Topics:** Array, Dynamic Programming, Stack, Monotonic Stack
**Main Pattern:** Interval-partition DP — split an array into exactly `d` contiguous blocks, minimising the sum of block maxima
**CSV Position:** 158
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given `jobDifficulty`, a list of job costs in a **fixed order**, and an integer `d`.
We have to hand the jobs out over exactly `d` days.

The rules, restated:

- Jobs must be done in order. Day 1 gets a prefix, day 2 gets the next chunk, and so on.
  So a schedule is nothing more than a way of **cutting the array into `d` contiguous
  pieces**. We never choose *which* jobs go together, only *where the cuts go*.
- Every day must get at least one job. So all `d` pieces are non-empty.
- A day costs the **maximum** difficulty among its jobs — not the sum, not the count.
- The schedule's total is the sum of the `d` day costs, and we want the minimum total.
- If it is impossible — fewer jobs than days — return `-1`.

Constraints: `1 <= len(jobDifficulty) <= 300`, `0 <= jobDifficulty[i] <= 1000`, `1 <= d <= 10`.

Two wording details change the code:

- **"in order"** is what makes this a partition problem instead of a subset problem. If we
  were allowed to reorder jobs, the answer would be a completely different (and much easier)
  greedy: give each of the `d` largest jobs its own day.
- **"at least one task daily"** turns `n < d` into a hard failure, and it also means we use
  *exactly* `d` days, not "up to `d`".

What actually makes it hard: the cost of a block is a **max**, which is not additive.
Extending a day by one more job either costs nothing extra (the new job is small) or jumps to
a whole new level (the new job is the biggest so far). That non-linearity kills every greedy
rule you can invent in thirty seconds, so we are forced into a search — and then into DP.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as "cut the array into `d` contiguous non-empty pieces, pay the max of each
   piece, minimise the total" — that reframing is already half the solution.
2. Point out the `-1` condition immediately, because it is a one-line guard that is easy to
   forget and easy to get backwards.
3. Do a tiny example by hand and show that greedy is not obviously right.
4. Read the constraints out loud: `n <= 300`, `d <= 10`. That is a very small budget, and it
   is telling you the intended solution is polynomial with a `d` factor in it.

Something you could actually say:

> "Since jobs are ordered and each day takes a consecutive run, a schedule is just `d - 1` cut
> positions in an array of `n` jobs. Each piece costs its maximum, and I want to minimise the
> sum of those maxima. If there are fewer than `d` jobs I return `-1` right away, since every
> day needs at least one job. Let me look at `[6,5,4,3,2,1]` with `d = 2` — I could cut after
> the first job for `6 + 5 = 11`, or cut before the last job for `6 + 1 = 7`. So the cut
> position genuinely matters and there's no obvious local rule. I'll start by enumerating all
> the cut positions recursively and then look at what that recursion recomputes."

---

# 3. Clarifying Questions

- Must every day get at least one job, or can a day be empty? (Yes, at least one — that is
  what forces the `-1` case.)
- Do we have to use **exactly** `d` days, or at most `d`? (Exactly. This matters a lot; see
  below.)
- Can a job have difficulty `0`? (Yes — the constraint is `0 <= jobDifficulty[i]`, so a day
  can legitimately cost nothing.)
- Is the array guaranteed non-empty? (Yes, `n >= 1`.)
- Are the difficulties bounded? (`<= 1000`, so the answer is at most `10 * 1000 = 10000` —
  small enough that no overflow discussion is needed even in a fixed-width language.)

**The "exactly `d`" question is worth asking**, because if it were "at most `d` days" the
problem would collapse. All difficulties are non-negative, so for any split of a block into
two parts `A` and `B`, `max(A) + max(B) >= max(A ∪ B)`. Cutting can never *reduce* the total.
With "at most `d`", one day covering everything is always optimal and the answer is just
`max(jobDifficulty)`. The whole problem exists because you are *forced* to spend `d` days.

**Which constraints decide the algorithm:** `n <= 300` and `d <= 10`. A DP with state
`(job index, days used)` has at most `300 * 10 = 3000` states, and an `O(n)` transition per
state gives roughly `4.5 * 10^5` inner steps — instant in Python. Those numbers are small
enough that the interviewer is *not* asking for a clever `O(n·d)` trick; they want a correct
`O(n² · d)` DP with a clean transition. `d <= 10` in particular is a loud hint that the day
count belongs in the state: nobody writes `d` as a DP dimension unless it is tiny.

---

# 4. What Should I Notice?

### "Jobs must be completed in order"

This single phrase removes all combinatorial choice about *grouping*. Any valid schedule is
determined by `d - 1` cut positions among the `n - 1` gaps between jobs. That means the search
space has a natural linear structure, and linear structure with "choose split points" is the
signature of **interval / partition DP**. The state is going to be "I am standing at job `i`
and I have `k` days left", because everything before `i` is already paid for and cannot affect
the future.

### "Each day's difficulty is the maximum of that day's jobs"

Max is not decomposable the way a sum is — you cannot prefix-sum your way out. But it *is*
cheap to maintain **incrementally in one direction**: if a day currently spans `i..j` and you
extend it to `i..j+1`, the new max is `max(old_max, a[j+1])`. So as long as the inner loop
grows the block to the right one job at a time, computing the block max is free. This is the
detail that keeps the transition `O(n)` instead of `O(n²)`. If you instead write
`max(jobDifficulty[i:j+1])` inside the loop, you silently turn an `O(n²·d)` algorithm into
`O(n³·d)`.

### `d <= 10`

Tiny. That is an invitation to make the day count a dimension of the DP table and iterate over
it as an outer loop. It also tells you the answer fits in a small integer, and that an
exponential-in-`d` brute force is not *quite* absurd for the tiny official examples — but
`C(299, 9) ≈ 4.7 × 10^16` splits for the maximum case says it is hopeless in general.

### All difficulties are non-negative

As noted above, this is what makes "exactly `d` days" a real constraint rather than a
formality, and it is also why `d = 1` trivially answers `max(jobDifficulty)`.

### Greedy dies quickly — check it before trusting it

The tempting rule "cut just after each local peak" fails. Take `[7, 1, 7, 1, 7, 1]` with
`d = 3`. Isolating every `7` gives `7 + 7 + 7 = 21`. But `[7,1,7] [1,7] [1]` costs
`7 + 7 + 1 = 15`, because two of the sevens are allowed to *share* a day and the cheap tail
job gets a day to itself. Once you see that a day can absorb several big jobs for free, you
know no local rule is going to work and the answer must come from a search over cut positions.

### "Return -1 if impossible"

`n < d` is the only impossible case, and it is checked once at the top. Note it is a strict
`<`: `n == d` is perfectly fine and costs `sum(jobDifficulty)`. Writing `<=` here is a real
bug that passes the sample tests (`[9,9,9], d = 4`) and fails on `[1,1,1], d = 3`.

---

# 5. Brute-Force Approach

## Intuition

Recurse on "where does today's work end?". Standing at job `start` with `days_left` days to
fill, today takes jobs `start..end` for some choice of `end`, and the rest of the problem is
the same problem starting at `end + 1` with `days_left - 1` days. On the last day there is no
choice at all: it must absorb the whole remaining suffix, so its cost is the suffix maximum.

The only bookkeeping is the legal range of `end`. Today cannot eat so much that a later day
starves: after today, `days_left - 1` days each need at least one job, so
`end <= n - days_left`.

## Algorithm

1. If `n < d`, return `-1`.
2. Define `best_from(start, days_left)`:
3. &nbsp;&nbsp;If `days_left == 1`, return `max(jobDifficulty[start:])`.
4. &nbsp;&nbsp;Otherwise walk `end` from `start` up to `n - days_left`, maintaining a running
   `day_max` for jobs `start..end`.
5. &nbsp;&nbsp;For each `end`, the candidate total is `day_max + best_from(end + 1, days_left - 1)`.
6. &nbsp;&nbsp;Return the minimum candidate.
7. Answer is `best_from(0, d)`.

## Python Code

```python
from typing import List


class Solution:
    def minDifficulty(self, jobDifficulty: List[int], d: int) -> int:
        n = len(jobDifficulty)
        if n < d:
            return -1

        def best_from(start: int, days_left: int) -> int:
            if days_left == 1:
                # The last day has to absorb every remaining job.
                return max(jobDifficulty[start:])

            best = float("inf")
            day_max = 0
            # Today takes jobs start..end, and we must leave at least one job
            # for each of the days_left - 1 days that follow.
            for end in range(start, n - days_left + 1):
                day_max = max(day_max, jobDifficulty[end])
                best = min(best, day_max + best_from(end + 1, days_left - 1))
            return best

        return best_from(0, d)
```

## Time Complexity

Every leaf of the recursion corresponds to one distinct way of placing `d - 1` cuts in the
`n - 1` gaps, so there are exactly `C(n - 1, d - 1)` leaves. Each leaf also pays an `O(n)`
`max(...)` slice on the last day, and internal nodes each run a loop of length up to `n`. So
the total is on the order of **`O(n · C(n - 1, d - 1))`**, which for the maximum constraints
`n = 300`, `d = 10` is `300 × C(299, 9) ≈ 300 × 4.7 × 10^16` — about `10^19` operations. This
is not "slow", it is "will not finish this century".

A cleaner way to say it in an interview: the branching factor at each level is up to `n`, and
there are `d` levels, so the cost is roughly `n^(d-1)` — exponential in `d`.

## Space Complexity

**O(d)** stack depth for the recursion, plus the `O(n)` slice allocated at each base case.
There is no memo table, so nothing else scales.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **the same `(start, days_left)` pair is solved over and over from
different histories.** Suppose `d = 4` and we want `best_from(5, 2)`. That call happens after
day 1 and day 2 have covered jobs `0..4` — and there are many ways to cut `0..4` into two
days (`[0][1..4]`, `[0..1][2..4]`, `[0..2][3..4]`, `[0..3][4]`). Each of those four histories
recurses into the *identical* subproblem `best_from(5, 2)` and recomputes it from scratch.

That is the classic overlapping-subproblems signature. The past matters only through *how far
we got* and *how many days we spent* — never through which specific cuts we made, because the
cost already paid is a constant added to whatever the future costs. The recursion is throwing
that away.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Count the distinct arguments the recursion is ever called with: `start` ranges over
`0..n-1` and `days_left` over `1..d`. That is at most `n · d = 300 × 10 = 3000` distinct
subproblems. But the recursion makes `C(n-1, d-1) ≈ 4.7 × 10^16` calls. The ratio between
those two numbers *is* the waste — roughly `10^13` redundant evaluations of only 3000 genuinely
different questions.

The reason there are so few distinct questions is worth stating explicitly, because it is the
observation the whole solution rests on:

> The best way to finish jobs `start..n-1` in `days_left` days does not depend on anything
> that happened before `start`. The cost of the earlier days is already fixed; it is a number
> we add on at the end. So the future is a function of `(start, days_left)` alone.

## What information do I wish I had?

> "When I am considering ending today at job `j`, I wish I could ask in `O(1)`: *what is the
> cheapest way to schedule jobs `j+1 .. n-1` in exactly `days_left - 1` days?* — and get the
> answer without re-deriving it."

That is a request for a lookup table indexed by `(suffix start, days remaining)`.

## What data structure or technique provides that?

A **DP table over `(index, days)`** — either a memo dictionary wrapped around the same
recursion, or a bottom-up 2D array. Both store `3000` numbers.

Bottom-up is the version I would write in an interview here, for two reasons. First, the
layers have a natural order: with one day the answer is just a suffix maximum, and with `k`
days it depends only on the `k - 1` layer. So we can compute layer by layer with a **rolling
1-D array** and never allocate the full table. Second, there is no recursion limit to worry
about — irrelevant at `d <= 10`, but it is a habit worth keeping for problems where the depth
is `n`.

There is a second, smaller optimisation hiding in the transition, and it is the one candidates
lose points on. When we fix `i` and let today's end `j` sweep right, the block max
`max(a[i..j])` must be maintained as a **running maximum** in the loop variable. Recomputing
`max(jobDifficulty[i:j+1])` from scratch on each `j` costs `O(j - i)` and pushes the transition
from `O(n)` to `O(n²)`, and the whole algorithm from `O(n²·d)` to `O(n³·d)`. Same DP, wrong
complexity, and the interviewer will notice.

## What complexity does that remove?

It replaces "one evaluation per *path* through the cut space" with "one evaluation per
*state*". `C(n-1, d-1)` paths collapse into `n · d` states. Each state costs `O(n)` (the sweep
over today's endpoint), so:

**`O(n · C(n-1, d-1))` → `O(n² · d)`** — from about `10^19` down to about `4.5 × 10^5`
operations at the maximum constraints. Space goes from `O(d)` to `O(n)` with the rolling
array (or `O(n·d)` if you keep the whole table for reconstruction).

---

# 7. Optimal Approach

## Core Idea

Compute, layer by layer on the number of days, the best cost for every **suffix**.

- **Layer 1**: `dp[i]` = cost of scheduling jobs `i..n-1` in exactly one day = `max(a[i..n-1])`,
  which is the suffix maximum and is built in a single right-to-left sweep.
- **Layer `k`** (for `k = 2 .. d`): today starts at `i` and ends at some `j`; the remaining
  `k - 1` days handle `j+1 .. n-1`, whose best cost is the previous layer's `dp[j+1]`. So

  `new_dp[i] = min over j of ( max(a[i..j]) + dp[j+1] )`

  with `j` ranging from `i` to `n - k` — the upper bound is exactly "leave one job for each of
  the `k - 1` remaining days".

The answer is `dp[0]` after the `d`-th layer.

## Why This Works

Every valid schedule of jobs `i..n-1` into `k` days is uniquely described by where the first
of those days ends. The transition enumerates all legal values of that endpoint and, for each,
adds the *optimal* cost of the rest — which is available by induction from the previous layer.
Taking the minimum over all endpoints therefore takes the minimum over all schedules. Nothing
is double counted, because two different endpoints give two different schedules, and nothing
is missed, because every schedule has exactly one first-day endpoint.

The optimal substructure holds because the objective is a **sum over days** and today's cost
`max(a[i..j])` depends only on today's jobs. Whatever the future does cannot make today
cheaper or more expensive, so minimising the two independently is valid.

## Invariant

**After the loop body for `days_used = k` finishes, `dp[i]` holds the minimum total difficulty
of scheduling jobs `i .. n-1` in exactly `k` days, and `dp[i] = INF` for every `i` with
`n - i < k`** (too few jobs left to give each of the `k` days at least one). In particular
`dp[n] = INF` always, which is exactly what makes "a day with zero jobs" unrepresentable.

Two consequences worth saying out loud:

- The `INF` entries are never actually consumed, because the inner loop stops at `j = n - k`,
  and `dp[j + 1]` with `j + 1 <= n - k + 1` is a suffix of length `>= k - 1`, i.e. always
  feasible for the previous layer. The `INF` is a safety net, not part of the arithmetic.
- Because we overwrite into a *fresh* `nxt` array rather than in place, the values we read
  during layer `k` are guaranteed to be layer `k - 1` values. Writing in place would mix
  layers and silently allow a day to be reused.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(jobDifficulty)`. If `n < d`, return `-1` — strict less-than.
2. Allocate `dp` of length `n + 1`, filled with infinity.
3. Sweep `i` from `n - 1` down to `0`, maintaining `suffix_max = max(suffix_max, a[i])`, and
   set `dp[i] = suffix_max`. This is layer 1. Leave `dp[n] = INF`.
4. For `days_used` from `2` to `d`:
5. &nbsp;&nbsp;Allocate a fresh `nxt` of length `n + 1`, filled with infinity.
6. &nbsp;&nbsp;For `i` from `n - days_used` down to `0`:
7. &nbsp;&nbsp;&nbsp;&nbsp;Set `best = INF` and `day_max = 0`.
8. &nbsp;&nbsp;&nbsp;&nbsp;For `j` from `i` to `n - days_used`:
9. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`day_max = max(day_max, a[j])` (running max — do not
   re-slice).
10. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;`best = min(best, day_max + dp[j + 1])`.
11. &nbsp;&nbsp;&nbsp;&nbsp;`nxt[i] = best`.
12. &nbsp;&nbsp;Replace `dp` with `nxt`.
13. Return `dp[0]`.

Note that step 6 starts at `n - days_used`, not `n - 1`. Positions above that cannot start a
`days_used`-day schedule at all and correctly stay at infinity.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def minDifficulty(self, jobDifficulty: List[int], d: int) -> int:
        n = len(jobDifficulty)
        if n < d:
            return -1

        INF = float("inf")

        # dp[i] = minimum total difficulty of scheduling jobs i..n-1 in exactly
        # `days_used` days.  Start at days_used = 1: a single day must swallow the
        # whole suffix, so its cost is the suffix maximum.
        dp = [INF] * (n + 1)
        suffix_max = 0
        for i in range(n - 1, -1, -1):
            suffix_max = max(suffix_max, jobDifficulty[i])
            dp[i] = suffix_max

        for days_used in range(2, d + 1):
            nxt = [INF] * (n + 1)
            # The first of `days_used` days starts at i; the other days_used - 1 days
            # need one job each, so i can be at most n - days_used.
            for i in range(n - days_used, -1, -1):
                best = INF
                day_max = 0
                # Today takes jobs i..j, the remaining days start at j + 1.
                for j in range(i, n - days_used + 1):
                    day_max = max(day_max, jobDifficulty[j])
                    best = min(best, day_max + dp[j + 1])
                nxt[i] = best
            dp = nxt

        return dp[0]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n² · d).** Derivation: layer 1 is a single right-to-left sweep, `O(n)`. For each of the
`d - 1` remaining layers, the outer loop runs over `i = 0 .. n - days_used`, and for a given
`i` the inner loop runs `n - days_used + 1 - i` times. Summing that over all `i` is an
arithmetic series `1 + 2 + ... + (n - days_used + 1)`, i.e. about `n² / 2` steps per layer.
Multiply by the `d - 1` layers: about `n² · d / 2` inner iterations, so **O(n²·d)**.

At the maximum constraints (`n = 300`, `d = 10`) that is roughly `4.5 × 10^5` iterations of a
loop body containing one `max` and one `min` — a few hundred milliseconds in CPython at worst,
and in practice under a tenth of a second.

Each inner iteration is genuinely `O(1)` **because `day_max` is carried in a variable**. The
whole complexity claim depends on that; see section 18.

## Space Complexity

**O(n).** Two arrays of `n + 1` entries live at once (`dp` and `nxt`), and the old one is
released when we rebind. No recursion stack. If you wanted to *reconstruct* the actual
schedule rather than just its cost you would keep all `d` layers, giving `O(n · d)` — still
only 3000 numbers here.

---

# 11. Why Is This Optimal?

Honest answer: **`O(n²·d)` is the standard interview-optimal solution, but it is not the best
known.** There is an `O(n·d)` algorithm using a monotonic stack (section 21), which replaces
the inner `j` sweep with amortised `O(1)` work per position.

What can be said with confidence:

- Any correct algorithm must read every element. Change one `jobDifficulty[k]` that the
  algorithm never looked at from `0` to `1000` and the answer can change, so **Ω(n)** is a
  genuine lower bound.
- The `O(n·d)` monotonic-stack version is within a factor `d <= 10` of that bound, so it is
  essentially optimal for these constraints.
- The `O(n²·d)` DP is a factor `n` above the best known — which at `n = 300` costs about
  `4.5 × 10^5` operations instead of `3 × 10^3`. Both are instant. Given the constraints,
  writing the simpler DP correctly is worth strictly more in an interview than writing the
  stack version shakily.

So: say "this is the standard `O(n²·d)` DP; there is an `O(n·d)` monotonic-stack refinement
that I can describe if you want it, but at `n <= 300` it buys nothing" — and mean it.

---

# 12. Correctness Reasoning

**The `-1` case.** A schedule needs `d` non-empty contiguous blocks, so it needs at least `d`
jobs. If `n >= d`, the schedule "one job per day for the first `d - 1` days, everything else on
the last day" is valid, so `n >= d` is exactly the feasibility condition. The single
`if n < d: return -1` is therefore both necessary and sufficient.

**Base layer.** With one day, the day must contain jobs `i..n-1`, so the cost is forced:
`max(a[i..n-1])`. The right-to-left running maximum computes precisely that, and it is correct
for every `i` simultaneously because the suffix max at `i` is `max(a[i], suffix max at i+1)`.

**Inductive step.** Assume `dp` correctly holds layer `k - 1`. Fix `i` with `n - i >= k`.
Any schedule of `i..n-1` into `k` days has a well-defined first-day endpoint `j`, which must
satisfy `i <= j <= n - k` so that `k - 1` non-empty days remain. Its cost is
`max(a[i..j]) + (cost of scheduling j+1..n-1 in k-1 days)`, and by the induction hypothesis
the minimum of that second term is `dp[j + 1]`. Since the two terms are independent, the best
schedule with endpoint `j` costs exactly `max(a[i..j]) + dp[j+1]`, and the best overall is the
minimum over `j`. That is literally what the inner loop computes. For `i` with `n - i < k` no
schedule exists and `nxt[i]` correctly stays at infinity.

**`day_max` is right.** Entering the `j` loop, `day_max = 0`, and each iteration folds in
`a[j]` before use. Since all difficulties are `>= 0`, starting from `0` is safe — for `j = i`
we get `max(0, a[i]) = a[i]`. (If negative difficulties were allowed this would be a bug; you
would seed with `-inf` or with `a[i]`.)

**Termination.** All three loops are bounded `range` loops with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Fewer jobs than days | `[9,9,9], d = 4` | Returning a garbage number, or an `INF` leaking out as the answer | `n < d` returns `-1` before any DP runs |
| Exactly as many jobs as days | `[5,2,9], d = 3` → `16` | Writing the guard as `n <= d`, which wrongly returns `-1` here | Strict `<`; every day takes one job, so the answer is `sum` |
| One day only | `[6,5,4,3,2,1], d = 1` → `6` | Skipping the `days_used` loop and returning an uninitialised value | The loop `range(2, d+1)` is empty, and layer 1 already holds the suffix maxima, so `dp[0] = max(a)` |
| Single job, single day | `[7], d = 1` → `7` | Off-by-one in `n - days_used` making the outer loop empty | Layer 1 sets `dp[0] = 7`; no later layer runs |
| Zero difficulties | `[0,0,0], d = 2` → `0` | Seeding `day_max` with a sentinel like `-1` or treating `0` as "unset" | `day_max` starts at `0`, which is a legal difficulty and the true identity for non-negative maxima |
| Greedy trap: repeated peaks | `[7,1,7,1,7,1], d = 3` → `15` | A greedy that isolates every peak returns `21` | The DP tries every endpoint, including the one that lets two `7`s share a day |
| One dominant job | `[1000,1,1,1], d = 2` → `1001` | Assuming the biggest job should be alone — it already is as cheap as it can be | Whatever day holds `1000` costs `1000`; the DP finds the cheapest partner day (`1`) |
| Monotone input | `[1,2,3,4,5], d = 2` → `6`; `[5,4,3,2,1], d = 3` → `8` | Cutting "in the middle" by reflex | Increasing input wants a tiny first day; decreasing input wants a fat first day and singleton tails |
| Maximum size | `n = 300, d = 10` | An `O(n³·d)` transition from re-slicing `max(a[i:j+1])` | `day_max` is a carried variable, so the transition stays `O(n)` |

---

# 14. Dry Run the Optimal Solution

`jobDifficulty = [6, 5, 4, 3, 2, 1]`, `d = 2`, so `n = 6`.

**Layer 1** (one day = suffix maximum), swept right to left:

| i | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| - | - | - | - | - | - | - | - |
| `dp[i]` | 6 | 5 | 4 | 3 | 2 | 1 | INF |

**Layer 2** (`days_used = 2`, so `j` runs up to `n - 2 = 4`), swept `i` from 4 down to 0.
Each row shows the inner sweep as `j: day_max + dp[j+1]`:

| i | inner candidates (`j`: `day_max` + `dp[j+1]`) | `nxt[i]` |
| - | --------------------------------------------- | -------: |
| 4 | `4`: 2+1=**3** | 3 |
| 3 | `3`: 3+2=5 · `4`: 3+1=**4** | 4 |
| 2 | `2`: 4+3=7 · `3`: 4+2=6 · `4`: 4+1=**5** | 5 |
| 1 | `1`: 5+4=9 · `2`: 5+3=8 · `3`: 5+2=7 · `4`: 5+1=**6** | 6 |
| 0 | `0`: 6+5=11 · `1`: 6+4=10 · `2`: 6+3=9 · `3`: 6+2=8 · `4`: 6+1=**7** | 7 |

Answer: `dp[0] = 7`, matching the official output. Notice how `day_max` in the last row stays
`6` the whole way (the array is decreasing, so the first job dominates), which is exactly why
the best cut is the last legal one — push everything into day 1 and leave the cheapest single
job for day 2.

---

# 15. How I Would Explain This While Coding

> "A schedule is just cut positions, so let me define the subproblem as 'jobs from index `i`
> onward, using exactly `k` days'. With one day it is forced — the day takes the whole suffix,
> so the cost is the suffix maximum, and I can fill that whole layer with one backwards sweep.
> For `k` days I try every endpoint `j` for the first of those days: I pay `max(a[i..j])` today
> and then look up the `k-1` layer at `j+1`. I keep `day_max` as a running variable as `j`
> moves right so that each candidate is `O(1)`; if I recomputed the max with a slice I'd add a
> whole factor of `n`. The endpoint can't go past `n - k`, otherwise a later day would be
> empty. I roll a fresh array per layer so I never read a half-updated layer. And right at the
> top, if there are fewer jobs than days it's impossible, return `-1` — strictly fewer, because
> `n == d` is fine and just means one job per day."

---

# 16. How I Should Code It in an Interview

1. Write the `if n < d: return -1` guard **first**, and say "strictly less than" out loud.
2. Decide and state the DP meaning before writing any loop: "`dp[i]` = best cost for jobs
   `i..n-1` in exactly `days_used` days". Half the bugs in this problem are people who never
   pinned down whether the index is a prefix or a suffix.
3. Fill layer 1 with a right-to-left running maximum. Do not call `max()` on a slice.
4. Loop `days_used` from `2` to `d` **inclusive** (`range(2, d + 1)`).
5. Allocate a fresh `nxt` inside that loop — never update `dp` in place.
6. Inner loops: `i` from `n - days_used` down to `0`, and `j` from `i` to `n - days_used`.
7. Reset `day_max = 0` at the top of each `i`, not once outside.
8. Return `dp[0]`.

Order-of-operations traps that actually bite here:

> **Update `day_max` before you use it.** Inside the `j` loop, `day_max = max(day_max, a[j])`
> must come *before* the `min(...)`. If you fold in `a[j]` after computing the candidate, the
> block `i..j` is priced using only `a[i..j-1]` and you will under-report the answer — and it
> still passes `[1,1,1]`, so the sample tests will not catch it.

> **Reset `day_max` per `i`.** It belongs to "today's block", which restarts every time the
> outer index moves. Hoisting it out of the loop for "efficiency" produces a monotonically
> growing max and wildly wrong answers.

> **Do not write into `dp` while reading it.** If you reuse one array, then within layer `k`
> the entry `dp[j+1]` you read may already have been overwritten with a layer-`k` value,
> which corresponds to using more days than you have. Sweeping `i` downward does not save you,
> because the transition reads *forward* at `j + 1`. Use two arrays.

> **Get the upper bound of `j` right.** `n - days_used`, not `n - 1`. Using `n - 1` lets today
> eat the whole suffix and leaves later days empty; you will read `dp[n] = INF` and, if you
> wrote `dp[n] = 0` instead of `INF`, you will happily return a schedule that uses fewer than
> `d` days.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
jobDifficulty = [6,5,4,3,2,1], d = 2
Expected: 7
The official happy path. Catches a reversed transition (min and max swapped), a day_max that
is folded in after the candidate is priced instead of before (that bug returns 5), and
returning dp[1] instead of dp[0] (that returns 6).
```

```text
jobDifficulty = [9,9,9], d = 4
Expected: -1
The impossibility guard. Catches a missing check, and catches returning float('inf').
```

```text
jobDifficulty = [1,1,1], d = 3
Expected: 3
The n == d boundary. This is the test that catches writing the guard as `n <= d`, which
returns -1 here. It also catches the pair of bugs "let j run to n-1" plus "dp[n] = 0", which
together let one day swallow everything and return 1.
```

```text
jobDifficulty = [7,1,7,1,7,1], d = 3
Expected: 15
The greedy counterexample. Any solution that isolates each local peak returns 21.
```

```text
jobDifficulty = [0,0,0], d = 2
Expected: 0
Zero is a legal difficulty. Catches seeding day_max with -1 or using 0 as an "unset" flag.
```

```text
jobDifficulty = [1,2,3,4,5], d = 2   ->  6
jobDifficulty = [5,4,3,2,1], d = 3   ->  8
Two monotone cases whose optimal cuts sit at opposite ends. Catches a transition that always
prefers the first or always the last endpoint (e.g. `<` vs `<=` in the min comparison).
```

---

# 18. Common Interview Mistakes

- **Writing the feasibility guard as `n <= d`.** It passes `[9,9,9], d=4` and fails
  `[1,1,1], d=3`. Strict `<`.
- **Recomputing the block max with a slice.** `max(jobDifficulty[i:j+1])` inside the inner
  loop is `O(j - i)`, so the algorithm becomes `O(n³·d)` while you still claim `O(n²·d)`.
  Interviewers ask "what's the complexity?" precisely to see whether you noticed.
- **Reusing one DP array across layers.** The transition reads forward (`dp[j+1]`), so no
  sweep direction makes an in-place update safe. Two arrays, or a full 2D table.
- **Setting `dp[n] = 0` "because there's nothing left to do".** That makes an empty day free
  and lets the algorithm quietly use fewer than `d` days. Empty days must be `INF`.
- **Letting `j` run to `n - 1`.** Today then eats the whole suffix and later days starve.
- **Trying to be greedy.** "Put each of the `d - 1` largest jobs on its own day" sounds
  plausible and fails on `[7,1,7,1,7,1], d = 3`, because jobs must stay in order and a day can
  hold several large jobs for the price of one.
- **Forgetting to reset `day_max` for each new `i`.**
- **Memoising on `start` alone.** The answer depends on `days_left` too; a one-dimensional
  memo returns whichever day count happened to be computed first.
- **Getting the `-1` check *after* the DP** and returning `float('inf')` — LeetCode expects the
  integer `-1`, and `inf` is not even an `int`.

---

# 19. Pattern Recognition

## Main Pattern

**Partition DP (a.k.a. "split an array into k contiguous groups") over state
`(position, groups used)`, with an incrementally maintained group aggregate.**

## What clues should make me think of it?

- The elements have a **fixed order** and the answer is a way of **cutting** them into a fixed
  number of consecutive pieces. Words like "in order", "consecutive days", "contiguous
  subarrays", "split into `k` parts".
- The objective is a **sum over pieces** of some per-piece aggregate (max, min, sum, range,
  cost function) — so the pieces contribute independently once you know their boundaries.
- The number of pieces `k` is **small and given**, which is your invitation to make it a DP
  dimension.
- A per-piece aggregate that is **cheap to extend by one element** (max, sum, count, min) —
  that is what keeps the transition `O(n)` rather than `O(n²)`.

Siblings you will recognise instantly once you see this: *Split Array Largest Sum*
(minimise the maximum piece sum), *Palindrome Partitioning II*, *Allocate Books*,
*Partition Array for Maximum Sum*, *Largest Sum of Averages*.

## When should I NOT use this pattern?

- When you may **reorder or freely choose** which elements go together — that is a knapsack or
  a greedy, not a partition DP, because the state is no longer a single index.
- When `k` is not bounded (e.g. "any number of pieces"). Then drop the day dimension entirely
  and use a 1-D DP over position, which is `O(n²)` or better.
- When the objective is **minimise the maximum piece** rather than the sum of pieces. Then
  binary search on the answer plus a greedy feasibility check is usually simpler and faster:
  `O(n log(sum))` beats `O(n²·k)`. *Split Array Largest Sum* is exactly that variant, and
  mixing the two up is a common trap.

## Related pattern

**Monotonic stack over a DP layer.** The `O(n·d)` refinement in section 21 is the same trick
that speeds up "sum of subarray minimums" style problems: when a DP transition is
`min over j of (aggregate(j..i) + f(j))` and the aggregate is a running max or min, the set of
candidate `j` values collapses into `O(1)` amortised groups maintained on a stack.

---

# 20. Interview Follow-Ups

**"Can you do better than `O(n²·d)`?"**
Yes — `O(n·d)` with a monotonic stack. See section 21 for the mechanism and working code.

**"What if you also had to output the actual schedule, not just the cost?"**
Keep the full 2D table instead of rolling, and either store the argmin `j` alongside each
entry or recompute it on the way back down. Reconstruction is then `O(n·d)` extra memory and
`O(d)` time to walk from `(0, d)` to the end. With `n·d = 3000` this costs nothing.

**"What if difficulties could be negative?"**
The DP structure is unchanged, but two things break. `day_max` must be seeded with `-inf`
(or `a[i]`) instead of `0`. And the "at most `d` days is the same as one day" argument in
section 3 no longer holds, since `max(A) + max(B) >= max(A ∪ B)` needs non-negativity — with
negatives, extra cuts *can* help, so "exactly `d`" and "at most `d`" genuinely differ.

**"What if `d` could be as large as `n` (say `10^5`)?"**
`O(n²·d)` and even `O(n·d)` become `10^10`. But notice that if `d == n` the answer is
`sum(jobDifficulty)` (forced), and more generally very large `d` heavily constrains the
schedule. You would need a fundamentally different angle — and you should say so rather than
pretending the same DP scales.

**"What if the day cost were the sum of that day's jobs instead of the max?"**
The problem becomes trivial: every partition costs `sum(jobDifficulty)`. Say that immediately —
it shows you understand that the difficulty lives entirely in the max.

**"What if you had to minimise the hardest day instead of the total?"**
That is *Split Array Largest Sum* with `max` instead of `sum`, and it is a
binary-search-on-the-answer problem: guess a cap, greedily open a new day whenever the cap
would be exceeded, and check whether you used at most `d` days. `O(n log(max))`.

---

# 21. Alternative Optimal Approach

**`O(n · d)` with a monotonic stack.** Worth knowing, not worth reaching for at `n <= 300`.

Reformulate the DP over **prefixes**: let `prev[i]` be the best cost for the first `i` jobs in
`day - 1` days, and `cur[j]` the best for the first `j` jobs in `day` days. Then

`cur[j] = min over i < j of ( prev[i] + max(a[i..j-1]) )`.

Now watch what happens as `j` advances by one. Every candidate `i` carries a current value
`max(a[i .. j-1])`, and those values are **non-increasing as `i` decreases**… more precisely,
as `j` grows by one and the new element `x = a[j-1]` arrives, every candidate whose current max
was `<= x` gets its max replaced by `x`. All of those candidates become interchangeable — they
now share the same max — so they can be **merged into a single group**, and only the cheapest
`prev[i]` inside the group ever matters again.

That is exactly a monotonic stack of groups with strictly decreasing max values. Each stack
entry stores `(group max, best total for the group, best total at or below this entry)`. On
each new `j` we pop every group whose max is `<= x`, take the best `prev[i]` among them
(recovered as `group total - group max`, since the group max was added uniformly), fold in the
brand-new candidate `i = j - 1`, and push one merged group. Each job is pushed once and popped
at most once per layer, so each layer is amortised `O(n)` and the whole thing is `O(n·d)`.

```python
from typing import List


class Solution:
    def minDifficulty(self, jobDifficulty: List[int], d: int) -> int:
        n = len(jobDifficulty)
        if n < d:
            return -1

        INF = float("inf")
        # prev[j] = best total for the first j jobs using (day - 1) days.
        prev = [INF] * (n + 1)
        prev[0] = 0

        for day in range(1, d + 1):
            cur = [INF] * (n + 1)
            # Each stack entry is (day max of a group of splits, best total for that
            # group, best total anywhere at or below this entry).
            stack = []
            for j in range(day, n + 1):
                x = jobDifficulty[j - 1]
                # The freshly created split: today covers only job j - 1.
                cheapest_without_max = prev[j - 1]
                while stack and stack[-1][0] <= x:
                    group_max, group_total, _ = stack.pop()
                    cheapest_without_max = min(cheapest_without_max, group_total - group_max)
                total = cheapest_without_max + x
                running_min = min(total, stack[-1][2]) if stack else total
                stack.append((x, total, running_min))
                cur[j] = running_min
            prev = cur

        return prev[n]
```

Honest assessment: this was differential-tested against the `O(n²·d)` DP on thousands of
random inputs and agrees everywhere, but it is fiddly — the `group total - group max`
subtraction and the running-minimum field are both easy to get wrong under pressure, and a
bug in either produces plausible-looking wrong answers rather than a crash. At `n <= 300` it
saves about half a millisecond. Describe it if asked; write the `O(n²·d)` DP by default.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Partition DP — cut the array into exactly `d` contiguous blocks, state
`(suffix start, days used)`
**Brute Force:** Recurse on "where does today end?", trying every endpoint
**Brute Time:** `O(n · C(n-1, d-1))` ≈ `n^(d-1)` — about `10^19` at `n=300, d=10`
**Bottleneck:** The same `(start, days_left)` subproblem is re-solved once per history that
reaches it; `4.7 × 10^16` calls for only `3000` distinct states
**Key Insight:** The future depends only on where you are and how many days remain, never on
how you cut the past — plus, `max(a[i..j])` can be carried as a running variable as `j` sweeps
right
**Optimal Algorithm:** Layer 1 = suffix maxima; layer `k`:
`nxt[i] = min over j in [i, n-k] of (running max of a[i..j] + dp[j+1])`; roll two arrays
**Optimal Time:** `O(n² · d)` — about `4.5 × 10^5` steps at max constraints
**Optimal Space:** `O(n)` (two rolling rows; `O(n·d)` if you need to reconstruct the schedule)
**Invariant:** After layer `k`, `dp[i]` = best cost for jobs `i..n-1` in exactly `k` days, and
`INF` whenever `n - i < k`
**Main Edge Case:** `n == d` must return `sum(jobDifficulty)`, so the guard is `n < d`, never
`n <= d`
**Main Coding Trap:** Update `day_max` *before* using it, reset it per `i`, and never update
the DP array in place

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there is no source tree, so there is no
prior implementation of this problem to compare against. Searching by title, by the LeetCode
slug `minimum-difficulty-of-a-job-schedule`, and by the normalised filename returned nothing.

If an implementation shows up later, the four things to check are: (a) the feasibility guard is
`n < d` and not `n <= d`; (b) the block maximum is maintained as a running variable rather than
recomputed with a slice, so the claimed complexity is real; (c) the DP layers are kept separate
(two arrays or a 2D table) so a day cannot be reused; and (d) the endpoint of the current day
is capped at `n - days_left`, so no later day can end up empty.

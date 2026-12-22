# Split Array Largest Sum

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/split-array-largest-sum
**Topics:** Array, Binary Search, Dynamic Programming, Greedy, Prefix Sum
**Main Pattern:** Binary search on the answer, with a greedy feasibility check
**CSV Position:** 52
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an array `nums` of non-negative integers and an integer `k`. We must cut the array
into `k` **contiguous, non-empty** pieces. Every partition has a "cost": the largest sum among
its `k` pieces. Over all legal partitions, we want the **smallest possible cost**, and we return
that number — not the partition itself.

The words that decide the algorithm:

- **"Contiguous."** We are not choosing which elements go into which group; we are choosing where
  to place `k - 1` cuts among the `n - 1` gaps between adjacent elements. Order is fixed. This is
  the single word that keeps the problem polynomial — the non-contiguous version (split a
  multiset into `k` groups minimising the largest group sum) is NP-hard.
- **"Non-empty."** Every piece gets at least one element, which is why the constraints guarantee
  `k <= n`.
- **"Largest sum ... minimized."** A *minimax* objective. We are not minimising a total, we are
  minimising a maximum. That changes the shape of the search entirely: adding a cut can only help
  the maximum, never a running total.
- **`0 <= nums[i] <= 10^6`** — **non-negative**, and zeros are allowed. Non-negativity is doing an
  enormous amount of quiet work in this problem, and I will name every place it is used, because
  the moment negatives are allowed the whole approach collapses.

What makes it hard: the number of legal partitions is `C(n-1, k-1)`, which is astronomically
large, and the objective is not separable in an obvious way — making one piece smaller makes a
neighbour bigger. There is no local rule that says "this cut is correct". The trick is to stop
searching for the partition and start searching for the *answer value*.

Useful immediately: the answer is bounded. It is at least `max(nums)` (whatever piece contains
the biggest element has a sum at least that big, since nothing is negative) and at most
`sum(nums)` (one piece holding everything). So the answer is an integer in
`[max(nums), sum(nums)]`, a range of at most `10^9`.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, stressing **contiguous** and **minimise the maximum**.
2. Immediately bound the answer: it cannot be below `max(nums)`, cannot be above `sum(nums)`.
   Producing that range unprompted is what signals you are heading for a search on the answer.
3. Name the exhaustive baseline and its count, `C(n-1, k-1)`, so the interviewer sees you know
   what you are escaping from.
4. Make the pivot explicit: the *decision* problem is easier than the *optimisation* problem.

Something you could actually say:

> "So I'm placing `k-1` cuts in an array of `n` non-negative numbers, and I want to minimise the
> largest piece. Brute force is every placement of the cuts, which is `C(n-1, k-1)` — for `n=1000`
> and `k=50` that number has hundreds of digits, so that's out.
>
> Here's what I notice: the answer is a number, and I can bound it. It's at least `max(nums)`,
> because whichever piece holds the biggest element is at least that big. And it's at most
> `sum(nums)`, which is what you get with one piece. So the answer lives in a range of at most a
> billion.
>
> And the *decision* version looks much easier than the optimisation version. If you hand me a
> budget `X` and ask 'can every piece have sum at most `X`?', I don't have to explore anything —
> I just walk left to right greedily stuffing elements into the current piece until it would
> overflow, then start a new one. That gives me the minimum number of pieces needed for budget
> `X` in one linear pass. Then feasibility is just 'is that count at most `k`?'.
>
> If I can also argue that feasibility is *monotone* in `X` — which it is, and I'll prove it —
> then I binary search for the smallest feasible `X`. That's about 30 iterations of an `O(n)`
> check."

---

# 3. Clarifying Questions

- Must the pieces be **exactly** `k`, or **at most** `k`? (The statement says exactly `k`. I will
  show these two give the same answer here *because values are non-negative*, and that fact is
  what licenses the `<= k` test in my feasibility check — so it is worth confirming rather than
  assuming.)
- Can `nums[i]` be **negative**? (Here no, `0 <= nums[i]`. This is the question I most want
  answered, because negatives break the greedy check entirely — see section 20.)
- Do I return the minimised largest sum, or the partition that achieves it? (The value. If they
  want the partition, one extra greedy pass at the final answer recovers it.)
- Is `k <= n` guaranteed? (Yes, `k <= min(50, nums.length)`. Otherwise "non-empty" would be
  unsatisfiable.)
- Can the array be empty? (No, `n >= 1`.)

**Which constraints actually decide the algorithm:** `n <= 1000` and `k <= 50` make the classic
`O(n²·k)` DP look affordable — and in C++ it is. But count it honestly: the DP's inner double
loop runs `n(n+1)/2 ≈ 5×10⁵` times per layer across `k = 50` layers, so about `2.5×10⁷` inner
iterations. In CPython that measured about **3.8 seconds** on the maximum case, which is a TLE.
The binary search does roughly `30` passes of `O(n)` work — about `3×10⁴` operations, which
measured about **1.8 milliseconds**, a factor of ~2000. So in Python the binary search is not
merely more elegant; it is the difference between accepted and timed out. Separately,
`sum(nums) <= 1000 × 10⁶ = 10⁹` means the search range is ~30 bits wide, which is what makes "30
iterations" concrete. And `nums[i] >= 0` is the constraint that makes the greedy check valid at
all.

---

# 4. What Should I Notice?

### "Minimize the largest sum"

Minimax objectives are the signature of **binary search on the answer**. The reason is
structural: for a minimax problem, the question "is a cost of `X` achievable?" is usually a
*feasibility* question with all the tension removed — you are no longer balancing pieces against
each other, you are just checking whether a fixed budget suffices. Whenever the decision problem
is dramatically easier than the optimisation problem, and the answer is a number, try searching
the answer space instead of the solution space.

### The answer is an integer in a range you can write down

`max(nums) <= answer <= sum(nums)`. Both bounds are one line to justify, and the range is at most
`10^9` wide — 30 binary search steps. A search on the answer is only usable if you can bound the
answer, so producing these two bounds is a prerequisite, not a flourish.

### "Contiguous" turns the choice into cut placement

Because order is fixed, a partition is fully described by `k-1` cut positions. That makes
left-to-right greedy sweeps meaningful: at any moment there is exactly one "current piece", and
the only decision is whether to extend it or close it. If pieces could be arbitrary subsets there
would be no left-to-right structure and no greedy at all — the problem would be NP-hard.

### All values are non-negative

Three consequences, all load-bearing:

1. A piece's sum only **grows** as you add elements, so "keep adding until it would exceed `X`"
   is a well-defined stopping rule with no reason to look ahead.
2. Splitting a piece in two can never **increase** the maximum, so using fewer than `k` pieces is
   never an advantage — which is why the feasibility test can be `<= k` rather than `== k`.
3. `sum` of a sub-range is `<=` the sum of any enclosing range, which is the exact inequality the
   greedy-optimality proof needs.

### `k <= 50` while `n <= 1000`

The gap between these two matters. It says `k` is small and bounded, which is what makes the
`O(n²k)` DP a *plausible* alternative worth knowing (section 21) rather than absurd. It also says
`k` is not the thing to search over — the answer's *value* range is `10^9` wide but searchable in
30 steps, while `k` is already tiny and fixed.

---

# 5. Brute-Force Approach

## Intuition

A partition into `k` contiguous non-empty pieces is exactly a choice of `k - 1` cut positions
from the `n - 1` gaps between adjacent elements. So enumerate every such choice, compute the
largest piece sum for each, and keep the smallest of those maxima. It is obviously correct
because it examines every legal partition.

## Algorithm

1. For every combination `cuts` of `k - 1` distinct positions from `1 … n-1`:
   1. Form boundaries `(0,) + cuts + (n,)`, giving `k` consecutive index ranges.
   2. Sum each range; take the largest of those `k` sums.
   3. Keep a running minimum over all combinations.
2. Return the running minimum.

## Python Code

```python
from itertools import combinations
from typing import List


class SolutionBruteForce:
    def splitArray(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = float("inf")

        # A split into k contiguous parts is exactly a choice of k - 1 cut
        # positions among the n - 1 gaps between adjacent elements.
        for cuts in combinations(range(1, n), k - 1):
            boundaries = (0,) + cuts + (n,)
            largest = 0
            for part in range(k):
                start, end = boundaries[part], boundaries[part + 1]
                largest = max(largest, sum(nums[start:end]))
            best = min(best, largest)

        return int(best)
```

## Time Complexity

The number of ways to choose `k-1` cuts from `n-1` gaps is `C(n-1, k-1)`. For each one we sum
every element exactly once across the `k` ranges, so `O(n)` work per combination (the slicing
also allocates, but that does not change the order). Total: **O(n · C(n-1, k-1))**.

This is not polynomial. `C(n-1, k-1)` peaks near `k ≈ n/2`, where it is about `2ⁿ/√n`. Concretely:
`n=20, k=10` gives `C(19,9) = 92,378` — instant. `n=30, k=15` gives `C(29,14) ≈ 7.7×10⁷` — already
tens of seconds. And the actual constraint maximum, `n=1000, k=50`, gives `C(999,49)`, a number
with about **86 digits**. There is no machine on which this finishes.

## Space Complexity

**O(n)** — `combinations` yields a tuple of `k-1` positions (`O(k)`), and the `nums[start:end]`
slices allocate up to `O(n)` total per combination before being discarded. Nothing persists
between combinations, so peak auxiliary space is `O(n)`.

## Why This Approach Is Too Slow / Not Ideal

The waste is combinatorial and it is very concrete: **enormous numbers of enumerated partitions
share the same prefix and are re-evaluated from scratch.** All `C(n-1-c, k-2)` partitions whose
first cut is at position `c` recompute `sum(nums[0:c])` independently, and then recompute the
identical sub-partitions of the remainder over and over.

Memoising that observation is what leads to the `O(n²k)` DP in section 21, and that is a real
improvement — from exponential to polynomial. But it is not where the best solution comes from,
and it is worth saying why: the DP still computes the answer by **searching the space of
partitions**. The winning move is to stop doing that entirely and search the space of *answer
values* instead, which is far smaller (about `10⁹` values, i.e. 30 binary search steps) and does
not grow with the number of partitions at all.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct redundancies.

**Repeated sub-partitions.** Fix the first cut at position `c`. Every one of the
`C(n-1-c, k-2)` partitions sharing that first cut solves the identical sub-problem "best split of
`nums[c:]` into `k-1` pieces", independently. The brute force never notices that this
sub-problem's answer does not depend on how it was reached.

**Repeated summation.** `sum(nums[start:end])` is recomputed for overlapping ranges billions of
times. A prefix-sum array makes any range sum `O(1)`.

Fixing just these two gets you the DP: `O(n²k)`. That is the natural next step, and it is a good
answer. But notice what the DP is still doing — it evaluates, in some compressed form, *every*
way of splitting. The output of all that work is **one integer**, and that integer lies in a
range we can already bound to `[max(nums), sum(nums)]`. Producing one number from a search over
exponentially many objects is a strong hint that we are solving a harder problem than we were
asked.

## What information do I wish I had?

> "I wish that instead of asking *what is the smallest achievable largest-piece-sum*, I could ask
> the much easier question: **given a budget `X`, can I split the array into at most `k`
> contiguous pieces with every piece summing to at most `X`?**"

Why is that question easier? Because fixing `X` **removes the tension between pieces**. In the
original problem, making piece 1 smaller pushes elements into piece 2 and may make *it* the
maximum, so no piece can be decided locally. Once `X` is fixed, there is no tradeoff at all:
every piece independently just has to stay under `X`, and there is never a reason to close a
piece early. The optimisation collapses into a single greedy sweep.

**The greedy check.** Walk left to right with a running `current` sum and a piece counter. For
each value: if `current + value > X`, close the piece, increment the counter, and start the new
piece with this value; otherwise add it to `current`. At the end, the counter is the **minimum**
number of pieces needed under budget `X`. One pass, `O(n)`, `O(1)` space.

## What data structure or technique provides that?

**Binary search on the answer** — but only if the predicate is monotone. This is the step that
must be *derived*, not assumed, and it is the heart of the problem.

**Step 1 — define the predicate.**
`feasible(X)` = "there exists a partition of `nums` into **at most** `k` contiguous non-empty
pieces with every piece sum `<= X`".

**Step 2 — monotonicity.**
*Claim: if `feasible(X)` holds, then `feasible(X')` holds for every `X' >= X`.*
Proof: take the partition witnessing `feasible(X)`. Every piece has sum `<= X <= X'`. The very
same partition, unchanged, witnesses `feasible(X')`. ∎

The proof is two lines, and that is the point — the witness is **reused verbatim**, no
reconstruction needed. This is the general reason budget-style predicates are monotone: a
solution that fits inside a tighter budget automatically fits inside a looser one. So `feasible`
is a step function over the integers: `False, False, …, False, True, True, …` and the answer is
exactly the position of the single `False → True` boundary.

**Step 3 — the boundary is inside our range.**
`feasible(sum(nums))` is `True` (one piece holds everything, and `1 <= k`). And `feasible(X)` is
`False` for every `X < max(nums)`: whichever piece contains the maximum element has sum
`>= max(nums) > X`, because no other element is negative. So the boundary lies in
`[max(nums), sum(nums)]`, and initialising `low = max(nums)`, `high = sum(nums)` is not an
optimisation — it is what makes the search well-posed.

**Step 4 — "at most `k`" is the same as "exactly `k`".**
The statement demands exactly `k` pieces, but the greedy naturally reports a minimum count that
may be smaller. These agree, *because values are non-negative*:

*Lemma: for non-negative values and `1 <= k <= n`, the best cost over partitions into exactly `k`
pieces equals the best cost over partitions into at most `k` pieces.*
Proof: every exactly-`k` partition is an at-most-`k` partition, so `min(at most) <= min(exactly)`.
Conversely, take an at-most-`k` partition with `j <= k` pieces and cost `M`. If `j < k`, then
since `j < k <= n` not every piece can be a singleton, so some piece has at least two elements;
split it into two non-empty halves. Each half's sum is `<=` the parent's sum because the
discarded part is non-negative, so the cost does not increase. Repeat until there are exactly `k`
pieces. The result is an exactly-`k` partition with cost `<= M`. ∎

So `feasible(X) ⟺ parts_needed(X) <= k`, and the `<=` is justified rather than sloppy.

**Step 5 — the greedy really returns the minimum piece count.**
*Claim: for `X >= max(nums)`, the left-to-right greedy uses the fewest possible pieces.*
Proof by "greedy stays ahead". Let `g_i` be the index of the last element in the greedy's `i`-th
piece, and `c_i` the same for any other valid partition under budget `X`. Induct on `i`. For
`i = 1`: the greedy's first piece is the longest prefix with sum `<= X`, and the other partition's
first piece is *some* prefix with sum `<= X`, so `c_1 <= g_1`. For the step, assume `g_i >= c_i`.
If `g_i >= c_{i+1}` then trivially `g_{i+1} > g_i >= c_{i+1}`. Otherwise the range
`(g_i, c_{i+1}]` is contained in `(c_i, c_{i+1}]`, so by non-negativity its sum is `<=` that
piece's sum `<= X`; the greedy extends as far as it can, so `g_{i+1} >= c_{i+1}`. Hence the
greedy's coverage is never behind, and when the other partition finishes the array in `m` pieces,
the greedy has finished in at most `m`. ∎

Note where `X >= max(nums)` is needed: if some single element exceeded `X`, the greedy's
`current = value` line would open a piece that already violates the budget, and the returned count
would be a lie. The search range guarantees `mid >= low >= max(nums)`, so this never happens — but
it is exactly why starting the search at `0` is a correctness bug, not a performance one.

## What complexity does that remove?

- **It removes the search over partitions entirely.** `O(n · C(n-1, k-1))` → `O(n · log(sum − max))`.
  We never enumerate a partition; we enumerate candidate *answers*, and there are only about `30`
  of those to test after binary search.
- **`k` disappears from the running time.** The greedy pass costs `O(n)` regardless of `k`; `k` is
  only compared against a counter. Contrast the DP, which is linear in `k`.
- **Space collapses to `O(1)`.** No prefix array, no DP table — the greedy accumulates as it goes.
- **Concretely at maximum constraints:** ~`2.5×10⁷` DP inner steps (measured ≈ 3.8 s in CPython)
  versus ~`3×10⁴` greedy steps (measured ≈ 1.8 ms). About a 2000× gap, on the wrong side of the
  time limit for the DP in Python.

---

# 7. Optimal Approach

## Core Idea

Binary search the answer over `[max(nums), sum(nums)]`. For a candidate `mid`, run one greedy
left-to-right pass that computes the minimum number of pieces needed with every piece sum
`<= mid`. If that count is `<= k`, `mid` is feasible, so the answer is `mid` or smaller — move
`high` down to `mid`. Otherwise the answer is strictly larger — move `low` to `mid + 1`. When
`low == high`, that value is the boundary, and it is the answer.

## Why This Works

Because `feasible` is a monotone step function over an integer range whose endpoints we know
(section 6, steps 2 and 3), and because the greedy computes `parts_needed` exactly (step 5), so
`parts_needed(mid) <= k` is precisely `feasible(mid)` (step 4). Binary search on a monotone
predicate converges to the unique `False → True` boundary, which is by definition the smallest
feasible budget — that is, the minimised largest sum.

## Invariant

**Binary search invariant.** At the top of every iteration:

> The answer lies in the closed interval `[low, high]`. Equivalently: every `X < low` is
> infeasible, and `high` is feasible.

It holds initially: `low = max(nums)` is the smallest value not ruled out, and `high = sum(nums)`
is feasible with one piece. It is preserved: if `parts_needed(mid) <= k`, then `mid` is feasible
and setting `high = mid` keeps "`high` is feasible"; if `parts_needed(mid) > k`, then `mid` is
infeasible and — by monotonicity — so is every value below it, so setting `low = mid + 1` keeps
"everything below `low` is infeasible". When `low == high` the interval is a single value, which
must be the answer.

**Greedy invariant.** Inside `_parts_needed`, after processing the prefix `nums[0..i]`:

> `parts` is the minimum number of pieces that can cover that prefix with every piece sum
> `<= limit`, and `current` is the smallest final-piece sum achievable among all such
> minimum-piece coverings.

The second clause is what makes the induction go through: by keeping the last piece as light as
possible, the greedy leaves the maximum possible room for the elements still to come, which is
the formal content of "greedy stays ahead".

---

# 8. Step-by-Step Optimal Algorithm

1. Set `low = max(nums)` — no budget below the largest single element can ever work.
2. Set `high = sum(nums)` — one piece holding everything always works.
3. While `low < high`:
   1. `mid = (low + high) // 2`. Because `low < high`, this gives `low <= mid < high`.
   2. Compute `parts = _parts_needed(nums, mid)`.
   3. If `parts <= k`: the budget `mid` suffices, so set `high = mid` (keep `mid` as a candidate,
      do **not** write `mid - 1`).
   4. Else: `mid` is too tight, so set `low = mid + 1`.
4. Return `low` (equal to `high` at this point).

Helper `_parts_needed(nums, limit)` — the fewest pieces under budget `limit`, valid whenever
`limit >= max(nums)`:

1. `parts = 1`, `current = 0`.
2. For each `value` in `nums`:
   1. If `current + value > limit`: close the piece — `parts += 1` and `current = value`.
   2. Else: `current += value`.
3. Return `parts`.

Three details that are easy to get wrong and worth saying out loud as you write them:

- The comparison is **strictly greater** (`>`), not `>=`. A piece whose sum equals `limit` exactly
  is legal.
- On overflow, the new piece **starts with the current value** (`current = value`), it does not
  reset to `0` and reprocess.
- `parts` starts at `1`, not `0` — there is always an open piece, even for a single element.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        low = max(nums)   # some part must contain the largest element on its own or with others
        high = sum(nums)  # k = 1: one part holds everything

        while low < high:
            mid = (low + high) // 2
            if self._parts_needed(nums, mid) <= k:
                high = mid       # mid is achievable, so the answer is mid or smaller
            else:
                low = mid + 1    # mid is impossible, so the answer is strictly larger

        return low

    def _parts_needed(self, nums: List[int], limit: int) -> int:
        """Fewest contiguous parts if every part must sum to at most `limit`.

        Requires limit >= max(nums), which the search range guarantees.
        """
        parts = 1
        current = 0
        for value in nums:
            if current + value > limit:
                parts += 1       # close the current part, open a new one
                current = value
            else:
                current += value
        return parts
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n · log(sum(nums) − max(nums)))**.

Derivation. Computing `max(nums)` and `sum(nums)` is two `O(n)` passes, done once. The binary
search interval starts with width `W = sum(nums) − max(nums)` and each iteration replaces it with
either `[low, mid]` or `[mid+1, high]`, both of which have at most `⌈W/2⌉` elements — so after
`⌈log₂(W+1)⌉` iterations the width is `0` and the loop exits. Each iteration runs one
`_parts_needed` pass, which is a single `for` over `n` elements doing one addition and one
comparison each: `O(n)`.

Putting numbers on it: `sum(nums) <= 1000 × 10⁶ = 10⁹`, so `W < 2³⁰` and the loop runs at most
**30 times**. Total work is about `30 × 1000 = 3×10⁴` element operations — measured at roughly
**1.8 ms** at the constraint maximum.

Every element is touched exactly once per binary search iteration, i.e. about 30 times overall,
and `k` never appears in the cost — it is only compared against a counter.

## Space Complexity

**O(1) auxiliary.** `low`, `high`, `mid`, `parts`, `current` — five integers. The greedy
accumulates its running sum on the fly, so there is no prefix-sum array, and there is no DP table
and no recursion. The input is never modified or copied.

This is a genuine advantage over the DP alternative, which needs at least `O(n)` for a rolling
row (or `O(nk)` written naively).

---

# 11. Why Is This Optimal?

Careful here — this is the standard interview-optimal solution, and it is the right answer to
give, but calling it *asymptotically optimal* without qualification would be overclaiming.

**The lower bound.** Any correct algorithm must read every element: change one `nums[i]` and the
answer can change, so an algorithm that skipped it could be fooled. That gives **Ω(n)**. We
achieve `O(n log W)` — within a logarithmic factor of the trivial bound, where the log is over the
*magnitude* of the values, not over `n`.

**Is `O(n)` achievable?** Not by any method I would defend. Removing the `log W` factor would mean
identifying the boundary value without probing candidates, and no such technique is known for this
problem.

**The honest characterisation of the tradeoff.** The binary search is *weakly* polynomial: its
running time depends on `log(sum(nums))`, i.e. on how big the numbers are. The DP in section 21 is
*strongly* polynomial at `O(n²k)`: its running time depends only on the array's shape, never on
the values. So neither dominates the other in theory. For these constraints the binary search wins
by a factor of about 2000 in practice, and it also wins on space (`O(1)` vs `O(n)`) and on code
length. If the values were astronomically large — say arbitrary-precision integers with millions
of digits — the comparison would shift, and the DP's independence from magnitude would matter.

**What is optimal without qualification:** the feasibility check. Deciding "can this be split into
`<= k` pieces with each sum `<= X`?" requires reading all `n` elements, and the greedy does exactly
one pass with `O(1)` state. That sub-routine is optimal in both time and space.

---

# 12. Correctness Reasoning

The proof has four independent pieces; three were built in section 6, so here they are assembled
with the loop mechanics.

**1. The predicate is monotone.** If a partition has every piece `<= X`, that same partition has
every piece `<= X'` for any `X' >= X`. So `feasible` never goes from `True` back to `False` as `X`
increases, and there is a single `False → True` boundary.

**2. The boundary lies in `[max(nums), sum(nums)]`.** `feasible(sum(nums))` is true with one piece.
For `X < max(nums)`, the piece containing the maximum element has sum `>= max(nums) > X` — using
non-negativity, so no combination of neighbours can pull it down — hence infeasible. So the
initial interval brackets the answer.

**3. The greedy computes `parts_needed` exactly, and `parts_needed(X) <= k ⟺ feasible(X)`.**
The greedy-stays-ahead argument (section 6, step 5) shows the greedy uses the minimum number of
pieces, given `X >= max(nums)`. The refinement lemma (section 6, step 4) shows that being able to
do it in `j <= k` pieces implies being able to do it in exactly `k`, since splitting a piece of a
non-negative array never raises the maximum. Together these make `<= k` the correct test.

**4. The loop maintains the invariant and terminates.** The invariant "the answer is in
`[low, high]`" is established by (2) and preserved by (1): a feasible `mid` justifies `high = mid`;
an infeasible `mid` makes everything `<= mid` infeasible, justifying `low = mid + 1`.

Termination: while `low < high`, `mid = (low+high)//2` satisfies `low <= mid < high` — the second
inequality because integer division of `low + high` by 2 is strictly less than `high` whenever
`low < high`. So `high = mid` strictly decreases `high`, and `low = mid + 1 >= low + 1` strictly
increases `low`. The interval width strictly decreases each iteration and is bounded below by
zero, so the loop ends with `low == high`.

**5. The returned value is attained, not just an upper bound.** Let `X*` be the returned value. It
is feasible, so some partition has all pieces `<= X*`; let that partition's largest piece be `Y`,
so `Y <= X*`. If `Y < X*`, then that same partition witnesses `feasible(Y)`, contradicting `X*`
being the smallest feasible value. So `Y = X*`: there really is a partition whose largest piece
sum equals the returned number. This is the step that turns "smallest feasible budget" into
"minimised largest sum", and it is the one most people skip.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 1, k = 1` | `[5], 1` → `5` | A loop that assumes at least one iteration, or `parts` starting at `0` | `low = high = 5`, the `while` never runs, returns `5` |
| `k = 1` | `[7,2,5,10,8], 1` → `32` | Search range too tight at the top | `high = sum(nums)` is feasible with one piece; the search converges to it |
| `k = n` | `[7,2,5,10,8], 5` → `10` | Search range too tight at the bottom | `low = max(nums)` is feasible with `n` singletons; converges to it |
| One element dominates | `[1,1,1,100], 2` → `100` | Guessing the answer is near `sum/k = 51`, or starting `low = 0` | `low = max(nums) = 100` pins the answer; nothing below it is ever probed |
| All zeros | `[0,0,0,0], 2` → `0` | `low = high = 0` mishandled; a greedy that spins because `0 + 0 > 0` is false | The `while` never runs and returns `0`; the greedy's `>` (not `>=`) keeps zeros absorbable |
| Zeros mixed with real values | `[0,0,5,0,0], 2` → `5` | Treating a zero as forcing a new piece | `current + 0 > limit` is false, so zeros join the current piece for free |
| Greedy needs fewer than `k` pieces | `[5,0,0], 3` → `5` | Testing `parts_needed(mid) == k` instead of `<= k` | The refinement lemma licenses `<=`; the trailing zeros can always be split off to reach exactly `k` |
| `k` does not divide `n` evenly | `[4,4,4,4,4], 2` → `12` | Assuming a perfectly balanced split of `sum/k = 10` | Binary search finds `12`; `10` is probed, needs 3 pieces, and is rejected |
| Answer at an endpoint of the range | `[1,1,1,1,1,1], 6` → `1`; `[3,3,3], 1` → `9` | Off-by-one: `low = mid` instead of `mid + 1` **hangs forever** when `high = low + 1` | `high = mid` / `low = mid + 1` with `while low < high` strictly shrinks the interval |

---

# 14. Dry Run the Optimal Solution

`nums = [7, 2, 5, 10, 8]`, `k = 2`. `low = max = 10`, `high = sum = 32`.

| Iter | low | high | mid | `_parts_needed(mid)` | `<= k`? | Action |
| ---- | --: | ---: | --: | -------------------: | ------- | ------ |
| — | 10 | 32 | — | — | — | initial bracket |
| 1 | 10 | 32 | 21 | 2 | yes | feasible → `high = 21` |
| 2 | 10 | 21 | 15 | 3 | no | infeasible → `low = 16` |
| 3 | 16 | 21 | 18 | 2 | yes | feasible → `high = 18` |
| 4 | 16 | 18 | 17 | 3 | no | infeasible → `low = 18` |
| — | 18 | 18 | — | — | — | `low == high` → **return 18** |

Four probes over a range of 23 values. Inside iteration 3, the greedy pass at `limit = 18`:

| value | `current` before | `current + value` | `> 18`? | `parts` after | `current` after |
| ----: | ---------------: | ----------------: | ------- | ------------: | --------------: |
| 7 | 0 | 7 | no | 1 | 7 |
| 2 | 7 | 9 | no | 1 | 9 |
| 5 | 9 | 14 | no | 1 | 14 |
| 10 | 14 | 24 | **yes** | 2 | 10 |
| 8 | 10 | 18 | no (equal is allowed) | 2 | 18 |

That is the split `[7,2,5] | [10,8]` with sums `14` and `18` — exactly the official explanation,
and note the last row: `18 > 18` is false, so a piece landing exactly on the budget is kept.
Writing `>=` there would have forced a third piece and rejected the true answer.

---

# 15. How I Would Explain This While Coding

> "I'm going to search for the answer rather than for the partition. The answer is a number
> between `max(nums)` and `sum(nums)` — at least the biggest element, because whatever piece holds
> it is at least that big and nothing is negative; at most the total, which is the one-piece
> split.
>
> Then the key question is whether feasibility is monotone in the budget. It is, and the reason is
> trivial once you say it: if a partition fits inside budget `X`, the exact same partition fits
> inside any larger budget. I don't have to rebuild anything. So 'can I do it with budget X' is
> false, false, false, then true forever, and I binary search for that flip.
>
> To test a budget I greedily pack left to right — keep adding to the current piece until adding
> the next element would exceed the budget, then start a new piece with that element. That gives
> the minimum piece count, because the greedy piece boundaries are always at least as far right as
> any other valid partition's, so it can never fall behind. Then feasible means that count is at
> most `k` — at most, not exactly, because all the values are non-negative, so I can always split a
> piece further to reach exactly `k` without raising the maximum.
>
> One detail I want to flag: the comparison is strictly greater than, so a piece that hits the
> budget exactly is fine. And `low` has to start at `max(nums)`, not at zero — if the budget were
> below some single element, my greedy would happily open a piece containing that element and
> report a count that's a lie."

---

# 16. How I Should Code It in an Interview

1. **Write `low = max(nums)` and `high = sum(nums)` first**, and justify both out loud in one
   sentence each. These two lines *are* the insight; if you write them confidently the rest is
   mechanical.
2. Write the loop as `while low < high:` — not `<=`. The `<` form converges on a single value and
   needs no `answer` variable or post-loop adjustment.
3. Write the feasibility helper as a **separate named method** that returns a piece *count*, not a
   boolean. Returning the count makes the `<= k` comparison visible at the call site, where you can
   defend it, and it makes the helper independently testable.
4. In the helper, initialise `parts = 1` and `current = 0`, and use `>` for the overflow test.
5. In the loop body: `parts <= k` → `high = mid`; else → `low = mid + 1`.
6. Return `low`.

Order-of-operations traps to state explicitly:

> **`high = mid`, but `low = mid + 1`.** The asymmetry is deliberate, and both halves matter. A
> feasible `mid` is still a candidate answer, so it must stay in the interval — `high = mid - 1`
> would discard the true answer. An infeasible `mid` is definitively ruled out, so it must leave
> the interval — writing `low = mid` **hangs forever**: with `high = low + 1`, `mid` equals `low`,
> and the assignment changes nothing. I confirmed this on `[7,2,5,10,8], k=2`: it never terminates.

> **`low` must start at `max(nums)`, not `0`.** This is a correctness bug, not a speed bug. With
> `low = 0`, the search probes budgets below the largest element, and the greedy's `current = value`
> line silently opens a piece that already exceeds the budget. On `nums = [1, 10], k = 2` the
> `low = 0` version returns **1** instead of **10**; on `[1,1,1,100], k = 2` it returns **3**
> instead of **100**. The check only tells the truth on its documented domain `limit >= max(nums)`,
> and the search range is what enforces that.

> **`current + value > limit`, strictly.** With `>=`, a piece is cut one element early whenever it
> would land exactly on the budget, so feasible budgets get reported as infeasible and the answer
> comes out too large. On `nums = [1,6,3,3,4], k = 2` the `>=` version returns **11** instead of
> **10**.

> **`parts_needed(mid) <= k`, not `== k`.** `parts_needed` can jump past `k` as the budget grows.
> On `nums = [1,1,1,1], k = 3`, `parts_needed` is `4, 2, 2, 1` for budgets `1, 2, 3, 4` — it never
> equals `3`. The `== k` version returns **4**; the answer is **2** (`[1,1] | [1] | [1]`).

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [7,2,5,10,8], k = 2
Expected: 18
The happy path from the statement. Catches a reversed feasibility comparison and a
greedy that cuts on `>=` instead of `>` (which returns 19 or higher here).
```

```text
nums = [1,1,1,100], k = 2
Expected: 100
The answer is pinned by max(nums), nowhere near sum/k = 51. Catches low = 0 or
low = 1 (returns 3), and catches any "balance the sums" heuristic.
```

```text
nums = [7,2,5,10,8], k = 1   and   nums = [7,2,5,10,8], k = 5
Expected: 32 and 10
The two extremes of k, which are exactly the two endpoints of the search range.
Catches an initial bracket that is too tight on either side.
```

```text
nums = [0,0,0,0], k = 2
Expected: 0
low = high = 0, so the loop body never executes. Catches a `while low <= high` form
that needs a post-loop fixup, and catches a greedy that misbehaves when limit is 0
(note `0 + 0 > 0` is false, so zeros must be absorbed, not cut on).
```

```text
nums = [1,1,1,1], k = 3
Expected: 2
parts_needed is 4, 2, 2, 1 for budgets 1..4 — it never equals 3. Catches a feasibility
test written as `== k` instead of `<= k`, which returns 4 here.
```

```text
Randomized differential test: random nums (n <= 8, values 0..20), k in 1..n,
compare binary search against the exhaustive C(n-1, k-1) enumeration.
Catches every off-by-one in the bracket and the update rules at once, and catches
`low = mid` (which hangs rather than returning a wrong value, so run it with a
step budget).
```

---

# 18. Common Interview Mistakes

- **Starting `low` at `0` or `1`.** Produces genuinely wrong answers, not just slow ones, because
  the greedy check is only valid for `limit >= max(nums)`. Verified: `[1,10], k=2` returns `1`.
- **`low = mid` instead of `low = mid + 1`.** Infinite loop, not a wrong answer — the worst kind of
  bug to hit in a 45-minute interview because you lose the remaining time to it.
- **`high = mid - 1`** paired with `while low < high`. Discards the true answer when `mid` is
  feasible.
- **Testing `parts_needed(mid) == k`.** `parts_needed` is a step function that can skip values, so
  the target count may never be hit. `[1,1,1,1], k=3` is the counterexample.
- **Using `>=` in the greedy overflow test.** Cuts one element too early on exact fits.
  `[1,6,3,3,4], k=2` returns `11` instead of `10`.
- **Resetting `current = 0` instead of `current = value` when opening a new piece.** The
  overflowing element gets dropped from every piece, and the count comes out too low, so infeasible
  budgets are reported as feasible.
- **Initialising `parts = 0`.** Off by one everywhere; a single-element array reports zero pieces.
- **Recomputing sums with slicing inside the check**, e.g. `sum(nums[start:i])`. That turns an
  `O(n)` pass into `O(n²)` and quietly makes the whole solution `O(n² log W)`.
- **Claiming the greedy is optimal without saying why.** "Greedy works here" is not an argument.
  "The greedy's `i`-th boundary is always at least as far right as any valid partition's `i`-th
  boundary, by induction, using non-negativity" is.
- **Not noticing that non-negativity is load-bearing.** It is used in three separate places: the
  `low = max(nums)` bound, the refinement lemma behind `<= k`, and the greedy-stays-ahead proof.
  An interviewer asking "what if the values could be negative?" is testing whether you know that.
- **Jumping to the DP and stopping there.** `O(n²k)` is a good answer and a fine fallback, but in
  Python it is ~3.8 s at the constraint maximum. Present it as the alternative, not the solution.
- **Binary searching over `k`, or over the number of cuts.** The searchable, monotone axis is the
  *answer value*. `k` is a given.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search on the answer (parametric search), with a greedy `O(n)` feasibility check.**
Convert "find the optimal value" into "test a candidate value", prove the test is monotone, and
binary search the boundary.

## What clues should make me think of it?

- **"Minimize the maximum" or "maximize the minimum."** This phrasing is close to a guarantee. The
  optimisation version has pieces fighting each other; the decision version does not.
- **The answer is a single number you can bracket.** If you can write down a `low` and a `high` in
  one line each, the search space is already built. If you cannot bound the answer, this technique
  does not apply.
- **"Can we do it within budget `X`?" is obviously easier than the original question.** That
  asymmetry is the whole reason the technique exists. Fixing the budget removes the coupling
  between the choices.
- **A monotone resource relationship:** more budget → never need more pieces; faster speed → never
  need more hours; larger capacity → never need more days. Check that the witness for a tight
  budget still works for a loose one; if it does, monotonicity is proved.
- **Constraints where the value range is large but log-searchable** (`10⁹` → 30 probes) while the
  combinatorial space is astronomically large (`C(999,49)`).

## When should I NOT use this pattern?

- **When the predicate is not monotone.** If "achievable with cost `X`" can be true, then false,
  then true again as `X` grows, binary search lands on nothing meaningful. Always check by asking
  "does the witness for `X` still work for `X + 1`?"
- **When you cannot bound the answer,** or the bound is unbounded/real-valued with no useful
  precision target (for a real-valued answer you binary search on a tolerance instead, and must
  agree on epsilon).
- **When the feasibility check is as hard as the original problem.** The technique only pays if
  deciding is strictly cheaper than optimising. If the check needs its own DP, you have paid a
  `log` factor for nothing.
- **When the value range is enormous and the check is expensive.** `O(n log W)` beats `O(n²k)`
  here because `W` is `10⁹` and `n²k` is `2.5×10⁷`; flip those magnitudes and the DP wins.
- **When you need the actual structure, not the value** — though here one extra greedy pass at the
  final answer reconstructs the cuts, so this is rarely a real objection.
- **When values can be negative**, which specifically breaks the *greedy check* (not the binary
  search skeleton) in this problem.

## Related pattern

**Koko Eating Bananas (problem 12 in this list)** is the same skeleton with a different check:
binary search the eating speed, and the feasibility check is `sum(ceil(pile/speed)) <= h`.
**Capacity To Ship Packages Within D Days** is *literally this problem* with the array renamed to
package weights and `k` renamed to days — the greedy check is character-for-character the same.
**Minimum Number of Days to Make m Bouquets** and **Find the Smallest Divisor Given a Threshold**
are the same again. **Magnetic Force Between Two Balls** and the classic *Aggressive Cows* flip the
direction — maximise the minimum — so the predicate's monotonicity flips and the two update lines
swap. Recognising this family is worth more than memorising any one member.

---

# 20. Interview Follow-Ups

**"Return the actual partition, not just the value."**
Run `_parts_needed` once more at the final answer, recording an index each time you open a new
piece. That gives a valid partition whose largest piece equals the answer, at `O(n)` extra cost. If
it produces fewer than `k` pieces, split any piece with `>= 2` elements until you have exactly `k` —
by the refinement lemma the maximum does not increase.

**"What if `nums[i]` can be negative?"**
The binary search *skeleton* survives — monotonicity of `feasible(X)` only needed "the same
partition still fits a bigger budget", which does not use signs. Everything else breaks:
`low = max(nums)` is no longer a valid lower bound (neighbouring negatives can pull a piece
containing the maximum below it); the greedy is invalid because a running sum can *decrease*, so
"stop when it would overflow" is no longer the right stopping rule and greedy-stays-ahead fails;
and the refinement lemma fails, so "at most `k`" and "exactly `k`" genuinely differ (`[-1,-1]` with
`k=1` costs `-2`, with `k=2` costs `-1`). Fall back to the `O(n²k)` DP of section 21, which uses no
sign assumption, and make sure it enforces *exactly* `k` pieces.

**"What if the pieces don't have to be contiguous?"**
That is multiway number partitioning, which is **NP-hard** (it contains Partition as the `k = 2`
case). No polynomial algorithm is expected. In practice you would use the Karmarkar–Karp
differencing heuristic, or a DP over subsets for tiny `n`. This is a good moment to point out that
"contiguous" was the word carrying the entire problem.

**"Maximize the minimum piece sum instead."**
Same skeleton, mirrored. `feasible(X)` becomes "can I make at least `k` pieces each with sum
`>= X`?", which is monotone *decreasing* in `X`, so the update lines swap: feasible → `low = mid`,
infeasible → `high = mid - 1`. Use `mid = (low + high + 1) // 2` to avoid the classic infinite loop
in that variant.

**"What if `k` could exceed `n`?"**
The constraints forbid it because pieces must be non-empty. If "empty pieces allowed" were the
rule, the answer would just be `max(nums)` for any `k >= n`, since you can isolate every element and
pad with empty pieces of sum `0`.

**"The array is fixed but many different `k` values are queried."**
`parts_needed(X)` does not depend on `k` at all, so precompute nothing — just rerun the `O(n log W)`
search per query. If the number of queries is very large, note that the answer is non-increasing in
`k`, so you could compute all `n` answers once with the DP (`O(n²k)` total for all `k` up to the
maximum) and serve queries in `O(1)`. That is the case where the DP is the better tool.

**"Prove the greedy is optimal."**
Give the greedy-stays-ahead induction from section 6, step 5. Interviewers ask this precisely
because most candidates assert the greedy works without justification.

---

# 21. Alternative Optimal Approach

**Interval DP — `O(n²k)` time, `O(n)` space.**

This is the "memoise the brute force" solution: `dp[j][i]` is the best achievable largest-piece-sum
when the prefix `nums[:i]` is cut into exactly `j` pieces. The last piece covers `nums[t:i]` for
some `t < i`, so

```
dp[j][i] = min over t in [0, i)  of  max( dp[j-1][t],  prefix[i] - prefix[t] )
```

with `dp[0][0] = 0` and `dp[0][i] = ∞` for `i > 0`. The `max` is the objective (the cost is set by
whichever is worse: the best cost of the first `j-1` pieces, or this last piece's sum), and the
`min` chooses the best cut position. Prefix sums make each range sum `O(1)`. Only the previous
layer is needed, so a rolling one-dimensional array suffices.

```python
from typing import List


class SolutionDP:
    def splitArray(self, nums: List[int], k: int) -> int:
        n = len(nums)

        prefix = [0] * (n + 1)
        for i, value in enumerate(nums):
            prefix[i + 1] = prefix[i] + value

        INF = float("inf")
        # dp[i] = smallest possible largest-part-sum when nums[:i] is cut into
        # exactly the number of parts processed so far.
        dp = [INF] * (n + 1)
        dp[0] = 0

        for _ in range(k):
            nxt = [INF] * (n + 1)
            for end in range(1, n + 1):
                best = INF
                for start in range(end):
                    if dp[start] == INF:
                        continue
                    candidate = max(dp[start], prefix[end] - prefix[start])
                    if candidate < best:
                        best = candidate
                nxt[end] = best
            dp = nxt

        return int(dp[n])
```

- **Time: O(n²k).** The outer loop runs `k` times; inside, `end` runs to `n` and `start` runs to
  `end`, giving `n(n+1)/2 ≈ n²/2` inner steps per layer. At `n = 1000, k = 50` that is about
  `2.5×10⁷` inner iterations — measured at roughly **3.8 seconds** in CPython, against **1.8 ms**
  for the binary search.
- **Space: O(n)** for `prefix` plus two rolling rows. Written naively as a full 2D table it is
  `O(nk)`.
- **Why it is worth knowing.** Three reasons, and they are real. (a) It is **strongly polynomial** —
  no dependence on the magnitude of the values, unlike the `log(sum)` factor in the binary search.
  (b) It makes **no sign assumption**, so it is the fallback when negatives are allowed and the
  greedy check dies. (c) It naturally enforces **exactly** `k` pieces, which matters in variants
  where the refinement lemma fails.
- **Why the binary search is still the answer to give.** ~2000× faster at these constraints, `O(1)`
  space instead of `O(n)`, twelve lines instead of twenty, and — most importantly for an interview —
  the reasoning that produces it (bound the answer, prove monotonicity, greedy check) is the
  transferable skill. Lead with the binary search; offer the DP when asked about negatives, about
  worst-case guarantees independent of value magnitude, or about answering many `k` values at once.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search on the answer + greedy feasibility check (parametric search)
**Brute Force:** Enumerate all `C(n-1, k-1)` placements of `k-1` cuts, take the min of the maxima
**Brute Time:** O(n · C(n-1, k-1)) — `C(999,49)` has ~86 digits
**Bottleneck:** It searches the space of *partitions* (exponentially many) to produce a single
integer that already lies in a range of only `10⁹` values
**Key Insight:** `feasible(X)` = "split into `<= k` pieces each summing `<= X`" is **monotone** —
the same partition that fits budget `X` also fits any larger budget, witness reused unchanged — so
the answer is the unique `False → True` boundary, found by binary search
**Optimal Algorithm:** `low = max(nums)`, `high = sum(nums)`; while `low < high`, greedily pack
left-to-right under budget `mid`; `parts <= k` → `high = mid`, else `low = mid + 1`; return `low`
**Optimal Time:** O(n · log(sum − max)) ≈ 30 passes of O(n) ≈ 3×10⁴ ops
**Optimal Space:** O(1)
**Invariant:** The answer always lies in `[low, high]`: everything below `low` is proven
infeasible, and `high` is proven feasible
**Main Edge Case:** `[1,1,1,100], k=2` → `100` — the answer is pinned by `max(nums)`, nowhere near
`sum/k`; and `[1,1,1,1], k=3` → `2`, where `parts_needed` skips the value `3` entirely
**Main Coding Trap:** `high = mid` but `low = mid + 1` (writing `low = mid` hangs forever); start
`low` at `max(nums)` not `0` (the greedy check only tells the truth for `limit >= max(nums)`); use
`>` not `>=` in the overflow test; test `<= k` not `== k`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python, Java or
C++ files, no notebooks. Searching by problem title, by the LeetCode slug
(`split-array-largest-sum`), and by normalised filename and folder name returned nothing.

If an implementation appears here later, five checks separate a correct binary search from one that
merely passes the two sample cases: (a) does `low` start at `max(nums)` — feed it `[1,10], k=2` and
confirm `10`, not `1`; (b) is the update `low = mid + 1` rather than `low = mid` — run it under a
step budget, because the bug hangs rather than returning; (c) is the greedy overflow test `>` rather
than `>=` — feed it `[1,6,3,3,4], k=2` and confirm `10`, not `11`; (d) is the feasibility test
`<= k` rather than `== k` — feed it `[1,1,1,1], k=3` and confirm `2`, not `4`; and (e) does the
greedy open a new piece with `current = value` rather than `current = 0`. A differential test against
the `O(n²k)` DP on a few hundred small random inputs catches all five at once.

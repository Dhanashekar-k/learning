# Minimum Operations to Make Array Non Decreasing

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/minimum-operations-to-make-array-non-decreasing
**Topics:** Array, Greedy
**Main Pattern:** Greedy via adjacent-difference accounting (pay once per descent)
**CSV Position:** 19
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an integer array `nums`. One **operation** is: choose any contiguous block
`nums[l..r]` and add the same positive integer `x` to every element of that block. The
operation's price is `x`. We may perform as many operations as we like. Return the **minimum
total of all the `x` values** needed to make the array non-decreasing
(`nums[i] <= nums[i+1]` for every `i`).

The details that completely determine the algorithm:

- **We only ever add.** There is no decrease operation. So a descent `nums[i-1] > nums[i]` can
  never be repaired by lowering the left side; the right side must come up.
- **The price is `x`, not `x` times the width.** A block of length 1 and a block of length
  100 000 cost exactly the same if they add the same `x`. **Width is free.** This is the single
  most important sentence in the problem, and it is easy to read straight past.
- **`x` must be positive**, so an operation always does something; there is no free no-op that
  changes the shape of a plan.
- **We count the sum of `x`, not the number of operations.** Those are different objectives, and
  the problem title ("Minimum Operations…") actively invites you to optimise the wrong one.
- Constraints: `1 <= n <= 10^5`, `1 <= nums[i] <= 10^9`. Single-element arrays are legal (and
  are already non-decreasing). Values are always positive, though nothing in the solution cares.
- **Non-decreasing, not strictly increasing.** Equal neighbours are fine and cost nothing.

What makes it hard: the search space as literally described — sequences of `(l, r, x)` triples —
is enormous, and none of the obvious greedy moves are obviously safe. The work is in proving
that almost everything about an operation (its right endpoint, its position in the sequence,
whether it overlaps other operations) is irrelevant, leaving one number per descent.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the operation and, crucially, restate the **cost model** in your own words — "adding
   `x` to a range of any length costs `x`" — to check you read it right.
2. Distinguish "sum of `x`" from "number of operations" out loud.
3. Work the official examples by hand and notice a pattern.
4. Say the search space is over operation sequences, note that it is far too large, and announce
   that you are going to reduce it before you write any code.

Something you could actually say:

> "So I can add `x` to any contiguous block and I pay `x`, regardless of how wide the block is.
> That's the part I want to underline — widening a block is free, so I should never make a block
> narrower than I need to. And I'm minimising the total `x`, not the number of operations.
>
> Example 2 is `[5,1,2,3]`, and the answer is 4 with a single operation on `[1..3]`: everything
> after the drop goes up by 4, giving `[5,5,6,7]`. Notice that the tail `1,2,3` was already
> internally fine, and lifting it as a unit kept it fine. That suggests each *descent* is a
> separate debt: the drop from 5 to 1 is 4, and I paid exactly 4.
>
> Let me check that against example 1. `[3,3,2,1]` has descents of size 1 (3→2) and 1 (2→1), so
> I'd predict 2 — and the answer is 2. Before I commit to that I want to prove I can't do better,
> because 'sum of the drops' is exactly the kind of formula that is a coincidence on two
> examples."

That last instinct — refusing to ship a formula that merely matches two samples — is what the
interviewer is grading on a problem like this.

---

# 3. Clarifying Questions

- Must `x` be the same for every element of the chosen block? (Yes — otherwise this is a
  completely different, much easier problem.)
- Can `x` be negative or zero, i.e. is there a decrease operation? (No; `x` is a positive
  integer, and that asymmetry is the point.)
- Do overlapping operations stack additively, and does the order matter? (They stack; and
  establishing that order does not matter is the first reduction — see section 6.)
- Am I minimising the total `x` or the number of operations? (Total `x`. Worth asking because
  the title says "operations".)
- Non-decreasing or strictly increasing? (Non-decreasing; ties are free.)
- Can the array already be non-decreasing? (Yes, and then the answer is 0 — a legal answer, not
  an error case.)

**Which constraints actually decide the algorithm:** `n` up to `10^5` puts the target at O(n) or
O(n log n) and rules out anything that enumerates subarrays (O(n²) = 10¹⁰) or searches over
operation plans. `nums[i]` up to `10^9` combined with `n` up to `10^5` means the answer can reach
about `5 × 10^{13}` — comfortably inside a 64-bit integer but well outside a 32-bit one, so in
Java or C++ this must be a `long`. In Python it is a non-issue, but say it anyway. The huge value
range also rules out anything indexed by value (counting arrays, bucket sorts). Nothing here
hints at sorting or hashing; the shape of the constraints says "one linear scan".

---

# 4. What Should I Notice?

### "Increase each element in that subarray by `x`" — an operation is a **rectangle**

Draw the array as a bar chart. One operation lays a rectangle of height `x` over a contiguous
span of bars. A whole plan is a stack of rectangles, and the total amount added at index `i` is
the total height of rectangles covering `i`. So a plan is nothing more than a way of building a
non-negative "lift profile" `d[0..n-1]` out of rectangles. That reframing — from *sequence of
moves* to *profile plus decomposition* — is the first real step.

### "the sum of the values of `x`" — cost is height only, so **width is free**

Because the price of a rectangle does not depend on its width, there is never a reason to stop a
rectangle short. In particular, every operation may as well extend all the way to the end of the
array. That single observation destroys one of the two degrees of freedom in `(l, r)`: only the
**left endpoint** ever matters. What is left is: how much total height starts at each index?

### "Non-decreasing" is a set of `n − 1` *local* conditions

The requirement is not global — it is one inequality per adjacent pair. And each inequality
`nums[i-1] + d[i-1] <= nums[i] + d[i]` involves the lift profile only through the *difference*
`d[i] − d[i-1]`. So the natural variables are not the lifts themselves but their consecutive
differences. Whenever a problem's constraints only see differences, switch to a **difference
array** and re-read the objective in those terms.

### Only increases are allowed — descents are irreducible debts

Look at one adjacent pair with `nums[i-1] > nums[i]`. An operation covering both indices changes
their difference by zero. An operation covering `i-1` but not `i` makes the descent *worse*. Only
an operation covering `i` but not `i-1` helps — and such an operation must have its left endpoint
exactly at `i`. So each descent is served by its own private pool of operations, identified by
their left endpoint. Different descents ⇒ different left endpoints ⇒ **no cost can be shared
between two descents.** That is the lower bound, sitting in plain sight in the problem statement.

### `n` up to `10^5`, answer up to `~5 × 10^{13}`

Linear time, and a 64-bit accumulator outside Python. Also: the answer being far larger than `n`
tells you it is a *sum of magnitudes*, not a count — another nudge away from "count the
operations".

### The name is a trap

"Minimum Operations to Make Array Non Decreasing" is one keyword away from at least three other
LeetCode problems — remove elements to make it non-decreasing, increment single elements by 1,
modify at most one element (LC 665). Read the operation definition, not the title.

---

# 5. Brute-Force Approach

## Intuition

If you cannot yet see any structure, model the problem exactly as stated and search. A *state*
is the current array. From a state, every legal operation `(l, r, x)` leads to another state at a
price of `x`. We want the cheapest path from the initial array to any non-decreasing array. That
is a shortest-path problem on a weighted graph, so **Dijkstra** solves it with no cleverness at
all — and it makes zero assumptions, which is exactly what you want from a reference
implementation.

One bound is needed to make the graph finite: cap every value at `max(nums)`. This is safe, and
the reason is worth stating even in the brute force. The flat array `[max(nums)] * n` is always a
legal target, and it is reachable without any value ever exceeding `max(nums)`; more precisely,
lifting every element to the running prefix maximum is always a valid target that stays under the
cap (section 12 shows it also achieves the optimum). Since operations only ever increase values,
every intermediate state on the way to a capped target is itself capped. So no optimal plan is
excluded.

## Algorithm

1. Represent a state as a tuple of the array's values. Start from `tuple(nums)` at cost 0.
2. Set `ceiling = max(nums)`.
3. Run Dijkstra with a min-heap keyed on total cost so far.
4. When a state is popped, if it is non-decreasing, its cost is the answer — Dijkstra pops in
   non-decreasing cost order, so the first non-decreasing state popped is the cheapest one.
5. Otherwise generate every neighbour: for each `l`, each `r >= l`, and each `x` from 1 up to
   `ceiling - max(state[l..r])`, form the new state and relax the edge.

## Python Code

```python
import heapq
from typing import List


class Solution:
    def minOperations(self, nums: List[int]) -> int:
        start = tuple(nums)
        n = len(start)
        ceiling = max(start)  # no optimal plan ever needs to push a value above this

        best_cost = {start: 0}
        frontier = [(0, start)]

        while frontier:
            cost, state = heapq.heappop(frontier)
            if cost > best_cost[state]:
                continue  # a cheaper route to this state was already expanded
            if all(state[i] <= state[i + 1] for i in range(n - 1)):
                return cost

            for left in range(n):
                for right in range(left, n):
                    block_max = max(state[left:right + 1])
                    for x in range(1, ceiling - block_max + 1):
                        nxt = (state[:left]
                               + tuple(v + x for v in state[left:right + 1])
                               + state[right + 1:])
                        if cost + x < best_cost.get(nxt, float("inf")):
                            best_cost[nxt] = cost + x
                            heapq.heappush(frontier, (cost + x, nxt))

        return 0  # unreachable: the flat array [max(nums)] * n is always reachable
```

## Time Complexity

Let `V = max(nums)`. A state is an array whose `i`-th entry lies in `[nums[i], V]`, so there are
up to `V^n` states — **exponential in `n`**. Each state has `O(n² · V)` outgoing edges (choices
of `l`, `r`, and `x`), and Dijkstra costs `O(E log V_states)`. The overall bound is
`O(n² · V^{n+1} · n log V)` — the exact exponent hardly matters, because the `V^n` factor already
disqualifies it. Concretely: `n = 10` with values up to 10 is already ~10¹⁰ states.

## Space Complexity

**O(V^n · n)** — the `best_cost` dictionary stores a whole array per visited state. Even for
`n = 6` with values up to 6 this is tens of thousands of tuples.

## Why This Approach Is Too Slow / Not Ideal

The search re-explores enormous families of plans that are indistinguishable in every way that
matters:

- **Order is re-explored.** Applying operation A then B and applying B then A land on the same
  final array at the same price, but Dijkstra walks both paths through different intermediate
  states. With `k` operations that is up to `k!` redundant routes.
- **Right endpoints are re-explored.** For a fixed left endpoint and a fixed `x`, the algorithm
  generates a separate state for every `r`, all at the same cost — even though widening is free
  and therefore never harmful.
- **Splitting is re-explored.** One operation of height 3 and three operations of height 1 on the
  same range have identical cost and identical effect, and both are enumerated.

So the state graph is a vastly inflated view of a decision problem that, once you strip out
order, right endpoints and splitting, has only `n` real numbers in it. That is the gap section 6
closes.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Everything except one number per index. The three redundancies listed above — permutations of
the same multiset of operations, the choice of right endpoint, and the splitting of one tall
rectangle into several short ones — are all invisible to both the cost and the outcome. Formally:

> A plan is fully summarised by its **lift profile** `d[i] = (total added at index i)`, plus the
> multiset of rectangle heights used to build it. The final array is `nums + d`; the price is the
> sum of the heights.

So the exponential search over sequences is really a search over two much smaller things: which
profile `d` to build, and how cheaply that profile can be built.

## What information do I wish I had?

Two wishes, in order, and each one is a real lemma:

> **Wish 1:** "Given a lift profile `d`, I wish I could price it in O(1)-per-index instead of
> searching over rectangle decompositions."
>
> **Wish 2:** "Among all profiles `d` that make `nums + d` non-decreasing, I wish I knew the
> cheapest one without enumerating profiles."

## What data structure or technique provides that?

Neither wish needs a data structure. Both are answered by moving to the **difference array**.

**Wish 1 — the price of a profile is the sum of its rises.** Write `d[-1] = 0` and let
`r_i = d[i] − d[i-1]`. Claim:

```
price(d) = Σ_i max(0, r_i)
```

*Why you can't do better:* fix an index `i` with `d[i] > d[i-1]`. Every rectangle covering `i`
either also covers `i-1` or starts exactly at `i`. The rectangles covering `i-1` contribute at
most `d[i-1]` to index `i`, so rectangles **starting at `i`** must contribute at least
`d[i] − d[i-1]`. Rectangles starting at different indices are different rectangles, so summing
this bound over all rise positions never double-counts anything. Hence the total height is at
least the sum of the rises.

*Why you can achieve it:* sweep left to right; at each rise of size `r_i > 0`, lay one rectangle
of height `r_i` spanning from `i` as far right as the profile stays at least that high. This is
the classic "minimum brush strokes to paint a skyline" construction, and it builds `d` exactly,
using total height equal to the sum of the rises.

(This lemma is worth memorising on its own: it *is* LeetCode 1526, *Minimum Number of Increments
on Subarrays to Form a Target Array*.)

**Wish 2 — minimise the sum of rises subject to feasibility.** Rewrite both the constraint and
the objective in terms of `r`:

- Non-decreasing: `nums[i-1] + d[i-1] <= nums[i] + d[i]`, i.e. **`r_i >= nums[i-1] − nums[i]`**
  for `i >= 1`.
- Non-negative lifts: every prefix sum of `r` must be `>= 0`.
- Objective: minimise `Σ_i max(0, r_i)`.

Now the answer falls out, because the objective decomposes into independent terms and each term
has an independent floor:

- **Lower bound.** At every index `i` where `nums[i-1] > nums[i]`, the constraint forces
  `r_i >= nums[i-1] − nums[i] > 0`, so `max(0, r_i) >= nums[i-1] − nums[i]`. Dropping every other
  term (they are `>= 0`) gives `price >= Σ_{descents} (nums[i-1] − nums[i])`.
- **Achievability.** Choose `r_0 = 0` and `r_i = max(0, nums[i-1] − nums[i])`. Every constraint
  holds by construction, every `r_i >= 0` so all prefix sums are non-negative, and the objective
  evaluates to exactly the sum of the descents.

Upper bound meets lower bound, so the minimum is **exactly the sum of the descents** — not an
approximation, not a heuristic.

If you prefer to say it without the algebra (and you should, out loud): *every descent must be
closed by operations whose left endpoint sits exactly at the descent, those pools are disjoint
across descents, so the costs add; and because width is free you can close each descent with one
operation that runs to the end of the array, which lifts the whole suffix uniformly and therefore
disturbs none of the other descents.* Lower bound and construction in one breath.

## What complexity does that remove?

It removes the search entirely — there is nothing left to search.

| Version | Time | Space | What it removed |
| ------- | ---- | ----- | --------------- |
| Dijkstra over array states | `O(V^n · poly)` | `O(V^n · n)` | — |
| Repeatedly patch the leftmost violation, rescanning each time | `O(n²)` | `O(n)` | Order, right endpoints, splitting |
| **One pass over adjacent pairs** | **O(n)** | **O(1)** | The simulation itself |

The middle row is worth writing on the whiteboard as a stepping stone: "find the first violation,
lift the entire suffix by the gap, repeat". It is obviously correct once you see that lifting a
suffix preserves every ordering inside that suffix, and it is only quadratic because it rescans.
Noticing that the gaps it measures never change — because a suffix lift shifts both sides of every
later pair equally — is the last step to the single scan.

---

# 7. Optimal Approach

## Core Idea

Walk the adjacent pairs once. Every time the array steps **down**, add the size of that step to a
running total. Steps up and flat steps cost nothing. Return the total.

```
answer = Σ_{i=1}^{n-1} max(0, nums[i-1] − nums[i])
```

The corresponding plan (not needed for the answer, but it is what you describe if asked): for
each descent at index `i`, run one operation on `[i .. n-1]` with `x` equal to that descent.

## Why This Works

Two independent halves, both established in section 6:

- **You cannot pay less.** A descent at `i` can only be closed by operations whose left endpoint
  is exactly `i`, and those operation pools are disjoint across distinct `i`, so the descents'
  costs add rather than overlap.
- **You need not pay more.** Because width is free, each descent can be closed by a single
  operation covering the entire suffix `[i .. n-1]`. A suffix lift adds the same amount to both
  members of every adjacent pair strictly inside the suffix, so it changes none of the remaining
  descents — the debts you measured on the original array are exactly the debts you settle.

The second point is the one people doubt. Concretely, on `[5,1,2,3]` the single operation
`x = 4` on `[1..3]` gives `[5,5,6,7]`: the tail `1,2,3` rose to `5,6,7`, keeping its internal
order untouched, and the only pair that changed relative to each other is the one at the descent.

## Invariant

**Before the iteration that examines index `i`, `total` equals the exact minimum total cost of
making the prefix `nums[0..i-1]` non-decreasing** — and, because every operation used is a suffix
lift that leaves later differences untouched, that cost is also a lower bound contribution to the
full problem that no later decision can reduce or reuse.

The invariant survives each step because the pair `(i-1, i)` is examined exactly once, its debt
`max(0, nums[i-1] − nums[i])` is computed from the **original** values, and that debt is provably
independent of every other pair's debt. This is why the scan must never mutate `nums`: the debts
are properties of the original adjacent differences, and rewriting `nums[i]` to `nums[i-1]` turns
the algorithm into a solution to a different problem (see section 16).

---

# 8. Step-by-Step Optimal Algorithm

1. Initialise `total = 0`. This is already the correct answer for `n = 1`, where no adjacent pair
   exists.
2. For `i` from `1` to `n - 1`:
   1. Compare `nums[i]` with `nums[i - 1]`, both read from the **original, unmodified** array.
   2. If `nums[i] < nums[i - 1]`, the array steps down here. Add `nums[i - 1] - nums[i]` to
      `total`.
   3. If `nums[i] >= nums[i - 1]`, add nothing. Equal neighbours are already non-decreasing and
      cost zero — the comparison must be strict.
3. Return `total`.

That is the whole algorithm. The reason it deserves a Medium rating is entirely in section 6; the
implementation is four lines and no data structure.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def minOperations(self, nums: List[int]) -> int:
        total = 0
        for i in range(1, len(nums)):
            if nums[i] < nums[i - 1]:
                total += nums[i - 1] - nums[i]  # this drop can only be closed from index i
        return total
```

There is a one-line equivalent using `itertools.pairwise` (Python 3.10+):
`sum(max(previous - current, 0) for previous, current in pairwise(nums))`. Write the explicit
loop in an interview anyway — it is easier to narrate, easier to instrument with a print
statement when a test fails, and it does not depend on the interpreter version.

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**. The loop executes exactly `n - 1` times. Each iteration performs two array reads, one
comparison, and at most one subtraction and one addition — a fixed amount of work that does not
depend on `n` or on the magnitude of the values. Every element is read exactly twice (once as
`nums[i]`, once as `nums[i-1]` on the next iteration) and never revisited. No sorting, no nested
loop, no recursion.

At `n = 10^5` this is on the order of 10⁵ operations — microseconds' worth of work, three to four
orders of magnitude inside any time limit.

## Space Complexity

**O(1)** auxiliary. One accumulator and one loop index. The input is read but never copied or
mutated. Note that `total` can reach about `5 × 10^{13}`, which in Python is a single arbitrary
precision integer (still O(1) objects, though technically O(log answer) bits); in Java or C++ this
must be declared `long` / `long long`, since it exceeds the 32-bit range by roughly four orders of
magnitude.

---

# 11. Why Is This Optimal?

Optimal in a stronger sense than usual: the value returned is *provably exactly* the minimum, not
merely a good bound. Section 6 gives a matching lower bound (each descent's cost is forced and
cannot be shared) and an explicit construction achieving it (one suffix lift per descent). There
is no gap between the two.

Time is optimal too, with the usual adversary argument. Any correct algorithm must read every
element: if it skipped `nums[k]`, an adversary could replace `nums[k]` with `10^9` — creating a
descent at `k+1` worth up to a billion — or with `1`, creating one at `k`. Either change moves the
answer, and the algorithm could not tell the inputs apart. So `Ω(n)` reads are necessary and this
algorithm performs `Θ(n)`.

Space is at the O(1) floor, so there is no tradeoff on offer here at all — unlike most
optimisations, this one gives up nothing. The only thing that was ever expensive about the
problem was the reasoning.

---

# 12. Correctness Reasoning

Let `D = Σ_{i=1}^{n-1} max(0, nums[i-1] − nums[i])` be the value the algorithm returns.

**Every plan costs at least `D`.** Take any plan and let `d[i]` be the total amount it adds at
index `i`, so the final array is `nums + d`. For an index `i` with `nums[i-1] > nums[i]`,
non-decreasingness of the final array requires

```
d[i] − d[i-1] >= nums[i-1] − nums[i] > 0.
```

Now decompose `d[i] − d[i-1]` by rectangle: a rectangle contributes to this difference only if it
covers exactly one of `i-1, i`. Those covering `i` but not `i-1` must start at `i` and contribute
`+x`; those covering `i-1` but not `i` must end at `i-1` and contribute `−x`. Therefore

```
Σ{x : rectangles starting at i}  >=  d[i] − d[i-1]  >=  nums[i-1] − nums[i].
```

A rectangle has exactly one left endpoint, so the sets "rectangles starting at `i`" are pairwise
disjoint over distinct `i`. Summing the inequality over all descent positions gives
`total cost >= D`. ∎

**Some plan costs exactly `D`.** Process descents left to right; for each `i` with
`nums[i-1] > nums[i]`, apply one operation on `[i .. n-1]` with `x = nums[i-1] − nums[i]`. Total
cost is `D` by construction. It works because a suffix lift adds the same constant to `nums[j-1]`
and `nums[j]` for every pair with `j > i`, leaving every later difference unchanged — so the
descents measured on the original array are precisely the descents still present when their turn
comes. After processing descent `i`, the pair `(i-1, i)` satisfies
`final[i] − final[i-1] = (nums[i] − nums[i-1]) + x = 0 >= 0`, and later lifts never disturb it
either (they cover both members of that pair, or neither). At the end, every adjacent pair is
non-decreasing. ∎

Both bounds match, so `D` is the minimum. The algorithm computes `D` by definition, in one pass.

**Boundary behaviour.** With `n = 1` the loop body never runs and `total` stays `0`, which is
correct: a one-element array is non-decreasing. With an already-sorted array, no comparison
triggers and the answer is `0`, again correct — there is no requirement to perform at least one
operation.

**Why strict `<` is required.** Equal neighbours contribute `nums[i-1] − nums[i] = 0`. Using
`<=` would add zero anyway, so the answer is unaffected — but writing `max(0, ...)` rather than a
conditional makes this automatic and is why the one-liner form is also correct.

**Termination.** A bounded `for` loop with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element (`n = 1`) | `[7]` → `0` | `range(1, 1)` mis-written as `range(n)` and then `nums[-1]` wraps to the last element, comparing an element with itself — or worse, `nums[0] > nums[-1]` on longer arrays | The loop starts at `i = 1` and simply does not execute; `total` stays `0` |
| Already non-decreasing | `[1,2,3,4]` → `0` | Forcing at least one operation, or adding `abs(diff)` instead of only descents | Ascents contribute nothing; the condition is one-sided |
| All values equal | `[4,4,4,4]` → `0` | Using `<=` in a way that pays for ties, e.g. treating "make strictly increasing" as the goal | The step is `nums[i-1] − nums[i] = 0`, so ties cost zero |
| Minimum-size violation | `[2,1]` → `1` | Off-by-one in the loop bound skipping the only pair | `i = 1` is the first and only iteration |
| Strictly decreasing | `[5,4,3,2,1]` → `4` | Charging the total fall `5 − 1 = 4` by comparing endpoints instead of adjacent pairs — coincidentally right here, wrong in general (`[1,5,1,5,1]` → 8, not 0) | Every adjacent pair is charged separately |
| Two identical deep drops | `[1,5,1,5,1]` → `8` | Assuming later drops are "already paid for" by earlier operations, or capping the answer at `max − min` | Each descent gets its own private pool of left-endpoint-`i` operations; the debts add |
| Descent at the very first or very last pair | `[4,1,2,3]` → `3`; `[1,2,3,1]` → `2` | A loop over `range(1, n-1)` that misses the last pair, or `range(0, n-1)` reading `nums[-1]` | The loop covers exactly `i ∈ [1, n-1]`, so both boundary pairs are examined once |
| Maximum constraints | `[10^9, 1, 10^9, 1, …]`, `n = 10^5` → `49 999 999 950 000` | 32-bit overflow (this is ~5 × 10¹³, about 23 000× the `int` limit) | Python ints are unbounded; in C++/Java accumulate into a `long long` / `long` |

---

# 14. Dry Run the Optimal Solution

`nums = [4, 2, 5, 3, 3, 1, 6]`, expected `6`.

| i | nums[i−1] | nums[i] | step | charged `max(0, prev − cur)` | total after |
| - | --------: | ------: | ---- | ---------------------------: | ----------: |
| 1 | 4 | 2 | down 2 | **2** | 2 |
| 2 | 2 | 5 | up 3 | 0 | 2 |
| 3 | 5 | 3 | down 2 | **2** | 4 |
| 4 | 3 | 3 | flat | 0 | 4 |
| 5 | 3 | 1 | down 2 | **2** | 6 |
| 6 | 1 | 6 | up 5 | 0 | 6 |

Answer `6`. Note that the *rises* (3 and 5) are never charged and never subtracted — the ledger
is one-sided.

The plan those three charges correspond to, applied as suffix lifts:

| Operation | Array after |
| --------- | ----------- |
| start | `[4, 2, 5, 3, 3, 1, 6]` |
| `x = 2` on `[1..6]` | `[4, 4, 7, 5, 5, 3, 8]` |
| `x = 2` on `[3..6]` | `[4, 4, 7, 7, 7, 5, 10]` |
| `x = 2` on `[5..6]` | `[4, 4, 7, 7, 7, 7, 12]` |

Total spent `2 + 2 + 2 = 6`, and the result is non-decreasing. Watch what each lift did to the
pairs *inside* the suffix: in the first operation, `5,3,3,1,6` became `7,5,5,3,8` — every internal
difference is identical, which is precisely why the later charges were still exactly 2 each and
not something else.

---

# 15. How I Would Explain This While Coding

> "Two things about the cost model do all the work. First, an operation's price is `x` no matter
> how wide the block is — so I should always extend a block to the end of the array; narrowing it
> buys me nothing. Second, only increases are allowed.
>
> Put those together and look at one place where the array steps down, say `nums[i-1] > nums[i]`.
> An operation that covers both of those indices leaves their difference alone. One that covers
> the left but not the right makes the step *worse*. So the only operations that help are the ones
> that start exactly at `i`, and the total `x` of those has to be at least the size of the step.
> Different steps need operations with different left endpoints, so their costs can't overlap —
> that's a lower bound of 'sum of all the downward steps'.
>
> And I can hit it: for each downward step, one operation from `i` to the end of the array with
> `x` equal to the step. Lifting a whole suffix shifts both sides of every later pair by the same
> amount, so it doesn't disturb any other step. Lower bound and construction agree, so the answer
> is exactly the sum of the drops.
>
> That's a four-line scan: walk the adjacent pairs, add `nums[i-1] - nums[i]` whenever it's
> positive. O(n) time, O(1) space. One implementation note — I'm reading the original array and
> never writing to it, because the drops are properties of the original differences."

---

# 16. How I Should Code It in an Interview

1. Start `total = 0` and loop `for i in range(1, len(nums))`. Starting at `1` and indexing
   `i - 1` is safer than starting at `0` and indexing `i + 1`, because the latter needs
   `range(len(nums) - 1)` and that bound is the classic place to drop the final pair.
2. Compare with strict `<` (or use `max(prev - cur, 0)`), so ties cost nothing.
3. Accumulate `nums[i - 1] - nums[i]`. Say out loud that this is a **magnitude**, not a count.
4. Return `total`. Do not return the number of descents — that answers a different question
   (see section 20).
5. If asked, describe the operation plan (one suffix lift per descent) without building it; the
   problem only wants the number.

Order-of-operations traps, stated explicitly:

> **Never mutate `nums` while scanning.** The tempting "carry the running maximum" loop —
> `if nums[i] < nums[i-1]: total += nums[i-1] - nums[i]; nums[i] = nums[i-1]` — looks like the
> same thing and is not. On `[5,1,2,3]` it charges `4 + 3 + 2 = 9` instead of `4`, because after
> flattening index 1 up to 5 it sees phantom descents at indices 2 and 3. That mutation solves
> the *single-element-increment* problem, where you pay per element rather than per block. This
> is the single most likely way to get this problem wrong.
>
> **Read both values from the original array in the same iteration.** Caching `previous` in a
> variable is fine, but cache the *original* `nums[i]`, not a value you adjusted.
>
> **Charge every descent, not just the deepest one.** Shortcuts like "track the largest single
> drop" or "return `max(nums) − min(nums)`" both give 4 on `[1,5,1,5,1]`, where the answer is 8 —
> the two drops need operations with different left endpoints, so neither subsidises the other.
> (Within a single descending run the adjacent drops telescope, which is why such shortcuts look
> right on monotone inputs and fail on saw-tooth ones.)
>
> **Accumulate into a 64-bit integer** in any language that has fixed-width ints. `10^5` descents
> of nearly `10^9` each is about `5 × 10^{13}`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [3,3,2,1]
Expected: 2
Official example 1. Two adjacent descents of size 1 each, with a flat pair in front.
Catches charging for ties and catches comparing non-adjacent elements.
```

```text
nums = [5,1,2,3]
Expected: 4
Official example 2, and the single best test in the set. The "carry the running maximum
and rewrite nums[i]" mutation returns 9 here. Also catches anyone charging per element
instead of per block.
```

```text
nums = [7]
Expected: 0
Single element. Catches a loop written as range(len(nums)) with nums[i-1] wrapping to
nums[-1], and any code path that assumes at least one adjacent pair exists.
```

```text
nums = [1,5,1,5,1]
Expected: 8
Two identical deep drops. Catches the belief that a single big operation can settle both
(it cannot: they need different left endpoints), and catches capping the answer at
max - min, which would give 4.
```

```text
nums = [1,2,3,1]
Expected: 2
The only descent is the very last pair. Catches a loop bound of range(1, n-1) that drops
the final pair and returns 0.
```

```text
nums = [10**9, 1] * 50000   (n = 100000)
Expected: 49999999950000
Maximum constraints. Catches 32-bit overflow in Java/C++ and confirms the scan is linear
rather than quadratic.
```

---

# 18. Common Interview Mistakes

- **Solving "minimum number of operations" instead of "minimum total `x`."** The title invites
  it. The two answers differ: for `[1,5,1,5,1]` the minimum number of operations is 2 while the
  minimum total `x` is 8.
- **The running-maximum mutation.** Rewriting `nums[i] = nums[i-1]` after charging turns this
  into the per-element increment problem and inflates the answer (9 instead of 4 on `[5,1,2,3]`).
  This is the bug to check for first in anyone's code, including your own.
- **Missing that width is free**, and then trying to decide how far right each operation should
  reach — a search that does not exist, because the answer is always "as far as you like".
- **Believing later drops are subsidised by earlier operations.** They are not: an operation that
  helps descent `i` starts at `i`, and one that helps descent `k > i` starts at `k`; no rectangle
  has two left endpoints.
- **Comparing endpoints or run boundaries instead of adjacent pairs.** Coincidentally right on
  monotone inputs, badly wrong on saw-tooth ones.
- **32-bit overflow** in Java/C++. `int` fails on the maximal input by a factor of ~23 000.
- **Reaching for DP, binary search, or a segment tree.** The constraints (`n = 10^5`) look like
  they might want one, and none is needed. Overbuilding here reads as not having found the
  structure.
- **Confusing this with LC 665 (*Non-decreasing Array*, modify at most one element)** or with the
  "delete elements" variants. Different operation, different answer.
- **Presenting the formula with no proof.** `sum of the drops` matches both examples, so an
  interviewer will assume you pattern-matched unless you give the two-sided argument. The proof
  is what this problem is testing.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy by adjacent-difference accounting.** Rewrite the constraints in terms of consecutive
differences, notice the objective decomposes into one independent term per boundary, and charge
each boundary its forced minimum. Equivalently: a *difference array* view of a range-update
problem.

## What clues should make me think of it?

- The operation is a **range update whose cost does not scale with the range's width**. Free
  width means the right endpoint is not a decision, which collapses the search space
  dramatically. Whenever a cost model ignores a dimension, that dimension is not part of the
  answer.
- The goal is a conjunction of **local pairwise conditions** (`a[i] <= a[i+1]`), not a global one.
  Local conditions plus range updates almost always means "work with `a[i] − a[i−1]`".
- Only one direction of change is permitted, which makes each violation an **irreducible debt**
  rather than something that can be traded off.
- The answer's magnitude scales with the *values*, not with `n`, so it is a sum of gaps.
- Constraints allow only a linear pass, and there is no structure suggesting sorting or hashing.

## When should I NOT use this pattern?

- When the **cost depends on the width** (e.g. price `x · (r − l + 1)`). Then the right endpoint
  becomes a real decision and the problem turns into DP or a covering problem.
- When **both increase and decrease** operations exist. The debts stop being one-sided; you would
  balance rises against falls, and the answer becomes something like the larger of the two totals
  rather than a simple one-sided sum.
- When operations are **restricted in shape** — fixed-length windows, prefixes only, at most `k`
  operations. Any of those breaks the "one suffix lift per descent" construction and you have to
  re-derive.
- When the target condition is **global** (e.g. "the total must equal `T`", "the array must be a
  permutation"). Difference-array accounting only linearises local constraints.
- When you need the actual **sequence** of operations under a secondary objective (fewest
  operations *and* minimum cost) — then the construction matters, not just its price.

## Related pattern

**LC 1526, *Minimum Number of Increments on Subarrays to Form a Target Array*** is the same lemma
in its purest form: the number of unit-height range-increments needed to build a profile `d` from
zero is `d[0] + Σ max(0, d[i] − d[i-1])`, the sum of the profile's rises. This problem is that
lemma plus a minimisation over which profile to build. If you know 1526, the only new work here
is Wish 2.

The broader family is the **difference array / prefix-sum-of-updates (imos) technique**: range
add becomes point update on the difference array, and range queries become prefix sums. Any time
you see "add `x` to a range" you should at least try writing the problem in difference space
before reaching for a segment tree.

---

# 20. Interview Follow-Ups

**"What is the minimum *number* of operations, rather than the minimum total `x`?"**
Exactly the number of descents. Each descent needs at least one operation with left endpoint at
that index, and those are distinct operations; the suffix-lift construction uses exactly one per
descent. So change `total += nums[i-1] - nums[i]` to `total += 1`. Same scan.

**"What if every operation is forced to use `x = 1`?"**
The answer does not change. With unit heights, the number of operations equals the total height,
which is exactly the quantity we already minimised. This is also the cleanest way to see the
equivalence with LC 1526.

**"Make it strictly increasing instead of non-decreasing."**
Substitute `b[i] = nums[i] - i`. Then `final[i] > final[i-1]` for the original array is equivalent
to `b[i] + d[i] >= b[i-1] + d[i-1]`, i.e. `b` must become non-decreasing. Run the identical scan
on `b`. Note `b` can go negative even though `nums` cannot — the formula never cared about signs.

**"What if operations may only be applied to a prefix `[0..r]`?"**
Then it is impossible unless the array is already non-decreasing. To close a descent at `i` you
need an operation covering `i` but not `i-1`; a prefix starting at index 0 always covers `i-1`
whenever it covers `i`. Suffix-only, by contrast, changes nothing — our construction already uses
only suffixes.

**"Answer the same question for every subarray / support range queries."**
The cost decomposes per boundary, so define `drop[i] = max(0, nums[i-1] - nums[i])` for
`i >= 1` and build its prefix sums. The answer for `nums[l..r]` is
`prefix[r] - prefix[l]` — O(n) preprocessing, O(1) per query. This is a good demonstration that
you understood the decomposition rather than the formula.

**"What if you may also decrease a subarray, at cost `|x|`?"**
Now debts are two-sided and the suffix-lift argument no longer gives a matching bound — you can
also pay to push the left side down. I would not guess a closed form here; I would set up the
difference-array LP the same way (`Σ max(0, r_i)` becomes `Σ |r_i|`-flavoured) and re-derive the
bound before claiming an answer.

**"Can you also output an optimal plan, not just its cost?"**
Yes, in O(n) alongside the scan: emit `(i, n-1, nums[i-1] - nums[i])` at each descent. That is at
most `n - 1` operations, which is also the minimum possible number.

---

# 21. Alternative Optimal Approach

**Build the lift profile explicitly, then price it.** Same O(n)/O(1) cost, different derivation —
and the one that generalises to "reach this specific target array".

Instead of charging descents, decide *where every element must end up* and then apply the
rise-sum lemma to the resulting lift profile. The natural target is the running prefix maximum,
which is the smallest non-decreasing array that dominates `nums` pointwise. Its lift profile is
`lift[i] = prefix_max(i) − nums[i]`, and its price is the sum of that profile's rises.

```python
from typing import List


class Solution:
    def minOperations(self, nums: List[int]) -> int:
        # Lift every element up to the running maximum, then pay for each rise of that
        # lift profile - the general "cost of a delta profile" formula.
        running_max = nums[0]
        previous_lift = 0
        total = 0

        for value in nums:
            running_max = max(running_max, value)
            lift = running_max - value
            if lift > previous_lift:
                total += lift - previous_lift
            previous_lift = lift

        return total
```

- Time **O(n)**, space **O(1)** — identical to the main solution.
- It returns the same number, and the reason is a two-case check. If `nums[i] >= prefix_max(i-1)`
  then the prefix max moves to `nums[i]`, so `lift[i] = 0` and there is no rise, matching the fact
  that there is no descent at `i`. If `nums[i] < prefix_max(i-1)` then the prefix max is unchanged
  and `lift[i] − lift[i-1] = nums[i-1] − nums[i]` — the signed step at `i` — so it is charged
  exactly when that step is a descent, and for exactly the descent's size. Every index therefore
  contributes the same amount under both formulas.

Why the descent scan is still the better interview answer: it is shorter, needs no auxiliary
concept, and its correctness argument (disjoint left-endpoint pools) is the one you can say in a
sentence. Learn this version anyway, because when the problem becomes "transform `nums` into a
*given* array `target` with these operations", the descent shortcut evaporates and the rise-sum
formula on `target − nums` is the whole answer.

There is no fundamentally different algorithm worth learning here — no DP, no binary search, no
data structure beats a single scan when the objective already decomposes into independent
per-boundary terms.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Greedy adjacent-difference accounting / difference array on a range-update problem
**Brute Force:** Dijkstra over array states, edges = every `(l, r, x)` operation
**Brute Time:** `O(V^n · poly(n))` — exponential; the state space is every reachable array
**Bottleneck:** The search re-explores operation order, right endpoints, and rectangle splitting,
none of which affect cost or outcome
**Key Insight:** Cost is `x` regardless of width, so only an operation's **left endpoint**
matters; a descent at `i` can only be closed by operations starting at `i`, and those pools are
disjoint across descents — so the descents' costs add and are individually forced
**Optimal Algorithm:** One pass over adjacent pairs; `total += nums[i-1] - nums[i]` whenever it
is positive
**Optimal Time:** O(n)
**Optimal Space:** O(1) (but a 64-bit accumulator outside Python — the answer reaches ~5 × 10¹³)
**Invariant:** After examining index `i`, `total` is the exact minimum cost for `nums[0..i]`;
suffix lifts leave every later adjacent difference untouched, so debts never interact
**Main Edge Case:** `n = 1` → `0`; and `[1,5,1,5,1]` → `8`, proving two identical drops are paid
twice
**Main Coding Trap:** Do **not** rewrite `nums[i] = nums[i-1]` as you scan — that carries the
running maximum forward and returns 9 instead of 4 on `[5,1,2,3]`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, `.java`,
`.cpp` or notebook files. A search by problem title, LeetCode slug
(`minimum-operations-to-make-array-non-decreasing`), problem number (3914) and normalised
filename found nothing, so there is no prior implementation to audit.

If code turns up later, the four checks are: (a) does it read `nums` without mutating it — run
`[5,1,2,3]` and confirm the answer is `4`, not `9`, which is the running-maximum bug; (b) does it
sum *magnitudes* rather than *count* descents — run `[1,5,1,5,1]` and expect `8`, not `2`;
(c) does the loop cover every adjacent pair including the last — run `[1,2,3,1]` and expect `2`;
and (d) in a fixed-width language, is the accumulator 64-bit — run `[10^9, 1] * 50000` and expect
`49 999 999 950 000`. A differential test against an O(n²) "patch the leftmost violation by
lifting the whole suffix, then rescan" simulation on a few thousand random small arrays covers
the rest.

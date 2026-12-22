# Candy

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/candy
**Topics:** Array, Greedy
**Main Pattern:** Two-pass directional constraint propagation (left-to-right, then right-to-left, taking the max)
**CSV Position:** 163
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

`n` children stand in a line with given ratings. Hand out candies so that:

- every child gets **at least one** candy, and
- a child whose rating is **strictly higher than an adjacent neighbour's** gets **strictly more**
  candies than that neighbour.

Return the **minimum total** number of candies.

The wording hides a lot, so write the rules as inequalities before doing anything else. Let
`c[i]` be the candies given to child `i` and `r[i]` its rating:

```
c[i] >= 1                          for every i
c[i] > c[i-1]                      whenever r[i] > r[i-1]
c[i] > c[i+1]                      whenever r[i] > r[i+1]
```

Three things become obvious once it is written that way, and all three are load-bearing:

- **The rule fires only in one direction.** There is no rule saying "a lower-rated child gets
  fewer candies" as a separate constraint — that is already the same constraint written from the
  other child's point of view. And there is nothing at all forcing a *lower*-rated child to be
  strictly below; only the higher child's constraint applies.
- **Equal adjacent ratings impose nothing whatsoever.** Not "equal candies", not "different
  candies" — nothing. LeetCode's example 2 exists precisely to make this unmissable:
  `[1,2,2] → 4` via `[1,2,1]`, where the third child gets *fewer* candies than the second
  despite matching its rating.
- **Every constraint is a lower bound.** `c[i] >= 1` and `c[i] >= c[j] + 1`. There is no upper
  bound anywhere. That structural fact is what makes this solvable greedily, and section 12
  turns it into a minimality proof.

Constraints: `1 <= n <= 5 * 10^4`, `0 <= r[i] <= 5 * 10^4`.

What makes it hard: the constraints chain in **both directions**, and they interact. A child in
the middle of the line can be forced upward by a long climb behind it *and* by a long descent in
front of it, and those two pressures are computed by scans that run in opposite directions.
Getting one direction and missing the other is the standard wrong answer.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the rules as the three inequalities above. Say "every constraint is a lower bound"
   out loud — it is the observation the whole solution rests on.
2. Confirm the tie rule against example 2, since misreading it changes every answer.
3. Give a two-element example showing the constraint is two-directional.
4. Name the baseline: start everyone at 1 and repair violations until nothing changes.
5. Then say what is wrong with it — not "it's slow", but *why* it is slow.

Something you could actually say:

> "Let me write the rules down as inequalities: everyone gets at least 1; if my rating beats my
> left neighbour's I need strictly more than them; if it beats my right neighbour's, strictly
> more than them. Equal ratings constrain nothing — example 2 confirms that, `[1,2,2]` costs 4
> with `[1,2,1]`.
>
> Notice every constraint is of the form 'this value must be at least something'. There's no
> upper bound anywhere, so there should be a single assignment that's simultaneously the smallest
> possible at *every* position — and that assignment automatically has the smallest sum. So I
> don't need any optimisation machinery, I just need each child's minimum forced value.
>
> The obvious baseline: give everyone 1, sweep the line fixing violations by bumping the offender
> to one more than its neighbour, repeat until a sweep changes nothing. That's clearly correct
> but on `[5,4,3,2,1]` the value at index 0 only creeps up by 1 per sweep, so it takes n sweeps
> of n work each — quadratic, and n is 5 × 10⁴.
>
> The reason it's slow is that information flows in two directions and any one scan order fights
> one of them. So: two scans. One left to right handles every 'higher than my left neighbour'
> constraint in a single step each, one right to left handles the mirrored ones, and I take the
> max at each position because both are lower bounds."

---

# 3. Clarifying Questions

- **Do you want the total only, or the actual distribution?** It matters: the two-pass solution
  hands you the distribution for free, whereas the O(1)-space variant in section 21 can only
  produce the total. Asking decides which one is even eligible.
- **Are children only constrained against their immediate left and right neighbours?**
  "Neighbors" is plural in the statement, so it is worth five seconds to confirm it means the two
  adjacent positions and not, say, everyone within some window.
- **Is there a memory budget?** `O(n)` for the candy array is 50,000 integers — nothing — but if
  the interviewer wants `O(1)` extra space, that is a different (and much trickier) algorithm.
- **Should I worry about the return type's width?** Worth raising rather than asking: the maximum
  possible answer is `n(n+1)/2 = 1,250,025,000` for a strictly monotone rating array. That fits
  in a signed 32-bit integer, but with a margin of only 1.72×. In Python it is a non-issue; in
  Java or C++ it is exactly the kind of thing worth saying you checked.
- **Is `n = 0` possible?** The constraints say `n >= 1`, but confirming what to return for an
  empty line costs nothing and prevents an argument later.

Do **not** ask "do equal ratings need equal candies" as though it were unresolved — example 2
answers it. Instead state your reading and point at the example.

**Which constraints actually decide the algorithm:** `n <= 5 * 10^4` puts `O(n²)` at
`2.5 * 10^9` operations — dead in any language, catastrophically so in Python. So the target is
`O(n)` or `O(n log n)`, and since the problem has no sorting or searching in it, `O(n)` with a
constant number of passes is the shape to aim for. The rating *values* (`0..5*10^4`) turn out to
be irrelevant: the algorithm only ever compares adjacent ratings, never uses their magnitudes.
Replace the ratings with any strictly-monotone transform of themselves and the answer is
unchanged — the input is really a string over `{up, down, flat}`.

---

# 4. What Should I Notice?

### Every constraint is a lower bound, and there are no upper bounds

This is the single most important structural fact. A system of constraints of the form
`x_i >= 1` and `x_i >= x_j + 1` always has a **unique pointwise-minimal solution** — an
assignment that is simultaneously as small as possible at every index. And a pointwise-minimal
solution obviously minimises the sum, so "minimise the total" collapses into "compute each
child's forced minimum". No exchange argument, no proof that a greedy choice is safe, no search
over distributions. That reframing is what turns a HARD-tagged problem into two `for` loops.

### The constraints chain, so a child's value depends on a whole run

`c[i] > c[i-1]` is not a local nudge. If the ratings climb for five children in a row, the fifth
is forced to at least 5, because each step forces at least one more candy than the last and
candy counts are integers. Concretely, define

- `L[i]` = length of the maximal **strictly increasing** run of ratings **ending** at `i`;
- `R[i]` = length of the maximal **strictly decreasing** run of ratings **starting** at `i`.

Then `c[i] >= L[i]` and `c[i] >= R[i]` for any valid assignment. Those two quantities are the
entire content of the problem.

### The two pressures come from opposite directions

`L` is computable in a single left-to-right scan; `R` in a single right-to-left scan. Neither
scan can compute the other, and neither alone is sufficient: on `[3,2,1]` the left-to-right pass
produces `[1,1,1]` (sum 3), while the answer is `[3,2,1]` (sum 6). This directional split is the
whole reason there are two passes rather than one.

### Equal ratings break both chains

A tie resets `L` and `R` to 1, because neither `r[i] > r[i-1]` nor `r[i] > r[i+1]` fires. That
is exactly what makes `[1,2,2]` cost 4 rather than 6, and it is why a `>=` comparison in either
pass is a real bug rather than a stylistic choice — `>=` in the left pass turns `[1,2,2]` into
`[1,2,3]` and reports 6.

### `n <= 5 * 10^4`

Rules out anything quadratic. Combined with "no sorting or searching in sight", the answer
should be a constant number of linear scans.

### Only adjacent comparisons matter

The rating values never appear in an arithmetic expression — only in comparisons `r[i] > r[i±1]`.
So the algorithm is invariant to any order-preserving relabelling of the ratings, and no
bucketing, counting, or coordinate-compression trick can help.

---

# 5. Brute-Force Approach

## Intuition

Every constraint is a lower bound, so start at the smallest vector that satisfies the
"at least one candy" rule — all ones — and repair violations one at a time, always raising the
offender to the smallest value that fixes the specific violation. Never lower anyone. Repeat
full sweeps until a whole sweep changes nothing; at that point every constraint holds.

This is a least-fixpoint computation, and it is worth recognising as such: because we only ever
raise a value to exactly what a violated constraint demands, and we start below every feasible
assignment, we can never overshoot the pointwise minimum.

## Algorithm

1. `candies = [1] * n`.
2. Repeat:
3. &nbsp;&nbsp;Set `changed = False`.
4. &nbsp;&nbsp;For each `i` from `0` to `n-1`:
5. &nbsp;&nbsp;&nbsp;&nbsp;If `i > 0`, `r[i] > r[i-1]` and `candies[i] <= candies[i-1]`, set
   `candies[i] = candies[i-1] + 1` and `changed = True`.
6. &nbsp;&nbsp;&nbsp;&nbsp;If `i+1 < n`, `r[i] > r[i+1]` and `candies[i] <= candies[i+1]`, set
   `candies[i] = candies[i+1] + 1` and `changed = True`.
7. &nbsp;&nbsp;Until `changed` is `False`.
8. Return `sum(candies)`.

## Python Code

```python
from typing import List


class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        candies = [1] * n  # start from the smallest value every child is allowed

        changed = True
        while changed:
            changed = False
            for i in range(n):
                # Repair a violation by raising this child to the smallest value
                # that fixes it. Never lower anybody.
                if i > 0 and ratings[i] > ratings[i - 1] and candies[i] <= candies[i - 1]:
                    candies[i] = candies[i - 1] + 1
                    changed = True
                if i + 1 < n and ratings[i] > ratings[i + 1] and candies[i] <= candies[i + 1]:
                    candies[i] = candies[i + 1] + 1
                    changed = True

        return sum(candies)
```

## Time Complexity

Each sweep is `O(n)`: a fixed amount of work per child. The question is how many sweeps.

A sweep propagates a constraint chain **one step per sweep in the direction opposite to the
scan**. The scan runs left to right, so "higher than my left neighbour" chains resolve entirely
within one sweep, but "higher than my right neighbour" chains — which flow right to left —
advance by exactly one position per sweep. The number of sweeps is therefore bounded by the
longest such chain, which is at most `n`. That gives **O(n²)**.

And `n` sweeps really is attained. On a strictly decreasing array the value at index 0 climbs by
exactly 1 per sweep. Measured directly:

| `n` (strictly decreasing) | sweeps until stable | element visits |
| ------------------------: | ------------------: | -------------: |
| 50 | 50 | 2,500 |
| 100 | 100 | 10,000 |
| 200 | 200 | 40,000 |
| 400 | 400 | 160,000 |

Exactly `n` sweeps, every time. So this is `Θ(n²)`, not merely `O(n²)`.

## Space Complexity

**O(n)** for the candy array. No recursion.

## Why This Approach Is Too Slow / Not Ideal

At `n = 5 * 10^4` this is `2.5 * 10^9` element visits — minutes in Python, and a guaranteed TLE.

The waste is very specific, and naming it correctly is what leads to the fix. Watch
`[5,4,3,2,1]`:

| after sweep | candies |
| ----------: | ------- |
| 1 | `[2, 2, 2, 2, 1]` |
| 2 | `[3, 3, 3, 2, 1]` |
| 3 | `[4, 4, 3, 2, 1]` |
| 4 | `[5, 4, 3, 2, 1]` |
| 5 | no change — stop |

Each sweep reads all `n` children in order to move the descent constraint **one position
leftward**. The scan is walking left to right while the information it is propagating needs to
travel right to left, so every sweep undoes almost none of the remaining work. We are running a
breadth-first propagation one layer at a time, paying a full `O(n)` scan per layer, when the
layers are just positions along a line we could have walked directly.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every sweep re-examines all `n` children, but a sweep only makes progress on constraints whose
chains run *with* its scan direction. On `[5,4,3,2,1]` sweep 3 changes exactly two entries out
of five and re-reads all five. On a length-50,000 descent, sweep 17,000 changes one entry and
re-reads 50,000.

Put precisely: the fixpoint loop recomputes the *same* propagation, from scratch, once per
layer, because it has no memory of which constraints are already settled and no way to visit
positions in dependency order.

## What information do I wish I had?

> "For each child, I wish I already knew the smallest value the constraints on its **left** force,
> and the smallest value the constraints on its **right** force — each computed directly, not by
> iterating to a fixpoint."

Give those two quantities names and they turn out to have closed forms:

- `L[i]` = the smallest value the left-side constraints force
        = the length of the maximal strictly increasing rating run ending at `i`.
  *Why:* if `r[i] > r[i-1]` then any valid `c` has `c[i] > c[i-1]`, and since these are integers,
  `c[i] >= c[i-1] + 1`. Chain that back along the run until it breaks (a tie or a drop), where
  the only remaining bound is `>= 1`. A run of length `k` forces `1, 2, ..., k`.
- `R[i]` = the smallest value the right-side constraints force
        = the length of the maximal strictly decreasing rating run starting at `i`.
  Same argument, mirrored.

Both are lower bounds on `c[i]` for *any* valid assignment, so `c[i] >= max(L[i], R[i])`.

## What data structure or technique provides that?

No data structure — a **change of traversal order**. The reason the fixpoint loop is slow is that
it scans in one direction while information flows in two. So scan in each direction once, in the
direction its own information flows:

- **Left to right**, `L[i] = L[i-1] + 1` if `r[i] > r[i-1]`, else `1`. Each child's left-bound is
  final the moment it is written, because the value it depends on (`L[i-1]`) was finalised on the
  previous step. One pass, no iteration.
- **Right to left**, `R[i] = R[i+1] + 1` if `r[i] > r[i+1]`, else `1`. Same argument mirrored.

Then combine with `max`. The `max` is not a heuristic: both `L[i]` and `R[i]` are *lower bounds*,
so their maximum is the smallest value that could possibly satisfy both, and section 12 proves
that taking the maximum everywhere actually **is** feasible — the two bounds never conflict.

Why does taking the max not break the left constraints that pass 1 just established? That is the
one genuinely non-obvious step, and it has a clean answer: at any position where the right pass
raises a value, the *neighbour* it is being raised above provably has `L = 1` there. Section 12
does it properly.

The implementation folds `L` and `R` into one array to avoid allocating twice: pass 1 writes `L`
in place, pass 2 overwrites each entry with `max(L[i], candies[i+1] + 1)`. Section 12 proves that
in-place form equals `max(L[i], R[i])`.

## What complexity does that remove?

The entire outer `while changed` loop. `n` sweeps become 2 passes:

**Θ(n²) → Θ(n)**, with space unchanged at `O(n)` (and section 21 takes it to `O(1)` if you only
need the total). At `n = 5 * 10^4` that is `2.5 * 10^9` element visits reduced to about
`1.5 * 10^5` — measured at 6–11 milliseconds for the full-size cases, against minutes for the
fixpoint.

The deeper reason this works, worth saying if you have time: the constraint system is a set of
**difference constraints** on a path graph, whose pointwise-minimal solution is the longest path
in the constraint DAG. Here the constraint edges are `i-1 → i` (when `r[i] > r[i-1]`) and
`i+1 → i` (when `r[i] > r[i+1]`), and no path can ever change direction — going `i → i+1` needs
`r[i+1] > r[i]` and coming back `i+1 → i` needs `r[i] > r[i+1]`. So every path is monotone in
index, the longest path to `i` is `max(L[i], R[i])`, and one scan per direction finds them all.
That is why two passes suffice here and would not for a general constraint graph.

---

# 7. Optimal Approach

## Core Idea

Two linear passes over one array, both starting from the floor of 1 candy each:

1. **Left to right:** if child `i` outranks child `i-1`, give it one more candy than `i-1` has.
   This settles every "higher than my left neighbour" constraint exactly.
2. **Right to left:** if child `i` outranks child `i+1`, raise it to `max(current, candies[i+1] + 1)`.
   The `max` protects whatever the first pass established.

Sum the array.

## Why This Works

Pass 1 produces exactly `L`. Pass 2 turns each entry into exactly `max(L[i], R[i])` (proved in
section 12, including the in-place subtlety). That value is:

- **a lower bound** for every valid assignment, because both `L[i]` and `R[i]` are forced; and
- **itself valid**, because at every position where one bound is active, the neighbouring
  position's competing bound is provably 1 and cannot interfere.

An assignment that is a lower bound for all valid assignments *and* is itself valid is the unique
pointwise minimum — so it minimises every entry at once, and therefore minimises the sum.

## Invariant

- **After pass 1** (and for the duration of pass 2's read of `candies[i+1]` before writing
  `candies[i]`): `candies[i] == L[i]` for every index pass 2 has not yet reached.
- **After pass 2 has processed index `i`**: `candies[i] == max(L[i], R[i])`, the pointwise minimum
  valid value for child `i`.
- **At all times**: `candies[i] >= 1`, since the array starts at all ones and the passes only ever
  raise values.

The second invariant is what pass 2's descending loop order buys: when it writes `candies[i]` it
reads `candies[i+1]`, which is already final. Running pass 2 in the other direction would read a
value that has not been finalised, and the whole thing collapses.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(ratings)` and allocate `candies = [1] * n` — the floor everybody is entitled to.
2. **Pass 1**, for `i` from `1` to `n-1` ascending:
3. &nbsp;&nbsp;If `ratings[i] > ratings[i-1]`, set `candies[i] = candies[i-1] + 1`.
   (A plain assignment is correct here: `candies[i]` is still 1 and `candies[i-1]` is already
   final, so the assignment *is* the max.)
4. **Pass 2**, for `i` from `n-2` down to `0` inclusive:
5. &nbsp;&nbsp;If `ratings[i] > ratings[i+1]`, set `candies[i] = max(candies[i], candies[i+1] + 1)`.
   (Here the `max` is mandatory — `candies[i]` may already hold a larger value from pass 1.)
6. Return `sum(candies)`.

Three details that decide whether this works:

- Pass 2 must run **right to left**. Left to right would read a `candies[i+1]` that pass 2 has
  not yet updated.
- Pass 2's range must include index 0: `range(n-2, -1, -1)`. Writing `range(n-2, 0, -1)` silently
  drops the first child.
- Both comparisons are strict `>`. Using `>=` forces plateaus to climb and inflates the answer.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        candies = [1] * n  # the "at least one candy" floor

        # Left to right: satisfy every "higher than my left neighbour" rule.
        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                candies[i] = candies[i - 1] + 1

        # Right to left: satisfy the mirrored rule without breaking the first pass.
        for i in range(n - 2, -1, -1):
            if ratings[i] > ratings[i + 1]:
                candies[i] = max(candies[i], candies[i + 1] + 1)

        return sum(candies)
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Three linear traversals: pass 1 runs `n-1` iterations, pass 2 runs `n-1` iterations,
and `sum` reads `n` entries. Each loop body is one comparison plus at most one addition and one
store — no nested loops, no repeated scanning, and crucially **no fixpoint iteration**, because
each pass visits indices in exactly the order its own dependency chain runs, so every value is
final the moment it is written.

Total element visits: `3n - 2`, i.e. about `1.5 * 10^5` at the maximum `n = 5 * 10^4`, measured
at 6–11 ms for the full-size inputs including the all-equal, strictly-increasing,
strictly-decreasing and random cases. The runtime is input-independent: there is no early exit
and no data-dependent branching that changes the iteration count.

## Space Complexity

**O(n)** auxiliary for the `candies` array — 50,000 integers at the maximum, a few hundred
kilobytes. Nothing recursive.

This is *not* forced. Section 21 computes the same total in **O(1)** extra space with a single
pass, at the cost of much subtler code and the loss of the actual distribution. The `O(n)` array
is what you pay to be able to state the invariant simply, debug it by printing, and hand back the
per-child allocation if asked.

---

# 11. Why Is This Optimal?

**Time: yes, up to a constant factor.** Any correct algorithm must read every rating. Suppose one
were skipped, say `r[k]`; an adversary could change it from equal-to-its-neighbours to
greater-than-both, which changes the required total (that child would be forced from 1 to 2), and
the algorithm could not have noticed. So `Ω(n)` reads are necessary, and this algorithm is `O(n)`.
The constant — three passes — could be reduced to one (section 21) but not below one.

**Space: no, and honestly so.** `O(1)` extra space is achievable while keeping `O(n)` time. The
two-pass version is the *interview-optimal* answer rather than the resource-optimal one: it is
what you should write first, and the `O(1)` version is what you produce when asked for it.

**The minimum is well-defined and reached**, which is a stronger claim than "we found a good
answer". Section 12 shows the computed assignment is the pointwise minimum over all feasible
assignments — every child gets the smallest number of candies any valid distribution could give
them. There is no distribution with a smaller total, and there is not even a distribution smaller
at any single position.

---

# 12. Correctness Reasoning

Write `r` for `ratings` and let the algorithm's final array be `C`. Define the two run lengths
formally:

```
L[0]   = 1        L[i] = L[i-1] + 1  if r[i] > r[i-1],  else 1     (i = 1 .. n-1)
R[n-1] = 1        R[i] = R[i+1] + 1  if r[i] > r[i+1],  else 1     (i = n-2 .. 0)
```

Both are at least 1 by construction.

### Step 1 — pass 1 computes `L`

Immediate induction on `i`. `candies[0]` is never written and stays 1 = `L[0]`. For `i >= 1`, if
`r[i] > r[i-1]` the loop writes `candies[i-1] + 1`, and `candies[i-1]` already equals `L[i-1]` by
hypothesis (pass 1 goes left to right and never revisits), giving `L[i-1] + 1 = L[i]`. Otherwise
`candies[i]` is untouched at 1 = `L[i]`.

### Step 2 — the in-place pass 2 computes `C[i] = max(L[i], R[i])`

This is the step that is usually asserted rather than proved, and it is the only subtle part:
pass 2 reads `C[i+1]` (already updated) rather than `L[i+1]`, so it is not *obviously* computing
`max(L[i], R[i])`. Downward induction on `i`.

**Base `i = n-1`.** Pass 2 never touches the last index, so `C[n-1] = L[n-1]`. And `R[n-1] = 1 <=
L[n-1]`, so `max(L[n-1], R[n-1]) = L[n-1] = C[n-1]`. ✓

**Step.** Assume `C[i+1] = max(L[i+1], R[i+1])`.

*Case `r[i] <= r[i+1]`.* The `if` does not fire, so `C[i] = L[i]`. Also `R[i] = 1` by definition,
and `L[i] >= 1`, so `max(L[i], R[i]) = L[i] = C[i]`. ✓

*Case `r[i] > r[i+1]`.* The `if` fires, so
```
C[i] = max(L[i], C[i+1] + 1)
     = max(L[i], max(L[i+1], R[i+1]) + 1)
     = max(L[i], L[i+1] + 1, R[i+1] + 1)
```
Now use the case hypothesis twice. Because `r[i+1] < r[i]`, pass 1's condition at index `i+1`
fails, so **`L[i+1] = 1`** and the middle term is exactly 2. And `R[i] = R[i+1] + 1 >= 2` because
`R[i+1] >= 1`. So the middle term `2` is `<= R[i]` and is dominated by the third term. Hence
```
C[i] = max(L[i], R[i+1] + 1) = max(L[i], R[i])   ✓
```

So the in-place two-pass really does produce `max(L, R)` — the extra information leaking in
through `C[i+1]` is always dominated and never inflates the result.

### Step 3 — `C` satisfies every constraint

This is the part the problem actually asks about: pass 2 raises values, so does it break what
pass 1 established? No — and the proofs of the two directions are mirror images.

**(a) `C[i] >= 1` for all `i`.** `C[i] >= L[i] >= 1`. ✓

**(b) If `r[i] > r[i-1]` then `C[i] > C[i-1]`.** Since `r[i] > r[i-1]`:
- pass 1 gives `L[i] = L[i-1] + 1`;
- and `R[i-1] = 1`, because `R[i-1] > 1` would require `r[i-1] > r[i]`, contradicting `r[i] > r[i-1]`.

Therefore `C[i-1] = max(L[i-1], R[i-1]) = max(L[i-1], 1) = L[i-1]`, and
`C[i] >= L[i] = L[i-1] + 1 > L[i-1] = C[i-1]`. ✓

**(c) If `r[i] > r[i+1]` then `C[i] > C[i+1]`.** Since `r[i] > r[i+1]`:
- `R[i] = R[i+1] + 1`;
- and `L[i+1] = 1`, because `L[i+1] > 1` would require `r[i+1] > r[i]`.

Therefore `C[i+1] = max(L[i+1], R[i+1]) = max(1, R[i+1]) = R[i+1]`, and
`C[i] >= R[i] = R[i+1] + 1 > R[i+1] = C[i+1]`. ✓

The symmetry is the point: **whenever one bound is the active one at a position, the competing
bound at the neighbour is provably 1**, so the `max` can never be the thing that breaks the other
direction's constraint. That is why two independent passes combined with `max` work at all, and
it is exactly the question a good interviewer asks.

### Step 4 — `C` is the pointwise minimum, hence the sum is minimal

Let `A` be *any* feasible assignment.

`A[i] >= L[i]`: induct along the increasing run. If `L[i] = 1`, this is just `A[i] >= 1`. If
`L[i] = L[i-1] + 1` then `r[i] > r[i-1]`, so feasibility gives `A[i] > A[i-1] >= L[i-1]`; since
candies are integers, `A[i] >= L[i-1] + 1 = L[i]`.

`A[i] >= R[i]`: identical argument along the decreasing run to the right.

Hence `A[i] >= max(L[i], R[i]) = C[i]` for every `i`. Combined with step 3 (`C` is itself
feasible), `C` is the unique pointwise-minimal feasible assignment, and therefore
`sum(A) >= sum(C)` for every feasible `A`. The returned total is the minimum. ∎

Note this is stronger than sum-minimality and is what justifies calling the greedy correct
without any exchange argument: there is no trade-off to make, because one assignment is
simultaneously best everywhere.

### Termination

Both loops are bounded `range`s with no back-jumps; the algorithm always performs exactly
`3n - 2` element visits.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single child | `[5]` → `1` | Loops written as `range(1, n)` and `range(n-2, -1, -1)` producing negative or reversed ranges | With `n = 1` both ranges are empty; `sum([1]) = 1` |
| Two children, descending | `[2, 1]` → `3` | Pass 2 written as `range(n-2, 0, -1)`, which is empty and skips index 0; answer becomes 2 | The stop value is `-1`, so index 0 is included |
| All ratings equal | `[7] * 50` → `50` | Using `>=` in either pass, forcing a plateau to climb; `[1,2,2]` becomes 6 instead of 4 | Neither strict `>` fires, so everyone keeps the floor of 1 |
| Strictly decreasing | `[10,9,...,1]` → `55` | Running only the left-to-right pass, which yields `[1]*10` = 10 | Pass 2 rebuilds the descent from the right end |
| Tall climb, short descent | `[1,2,3,4,3]` → `11` | Pass 2 using a plain assignment instead of `max`: gives `[1,2,3,2,1]` = 9, which is not even feasible (`c[3]=2` must exceed `c[2]=3`) | `max(candies[i], candies[i+1]+1)` keeps the 4 that pass 1 earned |
| Peak with a long descent | `[1,2,3,2,1,0]` → `13` | Assuming the peak's pass-1 value is always enough | `max` picks `R = 4` at the peak, over `L = 3`; final `[1,2,4,3,2,1]` |
| Plateau splitting two runs | `[1,3,3,3,1]` → `7` | Chaining across the tie, e.g. giving `[1,2,3,4,1]` | Ties reset both runs, giving `[1,2,1,2,1]` |
| Zero ratings | `[0,1,0]` → `4` | Treating `0` as "no rating" or a sentinel; assuming ratings are positive | Ratings are only ever compared; `0` is an ordinary value |
| Maximum size, monotone | `n = 5*10^4` strictly increasing → `1,250,025,000` | TLE from the fixpoint brute force; int32 overflow in Java/C++ (it fits, with only 1.72× headroom) | Two `O(n)` passes finish in about 6 ms; Python integers are unbounded |

---

# 14. Dry Run the Optimal Solution

`ratings = [1, 2, 3, 2, 1, 0]` — a climb into a peak, then a long descent. Answer: **13**.

| step | test | action | `candies` |
| ---- | ---- | ------ | --------- |
| init | — | floor of one each | `[1, 1, 1, 1, 1, 1]` |
| L, i=1 | `r[1]=2 > r[0]=1` ✓ | `candies[1] = candies[0]+1 = 2` | `[1, 2, 1, 1, 1, 1]` |
| L, i=2 | `r[2]=3 > r[1]=2` ✓ | `candies[2] = candies[1]+1 = 3` | `[1, 2, 3, 1, 1, 1]` |
| L, i=3 | `r[3]=2 > r[2]=3` ✗ | — | `[1, 2, 3, 1, 1, 1]` |
| L, i=4 | `r[4]=1 > r[3]=2` ✗ | — | `[1, 2, 3, 1, 1, 1]` |
| L, i=5 | `r[5]=0 > r[4]=1` ✗ | — | `[1, 2, 3, 1, 1, 1]` |
| R, i=4 | `r[4]=1 > r[5]=0` ✓ | `max(1, 1+1) = 2` | `[1, 2, 3, 1, 2, 1]` |
| R, i=3 | `r[3]=2 > r[4]=1` ✓ | `max(1, 2+1) = 3` | `[1, 2, 3, 3, 2, 1]` |
| R, i=2 | `r[2]=3 > r[3]=2` ✓ | `max(3, 3+1) = 4` ← **the peak is raised** | `[1, 2, 4, 3, 2, 1]` |
| R, i=1 | `r[1]=2 > r[2]=3` ✗ | — | `[1, 2, 4, 3, 2, 1]` |
| R, i=0 | `r[0]=1 > r[1]=2` ✗ | — | `[1, 2, 4, 3, 2, 1]` |
| sum | — | `1+2+4+3+2+1` | **13** |

The row at `R, i=2` is the whole problem in one line. Pass 1 gave the peak 3, which is the most
the climb behind it demands; the descent in front of it demands 4. `max` takes 4, and the `L`
value of the child to the left (2) is untouched, so `4 > 2` still holds — exactly what step 3(b)
of section 12 proves in general.

Compare the wrong variant: a plain assignment at `R, i=2` would write `candies[3] + 1 = 4` here
too, so this input does *not* expose that bug. `[1,2,3,4,3]` does: there pass 1 gives the peak 4
and pass 2 would overwrite it with 2. That is why both inputs are in the test list.

---

# 15. How I Would Explain This While Coding

> "I'll write the rules as inequalities first: everyone at least 1, and strictly more than a
> neighbour I outrank — on either side. Every constraint is a lower bound, no upper bounds
> anywhere, which means there's a single assignment that's smallest at every position at once, and
> that one automatically has the smallest sum. So I just need each child's forced minimum.
>
> The forced minimum from the left is the length of the increasing run ending at me — if the
> ratings climb five in a row, the fifth child needs at least 5 because each step forces one more
> and these are integers. The forced minimum from the right is the length of the decreasing run
> starting at me. Each child needs the max of those two.
>
> Those two quantities are computed by scans in opposite directions, and that's the whole reason
> the naive 'keep fixing violations until nothing changes' approach is quadratic — it scans one
> way while half the information flows the other way. On `[5,4,3,2,1]` it takes n sweeps.
>
> So: array of ones. Left to right, if I outrank my left neighbour I take one more than them —
> plain assignment is fine because my value is still 1 at that point. Right to left, if I outrank
> my right neighbour I take `max(what I have, their count + 1)` — and the `max` is essential here,
> otherwise I'd overwrite a peak the first pass legitimately raised. `[1,2,3,4,3]` catches that:
> without the max you get 9 instead of 11, and the result isn't even a valid distribution.
>
> Pass 2 has to go right to left so the value I read is already final, and the range has to be
> `range(n-2, -1, -1)` — with `0` as the stop I'd silently skip the first child, and `[2,1]` would
> return 2 instead of 3.
>
> Then sum. Two linear passes, O(n) time, O(n) space. If you want O(1) space I can do it in a
> single pass counting run lengths, but it's much fussier and it can't give you the distribution."

---

# 16. How I Should Code It in an Interview

1. `n = len(ratings)`, then `candies = [1] * n`. Say why the floor is 1 — it is one of the two
   constraints, satisfied by construction and never violated later since both passes only raise.
2. Pass 1: `for i in range(1, n):` with `if ratings[i] > ratings[i-1]: candies[i] = candies[i-1] + 1`.
   Note out loud that a plain assignment is correct *here* and explain why (the entry is still 1).
3. Pass 2: `for i in range(n - 2, -1, -1):` with
   `if ratings[i] > ratings[i+1]: candies[i] = max(candies[i], candies[i+1] + 1)`.
4. `return sum(candies)`.

Order-of-operations traps that actually bite here:

> **Pass 2 must use `max`, pass 1 must not need it.** A plain assignment in pass 2 overwrites a
> peak the first pass earned. Verified: `[1,2,3,4,3]` gives `[1,2,3,2,1]` (total 9) instead of
> `[1,2,3,4,1]` (total 11), and the 9-version violates `c[3] > c[2]` — it is not just suboptimal,
> it is invalid.

> **Pass 2 must run right to left.** Reversing it makes `candies[i+1]` a value pass 2 has not
> reached yet, so descents never propagate.

> **`range(n - 2, -1, -1)`, not `range(n - 2, 0, -1)`.** The stop is exclusive, so `0` as the stop
> drops the first child entirely. Verified: `[2,1]` returns 2 instead of 3.

> **Both comparisons strictly `>`.** `>=` in pass 1 turns `[1,2,2]` into `[1,2,3]` and reports 6
> instead of 4 — it invents a constraint the problem does not have.

> **Do not try to fuse the passes into one loop.** The two directions genuinely need two
> traversals; the single-pass version in section 21 is not a fused loop, it is a different
> algorithm based on counting slope lengths.

If asked to justify it, lead with "every constraint is a lower bound, so there is a pointwise
minimum" and then give the two-line argument from section 12(b): when the left constraint is
active at `i`, the right-run length at `i-1` is necessarily 1, so the `max` cannot interfere.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
ratings = [1, 0, 2]
Expected: 5   (distribution [2, 1, 2])
The official example. The middle child is a valley and both neighbours must exceed it, so this
catches any solution that only handles one direction.
```

```text
ratings = [1, 2, 2]
Expected: 4   (distribution [1, 2, 1])
The official tie example. Catches `>=` instead of `>` in either pass, which reports 6.
```

```text
ratings = [1, 2, 3, 4, 3]
Expected: 11  (distribution [1, 2, 3, 4, 1])
The max() test. Without max in pass 2 this gives [1,2,3,2,1] = 9, and that distribution is not
even valid — child 3 outranks child 2 but would hold fewer candies.
```

```text
ratings = [2, 1]
Expected: 3
The pass-2 range test. With range(n-2, 0, -1) the loop is empty and this returns 2.
```

```text
ratings = [1, 2, 3, 2, 1, 0]
Expected: 13  (distribution [1, 2, 4, 3, 2, 1])
A peak whose descent is longer than its climb, so the right pass must raise the peak above what
the left pass gave it. Catches an implementation that trusts pass 1 at local maxima.
```

```text
ratings = [5]
Expected: 1
Single child. Catches off-by-one ranges that go negative, and any code that assumes a neighbour
exists.
```

---

# 18. Common Interview Mistakes

- **Only doing the left-to-right pass.** Passes both official examples if you are unlucky, fails
  every descent. `[3,2,1]` returns 3 instead of 6.
- **Forgetting `max` in the second pass.** The most common bug once someone has the two-pass
  idea. `[1,2,3,4,3]` → 9 instead of 11, and the distribution is invalid.
- **Running pass 2 left to right.** It reads values that have not been finalised, so descents do
  not chain.
- **`range(n-2, 0, -1)`.** Silently drops child 0 — and child 0 is exactly the one a leading
  descent forces highest.
- **Using `>=` instead of `>`.** Invents a constraint on plateaus; `[1,2,2]` → 6.
- **Assuming equal ratings need equal candies.** A different (and stricter) problem. On `[1,2,2]`
  it gives `[1,2,2]` = 5, still wrong.
- **Trying to be clever with a single pass on the first attempt.** The slope-counting version in
  section 21 is genuinely fiddly — the `if peak >= down: total -= 1` correction is not something
  you derive under pressure. Write the two-pass, then offer the single-pass as an optimisation.
- **Claiming the greedy is correct without saying why.** "It works because every constraint is a
  lower bound, so there's a pointwise minimum" is one sentence and it is the difference between a
  memorised solution and an understood one. On a problem tagged HARD, that sentence is most of the
  signal.
- **Starting the array at 0.** Every child must have at least one candy; starting at 0 makes the
  total `n` too small and silently satisfies nothing.
- **Reaching for a heap, a stack, or sorting.** None of them help. The problem is linear and
  positional; sorting destroys the adjacency that every constraint is defined on.

---

# 19. Pattern Recognition

## Main Pattern

**Two-pass directional constraint propagation.** When each element's answer depends on a chain
running left and a chain running right, compute each direction in its own linear scan and combine
the two results per element — with `max` for lower bounds, `min` for upper bounds, `+` or `*` for
accumulations.

## What clues should make me think of it?

- **Constraints between adjacent elements only, in both directions.** The dependency graph is a
  path, so information travels along it linearly — one scan per direction covers everything.
- **All constraints are one-sided** (all lower bounds, or all upper bounds). That is what
  guarantees a pointwise extremum exists, which is what makes the greedy provably optimal rather
  than plausibly optimal.
- **A naive "repair until stable" solution is obviously correct but quadratic.** That is nearly
  always a sign that you are propagating in the wrong order, and the fix is to visit indices in
  dependency order instead of iterating.
- **The answer for element `i` is a run length or a running extremum.** Whenever you find
  yourself writing "the length of the increasing run ending here", a prefix scan computes it.

## When should I NOT use this pattern?

- **When the dependency graph is not a path.** Put the children on a 2-D grid with four
  neighbours and two passes are no longer enough — paths in the constraint graph can now snake
  around, so you must process cells in increasing rating order (or run a topological/BFS
  relaxation). See section 20.
- **When constraints have both lower and upper bounds**, e.g. "and nobody may have more than `k`".
  There is then no guaranteed pointwise minimum, feasibility itself becomes a question, and you
  are into difference constraints solved by Bellman–Ford (which also detects infeasibility via
  negative cycles).
- **When the relation is non-local**, e.g. "higher-rated than *anyone* within distance 3". Then
  adjacency scans miss constraints and you need a sliding-window or segment-tree formulation.
- **When you must minimise something other than the plain sum** — a weighted sum, or a variance
  — the pointwise minimum is no longer automatically optimal for the objective.

## Related pattern

*Trapping Rain Water* (problem 4 in this list) is the closest relative: each position's answer is
`min(max-from-left, max-from-right)`, computed by exactly the same pair of directional scans, then
combined per element. *Product of Array Except Self* (problem 31) is the same skeleton with
products instead of maxima. The general framing that covers all three is **difference
constraints**: `c[i] - c[j] >= w` systems whose pointwise-minimal solution is the longest path in
the constraint graph. Bellman–Ford solves them in `O(VE)` for arbitrary graphs; the reason two
scans suffice here is that no path in this particular constraint graph can change direction —
going `i → i+1` requires `r[i+1] > r[i]` while coming back requires the opposite — so every path
is monotone in index and the longest one is just `max(L[i], R[i])`.

---

# 20. Interview Follow-Ups

**"Can you do it in O(1) extra space?"**
Yes — a single pass that counts the length of the current up-slope and down-slope and accumulates
the total arithmetically, never materialising the array. Section 21 has the code and the
correction term. The tradeoff is that you can no longer report *who* got what.

**"Give me the actual distribution, not just the total."**
The two-pass version already computes it: return `candies` instead of `sum(candies)`. This is the
reason to prefer it over the O(1)-space variant unless space is genuinely tight.

**"What if children with equal ratings must get equal candies?"**
A stricter problem, and a nice one. Collapse each maximal plateau of equal ratings into a single
node, run the same two passes on the compressed sequence, then multiply each node's value by its
plateau length when summing. `[1,2,2]` would then cost 5 (`[1,2,2]`) rather than 4.

**"What if the children are in a 2-D grid, and each must beat all four neighbours it outranks?"**
Two passes no longer suffice, because paths in the constraint graph can now turn corners. Sort
all cells by rating ascending and relax in that order: when you process a cell, every strictly
lower-rated neighbour has its final value, so `c = 1 + max(c[nbr] for lower-rated nbrs)`.
`O(nm log(nm))` from the sort, or `O(nm + V)` with a counting sort over the rating range. The
correctness argument is the same longest-path-in-a-DAG framing from section 19.

**"What if child `i` has a personal minimum `m[i]` rather than 1?"**
Same algorithm: initialise `candies = m[:]` instead of `[1] * n`, and make pass 1 use
`max(candies[i], candies[i-1] + 1)` as well. The longest-path framing covers it — the personal
minimum is just a source edge of weight `m[i]` instead of 1 — and the pointwise minimum still
exists because all constraints are still lower bounds.

**"What if we wanted the *maximum* total?"**
Unbounded — nothing caps any child's allocation. It only becomes a question if you add an upper
bound, at which point it is a genuine difference-constraint feasibility problem rather than a
greedy.

**"Why is the greedy correct? Convince me."**
Give section 12 step 4: every constraint is a lower bound, so `L` and `R` are lower bounds for any
feasible assignment; `max(L, R)` is therefore a lower bound; and step 3 shows `max(L, R)` is
itself feasible. A feasible assignment that lower-bounds all feasible assignments is the pointwise
minimum, so it minimises the sum. This is the answer the HARD tag is really testing.

---

# 21. Alternative Optimal Approach

**Single pass, O(1) extra space — count the slopes instead of storing the array.**

The insight: the total is fully determined by the sequence of up-runs, down-runs and plateaus. So
walk the ratings once and add each child's contribution as you pass it, keeping only three
counters.

- `up` — how many strictly increasing steps we have taken in the current climb.
- `down` — how many strictly decreasing steps in the current descent.
- `peak` — the value `up` had at the top of the current descent.

On an ascending step the new child needs `1 + up` candies and we add exactly that. On a
descending step the new child takes 1, and every earlier child in this descent needs one more —
`1 + down` in total. But the peak already received `peak + 1` candies during the climb, so if
`peak >= down` the peak does **not** need raising and we subtract the 1 we just over-counted for
it. A plateau resets all three counters and costs 1.

```python
from typing import List


class SinglePassSolution:
    def candy(self, ratings: List[int]) -> int:
        n = len(ratings)
        if n <= 1:
            return n

        total = 1   # the first child always costs 1 on its own
        up = 0      # length, in steps, of the current strictly increasing run
        down = 0    # length, in steps, of the current strictly decreasing run
        peak = 0    # value of `up` at the peak that started the current descent

        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                up += 1
                down = 0
                peak = up
                total += 1 + up
            elif ratings[i] == ratings[i - 1]:
                up = down = peak = 0
                total += 1  # a tie resets everything; this child can take just 1
            else:
                up = 0
                down += 1
                # The new child takes 1 and every earlier child in this descent
                # needs one more, which is `down` extra candies...
                total += 1 + down
                # ...unless the peak was already tall enough to absorb the step.
                if peak >= down:
                    total -= 1

        return total
```

- Time: **O(n)** — one pass, `n - 1` iterations, constant work each. About a third of the element
  visits of the two-pass version.
- Space: **O(1)** — four integers, no array. This is the strictly better answer on the space axis.

Verified against the two-pass solution on **every** rating sequence over `{0,1,2}` of length 1
through 8 (a full exhaustive check of 9,840 sequences), on 3,000 random arrays, on 1,500 arrays
built from random climb/descent/plateau segments, and on all four maximum-size `5 * 10^4` shapes.

**Why the two-pass version is still the primary answer:**

- **It is provable in four lines** (section 12); the correction term `if peak >= down: total -= 1`
  requires a genuinely fiddly amortisation argument that almost nobody reconstructs correctly at
  a whiteboard.
- **It produces the distribution.** The single-pass version knows the total but has thrown away
  who got what, so it cannot answer the "show me the allocation" follow-up.
- **It is debuggable.** If a test fails you print `candies` and see immediately which child is
  wrong. The single-pass version gives you one number and no clue.
- **`O(n)` space is not a real cost here.** 50,000 integers is a few hundred kilobytes.

Learn the single-pass version as the answer to "can you do it in O(1) space", and be able to
explain the `peak >= down` correction — that is where the interest is. Write the two-pass version
first, every time.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two-pass directional constraint propagation (`L` from the left, `R` from the right,
take the max)
**Brute Force:** All ones, then sweep repairing violations until a sweep changes nothing
**Brute Time:** Θ(n²) — a strictly decreasing array needs exactly `n` sweeps of `O(n)` work
**Bottleneck:** Constraints chain in both directions, so a single scan order propagates one of
them only one position per sweep
**Key Insight:** Every constraint is a lower bound, so a pointwise-minimal assignment exists;
child `i`'s forced minimum is `max(increasing-run length ending at i, decreasing-run length
starting at i)`
**Optimal Algorithm:** `candies = [1]*n`; L→R `if r[i] > r[i-1]: candies[i] = candies[i-1]+1`;
R→L `if r[i] > r[i+1]: candies[i] = max(candies[i], candies[i+1]+1)`; return the sum
**Optimal Time:** O(n) — `3n - 2` element visits, ~6 ms at n = 5·10⁴
**Optimal Space:** O(n) for the array; O(1) with the single-pass slope counter (section 21)
**Invariant:** After pass 1, `candies[i] = L[i]`; after pass 2 reaches `i`,
`candies[i] = max(L[i], R[i])`, the pointwise minimum
**Main Edge Case:** `[1,2,3,4,3]` → 11 — pass 2 must not overwrite a peak the left pass earned
**Main Coding Trap:** `max(candies[i], candies[i+1]+1)` in pass 2, and `range(n-2, -1, -1)` so
index 0 is included

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by the LeetCode slug (`candy`), by problem number (135)
and by normalised filename found nothing to audit.

If an implementation appears here later, the five things to check it against are: (a) does the
second pass use `max(...)` rather than a plain assignment, (b) does the second pass iterate
descending with stop `-1` so index 0 is covered, (c) are both rating comparisons strictly `>`
(a `>=` inflates plateaus), (d) does the array start at 1 rather than 0, and (e) if it is the
single-pass slope-counting form, is the `if peak >= down: total -= 1` correction present — without
it, every descent that is shorter than its preceding climb is over-counted by exactly one candy
per step.

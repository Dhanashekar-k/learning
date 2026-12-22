# Unique Paths

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/unique-paths
**Topics:** Math, Dynamic Programming, Combinatorics
**Main Pattern:** Grid DP by "what was the last move?", compressed to a single rolling row
**CSV Position:** 72
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

A robot sits on the top-left cell of an `m × n` grid and wants to reach the bottom-right cell.
On each step it may move **one cell down** or **one cell right** — nothing else. Count how many
distinct routes exist. We return a count, not the routes themselves, and the grid is empty:
there are no walls, weights or blocked cells.

The details that shape the algorithm:

- **Only down and right.** Every move strictly increases `row + col`, so no route can ever
  revisit a cell and no route can be infinite. That is what makes the count finite and the
  dependency graph acyclic — it is the single most load-bearing sentence in the statement.
- **The grid is featureless.** The answer depends on `m` and `n` alone. Nothing is read from
  any cell. That is unusual for a grid problem and is precisely why a closed-form answer can
  exist here (and why it stops existing the moment obstacles are added — that is problem 63).
- **`1 <= m, n <= 100`.** A `1 × 1` grid is legal: the robot starts on the finish square, and
  the empty route counts as **one** path, not zero.
- **"The answer will be ≤ 2 × 10⁹"** is a promise about the judge's test data, not a theorem
  about the input range. A genuine 100 × 100 grid has C(198, 99) ≈ 2.2 × 10⁵⁸ routes. The
  promise exists so that a C++/Java solution can hold the result in a 32-bit `int`
  (2 × 10⁹ < 2 147 483 647). In Python it tells you nothing except "don't panic about size".

What makes it interesting: routes are exponential in number, so anything that touches routes
one at a time is dead on arrival. The problem is really asking whether you can find a state
that is far smaller than the object being counted.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a counting problem and immediately say the two facts that matter: moves are
   monotone, and the grid is empty.
2. Confirm the degenerate case: `m = n = 1` should be 1.
3. Work `3 × 2` by hand — three routes — and check it against the expected output.
4. State the exponential brute force *and* the reason it explodes, before proposing anything.
5. Say the key structural sentence out loud early: **the number of ways to finish from a cell
   depends only on the cell, not on how you got there.** That sentence is the whole solution.

Something you could actually say:

> "Every route is a sequence of downs and rights, and since both moves only ever increase the
> row or the column, no route can loop. The obvious approach is to recurse: from a cell, the
> answer is (ways after moving down) plus (ways after moving right), bottoming out at 1 when I
> land on the target. That's correct but it enumerates routes one at a time, and there are
> exponentially many — a 15 × 15 grid already has forty million.
>
> The thing I notice about that recursion is that `count(r, c)` doesn't depend on the path I
> took to reach `(r, c)`. So there are only `m × n` distinct answers, and I'm recomputing each
> one enormous numbers of times. That points straight at a table. And since the dependencies
> all point up and left, I can fill the table with two loops instead of recursion."

---

# 3. Clarifying Questions

- Are there obstacles or blocked cells? (No — and confirming this is what licenses the closed
  form in section 21.)
- Can the robot move up or left, or diagonally? (No. If it could move in all four directions,
  the problem becomes counting self-avoiding walks, which is a completely different and much
  harder animal.)
- Is `m` rows and `n` columns, or the reverse? (Rows then columns — but it does not actually
  matter, and knowing *why* it does not matter is worth saying: reflecting the grid across its
  diagonal is a bijection between routes, so the answer is symmetric in `m` and `n`.)
- Do you want the count only, or the routes themselves?
- Should the answer be taken modulo something? (Not here, but it is the standard follow-up when
  the grid gets large.)
- Is `1 × 1` a legal input, and is the answer 1 or 0? (Legal; 1.)

**Which constraints actually decide the algorithm:** `m, n <= 100` means the DP table is at most
10 000 cells — an O(m·n) solution is instant, so the interviewer is not testing raw speed. What
they *are* testing is (a) whether you can derive the recurrence rather than recall it, and (b)
whether you notice that the table only ever needs one row at a time. The `2 × 10⁹` bound is a
hint aimed at statically typed languages; in Python it only matters if you decide to compute
factorials, where intermediate values genuinely do get astronomically large.

---

# 4. What Should I Notice?

### "The robot can only move down or right"

Two consequences, both essential. First, `row + col` strictly increases every step, so the
"can I get from A to B" graph is a **DAG** — no cycles, therefore no visited set, no BFS, no
risk of infinite recursion. Second, a route into a cell must have arrived from directly above or
directly to the left. There is no third possibility. Whenever a problem restricts you to a small
fixed set of incoming moves, "sum over the possible last moves" is the recurrence.

### "How many unique paths" — count, do not enumerate

Counting problems are answered by decomposing the object being counted according to its **last
decision**, then summing over the disjoint cases. You never build a route. If you catch yourself
appending to a list of moves, you are solving the wrong problem.

### Every route has exactly `m − 1` downs and `n − 1` rights

The robot must change row `m − 1` times and change column `n − 1` times, and every single move
does exactly one of those. So a route is nothing more than an **arrangement of `m + n − 2` moves
of two kinds**. That observation is the strongest structural clue in the problem, and it is what
makes a closed form possible (section 21). Notice it early even if you do not use it — being
able to say "a route is a binary string with `m − 1` D's" is what distinguishes someone who
understands the structure from someone who memorised a DP table.

### The state is the cell, not the history

`count(r, c)` — how many ways to finish from `(r, c)` — depends on nothing but `r` and `c`. This
is the *optimal substructure / overlapping subproblems* pair that defines a DP problem. There
are `m · n ≤ 10 000` states versus exponentially many routes; that gap is the entire speedup.

### `m, n ≤ 100`, i.e. tiny

The interviewer is not going to be impressed by O(m·n) — they will assume it. The interesting
follow-up is space, and the fact that each DP row depends only on the row immediately above it
is visible directly in the recurrence.

---

# 5. Brute-Force Approach

## Intuition

Translate the movement rules literally into recursion. Standing at `(row, col)`, if you are
already on the target square there is exactly one way to finish: do nothing. Otherwise, try
moving down (if a row remains) and try moving right (if a column remains), and add the two
counts. The recursion explores one route at a time and every leaf of the recursion tree is a
complete route.

## Algorithm

1. Define `count(row, col)` = number of ways to reach `(m − 1, n − 1)` starting from
   `(row, col)`.
2. If `(row, col)` is the target, return 1.
3. Start `total = 0`; if `row + 1 < m` add `count(row + 1, col)`; if `col + 1 < n` add
   `count(row, col + 1)`.
4. Return `total`.
5. The answer is `count(0, 0)`.

## Python Code

```python
class BruteForce:
    def uniquePaths(self, m: int, n: int) -> int:
        def count(row: int, col: int) -> int:
            if row == m - 1 and col == n - 1:
                return 1
            total = 0
            if row + 1 < m:
                total += count(row + 1, col)
            if col + 1 < n:
                total += count(row, col + 1)
            return total

        return count(0, 0)
```

## Time Complexity

Exponential — and it is worth deriving the exact shape rather than waving at it.

Each node of the recursion tree corresponds to one **distinct partial route from `(0,0)`**,
because the recursion extends routes forward one move at a time and never merges two routes.
So the number of calls made with arguments `(r, c)` is exactly the number of routes from
`(0,0)` to `(r,c)`, which is C(r + c, r). Total calls:

> Σ over all cells (r, c) of C(r + c, r)

That sum is at least its final term, C(m + n − 2, m − 1) — the number of complete routes. For
`m = n = 15` that is C(28, 14) ≈ 4 × 10⁷ calls, already several seconds in Python. For
`m = n = 100` it is C(198, 99) ≈ 2.2 × 10⁵⁸, which no amount of hardware fixes.

## Space Complexity

**O(m + n)** for the recursion stack. The deepest chain of calls follows a single route, which
visits `m + n − 1` cells, so the stack never exceeds that. Nothing else is allocated. (At
`m = n = 100` that is 199 frames — comfortably under CPython's default limit, so recursion depth
is *not* the problem here. Sheer call count is.)

## Why This Approach Is Too Slow / Not Ideal

The waste is exact and easy to state: **`count(r, c)` is recomputed once for every distinct
route that reaches `(r, c)`, and it returns the same number every single time.** In a 10 × 10
grid, `count(5, 5)` is computed C(10, 5) = 252 separate times, each time re-exploring the entire
region below and to the right of it.

The information the recursion is throwing away is the same each time, and there is very little
of it: only `m · n ≤ 10 000` distinct values exist in total. The algorithm is doing exponential
work to produce ten thousand numbers.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Whole subproblems. `count(4, 3)` does not care whether the robot arrived via
`D D D D R R R` or `R R R D D D D` — the set of ways to finish is identical. The recursion
nonetheless treats those as separate universes and redoes the work in each.

Quantitatively: the brute force makes Σ C(r + c, r) calls but there are only `m · n` distinct
argument pairs. The ratio between those two numbers *is* the inefficiency.

## What information do I wish I had?

**Wish 1: "Once I have computed the answer for a cell, I want it to be free forever."**

That is memoisation: a dictionary or array keyed by `(row, col)`, checked on entry and filled on
exit. It immediately collapses the cost to one evaluation per state — `m · n` evaluations, each
O(1) — so O(m·n) time and O(m·n) space, plus O(m + n) stack.

**Wish 2: "If I already know the order in which the states must be computed, why am I using
recursion at all?"**

Look at the dependency direction. In the *forward* formulation — let `dp[r][c]` be the number of
ways to **reach** `(r, c)` from the start — a cell depends only on `(r − 1, c)` and `(r, c − 1)`.
Both have a smaller row-major position. So iterating `r` from 0 upward and `c` from 0 upward
guarantees that whenever a cell is computed, both of its dependencies are already final. No
recursion, no memo table lookups, no stack.

Why the forward direction is the better one to write down: the recurrence for "ways to reach"
has a cleaner justification.

> The last move into `(r, c)` was either a **down** (so the route's previous cell was
> `(r − 1, c)`) or a **right** (previous cell `(r, c − 1)`). These two families of routes are
> **disjoint** — they differ in their final move — and together they are **all** routes into
> `(r, c)`. Disjoint plus exhaustive is exactly the condition under which counts add:
>
> `dp[r][c] = dp[r - 1][c] + dp[r][c - 1]`

Base cases fall out of the same reasoning. `dp[0][0] = 1`: there is one route of length zero.
For any other cell in row 0, the only way in is a right-move from `(0, c − 1)`, so the whole top
row is 1; symmetrically the whole left column is 1. Initialising the entire table to 1 and only
looping from index 1 handles both edges without a single special case.

That gives the first real solution:

```python
class SolutionGrid:
    def uniquePaths(self, m: int, n: int) -> int:
        # dp[row][col] = number of ways to reach (row, col) from (0, 0).
        # Row 0 and column 0 are all 1: there is exactly one straight-line way.
        dp = [[1] * n for _ in range(m)]
        for row in range(1, m):
            for col in range(1, n):
                dp[row][col] = dp[row - 1][col] + dp[row][col - 1]
        return dp[m - 1][n - 1]
```

O(m·n) time, O(m·n) space. Exponential work has become 10 000 additions.

## What data structure or technique provides that?

Nothing exotic — a two-dimensional array and a fixed iteration order. But there is one more
observation available, and it is the one interviewers actually probe:

**Wish 3: "Do I need the whole table, or just enough of it?"**

Read the recurrence again: `dp[r][c]` needs `dp[r-1][c]` (directly above) and `dp[r][c-1]`
(immediately to its left). Nothing from row `r − 2`, nothing from the right. So at any moment
only **one row** of history is live.

Keep a single array `row` of length `n` and overwrite it in place, left to right:

```
row[col] += row[col - 1]
```

At the instant this executes:

- `row[col]` has **not yet been touched during this pass**, so it still holds the value from the
  previous grid row — the cell *above*.
- `row[col - 1]` **was** just written during this pass, so it holds the current grid row's
  value — the cell to the *left*.

One statement reads both operands the recurrence needs, and writes the result into the slot the
next pass will read as "above". The left-to-right direction is not stylistic — it is what makes
`row[col - 1]` already-updated and `row[col]` not-yet-updated at the same moment. Reversing the
inner loop breaks the invariant and silently produces wrong numbers.

Finally, since the answer is symmetric in `m` and `n` (reflect the grid across its diagonal:
routes map to routes, downs swap with rights, and the map is its own inverse), we can always
put the *smaller* dimension in the rolling row and get O(min(m, n)) space.

## What complexity does that remove?

| Version | Time | Space |
| ------- | ---- | ----- |
| Recursion | Σ C(r + c, r), ≥ C(m + n − 2, m − 1) — exponential | O(m + n) stack |
| Memoised recursion | O(m·n) | O(m·n) + O(m + n) stack |
| Bottom-up table | O(m·n) | O(m·n) |
| **Rolling row** | **O(m·n)** | **O(min(m, n))** |
| Closed form (section 21) | O(min(m, n)) | O(1) |

The jump from exponential to O(m·n) comes from *identifying the state*; the jump from O(m·n) to
O(n) space comes from *reading the dependency pattern*. They are two separate insights and are
worth narrating separately.

---

# 7. Optimal Approach

## Core Idea

Simulate the DP table one grid row at a time, keeping only the current row in memory. Start with
the top row, which is all 1s. Then, `m − 1` times, sweep left to right adding each cell's left
neighbour into it. After the last sweep, the final element is the answer.

## Why This Works

Each sweep transforms "the counts for grid row `i − 1`" into "the counts for grid row `i`":

- Element 0 is never modified. That is correct — the leftmost column can only be reached by
  going straight down, so its count is 1 in every row.
- For `col ≥ 1`, the new value is (old value at `col`) + (new value at `col − 1`), which is
  exactly `dp[i-1][col] + dp[i][col-1]` — the recurrence.

Doing this `m − 1` times starting from row 0 produces row `m − 1`, and `row[n - 1]` is the
bottom-right cell.

## Invariant

**Just before the inner loop writes column `c` during pass `i` (passes numbered 1 … m − 1):**

- `row[0 .. c-1]` hold the path counts for grid row `i` — already updated this pass;
- `row[c .. n-1]` hold the path counts for grid row `i − 1` — not yet touched this pass.

The single statement `row[c] += row[c - 1]` reads one value from each region, which is precisely
the pair the recurrence asks for, and then advances the boundary by one. When the pass ends the
whole array describes grid row `i`, re-establishing the invariant for the next pass.

---

# 8. Step-by-Step Optimal Algorithm

1. If `n > m`, swap them. Legal by the symmetry argument above, and it keeps the array as short
   as possible. (Purely a space optimisation — skip it if it muddies the explanation.)
2. Create `row = [1] * n`. This represents grid row 0, where every cell has exactly one route
   into it (all rights).
3. Repeat `m - 1` times — once per remaining grid row:
   1. For `col` from `1` to `n - 1`, **in increasing order**:
      - `row[col] += row[col - 1]`.
   2. Leave `row[0]` alone; it stays 1 forever.
4. Return `row[n - 1]`.

Note what is *not* in the algorithm: no base-case branch for `m == 1` or `n == 1`. If `m == 1`
the outer loop runs zero times and we return `row[n-1] == 1`. If `n == 1` the inner loop range
is empty and we return `row[0] == 1`. Both correct by construction.

---

# 9. Optimal Python Solution

```python
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        # paths(m, n) == paths(n, m) by reflecting the grid, so keep the
        # rolling row as the shorter of the two dimensions.
        if n > m:
            m, n = n, m

        row = [1] * n  # currently the top row of the grid
        for _ in range(m - 1):
            for col in range(1, n):
                # row[col]     still holds the cell ABOVE (previous grid row)
                # row[col - 1] already holds the cell to the LEFT (this row)
                row[col] += row[col - 1]
        return row[n - 1]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(m · n).** Building the initial array is `n` writes. The outer loop runs exactly `m − 1`
times and the inner loop `n − 1` times, so there are `(m − 1)(n − 1)` additions — never more
than 99 × 99 = 9801 under the stated constraints. Each addition is one index read, one add, one
index write.

One honest refinement: those additions are on integers that grow. The value at cell `(r, c)` is
C(r + c, r), which needs Θ(r + c) bits, so in the general case an addition costs
O((m + n) / word size) machine words rather than O(1). For the judge's actual inputs this does
not bite: every entry is at most the bottom-right entry — path counts never decrease as you move
down or right, since each cell is the sum of its two predecessors and all values are positive —
so LeetCode's promise that the *answer* fits in 2 × 10⁹ means every intermediate fits in a
machine word too, and treating additions as O(1) is justified. Worth one sentence in an
interview; not worth belabouring.

## Space Complexity

**O(min(m, n))** — one list of that many integers, plus a loop variable. The swap in the first
line is what turns O(n) into O(min(m, n)); without it a `1 × 100` grid would allocate 100 slots
instead of 1. No recursion, so no stack cost.

---

# 11. Why Is This Optimal?

**It is not asymptotically optimal, and claiming otherwise would be wrong.** Section 21's
combinatorial formula solves the same problem in **O(min(m, n))** arithmetic operations and
**O(1)** space — strictly better than O(m · n) time. There is no lower bound forcing you to
touch every cell, because the grid is featureless: the answer is a function of two integers, and
you never had to look at 10 000 cells to compute a function of two numbers.

So the accurate framing is:

- The rolling-row DP is the **standard interview-optimal solution for this family** — optimal
  in the sense that it is the best you can do while remaining robust to the follow-ups the
  interviewer will actually ask. Add a single obstacle and the closed form evaporates while this
  code needs a two-line change (problem 63). Ask for minimum path cost instead of a count and
  `+` becomes `min` (problem 64). That generality is what you are being paid for.
- The closed form is **numerically optimal** for this exact, obstacle-free question, and you
  should mention it — but as an aside, not as your primary answer, and with the caveat that it
  does not survive contact with any variation of the problem.

Within the DP family, the rolling row *is* optimal on both axes: you must perform at least one
operation per state to fill a table (Ω(m·n) for table-filling methods), and you cannot use less
than one row of memory since a row's worth of values is genuinely live at once.

---

# 12. Correctness Reasoning

**The recurrence counts every route exactly once.** Fix a cell `(r, c)` that is not `(0, 0)`.
Every route from `(0,0)` to `(r,c)` has a final move, which is either a down or a right.
Deleting that final move produces a route to `(r−1, c)` or to `(r, c−1)` respectively, and the
map is a bijection in each case (append the move back to invert it). The two families are
disjoint because a route has exactly one final move. Hence
`ways(r,c) = ways(r−1,c) + ways(r,c−1)`, where a term for an out-of-grid predecessor is 0.

**The base cases are right.** `ways(0,0) = 1`: the empty route. For `c > 0`, `ways(0,c)` has no
`(−1, c)` predecessor, so it equals `ways(0, c−1)`, which unrolls to 1. Symmetrically down the
first column. Initialising the array to all 1s encodes exactly this.

**Induction terminates and covers everything.** Order the cells by `r + c`. Every cell's
predecessors have a strictly smaller `r + c`, so induction on that quantity is well-founded and
`ways` is uniquely determined for all cells.

**The rolling row computes the same numbers.** By the invariant in section 7, at the moment
`row[c] += row[c-1]` executes, `row[c]` equals `ways(i−1, c)` and `row[c-1]` equals
`ways(i, c−1)`. The assignment therefore stores `ways(i−1,c) + ways(i,c−1) = ways(i,c)` and the
boundary between "updated" and "not yet updated" moves right by one, preserving the invariant.
Untouched `row[0]` remains `ways(i, 0) = 1` for every `i`. After pass `m − 1`, the array holds
grid row `m − 1`, so `row[n-1] = ways(m−1, n−1)`.

**The swap is sound.** Reflecting the grid across its main diagonal maps `(r, c)` to `(c, r)`,
turns every down-move into a right-move and vice versa, and maps start to start and target to
target. It is a bijection between the two route sets, so the counts are equal. (Verified
exhaustively for all `m, n ≤ 14` in the test harness, and against `math.comb` for the whole
1…100 range.)

**Termination.** Two bounded `for` loops with no early exits and no mutation of the bounds.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Smallest grid | `m = 1, n = 1` | Returning 0 because "no moves were made" | `row = [1]`, outer loop runs 0 times, returns 1 |
| Single row | `m = 1, n = 100` | Outer loop written as `range(m)` adds a phantom row | `range(m - 1)` is empty; returns 1 |
| Single column | `m = 100, n = 1` | Inner loop written as `range(n)` touches `row[0]` | `range(1, 1)` is empty; `row[0]` stays 1 |
| Inner loop direction | any `m, n ≥ 3` | Iterating `col` downward reads a stale left neighbour | Left-to-right is required by the invariant and is the only order written |
| `m` and `n` swapped | `(3, 7)` vs `(7, 3)` | Assuming rows/cols were mixed up and "fixing" it wrongly | Both give 28 — the answer is symmetric, and the code exploits that deliberately |
| Largest grid | `m = n = 100` | 32-bit overflow in another language; timeout in the brute force | 9801 additions; Python integers are arbitrary precision, so C(198, 99) is exact |
| Long and thin | `m = 2, n = 100` | Off-by-one in the return index | Answer is 100 (choose which of 100 columns you descend in) |
| Initial values | any | Filling the array with 0 instead of 1 | `[1] * n` encodes the "one straight-line route" base case for the whole top row |

---

# 14. Dry Run the Optimal Solution

`m = 3, n = 7` (official example 1, expected 28).

Because `n > m`, the first line swaps them: we now compute a 7-row, 3-column grid, which by
symmetry has the same answer. So `row` has 3 slots and there are 6 passes.

| pass (grid row) | `row` before | `col = 1` | `col = 2` | `row` after |
| --------------- | ------------ | --------- | --------- | ----------- |
| initial (row 0) | — | — | — | `[1, 1, 1]` |
| 1 | `[1, 1, 1]` | `1 + 1 = 2` | `1 + 2 = 3` | `[1, 2, 3]` |
| 2 | `[1, 2, 3]` | `2 + 1 = 3` | `3 + 3 = 6` | `[1, 3, 6]` |
| 3 | `[1, 3, 6]` | `3 + 1 = 4` | `6 + 4 = 10` | `[1, 4, 10]` |
| 4 | `[1, 4, 10]` | `4 + 1 = 5` | `10 + 5 = 15` | `[1, 5, 15]` |
| 5 | `[1, 5, 15]` | `5 + 1 = 6` | `15 + 6 = 21` | `[1, 6, 21]` |
| 6 | `[1, 6, 21]` | `6 + 1 = 7` | `21 + 7 = 28` | `[1, 7, 28]` |

Return `row[2] = 28`. Two things to notice in the trace: `row[0]` never changes, and the final
column reads 1, 3, 6, 10, 15, 21, 28 — the triangular numbers, which is C(k+2, 2), exactly what
the closed form predicts for a 3-column grid.

---

# 15. How I Would Explain This While Coding

> "I'll start from the recurrence rather than the code. To land on a cell, my last move was
> either a step down or a step right — those are the only options, they're mutually exclusive,
> and together they cover everything. So the number of routes into a cell is the number into the
> cell above plus the number into the cell on its left. The top row and the left column are all
> 1, because there's only one straight-line way to reach them.
>
> That's an `m × n` table filled with two loops, O(m·n) time and space. But look at what each
> cell needs: the one above and the one to its left. Nothing from two rows back. So I only ever
> need one row alive at a time.
>
> Here's the trick that makes it a one-liner. I sweep left to right, and I write
> `row[col] += row[col - 1]`. At that instant `row[col]` hasn't been touched yet this sweep, so
> it's still the value from the row above; and `row[col - 1]` was updated a moment ago, so it's
> the cell to my left in the current row. One statement, both operands, and it overwrites the
> slot exactly when nothing needs the old value any more. Sweeping right-to-left would break it,
> so the direction is load-bearing.
>
> I run the sweep `m - 1` times because I start already holding row 0, and I return the last
> element. And since the answer is symmetric in `m` and `n` — flip the grid across the diagonal
> and downs become rights — I'll swap so the array is the shorter dimension. O(m·n) time,
> O(min(m,n)) space."

---

# 16. How I Should Code It in an Interview

1. Write the recurrence on the whiteboard **before** any code:
   `dp[r][c] = dp[r-1][c] + dp[r][c-1]`, with row 0 and column 0 equal to 1. Say why the terms
   add (disjoint last moves), not just that they do.
2. If the interviewer wants to see the table version first, write `SolutionGrid` — it is four
   lines and it makes the compression obviously safe. Then compress.
3. Initialise with `row = [1] * n`, not `[0] * n`. The 1s *are* the base case.
4. Outer loop `for _ in range(m - 1)`. Use `_` deliberately: the body never needs the row index,
   which is itself evidence the compression is valid.
5. Inner loop `for col in range(1, n)`. Both bounds matter.

Order-of-operations traps to call out explicitly:

> **Start the inner loop at 1, never at 0.** In Python `row[0] += row[-1]` does not raise — it
> silently reads the *last* element of the array and corrupts the base case. You will get a
> plausible-looking wrong number with no traceback. This is the nastiest bug in the problem.

> **Sweep left to right.** The whole compression rests on "`row[col]` is stale, `row[col-1]` is
> fresh" at the moment of the update. Iterating downward makes both operands stale and computes
> something that is not the recurrence at all.

> **`range(m - 1)`, not `range(m)`.** The array already represents grid row 0 before any sweep.
> One extra pass gives you the answer for an `(m+1) × n` grid — for `3 × 7` you would print 84
> instead of 28, which looks like a plausible answer and will not crash.

> **Return `row[n - 1]`, after the swap.** If you swapped `m` and `n`, the length of the array
> is the *new* `n`. Writing `row[-1]` sidesteps the issue entirely and is arguably clearer.

6. Say the space complexity out loud as `O(min(m, n))` and point at the swap as the reason.
   Interviewers ask "can you do better on space?" here roughly always; answering before being
   asked is free credit.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
m = 3, n = 7
Expected: 28
The official example. Catches an off-by-one in the number of passes (an extra pass gives 84)
and confirms the swap path is exercised, since n > m here.
```

```text
m = 3, n = 2
Expected: 3
The second official example, small enough to verify by hand: RDD, DDR, DRD. Catches a reversed
recurrence or a wrong return index.
```

```text
m = 1, n = 1
Expected: 1
The robot is already on the target. Catches "zero moves means zero paths" and any code that
assumes at least one loop iteration happens.
```

```text
m = 1, n = 10   and   m = 10, n = 1
Expected: 1 for both
Degenerate strips in both orientations. Catches `range(n)` in the inner loop, which would do
row[0] += row[-1], and catches an initialisation of 0 instead of 1.
```

```text
m = 100, n = 100
Expected: C(198, 99) = 22750883079422934966181954039568885395604168260154104734000
Catches a brute force that never returns, and confirms nothing overflows. In Java or C++ this
value is meaningless in a 32-bit int — worth saying out loud even though Python is fine.
```

---

# 18. Common Interview Mistakes

- **Enumerating routes.** Building lists of moves, or recursing without memoisation, on a grid
  where the number of routes is astronomically larger than the number of states.
- **`range(m)` instead of `range(m - 1)`** for the outer loop — one phantom row, no crash, a
  wrong answer that looks reasonable.
- **`range(n)` instead of `range(1, n)`** for the inner loop — `row[0] += row[-1]` wraps around
  silently in Python.
- **Iterating the inner loop right to left**, which breaks the stale/fresh invariant that makes
  in-place updating correct.
- **Initialising the array or first row/column to 0.** Then everything is 0 forever.
- **Multiplying instead of adding** (`dp[r-1][c] * dp[r][c-1]`). The two cases are alternatives,
  not independent choices to be combined — disjoint union means `+`.
- **Computing `factorial(m + n - 2) // (factorial(m - 1) * factorial(n - 1))`.** Correct in
  Python but wasteful, and in a fixed-width language it overflows long before the answer does:
  21! already exceeds 64 bits while `m + n - 2` can reach 198.
- **Worrying about `m` vs `n` ordering.** It genuinely does not matter; say why (the reflection
  bijection) instead of adding a defensive branch.
- **Stopping at the O(m·n)-space table** when the interviewer's next question is always about
  space. Compress it unprompted.
- **Claiming the DP is optimal.** The closed form beats it. Name the trade instead.

---

# 19. Pattern Recognition

## Main Pattern

**Counting DP on a grid DAG**, with the recurrence derived from "what was the last move?", then
**rolling-array space compression** because each row depends only on the row immediately above.

## What clues should make me think of it?

- Movement is **monotone** (only right/down, only forward, only increasing index). Monotone
  movement means the state graph is acyclic, which means plain iteration in the natural order is
  a valid evaluation order — no memo table, no topological sort, no visited set.
- The question says **"how many ways"** rather than "find a way" or "find the best way".
- The state that determines the future is **small and positional** — a cell, an index, a
  remaining budget — while the objects being counted are exponential in number.
- The recurrence's dependencies form a **narrow band** (previous row, previous element, previous
  `k` elements). That band is exactly the amount of memory you actually need.

## When should I NOT use this pattern?

- **When movement is not monotone.** Allow up/left moves and routes may revisit cells; counting
  simple paths in a general graph is #P-complete, and no DP over cells will save you.
- **When you must output the routes**, not count them. The output itself is exponential, so no
  algorithm can be sub-exponential; you would DFS with backtracking instead.
- **When the grid is enormous** (say `m, n` up to 10⁹) — O(m·n) is hopeless and you must go to
  the closed form with modular arithmetic.
- **When the "count" is really a max or min**, e.g. minimum path sum. The structure is identical
  but the semiring changes (`+`/`+` becomes `min`/`+`), and some tricks that work for counting
  (like the closed form) have no analogue.

## Related pattern

**Unique Paths II (63)** is this problem plus obstacles: the recurrence is unchanged except that
a blocked cell is forced to 0, and the rolling row becomes
`row[col] = 0 if blocked else row[col] + row[col-1]`. It is the cleanest demonstration of why
the DP is the answer worth knowing and the closed form is not.
**Minimum Path Sum (64)** swaps `+` for `min` and adds the cell's cost.
**Climbing Stairs** (problem 055 in this list) is the one-dimensional version of exactly the
same "sum over the last move" idea, and its `O(1)` rolling-variable trick is the 1-D shadow of
the rolling row here.
**Longest Common Subsequence (1143)** uses the identical row-compression argument on a
two-string grid, but needs one extra saved value because its recurrence also reaches diagonally.

---

# 20. Interview Follow-Ups

**"Now there are obstacles."**
Problem 63. Keep the same sweep; when a cell is blocked, set it to 0 instead of adding. The one
subtlety is the first column: with the rolling row you must explicitly zero `row[0]` once an
obstacle appears in column 0, since it is otherwise never written.

**"Return the minimum-cost path instead of a count."**
Problem 64. `row[col] = cost[r][c] + min(row[col], row[col-1])` — same sweep, same invariant,
`min` in place of `+`.

**"Take the answer modulo 10⁹ + 7."**
Add `% MOD` after each addition in the DP. If you use the closed form instead, you cannot divide
under a modulus directly — you need modular inverses via Fermat's little theorem, which is why
the DP is often the *simpler* choice once a modulus appears.

**"What if the robot can also move diagonally down-right?"**
Add the third predecessor: `dp[r][c] = dp[r-1][c] + dp[r][c-1] + dp[r-1][c-1]` (these are Delannoy
numbers). With the rolling row you now need the pre-update value of `row[col-1]`, so save it in a
temporary before overwriting — the compression still works but needs one extra variable, the
same fix LCS needs.

**"m and n are up to 10⁹."**
O(m·n) is impossible; use C(m+n−2, m−1) modulo a prime with precomputed factorials and inverse
factorials, O(m + n) time.

**"How many paths pass through a given cell `(r, c)`?"**
Multiply: (paths from start to that cell) × (paths from that cell to the end). Each is another
instance of the same problem.

**"Give me one of the paths."**
Walk backwards from the target, at each step moving to whichever predecessor is in-grid; with
obstacles, to whichever predecessor has a non-zero count.

---

# 21. Alternative Optimal Approach

**The closed form: `C(m + n − 2, m − 1)`.**

Every route is a sequence of exactly `m − 1` downs and `n − 1` rights, in some order — and
conversely, every such sequence is a legal route, because the moves never leave the grid when
their totals are exactly right. That is a genuine bijection between routes and arrangements, so
counting routes is counting which `m − 1` of the `m + n − 2` positions hold a down:

> answer = C(m + n − 2, m − 1)

```python
class SolutionCombinatorial:
    def uniquePaths(self, m: int, n: int) -> int:
        total_moves = m + n - 2
        downs = min(m - 1, n - 1)  # C(N, k) == C(N, N - k); pick the cheaper k

        result = 1
        for i in range(1, downs + 1):
            # After step i, result == C(total_moves - downs + i, i), which is a
            # binomial coefficient and therefore always an exact integer.
            result = result * (total_moves - downs + i) // i
        return result
```

- **Time: O(min(m, n))** — one multiply and one divide per iteration, at most 99 iterations.
- **Space: O(1)** — a single accumulator.
- **Why the integer division is safe:** after iteration `i` the accumulator equals
  C(`total_moves − downs + i`, `i`), which is a binomial coefficient and hence an integer. The
  multiplication is always performed *before* the division, so the numerator is divisible by `i`
  at that moment and `//` never truncates anything real. Doing it in the other order — dividing
  first — would lose information immediately.

**The honest caveat, and it is a language-dependent one.** In Python this code is exactly right
because `int` is arbitrary precision: a `100 × 100` grid yields C(198, 99) ≈ 2.2 × 10⁵⁸ and
nothing overflows. **In C++, Java, Go or Rust it is not that simple:**

- Computing `(m+n-2)!` and dividing by factorials is hopeless — 21! already exceeds a signed
  64-bit integer, and `m + n - 2` reaches 198.
- Even the multiplicative loop above needs care. The accumulator can reach the size of the final
  answer (up to 2 × 10⁹ under LeetCode's promise) and is then multiplied by a factor up to 198
  *before* the division, so the intermediate can reach ≈ 4 × 10¹¹. That overflows a 32-bit
  `int` — you must use `long`/`int64_t` for the accumulator even though the *answer* fits in 32
  bits. This is the classic "the result fits but the intermediate does not" bug, and LeetCode's
  `2 × 10⁹` constraint exists precisely because of it.
- Outside LeetCode's promised range there is no fixed-width type that works at all, and you
  would need big integers or a modulus.

**Why this is not the answer to lead with.** It is faster and smaller, but it is fragile: it
solves *this* question and nothing adjacent. Put a single obstacle in the grid, change the count
to a cost, or make some moves illegal, and the bijection collapses while the DP needs a one-line
edit. Present the DP, then offer this as "and since the grid is empty, there's actually a closed
form" — that ordering shows you know both *and* know which one generalises.

(`math.comb(m + n - 2, m - 1)` is the one-line library version. Say that it exists; write the
loop anyway, so the interviewer can see you understand why the division is exact.)

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Grid counting DP from "what was the last move?", compressed to one rolling row
**Brute Force:** Recurse `count(r,c) = count(r+1,c) + count(r,c+1)`, base 1 at the target
**Brute Time:** Σ over cells of C(r+c, r) — exponential; C(198, 99) ≈ 2.2 × 10⁵⁸ at 100 × 100
**Bottleneck:** `count(r,c)` is recomputed once per route reaching `(r,c)`, though only `m·n`
distinct values exist
**Key Insight:** The state is the cell, not the history; and a cell needs only the cell above
and the cell to its left, so one row of memory suffices
**Optimal Algorithm:** `row = [1]*n`; repeat `m-1` times: `for col in 1..n-1: row[col] += row[col-1]`
**Optimal Time:** O(m·n) — exactly (m−1)(n−1) additions
**Optimal Space:** O(min(m, n)) after swapping so the row is the shorter side
**Invariant:** Mid-sweep, `row[0..c-1]` is the current grid row and `row[c..n-1]` is still the
previous one
**Main Edge Case:** `m = n = 1` → 1; single row or column → 1 with zero loop iterations
**Main Coding Trap:** Inner loop must start at 1 (`row[0] += row[-1]` wraps silently) and must
run left to right; outer loop runs `m − 1` times, not `m`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title, by the LeetCode slug (`unique-paths`), by
problem number and by normalised filename returned nothing.

If an implementation appears here later, the four things to check it against are: (a) does
`m = n = 1` return 1; (b) does the outer loop run `m − 1` times rather than `m`; (c) does the
inner loop start at index 1 and run left to right — a right-to-left sweep or a start at 0
produces wrong answers with no exception; and (d) if it uses the combinatorial formula, does it
multiply before dividing at every step rather than building a factorial first.

# Rotate Image

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/rotate-image
**Topics:** Array, Math, Matrix
**Main Pattern:** In-place matrix transformation — rotation as a composition of two reflections (transpose, then reverse each row)
**CSV Position:** 85
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given an `n x n` integer matrix representing an image and must rotate it **90 degrees
clockwise**, modifying the given matrix **in place** — the statement explicitly says "without
allocating another 2D matrix".

The first thing to do is write the index mapping down, because everything else follows from it
and because "clockwise" is ambiguous until you pin it to indices:

- **Forward direction:** the element at `(r, c)` ends up at `(c, n - 1 - r)`. Check on the
  official 3×3 example: `matrix[0][0] = 1` lands at `(0, 2)`, and the expected output's row 0 is
  `[7, 4, 1]` — index 2 is indeed `1`.
- **Backward direction (the more useful one):** the element that ends up at `(r, c)` came from
  `(n - 1 - c, r)`. Check: the output's `(0, 0)` is `7`, and `(n-1-0, 0) = (2, 0)` in the input is
  `7`. This is the form to write code against, because loops are naturally indexed by where you
  are *writing*.

Details that matter:

- **The function returns `None`.** LeetCode's driver calls `rotate(matrix)` and then inspects the
  list object it passed in. A `return rotated` is discarded. This is not a formality — it is what
  makes "in place" enforceable, and it interacts badly with Python's assignment semantics
  (section 5).
- **Square matrix.** `n == len(matrix) == len(matrix[i])`. Squareness is not decoration: it is
  exactly what makes an in-place rotation *possible*, because the rotation permutes the set of
  cell positions onto itself. A 3×5 matrix rotates into a 5×3 one, which cannot be done in place
  at all.
- Constraints: `1 <= n <= 20`, `-1000 <= matrix[i][j] <= 1000`.

What makes this hard is **not** the algorithm — with `n <= 20` there are at most 400 cells and
any approach runs instantly. It is entirely about (a) obeying the space clause and (b) not
getting the index arithmetic wrong. This is an index-discipline problem dressed up as a matrix
problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Write the index mapping on the board. Say both directions and check one cell of the given
   example against it. This removes all ambiguity about which way "clockwise" goes and it is the
   single highest-value thing you can do in the first minute.
2. Call out the in-place clause and what it rules out.
3. Note that `n <= 20` means complexity is not the point — Θ(n²) is forced because every cell
   moves — so the interviewer is testing the space constraint and the index handling.
4. State the naive approach (build a new grid, copy back) as a baseline, and be explicit that it
   violates the stated constraint rather than pretending it does not.

Something you could actually say:

> "Let me pin down what 'clockwise' means in indices first. The top-left goes to the top-right,
> so `(r, c)` moves to `(c, n-1-r)` — checking with the example, the 1 at `(0,0)` ends up at
> `(0,2)`, and the expected first row is `[7,4,1]`, so that's right. Reading it backwards: the
> cell I'm writing at `(r, c)` should get the old value from `(n-1-c, r)`.
>
> Every cell moves, so any correct solution is Θ(n²) time — with n ≤ 20 that's 400 cells, so
> speed isn't what's being tested. The constraint is 'no second 2D matrix', so I need a sequence
> of swaps rather than a staging grid. The clean way is to notice that a rotation is two
> reflections composed: transpose across the main diagonal, then reverse each row. Both of those
> are just pairwise swaps, so both are trivially in-place."

---

# 3. Clarifying Questions

- **Clockwise or counter-clockwise?** The statement says clockwise, but confirm — the two
  algorithms differ *only* in the order of the two steps, so getting this wrong costs you the
  whole problem while looking almost right.
- **Does "in place" forbid any O(n) scratch, or only a second full grid?** The wording is
  "without allocating another 2D matrix", so a scalar temporary is clearly fine. A single
  row-sized buffer is O(n) — arguably against the spirit. Ask, because it changes what solutions
  are acceptable.
- **Should I mutate the argument or return the rotated matrix?** (Mutate. The signature returns
  `None` and the caller keeps the original object.)
- **Is it guaranteed square?** (Yes. Worth asking so you can say what changes if it is not: a
  non-square matrix cannot be rotated in place at all, because the output has different
  dimensions.)

Do not ask about overflow (values are tiny), about `n = 0` (the constraint says `n >= 1`), or
about time limits — none of those decide anything here.

**Which constraints decide the algorithm:** the deciding constraint is the **in-place clause**,
not a size bound. `n <= 20` tells you Θ(n²) is fine and no cleverness is required, which is
actually informative: it means the interviewer is watching your index arithmetic and your
handling of the mutation contract, not your asymptotics. The squareness constraint is what makes
an in-place solution exist in the first place.

---

# 4. What Should I Notice?

### "in-place ... without allocating another 2D matrix"

This one clause *is* the problem. Strip it away and the answer is a single line
(`[list(row) for row in zip(*matrix[::-1])]`). With it, you can only move data by **swapping**,
and the entire exercise becomes: find a sequence of swaps whose composition is the rotation.

### `n x n` — squareness is load-bearing

A 90° rotation sends the position set `{0..n-1} × {0..n-1}` to itself. That is exactly what
"in-place is possible" means: the destination of every cell is another cell of the same grid. For
an `m x n` matrix with `m != n` the destination grid has different dimensions, so there is no
permutation to perform and no in-place algorithm can exist. Noticing *why* squareness matters is
a better answer than noticing *that* it is stated.

### The rotation is a permutation whose cycles all have length 4

Rotate four times and you are back where you started. So the permutation of cell positions
consists entirely of 4-cycles — plus one fixed point at the exact centre when `n` is odd. That
observation directly suggests an algorithm: for each 4-cycle, rotate its four values using a
single temporary variable. There are `⌊n²/4⌋` such cycles. This is the "layer by layer" solution
(section 21).

### A rotation is the composition of two reflections

The standard geometric fact: reflecting across two lines that meet at angle `θ` produces a
rotation by `2θ`. The main diagonal and the vertical centre line meet at 45°, so
**reflect across the main diagonal, then reflect across the vertical centre line** = rotate by
90°. In matrix terms those two reflections are *transpose* and *reverse each row* — and each
reflection is an involution made of independent 2-cycles, i.e. plain swaps, which are trivially
in-place.

The direction of the rotation depends on the **order** of the two reflections. Transpose then
reverse-rows is clockwise; reverse-rows then transpose is counter-clockwise. Knowing the geometric
reason is why you will never have to guess which order to write.

### `n <= 20`, values in `[-1000, 1000]`

Nothing to optimise, nothing to overflow, no recursion. Confirms that the grading is on
correctness of indices and respect for the contract.

---

# 5. Brute-Force Approach

## Intuition

The index mapping is already known: the value that belongs at `(r, c)` is the old
`matrix[n-1-c][r]`. The fear that stops us writing that directly into `matrix` is **clobbering**
— writing to `(r, c)` destroys a value some later write still needs. The naive way to sidestep
that fear is to build the whole answer somewhere else first, and only then copy it back.

Note the copy-back loop is not optional. `return rotated` is discarded because the signature
returns `None`, and `matrix = rotated` merely rebinds the local parameter name, leaving the
caller's list object untouched — a genuinely Python-specific trap that catches people. Only
mutating *through* the object the caller holds is visible outside.

## Algorithm

1. Let `n = len(matrix)` and allocate `rotated` as a fresh `n x n` grid of zeros.
2. For every `(r, c)`, set `rotated[r][c] = matrix[n - 1 - c][r]`.
3. For every `(r, c)`, set `matrix[r][c] = rotated[r][c]` — writing through the caller's
   own row lists so the mutation is visible.

## Python Code

```python
from typing import List


class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)

        # Build the rotated image in a fresh grid...
        rotated = [[0] * n for _ in range(n)]
        for row in range(n):
            for col in range(n):
                rotated[row][col] = matrix[n - 1 - col][row]

        # ...then copy it back cell by cell, because the caller keeps the
        # original list object and only sees changes made through it.
        for row in range(n):
            for col in range(n):
                matrix[row][col] = rotated[row][col]
```

## Time Complexity

**Θ(n²).** Two nested double loops, each visiting all `n²` cells exactly once, each iteration
doing O(1) index arithmetic and one assignment. That is `2n²` cell operations plus the `n²`
allocation, so `Θ(n²)` — which is, notably, **already time-optimal** (section 11). At `n = 20`
that is 800 assignments.

## Space Complexity

**Θ(n²)** auxiliary — the `rotated` grid holds `n²` integers plus `n` list objects. This is the
part the problem forbids.

## Why This Approach Is Too Slow / Not Ideal

It is not slow at all — it is asymptotically time-optimal. It fails on the **explicitly stated
space constraint**: "You must rotate the image in-place ... without allocating another 2D
matrix." Submitting this is a direct violation of the problem's contract, and in an interview it
is the answer that shows you understood the mapping but not the constraint.

The concrete waste is a **staging area**. We build a complete second copy of the image purely
because we are unwilling to overwrite any cell before we know its old value is no longer needed.
Every one of those `n²` staged cells is written once and read once and then thrown away. The
question that unlocks the real solution is: *can I move data without ever needing a place to
stash it?*

Two related failure modes worth knowing because they look like they work:

- `matrix = rotated` — rebinds the local name only. The caller sees the original matrix,
  unchanged. Silently wrong.
- `matrix[:] = rotated` — this *does* mutate the caller's list (slice assignment replaces its
  contents), so it passes LeetCode's checker. But it still allocated a whole second 2D matrix, so
  it violates the constraint the problem actually cares about. Passing the judge is not the same
  as satisfying the spec, and an interviewer will say so.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Honestly: **none.** This is worth saying out loud, because it is unusual and it changes what kind
of optimisation to look for. The brute force reads each cell exactly once and writes each
destination exactly once — there is no redundant computation to eliminate and no memoisation to
add. Θ(n²) time is forced (section 11), so the time is already optimal.

The bottleneck is **space**, and specifically it is a *staging area born of fear of clobbering*.
We allocate `n²` cells solely so that no write ever destroys a value we still need. That fear is
the thing to attack, not the arithmetic.

## What information do I wish I had?

> "I wish I could overwrite a cell without losing the value I am about to need."

There are exactly two clean ways to grant that wish, and they lead to the two standard solutions.

**Grant A — know the cycle structure.** The rotation is a *permutation of positions*. Every
permutation decomposes into disjoint cycles, and this one's cycles all have length 4, because
applying the rotation four times is the identity. Within a single 4-cycle
`(r, c) → (c, n-1-r) → (n-1-r, n-1-c) → (n-1-c, r) → (r, c)`, you can save **one** value in a
temporary and shift the other three around, then drop the saved value into the hole. One scalar,
four cells. Total extra space: O(1). That is the layer-by-layer / four-way swap solution
(section 21).

**Grant B — factor the permutation into pairwise swaps.** A *swap* never loses anything: it is
self-contained, needing at most one anonymous temporary, and Python even gives it to you as
`a, b = b, a`. So if the rotation can be written as a composition of transformations each of
which is nothing but independent 2-cycles, the whole thing is trivially in-place.

Grant B is the one to reach for first, because it is much harder to get wrong under pressure.

## What data structure or technique provides that?

Not a data structure — an **algebraic decomposition**. The relevant fact is the reflection
identity from section 4: composing reflections across two lines meeting at angle `θ` gives a
rotation by `2θ`. Here the two lines are the main diagonal and the vertical centre line, meeting
at 45°, giving a 90° rotation.

In index terms:

- **Transpose** (reflect across the main diagonal, the line `r = c`) sends `(r, c) ↔ (c, r)`.
  Every off-diagonal position pairs with exactly one other; diagonal positions are fixed. So
  transpose is `C(n, 2)` independent swaps.
- **Reverse each row** (reflect across the vertical centre line) sends `(r, c) ↔ (r, n-1-c)`.
  Every position pairs with exactly one other in its own row; the middle column is fixed when `n`
  is odd. So it is `n · ⌊n/2⌋` independent swaps.

**The proof that this equals a 90° clockwise rotation.** Let `A` be the original matrix.

```
After transposing:            T[r][c] = A[c][r]
After reversing each row:     R[r][c] = T[r][n-1-c] = A[n-1-c][r]
```

And from section 1, a 90° clockwise rotation is exactly the map whose result at `(r, c)` is the
original value at `(n-1-c, r)`. So `R[r][c] = Rot90CW[r][c]` for every `r, c`. ∎

Check it on one cell of the official example: `R[0][0]` should be `A[n-1-0][0] = A[2][0] = 7`,
and the expected output's `(0,0)` is `7`. ✓

**Why order matters, provably.** Do the two steps the other way — reverse each row first, then
transpose:

```
After reversing each row:     W[r][c] = A[r][n-1-c]
After transposing:            F[r][c] = W[c][r] = A[c][n-1-r]
```

which is the 90° **counter-clockwise** rotation. The two orders give the two opposite rotations,
and the reflection picture explains why: swapping the order of two reflections reverses the sign
of the angle. Concretely, on `[[1,2,3],[4,5,6],[7,8,9]]` the wrong order produces
`[[3,6,9],[2,5,8],[1,4,7]]` — which is also exactly what you get by applying the *correct*
rotation three times.

## What complexity does that remove?

**Space: Θ(n²) → Θ(1).** That is the entire point, and it is what the problem asked for. Time
stays Θ(n²) and cannot be improved.

There is also a real constant-factor story worth knowing:

| Approach | Matrix writes | Extra allocation |
| -------- | ------------: | ---------------- |
| Build-and-copy-back | `2n²` | `n²` ints + `n` lists |
| Transpose + reverse rows | `n(n-1) + 2n·⌊n/2⌋ ≈ 2n²` | one 2-tuple per swap |
| Four-way cycle swap | `4·⌊n²/4⌋ ≈ n²` | one scalar |

So the cycle version does roughly **half** the writes of transpose-then-reverse (each swap is two
writes, and transpose+reverse performs about `n²` swaps in total). At `n = 20`: transpose is 190
swaps, reversing 20 rows is 200 swaps, so 390 swaps / 780 writes, versus 100 cycles × 4 = 400
writes. Both are instant; the difference is worth knowing because it is the honest reason someone
might prefer the cycle version.

---

# 7. Optimal Approach

## Core Idea

Two in-place reflections, in this order:

1. **Transpose** — for every `row`, swap `matrix[row][col]` with `matrix[col][row]` for
   `col > row`. Starting `col` at `row + 1` visits each off-diagonal pair exactly once and skips
   the diagonal, which is already fixed.
2. **Reverse each row** — `matrix[row].reverse()`, which is itself in-place pairwise swapping.

## Why This Works

Section 6 proves it algebraically: transposing gives `T[r][c] = A[c][r]`, and reversing each row
then gives `R[r][c] = A[n-1-c][r]`, which is the definition of the 90° clockwise rotation. The
picture behind the algebra is that a rotation is two reflections, and both of our reflections are
made only of independent swaps — so neither needs any staging space.

The reason no value is ever lost is the same in both steps: **every write is half of a swap**.
A swap reads both values before writing either (Python's `a, b = b, a` builds the right-hand
tuple first), so it is atomic with respect to the two cells it touches, and the swaps within each
step touch disjoint pairs.

## Invariant

**Transpose loop.** The loop visits exactly the strictly-upper-triangular positions
`{(row, col) : row < col}`, in row-major order. Before processing `(row, col)`:

> `matrix[p][q] == A[q][p]` for every pair `{p, q}` with `p < q` already visited (both cells of
> the pair are already exchanged), and `matrix[p][q] == A[p][q]` for every other position —
> including the whole diagonal, which is never touched.

Because every unordered off-diagonal pair `{(p,q), (q,p)}` corresponds to exactly one visited
position `(min, max)`, each pair is swapped **exactly once**. That "exactly once" is the entire
correctness of the step: swapping a pair twice returns it to where it started, which is why
`for col in range(n)` (instead of `range(row + 1, n)`) silently produces the identity — the
matrix comes back unchanged and the rotation collapses into just a row reversal.

**Row-reversal loop.** Before processing row `row`:

> Rows `0 .. row-1` hold the transposed values reversed; rows `row .. n-1` hold the transposed
> values unreversed.

Rows are independent — reversing row `i` reads and writes only row `i` — so there is no
interference and the order of rows does not matter.

**Contract invariant (the in-place part).** Throughout the whole function, `matrix` is never
rebound and no row list is ever replaced. `matrix` is the same list object the caller passed,
`matrix[row]` is the same row object it was at entry (`list.reverse()` mutates in place), and
every change is a write through those objects. This is what makes the caller actually see the
result.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(matrix)`.
2. **Transpose.** For `row` from `0` to `n - 1`:
   1. For `col` from `row + 1` to `n - 1`:
      1. Swap `matrix[row][col]` and `matrix[col][row]` with a simultaneous assignment.
   2. (When `row == n - 1` the inner range is empty — that is fine and needs no special case.)
3. **Reverse each row.** For `row` from `0` to `n - 1`, call `matrix[row].reverse()`.
4. Return nothing. Do not `return matrix`, and do not assign to the name `matrix`.

The two ordering decisions to state explicitly while writing: `col` starts at `row + 1` (not 0),
and the transpose comes **before** the reversal.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)

        # Step 1: transpose -- reflect across the main diagonal.
        # col starts at row + 1 so each pair is swapped exactly once.
        for row in range(n):
            for col in range(row + 1, n):
                matrix[row][col], matrix[col][row] = matrix[col][row], matrix[row][col]

        # Step 2: reverse every row -- reflect across the vertical centre line.
        for row in range(n):
            matrix[row].reverse()
```

---

# 10. Optimal Complexity

## Time Complexity

**Θ(n²).** The transpose loop performs `Σ_{row=0}^{n-1} (n - 1 - row) = n(n-1)/2` swaps — one per
strictly-upper-triangular cell. Each row reversal performs `⌊n/2⌋` swaps and there are `n` rows,
giving `n·⌊n/2⌋ ≈ n²/2` more. Total ≈ `n²` swaps, i.e. `≈ 2n²` cell writes, so **Θ(n²)**.

At `n = 20`: `190 + 200 = 390` swaps. `list.reverse()` is a C-level loop in CPython, so the second
step is much faster in practice than the interpreted transpose loop even though it does more
swaps.

## Space Complexity

**Θ(1) auxiliary.** The only extra storage is the temporary 2-tuple CPython builds for each
simultaneous assignment — constant size, immediately discarded. `list.reverse()` reverses in
place with O(1) extra. Nothing scales with `n`; no copy of the matrix or of any row is made, and
there is no recursion.

This is exactly what the problem's "without allocating another 2D matrix" clause demands, and it
is strictly stronger than the clause requires (we do not allocate a 1D buffer either).

---

# 11. Why Is This Optimal?

**Both time and space are provably optimal here** — an unusually clean case.

**Time: Ω(n²).** Every cell whose position is not a fixed point of the rotation must be written,
because its final value differs (in general) from its initial one. The rotation's only fixed
point is the exact centre when `n` is odd, so at least `n² - 1` cells must be written. Any
algorithm therefore performs `Ω(n²)` operations, and ours performs `Θ(n²)`. Optimal up to
constants.

More carefully, so the argument survives adversarial nitpicking: for any algorithm and any cell
`(r, c)` other than the odd centre, choose an input in which `A[r][c] != A[n-1-c][r]`. Then the
correct output at `(r, c)` differs from the input there, so that cell must be written. With
distinct values everywhere, all `n² - 1` non-centre cells must be written.

**Space: Θ(1) is the floor.** You cannot use less than constant auxiliary space. Done.

**Where the tradeoff actually lives** is the constant factor, not the asymptotics. The four-way
cycle swap (section 21) writes each cell exactly once — about `n²` writes — while
transpose-then-reverse writes each cell about twice, since it moves every value through an
intermediate position. If you wanted the minimum possible number of writes, the cycle version is
the answer. The two-reflection version wins on something an interview values more: it is four
lines, has two index expressions instead of eight, and is far easier to get right and to explain.
Both are worth being able to write; lead with the reflection version and offer the other.

---

# 12. Correctness Reasoning

**(a) The composition is the right transformation.** Proved in section 6:
`T[r][c] = A[c][r]`, so after reversing rows `R[r][c] = T[r][n-1-c] = A[n-1-c][r]`, which is the
definition of a 90° clockwise rotation. Every cell of the result is therefore correct, not just
the ones we spot-check.

**(b) The transpose step really transposes.** The inner loop `for col in range(row + 1, n)` makes
the visited set exactly `{(row, col) : row < col}` — the strict upper triangle. Every unordered
off-diagonal pair `{(p,q), (q,p)}` is represented by exactly one element of that set, so each
pair is exchanged exactly once and no pair is exchanged twice. Diagonal cells `(r, r)` are never
visited, which is correct because transposition fixes them.

**(c) The row-reversal step really reflects horizontally.** `list.reverse()` maps position `c` to
`n - 1 - c` within the row and touches no other row, so the rows are independent and the combined
effect is `(r, c) → (r, n-1-c)` across the whole matrix.

**(d) No value is ever lost.** Every mutation in step 1 is a simultaneous swap: CPython evaluates
the entire right-hand tuple before performing any assignment, so both old values are captured
before either cell is overwritten. Step 2 delegates to `list.reverse()`, which is likewise a
sequence of swaps. Since the two cells of a swap are never involved in another swap of the same
step, the steps compose cleanly.

**(e) The in-place contract is satisfied.** The name `matrix` is never reassigned, and no row is
ever replaced by a new list — only element assignment and `list.reverse()` are used. Therefore
the caller, holding the same outer list and the same row objects, observes every change. (The
verification for this file asserts exactly that: the outer object identity and every row object's
`id()` are unchanged across the call.)

**(f) Degenerate sizes.** For `n = 1`, the transpose inner range `range(1, 1)` is empty and
reversing a one-element row is a no-op, so a 1×1 matrix is correctly left alone. For odd `n`, the
centre cell `(n//2, n//2)` is on the diagonal (untouched by the transpose) and in the middle
column (untouched by the reversal), so it correctly stays put — it is the rotation's only fixed
point.

**(g) Termination.** Two bounded, non-nested-back loops with no mutation of the loop variables.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `n = 1` | `[[7]]` → `[[7]]` | Loops written as `range(n-1)` or index arithmetic that assumes at least one swap; an `IndexError` on `matrix[1]` | Transpose inner range is `range(1,1)` (empty); reversing a 1-element row is a no-op |
| `n = 2` | `[[1,2],[3,4]]` → `[[3,1],[4,2]]` | The smallest size where anything moves — off-by-one in `range(row+1, n)` shows up here first | One swap `(0,1)↔(1,0)`, then two row reversals |
| Odd `n`, centre cell | `[[1,2,3],[4,5,6],[7,8,9]]` — the `5` must stay at `(1,1)` | A cycle-based version with loop bounds `range((n+1)//2)` that double-processes the centre; a transpose that includes the diagonal | The centre is on the diagonal (skipped by `col > row`) and in the middle column (fixed by `reverse()`) |
| Symmetric matrix | `[[1,2,3],[2,4,5],[3,5,6]]` → `[[3,2,1],[5,4,2],[6,5,3]]` | **Transpose is a no-op here**, so an implementation that forgets step 2 returns the input unchanged and looks "almost right" on other tests | Both steps always run; the row reversal does all the work on this input |
| Duplicate values | `[[1,1,2],[3,4,1],[1,5,1]]` | An index typo can move the wrong copy of a repeated value and still produce a matrix that superficially "looks rotated" | The mapping is positional, not value-based; test against an independent reference implementation, not by eye |
| Negatives and zeros | `[[-1,0],[0,-1000]]` → `[[0,-1],[-1000,0]]` | Using `0` or a sentinel to mark "already moved" cells | No sentinels are used; only positional swaps |
| Contract violation | any input | `return rotated` (discarded, caller sees the original) or `matrix = rotated` (rebinds the local name only) | Nothing is returned and nothing is rebound; all writes go through the caller's objects |
| Rotating four times | any matrix, rotated 4× | An index typo that is *consistent* (e.g. a counter-clockwise implementation) passes symmetric tests but not this | Four applications of the correct clockwise map are the identity; three applications equal one counter-clockwise rotation |

---

# 14. Dry Run the Optimal Solution

`matrix = [[1,2,3],[4,5,6],[7,8,9]]`, `n = 3`. Expected `[[7,4,1],[8,5,2],[9,6,3]]`.

**Step 1 — transpose** (visits only `col > row`, so 3 swaps):

| row | col | swap | matrix after |
| --: | --: | ---- | ------------ |
| 0 | 1 | `(0,1) ↔ (1,0)`: 2 ↔ 4 | `[[1,4,3],[2,5,6],[7,8,9]]` |
| 0 | 2 | `(0,2) ↔ (2,0)`: 3 ↔ 7 | `[[1,4,7],[2,5,6],[3,8,9]]` |
| 1 | 2 | `(1,2) ↔ (2,1)`: 6 ↔ 8 | `[[1,4,7],[2,5,8],[3,6,9]]` |
| 2 | — | inner range empty | unchanged |

Note the diagonal `1, 5, 9` never moved, and no pair was swapped twice.

**Step 2 — reverse each row:**

| row | before | after | matrix after |
| --: | ------ | ----- | ------------ |
| 0 | `[1,4,7]` | `[7,4,1]` | `[[7,4,1],[2,5,8],[3,6,9]]` |
| 1 | `[2,5,8]` | `[8,5,2]` | `[[7,4,1],[8,5,2],[3,6,9]]` |
| 2 | `[3,6,9]` | `[9,6,3]` | `[[7,4,1],[8,5,2],[9,6,3]]` |

Matches the expected output. Two checks worth doing mentally on any trace like this: the `5` at
the centre never moved (correct — it is the only fixed point), and the corner `1` travelled
`(0,0) → (0,0) → (0,2)`, which agrees with the forward map `(r,c) → (c, n-1-r) = (0, 2)`.

---

# 15. How I Would Explain This While Coding

> "First, the mapping: `(r, c)` goes to `(c, n-1-r)`, or reading backwards, the cell at `(r, c)`
> should end up holding the old `(n-1-c, r)`. I checked that against the example — the 1 at the
> top-left goes to the top-right.
>
> The naive version builds a second grid and copies it back, but the problem forbids allocating
> another 2D matrix, so I need to move data with swaps only. A swap never loses anything, so if I
> can write the rotation as a composition of swap-only steps, I'm done.
>
> The fact I'm using is that a rotation is two reflections. Reflecting across the main diagonal is
> the transpose, and reflecting across the vertical centre line is reversing each row. The two
> axes meet at 45 degrees, so composing them rotates by 90. Order matters: transpose then reverse
> rows is clockwise; the other order is counter-clockwise.
>
> For the transpose I loop `col` from `row + 1`, not from 0 — if I started at 0 I'd swap every
> pair twice and end up exactly where I started. The diagonal doesn't need touching at all.
>
> Then `matrix[row].reverse()` for each row, which is in-place. And I return nothing — the caller
> holds this same list object, so all my writes are already visible to them. If I did
> `matrix = rotated` instead, that would just rebind my local name and the caller would see
> nothing.
>
> Time is Θ(n²), which is forced since every cell moves; space is O(1)."

---

# 16. How I Should Code It in an Interview

1. `n = len(matrix)`.
2. Write the transpose loop and say the bound out loud as you write it:
   `for col in range(row + 1, n)` — **`row + 1`, not `0`**.
3. Use Python's simultaneous assignment for the swap:
   `matrix[row][col], matrix[col][row] = matrix[col][row], matrix[row][col]`. Mention that the
   right-hand side is fully evaluated first, which is what makes it a true swap without a named
   temporary.
4. Write the reversal loop: `for row in range(n): matrix[row].reverse()`.
5. Return nothing at all — no `return matrix`.
6. Sanity-check on the 3×3 example by tracing one corner, e.g. the `1` at `(0,0)` must land at
   `(0,2)`.

The order-of-operations traps that actually bite here:

> **`col` must start at `row + 1`.** If it starts at `0`, every off-diagonal pair is swapped
> twice and the transpose becomes the **identity**. The failure is quiet and confusing: the
> function then performs only the row reversal, so `[[1,2,3],[4,5,6],[7,8,9]]` comes out as
> `[[3,2,1],[6,5,4],[9,8,7]]` — a horizontal mirror, not a rotation.

> **Transpose first, then reverse rows.** Reverse-then-transpose is the counter-clockwise
> rotation. It is a one-token difference that produces a plausible-looking wrong answer, and it
> is the reason to confirm "clockwise" in the clarifying questions.

> **Reverse the rows, not the row order.** `matrix[row].reverse()` reverses the contents of each
> row (reflection across the vertical centre line). `matrix.reverse()` reverses the *order of the
> rows* (reflection across the horizontal centre line) — and transpose followed by that is,
> again, counter-clockwise.

> **Mutate through the caller's objects; never rebind.** `return rotated` is discarded because
> the signature returns `None`; `matrix = rotated` rebinds a local name. Only element assignment
> and in-place list methods are visible to the caller.

If you write the four-way cycle version instead, the corresponding traps are the loop bounds:
`for row in range(n // 2)` and `for col in range(row, n - 1 - row)`. Using `n - row` instead of
`n - 1 - row` makes the corner of each layer get rotated twice, and using `(n + 1) // 2` for the
outer bound is harmless only because the inner range collapses to empty for the centre layer —
do not rely on that accident, derive the bound instead.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
matrix = [[1,2,3],[4,5,6],[7,8,9]]
Expected: [[7,4,1],[8,5,2],[9,6,3]]
The official 3x3 example. Odd n, so it also checks that the centre value 5 stays put.
Catches a transpose loop starting at col = 0 (returns [[3,2,1],[6,5,4],[9,8,7]]) and the
reversed step order (returns [[3,6,9],[2,5,8],[1,4,7]], the counter-clockwise rotation).
```

```text
matrix = [[5,1,9,11],[2,4,8,10],[13,3,6,7],[15,14,12,16]]
Expected: [[15,13,2,5],[14,3,4,1],[12,6,8,9],[16,7,10,11]]
The official 4x4 example. Even n, so there is no fixed centre cell, and it exercises the
inner layer of a cycle-based implementation, which the 3x3 case does not.
```

```text
matrix = [[1]]
Expected: [[1]]
Minimum size. Catches loops written as range(n-1) and any index arithmetic that assumes
at least one swap happens.
```

```text
matrix = [[1,2,3],[2,4,5],[3,5,6]]   (symmetric about the main diagonal)
Expected: [[3,2,1],[5,4,2],[6,5,3]]
Transposing a symmetric matrix does nothing, so this is the test that isolates step 2. An
implementation missing the row reversal returns the input unchanged and passes nothing else
in an obvious way.
```

```text
matrix = any matrix, rotated four times
Expected: the original matrix, unchanged
A property test rather than a fixed case. Catches a consistently wrong-but-plausible
implementation, such as a counter-clockwise rotation, only in combination with the
directional tests above -- but it independently catches any implementation that corrupts
or duplicates values, since corruption never returns to the original.
```

```text
matrix = [[row * n + col for col in range(n)] for row in range(n)], for n = 1..20
Expected: compare against [list(r) for r in zip(*matrix[::-1])]
All values distinct, so every cell has a unique destination and any misplaced index is
caught immediately. Sweeping every allowed n covers both parities and the upper bound.
```

---

# 18. Common Interview Mistakes

- **Building a new matrix and returning it.** The signature returns `None`, so the return value is
  thrown away and the caller sees the untouched original. This is the most common wrong
  submission in Python and it produces "wrong answer" with code that looks obviously correct.
- **`matrix = rotated`.** Rebinds the local parameter name; the caller's object is unchanged.
  Distinguishing this from `matrix[:] = rotated` (which does mutate, but still allocated a second
  grid) is a genuine Python-semantics question an interviewer may probe.
- **Transposing with `for col in range(n)`.** Swaps every pair twice, so the transpose is the
  identity and the function degenerates to a horizontal mirror.
- **Doing the two steps in the wrong order**, producing a counter-clockwise rotation. It passes
  any symmetric test input, so hand-picked examples often miss it.
- **Reversing the row order (`matrix.reverse()`) instead of each row's contents.** Also
  counter-clockwise. Two different one-token mistakes lead to the same wrong answer, which is
  why the direction check deserves a deliberate trace.
- **Trying to write the destination formula directly into `matrix`** — e.g.
  `matrix[r][c] = matrix[n-1-c][r]` in a double loop — without any swapping. This clobbers values
  that are still needed and produces garbage. If you catch yourself writing that, it is the
  signal to switch to either reflections or cycles.
- **Cycle-swap loop bounds.** `range(row, n - row)` instead of `range(row, n - 1 - row)` rotates
  each layer's corner twice, undoing part of the work. This is why the reflection version is the
  safer thing to write under time pressure.
- **Claiming Θ(n) or Θ(n log n).** Every cell moves, so Θ(n²) — where `n` is the side length, i.e.
  linear in the number of *cells* — is forced. Be explicit about which quantity your `n` refers
  to; saying "linear in the input size, quadratic in the side length" is the precise statement.

---

# 19. Pattern Recognition

## Main Pattern

**In-place transformation of a square matrix by decomposing a positional permutation** — either
into reflections (transpose + reverse) or into disjoint cycles (four-way swap).

## What clues should make me think of it?

- The problem says **"in place"** or **"O(1) extra space"** about a grid. That phrase is the
  trigger; without it there is no problem to solve.
- The transformation is a **permutation of cell positions** — every output cell's value comes from
  exactly one input cell, and no arithmetic combines cells. Rotations, transposes, flips and
  reversals are all of this kind.
- The grid is **square** (or the operation otherwise preserves shape). Shape preservation is what
  makes an in-place permutation possible.
- Applying the operation a small number of times returns the original — a hint that the cycles
  are short and can be walked with a single temporary.

## When should I NOT use this pattern?

- **Non-square matrices.** An `m x n` rotation produces an `n x m` result; there is no in-place
  version, and you must allocate. (`[list(r) for r in zip(*matrix[::-1])]` is the clean answer
  there.)
- **When the original must survive** the call. In-place destroys it by definition.
- **When the transformation is not a pure permutation** — if an output cell depends on several
  input cells, swapping is not enough. *Game of Life* (LC 289) is the canonical contrast: every
  cell depends on its eight neighbours, so the in-place trick is completely different — encode
  old and new state in two bits of the same cell and decode in a second pass.
- **When cache behaviour dominates** — for a very large out-of-core matrix, a naive transpose
  thrashes memory and you would use a blocked algorithm instead. Irrelevant at `n <= 20`, but the
  right answer to "what if the matrix were 100,000 × 100,000?".

## Related pattern

*Set Matrix Zeroes* (LC 73) is the other classic "do it in O(1) space on a grid" problem, and it
uses a different trick from the same family: reuse the first row and first column as the marker
storage you would otherwise allocate. *Rotate Array* (LC 189) is the 1D sibling and uses exactly
the same reflection idea — reverse the whole array, then reverse the first `k` and the rest,
because two reflections compose into a translation. If you see the connection between "reverse,
reverse, reverse" in 1D and "transpose, reverse" in 2D, you have the actual pattern rather than
two memorised recipes. *Spiral Matrix* (LC 54) looks similar but is not: it is a traversal
order, not a permutation of contents, so none of this applies.

---

# 20. Interview Follow-Ups

**"Now rotate counter-clockwise."**
Swap the order of the two steps: reverse each row first, then transpose. (Equivalently: transpose
first, then reverse the *order of the rows* with `matrix.reverse()`.) Proved in section 6:
`F[r][c] = A[c][n-1-r]`.

**"Rotate 180 degrees."**
Two clockwise rotations, but do it directly: reverse the row order **and** reverse each row —
`matrix.reverse()` then `for row in matrix: row.reverse()`. Equivalently, swap `(r, c)` with
`(n-1-r, n-1-c)` for half the cells. Still O(1) space, and about half the writes of doing the
90° rotation twice.

**"Rotate by `k` × 90 degrees."**
`k %= 4`, then dispatch: 0 → nothing, 1 → clockwise, 2 → 180°, 3 → counter-clockwise. Doing `k`
separate 90° rotations is correct but wasteful.

**"What if the matrix is `m x n` rather than square?"**
In-place is impossible — the result has different dimensions, so the caller's object cannot hold
it without being resized and reshaped. Allocate: `[list(row) for row in zip(*matrix[::-1])]`,
`Θ(m·n)` time and space. This is a good question to be asked, because the right answer is "the
constraint that made the in-place version possible was squareness".

**"Do it with the minimum number of writes."**
The four-way cycle swap (section 21) writes each non-fixed cell exactly once — `≈ n²` writes
versus `≈ 2n²` for transpose-then-reverse, which moves every value through an intermediate
position.

**"What if the matrix is enormous and stored on disk?"**
The access pattern matters more than the operation count. A cache-oblivious or explicitly blocked
transpose (process `b × b` tiles that fit in cache, swapping tile `(i,j)` with tile `(j,i)` and
transposing each tile internally) turns a stride-`n` access pattern into a sequential one. Same
Θ(n²) work, dramatically fewer cache misses.

**"Prove your solution is a rotation rather than testing it."**
Give the two-line composition proof from section 6. Being able to *prove* it instead of
pattern-matching is the difference between having memorised "transpose and reverse" and
understanding it.

---

# 21. Alternative Optimal Approach

**Four-way cycle swap, layer by layer.**

Instead of factoring the rotation into two reflections, walk the permutation's cycles directly.
Every non-centre cell lies in a 4-cycle
`(row, col) → (col, n-1-row) → (n-1-row, n-1-col) → (n-1-col, row) → (row, col)`. Save one value
in a scalar, shift the other three into place, then drop the saved value into the hole.

```python
from typing import List


class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)

        for row in range(n // 2):
            for col in range(row, n - 1 - row):
                saved = matrix[row][col]
                matrix[row][col] = matrix[n - 1 - col][row]
                matrix[n - 1 - col][row] = matrix[n - 1 - row][n - 1 - col]
                matrix[n - 1 - row][n - 1 - col] = matrix[col][n - 1 - row]
                matrix[col][n - 1 - row] = saved
```

Reading the body: each line uses the backward map "the value for `(r, c)` comes from
`(n-1-c, r)`", applied four times around the cycle, with `saved` closing the loop.

**The loop bounds, derived rather than memorised.** `row` indexes concentric layers, and there are
`⌊n/2⌋` of them (an odd `n` has a 1×1 centre layer that needs no work, which is why `n // 2` and
not `(n+1)//2` — though the latter happens to be harmless because its inner range is empty).
Within layer `row`, the cells along the top edge run from column `row` to column `n - 2 - row`;
the last column of the layer, `n - 1 - row`, is deliberately excluded because it is the *start* of
the right edge and is already covered as the destination of the top-left corner. Hence
`range(row, n - 1 - row)`. Using `range(row, n - row)` rotates each layer's corner a second time
and corrupts the result.

- Time: **Θ(n²)** — `⌊n²/4⌋` cycles, each doing constant work. Same asymptotics.
- Space: **Θ(1)** — one scalar.
- Writes: `4 · ⌊n²/4⌋ ≈ n²`, roughly **half** what transpose-then-reverse performs, because every
  value goes straight to its destination instead of passing through an intermediate cell.
- It also never touches the row list objects, only their elements — a marginal but real
  difference if the rows were shared or memory-mapped.

**Which to give first:** the transpose-then-reverse version. It is four lines, has two index
expressions rather than eight, is provable in two lines of algebra, and is far harder to get
subtly wrong under time pressure. Mention the cycle version as the write-minimal alternative and
be ready to write it if asked — "here's the version that does half the writes, at the cost of
index arithmetic I'd want to test carefully" is a strong thing to be able to say.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** In-place square-matrix permutation; rotation = two reflections
**Brute Force:** Build a fresh `n × n` grid with `rotated[r][c] = matrix[n-1-c][r]`, then copy it
back cell by cell
**Brute Time:** Θ(n²) — already time-optimal; the problem is space
**Bottleneck:** A Θ(n²) *staging area*, allocated only to avoid clobbering values still needed
**Key Insight:** A rotation is the composition of two reflections whose axes meet at 45°, and a
reflection is just independent pairwise swaps — so no staging is needed
**Optimal Algorithm:** Transpose (swap `(r,c)` with `(c,r)` for `c > r`), then reverse every row
**Optimal Time:** Θ(n²) — `n(n-1)/2` transpose swaps plus `n·⌊n/2⌋` reversal swaps
**Optimal Space:** Θ(1) — one implicit tuple per swap
**Invariant:** The transpose loop visits exactly the strict upper triangle, so every off-diagonal
pair is swapped **exactly once** and the diagonal is never touched; `matrix` and every row object
are never rebound, so the caller sees every write
**Main Edge Case:** A symmetric matrix — transpose is a no-op, so it isolates the row-reversal
step and exposes an implementation that skipped it
**Main Coding Trap:** `for col in range(row + 1, n)`, not `range(n)` (double-swapping makes the
transpose the identity); and transpose **before** reversing, or you get counter-clockwise

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no
`.py`/`.java`/`.cpp` files, no notebooks. Searching by problem title, by the LeetCode slug
`rotate-image`, and by the normalised filename found nothing to compare against.

If a solution appears here later, the five things to check are: (a) does it mutate the argument
rather than returning or rebinding — grep for `return matrix` and for `matrix =` at the top level
of the function; (b) does it allocate a second `n × n` structure anywhere, including via
`matrix[:] = ...` or `copy.deepcopy`; (c) does the transpose loop start its inner index at
`row + 1`; (d) is the order transpose-then-reverse-rows (clockwise) rather than either reversed
order (counter-clockwise); and (e) for a cycle-based version, is the inner bound
`range(row, n - 1 - row)`.

The most efficient audit is a differential test against the independent one-liner
`[list(row) for row in zip(*matrix[::-1])]` over every `n` from 1 to 20 with all-distinct values,
plus an identity check that applying the function four times restores the original, plus an
assertion that the outer list object and every row object keep their `id()` across the call —
that last one is what actually enforces the in-place contract, and no value-based test can
substitute for it.

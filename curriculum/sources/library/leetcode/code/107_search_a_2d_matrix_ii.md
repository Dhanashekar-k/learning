# Search a 2D Matrix II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/search-a-2d-matrix-ii
**Topics:** Array, Binary Search, Divide and Conquer, Matrix
**Main Pattern:** Staircase / saddleback search from a corner (one comparison eliminates a whole line)
**CSV Position:** 107
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an `m x n` grid of integers with two guarantees:

- every **row** is sorted ascending left → right,
- every **column** is sorted ascending top → bottom,

and we must return `True`/`False` for whether a given `target` appears anywhere in it.

The detail that decides everything is what those two guarantees do **not** say. They do
**not** say the matrix is sorted when you read it row by row into one long list. Look at
LeetCode's own example:

```
 1   4   7  11  15
 2   5   8  12  19
 3   6   9  16  22
10  13  14  17  24
18  21  23  26  30
```

Row 0 ends at `15`; row 1 begins at `2`. Flatten that row-major and you get
`[1, 4, 7, 11, 15, 2, 5, 8, ...]`, which is not sorted. The sister problem
*Search a 2D Matrix* (LC 74) adds exactly one extra promise — "the first integer of each row
is greater than the last integer of the previous row" — and that promise is what makes the
whole grid one sorted sequence and lets you binary search it in `O(log(mn))`. **That promise
is absent here.** Carrying LC 74's solution over is the single biggest trap in this problem,
and I show a two-by-two counterexample for it in section 18.

Other things worth pinning down:

- The return type is a boolean. We never need the coordinates, the count, or the first
  occurrence — so we never need tie-breaking logic.
- Duplicates are allowed. Nothing in the statement forbids repeated values, and "ascending"
  on LeetCode means non-decreasing in practice, so `[[1,1],[1,1]]` is a legal input.
- Values run to `±10^9`, so they are ordinary Python ints but far too spread out to index by.
- `1 <= m, n <= 300`, so the grid holds at most 90,000 cells.

What makes it hard: the matrix is sorted along two axes at once, and our instinct — "sorted
means binary search" — needs a probe position where a single comparison is actually decisive.
In the middle of the grid, it is not.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the two sortedness properties, and immediately say out loud that they do **not**
   make the flattened matrix sorted. Name LC 74 and the extra condition it has that this one
   lacks. Interviewers ask this problem specifically to see whether you notice.
2. Confirm the shape: rectangular, at least one row and column, duplicates possible.
3. Trace a tiny example by hand.
4. Name the full scan and its cost, then say what you want to improve about it.

Something you could actually say:

> "Rows go up left to right and columns go up top to bottom, but those are two separate
> orderings — the matrix isn't one big sorted list. In the example, row 0 ends at 15 and row 1
> starts at 2, so if I flattened it and binary searched I'd get wrong answers. That rules out
> the `Search a 2D Matrix` trick.
>
> The baseline is just to look at all `m·n` cells, which is 90,000 here, so it would actually
> pass — but it throws away both sortedness properties, so let me see what a single comparison
> can buy me. If I stand at the top-right corner, 15, and my target is 5: 15 is the *smallest*
> value in its column because columns increase downward, so the entire last column is bigger
> than 5 and I can delete it. One comparison, one whole column gone. That looks like it
> generalises."

That last paragraph is the answer. Say it before you write any code.

---

# 3. Clarifying Questions

- Is the matrix guaranteed rectangular — every row the same length? (Constraints say
  `n == matrix[i].length`, so yes, but it changes the loop bounds if not.)
- Are duplicate values possible? (Yes. It turns out not to matter, and saying *why* it does
  not matter is worth a sentence.)
- Do you want just a boolean, or the coordinates of a match? (Statement says boolean; the
  coordinate version is a one-line change and a common follow-up.)
- Will `searchMatrix` be called many times on the same matrix, or once? (This changes the
  answer completely — see section 20. Preprocessing into a set is O(mn) once and O(1) per
  query.)
- Should I assume "ascending" means strictly increasing, or non-decreasing?

**Which constraints decide the algorithm:** here, honestly, *none of them force your hand* —
and that is unusual enough to say out loud. `m, n <= 300` means the full scan is 90,000 cell
reads, which finishes in milliseconds and passes the judge. The pressure to do better is
coming from the interviewer, not from the time limit. What the constraints *do* rule out is
any value-indexed structure: with `matrix[i][j]` up to `10^9` in magnitude you cannot allocate
a bucket array over the value range. And the tiny 300 cap tells you the intended answer is
some linear-ish walk rather than a heavyweight preprocessed index.

---

# 4. What Should I Notice?

### Two independent orderings, not one

"Rows sorted" and "columns sorted" are two separate facts. Each one alone gives you a 1-D
binary search along a line. Together they give you something stronger, but you have to work
out what. The mistake is to assume they compose into a single global order — they do not, and
section 1 shows the counterexample sitting in LeetCode's own sample input.

### What one comparison actually tells you

Pick any cell `(i, j)` with value `v`. Because rows increase rightwards and columns increase
downwards:

- every cell up-and-left of it (`i' <= i` and `j' <= j`) is `<= v`,
- every cell down-and-right of it (`i' >= i` and `j' >= j`) is `>= v`,
- the up-right and down-left blocks are **completely unconstrained**.

Check that against the example at cell `(2, 2) = 9`: the top-left 3×3 block is
`1,4,7 / 2,5,8 / 3,6,9`, all `<= 9`; the bottom-right block is `9,16,22 / 14,17,24 / 23,26,30`,
all `>= 9`; and the top-right block contains both `7` (below 9) and `15` (above 9), confirming
it tells you nothing.

So a probe in the middle is weak. If `v > target` you kill the down-right block; the up-right
and down-left blocks survive untouched, and the surviving region is an L-shape, not a
rectangle. You cannot recurse cleanly on that.

### Why the corner choice is the whole problem

Look at what each corner *is*:

| Corner | In its row it is the… | In its column it is the… |
| ------ | --------------------- | ------------------------ |
| top-left | minimum | minimum |
| bottom-right | maximum | maximum |
| **top-right** | **maximum** | **minimum** |
| **bottom-left** | **minimum** | **maximum** |

The top-left corner is extreme in the *same* direction for both orders. So one branch is
enormously informative (`matrix[0][0] > target` proves the target is absent from the entire
matrix) and the other branch is worthless (`matrix[0][0] < target` rules out exactly one
cell). A search that makes no progress in the common case is not a search. Bottom-right is the
same failure mirrored.

The top-right corner is extreme in *opposite* directions: biggest in its row, smallest in its
column. That makes **both** branches decisive and **equally** decisive — each one deletes
exactly one full line. That is the observation the entire solution is built on, and bottom-left
works identically by symmetry.

### "Return true or false"

No position to report, no smallest index to break ties on, no count. So we can return the
instant we see a match and we never carry state beyond two indices — which is why the optimal
solution ends up at `O(1)` space.

---

# 5. Brute-Force Approach

## Intuition

Forget both sortedness properties and look at every cell. If any equals `target`, say yes.

## Algorithm

1. For each row of the matrix:
2. &nbsp;&nbsp;For each value in that row:
3. &nbsp;&nbsp;&nbsp;&nbsp;If the value equals `target`, return `True`.
4. Having seen every cell without a match, return `False`.

## Python Code

```python
from typing import List


class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        for row in matrix:
            for value in row:
                if value == target:
                    return True
        return False
```

## Time Complexity

The outer loop runs `m` times, and for each row the inner loop runs `n` times, doing one
integer comparison per cell. That is `m * n` comparisons in the worst case (target absent, or
present in the last cell), so **O(mn)**. At the constraint ceiling that is `300 * 300 = 90,000`
comparisons.

## Space Complexity

**O(1)** auxiliary. We iterate over the existing rows and hold one value at a time; nothing is
allocated that scales with `m` or `n`.

## Why This Approach Is Too Slow / Not Ideal

Be precise here, because the usual line — "it times out" — is **false for this problem**.
90,000 comparisons in Python is on the order of a few milliseconds; this brute force passes
LeetCode. The problem with it is not the clock, it is that every comparison it makes is
information it immediately throws away.

Concretely, on the sample matrix with `target = 5`: the very first useful probe of the
last column, `matrix[0][4] = 15`, is greater than 5. Because column 4 ascends downward, that
one comparison already proves all five cells of column 4 exceed 5. The scan proves it and then
visits `19`, `22`, `24` and `30` anyway. Same story per row: after reading `matrix[3][0] = 10`
and finding it above the target, the entire remainder of row 3 is known to be above the target,
and the scan reads all of it.

That is the wasted work in one sentence: **the scan re-derives, cell by cell, facts that a
single comparison had already established for a whole row or column.**

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Not "repeated" in the usual sense of recomputing a sum — repeated in the sense of *re-proving*.
Every cell read costs one comparison and yields one bit about one cell. But the sortedness
means a comparison at `(i, j)` is logically worth far more: if `matrix[i][j] > target` then
every cell in the down-right rectangle — up to `(m - i) * (n - j)` of them — is also greater
than the target, and none of them can ever be the answer. The linear scan collects a bit's
worth of value from a comparison that was capable of eliminating thousands of cells.

## What information do I wish I had?

> "I wish I could pick a cell where the outcome of the comparison, **whichever way it goes**,
> lets me cross out an entire row or an entire column — so that after `k` comparisons I have
> eliminated `k` whole lines instead of `k` cells."

Notice the phrase "whichever way it goes". That is the requirement that filters the candidate
probe positions down to almost nothing. A probe whose `>` branch is powerful and whose `<`
branch is useless — the top-left corner — cannot give a worst-case guarantee, because an
adversary just always sends you down the useless branch.

## What data structure or technique provides that?

None. This is one of those problems where the answer is not a data structure at all; it is a
**choice of where to stand**, and that is worth recognising as its own category of technique
(the literature calls it *saddleback search*).

Work backwards from the wish. To delete a whole column with one comparison, I need a cell that
is the **minimum of its column**, so that "this cell is too big" upgrades to "the whole column
is too big". A column's minimum is its topmost surviving cell. To delete a whole row with the
same comparison, I need that same cell to be the **maximum of its row**, so that "this cell is
too small" upgrades to "the whole row is too small". A row's maximum is its rightmost surviving
cell.

Topmost **and** rightmost: that is the **top-right corner**. There is exactly one such cell,
and by mirroring the argument (maximum of its column, minimum of its row) the **bottom-left
corner** works too. No other cell in the grid has this property, which is why "start at the
corner" is not an arbitrary trick — it is forced by the requirement.

And critically, after deleting a row or a column, the survivors still form a **rectangle**, and
that rectangle still has a top-right corner. The procedure feeds itself. That is why this is a
loop and not a recursion tree.

## What complexity does that remove?

Each comparison now retires an entire line rather than a single cell. There are `m` rows and
`n` columns, so we can perform at most `m + n` such retirements before nothing is left:
**O(mn) → O(m + n)**, with space still `O(1)`.

For the constraint ceiling that is 90,000 comparisons down to at most 599. And unlike a hash
set or a prefix table, we buy this with no memory at all — the trade here is not time-for-space,
it is *time for a smarter probe position*.

An honest intermediate worth mentioning to the interviewer: you could binary search each row
independently, which is `O(m log n)` — 2,700 comparisons at the ceiling, better than 90,000 but
worse than 599. It is the right answer for a very wide matrix, and I come back to it in
sections 11 and 21.

---

# 7. Optimal Approach

## Core Idea

Keep a **candidate rectangle** of cells that could still contain the target, and always stand
at its top-right corner. Compare that corner against the target:

- equal → found it, return `True`;
- corner **greater** than target → its whole column is greater, delete the column
  (`col -= 1`);
- corner **smaller** than target → its whole row is smaller, delete the row (`row += 1`).

Repeat until the rectangle is empty, then return `False`. The path traced by `(row, col)`
walks down and to the left in a staircase, which is where the name comes from.

## Why This Works

Both moves are justified by exactly one sortedness property each, and the two properties are
exactly the two we were given:

- deleting a column uses **column** sortedness (the corner is the smallest surviving cell in
  its column, so everything below it in that column is at least as large);
- deleting a row uses **row** sortedness (the corner is the largest surviving cell in its row,
  so everything to its left in that row is at most as large).

Nothing is ever deleted that could have held the target, so a `False` at the end is trustworthy;
and a `True` is only returned when we are literally looking at a cell equal to the target, so
it is trustworthy too.

## Invariant

**At the top of every loop iteration, if `target` appears anywhere in the matrix then it
appears inside the rectangle `rows [row .. m-1] × cols [0 .. col]`, and `(row, col)` is that
rectangle's top-right corner.**

Two consequences fall out of it:

- `matrix[row][col]` is the maximum of the surviving part of row `row` and the minimum of the
  surviving part of column `col` — which is precisely what makes both branches valid.
- The rectangle only ever shrinks, and shrinks by a full line each iteration, so the loop
  cannot revisit a cell and cannot fail to terminate.

---

# 8. Step-by-Step Optimal Algorithm

1. If the matrix is empty or its first row is empty, return `False`. (Not reachable under the
   given constraints, but it makes the function total and costs one line.)
2. Record `rows = len(matrix)` and `cols = len(matrix[0])`.
3. Set `row = 0` and `col = cols - 1` — the top-right corner of the whole matrix.
4. While `row < rows` **and** `col >= 0` (both bounds are required — see section 16):
5. &nbsp;&nbsp;Read `current = matrix[row][col]`.
6. &nbsp;&nbsp;If `current == target`, return `True`.
7. &nbsp;&nbsp;If `current > target`, the whole of column `col` from `row` down is too large:
   do `col -= 1`.
8. &nbsp;&nbsp;Otherwise `current < target`, so the whole of row `row` from `col` leftwards is
   too small: do `row += 1`.
9. If the loop exits, the candidate rectangle is empty, so return `False`.

Note that steps 7 and 8 are the only two ways out of the loop body besides returning, and each
one moves exactly one pointer by exactly one step. That is what bounds the runtime.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        if not matrix or not matrix[0]:
            return False

        rows, cols = len(matrix), len(matrix[0])
        row, col = 0, cols - 1          # start at the top-right corner

        while row < rows and col >= 0:
            current = matrix[row][col]
            if current == target:
                return True
            if current > target:
                col -= 1                # this whole column is > target
            else:
                row += 1                # this whole row is < target

        return False
```

---

# 10. Optimal Complexity

## Time Complexity

**O(m + n).** Derive it from the pointer movement rather than asserting it. `row` starts at
`0`, only ever increases, and the loop stops once it reaches `m` — so it can move at most `m`
times. `col` starts at `n - 1`, only ever decreases, and the loop stops once it drops below
`0` — so it can move at most `n` times. Every iteration of the loop body either returns
immediately or performs exactly one of those two moves. Therefore the number of iterations is
bounded by `m + n`, and since each iteration does one array read and at most two integer
comparisons, the total is `O(m + n)`.

The bound is tight, and you can see it: on the sample 5×5 matrix with `target = 20` the walk
takes exactly `9 = m + n - 1` probes before it runs off the bottom edge. The `-1` is because
the first probe consumes no move, so the longest possible walk is `m + n - 1` cells.

For comparison at the constraint ceiling: brute force `90,000`, per-row binary search
`300 * log2(300) ≈ 2,470`, staircase `≤ 599`.

## Space Complexity

**O(1)** auxiliary. Two integer indices and one temporary value. No recursion, so no stack
either — which is a real advantage over the divide-and-conquer variant of this problem, which
recurses `O(log n)` deep with three live sub-calls per frame.

---

# 11. Why Is This Optimal?

It is the standard interview-optimal solution, and for a roughly square matrix it is
asymptotically optimal — but the honest statement needs both halves.

**The lower bound.** For an `n × n` matrix, any correct algorithm must examine at least `n`
cells in the worst case. Here is the adversary construction, which is concrete enough to
sketch on a whiteboard. Build `matrix[i][j] = 10 * (i + j)`:

```
 0  10  20
10  20  30
20  30  40
```

Set `target = 20`, and now let each of the three anti-diagonal cells — `(0,2)`, `(1,1)`,
`(2,0)`, all sitting at base value 20 — independently be either `20` or `21`. Every one of the
`2^3` resulting matrices is still row-sorted and column-sorted, because each anti-diagonal cell
has `10 * (k-2)` to its left/above and `10 * k` to its right/below, and both `20` and `21` sit
strictly between those. The cells are in distinct rows *and* distinct columns, so no sortedness
constraint ties any two of them together — they really are free.

An algorithm that answers `False` without probing all three has left one cell unexamined, and
the adversary sets that cell to `20`. So `n` probes are necessary: **Ω(min(m, n))**. Our
algorithm uses `O(m + n)`, which for `m = n` is `Θ(n)` — matching the bound up to a constant
factor of about 2. (I verified all `2^k` variants of this family for `k` up to 6 are legal
matrices in the verification script.)

**Where it is *not* optimal.** `O(m + n)` is wrong to call optimal for skewed shapes. If
`m = 1` and `n = 300`, the staircase does up to 300 probes while a plain binary search of that
single row does 9. The genuinely optimal bound for `m <= n` is `Θ(m log(2n / m))`, which
collapses to `Θ(n)` for a square matrix (agreeing with the staircase) and to `Θ(log n)` for a
single row (agreeing with binary search). The per-row binary search of section 21 gets
`O(m log n)`, which is close to that and beats the staircase whenever `m log n < m + n`,
i.e. when the matrix is much wider than it is tall.

For LeetCode's `m, n <= 300` the difference never matters, and the staircase is the answer to
give — it is `O(1)` space, has no binary-search off-by-ones, and is six lines. But claiming it
is optimal *in general* is an overclaim, and a sharp interviewer will push on the `1 × n` case.

---

# 12. Correctness Reasoning

The whole proof is the invariant from section 7 plus two elimination lemmas. Write
`R = [row .. m-1]` for the surviving rows and `C = [0 .. col]` for the surviving columns, so
the candidate rectangle is `R × C` and `(row, col)` is its top-right corner.

**Base case.** Initially `row = 0` and `col = n - 1`, so `R × C` is the entire matrix and
`(0, n-1)` is its top-right corner. The invariant holds trivially.

**Lemma A — a `>` comparison eliminates exactly one full column.**
Suppose `matrix[row][col] > target`. Take any surviving cell in column `col`, that is any
`(i, col)` with `i ∈ R`, so `i >= row`. Column `col` is sorted ascending top → bottom, hence
`matrix[i][col] >= matrix[row][col] > target`. So **no** surviving cell of column `col` equals
the target. Dropping that column preserves the invariant, the survivors `R × [0 .. col-1]` are
still a rectangle, and `(row, col - 1)` is its top-right corner. The number of cells discarded
is `|R| = m - row` — one full column of the candidate rectangle, no more and no less: we did
not touch any other column, and we removed every cell of this one.

**Lemma B — a `<` comparison eliminates exactly one full row.**
Suppose `matrix[row][col] < target`. Take any surviving cell in row `row`, that is any
`(row, j)` with `j ∈ C`, so `j <= col`. Row `row` is sorted ascending left → right, hence
`matrix[row][j] <= matrix[row][col] < target`. So **no** surviving cell of row `row` equals the
target. Dropping that row preserves the invariant, the survivors `[row+1 .. m-1] × C` are still
a rectangle, and `(row + 1, col)` is its top-right corner. The number of cells discarded is
`|C| = col + 1` — one full row of the candidate rectangle, exactly.

**Termination and the step bound.** The three branches of the loop body are: return `True`,
apply Lemma A, apply Lemma B. The latter two each shrink the rectangle by one full line, so the
quantity `(m - row) + (col + 1)` — the number of surviving lines — strictly decreases every
iteration and starts at `m + n`. It cannot decrease forever, so the loop runs at most `m + n`
times and always terminates. This *is* the complexity proof from section 10, and it is the same
argument: one comparison, one line.

**No false negatives.** When the loop exits, either `row = m` (`R` empty) or `col = -1`
(`C` empty), so the candidate rectangle is empty. By the invariant, if the target were present
anywhere in the matrix it would be in that rectangle. It is empty, so the target is absent, and
`False` is correct.

**No false positives.** `True` is returned only from the branch `current == target`, where
`current` is a genuine cell of the input at coordinates `(row, col)`. A witness exists, so the
answer is right.

**Duplicates need no handling.** Both lemmas use only `<=` / `>=` reasoning along a line, which
is exactly what non-decreasing order gives. If several cells hold the target, the walk finds
whichever one it reaches first; since we only report a boolean, they are interchangeable.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| 1×1 matrix | `[[7]]`, target `7` / `8` | Loop that never executes because `col = cols - 1 = 0` is mishandled | Start is `(0, 0)`; one comparison returns `True`, or moves a pointer out of range and returns `False` |
| Single row (`m = 1`) | `[[1,3,5,7,9]]`, target `8` | Assuming you can always move down | The `>` branch fires repeatedly and walks leftwards; `col` reaches `-1` and the loop exits with `False` |
| Single column (`n = 1`) | `[[1],[3],[5],[7]]`, target `4` | Starting at `col = cols` instead of `cols - 1` | Start is `(0, 0)`; the `<` branch walks downwards until `row = m` |
| Target below the global minimum | sample matrix, target `-10^9` | Missing the `col >= 0` guard → negative indices wrap around in Python | `col` is decremented `n` times to `-1`, the guard stops the loop, `False` returned |
| Target above the global maximum | sample matrix, target `10^9` | Missing the `row < rows` guard → `IndexError` on `matrix[m]` | `row` is incremented `m` times to `m`, the guard stops the loop, `False` returned |
| Target is the starting cell | sample matrix, target `15` | Checking equality only *after* moving a pointer | Equality is tested before either move, so the very first probe returns `True` |
| Target at the bottom-left corner | sample matrix, target `18` | Nothing breaks, but this is the longest walk | Takes the full `m + n - 1` staircase; both branches are exercised |
| Duplicates everywhere | `[[1,1,1],[1,1,1],[1,1,2]]`, target `1` | Assuming strict increase and using `>=` / `<=` in the branches | Both lemmas hold for non-decreasing order; the first equal cell hit returns `True` |
| Negatives and zero | `[[-9,-5,-1],[-8,-4,0],[-3,-2,6]]`, target `0` | Sign errors, or using `abs()`-style reasoning | Only order comparisons are used, never arithmetic on values |

---

# 14. Dry Run the Optimal Solution

The sample matrix, `target = 20` (the answer is `False`, and this is the longest possible walk
for a 5×5 grid — exactly `m + n - 1 = 9` probes):

```
 1   4   7  11  15
 2   5   8  12  19
 3   6   9  16  22
10  13  14  17  24
18  21  23  26  30
```

| step | (row, col) | value | vs 20 | candidate rows | candidate cols | action |
| ---: | ---------- | ----: | ----- | -------------- | -------------- | ------ |
| 1 | (0, 4) | 15 | `<` | 0–4 | 0–4 | row 0 is all `< 20` → `row = 1` |
| 2 | (1, 4) | 19 | `<` | 1–4 | 0–4 | row 1 is all `< 20` → `row = 2` |
| 3 | (2, 4) | 22 | `>` | 2–4 | 0–4 | col 4 is all `> 20` → `col = 3` |
| 4 | (2, 3) | 16 | `<` | 2–4 | 0–3 | row 2 is all `< 20` → `row = 3` |
| 5 | (3, 3) | 17 | `<` | 3–4 | 0–3 | row 3 is all `< 20` → `row = 4` |
| 6 | (4, 3) | 26 | `>` | 4–4 | 0–3 | col 3 is all `> 20` → `col = 2` |
| 7 | (4, 2) | 23 | `>` | 4–4 | 0–2 | col 2 is all `> 20` → `col = 1` |
| 8 | (4, 1) | 21 | `>` | 4–4 | 0–1 | col 1 is all `> 20` → `col = 0` |
| 9 | (4, 0) | 18 | `<` | 4–4 | 0–0 | row 4 is all `< 20` → `row = 5` |

`row = 5 = m`, the loop condition fails, return `False`. Nine probes read nine cells and
retired all ten lines of a twenty-five-cell matrix.

The successful case, `target = 5`:

| step | (row, col) | value | vs 5 | action |
| ---: | ---------- | ----: | ---- | ------ |
| 1 | (0, 4) | 15 | `>` | drop column 4 → `col = 3` |
| 2 | (0, 3) | 11 | `>` | drop column 3 → `col = 2` |
| 3 | (0, 2) | 7 | `>` | drop column 2 → `col = 1` |
| 4 | (0, 1) | 4 | `<` | drop row 0 → `row = 1` |
| 5 | (1, 1) | 5 | `=` | return `True` |

---

# 15. How I Would Explain This While Coding

> "The baseline is scanning all 90,000 cells, and it does pass — but it ignores both things I
> was told about the matrix. What I want is a probe where the comparison result is useful no
> matter which way it goes.
>
> The top-left corner is no good: it's the smallest in its row *and* the smallest in its
> column, so if it's less than my target I've ruled out one cell and learned nothing. I need a
> cell that's extreme in opposite directions — biggest in its row so 'too small' kills the row,
> smallest in its column so 'too big' kills the column. That's the top-right corner.
>
> So I keep two pointers, `row` starting at 0 and `col` starting at the last column, and they
> always mark the top-right corner of the sub-rectangle that could still contain the target. If
> the corner is too big I decrement `col`; if it's too small I increment `row`; if it's equal
> I'm done. Both pointers only move one way, `row` at most `m` times and `col` at most `n`
> times, so the loop runs at most `m + n` times — that's the whole complexity argument. Constant
> space, two indices.
>
> One thing I'll say explicitly: this is *not* the same problem as `Search a 2D Matrix`. There,
> each row starts above where the previous one ends, so the flattened matrix is sorted and you
> binary search it in `log(mn)`. Here row 1 starts at 2 while row 0 ended at 15, so that
> approach gives wrong answers, not just slow ones."

---

# 16. How I Should Code It in an Interview

1. Write the empty-matrix guard first and move on — do not debate it, it is one line.
2. Name `rows` and `cols` before the loop. Reading `len(matrix[0])` inside the loop is both
   noisier and easier to typo as `len(matrix)`.
3. Initialise `row, col = 0, cols - 1` and **say "top-right corner" out loud as you type it**.
   This is the one line an interviewer is watching for.
4. Write the loop condition with **both** bounds: `while row < rows and col >= 0`.
5. Test equality **first**, before either directional branch.
6. `current > target` → `col -= 1`; `else` → `row += 1`.

Order-of-operations traps that actually bite here:

> **Both loop bounds are mandatory, and dropping either one fails silently-ish rather than
> loudly.** If you write only `while row < rows`, then on a target below the matrix minimum
> `col` goes negative — and Python does not raise on that, it wraps around to the far right of
> the row. The walk starts re-reading columns it already eliminated, and only crashes with
> `IndexError` once `col` passes `-cols`. I ran both broken variants against the sample matrix:
> `while row < rows` alone throws `IndexError` on `target = 0`, and `while col >= 0` alone
> throws `IndexError` on `target = 99`. Neither returns a wrong boolean, but neither is a
> program you want to be debugging in front of someone.

> **Check equality before you move.** If you write `if current >= target: col -= 1` you will
> step off a matching cell and answer `False` for a target that is present — for instance
> `target = 15` on the sample matrix, which sits on the very first probe.

> **Get the two directions the right way round.** The mnemonic that survives interview nerves:
> *too big → the whole column beneath me is too big → move left; too small → the whole row to
> my left is too small → move down.* If you swap them, `[[1,4],[2,5]]` with `target = 4` walks
> off immediately and reports `False`.

If you prefer to start at the **bottom-left** instead, the mirrored code is
`row, col = rows - 1, 0`, with `current > target → row -= 1` and `current < target → col += 1`.
Pick one and be able to justify it; do not try to remember both under pressure.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
matrix = [[1,4,7,11,15],[2,5,8,12,19],[3,6,9,16,22],[10,13,14,17,24],[18,21,23,26,30]]
target = 5
Expected: True
The official happy path. Catches a reversed comparison, since a swapped pair of branches
walks off the grid immediately here instead of finding the 5 at (1, 1).
```

```text
matrix = [[1,3],[2,4]], target = 2
Expected: True
The LC 74 trap in its smallest form. Flatten row-major and you get [1,3,2,4], which is not
sorted; a binary search over indices 0..3 probes index 1 (value 3 > 2), moves left, probes
index 0 (value 1 < 2), and returns False. The staircase walks (0,1)=3 > 2 -> col 0,
(0,0)=1 < 2 -> row 1, (1,0)=2 -> True.
```

```text
matrix = [[1,3,5,7,9]], target = 8      # single row
matrix = [[1],[3],[5],[7]], target = 4  # single column
Expected: False for both
Degenerate shapes. Catches an initial `col = cols` off-by-one and any assumption that both
moves are always available.
```

```text
matrix = [[1,4,7,11,15],[2,5,8,12,19],[3,6,9,16,22],[10,13,14,17,24],[18,21,23,26,30]]
target = 0    then    target = 99
Expected: False for both
Target outside the value range in both directions. These are the two cases that expose a
missing loop bound: the first drives col to -1, the second drives row to m.
```

```text
matrix = [[1,1,1],[1,1,1],[1,1,2]], target = 1
Expected: True
All-duplicate matrix. Catches strict `<` / `>` reasoning that assumes distinct values, and
confirms the walk does not stall when equal values sit along the path.
```

---

# 18. Common Interview Mistakes

- **Flattening the matrix and binary searching it** — importing the *Search a 2D Matrix* (LC 74)
  solution wholesale. This is the defining mistake of this problem. Minimal counterexample:
  `matrix = [[1,3],[2,4]]`, `target = 2`. Row-major flattening gives `[1, 3, 2, 4]`, which is
  not sorted, and the binary search returns `False` even though `2` sits at `(1, 0)`. Before
  reaching for that solution, check whether the statement promises *"the first integer of each
  row is greater than the last integer of the previous row"*. Here it does not.
- **Starting at the top-left or bottom-right corner.** Both are extreme in the same direction
  for row and column, so one branch eliminates everything and the other eliminates one cell.
  Candidates who start at `(0, 0)` usually end up recursing into two subproblems and producing
  something exponential or badly analysed.
- **Probing the middle of the matrix and expecting a clean halving.** The `<=` region and the
  `>=` region of an interior cell are two opposite rectangles; the survivors form an L-shape,
  not a rectangle. That is the seed of a legitimate divide-and-conquer algorithm, but it is
  `O(n^1.58)`, not `O(log mn)`, and it is far harder to get right than the staircase.
- **Claiming `O(log(mn))`.** There is no `log` here. Section 11's adversary family shows `Ω(n)`
  cells must be examined for a square matrix, so no algorithm can be logarithmic in `mn`.
- **Omitting `col >= 0` from the loop condition.** Python's negative indexing turns this into a
  wrap-around walk rather than an immediate error, which is worse than a crash.
- **Binary searching every row and calling it optimal.** `O(m log n)` is a genuinely good
  answer and worth knowing, but it is not the `O(m + n)` the interviewer is looking for on a
  square-ish matrix — and it uses `O(1)` space too, so it does not even trade anything away.
- **Saying the brute force "times out".** It does not, at `m, n <= 300`. Justify the optimal
  solution by the information being wasted, not by an imagined TLE — an interviewer who knows
  the constraints will catch that.

---

# 19. Pattern Recognition

## Main Pattern

**Staircase / saddleback search:** in a structure that is monotone along two axes, stand at the
corner where the two monotonicities point in *opposite* directions, and let each comparison
retire an entire line.

## What clues should make me think of it?

- The input is 2-D and you are told about **two separate orderings**, one per axis — rather
  than one global ordering.
- The brute force is `O(mn)` and the natural target is `O(m + n)`; that gap "quadratic to sum
  of dimensions" is the fingerprint of a monotone walk, not of a binary search (which would
  give a `log`).
- The question is a **monotone predicate** over the grid — "is this cell `>= target`?" — whose
  true/false boundary is a staircase running from the bottom-left to the top-right.
- You want `O(1)` space and no recursion.

The same walk answers *counting* questions, not just membership: LC 1351 (*Count Negative
Numbers in a Sorted Matrix*) is this exact staircase with `count += remaining cells in the row`
instead of a return.

## When should I NOT use this pattern?

- When the matrix has the **stronger LC 74 property** (each row starts above where the previous
  row ended). Then it is one sorted array and `O(log(mn))` binary search beats `O(m + n)`.
- When the matrix is **very skewed**, `m << n`. Per-row binary search at `O(m log n)` is better,
  and in the extreme `m = 1` the staircase degenerates to a linear scan of a sorted array —
  embarrassing.
- When only **one** axis is sorted. The pattern needs both monotonicities; with rows sorted
  only, binary search each row and accept `O(m log n)`.
- When you need something the walk cannot see, like the *k*-th smallest directly. Then the
  walk becomes a subroutine (count cells `<= x`) inside a binary search on the value, not the
  algorithm itself.

## Related pattern

**Two pointers converging under a monotone condition.** The staircase is exactly that idea
lifted into two dimensions: one pointer per axis, each moving only one way, total movement
bounded by the sum of the ranges. If you can already see why *Container With Most Water* is
`O(n)` — "the shorter side can never do better, so retire it" — this is the same accounting
argument, with "shorter side" replaced by "line proven out of range".

---

# 20. Interview Follow-Ups

**"Return the coordinates instead of a boolean."**
Change `return True` to `return [row, col]` and the final `return False` to `return [-1, -1]`.
Nothing else moves. Note that the cell you find is not necessarily the topmost or leftmost
occurrence if duplicates exist — if they want a specific one, say so and the walk needs an extra
sweep along the matching line.

**"Count how many entries are less than `target`."**
Same walk, no early exit. Standing at `(row, col)`: if `matrix[row][col] < target` then all
`col + 1` cells to the left in that row are too, so add `col + 1` and move down; otherwise move
left. Still `O(m + n)`. This is LC 1351 with the sign flipped.

**"Find the k-th smallest element in the matrix."**
That is LC 378. Binary search on the *value* between `matrix[0][0]` and `matrix[m-1][n-1]`, and
for each candidate value use the counting walk above to get "how many cells are `<= x`" in
`O(m + n)`. Total `O((m + n) · log(max - min))`. This is the standard reason the staircase is
worth having in your hands as a *subroutine*, not just as an answer.

**"What if `searchMatrix` is called `q` times on the same matrix?"**
Then preprocessing wins. Build a `set` of every value once for `O(mn)` time and `O(mn)` space,
and answer each query in `O(1)`. The crossover is roughly `q · (m + n) > mn`, i.e.
`q > mn / (m + n)` — about 150 queries for a 300×300 grid. Worth stating as a trade rather than
picking one blindly.

**"What if `m` is 1 or 2 and `n` is a million?"**
Then use per-row binary search, `O(m log n)`. Say this before the interviewer says it — see
section 11.

**"What if the columns were sorted descending instead of ascending?"**
Flip which corner you start from. Sorted rows ascending + columns descending means the
**bottom-right** corner is the maximum of its row and the minimum of its column, so start
there. The pattern is always "find the corner where the two monotonicities disagree".

---

# 21. Alternative Optimal Approach

**Binary search each row, narrowing the right-hand bound as you descend.**

Worth knowing because it is the better answer for wide matrices and because it shows you can
still exploit column sortedness even inside a row-by-row method: once a binary search in row
`i` establishes that everything from index `p` rightwards exceeds the target, column
sortedness means the same is true in every row below, so later searches never need to look past
`p`.

```python
from typing import List


class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        cols = len(matrix[0])
        right = cols - 1                # no row needs to be searched past here

        for row in matrix:
            if row[0] > target:
                break                   # every later row starts even higher
            if row[right] < target:
                continue                # target cannot be in this row's prefix

            low, high = 0, right
            while low <= high:
                mid = (low + high) // 2
                if row[mid] == target:
                    return True
                if row[mid] < target:
                    low = mid + 1
                else:
                    high = mid - 1

            right = high if high >= 0 else 0
        return False
```

- Time: **O(m log n)** in the worst case — `m` rows, each binary searched over at most `n`
  columns. The `right` narrowing and the two early exits help a lot in practice but do not
  change the worst case.
- Space: **O(1)**.

Why the staircase is still the answer to give for a square matrix: `m + n = 600` beats
`m log n ≈ 2470` at the constraint ceiling, and the staircase has no binary-search boundary
conditions to get wrong under pressure. Why this one is worth carrying anyway: for `m = 1` it
is `O(log n)` where the staircase is `O(n)`, and it is the natural answer when only the rows
are sorted.

There is a third approach — recursive divide and conquer, partitioning the matrix around the
middle column and discarding one of the four quadrants each time — which runs in
`O(n^(log_4 3)) ≈ O(n^1.58)` for a square matrix. It is asymptotically **worse** than the
staircase, uses `O(log n)` stack, and is much harder to write correctly. Know that it exists so
you can name it and dismiss it; do not code it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Staircase (saddleback) search from the top-right corner
**Brute Force:** Scan every cell, ignoring both sortedness properties
**Brute Time:** O(mn) — 90,000 cells at the constraint ceiling, which does actually pass
**Bottleneck:** Each comparison proves something about a whole row or column, and the scan
discards that and re-derives it cell by cell
**Key Insight:** The top-right cell is the **maximum of its row** and the **minimum of its
column**, so `>` kills the whole column and `<` kills the whole row — both branches decisive.
Top-left and bottom-right are extreme in the same direction on both axes, so one branch kills
everything and the other kills nothing.
**Optimal Algorithm:** `row = 0, col = n-1`; equal → `True`; `>` → `col -= 1`; `<` → `row += 1`;
loop while `row < m and col >= 0`
**Optimal Time:** O(m + n) — `row` moves ≤ m times, `col` moves ≤ n times, one move per
iteration; longest walk is exactly `m + n - 1`
**Optimal Space:** O(1)
**Invariant:** If the target exists it lies in `rows [row..m-1] × cols [0..col]`, and
`(row, col)` is that rectangle's top-right corner
**Main Edge Case:** Target outside the value range in either direction — needs **both** loop
bounds, since a negative `col` silently wraps in Python
**Main Coding Trap:** This is **not** LC 74. The flattened matrix is not sorted
(`[[1,3],[2,4]]`, target `2` → flattened binary search wrongly says `False`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, and no
notebooks. Searching by problem title, by the LeetCode slug `search-a-2d-matrix-ii`, and by the
normalised filename `107_search_a_2d_matrix_ii` turned up nothing to compare against.

If an implementation shows up here later, four things decide whether it is right: (a) does it
start at the top-right or bottom-left corner rather than `(0, 0)`; (b) does the loop condition
carry **both** `row < rows` and `col >= 0`, since a missing column bound wraps silently in
Python instead of raising; (c) does it test equality before moving a pointer, which is what
makes `target = 15` on the sample matrix work; and (d) does it avoid flattening the matrix into
a single binary search, which is the LC 74 algorithm and is simply wrong for this input class.

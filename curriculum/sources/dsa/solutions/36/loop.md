# 36. Valid Sudoku: model 7-step loop

[LeetCode 36](https://leetcode.com/problems/valid-sudoku/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (hash sets, grid indexing from the matrices coverage lesson).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- The board is always 9 × 9; each cell holds a digit `'1'` to `'9'` or `'.'` [Likely].
- The input size is fixed, so every method is O(1) in the strict sense; compare methods by how many times they touch each cell (in terms of the side length n = 9) [Certain].

**Common wrong turn here:** thinking the task is to solve the sudoku; only the filled cells are checked.

## 2. Contract
- **Input:** `board`, a 9 × 9 list of one-character strings.
- **Output:** `True` if no digit repeats within any row, any column, or any of the nine 3 × 3 boxes, considering filled cells only [Certain].
- **Edge cases the output must handle:**
  - an empty board: `True`;
  - a repeat only within a box (not in a row or column);
  - a board that follows the rules but cannot be completed: still `True`;
  - repeats in a column.

**Common wrong turn here:** computing the box index as `r // 3 + c // 3`, which maps different boxes to the same index.

## 3. Brute force
For each filled cell, scan its row, its column and its box for the same digit elsewhere. About 81 × 24 comparisons, O(n^3) in the side length [Certain].

**Common wrong turn here:** comparing a cell with itself during the scan and reporting every digit as a repeat.

## 4. Target complexity
One pass over the 81 cells, O(n^2) in the side length [Certain].

**Common wrong turn here:** three separate passes (rows, columns, boxes); still O(n^2) and fine, but one pass with three sets per cell is simpler to get right.

## 5. Redundancy
> The brute force rescans the same row, column and box for every filled cell in it, though a set per row, column and box records each digit once.

**Common wrong turn here:** saying "it checks empty cells"; skipping them is trivial and does not change the order of work.

## 6. Tool and invariant
> Twenty-seven sets, one per row, column and box (box index `(r // 3) * 3 + c // 3`): after a cell is visited its digit is in all three of its sets, so a digit already present in any of them is a repeat.

**Common wrong turn here:** adding the digit to the sets before testing membership, which reports every digit as a repeat.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Make `rows`, `cols`, `boxes`: nine empty sets each.
2. For each cell `(r, c)` with digit `d` (skip `'.'`): compute `b = (r // 3) * 3 + c // 3`; if `d` is in `rows[r]`, `cols[c]` or `boxes[b]`, return `False`; else add it to all three.
3. Return `True`.

The table writes each board as nine row strings; the checker turns them into the 9 × 9 list.

| Input | Expected | What it catches |
|---|---|---|
| `rows = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]` | `True` | a valid partial board |
| `rows = ["83..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]` | `False` | a column repeat (two 8s in column 0) |
| `rows = [".........", ".........", ".........", ".........", ".........", ".........", ".........", ".........", "........."]` | `True` | an empty board |
| `rows = ["1........", ".1.......", ".........", ".........", ".........", ".........", ".........", ".........", "........."]` | `False` | a repeat only within a box |
| `rows = ["12345678.", "........9", ".........", ".........", ".........", ".........", ".........", ".........", "........."]` | `True` | valid but impossible to complete |

**Common wrong turn here:** testing only the two boards from the page, neither of which isolates a box-only repeat.

## If you got stuck
- **At step 3:** a comprehension gap. Re-read "only the filled cells need to be validated"; solvability is not asked.
- **At step 5:** the real algorithmic difficulty here is small: it is the membership move of Day 3, once per unit.
- **At step 7:** an implementation problem. The box index formula, and test-before-add; try the box-only repeat board.

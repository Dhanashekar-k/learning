# Sudoku Solver: model 7-step loop

[Sudoku Solver (LeetCode 37, Striver A2Z item)](https://leetcode.com/problems/sudoku-solver/) · Day 20, optional · Tools allowed: Days 1 to 20 (backtracking with constraints and pruning, Day 20)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 9 × 9 board of digits and '.'; exactly one solution [Likely].
- Backtracking with row, column and box sets; choosing the most constrained cell first keeps the search small [Likely].

**Common wrong turn here:** checking a placement by scanning the row, column and box each time (works but slower).

## 2. Contract
- **Input:** `board`, modified in place.
- **Output:** nothing; the board is filled with the unique solution [Certain].
- **Edge cases the output must handle:**
  - an almost-full board;
  - a board needing deep backtracking;
  - rows already complete.

**Common wrong turn here:** returning a new board.

## 3. Brute force
Fill empty cells in reading order, trying digits 1-9 and checking validity by scanning the row, column and box. Time exponential, space O(81) [Certain].

**Common wrong turn here:** not undoing a placement after a failed branch.

## 4. Target complexity
Exponential in the worst case, fast in practice with constraint sets and the most-constrained-cell heuristic [Likely].

**Common wrong turn here:** expecting a polynomial algorithm for general Sudoku.

## 5. Redundancy
> Scanning the row, column and box for every trial repeats work, though three arrays of sets (or bitmasks) answer 'is d allowed here?' in O(1), and filling the cell with the fewest options first shrinks the tree.

**Common wrong turn here:** not naming the constraint sets.

## 6. Tool and invariant
> rows[r], cols[c], boxes[b] hold the digits already placed; a digit is allowed at (r, c) when it is in none of them; place, recurse, and remove on failure.

**Common wrong turn here:** the box index: it is (r // 3) · 3 + c // 3.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build the three set arrays and the list of empty cells.
2. Recursively pick the empty cell with the fewest allowed digits and try each.
3. Stop at the first complete fill.

| Input | Expected | What it catches |
|---|---|---|
| `board = [["5","3",".",".","7",".",".",".","."],["6",".",".","1","9","5",".",".","."],[".","9","8",".",".",".",".","6","."],["8",".",".",".","6",".",".",".","3"],["4",".",".","8",".","3",".",".","1"],["7",".",".",".","2",".",".",".","6"],[".","6",".",".",".",".","2","8","."],[".",".",".","4","1","9",".",".","5"],[".",".",".",".","8",".",".","7","9"]]` | `[["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]` | the classic puzzle |
| `board = [["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","."]]` | `[["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]` | one cell missing |
| `board = [[".","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]` | `[["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]` | first cell missing |
| `board = [[".",".",".","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]` | `[["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]` | a row prefix missing |

**Common wrong turn here:** no near-complete board test.

## If you got stuck
- **At step 3:** a comprehension gap. Which cell of the classic puzzle has the fewest options?
- **At step 5:** the real algorithmic difficulty. How do you test a digit in O(1)?
- **At step 7:** an implementation problem. Undo placements when a branch fails.

# 51. N-Queens: model 7-step loop

[LeetCode 51](https://leetcode.com/problems/n-queens/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (constraint backtracking, Days 19 and 20).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `1 ≤ n ≤ 9` [Likely].
- Placing one queen per row with column and diagonal checks explores far fewer than n! boards (n = 9 has 352 solutions); checking all C(81, 9) placements would be hopeless [Certain].

**Common wrong turn here:** scanning the board to test each placement (O(n) per check) instead of keeping sets of attacked columns and diagonals.

## 2. Contract
- **Input:** n.
- **Output:** every board (list of n strings of `Q` and `.`) with n queens, no two attacking, any order [Certain].
- **Edge cases the output must handle:**
  - n = 1 (one board);
  - n = 2 and n = 3 (no solutions).

**Common wrong turn here:** returning `[[]]` instead of `[]` when there are no solutions.

## 3. Brute force
Try every permutation of columns (one queen per row and column) and keep those with no two queens on a diagonal. Time O(n·n!), space O(n) [Certain].

**Common wrong turn here:** forgetting one of the two diagonal directions.

## 4. Target complexity
Exponential but heavily pruned; output-sensitive in practice [Certain].

**Common wrong turn here:** expecting a polynomial algorithm for listing all solutions.

## 5. Redundancy
> The permutation method completes boards that were already broken by a diagonal clash in the first rows, though a partial placement with a clash can never be completed, so the search can backtrack at the first conflicting row.

**Common wrong turn here:** "too many permutations" without pruning partial boards.

## 6. Tool and invariant
> Place queens row by row; keep sets of used columns, `r − c` diagonals and `r + c` anti-diagonals so a square is safe exactly when none of its three keys is used; add the keys, recurse to the next row, remove them.

**Common wrong turn here:** using `r − c` for both diagonal directions.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cols`, `diag`, `anti` sets; `queens = []` (column per row).
2. `go(r)`: if `r == n`, render the board; else for each safe c: mark, append, `go(r + 1)`, unmark.
3. `go(0)`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4` | `[[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]]` | the ordinary case |
| `n = 1` | `[["Q"]]` | one queen |
| `n = 2` | `[]` | no solution |
| `n = 3` | `[]` | no solution |

**Common wrong turn here:** comparing order; the checker sorts the boards.

## If you got stuck
- **At step 3:** a comprehension gap. Solve n = 4 on paper, one row at a time.
- **At step 5:** the real algorithmic difficulty. A queen per row reduces the search; the three key sets make each safety check O(1).
- **At step 7:** an implementation problem. Two diagonal keys, `r − c` and `r + c`, and undo all three marks.

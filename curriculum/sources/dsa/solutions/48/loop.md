# 48. Rotate Image: model 7-step loop

[LeetCode 48](https://leetcode.com/problems/rotate-image/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (in-place matrix transformations from the matrices and simulation coverage lesson).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- The matrix is n × n with n between 1 and 20; values in [-1000, 1000]; the rotation must be done in place [Likely].
- Every cell moves, so Θ(n^2) time is required; the real constraint is O(1) extra space [Certain].

**Common wrong turn here:** allocating a second matrix and copying it back, which breaks the in-place rule.

## 2. Contract
- **Input:** a square matrix, modified in place; nothing returned.
- **Output (the matrix afterwards):** the original rotated 90° clockwise: new `m[i][j]` = old `m[n − 1 − j][i]` [Certain].
- **Edge cases the output must handle:**
  - n = 1 (unchanged);
  - n = 2;
  - odd n (the centre stays put);
  - negative values (irrelevant to the logic, but in the tests).

**Common wrong turn here:** rotating counter-clockwise by mistake; check the direction on a 2 × 2 example before writing any code.

## 3. Brute force
Build `rotated[j][n − 1 − i] = m[i][j]` in a new matrix and copy it back. Time O(n^2), space O(n^2) [Certain].

**Common wrong turn here:** assigning `m[j][n − 1 − i] = m[i][j]` directly in place, which overwrites values before they are read.

## 4. Target complexity
O(n^2) time (with O(1) extra space, as required) [Certain].

**Common wrong turn here:** looking for a faster method; every cell must change.

## 5. Redundancy
> The brute force builds a whole second matrix, though each cell's destination belongs to a fixed four-cell cycle that can be rotated with a single temporary value.

**Common wrong turn here:** framing it as a time problem; the waste is memory.

## 6. Tool and invariant
> A clockwise rotation is a transpose (swap `m[i][j]` with `m[j][i]` above the diagonal) followed by reversing every row; after the transpose `m[i][j]` holds old `m[j][i]`, and reversing row i moves old `m[n − 1 − j][i]` into column j.

**Common wrong turn here:** transposing over the whole matrix instead of only above the diagonal, which swaps every pair twice and undoes itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i in range(n), for j in range(i + 1, n): swap `m[i][j]` and `m[j][i]`.
2. Reverse each row in place.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]` | `[[7, 4, 1], [8, 5, 2], [9, 6, 3]]` | odd n, centre fixed |
| `matrix = [[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]]` | `[[15, 13, 2, 5], [14, 3, 4, 1], [12, 6, 8, 9], [16, 7, 10, 11]]` | even n, two layers |
| `matrix = [[1]]` | `[[1]]` | n = 1 |
| `matrix = [[1, 2], [3, 4]]` | `[[3, 1], [4, 2]]` | n = 2, direction check |
| `matrix = [[-1, 0], [0, 1]]` | `[[0, -1], [1, 0]]` | negatives |

**Common wrong turn here:** reversing the order of the rows instead of reversing each row, which gives a counter-clockwise rotation after the transpose.

## If you got stuck
- **At step 3:** a comprehension gap. Write where each cell of the 2 × 2 example goes; derive the index formula from it.
- **At step 5:** the real algorithmic difficulty. Either see the four-cell cycles, or decompose the rotation into two in-place moves (transpose, then reflect).
- **At step 7:** an implementation problem. Transpose only with `j > i`, then reverse rows, and verify the direction on 2 × 2.

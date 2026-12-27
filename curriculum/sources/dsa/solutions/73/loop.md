# 73. Set Matrix Zeroes: model 7-step loop

[LeetCode 73](https://leetcode.com/problems/set-matrix-zeroes/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (hash sets, in-place grid updates from the matrices coverage lesson).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- m and n between 1 and 200; values are 32-bit integers; modify in place; the follow-up asks for constant extra space [Likely].
- Zeroing a row and a column for every zero found costs O(m·n·(m + n)), about 1.6·10^7 cell writes at the maximum when zeros are common, which is slow in Python; O(m·n) is the target [Certain].

**Common wrong turn here:** zeroing rows and columns while scanning, so zeros you just wrote trigger more zeroing.

## 2. Contract
- **Input:** an m × n matrix, modified in place; nothing returned.
- **Output (the matrix afterwards):** every row and every column that contained a zero in the original matrix is all zeros; other cells unchanged [Certain].
- **Edge cases the output must handle:**
  - a zero in the first row or first column;
  - no zeros (unchanged);
  - every cell zero;
  - a single row or a single column.

**Common wrong turn here:** propagating from zeros created during the update rather than only from original zeros.

## 3. Brute force
Copy the matrix; for each zero in the copy, zero its row and column in the original. Time O(m·n·(m + n)), space O(m·n) [Certain].

**Common wrong turn here:** skipping the copy and reading the matrix you are writing to.

## 4. Target complexity
O(m·n) time [Certain].

**Common wrong turn here:** believing in-place forces a slower method; markers give O(m·n) in place.

## 5. Redundancy
> The brute force rewrites the same rows and columns once for every zero they contain, though it only needs to know which rows and which columns contain at least one zero.

**Common wrong turn here:** blaming the copy; even without it, repeated row and column rewrites are the cost.

## 6. Tool and invariant
> Two sets, the rows and the columns that contain an original zero, filled in a first pass that writes nothing; a second pass zeroes every cell whose row or column is in a set.

**Common wrong turn here:** combining both passes into one, which reintroduces the cascade.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. First pass: for each cell equal to 0, add its row to `rows` and its column to `cols`.
2. Second pass: set every cell with row in `rows` or column in `cols` to 0.
3. (Follow-up: store the markers in the first row and column instead of sets; see the solutions.)

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]` | `[[1, 0, 1], [0, 0, 0], [1, 0, 1]]` | the ordinary case |
| `matrix = [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]` | `[[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]` | zeros in the first row |
| `matrix = [[1]]` | `[[1]]` | no zeros |
| `matrix = [[0]]` | `[[0]]` | a single zero |
| `matrix = [[1, 0]]` | `[[0, 0]]` | a single row |
| `matrix = [[1], [0]]` | `[[0], [0]]` | a single column |

**Common wrong turn here:** in the constant-space version, using cell (0, 0) for both the first row and the first column, which zeroes a column that should survive.

## If you got stuck
- **At step 3:** a comprehension gap. Underline "original": zeros you write must not spread.
- **At step 5:** the real algorithmic difficulty here is small: what you need is two lists of indices, not a copy of the matrix.
- **At step 7:** an implementation problem. Read everything first, write second; test a zero in the first row and in the first column.

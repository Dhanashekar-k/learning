# 74. Search a 2D Matrix: model 7-step loop

[LeetCode 74](https://leetcode.com/problems/search-a-2d-matrix/) · Day 10, core · Tools allowed: Days 1 to 10 (binary search).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- m and n between 1 and 100; each row sorted; each row's first value greater than the previous row's last; values within ±10^4; O(log(m·n)) is expected [Likely].
- A full scan is 10^4 steps and passes; the sortedness across rows is what the problem is about [Certain].

**Common wrong turn here:** missing the "first of each row is greater than last of the previous row" rule, which makes the whole matrix one sorted sequence.

## 2. Contract
- **Input:** an m × n matrix and `target`.
- **Output:** `True` if `target` occurs in the matrix [Certain].
- **Edge cases the output must handle:**
  - a 1 × 1 matrix;
  - a single row or a single column;
  - target smaller than the first or larger than the last value;
  - target between the end of one row and the start of the next.

**Common wrong turn here:** treating it like LeetCode 240 (rows and columns sorted separately), which needs a different method.

## 3. Brute force
Scan every cell. Time O(m·n), space O(1) [Certain].

**Common wrong turn here:** none; it is the oracle.

## 4. Target complexity
O(log(m·n)) [Certain].

**Common wrong turn here:** settling for binary search per row, O(m log n).

## 5. Redundancy
> The scan visits every cell, though reading the rows one after another gives a single sorted sequence of m·n values that halving can search.

**Common wrong turn here:** "it does not use the row order"; the point is the combined order across rows.

## 6. Tool and invariant
> Treat positions 0 .. m·n − 1 as one sorted array, with position p at cell `(p // n, p % n)`; a standard binary search on that virtual array keeps the target, if present, inside the current range.

**Common wrong turn here:** dividing by m instead of n when converting a position to a cell.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, m·n − 1`.
2. While `lo <= hi`: `mid`; `v = matrix[mid // n][mid % n]`; compare and halve.
3. Return `False` when the range is empty.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], target = 3` | `True` | the ordinary case |
| `matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], target = 13` | `False` | absent |
| `matrix = [[1]], target = 1` | `True` | 1 × 1 |
| `matrix = [[1, 3]], target = 3` | `True` | a single row |
| `matrix = [[1], [3]], target = 2` | `False` | a single column, between rows |
| `matrix = [[1, 3, 5, 7], [10, 11, 16, 20]], target = 8` | `False` | between the end of a row and the next start |

**Common wrong turn here:** testing only square matrices, where dividing by m or n gives the same answer.

## If you got stuck
- **At step 3:** a comprehension gap. Read the matrix row by row aloud; the numbers come out sorted.
- **At step 5:** the real algorithmic difficulty here is small: one sorted sequence in disguise.
- **At step 7:** an implementation problem. Convert positions with `divmod(mid, n)`, n being the number of columns.

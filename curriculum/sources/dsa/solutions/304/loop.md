# 304. Range Sum Query 2D - Immutable: model 7-step loop

[LeetCode 304](https://leetcode.com/problems/range-sum-query-2d-immutable/) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3); matrices, Day 7

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 200; values within ±10^4; up to 10^4 sumRegion calls [Likely].
- Summing each rectangle is up to 4·10^4 per call, 4·10^8 in total: too slow; a 2-D prefix table gives O(1) per call [Certain].

**Common wrong turn here:** a 1-D prefix per row, which still costs O(rows) per query.

## 2. Contract
- **Input:** `NumMatrix(matrix)`, then `sumRegion(row1, col1, row2, col2)` calls.
- **Output:** the sum of the inclusive rectangle for each call [Certain].
- **Edge cases the output must handle:**
  - a single cell;
  - the whole matrix;
  - a rectangle touching row 0 or column 0.

**Common wrong turn here:** exclusive bottom-right corners.

## 3. Brute force
Sum the rectangle cell by cell on each call. Time O(m · n) per call, space O(1) [Certain].

**Common wrong turn here:** mixing up rows and columns.

## 4. Target complexity
O(m · n) build, O(1) per query [Certain].

**Common wrong turn here:** a 2-D Fenwick tree (only needed if the matrix changes).

## 5. Redundancy
> Each query re-adds cells shared with other queries, though a table of sums of top-left rectangles answers any rectangle with four lookups by inclusion and exclusion.

**Common wrong turn here:** not stating the four-lookup formula.

## 6. Tool and invariant
> S[i][j] = sum of matrix[:i][:j]; rectangle = S[r2+1][c2+1] − S[r1][c2+1] − S[r2+1][c1] + S[r1][c1].

**Common wrong turn here:** forgetting to add back the doubly subtracted top-left block.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build S of size (m + 1) × (n + 1) with zero borders.
2. S[i+1][j+1] = matrix[i][j] + S[i][j+1] + S[i+1][j] − S[i][j].
3. Answer with the four-term formula.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["NumMatrix", "sumRegion", "sumRegion", "sumRegion"], args = [[[[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]]], [2, 1, 4, 3], [1, 1, 2, 2], [1, 2, 2, 4]]` | `[None, 8, 11, 12]` | the ordinary case |
| `ops = ["NumMatrix", "sumRegion"], args = [[[[5]]], [0, 0, 0, 0]]` | `[None, 5]` | single cell |
| `ops = ["NumMatrix", "sumRegion", "sumRegion"], args = [[[[1, 2], [3, 4]]], [0, 0, 1, 1], [0, 1, 1, 1]]` | `[None, 10, 6]` | whole matrix and an edge column |
| `ops = ["NumMatrix", "sumRegion"], args = [[[[-1, -2], [-3, -4]]], [1, 0, 1, 1]]` | `[None, -7]` | negatives |

**Common wrong turn here:** no whole-matrix test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the four rectangles in the formula.
- **At step 5:** the real algorithmic difficulty. What does one table entry represent?
- **At step 7:** an implementation problem. Use a zero border to avoid special cases.

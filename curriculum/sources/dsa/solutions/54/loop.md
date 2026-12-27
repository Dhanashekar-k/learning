# 54. Spiral Matrix: model 7-step loop

[LeetCode 54](https://leetcode.com/problems/spiral-matrix/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (grid simulation with boundaries, from the matrices and simulation coverage lesson).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- m and n between 1 and 10; values in [-100, 100] [Likely].
- The output has m·n elements, so O(m·n) is both required and enough; the difficulty is bookkeeping, not speed [Certain].

**Common wrong turn here:** assuming the matrix is square; single rows and single columns are the cases that break spiral code.

## 2. Contract
- **Input:** an m × n matrix.
- **Output:** all elements in clockwise spiral order, starting at the top-left [Certain].
- **Edge cases the output must handle:**
  - a single row;
  - a single column;
  - a single cell;
  - a wide or tall rectangle where the last layer is one row or one column.

**Common wrong turn here:** returning elements twice when the last layer is a single row or column.

## 3. Brute force
Walk with a direction (right, down, left, up) and a visited matrix, turning clockwise whenever the next cell is outside the grid or already visited. Time O(m·n), space O(m·n) for the visited marks [Certain].

**Common wrong turn here:** turning only at the grid's edges, which re-walks the outer layer forever.

## 4. Target complexity
O(m·n) time [Certain].

**Common wrong turn here:** expecting to beat O(m·n); the output alone is that big.

## 5. Redundancy
> The visited matrix records every cell to know when to turn, though the unvisited cells always form a rectangle that four boundaries describe exactly.

**Common wrong turn here:** framing it as a time problem; the brute force is already O(m·n), the waste is the extra matrix.

## 6. Tool and invariant
> Four boundaries `top`, `bottom`, `left`, `right` such that the unvisited cells are exactly rows `top..bottom` by columns `left..right`; each side walked shrinks one boundary, and the walk stops when the rectangle is empty.

**Common wrong turn here:** walking the bottom row and left column without first checking that the rectangle still has a row and a column left after the top and right sides.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `top, bottom, left, right = 0, m − 1, 0, n − 1`.
2. While `top <= bottom` and `left <= right`: walk the top row left to right, `top += 1`; walk the right column top to bottom, `right −= 1`.
3. If `top <= bottom`: walk the bottom row right to left, `bottom −= 1`. If `left <= right`: walk the left column bottom to top, `left += 1`.
4. Return the collected elements.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]` | `[1, 2, 3, 6, 9, 8, 7, 4, 5]` | square, odd size |
| `matrix = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]` | `[1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]` | wide: the last layer is a row |
| `matrix = [[1]]` | `[1]` | a single cell |
| `matrix = [[1, 2, 3]]` | `[1, 2, 3]` | a single row |
| `matrix = [[1], [2], [3]]` | `[1, 2, 3]` | a single column |
| `matrix = [[1, 2], [3, 4], [5, 6]]` | `[1, 2, 4, 6, 5, 3]` | tall rectangle |

**Common wrong turn here:** skipping the two guards in step 3, which duplicates the middle row of a wide matrix.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the 3 × 4 example by hand and note where each turn happens.
- **At step 5:** the real algorithmic difficulty here is small: the remaining cells are a rectangle, so four numbers replace the visited matrix.
- **At step 7:** an implementation problem. The guards before the bottom row and the left column; test a single row and a single column.

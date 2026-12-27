# Cherry pickup II: model 7-step loop

[Chocolate Pickup II (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/chocolate-pickup-ii/1) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here (LeetCode 1463's): two robots start at (0, 0) and (0, cols − 1), each moves to a lower row and column −1, 0 or +1; a cell visited by both counts once; maximise the total; signature `cherryPickup(self, grid)` [Unclear].

## 1. Constraints
- 2 ≤ rows, cols ≤ 70, values 0 to 100 [Unclear].
- States (row, c1, c2) with 9 transitions: 70 · 70² · 9 ≈ 3 · 10^6 [Certain].

**Common wrong turn here:** planning the robots one after the other (the first robot's best path can ruin the second's).

## 2. Contract
- **Input:** `grid`.
- **Output:** the maximum total collected [Certain].
- **Edge cases the output must handle:**
  - one column (both robots share every cell);
  - one row;
  - robots forced to meet.

**Common wrong turn here:** counting a shared cell twice.

## 3. Brute force
Try all 9^(rows − 1) joint move sequences. Time O(9^rows · rows), space O(rows) [Certain].

**Common wrong turn here:** letting robots leave the grid.

## 4. Target complexity
O(rows · cols² · 9) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Joint move sequences that bring the robots to the same pair of columns on a row have the same future, so the best total depends only on (row, c1, c2).

**Common wrong turn here:** not naming the joint state.

## 6. Tool and invariant
> dp[c1][c2] = best total for rows r.. with robots at c1 and c2 on row r; value = grid[r][c1] + (grid[r][c2] if c2 ≠ c1) + best of the 9 next pairs.

**Common wrong turn here:** adding both cells when c1 = c2.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp for the last row from the cell values.
2. Rows upward: combine with the best of 9 neighbour pairs.
3. Return dp[0][cols − 1] of row 0.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[3, 1, 1], [2, 5, 1], [1, 5, 5], [2, 1, 1]]` | `24` | the ordinary case |
| `grid = [[1, 0, 0, 0, 0, 0, 1], [2, 0, 0, 0, 0, 3, 0], [2, 0, 9, 0, 0, 0, 0], [0, 3, 0, 5, 4, 0, 0], [1, 0, 2, 3, 0, 0, 6]]` | `28` | wide grid |
| `grid = [[5], [7]]` | `12` | one column |
| `grid = [[1, 1], [1, 1]]` | `4` | small |

**Common wrong turn here:** no one-column test.

## If you got stuck
- **At step 3:** a comprehension gap. Why does planning one robot first fail?
- **At step 5:** the real algorithmic difficulty. What do two partial plans with the same columns share?
- **At step 7:** an implementation problem. Count a shared cell once.

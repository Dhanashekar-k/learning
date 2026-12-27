# 64. Minimum Path Sum: model 7-step loop

[LeetCode 64](https://leetcode.com/problems/minimum-path-sum/) · Day 31 · Tools allowed: Days 1 to 31 (grid DP, Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 200; 0 ≤ grid[i][j] ≤ 200 [Likely].
- O(m·n) = 4·10^4 [Certain].

**Common wrong turn here:** greedy "step to the cheaper neighbour", which can walk into an expensive corridor.

## 2. Contract
- **Input:** `grid` of non-negative numbers; moves go right or down only.
- **Output:** the minimum sum of a path from top-left to bottom-right, counting both endpoints [Certain].
- **Edge cases the output must handle:**
  - a single cell;
  - a single row or column (forced path);
  - zeros.

**Common wrong turn here:** forgetting to add the start cell.

## 3. Brute force
`best(i, j) = grid[i][j] + min(best(i − 1, j), best(i, j − 1))` by plain recursion. Time exponential, space O(m + n) [Certain].

**Common wrong turn here:** taking min with an out-of-range neighbour treated as 0.

## 4. Target complexity
O(m·n) time, O(n) extra space [Certain].

**Common wrong turn here:** Dijkstra, which works but ignores the right/down structure.

## 5. Redundancy
> The recursion recomputes the cheapest path into the same cell from many directions, though that value depends only on the cell, so a single pass over the grid fills it once per cell.

**Common wrong turn here:** "too many paths" without naming the cell as the state.

## 6. Tool and invariant
> After processing row i, `row[j]` is the cheapest path sum into (i, j); left to right, `row[j] = grid[i][j] + min(row[j], row[j − 1])`, where `row[j]` still holds the value from above.

**Common wrong turn here:** treating the first column like the interior (it has no left neighbour).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. First row: running prefix sums.
2. For each later row: first column adds from above; interior takes the min of above and left.
3. Return `row[−1]`.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[1, 3, 1], [1, 5, 1], [4, 2, 1]]` | `7` | the ordinary case |
| `grid = [[1, 2, 3], [4, 5, 6]]` | `12` | two rows |
| `grid = [[5]]` | `5` | single cell |
| `grid = [[1, 2], [1, 1]]` | `3` | ties |
| `grid = [[1, 9, 9], [1, 9, 9], [1, 1, 1]]` | `5` | the best path hugs two edges |

**Common wrong turn here:** no single-cell test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the 7-sum path in the first test.
- **At step 5:** the real algorithmic difficulty here is small: a cell is entered from above or from the left.
- **At step 7:** an implementation problem. Handle the first row and column separately.

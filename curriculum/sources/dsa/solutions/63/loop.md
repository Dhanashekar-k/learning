# 63. Unique Paths II: model 7-step loop

[LeetCode 63](https://leetcode.com/problems/unique-paths-ii/) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 100; the answer fits in 2 · 10^9 [Likely].
- O(m · n) DP [Certain].

**Common wrong turn here:** using the binomial formula (obstacles break it).

## 2. Contract
- **Input:** `obstacleGrid` (1 = obstacle).
- **Output:** the number of right/down paths from the top-left to the bottom-right [Certain].
- **Edge cases the output must handle:**
  - obstacle on the start or end (0);
  - a single cell;
  - a wall that blocks everything.

**Common wrong turn here:** treating an obstacle cell as 1 path.

## 3. Brute force
Recursion counting paths from each cell. Time O(2^(m+n)), space O(m + n) [Certain].

**Common wrong turn here:** not checking the start cell for an obstacle.

## 4. Target complexity
O(m · n) [Certain].

**Common wrong turn here:** nothing faster: every cell is read.

## 5. Redundancy
> The recursion counts paths from the same cell along many routes, though the count from a cell depends only on the counts below and to the right.

**Common wrong turn here:** not naming the per-cell count.

## 6. Tool and invariant
> dp[c] after processing row r = number of paths from the start to (r, c); obstacles reset it to 0; otherwise dp[c] += dp[c − 1].

**Common wrong turn here:** seeding the first row with 1s past an obstacle.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp = [0] · n; dp[0] = 1 if the start is free.
2. For each row and column: 0 on obstacles, else dp[c] += dp[c − 1].
3. Return dp[n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `obstacleGrid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]` | `2` | the ordinary case |
| `obstacleGrid = [[0, 1], [0, 0]]` | `1` | one route blocked |
| `obstacleGrid = [[1]]` | `0` | start blocked |
| `obstacleGrid = [[0]]` | `1` | single free cell |

**Common wrong turn here:** no blocked-start test.

## If you got stuck
- **At step 3:** a comprehension gap. Count paths cell by cell in the first test.
- **At step 5:** the real algorithmic difficulty. What does a cell's count depend on?
- **At step 7:** an implementation problem. Zero the obstacles.

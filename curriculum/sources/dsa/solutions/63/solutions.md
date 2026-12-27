# 63. Unique Paths II: solutions

[LeetCode 63](https://leetcode.com/problems/unique-paths-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recursion over moves.

**Complexity.** Time exponential, space O(m + n) [Certain].

```python
class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: List[List[int]]) -> int:
        m, n = len(obstacleGrid), len(obstacleGrid[0])

        def f(r, c):
            if r >= m or c >= n or obstacleGrid[r][c]:
                return 0
            if (r, c) == (m - 1, n - 1):
                return 1
            return f(r + 1, c) + f(r, c + 1)

        return f(0, 0)
```

## Approach 1: Row DP
**Idea.** One row of counts. Grid DP is taught on Day 31.

**Why it works.** Every path to (r, c) arrives from above or from the left, and those sets are disjoint, so the counts add; obstacles have no paths [Certain].

**Complexity.** Time O(m · n), space O(n) [Certain].

```python
class Solution:
    def uniquePathsWithObstacles(self, obstacleGrid: List[List[int]]) -> int:
        n = len(obstacleGrid[0])
        dp = [0] * n
        dp[0] = 1
        for row in obstacleGrid:
            for c in range(n):
                if row[c]:
                    dp[c] = 0
                elif c:
                    dp[c] += dp[c - 1]
        return dp[-1]
```

## Interview choice
Approach 1 [Likely].

# 1039. Minimum Score Triangulation of Polygon: solutions

[LeetCode 1039](https://leetcode.com/problems/minimum-score-triangulation-of-polygon/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every apex k for the triangle on edge (i, j), recursively.

**Complexity.** Time exponential (Catalan), space O(n) recursion [Certain].

```python
class Solution:
    def minScoreTriangulation(self, values: List[int]) -> int:
        def best(i, j):
            if j - i < 2:
                return 0
            return min(best(i, k) + best(k, j) + values[i] * values[k] * values[j] for k in range(i + 1, j))
        return best(0, len(values) - 1)
```

## Approach 1: Interval DP by increasing length
**Idea.** Fill sub-polygons from short to long. Interval DP is taught on Day 43.

**Why it works.** In any triangulation of polygon i..j, edge (i, j) lies in exactly one triangle (i, k, j), which splits the rest into independent triangulations of i..k and k..j; minimising over k covers every triangulation [Certain].

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
class Solution:
    def minScoreTriangulation(self, values: List[int]) -> int:
        n = len(values)
        dp = [[0] * n for _ in range(n)]
        for length in range(3, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                vij = values[i] * values[j]
                dp[i][j] = min(dp[i][k] + dp[k][j] + vij * values[k] for k in range(i + 1, j))
        return dp[0][n - 1]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j).

**Why it works.** best(i, j) depends only on (i, j) [Certain].

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
from functools import cache

class Solution:
    def minScoreTriangulation(self, values: List[int]) -> int:
        @cache
        def best(i, j):
            if j - i < 2:
                return 0
            return min(best(i, k) + best(k, j) + values[i] * values[k] * values[j] for k in range(i + 1, j))
        return best(0, len(values) - 1)
```

## Interview choice
Approach 2 to derive, Approach 1 to finish [Likely]; the fixed-edge argument is the key.

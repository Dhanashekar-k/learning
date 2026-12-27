# 221. Maximal Square: solutions

[LeetCode 221](https://leetcode.com/problems/maximal-square/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Grow a square from every top-left corner, checking the new row and column each time.

**Complexity.** Time O(m·n·min(m, n)^2), space O(1) [Certain].

```python
class Solution:
    def maximalSquare(self, matrix: List[List[str]]) -> int:
        m, n, best = len(matrix), len(matrix[0]), 0
        for i in range(m):
            for j in range(n):
                k = 0
                while i + k < m and j + k < n:
                    if any(matrix[i + k][j + t] != "1" for t in range(k + 1)):
                        break
                    if any(matrix[i + t][j + k] != "1" for t in range(k + 1)):
                        break
                    k += 1
                best = max(best, k)
        return best * best
```

## Approach 1: Square DP with one row
**Idea.** Side of the largest square ending at each cell from its three neighbours. Grid DP is taught on Day 31.

**Why it works.** A k × k all-"1" square ending at (i, j) contains (k−1)-squares ending at the three neighbours, so dp[i][j] ≤ 1 + min of them. Conversely, three (s)-squares at those neighbours plus a "1" at (i, j) cover an (s+1)-square, so equality holds [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def maximalSquare(self, matrix: List[List[str]]) -> int:
        n = len(matrix[0])
        dp = [0] * (n + 1)
        best = 0
        for row in matrix:
            diag = 0
            for j in range(1, n + 1):
                up = dp[j]
                if row[j - 1] == "1":
                    dp[j] = 1 + min(up, dp[j - 1], diag)
                    if dp[j] > best:
                        best = dp[j]
                else:
                    dp[j] = 0
                diag = up
        return best * best
```

## Approach 2: Full 2-D table
**Idea.** The same recurrence with the whole table, which is easier to explain.

**Why it works.** Same argument as Approach 1 [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def maximalSquare(self, matrix: List[List[str]]) -> int:
        m, n = len(matrix), len(matrix[0])
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        best = 0
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if matrix[i - 1][j - 1] == "1":
                    dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
                    best = max(best, dp[i][j])
        return best * best
```

## Interview choice
Approach 2 to explain, Approach 1 if asked to save space [Likely].

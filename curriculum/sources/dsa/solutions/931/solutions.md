# 931. Minimum Falling Path Sum: solutions

[LeetCode 931](https://leetcode.com/problems/minimum-falling-path-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every falling path from every start column.

**Complexity.** Time O(n · 3^n), space O(n) recursion [Certain].

```python
class Solution:
    def minFallingPathSum(self, matrix: List[List[int]]) -> int:
        n = len(matrix)

        def fall(i, j):
            if i == n - 1:
                return matrix[i][j]
            return matrix[i][j] + min(fall(i + 1, k) for k in (j - 1, j, j + 1) if 0 <= k < n)

        return min(fall(0, j) for j in range(n))
```

## Approach 1: Row-by-row DP
**Idea.** Cheapest path ending at each cell, one row at a time. Grid DP is taught on Day 31.

**Why it works.** A falling path ending at (i, j) comes from (i − 1, j − 1), (i − 1, j) or (i − 1, j + 1), and its prefix must be cheapest into that cell [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minFallingPathSum(self, matrix: List[List[int]]) -> int:
        n = len(matrix)
        prev = matrix[0][:]
        for i in range(1, n):
            row = matrix[i]
            cur = [0] * n
            for j in range(n):
                best = prev[j]
                if j > 0 and prev[j - 1] < best:
                    best = prev[j - 1]
                if j + 1 < n and prev[j + 1] < best:
                    best = prev[j + 1]
                cur[j] = row[j] + best
            prev = cur
        return min(prev)
```

## Approach 2: Bottom-up with padding
**Idea.** Pad the previous row with infinity on both sides so every cell reads three neighbours without bounds checks.

**Why it works.** Same recurrence; the padding contributes nothing to a minimum [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minFallingPathSum(self, matrix: List[List[int]]) -> int:
        INF = float("inf")
        prev = matrix[0][:]
        for row in matrix[1:]:
            p = [INF] + prev + [INF]
            prev = [row[j] + min(p[j], p[j + 1], p[j + 2]) for j in range(len(row))]
        return min(prev)
```

## Interview choice
Approach 1 [Likely]; Approach 2 is a neat trick to mention.

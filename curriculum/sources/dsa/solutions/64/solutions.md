# 64. Minimum Path Sum: solutions

[LeetCode 64](https://leetcode.com/problems/minimum-path-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** The cheapest path into a cell, by plain recursion.

**Complexity.** Time exponential in m + n, space O(m + n) recursion [Certain].

```python
class Solution:
    def minPathSum(self, grid: List[List[int]]) -> int:
        def best(i, j):
            if i == 0 and j == 0:
                return grid[0][0]
            options = []
            if i:
                options.append(best(i - 1, j))
            if j:
                options.append(best(i, j - 1))
            return grid[i][j] + min(options)
        return best(len(grid) - 1, len(grid[0]) - 1)
```

## Approach 1: Grid DP with one row
**Idea.** Fill row by row, keeping one row of path sums. Taught on Day 31.

**Why it works.** The cheapest path into (i, j) ends with a move from above or from the left, and its prefix must itself be cheapest into that neighbour (otherwise swap in a cheaper prefix) [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def minPathSum(self, grid: List[List[int]]) -> int:
        n = len(grid[0])
        row = [0] * n
        row[0] = grid[0][0]
        for j in range(1, n):
            row[j] = row[j - 1] + grid[0][j]
        for i in range(1, len(grid)):
            row[0] += grid[i][0]
            for j in range(1, n):
                row[j] = grid[i][j] + (row[j] if row[j] < row[j - 1] else row[j - 1])
        return row[-1]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache.

**Why it works.** best(i, j) depends only on (i, j): m·n states, O(1) work each. Depth reaches m + n − 1 = 399, under Python's default limit [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from functools import cache

class Solution:
    def minPathSum(self, grid: List[List[int]]) -> int:
        @cache
        def best(i, j):
            if i == 0 and j == 0:
                return grid[0][0]
            if i == 0:
                return grid[0][j] + best(0, j - 1)
            if j == 0:
                return grid[i][0] + best(i - 1, 0)
            return grid[i][j] + min(best(i - 1, j), best(i, j - 1))
        return best(len(grid) - 1, len(grid[0]) - 1)
```

## Interview choice
Approach 1 [Likely]; many interviewers also accept filling the input grid in place if you say it mutates the input.

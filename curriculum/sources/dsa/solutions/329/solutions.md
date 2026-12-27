# 329. Longest Increasing Path in a Matrix: solutions

[LeetCode 329](https://leetcode.com/problems/longest-increasing-path-in-a-matrix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** DFS from every cell along strictly increasing moves, with no memory.

**Complexity.** Time exponential in the worst case, space O(m·n) recursion [Certain].

```python
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])

        def dfs(i, j):
            best = 1
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < m and 0 <= b < n and matrix[a][b] > matrix[i][j]:
                    best = max(best, 1 + dfs(a, b))
            return best

        return max(dfs(i, j) for i in range(m) for j in range(n))
```

## Approach 1: DP in increasing value order
**Idea.** Sort cells by value; each cell extends the best path ending at a smaller neighbour. Sorting is taught on Day 13, DP on Day 29.

**Why it works.** A strictly increasing path ending at c comes from a strictly smaller neighbour, which sorts earlier and is final when c is processed. No recursion, so the 4·10^4-long snake is fine [Certain].

**Complexity.** Time O(m·n log(m·n)), space O(m·n) [Certain].

```python
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])
        best = [[1] * n for _ in range(m)]
        cells = sorted((matrix[i][j], i, j) for i in range(m) for j in range(n))
        ans = 1
        for v, i, j in cells:
            b = 1
            for a, c in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < m and 0 <= c < n and matrix[a][c] < v and best[a][c] + 1 > b:
                    b = best[a][c] + 1
            best[i][j] = b
            if b > ans:
                ans = b
        return ans
```

## Approach 2: Topological peeling (Kahn's algorithm)
**Idea.** Edges go from smaller to larger neighbours. Repeatedly remove all cells with no smaller neighbour left; the number of rounds is the longest path. Topological sort is taught on Day 24.

**Why it works.** Round k removes exactly the cells whose longest increasing path ending there has k cells, so the number of rounds equals the longest path length [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])
        indeg = [[0] * n for _ in range(m)]
        dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
        for i in range(m):
            for j in range(n):
                for di, dj in dirs:
                    a, b = i + di, j + dj
                    if 0 <= a < m and 0 <= b < n and matrix[a][b] < matrix[i][j]:
                        indeg[i][j] += 1
        layer = [(i, j) for i in range(m) for j in range(n) if indeg[i][j] == 0]
        rounds = 0
        while layer:
            rounds += 1
            nxt = []
            for i, j in layer:
                for di, dj in dirs:
                    a, b = i + di, j + dj
                    if 0 <= a < m and 0 <= b < n and matrix[a][b] > matrix[i][j]:
                        indeg[a][b] -= 1
                        if indeg[a][b] == 0:
                            nxt.append((a, b))
            layer = nxt
        return rounds
```

## Approach 3: Memoised DFS
**Idea.** The brute force with a dictionary cache on the cell. Memoised search is taught on Day 33.

**Why it works.** The longest path starting at a cell depends only on the cell, since the move graph is acyclic [Certain]. Depth can reach m·n = 4·10^4, so the recursion limit is raised; a dict cache is used because `functools.cache` adds C frames and failed near 1.2·10^4 deep on CPython 3.14 in an earlier measurement [Likely].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
import sys

class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        sys.setrecursionlimit(100000)
        m, n = len(matrix), len(matrix[0])
        memo = {}

        def dfs(i, j):
            if (i, j) in memo:
                return memo[(i, j)]
            best = 1
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < m and 0 <= b < n and matrix[a][b] > matrix[i][j]:
                    best = max(best, 1 + dfs(a, b))
            memo[(i, j)] = best
            return best

        return max(dfs(i, j) for i in range(m) for j in range(n))
```

## Interview choice
Approach 3 is what most interviewers expect [Likely]; mention the depth issue and offer Approach 1 or 2 as the recursion-free fix.

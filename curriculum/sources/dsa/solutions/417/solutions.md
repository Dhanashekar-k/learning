# 417. Pacific Atlantic Water Flow: solutions

[LeetCode 417](https://leetcode.com/problems/pacific-atlantic-water-flow/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Cells may be returned in any order; the checker sorts them.

## Brute force
**Idea.** From every cell, explore downhill-or-level and see which edges are reached.

**Complexity.** Time O((m·n)^2), space O(m·n) [Certain].

```python
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        m, n = len(heights), len(heights[0])
        out = []
        for r in range(m):
            for c in range(n):
                seen, stack, pac, atl = {(r, c)}, [(r, c)], False, False
                while stack:
                    i, j = stack.pop()
                    pac |= i == 0 or j == 0
                    atl |= i == m - 1 or j == n - 1
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and (ni, nj) not in seen and heights[ni][nj] <= heights[i][j]:
                            seen.add((ni, nj))
                            stack.append((ni, nj))
                if pac and atl:
                    out.append([r, c])
        return out
```

## Approach 1: Reverse multi-source DFS from each ocean
**Idea.** Climb uphill-or-level from each ocean's edges; intersect. Taught on Day 22.

**Why it works.** Water from cell x reaches the ocean exactly when there is a non-increasing path from x to an edge cell; reversed, that is a non-decreasing path from the edge to x, which the reverse search finds. Each search visits each cell once [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        m, n = len(heights), len(heights[0])

        def reach(starts):
            seen = set(starts)
            stack = list(starts)
            while stack:
                i, j = stack.pop()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= ni < m and 0 <= nj < n and (ni, nj) not in seen and heights[ni][nj] >= heights[i][j]:
                        seen.add((ni, nj))
                        stack.append((ni, nj))
            return seen

        pac = reach([(0, j) for j in range(n)] + [(i, 0) for i in range(m)])
        atl = reach([(m - 1, j) for j in range(n)] + [(i, n - 1) for i in range(m)])
        return [[i, j] for i, j in pac & atl]
```

## Approach 2: Reverse multi-source BFS with boolean grids
**Idea.** The same reverse searches with queues and boolean matrices instead of sets. BFS is taught on Day 23.

**Why it works.** Identical reachability argument; boolean grids are faster than hashing tuples [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        m, n = len(heights), len(heights[0])

        def reach(starts):
            ok = [[False] * n for _ in range(m)]
            q = deque()
            for i, j in starts:
                if not ok[i][j]:
                    ok[i][j] = True
                    q.append((i, j))
            while q:
                i, j = q.popleft()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= ni < m and 0 <= nj < n and not ok[ni][nj] and heights[ni][nj] >= heights[i][j]:
                        ok[ni][nj] = True
                        q.append((ni, nj))
            return ok

        pac = reach([(0, j) for j in range(n)] + [(i, 0) for i in range(m)])
        atl = reach([(m - 1, j) for j in range(n)] + [(i, n - 1) for i in range(m)])
        return [[i, j] for i in range(m) for j in range(n) if pac[i][j] and atl[i][j]]
```

## Interview choice
Approach 1 [Likely]; lead with the reversal idea, since it is the whole problem.

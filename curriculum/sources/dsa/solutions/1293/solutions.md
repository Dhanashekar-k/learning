# 1293. Shortest Path in a Grid with Obstacles Elimination: solutions

[LeetCode 1293](https://leetcode.com/problems/shortest-path-in-a-grid-with-obstacles-elimination/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** DFS over simple paths, counting obstacles crossed.

**Complexity.** Time exponential, space O(mn) [Certain].

```python
class Solution:
    def shortestPath(self, grid: List[List[int]], k: int) -> int:
        m, n = len(grid), len(grid[0])
        best = float("inf")
        seen = [[False] * n for _ in range(m)]

        def dfs(r, c, steps, used):
            nonlocal best
            if used > k or steps >= best:
                return
            if (r, c) == (m - 1, n - 1):
                best = steps
                return
            seen[r][c] = True
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < m and 0 <= b < n and not seen[a][b]:
                    dfs(a, b, steps + 1, used + grid[a][b])
            seen[r][c] = False

        dfs(0, 0, 0, 0)
        return best if best < float("inf") else -1
```

## Approach 1: BFS over (cell, removals left)
**Idea.** Layered BFS where the state carries the remaining budget. BFS is taught on Day 23.

**Why it works.** The state graph has an edge from (r, c, left) to each neighbour cell, spending one removal when that cell is an obstacle. BFS gives the fewest steps to every state, and the target's answer is the minimum over its states, found when it is first reached. If k ≥ m + n − 3, a monotone path has m + n − 3 interior cells, so it can clear all of them and m + n − 2 steps is optimal [Certain].

**Complexity.** Time O(m · n · K) with K = min(k, m + n), space the same [Certain].

```python
from collections import deque

class Solution:
    def shortestPath(self, grid: List[List[int]], k: int) -> int:
        m, n = len(grid), len(grid[0])
        if k >= m + n - 3:
            return m + n - 2
        seen = [[[False] * (k + 1) for _ in range(n)] for _ in range(m)]
        seen[0][0][k] = True
        q = deque([(0, 0, k)])
        steps = 0
        while q:
            for _ in range(len(q)):
                r, c, left = q.popleft()
                if r == m - 1 and c == n - 1:
                    return steps
                for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= a < m and 0 <= b < n:
                        nl = left - grid[a][b]
                        if nl >= 0 and not seen[a][b][nl]:
                            seen[a][b][nl] = True
                            q.append((a, b, nl))
            steps += 1
        return -1
```

## Approach 2: BFS keeping the best budget per cell
**Idea.** Revisit a cell only when arriving with strictly more removals left than any earlier arrival.

**Why it works.** In a layered BFS, an arrival at the same cell in the same or a later layer with fewer or equal removals left is dominated by the earlier arrival, which can copy any continuation; so it can be dropped without losing the optimum [Certain].

**Complexity.** Time O(m · n · K) worst case, space O(m · n) [Certain].

```python
from collections import deque

class Solution:
    def shortestPath(self, grid: List[List[int]], k: int) -> int:
        m, n = len(grid), len(grid[0])
        if k >= m + n - 3:
            return m + n - 2
        best = [[-1] * n for _ in range(m)]
        best[0][0] = k
        q = deque([(0, 0, k)])
        steps = 0
        while q:
            for _ in range(len(q)):
                r, c, left = q.popleft()
                if r == m - 1 and c == n - 1:
                    return steps
                for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= a < m and 0 <= b < n:
                        nl = left - grid[a][b]
                        if nl > best[a][b]:
                            best[a][b] = nl
                            q.append((a, b, nl))
            steps += 1
        return -1
```

## Interview choice
Approach 1 [Likely]; mention the shortcut for large k.

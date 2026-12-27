# 2290. Minimum Obstacle Removal to Reach Corner: solutions

[LeetCode 2290](https://leetcode.com/problems/minimum-obstacle-removal-to-reach-corner/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Relaxation sweeps until stable.

**Complexity.** Time O((m · n)²) worst case, space O(m · n) [Certain].

```python
class Solution:
    def minimumObstacles(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        INF = float("inf")
        dist = [[INF] * n for _ in range(m)]
        dist[0][0] = 0
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    d = dist[r][c]
                    if d == INF:
                        continue
                    for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= x < m and 0 <= y < n and d + grid[x][y] < dist[x][y]:
                            dist[x][y] = d + grid[x][y]
                            changed = True
        return dist[m - 1][n - 1]
```

## Approach 1: 0-1 BFS with a deque
**Idea.** Front for weight 0, back for weight 1. Taught on Day 39.

**Why it works.** The deque stays sorted by tentative cost with at most two distinct values, so cells leave it in nondecreasing cost exactly as in Dijkstra [Certain].

**Complexity.** Time O(m · n), space O(m · n) [Certain].

```python
from collections import deque

class Solution:
    def minimumObstacles(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        INF = float("inf")
        dist = [[INF] * n for _ in range(m)]
        dist[0][0] = 0
        dq = deque([(0, 0)])
        while dq:
            r, c = dq.popleft()
            d = dist[r][c]
            for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= x < m and 0 <= y < n:
                    nd = d + grid[x][y]
                    if nd < dist[x][y]:
                        dist[x][y] = nd
                        if grid[x][y]:
                            dq.append((x, y))
                        else:
                            dq.appendleft((x, y))
        return dist[m - 1][n - 1]
```

## Approach 2: Dijkstra with a heap
**Idea.** General non-negative shortest path. Taught on Day 25.

**Why it works.** Weights are non-negative, so the popped minimum is final [Certain].

**Complexity.** Time O(m · n log(m · n)), space O(m · n) [Certain].

```python
import heapq

class Solution:
    def minimumObstacles(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        INF = float("inf")
        dist = [[INF] * n for _ in range(m)]
        dist[0][0] = 0
        heap = [(0, 0, 0)]
        while heap:
            d, r, c = heapq.heappop(heap)
            if d > dist[r][c]:
                continue
            if (r, c) == (m - 1, n - 1):
                return d
            for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= x < m and 0 <= y < n and d + grid[x][y] < dist[x][y]:
                    dist[x][y] = d + grid[x][y]
                    heapq.heappush(heap, (dist[x][y], x, y))
        return dist[m - 1][n - 1]
```

## Interview choice
Approach 1 [Likely].

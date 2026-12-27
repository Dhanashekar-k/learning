# 1368. Minimum Cost to Make at Least One Valid Path in a Grid: solutions

[LeetCode 1368](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Relax all moves until no cost improves.

**Complexity.** Time O((m·n)^2), space O(m·n) [Certain].

```python
class Solution:
    def minCost(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        dirs = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}
        INF = float("inf")
        cost = [[INF] * n for _ in range(m)]
        cost[0][0] = 0
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    if cost[r][c] == INF:
                        continue
                    for sign, (dr, dc) in dirs.items():
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < m and 0 <= nc < n:
                            nv = cost[r][c] + (0 if grid[r][c] == sign else 1)
                            if nv < cost[nr][nc]:
                                cost[nr][nc] = nv
                                changed = True
        return cost[m - 1][n - 1]
```

## Approach 1: 0-1 BFS with a deque
**Idea.** Free moves to the front, paid moves to the back. Taught on Day 39.

**Why it works.** The deque always holds costs c then c + 1 in order, so cells leave it in non-decreasing cost order, exactly like Dijkstra; the first time a cell is popped with its current cost, that cost is final [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def minCost(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        dirs = ((0, 1), (0, -1), (1, 0), (-1, 0))
        INF = float("inf")
        cost = [[INF] * n for _ in range(m)]
        cost[0][0] = 0
        dq = deque([(0, 0, 0)])
        while dq:
            d, r, c = dq.popleft()
            if d > cost[r][c]:
                continue
            if r == m - 1 and c == n - 1:
                return d
            for k, (dr, dc) in enumerate(dirs):
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < n:
                    w = 0 if grid[r][c] == k + 1 else 1
                    if d + w < cost[nr][nc]:
                        cost[nr][nc] = d + w
                        if w:
                            dq.append((d + 1, nr, nc))
                        else:
                            dq.appendleft((d, nr, nc))
        return cost[m - 1][n - 1]
```

## Approach 2: Dijkstra with a heap
**Idea.** The same graph with a priority queue. Dijkstra is taught on Day 25.

**Why it works.** All weights are non-negative [Certain].

**Complexity.** Time O(m·n log(m·n)), space O(m·n) [Certain].

```python
import heapq

class Solution:
    def minCost(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        dirs = ((0, 1), (0, -1), (1, 0), (-1, 0))
        INF = float("inf")
        cost = [[INF] * n for _ in range(m)]
        cost[0][0] = 0
        heap = [(0, 0, 0)]
        while heap:
            d, r, c = heapq.heappop(heap)
            if d > cost[r][c]:
                continue
            for k, (dr, dc) in enumerate(dirs):
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < n:
                    nd = d + (0 if grid[r][c] == k + 1 else 1)
                    if nd < cost[nr][nc]:
                        cost[nr][nc] = nd
                        heapq.heappush(heap, (nd, nr, nc))
        return cost[m - 1][n - 1]
```

## Interview choice
Approach 1 [Likely]; name it "0-1 BFS" and explain the deque invariant.

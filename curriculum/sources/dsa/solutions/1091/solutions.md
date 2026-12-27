# 1091. Shortest Path in Binary Matrix: solutions

[LeetCode 1091](https://leetcode.com/problems/shortest-path-in-binary-matrix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Relax every open cell from its neighbours until no distance improves.

**Complexity.** Time O(n^4) worst case, space O(n^2) [Certain].

```python
class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if grid[0][0] or grid[n - 1][n - 1]:
            return -1
        INF = float("inf")
        d = [[INF] * n for _ in range(n)]
        d[0][0] = 1
        changed = True
        while changed:
            changed = False
            for r in range(n):
                for c in range(n):
                    if grid[r][c]:
                        continue
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            nr, nc = r + dr, c + dc
                            if (dr or dc) and 0 <= nr < n and 0 <= nc < n and d[nr][nc] + 1 < d[r][c]:
                                d[r][c] = d[nr][nc] + 1
                                changed = True
        return d[n - 1][n - 1] if d[n - 1][n - 1] < INF else -1
```

## Approach 1: BFS
**Idea.** Breadth-first search over open cells with 8 neighbours. Taught on Day 23.

**Why it works.** With unit edge weights, BFS dequeues cells in non-decreasing distance order and assigns each cell its shortest distance when first reached [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
from collections import deque

class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if grid[0][0] or grid[n - 1][n - 1]:
            return -1
        seen = [[False] * n for _ in range(n)]
        seen[0][0] = True
        q = deque([(0, 0, 1)])
        while q:
            r, c, d = q.popleft()
            if r == n - 1 and c == n - 1:
                return d
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and not seen[nr][nc]:
                        seen[nr][nc] = True
                        q.append((nr, nc, d + 1))
        return -1
```

## Approach 2: A* with the Chebyshev distance
**Idea.** Expand cells in order of `distance so far + max(|n−1−r|, |n−1−c|)`; the Chebyshev distance never overestimates the remaining cells with 8-directional moves. Heaps are taught on Day 18.

**Why it works.** The heuristic is admissible and consistent (moving one cell changes it by at most 1), so the first time the target is popped its distance is optimal; stale heap entries are skipped [Certain].

**Complexity.** Time O(n^2 log n) worst case, often far fewer cells expanded on open grids; space O(n^2) [Certain].

```python
import heapq

class Solution:
    def shortestPathBinaryMatrix(self, grid: List[List[int]]) -> int:
        n = len(grid)
        if grid[0][0] or grid[n - 1][n - 1]:
            return -1
        h = lambda r, c: max(n - 1 - r, n - 1 - c)
        best = {(0, 0): 1}
        heap = [(1 + h(0, 0), 1, 0, 0)]
        while heap:
            _, d, r, c = heapq.heappop(heap)
            if (r, c) == (n - 1, n - 1):
                return d
            if d > best[(r, c)]:
                continue
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and not grid[nr][nc] and d + 1 < best.get((nr, nc), 1 << 30):
                        best[(nr, nc)] = d + 1
                        heapq.heappush(heap, (d + 1 + h(nr, nc), d + 1, nr, nc))
        return -1
```

## Interview choice
Approach 1 [Likely]. A* is a good follow-up for "make it faster on large open grids".

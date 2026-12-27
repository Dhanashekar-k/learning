# 1162. As Far from Land as Possible: solutions

[LeetCode 1162](https://leetcode.com/problems/as-far-from-land-as-possible/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** With no obstacles, each water cell's distance is its minimum Manhattan distance to land.

**Complexity.** Time O(n^2 · L), space O(L) [Certain].

```python
class Solution:
    def maxDistance(self, grid: List[List[int]]) -> int:
        n = len(grid)
        land = [(r, c) for r in range(n) for c in range(n) if grid[r][c]]
        water = [(r, c) for r in range(n) for c in range(n) if not grid[r][c]]
        if not land or not water:
            return -1
        return max(min(abs(r - lr) + abs(c - lc) for lr, lc in land) for r, c in water)
```

## Approach 1: Multi-source BFS from all land
**Idea.** Expand from every land cell at once; the last level reached is the answer. Taught on Day 23.

**Why it works.** BFS from a set of sources reaches each cell first at its distance to the nearest source [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
from collections import deque

class Solution:
    def maxDistance(self, grid: List[List[int]]) -> int:
        n = len(grid)
        g = [row[:] for row in grid]
        q = deque((r, c) for r in range(n) for c in range(n) if g[r][c])
        if len(q) in (0, n * n):
            return -1
        dist = -1
        while q:
            dist += 1
            for _ in range(len(q)):
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and not g[nr][nc]:
                        g[nr][nc] = 1
                        q.append((nr, nc))
        return dist
```

## Approach 2: Two dynamic-programming sweeps
**Idea.** Distance to the nearest land: a top-left sweep using up and left neighbours, then a bottom-right sweep using down and right. DP is taught from Day 29.

**Why it works.** As in 01 Matrix: without obstacles a nearest land cell is reached by a monotone path, which the two sweeps cover [Likely]; the checker confirms it against the brute force [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
class Solution:
    def maxDistance(self, grid: List[List[int]]) -> int:
        n = len(grid)
        INF = 2 * n + 1
        d = [[0 if grid[r][c] else INF for c in range(n)] for r in range(n)]
        for r in range(n):
            for c in range(n):
                if d[r][c]:
                    if r:
                        d[r][c] = min(d[r][c], d[r - 1][c] + 1)
                    if c:
                        d[r][c] = min(d[r][c], d[r][c - 1] + 1)
        for r in range(n - 1, -1, -1):
            for c in range(n - 1, -1, -1):
                if r + 1 < n:
                    d[r][c] = min(d[r][c], d[r + 1][c] + 1)
                if c + 1 < n:
                    d[r][c] = min(d[r][c], d[r][c + 1] + 1)
        best = max(max(row) for row in d)
        return -1 if best in (0, INF) else best
```

## Interview choice
Approach 1 [Likely]; it is the same pattern as 01 Matrix with the sources and targets swapped.

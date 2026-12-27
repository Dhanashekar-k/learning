# 542. 01 Matrix: solutions

[LeetCode 542](https://leetcode.com/problems/01-matrix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Without obstacles, distance is the minimum Manhattan distance to a zero.

**Complexity.** Time O(m·n·z), space O(z) [Certain].

```python
class Solution:
    def updateMatrix(self, mat: List[List[int]]) -> List[List[int]]:
        zeros = [(r, c) for r, row in enumerate(mat) for c, v in enumerate(row) if v == 0]
        return [[min(abs(r - zr) + abs(c - zc) for zr, zc in zeros) for c in range(len(mat[0]))] for r in range(len(mat))]
```

## Approach 1: Multi-source BFS from all zeros
**Idea.** Grow outward from every zero at once. Taught on Day 23.

**Why it works.** BFS from a set of sources visits cells in increasing distance from the nearest source, so the first time a cell is reached its distance is final [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def updateMatrix(self, mat: List[List[int]]) -> List[List[int]]:
        m, n = len(mat), len(mat[0])
        dist = [[0 if v == 0 else -1 for v in row] for row in mat]
        q = deque((r, c) for r in range(m) for c in range(n) if mat[r][c] == 0)
        while q:
            r, c = q.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and dist[nr][nc] < 0:
                    dist[nr][nc] = dist[r][c] + 1
                    q.append((nr, nc))
        return dist
```

## Approach 2: Two dynamic-programming sweeps
**Idea.** A shortest path to the nearest zero can be split into moves that go up/left and moves that go down/right. Sweep top-left to bottom-right taking `min(up, left) + 1`, then bottom-right to top-left taking `min(current, down + 1, right + 1)`. DP is taught from Day 29.

**Why it works.** In a grid without obstacles, a nearest zero at (zr, zc) is reached by a monotone path; the first sweep is exact for zeros up-left of the cell, and the second sweep combines that with zeros in the other directions, because any monotone path decomposes into a down/right part after an up/left part [Likely] (standard argument; the checker confirms it against the brute force) [Certain].

**Complexity.** Time O(m·n), space O(1) extra besides the output [Certain].

```python
class Solution:
    def updateMatrix(self, mat: List[List[int]]) -> List[List[int]]:
        m, n = len(mat), len(mat[0])
        INF = m + n
        d = [[0 if v == 0 else INF for v in row] for row in mat]
        for r in range(m):
            for c in range(n):
                if d[r][c]:
                    if r:
                        d[r][c] = min(d[r][c], d[r - 1][c] + 1)
                    if c:
                        d[r][c] = min(d[r][c], d[r][c - 1] + 1)
        for r in range(m - 1, -1, -1):
            for c in range(n - 1, -1, -1):
                if r + 1 < m:
                    d[r][c] = min(d[r][c], d[r + 1][c] + 1)
                if c + 1 < n:
                    d[r][c] = min(d[r][c], d[r][c + 1] + 1)
        return d
```

## Interview choice
Approach 1 [Likely]; mention Approach 2 as the constant-extra-space alternative.

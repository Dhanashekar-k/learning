# 1926. Nearest Exit from Entrance in Maze: solutions

[LeetCode 1926](https://leetcode.com/problems/nearest-exit-from-entrance-in-maze/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Relax distances by sweeps until stable; take the best exit.

**Complexity.** Time O((m·n)^2), space O(m·n) [Certain].

```python
class Solution:
    def nearestExit(self, maze: List[List[str]], entrance: List[int]) -> int:
        m, n = len(maze), len(maze[0])
        INF = float("inf")
        d = [[INF] * n for _ in range(m)]
        er, ec = entrance
        d[er][ec] = 0
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    if maze[r][c] != ".":
                        continue
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < m and 0 <= nc < n and d[nr][nc] + 1 < d[r][c]:
                            d[r][c] = d[nr][nc] + 1
                            changed = True
        exits = [d[r][c] for r in range(m) for c in range(n)
                 if maze[r][c] == "." and (r in (0, m - 1) or c in (0, n - 1)) and (r, c) != (er, ec)]
        best = min(exits, default=INF)
        return best if best < INF else -1
```

## Approach 1: BFS from the entrance, stop at the first exit
**Idea.** Search outward; the first open border cell found (not the entrance) is the nearest. Taught on Day 23.

**Why it works.** BFS discovers cells in non-decreasing distance; a border cell discovered at distance d + 1 is at least as close as any exit discovered later [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def nearestExit(self, maze: List[List[str]], entrance: List[int]) -> int:
        m, n = len(maze), len(maze[0])
        er, ec = entrance
        seen = [[False] * n for _ in range(m)]
        seen[er][ec] = True
        q = deque([(er, ec, 0)])
        while q:
            r, c, d = q.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and maze[nr][nc] == "." and not seen[nr][nc]:
                    if nr in (0, m - 1) or nc in (0, n - 1):
                        return d + 1
                    seen[nr][nc] = True
                    q.append((nr, nc, d + 1))
        return -1
```

## Interview choice
Approach 1 [Likely]. The one trap is excluding the entrance.

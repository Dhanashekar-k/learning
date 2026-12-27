# 286. Walls and Gates: solutions

[LeetCode 286](https://leetcode.com/problems/walls-and-gates/) (Premium) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The method changes `rooms` in place and returns nothing; the checker inspects the grid afterwards.

## Brute force
**Idea.** A BFS from every empty room to its nearest gate.

**Complexity.** Time O((m·n)^2), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def wallsAndGates(self, rooms: List[List[int]]) -> None:
        INF, m, n = 2147483647, len(rooms), len(rooms[0])
        result = [row[:] for row in rooms]
        for r in range(m):
            for c in range(n):
                if rooms[r][c] != INF:
                    continue
                seen, q = {(r, c)}, deque([(r, c, 0)])
                while q:
                    i, j, d = q.popleft()
                    if rooms[i][j] == 0:
                        result[r][c] = d
                        break
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and (ni, nj) not in seen and rooms[ni][nj] != -1:
                            seen.add((ni, nj))
                            q.append((ni, nj, d + 1))
        for r in range(m):
            rooms[r][:] = result[r]
```

## Approach 1: Multi-source BFS from all gates
**Idea.** Seed the queue with every gate; write each room's distance when first reached. Taught on Day 23.

**Why it works.** BFS from a set of sources reaches each cell first at its distance to the nearest source; walls are never entered; rooms not reachable keep INF [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def wallsAndGates(self, rooms: List[List[int]]) -> None:
        INF, m, n = 2147483647, len(rooms), len(rooms[0])
        q = deque((r, c) for r in range(m) for c in range(n) if rooms[r][c] == 0)
        while q:
            r, c = q.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and rooms[nr][nc] == INF:
                    rooms[nr][nc] = rooms[r][c] + 1
                    q.append((nr, nc))
```

## Interview choice
Approach 1 [Likely]; it is the same pattern as 01 Matrix and Rotting Oranges.

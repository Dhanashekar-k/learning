# 733. Flood Fill: solutions

[LeetCode 733](https://leetcode.com/problems/flood-fill/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Grow the marked region by full-grid sweeps until it stops changing.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
class Solution:
    def floodFill(self, image: List[List[int]], sr: int, sc: int, color: int) -> List[List[int]]:
        m, n, old = len(image), len(image[0]), image[sr][sc]
        mark = [[False] * n for _ in range(m)]
        mark[sr][sc] = True
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    if mark[r][c] or image[r][c] != old:
                        continue
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < m and 0 <= nc < n and mark[nr][nc]:
                            mark[r][c] = changed = True
                            break
        return [[color if mark[r][c] else image[r][c] for c in range(n)] for r in range(m)]
```

## Approach 1: Iterative DFS, recolour on push
**Idea.** A stack of frontier cells; the new colour marks visited cells. Taught on Day 22.

**Why it works.** Every cell pushed has the old colour and is connected to the start; every connected old-colour cell is adjacent to some pushed cell and gets pushed when that one is popped. The early return when `old == color` prevents re-pushing [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def floodFill(self, image: List[List[int]], sr: int, sc: int, color: int) -> List[List[int]]:
        old = image[sr][sc]
        if old == color:
            return image
        m, n = len(image), len(image[0])
        image[sr][sc] = color
        stack = [(sr, sc)]
        while stack:
            r, c = stack.pop()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and image[nr][nc] == old:
                    image[nr][nc] = color
                    stack.append((nr, nc))
        return image
```

## Approach 2: BFS
**Idea.** The same with a queue. BFS is taught on Day 23.

**Why it works.** Same frontier argument; the visiting order does not matter for a fill [Certain].

**Complexity.** Time O(m·n), space O(m + n) for the queue on typical shapes, O(m·n) worst case [Certain].

```python
from collections import deque

class Solution:
    def floodFill(self, image: List[List[int]], sr: int, sc: int, color: int) -> List[List[int]]:
        old = image[sr][sc]
        if old == color:
            return image
        m, n = len(image), len(image[0])
        image[sr][sc] = color
        q = deque([(sr, sc)])
        while q:
            r, c = q.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and image[nr][nc] == old:
                    image[nr][nc] = color
                    q.append((nr, nc))
        return image
```

## Interview choice
Approach 1 [Likely]; mention the same-colour guard first, because it is the classic infinite-loop bug.

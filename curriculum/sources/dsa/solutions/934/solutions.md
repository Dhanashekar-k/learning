# 934. Shortest Bridge: solutions

[LeetCode 934](https://leetcode.com/problems/shortest-bridge/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Label the islands; minimum Manhattan distance minus one over all cross pairs.

**Complexity.** Time O(n^4), space O(n^2) [Certain].

```python
class Solution:
    def shortestBridge(self, grid: List[List[int]]) -> int:
        n = len(grid)
        label = [[0] * len(grid[0]) for _ in range(n)]
        islands = []
        for r in range(n):
            for c in range(len(grid[0])):
                if grid[r][c] == 1 and not label[r][c]:
                    cells, stack = [], [(r, c)]
                    label[r][c] = len(islands) + 1
                    while stack:
                        x, y = stack.pop()
                        cells.append((x, y))
                        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                            if 0 <= a < n and 0 <= b < len(grid[0]) and grid[a][b] == 1 and not label[a][b]:
                                label[a][b] = len(islands) + 1
                                stack.append((a, b))
                    islands.append(cells)
        A, B = islands
        return min(abs(x1 - x2) + abs(y1 - y2) for x1, y1 in A for x2, y2 in B) - 1
```

## Approach 1: Flood fill, then multi-source BFS
**Idea.** Grow the first island one layer at a time until it touches the second. Flood fill is taught on Day 22, multi-source BFS on Day 23.

**Why it works.** BFS from all cells of island A visits cells in non-decreasing distance from A. The first cell of B discovered at layer d means some path from A crosses d water cells, and none crosses fewer, since BFS layers are exact distances [Certain].

**Complexity.** Time O(R · C), space O(R · C) [Certain].

```python
from collections import deque

class Solution:
    def shortestBridge(self, grid: List[List[int]]) -> int:
        R, C = len(grid), len(grid[0])
        seen = [[False] * C for _ in range(R)]
        q = deque()
        start = next((r, c) for r in range(R) for c in range(C) if grid[r][c] == 1)
        stack = [start]
        seen[start[0]][start[1]] = True
        while stack:
            x, y = stack.pop()
            q.append((x, y))
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < R and 0 <= b < C and grid[a][b] == 1 and not seen[a][b]:
                    seen[a][b] = True
                    stack.append((a, b))
        d = 0
        while q:
            for _ in range(len(q)):
                x, y = q.popleft()
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= a < R and 0 <= b < C and not seen[a][b]:
                        if grid[a][b] == 1:
                            return d
                        seen[a][b] = True
                        q.append((a, b))
            d += 1
        return -1
```

## Interview choice
Approach 1 [Likely].

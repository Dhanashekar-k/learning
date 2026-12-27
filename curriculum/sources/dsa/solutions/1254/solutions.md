# 1254. Number of Closed Islands: solutions

[LeetCode 1254](https://leetcode.com/problems/number-of-closed-islands/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Minimum-label propagation over land cells; count label classes without border cells.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
class Solution:
    def closedIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        lab = [[r * n + c if grid[r][c] == 0 else -1 for c in range(n)] for r in range(m)]
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    if lab[r][c] < 0:
                        continue
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < m and 0 <= nc < n and 0 <= lab[nr][nc] < lab[r][c]:
                            lab[r][c] = lab[nr][nc]
                            changed = True
        labels = {x for row in lab for x in row if x >= 0}
        border = {lab[r][c] for r in range(m) for c in range(n)
                  if lab[r][c] >= 0 and (r in (0, m - 1) or c in (0, n - 1))}
        return len(labels - border)
```

## Approach 1: Sink border islands, then count
**Idea.** Flood every island that touches the border; count the islands that remain. Taught on Day 22.

**Why it works.** After the first phase, no land cell is connected to the border, and every closed island is untouched (a closed island has no path to border land). The second phase counts each remaining island once [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def closedIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])

        def sink(r, c):
            grid[r][c] = 1
            stack = [(r, c)]
            while stack:
                i, j = stack.pop()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == 0:
                        grid[ni][nj] = 1
                        stack.append((ni, nj))

        for r in range(m):
            for c in range(n):
                if (r in (0, m - 1) or c in (0, n - 1)) and grid[r][c] == 0:
                    sink(r, c)
        count = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] == 0:
                    count += 1
                    sink(r, c)
        return count
```

## Approach 2: One traversal per island that reports border contact
**Idea.** Flood each island once; while flooding, note whether any cell lies on the border; count the islands that never touched it.

**Why it works.** An island is closed exactly when none of its cells is on the border, and the traversal visits all of its cells [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def closedIsland(self, grid: List[List[int]]) -> int:
        m, n, count = len(grid), len(grid[0]), 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] != 0:
                    continue
                grid[r][c] = 1
                stack, closed = [(r, c)], True
                while stack:
                    i, j = stack.pop()
                    if i in (0, m - 1) or j in (0, n - 1):
                        closed = False
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == 0:
                            grid[ni][nj] = 1
                            stack.append((ni, nj))
                count += closed
        return count
```

## Interview choice
Either [Likely]; Approach 1 reuses the Surrounded Regions idea, Approach 2 needs only one pass.

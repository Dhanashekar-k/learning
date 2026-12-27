# 1905. Count Sub Islands: solutions

[LeetCode 1905](https://leetcode.com/problems/count-sub-islands/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Label grid2's islands by propagation, then check every label's cells against grid1.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
class Solution:
    def countSubIslands(self, grid1: List[List[int]], grid2: List[List[int]]) -> int:
        m, n = len(grid2), len(grid2[0])
        lab = [[r * n + c if grid2[r][c] else -1 for c in range(n)] for r in range(m)]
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
        bad = {lab[r][c] for r in range(m) for c in range(n) if lab[r][c] >= 0 and not grid1[r][c]}
        return len({x for row in lab for x in row if x >= 0} - bad)
```

## Approach 1: One DFS per island with a running flag
**Idea.** Sink each grid2 island fully while checking every cell against grid1. Taught on Day 22.

**Why it works.** The traversal visits exactly the island's cells; the flag is true exactly when all of them are land in grid1. Finishing the traversal regardless of the flag ensures the island is not revisited [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def countSubIslands(self, grid1: List[List[int]], grid2: List[List[int]]) -> int:
        m, n, count = len(grid2), len(grid2[0]), 0
        for r in range(m):
            for c in range(n):
                if not grid2[r][c]:
                    continue
                grid2[r][c] = 0
                stack, ok = [(r, c)], True
                while stack:
                    i, j = stack.pop()
                    if not grid1[i][j]:
                        ok = False
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and grid2[ni][nj]:
                            grid2[ni][nj] = 0
                            stack.append((ni, nj))
                count += ok
        return count
```

## Approach 2: Remove disqualified islands first, then count
**Idea.** Sink every grid2 island that touches a cell which is water in grid1; then every remaining island of grid2 is a sub-island.

**Why it works.** An island is disqualified exactly when it contains a cell that is water in grid1, and the first phase removes exactly those islands [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def countSubIslands(self, grid1: List[List[int]], grid2: List[List[int]]) -> int:
        m, n = len(grid2), len(grid2[0])

        def sink(r, c):
            grid2[r][c] = 0
            stack = [(r, c)]
            while stack:
                i, j = stack.pop()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= ni < m and 0 <= nj < n and grid2[ni][nj]:
                        grid2[ni][nj] = 0
                        stack.append((ni, nj))

        for r in range(m):
            for c in range(n):
                if grid2[r][c] and not grid1[r][c]:
                    sink(r, c)
        count = 0
        for r in range(m):
            for c in range(n):
                if grid2[r][c]:
                    count += 1
                    sink(r, c)
        return count
```

## Interview choice
Approach 1 [Likely]; the trap to name is returning early from the traversal.

# 695. Max Area of Island: solutions

[LeetCode 695](https://leetcode.com/problems/max-area-of-island/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Minimum-label propagation, then the largest label class.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
from collections import Counter

class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        lab = [[r * n + c if grid[r][c] else -1 for c in range(n)] for r in range(m)]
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
        sizes = Counter(x for row in lab for x in row if x >= 0)
        return max(sizes.values(), default=0)
```

## Approach 1: Iterative DFS counting each island
**Idea.** Sink each island while counting its cells. Taught on Day 22.

**Why it works.** Each traversal visits exactly one island and counts each of its cells once (at marking time) [Certain].

**Complexity.** Time O(m·n), space O(m·n) worst case for the stack [Certain].

```python
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n, best = len(grid), len(grid[0]), 0
        for r in range(m):
            for c in range(n):
                if not grid[r][c]:
                    continue
                grid[r][c] = 0
                stack, area = [(r, c)], 1
                while stack:
                    i, j = stack.pop()
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and grid[ni][nj]:
                            grid[ni][nj] = 0
                            area += 1
                            stack.append((ni, nj))
                best = max(best, area)
        return best
```

## Approach 2: Union-find with component sizes
**Idea.** Union adjacent land cells, keeping a size per root; the answer is the largest size. Union-find is taught on Day 25.

**Why it works.** Sets end up equal to islands; union by size keeps each root's size equal to its set's cell count [Certain].

**Complexity.** Time O(m·n·α), space O(m·n) [Certain].

```python
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        parent = list(range(m * n))
        size = [1] * (m * n)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        best = 0
        for r in range(m):
            for c in range(n):
                if not grid[r][c]:
                    continue
                best = max(best, 1)
                for nr, nc in ((r - 1, c), (r, c - 1)):
                    if nr >= 0 and nc >= 0 and grid[nr][nc]:
                        a, b = find(r * n + c), find(nr * n + nc)
                        if a != b:
                            if size[a] < size[b]:
                                a, b = b, a
                            parent[b] = a
                            size[a] += size[b]
                            best = max(best, size[a])
        return best
```

## Interview choice
Approach 1 [Likely]; it is Number of Islands with a counter.

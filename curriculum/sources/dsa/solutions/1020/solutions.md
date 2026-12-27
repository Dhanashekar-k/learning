# 1020. Number of Enclaves: solutions

[LeetCode 1020](https://leetcode.com/problems/number-of-enclaves/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Minimum-label propagation; sum the sizes of classes without border cells.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
from collections import Counter

class Solution:
    def numEnclaves(self, grid: List[List[int]]) -> int:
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
        border = {lab[r][c] for r in range(m) for c in range(n) if lab[r][c] >= 0 and (r in (0, m - 1) or c in (0, n - 1))}
        return sum(s for k, s in sizes.items() if k not in border)
```

## Approach 1: Sink border-connected land, count the rest
**Idea.** One multi-source DFS from all border land cells. Taught on Day 22.

**Why it works.** A land cell can walk off the grid exactly when it is connected to border land; the traversal removes exactly those cells [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def numEnclaves(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        stack = []
        for r in range(m):
            for c in range(n):
                if (r in (0, m - 1) or c in (0, n - 1)) and grid[r][c]:
                    grid[r][c] = 0
                    stack.append((r, c))
        while stack:
            r, c = stack.pop()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and grid[nr][nc]:
                    grid[nr][nc] = 0
                    stack.append((nr, nc))
        return sum(map(sum, grid))
```

## Approach 2: Union-find with a virtual border node
**Idea.** Union adjacent land cells, and border land with a virtual node; count land cells not in the virtual node's set. Union-find is taught on Day 25.

**Why it works.** Sets are land regions; the virtual node joins exactly the border-connected ones [Certain].

**Complexity.** Time O(m·n·α), space O(m·n) [Certain].

```python
class Solution:
    def numEnclaves(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        edge = m * n
        parent = list(range(m * n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for r in range(m):
            for c in range(n):
                if not grid[r][c]:
                    continue
                i = r * n + c
                if r in (0, m - 1) or c in (0, n - 1):
                    parent[find(i)] = find(edge)
                if r + 1 < m and grid[r + 1][c]:
                    parent[find(i)] = find(i + n)
                if c + 1 < n and grid[r][c + 1]:
                    parent[find(i)] = find(i + 1)
        root = find(edge)
        return sum(1 for r in range(m) for c in range(n) if grid[r][c] and find(r * n + c) != root)
```

## Interview choice
Approach 1 [Likely]; it is Surrounded Regions with a count.

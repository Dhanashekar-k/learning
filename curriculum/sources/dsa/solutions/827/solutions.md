# 827. Making A Large Island: solutions

[LeetCode 827](https://leetcode.com/problems/making-a-large-island/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Flip each zero and recount.

**Complexity.** Time O(n^4), space O(n²) [Certain].

```python
class Solution:
    def largestIsland(self, grid: List[List[int]]) -> int:
        n = len(grid)

        def biggest(g):
            seen = [[False] * n for _ in range(n)]
            best = 0
            for r in range(n):
                for c in range(n):
                    if g[r][c] and not seen[r][c]:
                        seen[r][c] = True
                        stack, size = [(r, c)], 0
                        while stack:
                            a, b = stack.pop()
                            size += 1
                            for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                                if 0 <= x < n and 0 <= y < n and g[x][y] and not seen[x][y]:
                                    seen[x][y] = True
                                    stack.append((x, y))
                        best = max(best, size)
            return best

        best = biggest(grid)
        for r in range(n):
            for c in range(n):
                if grid[r][c] == 0:
                    grid[r][c] = 1
                    best = max(best, biggest(grid))
                    grid[r][c] = 0
        return best
```

## Approach 1: Label islands, then score each zero
**Idea.** One labelling pass, one scoring pass. Grid traversal is taught on Day 22.

**Why it works.** Flipping a zero joins exactly the islands that touch it, plus the cell itself; islands are disjoint, so their sizes add once each when collected in a set of ids [Certain].

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def largestIsland(self, grid: List[List[int]]) -> int:
        n = len(grid)
        label = [[0] * n for _ in range(n)]
        size = [0, 0]
        nid = 2
        for r in range(n):
            for c in range(n):
                if grid[r][c] and not label[r][c]:
                    label[r][c] = nid
                    stack, s = [(r, c)], 0
                    while stack:
                        a, b = stack.pop()
                        s += 1
                        for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                            if 0 <= x < n and 0 <= y < n and grid[x][y] and not label[x][y]:
                                label[x][y] = nid
                                stack.append((x, y))
                    size.append(s)
                    nid += 1
        best = max(size)
        for r in range(n):
            for c in range(n):
                if grid[r][c] == 0:
                    ids = {label[x][y] for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
                           if 0 <= x < n and 0 <= y < n and grid[x][y]}
                    best = max(best, 1 + sum(size[i] for i in ids))
        return best
```

## Approach 2: Union-find over cells
**Idea.** Same scoring, with components from union-find. Union-find is taught on Day 25.

**Why it works.** After uniting every pair of adjacent land cells, each root's size is its island's size; a zero merges the distinct roots around it [Certain].

**Complexity.** Time O(n² α(n²)), space O(n²) [Certain].

```python
class Solution:
    def largestIsland(self, grid: List[List[int]]) -> int:
        n = len(grid)
        parent = list(range(n * n))
        size = [1] * (n * n)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            a, b = find(a), find(b)
            if a != b:
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]

        for r in range(n):
            for c in range(n):
                if grid[r][c]:
                    if r + 1 < n and grid[r + 1][c]:
                        union(r * n + c, (r + 1) * n + c)
                    if c + 1 < n and grid[r][c + 1]:
                        union(r * n + c, r * n + c + 1)
        best = max((size[find(i)] for i in range(n * n) if grid[i // n][i % n]), default=0)
        for r in range(n):
            for c in range(n):
                if grid[r][c] == 0:
                    roots = {find(x * n + y) for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
                             if 0 <= x < n and 0 <= y < n and grid[x][y]}
                    best = max(best, 1 + sum(size[t] for t in roots))
        return best
```

## Interview choice
Approach 1 [Likely]; mention union-find as an alternative.

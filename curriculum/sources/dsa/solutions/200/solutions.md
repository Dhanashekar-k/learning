# 200. Number of Islands: solutions

[LeetCode 200](https://leetcode.com/problems/number-of-islands/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Minimum-label propagation until stable; count labels.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        lab = [[r * n + c if grid[r][c] == "1" else -1 for c in range(n)] for r in range(m)]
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
        return len({x for row in lab for x in row if x >= 0})
```

## Approach 1: Iterative DFS that sinks each island
**Idea.** Count a new island at each unvisited land cell, then sink it. Taught on Day 22.

**Why it works.** The traversal from a land cell reaches exactly its connected component; sinking marks it, so each component is counted once, at its first cell in scan order [Certain].

**Complexity.** Time O(m·n), space O(m·n) for the stack worst case [Certain].

```python
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n, count = len(grid), len(grid[0]), 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] != "1":
                    continue
                count += 1
                grid[r][c] = "0"
                stack = [(r, c)]
                while stack:
                    i, j = stack.pop()
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == "1":
                            grid[ni][nj] = "0"
                            stack.append((ni, nj))
        return count
```

## Approach 2: Union-find
**Idea.** Start with one set per land cell; union each land cell with its right and lower land neighbours; the answer is the number of sets. Union-find is taught on Day 25.

**Why it works.** Unions along every adjacent land pair merge exactly the connected components; each successful union reduces the count by one [Certain].

**Complexity.** Time O(m·n·α(m·n)), space O(m·n) [Certain]. Handy when land is added cell by cell (Number of Islands II).

```python
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        parent = list(range(m * n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        count = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] != "1":
                    continue
                count += 1
                for nr, nc in ((r - 1, c), (r, c - 1)):
                    if nr >= 0 and nc >= 0 and grid[nr][nc] == "1":
                        a, b = find(r * n + c), find(nr * n + nc)
                        if a != b:
                            parent[a] = b
                            count -= 1
        return count
```

## Interview choice
Approach 1 [Likely]; mention BFS or union-find as alternatives, and the recursion-depth risk of recursive DFS.

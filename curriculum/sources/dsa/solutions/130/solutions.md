# 130. Surrounded Regions: solutions

[LeetCode 130](https://leetcode.com/problems/surrounded-regions/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Grow the set of border-connected `O`s by sweeps until stable; flip the rest.

**Complexity.** Time O((m·n)^2) worst case, space O(m·n) [Certain].

```python
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        m, n = len(board), len(board[0])
        safe = [[False] * n for _ in range(m)]
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    if board[r][c] != "O" or safe[r][c]:
                        continue
                    on_edge = r in (0, m - 1) or c in (0, n - 1)
                    near = any(0 <= r + dr < m and 0 <= c + dc < n and safe[r + dr][c + dc]
                               for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    if on_edge or near:
                        safe[r][c] = changed = True
        for r in range(m):
            for c in range(n):
                if board[r][c] == "O" and not safe[r][c]:
                    board[r][c] = "X"
```

## Approach 1: DFS from the border, then one sweep
**Idea.** Mark everything reachable from border `O`s; flip the rest. Taught on Day 22.

**Why it works.** An `O` region survives exactly when it contains a border cell, i.e. when it is reachable from a border `O`. The multi-source traversal marks exactly those regions [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        m, n = len(board), len(board[0])
        stack = []
        for r in range(m):
            for c in range(n):
                if (r in (0, m - 1) or c in (0, n - 1)) and board[r][c] == "O":
                    board[r][c] = "#"
                    stack.append((r, c))
        while stack:
            r, c = stack.pop()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and board[nr][nc] == "O":
                    board[nr][nc] = "#"
                    stack.append((nr, nc))
        for r in range(m):
            for c in range(n):
                board[r][c] = "O" if board[r][c] == "#" else "X"
```

## Approach 2: Union-find with a virtual border node
**Idea.** Union every border `O` with a virtual node and every pair of adjacent `O`s; afterwards an `O` is safe exactly when it is in the virtual node's set. Union-find is taught on Day 25.

**Why it works.** Sets are `O` regions, and the virtual node joins exactly the regions with a border cell [Certain].

**Complexity.** Time O(m·n·α), space O(m·n) [Certain].

```python
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        m, n = len(board), len(board[0])
        edge = m * n
        parent = list(range(m * n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            parent[find(a)] = find(b)

        for r in range(m):
            for c in range(n):
                if board[r][c] != "O":
                    continue
                if r in (0, m - 1) or c in (0, n - 1):
                    union(r * n + c, edge)
                if r + 1 < m and board[r + 1][c] == "O":
                    union(r * n + c, (r + 1) * n + c)
                if c + 1 < n and board[r][c + 1] == "O":
                    union(r * n + c, r * n + c + 1)
        root = find(edge)
        for r in range(m):
            for c in range(n):
                if board[r][c] == "O" and find(r * n + c) != root:
                    board[r][c] = "X"
```

## Interview choice
Approach 1 [Likely]; the key sentence is "search from the border, not from the inside".

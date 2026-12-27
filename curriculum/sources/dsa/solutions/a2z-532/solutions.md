# Number of distinct islands: solutions

[Number of Distinct Islands (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/number-of-distinct-islands/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Normalised cell sets compared pairwise.

**Complexity.** Time O(k² · s), space O(n · m) [Certain].

```python
class Solution:
    def countDistinctIslands(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        seen = [[False] * m for _ in range(n)]
        shapes = []
        for r in range(n):
            for c in range(m):
                if grid[r][c] and not seen[r][c]:
                    seen[r][c] = True
                    cells, stack = [], [(r, c)]
                    while stack:
                        a, b = stack.pop()
                        cells.append((a, b))
                        for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                            if 0 <= x < n and 0 <= y < m and grid[x][y] and not seen[x][y]:
                                seen[x][y] = True
                                stack.append((x, y))
                    r0 = min(a for a, _ in cells)
                    c0 = min(b for _, b in cells)
                    shape = {(a - r0, b - c0) for a, b in cells}
                    if all(shape != s for s in shapes):
                        shapes.append(shape)
        return len(shapes)
```

## Approach 1: Canonical offset key in a hash set
**Idea.** Offsets from the row-major first cell, sorted. Taught on Day 22 (traversal) with Day 3 hashing.

**Why it works.** Translation maps an island's row-major first cell to its translate's first cell, so offsets from it are translation-invariant; different shapes give different offset sets [Certain].

**Complexity.** Time O(n · m + Σ s log s), space O(n · m) [Certain].

```python
class Solution:
    def countDistinctIslands(self, grid: List[List[int]]) -> int:
        n, m = len(grid), len(grid[0])
        seen = [[False] * m for _ in range(n)]
        keys = set()
        for r0 in range(n):
            for c0 in range(m):
                if grid[r0][c0] and not seen[r0][c0]:
                    seen[r0][c0] = True
                    offs, stack = [], [(r0, c0)]
                    while stack:
                        a, b = stack.pop()
                        offs.append((a - r0, b - c0))
                        for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                            if 0 <= x < n and 0 <= y < m and grid[x][y] and not seen[x][y]:
                                seen[x][y] = True
                                stack.append((x, y))
                    keys.add(tuple(sorted(offs)))
        return len(keys)
```

## Interview choice
Approach 1 [Likely].

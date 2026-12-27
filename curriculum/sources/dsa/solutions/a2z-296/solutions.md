# Cherry pickup II: solutions

[Chocolate Pickup II (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/chocolate-pickup-ii/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All joint move sequences.

**Complexity.** Time O(9^rows · rows), space O(rows) [Certain].

```python
class Solution:
    def cherryPickup(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def go(r, a, b):
            if not (0 <= a < cols and 0 <= b < cols):
                return float("-inf")
            here = grid[r][a] + (grid[r][b] if a != b else 0)
            if r == rows - 1:
                return here
            return here + max(go(r + 1, a + x, b + y) for x in (-1, 0, 1) for y in (-1, 0, 1))

        return go(0, 0, cols - 1)
```

## Approach 1: DP over (row, c1, c2)
**Idea.** Joint state for both robots. Grid DP is taught on Day 31.

**Why it works.** The robots move down in lockstep, so after any number of steps they are on the same row; the future depends only on that row and their two columns [Certain].

**Complexity.** Time O(rows · cols² · 9), space O(cols²) [Certain].

```python
class Solution:
    def cherryPickup(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        NEG = float("-inf")
        last = grid[-1]
        dp = [[last[a] + (last[b] if a != b else 0) for b in range(cols)] for a in range(cols)]
        for r in range(rows - 2, -1, -1):
            row = grid[r]
            new = [[NEG] * cols for _ in range(cols)]
            for a in range(cols):
                for b in range(cols):
                    best = NEG
                    for x in (a - 1, a, a + 1):
                        if 0 <= x < cols:
                            dx = dp[x]
                            for y in (b - 1, b, b + 1):
                                if 0 <= y < cols and dx[y] > best:
                                    best = dx[y]
                    new[a][b] = row[a] + (row[b] if a != b else 0) + best
            dp = new
        return dp[0][cols - 1]
```

## Interview choice
Approach 1 [Likely].

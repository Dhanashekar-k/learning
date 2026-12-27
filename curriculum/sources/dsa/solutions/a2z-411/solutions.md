# Pattern 19: solutions

[Pattern 19](https://takeuforward.org/practice/dsa/pattern-19?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern19(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) of the 2n × 2n grid is a star when its distance from the nearer side is below the row's star count.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern19(self, n: int) -> List[str]:
        H = W = 2 * n
        def inside(r, c):
            k = n - r if r < n else r - n + 1      # stars on each side in row r
            return c < k or c >= W - k
        grid = [[" "] * W for _ in range(H)]
        for r in range(H):
            for c in range(W):
                if inside(r, c):
                    grid[r][c] = "*"
        return ["".join(row).rstrip() for row in grid]
```

## Approach 1: Build each row from its runs
**Idea.** Top row r (0-based) is `"*" * (n - r) + " " * (2 * r) + "*" * (n - r)`; bottom row r is `"*" * (r + 1) + " " * (2 * (n - r - 1)) + "*" * (r + 1)`.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern19(self, n: int) -> List[str]:
        top = ["*" * (n - r) + " " * (2 * r) + "*" * (n - r) for r in range(n)]
        bottom = ["*" * (r + 1) + " " * (2 * (n - r - 1)) + "*" * (r + 1) for r in range(n)]
        return top + bottom
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

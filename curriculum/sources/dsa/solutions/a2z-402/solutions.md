# Pattern 10: solutions

[Pattern 10](https://takeuforward.org/practice/dsa/pattern-10?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern10(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) of the (2n − 1) × n grid is a star when c ≤ min(r, 2n − 2 − r).

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern10(self, n: int) -> List[str]:
        H, W = 2 * n - 1, n
        def inside(r, c):
            return c <= min(r, 2 * n - 2 - r)
        grid = [[" "] * W for _ in range(H)]
        for r in range(H):
            for c in range(W):
                if inside(r, c):
                    grid[r][c] = "*"
        return ["".join(row).rstrip() for row in grid]
```

## Approach 1: Build each row from its runs
**Idea.** Row i (1 ≤ i ≤ 2n − 1) is `"*" * min(i, 2 * n - i)`.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern10(self, n: int) -> List[str]:
        return ["*" * min(i, 2 * n - i) for i in range(1, 2 * n)]
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

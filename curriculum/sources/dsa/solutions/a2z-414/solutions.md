# Pattern 21: solutions

[Pattern 21](https://takeuforward.org/practice/dsa/pattern-21?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern21(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) is a star when r or c is 0 or n − 1.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern21(self, n: int) -> List[str]:
        H = W = n
        def inside(r, c):
            return r in (0, n - 1) or c in (0, n - 1)
        grid = [[" "] * W for _ in range(H)]
        for r in range(H):
            for c in range(W):
                if inside(r, c):
                    grid[r][c] = "*"
        return ["".join(row).rstrip() for row in grid]
```

## Approach 1: Build each row from its runs
**Idea.** First and last rows are `"*" * n`; middle rows are `"*" + " " * (n - 2) + "*"`.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern21(self, n: int) -> List[str]:
        if n == 1:
            return ["*"]
        edge, mid = "*" * n, "*" + " " * (n - 2) + "*"
        return [edge] + [mid] * (n - 2) + [edge]
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

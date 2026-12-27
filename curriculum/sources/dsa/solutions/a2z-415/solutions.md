# Pattern 22: solutions

[Pattern 22](https://takeuforward.org/practice/dsa/pattern-22?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern22(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: token (r, c) is n minus its distance to the nearest edge.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern22(self, n: int) -> List[str]:
        size = 2 * n - 1
        grid = [[0] * size for _ in range(size)]
        for layer in range(n):                       # paint rings from the outside in
            for r in range(layer, size - layer):
                for c in range(layer, size - layer):
                    grid[r][c] = n - layer
        return [" ".join(map(str, row)) for row in grid]
```

## Approach 1: Build each row from its runs
**Idea.** Row r holds `n - min(r, c, 2n - 2 - r, 2n - 2 - c)` for each column c.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern22(self, n: int) -> List[str]:
        size = 2 * n - 1
        return [" ".join(str(n - min(r, c, size - 1 - r, size - 1 - c)) for c in range(size)) for r in range(size)]
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

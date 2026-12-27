# Pattern 12: solutions

[Pattern 12](https://takeuforward.org/practice/dsa/pattern-12?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern12(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) of the n × 2n grid holds c + 1 when c ≤ r, holds 2n − c when c ≥ 2n − 1 − r, else a space.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern12(self, n: int) -> List[str]:
        rows = []
        for r in range(n):
            row = []
            for c in range(2 * n):
                if c <= r:
                    row.append(str(c + 1))
                elif c >= 2 * n - 1 - r:
                    row.append(str(2 * n - c))
                else:
                    row.append(" ")
            rows.append("".join(row))
        return rows
```

## Approach 1: Build each row from its runs
**Idea.** Row i is `inc + " " * (2 * (n - i)) + inc[::-1]` with `inc = "".join(map(str, range(1, i + 1)))`.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern12(self, n: int) -> List[str]:
        rows = []
        for i in range(1, n + 1):
            inc = "".join(str(j) for j in range(1, i + 1))
            rows.append(inc + " " * (2 * (n - i)) + inc[::-1])
        return rows
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

# Pattern 17: solutions

[Pattern 17](https://takeuforward.org/practice/dsa/pattern-17?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern17(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) of the n × (2n − 1) grid holds chr(65 + r − |c − (n − 1)|) when |c − (n − 1)| ≤ r.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern17(self, n: int) -> List[str]:
        rows = []
        for r in range(n):
            row = []
            for c in range(2 * n - 1):
                d = abs(c - (n - 1))
                row.append(chr(65 + r - d) if d <= r else " ")
            rows.append("".join(row).rstrip())
        return rows
```

## Approach 1: Build each row from its runs
**Idea.** Row i is `" " * (n - i) + up + up[-2::-1]` with `up` the first i letters.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern17(self, n: int) -> List[str]:
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        rows = []
        for i in range(1, n + 1):
            up = letters[:i]
            rows.append(" " * (n - i) + up + up[-2::-1])
        return rows
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

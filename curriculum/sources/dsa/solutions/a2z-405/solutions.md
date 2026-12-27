# Pattern 13: solutions

[Pattern 13](https://takeuforward.org/practice/dsa/pattern-13?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern13(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: token (r, c) for c ≤ r is r(r + 1)/2 + c + 1.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern13(self, n: int) -> List[str]:
        rows = []
        for r in range(n):
            rows.append(" ".join(str(r * (r + 1) // 2 + c + 1) for c in range(r + 1)))
        return rows
```

## Approach 1: Build each row from its runs
**Idea.** Keep a running counter; row i takes the next i values.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern13(self, n: int) -> List[str]:
        rows, k = [], 1
        for i in range(1, n + 1):
            rows.append(" ".join(str(v) for v in range(k, k + i)))
            k += i
        return rows
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

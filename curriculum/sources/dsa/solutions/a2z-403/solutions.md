# Pattern 11: solutions

[Pattern 11](https://takeuforward.org/practice/dsa/pattern-11?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern11(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: token (r, c) for c ≤ r (0-based) is 1 when r + c is even, else 0.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern11(self, n: int) -> List[str]:
        rows = []
        for r in range(n):
            tokens = []
            for c in range(r + 1):
                tokens.append("1" if (r + c) % 2 == 0 else "0")
            rows.append(" ".join(tokens))
        return rows
```

## Approach 1: Build each row from its runs
**Idea.** Row i is the digits `(i + j + 1) % 2` for j = 0 … i − 1 joined by spaces.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern11(self, n: int) -> List[str]:
        rows = []
        for i in range(1, n + 1):
            start = i % 2
            rows.append(" ".join(str((start + j) % 2) for j in range(i)))
        return rows
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

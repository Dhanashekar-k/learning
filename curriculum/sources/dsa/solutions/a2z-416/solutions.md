# Pattern 3: solutions

[Pattern 3](https://takeuforward.org/practice/dsa/pattern-3?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern3(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: token (r, c) for c ≤ r is c + 1.

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern3(self, n: int) -> List[str]:
        rows = []
        for r in range(n):
            tokens = []
            for c in range(n):
                if c <= r:
                    tokens.append(str(c + 1))
            rows.append(" ".join(tokens))
        return rows
```

## Approach 1: Build each row from its runs
**Idea.** Row i is `" ".join(map(str, range(1, i + 1)))`.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern3(self, n: int) -> List[str]:
        return [" ".join(str(j) for j in range(1, i + 1)) for i in range(1, n + 1)]
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

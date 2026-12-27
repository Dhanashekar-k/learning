# Pattern 14: solutions

[Pattern 14](https://takeuforward.org/practice/dsa/pattern-14?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern14(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) for c ≤ r is the letter chr(65 + c).

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern14(self, n: int) -> List[str]:
        rows = []
        for r in range(n):
            rows.append("".join(chr(65 + c) for c in range(n) if c <= r))
        return rows
```

## Approach 1: Build each row from its runs
**Idea.** Row i is the first i letters of the alphabet.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern14(self, n: int) -> List[str]:
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        return [letters[:i] for i in range(1, n + 1)]
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

# Pattern 15: solutions

[Pattern 15](https://takeuforward.org/practice/dsa/pattern-15?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Unclear] = not checked against the source.

The signature `pattern15(self, n)` returning a list of rows is chosen here [Unclear]; to print, write `print("\n".join(rows))`.

## Brute force
**Idea.** Fill a grid from a per-cell rule: cell (r, c) for c < n − r is chr(65 + c).

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def pattern15(self, n: int) -> List[str]:
        return ["".join(chr(65 + c) for c in range(n) if c < n - r) for r in range(n)]
```

## Approach 1: Build each row from its runs
**Idea.** Row i is the first n − i + 1 letters.

**Why it works.** The run lengths are exactly the counts of cells the per-cell rule marks in that row, in the same left-to-right order, so both constructions produce identical rows [Certain].

**Complexity.** Time O(n²) (the output size), space O(n²) for the returned rows [Certain].

```python
class Solution:
    def pattern15(self, n: int) -> List[str]:
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        return [letters[:n - i + 1] for i in range(1, n + 1)]
```

## Interview choice
Approach 1 [Certain]: state the run-length formulas for row i first, check them on rows 1 and n, then code.

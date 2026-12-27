# Pascal's Triangle II: solutions

[Pascal's Triangle II (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/pascal-triangle0652/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All rows by Pascal's rule.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def nthRowOfPascalTriangle(self, n: int) -> List[int]:
        row = [1]
        for _ in range(n - 1):
            row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
        return row
```

## Approach 1: Multiplicative formula along the row
**Idea.** Each entry from its left neighbour.

**Why it works.** C(r, c) = C(r, c − 1) · (r − c + 1) / c, and the product row[-1] · (r − c + 1) equals c · C(r, c), so integer division is exact [Certain].

**Complexity.** Time O(n) big-integer operations, space O(n) [Certain].

```python
class Solution:
    def nthRowOfPascalTriangle(self, n: int) -> List[int]:
        r = n - 1
        row = [1]
        for c in range(1, r + 1):
            row.append(row[-1] * (r - c + 1) // c)
        return row
```

## Interview choice
Approach 1 [Likely]; with a modulus, use Pascal's rule or modular inverses instead of exact division.

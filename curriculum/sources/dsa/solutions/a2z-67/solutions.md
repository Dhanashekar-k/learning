# Matrix Median: solutions

[Matrix Median (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/median-in-a-row-wise-sorted-matrix1527/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Flatten and sort.

**Complexity.** Time O(RC log RC), space O(RC) [Certain].

```python
class Solution:
    def median(self, mat: List[List[int]]) -> int:
        vals = sorted(v for row in mat for v in row)
        return vals[len(vals) // 2]
```

## Approach 1: Binary search on the value
**Idea.** Count elements ≤ v with an upper bound in each row.

**Why it works.** count(v) is non-decreasing in v, and the median is the smallest value whose count reaches (RC + 1)/2; that value always occurs in the matrix because count only increases at matrix values [Certain].

**Complexity.** Time O(R · log C · log V), space O(1) [Certain].

```python
from bisect import bisect_right

class Solution:
    def median(self, mat: List[List[int]]) -> int:
        R, C = len(mat), len(mat[0])
        need = (R * C + 1) // 2
        lo = min(row[0] for row in mat)
        hi = max(row[-1] for row in mat)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum(bisect_right(row, mid) for row in mat) >= need:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely].

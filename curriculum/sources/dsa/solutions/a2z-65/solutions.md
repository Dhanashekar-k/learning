# Find Peak Element - II: solutions

[Find a Peak Element II (LeetCode 1901, Striver A2Z item)](https://leetcode.com/problems/find-a-peak-element-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any peak is accepted; the checker validates the four-neighbour condition.

## Brute force
**Idea.** Scan for the first peak.

**Complexity.** Time O(m · n), space O(1) [Certain].

```python
class Solution:
    def findPeakGrid(self, mat: List[List[int]]) -> List[int]:
        m, n = len(mat), len(mat[0])
        def at(i, j):
            return mat[i][j] if 0 <= i < m and 0 <= j < n else -1
        for i in range(m):
            for j in range(n):
                v = mat[i][j]
                if v > at(i - 1, j) and v > at(i + 1, j) and v > at(i, j - 1) and v > at(i, j + 1):
                    return [i, j]
        return [-1, -1]
```

## Approach 1: Binary search over columns with column maxima
**Idea.** Halve the columns using the column maximum. Taught on Day 10.

**Why it works.** Let r be the row of the maximum in column mid, so mat[r][mid] beats its vertical neighbours. If its right neighbour is larger, a walk that always steps to a larger neighbour, started there, can never re-enter column mid (every cell of that column is at most mat[r][mid]) and must end at a peak on the right; otherwise the same walk started at (r, mid) ends at column mid or to its left. That the kept range always still holds a peak after several halvings follows because the walk's values only grow past the maxima of the columns already discarded [Likely]; the checker validates every returned peak.

**Complexity.** Time O(m log n), space O(1) [Certain].

```python
class Solution:
    def findPeakGrid(self, mat: List[List[int]]) -> List[int]:
        m, n = len(mat), len(mat[0])
        lo, hi = 0, n - 1
        while lo < hi:
            mid = (lo + hi) // 2
            r = max(range(m), key=lambda i: mat[i][mid])
            if mat[r][mid + 1] > mat[r][mid]:
                lo = mid + 1
            else:
                hi = mid
        r = max(range(m), key=lambda i: mat[i][lo])
        return [r, lo]
```

## Interview choice
Approach 1 [Likely].

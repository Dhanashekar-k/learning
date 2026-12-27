# 74. Search a 2D Matrix: solutions

[LeetCode 74](https://leetcode.com/problems/search-a-2d-matrix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Look at every cell.

**Complexity.** Time O(m·n), space O(1) [Certain].

```python
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        return any(target in row for row in matrix)
```

## Approach 1: Binary search on the flattened index
**Idea.** Positions 0..m·n − 1 in row-major order are sorted; map a position to a cell with `divmod`. Taught on Day 10.

**Why it works.** Rows are sorted and each row starts above the previous row's end, so row-major order is sorted. The closed-range invariant of binary search applies unchanged to this virtual array [Certain].

**Complexity.** Time O(log(m·n)), space O(1) [Certain].

```python
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        m, n = len(matrix), len(matrix[0])
        lo, hi = 0, m * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            v = matrix[mid // n][mid % n]
            if v == target:
                return True
            if v < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
```

## Approach 2: Find the row, then search inside it
**Idea.** Binary-search the last row whose first value is ≤ target, then binary-search that row.

**Why it works.** The target, if present, lies in the last row that starts at or below it, because every later row starts above it and every earlier row ends below that row's start [Certain].

**Complexity.** Time O(log m + log n) = O(log(m·n)), space O(1) [Certain]. Same bound, two clean steps; easier to adapt if rows had different lengths.

```python
from bisect import bisect_left, bisect_right

class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        firsts = [row[0] for row in matrix]
        r = bisect_right(firsts, target) - 1
        if r < 0:
            return False
        row = matrix[r]
        c = bisect_left(row, target)
        return c < len(row) and row[c] == target
```

## Approach 3: Staircase from the top-right corner
**Idea.** Start at the top-right cell; move left if it is too big, down if too small. This works on the weaker LeetCode 240 condition too.

**Why it works.** Invariant: the target, if present, is in the submatrix below and to the left of the current cell. A cell too big rules out its column below it; too small rules out its row to the left [Certain].

**Complexity.** Time O(m + n), space O(1) [Certain]. Slower here; worth knowing because it solves the harder variant.

```python
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        r, c = 0, len(matrix[0]) - 1
        while r < len(matrix) and c >= 0:
            v = matrix[r][c]
            if v == target:
                return True
            if v > target:
                c -= 1
            else:
                r += 1
        return False
```

## Interview choice
Approach 1 [Likely]. Mention Approach 3 if the interviewer weakens the condition to "rows and columns sorted" (LeetCode 240), where flattening no longer works.

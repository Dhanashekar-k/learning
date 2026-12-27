# Search in 2D matrix - II: solutions

[Search a 2D Matrix II (LeetCode 240, Striver A2Z item)](https://leetcode.com/problems/search-a-2d-matrix-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan every cell.

**Complexity.** Time O(m · n), space O(1) [Certain].

```python
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        return any(target in row for row in matrix)
```

## Approach 1: Staircase walk from the top-right
**Idea.** Each step drops a row or a column.

**Why it works.** At (r, c), everything below in column c is ≥ matrix[r][c] and everything left in row r is ≤ it; so a larger value excludes column c and a smaller value excludes row r. The target, if present, stays in the remaining submatrix [Certain].

**Complexity.** Time O(m + n), space O(1) [Certain].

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
Approach 1 [Likely].

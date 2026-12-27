# 73. Set Matrix Zeroes: solutions

[LeetCode 73](https://leetcode.com/problems/set-matrix-zeroes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Copy the matrix; for each zero in the copy, zero its row and column in the original.

**Complexity.** Time O(m·n·(m + n)), space O(m·n) [Certain].

```python
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        copy = [row[:] for row in matrix]
        for i in range(m):
            for j in range(n):
                if copy[i][j] == 0:
                    for k in range(n):
                        matrix[i][k] = 0
                    for k in range(m):
                        matrix[k][j] = 0
```

## Approach 1: Row and column marker sets
**Idea.** Record the rows and columns that contain a zero, then zero them in a second pass. Sets are taught on Day 3.

**Why it works.** The first pass writes nothing, so the sets reflect only original zeros; a cell must become zero exactly when its row or its column is marked [Certain].

**Complexity.** Time O(m·n), space O(m + n) [Certain].

```python
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        rows, cols = set(), set()
        for i, row in enumerate(matrix):
            for j, v in enumerate(row):
                if v == 0:
                    rows.add(i)
                    cols.add(j)
        for i, row in enumerate(matrix):
            for j in range(len(row)):
                if i in rows or j in cols:
                    row[j] = 0
```

## Approach 2: First row and column as markers (O(1) extra space)
**Idea.** Use `matrix[i][0]` to mark row i and `matrix[0][j]` to mark column j; two booleans remember whether the first row and first column themselves had zeros. In the Day 7 matrices coverage lesson.

**Why it works.** Remember first whether row 0 and column 0 contain original zeros. Then, for cells outside row 0 and column 0, a zero writes markers into row 0 and column 0; those marker cells would be zeroed anyway, so overwriting them loses nothing. The interior is zeroed from the markers, and row 0 and column 0 last, from the two booleans [Certain].

**Complexity.** Time O(m·n), space O(1) [Certain].

```python
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        row0 = any(matrix[0][j] == 0 for j in range(n))
        col0 = any(matrix[i][0] == 0 for i in range(m))
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][j] == 0:
                    matrix[i][0] = 0
                    matrix[0][j] = 0
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][0] == 0 or matrix[0][j] == 0:
                    matrix[i][j] = 0
        if row0:
            for j in range(n):
                matrix[0][j] = 0
        if col0:
            for i in range(m):
                matrix[i][0] = 0
```

## Interview choice
Approach 1 first [Likely], then Approach 2 for the constant-space follow-up. The point to explain is the order: interior from markers, then the first row and column from the two flags, so the markers are read before they are overwritten.

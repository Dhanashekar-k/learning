# 48. Rotate Image: solutions

[LeetCode 48](https://leetcode.com/problems/rotate-image/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Fill a new matrix with each cell at its rotated position, then copy it back.

**Complexity.** Time O(n^2), space O(n^2) [Certain]. Breaks the in-place requirement; shown as the reference.

```python
class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        rotated = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                rotated[j][n - 1 - i] = matrix[i][j]
        for i in range(n):
            matrix[i][:] = rotated[i]
```

## Approach 1: Transpose, then reverse each row
**Idea.** Two in-place reflections compose to a clockwise rotation. In the Day 7 matrices coverage lesson.

**Why it works.** After the transpose, cell (i, j) holds old (j, i). Reversing row i moves the value at column n − 1 − j to column j, so cell (i, j) ends with old (n − 1 − j, i), which is the clockwise rotation formula [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:
            row.reverse()
```

## Approach 2: Rotate four cells at a time, layer by layer
**Idea.** For each layer and each offset along its top edge, the four cells top, right, bottom and left form a cycle; move them one step clockwise with one temporary.

**Why it works.** The clockwise rotation maps (i, j) → (j, n − 1 − i) → (n − 1 − i, n − 1 − j) → (n − 1 − j, i) → (i, j), so the cells split into disjoint 4-cycles (plus the centre for odd n). Visiting each cycle once, via one quarter of each layer, rotates every cell exactly once [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain]. Each cell is written once instead of twice.

```python
class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for i in range(n // 2):
            for j in range(i, n - 1 - i):
                tmp = matrix[i][j]
                matrix[i][j] = matrix[n - 1 - j][i]
                matrix[n - 1 - j][i] = matrix[n - 1 - i][n - 1 - j]
                matrix[n - 1 - i][n - 1 - j] = matrix[j][n - 1 - i]
                matrix[j][n - 1 - i] = tmp
```

## Interview choice
Approach 1 [Likely]: easy to state and to prove, and hard to get wrong. Approach 2 is the answer if the interviewer asks to touch each cell once; draw one 4-cycle before writing its four assignments.

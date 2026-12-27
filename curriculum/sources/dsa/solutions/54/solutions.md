# 54. Spiral Matrix: solutions

[LeetCode 54](https://leetcode.com/problems/spiral-matrix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Simulate the walk with a direction and a visited matrix; turn clockwise when blocked.

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        m, n = len(matrix), len(matrix[0])
        seen = [[False] * n for _ in range(m)]
        dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        r = c = d = 0
        out = []
        for _ in range(m * n):
            out.append(matrix[r][c])
            seen[r][c] = True
            nr, nc = r + dirs[d][0], c + dirs[d][1]
            if not (0 <= nr < m and 0 <= nc < n and not seen[nr][nc]):
                d = (d + 1) % 4
                nr, nc = r + dirs[d][0], c + dirs[d][1]
            r, c = nr, nc
        return out
```

## Approach 1: Shrinking boundaries
**Idea.** Walk the four sides of the unvisited rectangle, shrinking one boundary after each side. In the Day 7 matrices coverage lesson.

**Why it works.** Invariant: the unvisited cells are exactly the rectangle `top..bottom × left..right`. Walking a full side visits that side's cells and shrinks the rectangle by one row or column; the guards skip the bottom and left sides when the rectangle has become a single row or column, so no cell is visited twice [Certain].

**Complexity.** Time O(m·n), space O(1) beyond the output [Certain].

```python
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
        out = []
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                out.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):
                out.append(matrix[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    out.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    out.append(matrix[r][left])
                left += 1
        return out
```

## Approach 2: Peel the first row, rotate the rest
**Idea.** Take the first row, then rotate the remaining rows counter-clockwise so the next side becomes the new first row; repeat until empty.

**Why it works.** After removing the top row, the right column read top to bottom is exactly the first row of the counter-clockwise rotation of what remains, and the same holds for every later side [Certain].

**Complexity.** Time O(m·n·min(m, n)), since each rotation copies what remains; space O(m·n) [Certain]. Elegant and fine for 10 × 10, too slow for large grids.

```python
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        out = []
        rows = [list(r) for r in matrix]
        while rows:
            out.extend(rows.pop(0))
            rows = [list(r) for r in zip(*rows)][::-1]
        return out
```

## Interview choice
Approach 1 [Likely]: O(1) extra space and it is what interviewers expect; say the rectangle invariant and point at the two guards. Approach 2 is a nice aside, with its cost stated.

# 304. Range Sum Query 2D - Immutable: solutions

[LeetCode 304](https://leetcode.com/problems/range-sum-query-2d-immutable/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Sum the rectangle on every call.

**Complexity.** Time O(m · n) per query, space O(1) [Certain].

```python
class NumMatrix:
    def __init__(self, matrix: List[List[int]]):
        self.m = matrix

    def sumRegion(self, row1: int, col1: int, row2: int, col2: int) -> int:
        return sum(self.m[r][c] for r in range(row1, row2 + 1) for c in range(col1, col2 + 1))
```

## Approach 1: 2-D prefix sums
**Idea.** Top-left rectangle sums with inclusion and exclusion. Prefix sums are taught on Day 6.

**Why it works.** Each table entry is built from three earlier ones by inclusion and exclusion, and the same identity applied to the query's corners leaves exactly the requested rectangle [Certain].

**Complexity.** Time O(m · n) to build and O(1) per query, space O(m · n) [Certain].

```python
class NumMatrix:
    def __init__(self, matrix: List[List[int]]):
        m, n = len(matrix), len(matrix[0])
        S = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m):
            for j in range(n):
                S[i + 1][j + 1] = matrix[i][j] + S[i][j + 1] + S[i + 1][j] - S[i][j]
        self.S = S

    def sumRegion(self, row1: int, col1: int, row2: int, col2: int) -> int:
        S = self.S
        return S[row2 + 1][col2 + 1] - S[row1][col2 + 1] - S[row2 + 1][col1] + S[row1][col1]
```

## Interview choice
Approach 1 [Likely].

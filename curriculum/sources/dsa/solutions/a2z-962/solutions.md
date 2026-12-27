# Maximum Rectangles: solutions

[Maximal Rectangle (LeetCode 85, Striver A2Z item)](https://leetcode.com/problems/maximal-rectangle/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend down from every top-left cell.

**Complexity.** Time O(R^2 · C) with precomputed right runs, space O(C) [Certain].

```python
class Solution:
    def maximalRectangle(self, matrix: List[List[str]]) -> int:
        R, C = len(matrix), len(matrix[0])
        run = [[0] * (C + 1) for _ in range(R)]       # run[r][c] = consecutive '1's starting at (r, c) going right
        for r in range(R):
            for c in range(C - 1, -1, -1):
                run[r][c] = run[r][c + 1] + 1 if matrix[r][c] == "1" else 0
        best = 0
        for r in range(R):
            for c in range(C):
                w = float("inf")
                for d in range(r, R):
                    w = min(w, run[d][c])
                    if w == 0:
                        break
                    best = max(best, w * (d - r + 1))
        return best
```

## Approach 1: Histogram per row with a monotonic stack
**Idea.** Rows as histograms; Largest Rectangle in Histogram on each. Taught on Day 9.

**Why it works.** Every all-'1' rectangle has a bottom row; for that row its columns have height at least its height, so it is a rectangle under that row's histogram, and the histogram algorithm finds the largest one exactly [Certain].

**Complexity.** Time O(R · C), space O(C) [Certain].

```python
class Solution:
    def maximalRectangle(self, matrix: List[List[str]]) -> int:
        C = len(matrix[0])
        heights = [0] * C
        best = 0
        for row in matrix:
            for c in range(C):
                heights[c] = heights[c] + 1 if row[c] == "1" else 0
            st = []
            for i in range(C + 1):
                h = heights[i] if i < C else 0
                while st and heights[st[-1]] >= h:
                    top = st.pop()
                    left = st[-1] if st else -1
                    best = max(best, heights[top] * (i - left - 1))
                st.append(i)
        return best
```

## Interview choice
Approach 1 [Likely]; build it on top of the histogram solution.

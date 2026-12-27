# Triangle: solutions

[Triangle (LeetCode 120, Striver A2Z item)](https://leetcode.com/problems/triangle/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All paths.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def minimumTotal(self, triangle: List[List[int]]) -> int:
        def f(r, j):
            if r == len(triangle):
                return 0
            return triangle[r][j] + min(f(r + 1, j), f(r + 1, j + 1))
        return f(0, 0)
```

## Approach 1: Bottom-up row DP
**Idea.** Collapse the triangle upward. Taught on Day 31.

**Why it works.** The best path from (r, j) goes to (r + 1, j) or (r + 1, j + 1) and continues optimally from there [Certain].

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def minimumTotal(self, triangle: List[List[int]]) -> int:
        best = list(triangle[-1])
        for r in range(len(triangle) - 2, -1, -1):
            row = triangle[r]
            for j in range(r + 1):
                best[j] = row[j] + min(best[j], best[j + 1])
        return best[0]
```

## Interview choice
Approach 1 [Likely].

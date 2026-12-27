# 10. Regular Expression Matching: solutions

[LeetCode 10](https://leetcode.com/problems/regular-expression-matching/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Backtracking over the two cases of each "x*".

**Complexity.** Time exponential in m + n, space O(m + n) recursion [Certain].

```python
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        def match(i, j):
            if j == len(p):
                return i == len(s)
            first = i < len(s) and p[j] in (s[i], ".")
            if j + 1 < len(p) and p[j + 1] == "*":
                return match(i, j + 2) or (first and match(i + 1, j))
            return first and match(i + 1, j + 1)
        return match(0, 0)
```

## Approach 1: Bottom-up DP over suffix pairs
**Idea.** dp[i][j] for s[i:] and p[j:], filled from the ends. Two-string DP is taught on Day 30.

**Why it works.** "x*" either matches zero characters (skip it: dp[i][j + 2]) or at least one (the first must match x, and the rest of s matches the same "x*…": dp[i + 1][j]). Without a star, the first characters must match and both advance. Every match falls into exactly these cases [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[m][n] = True
        for i in range(m, -1, -1):
            for j in range(n - 1, -1, -1):
                first = i < m and p[j] in (s[i], ".")
                if j + 1 < n and p[j + 1] == "*":
                    dp[i][j] = dp[i][j + 2] or (first and dp[i + 1][j])
                else:
                    dp[i][j] = first and dp[i + 1][j + 1]
        return dp[0][0]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j). Memoised search is taught on Day 33.

**Why it works.** match(i, j) depends only on i and j [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from functools import cache

class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        @cache
        def match(i, j):
            if j == len(p):
                return i == len(s)
            first = i < len(s) and p[j] in (s[i], ".")
            if j + 1 < len(p) and p[j + 1] == "*":
                return match(i, j + 2) or (first and match(i + 1, j))
            return first and match(i + 1, j + 1)
        return match(0, 0)
```

## Interview choice
Approach 2 [Likely]: it follows directly from the recursive definition; convert to Approach 1 if asked.

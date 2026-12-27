# Shortest common supersequence: solutions

[Shortest Common Supersequence (LeetCode 1092, Striver A2Z item)](https://leetcode.com/problems/shortest-common-supersequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any shortest common supersequence is accepted; the checker verifies length and both subsequence relations.

## Brute force
**Idea.** Recursive construction.

**Complexity.** Time exponential, space O(n + m) [Certain].

```python
class Solution:
    def shortestCommonSupersequence(self, str1: str, str2: str) -> str:
        def f(i, j):
            if i == len(str1):
                return str2[j:]
            if j == len(str2):
                return str1[i:]
            if str1[i] == str2[j]:
                return str1[i] + f(i + 1, j + 1)
            a = str1[i] + f(i + 1, j)
            b = str2[j] + f(i, j + 1)
            return a if len(a) <= len(b) else b
        return f(0, 0)
```

## Approach 1: LCS table and backward walk
**Idea.** Merge the two strings around an LCS. Taught on Day 30.

**Why it works.** A supersequence must contain each character of both strings, sharing at most an LCS; the walk shares exactly an LCS, giving length n + m − LCS, which is the minimum [Certain].

**Complexity.** Time O(n · m), space O(n · m) [Certain].

```python
class Solution:
    def shortestCommonSupersequence(self, str1: str, str2: str) -> str:
        n, m = len(str1), len(str2)
        dp = [[0] * (m + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            a, row, up = str1[i - 1], dp[i], dp[i - 1]
            for j in range(1, m + 1):
                row[j] = up[j - 1] + 1 if a == str2[j - 1] else max(up[j], row[j - 1])
        out = []
        i, j = n, m
        while i and j:
            if str1[i - 1] == str2[j - 1]:
                out.append(str1[i - 1])
                i -= 1
                j -= 1
            elif dp[i - 1][j] >= dp[i][j - 1]:
                out.append(str1[i - 1])
                i -= 1
            else:
                out.append(str2[j - 1])
                j -= 1
        out.extend(reversed(str1[:i]))
        out.extend(reversed(str2[:j]))
        return "".join(reversed(out))
```

## Interview choice
Approach 1 [Likely].

# Minimum insertions to make string palindrome: solutions

[Minimum Insertion Steps to Make a String Palindrome (LeetCode 1312, Striver A2Z item)](https://leetcode.com/problems/minimum-insertion-steps-to-make-a-string-palindrome/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain interval recursion.

**Complexity.** Time O(2^n), space O(n) [Certain].

```python
class Solution:
    def minInsertions(self, s: str) -> int:
        def f(i, j):
            if i >= j:
                return 0
            if s[i] == s[j]:
                return f(i + 1, j - 1)
            return 1 + min(f(i + 1, j), f(i, j - 1))
        return f(0, len(s) - 1)
```

## Approach 1: Interval DP with one row
**Idea.** Fill intervals bottom-up. Taught on Day 30.

**Why it works.** Some end character must be matched by an inserted copy unless both ends already match; the inner interval is then solved optimally [Certain].

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def minInsertions(self, s: str) -> int:
        n = len(s)
        dp = [0] * n
        for i in range(n - 2, -1, -1):
            prev_diag = 0
            for j in range(i + 1, n):
                keep = dp[j]
                if s[i] == s[j]:
                    dp[j] = prev_diag
                else:
                    dp[j] = 1 + min(dp[j], dp[j - 1])
                prev_diag = keep
        return dp[n - 1] if n else 0
```

## Approach 2: n minus the longest palindromic subsequence
**Idea.** LCS of s and its reverse. Taught on Day 30.

**Why it works.** Characters outside a longest palindromic subsequence each need one mirrored insertion, and no fewer suffice; the LPS equals LCS(s, reverse(s)) [Certain].

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def minInsertions(self, s: str) -> int:
        t = s[::-1]
        n = len(s)
        prev = [0] * (n + 1)
        for a in s:
            cur = [0] * (n + 1)
            for j in range(1, n + 1):
                cur[j] = prev[j - 1] + 1 if a == t[j - 1] else max(prev[j], cur[j - 1])
            prev = cur
        return n - prev[n]
```

## Interview choice
Approach 2 is easiest to explain; Approach 1 is the direct recurrence [Likely].

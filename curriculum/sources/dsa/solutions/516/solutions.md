# 516. Longest Palindromic Subsequence: solutions

[LeetCode 516](https://leetcode.com/problems/longest-palindromic-subsequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion on the window ends.

**Complexity.** Time O(2^n), space O(n) recursion [Certain].

```python
class Solution:
    def longestPalindromeSubseq(self, s: str) -> int:
        def lps(i, j):
            if i > j:
                return 0
            if i == j:
                return 1
            if s[i] == s[j]:
                return 2 + lps(i + 1, j - 1)
            return max(lps(i + 1, j), lps(i, j - 1))
        return lps(0, len(s) - 1)
```

## Approach 1: Interval DP with two rolling rows
**Idea.** Fill windows from the right end of the string; keep rows i and i + 1. Interval DP is taught on Day 43.

**Why it works.** If s[i] == s[j], some longest palindromic subsequence of s[i..j] uses both ends (exchange argument), giving dp[i+1][j−1] + 2; otherwise one end is unused, giving the max of dropping either [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestPalindromeSubseq(self, s: str) -> int:
        n = len(s)
        nxt = [0] * n
        for i in range(n - 1, -1, -1):
            cur = [0] * n
            cur[i] = 1
            si = s[i]
            for j in range(i + 1, n):
                if si == s[j]:
                    cur[j] = nxt[j - 1] + 2
                else:
                    cur[j] = nxt[j] if nxt[j] > cur[j - 1] else cur[j - 1]
            nxt = cur
        return nxt[n - 1]
```

## Approach 2: LCS of s and its reverse
**Idea.** The longest palindromic subsequence equals the longest common subsequence of s and reversed s. LCS is taught on Day 30.

**Why it works.** A palindromic subsequence of s is also a subsequence of reverse(s), so LPS ≤ LCS. Conversely, the length of an LCS of s and reverse(s) is achieved by some palindromic common subsequence (a standard exchange argument) [Likely]; the checker confirms the equality against the brute force [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestPalindromeSubseq(self, s: str) -> int:
        t = s[::-1]
        n = len(s)
        prev = [0] * (n + 1)
        for a in s:
            cur = [0] * (n + 1)
            for j in range(1, n + 1):
                if a == t[j - 1]:
                    cur[j] = prev[j - 1] + 1
                else:
                    cur[j] = cur[j - 1] if cur[j - 1] > prev[j] else prev[j]
            prev = cur
        return prev[n]
```

## Interview choice
Approach 1 [Likely]; mention the LCS reduction as a cross-check.

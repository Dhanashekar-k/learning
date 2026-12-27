# 1143. Longest Common Subsequence: solutions

[LeetCode 1143](https://leetcode.com/problems/longest-common-subsequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion on the two suffixes.

**Complexity.** Time O(2^(m+n)) worst case, space O(m + n) [Certain].

```python
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        def lcs(i, j):
            if i == len(text1) or j == len(text2):
                return 0
            if text1[i] == text2[j]:
                return 1 + lcs(i + 1, j + 1)
            return max(lcs(i + 1, j), lcs(i, j + 1))
        return lcs(0, 0)
```

## Approach 1: Table over prefixes, rolling one row
**Idea.** dp over prefix pairs, keeping only the previous row. Taught on Day 30.

**Why it works.** If the last characters match, some LCS uses both of them (exchange argument: any LCS can be changed to end with this match), giving dp[i−1][j−1] + 1. If not, at least one of them is unused, giving the max of dropping either [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        n = len(text2)
        prev = [0] * (n + 1)
        for a in text1:
            cur = [0] * (n + 1)
            for j in range(1, n + 1):
                if a == text2[j - 1]:
                    cur[j] = prev[j - 1] + 1
                else:
                    cur[j] = cur[j - 1] if cur[j - 1] > prev[j] else prev[j]
            prev = cur
        return prev[n]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j).

**Why it works.** lcs(i, j) depends only on i and j; there are (m + 1)(n + 1) states, each O(1) work [Certain]. Recursion depth reaches m + n, which needs a raised recursion limit for 1000 + 1000 [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
import sys
from functools import cache

class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        sys.setrecursionlimit(10000)

        @cache
        def lcs(i, j):
            if i == len(text1) or j == len(text2):
                return 0
            if text1[i] == text2[j]:
                return 1 + lcs(i + 1, j + 1)
            return max(lcs(i + 1, j), lcs(i, j + 1))

        return lcs(0, 0)
```

## Interview choice
Approach 1 [Likely]; draw the 2-D table first, then compress it.

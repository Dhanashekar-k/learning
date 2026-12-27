# 97. Interleaving String: solutions

[LeetCode 97](https://leetcode.com/problems/interleaving-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** The next character of s3 comes from s1 or s2; try both when both match.

**Complexity.** Time O(2^(m+n)) worst case, space O(m + n) recursion [Certain].

```python
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        if len(s1) + len(s2) != len(s3):
            return False

        def go(i, j):
            if i == len(s1) and j == len(s2):
                return True
            k = i + j
            if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):
                return True
            return j < len(s2) and s2[j] == s3[k] and go(i, j + 1)

        return go(0, 0)
```

## Approach 1: DP over prefix pairs, one row
**Idea.** dp[j] for the current i, updated from above (take from s1) and from the left (take from s2). Taught on Day 30.

**Why it works.** The last character of s3[:i + j] in any interleaving comes from s1 (then the rest interleaves s1[:i−1], s2[:j]) or from s2 (then s1[:i], s2[:j−1]); these are the two terms [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False
        dp = [False] * (n + 1)
        dp[0] = True
        for j in range(1, n + 1):
            dp[j] = dp[j - 1] and s2[j - 1] == s3[j - 1]
        for i in range(1, m + 1):
            dp[0] = dp[0] and s1[i - 1] == s3[i - 1]
            for j in range(1, n + 1):
                c = s3[i + j - 1]
                dp[j] = (dp[j] and s1[i - 1] == c) or (dp[j - 1] and s2[j - 1] == c)
        return dp[n]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j). Memoised search is taught on Day 33.

**Why it works.** Completion depends only on (i, j); at most (m + 1)(n + 1) states [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from functools import cache

class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        if len(s1) + len(s2) != len(s3):
            return False

        @cache
        def go(i, j):
            if i == len(s1) and j == len(s2):
                return True
            k = i + j
            if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):
                return True
            return j < len(s2) and s2[j] == s3[k] and go(i, j + 1)

        return go(0, 0)
```

## Interview choice
Approach 2 is quickest to get right; Approach 1 for the O(n) space follow-up [Likely].

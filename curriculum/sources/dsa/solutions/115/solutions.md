# 115. Distinct Subsequences: solutions

[LeetCode 115](https://leetcode.com/problems/distinct-subsequences/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Skip or use each character of s.

**Complexity.** Time O(2^m), space O(m) recursion [Certain].

```python
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        def count(i, j):
            if j == len(t):
                return 1
            if i == len(s):
                return 0
            total = count(i + 1, j)
            if s[i] == t[j]:
                total += count(i + 1, j + 1)
            return total
        return count(0, 0)
```

## Approach 1: One row, j downward
**Idea.** Ways to form each prefix of t from the processed part of s. Taught on Day 30.

**Why it works.** Each selection of positions spelling t[:j] either does not use the current character c of s (already counted) or uses it as t[j − 1] after a selection spelling t[:j − 1] from earlier characters. Going downward reads ways[j − 1] before it includes c [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        n = len(t)
        ways = [1] + [0] * n
        for c in s:
            for j in range(n, 0, -1):
                if t[j - 1] == c:
                    ways[j] += ways[j - 1]
        return ways[n]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j).

**Why it works.** count(i, j) depends only on (i, j) [Certain]. Depth reaches m = 1000, so the limit is raised.

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
import sys
from functools import cache

class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        sys.setrecursionlimit(10000)

        @cache
        def count(i, j):
            if j == len(t):
                return 1
            if len(s) - i < len(t) - j:
                return 0
            total = count(i + 1, j)
            if s[i] == t[j]:
                total += count(i + 1, j + 1)
            return total

        return count(0, 0)
```

## Interview choice
Approach 1 [Likely]; explain the downward loop as in 0/1 knapsack.

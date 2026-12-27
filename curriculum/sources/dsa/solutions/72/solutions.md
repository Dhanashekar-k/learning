# 72. Edit Distance: solutions

[LeetCode 72](https://leetcode.com/problems/edit-distance/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion over the first characters of the suffixes.

**Complexity.** Time O(3^(m+n)), space O(m + n) recursion [Certain].

```python
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        def ed(i, j):
            if i == len(word1):
                return len(word2) - j
            if j == len(word2):
                return len(word1) - i
            if word1[i] == word2[j]:
                return ed(i + 1, j + 1)
            return 1 + min(ed(i + 1, j), ed(i, j + 1), ed(i + 1, j + 1))
        return ed(0, 0)
```

## Approach 1: Prefix DP with one row
**Idea.** Edit distance of prefix pairs, keeping one row. Taught on Day 30.

**Why it works.** An optimal script for word1[:i] → word2[:j] ends by deleting word1's last character, inserting word2's last character, or aligning the two last characters (free if equal, one replacement if not). If they are equal, aligning them is never worse (exchange argument), so dp[i−1][j−1] is used directly [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        n = len(word2)
        prev = list(range(n + 1))
        for i, a in enumerate(word1, 1):
            cur = [i] + [0] * n
            for j in range(1, n + 1):
                if a == word2[j - 1]:
                    cur[j] = prev[j - 1]
                else:
                    cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
            prev = cur
        return prev[n]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j).

**Why it works.** ed(i, j) depends only on (i, j) [Certain]. Depth reaches m + n = 1000, so the limit is raised.

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
import sys
from functools import cache

class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        sys.setrecursionlimit(10000)

        @cache
        def ed(i, j):
            if i == len(word1):
                return len(word2) - j
            if j == len(word2):
                return len(word1) - i
            if word1[i] == word2[j]:
                return ed(i + 1, j + 1)
            return 1 + min(ed(i + 1, j), ed(i, j + 1), ed(i + 1, j + 1))

        return ed(0, 0)
```

## Interview choice
Approach 1 [Likely]; draw a small table first and name the three moves.

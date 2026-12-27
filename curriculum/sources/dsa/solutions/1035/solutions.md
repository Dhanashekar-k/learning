# 1035. Uncrossed Lines: solutions

[LeetCode 1035](https://leetcode.com/problems/uncrossed-lines/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion on the two suffixes.

**Complexity.** Time O(2^(m+n)), space O(m + n) recursion [Certain].

```python
class Solution:
    def maxUncrossedLines(self, nums1: List[int], nums2: List[int]) -> int:
        def lines(i, j):
            if i == len(nums1) or j == len(nums2):
                return 0
            if nums1[i] == nums2[j]:
                return 1 + lines(i + 1, j + 1)
            return max(lines(i + 1, j), lines(i, j + 1))
        return lines(0, 0)
```

## Approach 1: LCS table with one row
**Idea.** Non-crossing lines are a common subsequence. LCS is taught on Day 30.

**Why it works.** Lines (i1, j1), (i2, j2) do not cross exactly when i1 < i2 implies j1 < j2, so a set of lines is a pair of equal subsequences, and the maximum number of lines is the LCS length [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def maxUncrossedLines(self, nums1: List[int], nums2: List[int]) -> int:
        n = len(nums2)
        prev = [0] * (n + 1)
        for a in nums1:
            cur = [0] * (n + 1)
            for j in range(1, n + 1):
                if a == nums2[j - 1]:
                    cur[j] = prev[j - 1] + 1
                else:
                    cur[j] = cur[j - 1] if cur[j - 1] > prev[j] else prev[j]
            prev = cur
        return prev[n]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j).

**Why it works.** lines(i, j) depends only on (i, j) [Certain]. Depth reaches m + n = 1000, so the limit is raised.

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
import sys
from functools import cache

class Solution:
    def maxUncrossedLines(self, nums1: List[int], nums2: List[int]) -> int:
        sys.setrecursionlimit(10000)

        @cache
        def lines(i, j):
            if i == len(nums1) or j == len(nums2):
                return 0
            if nums1[i] == nums2[j]:
                return 1 + lines(i + 1, j + 1)
            return max(lines(i + 1, j), lines(i, j + 1))

        return lines(0, 0)
```

## Interview choice
Approach 1 [Likely]; name the LCS reduction in your first sentence.

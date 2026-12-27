# 312. Burst Balloons: solutions

[LeetCode 312](https://leetcode.com/problems/burst-balloons/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every burst order.

**Complexity.** Time O(n! · n), space O(n) recursion [Certain].

```python
class Solution:
    def maxCoins(self, nums: List[int]) -> int:
        def go(arr):
            if not arr:
                return 0
            best = 0
            for i in range(len(arr)):
                left = arr[i - 1] if i else 1
                right = arr[i + 1] if i + 1 < len(arr) else 1
                best = max(best, left * arr[i] * right + go(arr[:i] + arr[i + 1:]))
            return best
        return go(list(nums))
```

## Approach 1: Interval DP on the last balloon
**Idea.** dp over open intervals of the padded array, choosing the last balloon inside. Interval DP is taught on Day 43.

**Why it works.** In the open interval (i, j), the last balloon k to burst has neighbours a[i] and a[j] at that moment, because everything between them is gone; the balloons in (i, k) and (k, j) never see each other's neighbours change, so they are independent subproblems [Certain].

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
class Solution:
    def maxCoins(self, nums: List[int]) -> int:
        a = [1] + nums + [1]
        m = len(a)
        dp = [[0] * m for _ in range(m)]
        for gap in range(2, m):
            for i in range(m - gap):
                j = i + gap
                ai_aj = a[i] * a[j]
                row_i = dp[i]
                best = 0
                for k in range(i + 1, j):
                    v = row_i[k] + ai_aj * a[k] + dp[k][j]
                    if v > best:
                        best = v
                row_i[j] = best
        return dp[0][m - 1]
```

## Approach 2: Memoised recursion on (i, j)
**Idea.** The same recurrence top-down with a cache.

**Why it works.** best(i, j) depends only on the interval [Certain]. Depth is at most n + 1.

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
from functools import cache

class Solution:
    def maxCoins(self, nums: List[int]) -> int:
        a = [1] + nums + [1]

        @cache
        def best(i, j):
            if j - i < 2:
                return 0
            return max(best(i, k) + a[i] * a[k] * a[j] + best(k, j) for k in range(i + 1, j))

        return best(0, len(a) - 1)
```

## Interview choice
Approach 1 [Likely]; lead with the "last balloon" reversal, which is the whole insight.

# 1043. Partition Array for Maximum Sum: solutions

[LeetCode 1043](https://leetcode.com/problems/partition-array-for-maximum-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every first-block length, recursively.

**Complexity.** Time O(k^n) worst case, space O(n) [Certain].

```python
class Solution:
    def maxSumAfterPartitioning(self, arr: List[int], k: int) -> int:
        def go(i):
            if i == len(arr):
                return 0
            best, hi = 0, 0
            for j in range(i, min(i + k, len(arr))):
                hi = max(hi, arr[j])
                best = max(best, hi * (j - i + 1) + go(j + 1))
            return best
        return go(0)
```

## Approach 1: Bottom-up DP over the last block
**Idea.** Decide the length of the final block of each prefix. 1-D DP is taught on Day 29.

**Why it works.** Any partition of arr[:i] ends with a block of some length L ≤ k, contributing L times its maximum, and the rest is an optimal partition of arr[:i − L] by the usual exchange argument; taking the best L covers all partitions [Certain].

**Complexity.** Time O(n · k), space O(n) [Certain].

```python
class Solution:
    def maxSumAfterPartitioning(self, arr: List[int], k: int) -> int:
        n = len(arr)
        dp = [0] * (n + 1)
        for i in range(1, n + 1):
            hi = 0
            for L in range(1, min(k, i) + 1):
                hi = max(hi, arr[i - L])
                dp[i] = max(dp[i], dp[i - L] + hi * L)
        return dp[n]
```

## Approach 2: Rolling buffer of k + 1 values
**Idea.** dp[i] only reads dp[i − 1..i − k], so keep them in a ring of size k + 1.

**Why it works.** Same recurrence; index i mod (k + 1) holds dp[i] when it is needed [Certain].

**Complexity.** Time O(n · k), space O(k) [Certain].

```python
class Solution:
    def maxSumAfterPartitioning(self, arr: List[int], k: int) -> int:
        n, K = len(arr), k + 1
        dp = [0] * K
        for i in range(1, n + 1):
            hi = best = 0
            for L in range(1, min(k, i) + 1):
                hi = max(hi, arr[i - L])
                best = max(best, dp[(i - L) % K] + hi * L)
            dp[i % K] = best
        return dp[n % K]
```

## Interview choice
Approach 1 [Likely].

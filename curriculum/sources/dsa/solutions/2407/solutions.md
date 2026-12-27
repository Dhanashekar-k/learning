# 2407. Longest Increasing Subsequence II: solutions

[LeetCode 2407](https://leetcode.com/problems/longest-increasing-subsequence-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** LIS DP with the difference rule.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def lengthOfLIS(self, nums: List[int], k: int) -> int:
        dp = [1] * len(nums)
        for i in range(len(nums)):
            for j in range(i):
                if 0 < nums[i] - nums[j] <= k and dp[j] + 1 > dp[i]:
                    dp[i] = dp[j] + 1
        return max(dp)
```

## Approach 1: Iterative max segment tree over values
**Idea.** Best length per ending value; query the window [x − k, x − 1]. Segment trees are taught on Day 41.

**Why it works.** The predecessor of x in a valid subsequence is an earlier element with value in [x − k, x − 1]; the tree holds, for each value, the best length among earlier elements ending with it, so the range max is the best predecessor [Certain].

**Complexity.** Time O(n log V), space O(V) [Certain].

```python
class Solution:
    def lengthOfLIS(self, nums: List[int], k: int) -> int:
        size = max(nums) + 1
        t = [0] * (2 * size)
        ans = 0
        for x in nums:
            lo, hi = max(1, x - k) + size, x + size      # query [x - k, x - 1] as half-open [lo, hi)
            best = 0
            while lo < hi:
                if lo & 1:
                    if t[lo] > best:
                        best = t[lo]
                    lo += 1
                if hi & 1:
                    hi -= 1
                    if t[hi] > best:
                        best = t[hi]
                lo //= 2
                hi //= 2
            cur = best + 1
            if cur > ans:
                ans = cur
            i = x + size
            if t[i] < cur:
                t[i] = cur
                i //= 2
                while i and t[i] < cur:
                    t[i] = cur
                    i //= 2
        return ans
```

## Interview choice
Approach 1 [Likely]; say "DP indexed by value, range max over the allowed window" before writing the tree.

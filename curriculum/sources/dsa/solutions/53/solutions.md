# 53. Maximum Subarray: solutions

[LeetCode 53](https://leetcode.com/problems/maximum-subarray/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended to every end.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):
            s = 0
            for j in range(i, len(nums)):
                s += nums[j]
                best = max(best, s)
        return best
```

## Approach 1: Kadane's algorithm
**Idea.** Best sum ending here = max(x, previous best ending + x). Taught on Day 30.

**Why it works.** A subarray ending at i is either [i] alone or a subarray ending at i − 1 extended by nums[i]; the best of the latter uses the best ending at i − 1. Every subarray ends somewhere, so the maximum over all ends is the answer [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        cur = best = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
```

## Approach 2: Prefix sums minus the smallest earlier prefix
**Idea.** Sum of nums[i..j] = P[j + 1] − P[i]; for each end, subtract the smallest prefix seen before it. Prefix sums are taught on Day 6.

**Why it works.** For a fixed end, the best start is the one with the smallest earlier prefix sum; keeping a running minimum gives it in O(1) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        prefix, low, best = 0, 0, nums[0]
        for x in nums:
            prefix += x
            best = max(best, prefix - low)
            low = min(low, prefix)
        return best
```

## Approach 3: Divide and conquer
**Idea.** The best subarray lies in the left half, the right half, or crosses the middle; the crossing one is the best suffix of the left plus the best prefix of the right. Recursion is taught on Day 15.

**Why it works.** The three cases cover every subarray; the crossing case decomposes because the two sides are independent [Certain].

**Complexity.** Time O(n log n), space O(log n) recursion [Certain].

```python
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        def solve(lo, hi):
            if lo == hi:
                return nums[lo]
            mid = (lo + hi) // 2
            s, left = 0, float("-inf")
            for i in range(mid, lo - 1, -1):
                s += nums[i]
                left = max(left, s)
            s, right = 0, float("-inf")
            for i in range(mid + 1, hi + 1):
                s += nums[i]
                right = max(right, s)
            return max(solve(lo, mid), solve(mid + 1, hi), left + right)
        return solve(0, len(nums) - 1)
```

## Interview choice
Approach 1 [Likely]; Approach 3 is the usual follow-up ("can you do it with divide and conquer?").

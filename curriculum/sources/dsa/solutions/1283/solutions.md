# 1283. Find the Smallest Divisor Given a Threshold: solutions

[LeetCode 1283](https://leetcode.com/problems/find-the-smallest-divisor-given-a-threshold/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Increase d until the sum fits.

**Complexity.** Time O(max · n), space O(1) [Certain].

```python
class Solution:
    def smallestDivisor(self, nums: List[int], threshold: int) -> int:
        d = 1
        while sum((x + d - 1) // d for x in nums) > threshold:
            d += 1
        return d
```

## Approach 1: Binary search on the divisor
**Idea.** Feasibility is monotone in d. Taught on Day 11.

**Why it works.** Each ceil(x / d) is non-increasing in d, so the sum is too; the smallest feasible d is the boundary [Certain].

**Complexity.** Time O(n log max), space O(1) [Certain].

```python
class Solution:
    def smallestDivisor(self, nums: List[int], threshold: int) -> int:
        lo, hi = 1, max(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((x + mid - 1) // mid for x in nums) <= threshold:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely].

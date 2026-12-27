# 162. Find Peak Element: solutions

[LeetCode 162](https://leetcode.com/problems/find-peak-element/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any peak index is accepted; the checker validates the peak condition.

## Brute force
**Idea.** First descent.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        for i in range(len(nums) - 1):
            if nums[i] > nums[i + 1]:
                return i
        return len(nums) - 1
```

## Approach 1: Binary search on the slope
**Idea.** Move toward the rising side. Taught on Day 10.

**Why it works.** If nums[mid] < nums[mid + 1], walking right from mid + 1 must eventually stop rising (the right boundary is −∞), and the first stop is a peak; so [mid + 1, hi] contains a peak. Otherwise [lo, mid] does by the mirror argument [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def findPeakElement(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < nums[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        return lo
```

## Interview choice
Approach 1 [Likely].

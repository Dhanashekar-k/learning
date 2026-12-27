# 153. Find Minimum in Rotated Sorted Array: solutions

[LeetCode 153](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Linear minimum.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findMin(self, nums: List[int]) -> int:
        return min(nums)
```

## Approach 1: Binary search against the right end
**Idea.** If the middle is greater than the right end, the drop is to its right; otherwise the minimum is at the middle or to its left. Taught on Day 10.

**Why it works.** Invariant: the minimum's index is in `[lo, hi]`. Values distinct and rotated sorted means `nums[mid] > nums[hi]` only when mid is in the left run, so the minimum is after mid; otherwise mid is in the right run (whose first element is the minimum), so the minimum is at mid or before. The range shrinks to one index [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def findMin(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]
```

## Approach 2: Boundary against the last element
**Idea.** The same idea as a pure boundary search: find the first index i with `nums[i] <= nums[-1]` (false on the left run, true on the right run).

**Why it works.** The predicate is monotone (false...false, true...true), the last index always satisfies it, and its first true index is the start of the right run, which holds the minimum [Certain].

**Complexity.** Time O(log n), space O(1) [Certain]. This form generalises to any "first index where a monotone condition holds".

```python
class Solution:
    def findMin(self, nums: List[int]) -> int:
        last = nums[-1]
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] <= last:
                hi = mid
            else:
                lo = mid + 1
        return nums[lo]
```

## Interview choice
Approach 1 [Likely]. Explain why the comparison is with `nums[hi]` rather than `nums[lo]`: an unrotated range makes `nums[mid] > nums[lo]` true on both sides, so it cannot decide.

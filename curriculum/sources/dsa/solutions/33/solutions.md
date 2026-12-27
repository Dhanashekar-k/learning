# 33. Search in Rotated Sorted Array: solutions

[LeetCode 33](https://leetcode.com/problems/search-in-rotated-sorted-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Linear scan.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        for i, x in enumerate(nums):
            if x == target:
                return i
        return -1
```

## Approach 1: One pass, keep the half whose sorted range can hold the target
**Idea.** One half around `mid` is sorted; check whether the target lies in it. Taught on Day 10.

**Why it works.** With distinct values, `nums[lo] <= nums[mid]` means `nums[lo..mid]` contains no drop, so it is sorted; otherwise the drop is in the left part and `nums[mid..hi]` is sorted. A sorted range contains the target only if the target is between its end values, so each step keeps the only half that can hold it [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
```

## Approach 2: Find the rotation point, then search one run
**Idea.** Find the minimum's index p (LeetCode 153), then binary-search whichever run, `[0, p)` or `[p, n)`, can contain the target.

**Why it works.** Both runs are sorted; the target belongs to the right run exactly when it is at most `nums[-1]` [Certain].

**Complexity.** Time O(log n), space O(1) [Certain]. Two simple searches instead of one with four cases; easier to get right under pressure.

```python
from bisect import bisect_left

class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        p = lo
        if target <= nums[-1]:
            a, b = p, len(nums)
        else:
            a, b = 0, p
        i = bisect_left(nums, target, a, b)
        return i if i < b and nums[i] == target else -1
```

## Interview choice
Either [Likely]. Approach 2 reuses a solved problem and is less error-prone; Approach 1 is the one-pass version interviewers often ask for next. State "one half is always sorted" before writing Approach 1.

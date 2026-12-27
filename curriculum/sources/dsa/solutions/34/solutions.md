# 34. Find First and Last Position of Element in Sorted Array: solutions

[LeetCode 34](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan for the first and last occurrence.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        idx = [i for i, x in enumerate(nums) if x == target]
        return [idx[0], idx[-1]] if idx else [-1, -1]
```

## Approach 1: Two lower bounds
**Idea.** `first = lower(target)`, `last = lower(target + 1) − 1`, using one boundary search. Taught on Day 10.

**Why it works.** `lower(x)` is the first index with value ≥ x. All copies of the target lie in `[lower(target), lower(target + 1))` because values are integers and sorted, and the range is non-empty exactly when `nums[lower(target)] == target` [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        def lower(x):
            lo, hi = 0, len(nums)
            while lo < hi:
                mid = (lo + hi) // 2
                if nums[mid] < x:
                    lo = mid + 1
                else:
                    hi = mid
            return lo

        i = lower(target)
        if i == len(nums) or nums[i] != target:
            return [-1, -1]
        return [i, lower(target + 1) - 1]
```

## Approach 2: Lower and upper bound with a flag
**Idea.** One search function with a flag: the first index with value ≥ target (`bisect_left`) and the first with value > target (`bisect_right`). Works for non-integer values too, where `target + 1` would be wrong.

**Why it works.** `bisect_right(target) − 1` is the last index with value ≤ target; between the two boundaries lie exactly the copies [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
from bisect import bisect_left, bisect_right

class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        i = bisect_left(nums, target)
        if i == len(nums) or nums[i] != target:
            return [-1, -1]
        return [i, bisect_right(nums, target) - 1]
```

## Interview choice
Approach 1 written by hand [Likely], then mention that the `target + 1` trick relies on integer values and that `bisect_right` (Approach 2) is the general form.

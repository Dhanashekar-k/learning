# 35. Search Insert Position: solutions

[LeetCode 35](https://leetcode.com/problems/search-insert-position/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** First index whose value is at least the target, else n.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        for i, x in enumerate(nums):
            if x >= target:
                return i
        return len(nums)
```

## Approach 1: Lower bound with a half-open range
**Idea.** Binary search for the boundary between values < target and values ≥ target. Taught on Day 10.

**Why it works.** Invariant: `nums[i] < target` for all `i < lo`, and `nums[i] ≥ target` for all `i ≥ hi` (vacuous at the start, with `hi = n`). Each step keeps it and shrinks `hi − lo`; at the end `lo` is the boundary, which is the answer whether or not the target is present [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo
```

## Approach 2: The standard library
**Idea.** `bisect_left` computes exactly this boundary.

**Why it works.** `bisect_left(a, x)` returns the first index i with `a[i] >= x` in a sorted list [Certain].

**Complexity.** Time O(log n), space O(1) [Certain]. Fine in an interview once you have shown you can write Approach 1.

```python
from bisect import bisect_left

class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        return bisect_left(nums, target)
```

## Interview choice
Approach 1 [Likely], stating the invariant; then mention that it is `bisect_left`.

# Search in rotated sorted array-II: solutions

[Search in Rotated Sorted Array II (LeetCode 81, Striver A2Z item)](https://leetcode.com/problems/search-in-rotated-sorted-array-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Linear scan.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def search(self, nums: List[int], target: int) -> bool:
        return target in nums
```

## Approach 1: Binary search with duplicate trimming
**Idea.** Pick the sorted half; trim equal ends. Taught on Day 10.

**Why it works.** If nums[lo] ≤ nums[mid] and not all three are equal, nums[lo..mid] is sorted, so target is there exactly when nums[lo] ≤ target < nums[mid]; otherwise nums[mid..hi] is sorted and the mirror test applies. When all three are equal and none is the target, dropping lo and hi loses nothing [Certain].

**Complexity.** Time O(log n) typical, O(n) worst case; space O(1) [Certain].

```python
class Solution:
    def search(self, nums: List[int], target: int) -> bool:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return True
            if nums[lo] == nums[mid] == nums[hi]:
                lo += 1
                hi -= 1
            elif nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return False
```

## Interview choice
Approach 1 [Likely]; state the O(n) worst case.

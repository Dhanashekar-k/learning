# Find out how many times the array is rotated: solutions

[Find out how many times the array is rotated (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-out-how-many-times-the-array-is-rotated?category=logic-building&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Index of the minimum.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findKRotation(self, nums: List[int]) -> int:
        return nums.index(min(nums))
```

## Approach 1: Binary search for the minimum
**Idea.** Compare mid with the right end. Taught on Day 10.

**Why it works.** If nums[mid] > nums[hi], the sorted order breaks between mid and hi, so the minimum is in (mid, hi]; otherwise nums[mid..hi] is increasing and the minimum is in [lo, mid] [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def findKRotation(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return lo
```

## Interview choice
Approach 1 [Likely].

# 704. Binary Search: solutions

[LeetCode 704](https://leetcode.com/problems/binary-search/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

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

## Approach 1: Closed range [lo, hi]
**Idea.** Halve a range that must contain the target if it is present. Taught on Day 10.

**Why it works.** Invariant: if `target` is in `nums`, its index is in `[lo, hi]`. Since `nums` is sorted, `nums[mid] < target` puts every index ≤ mid out, and `nums[mid] > target` puts every index ≥ mid out. The range shrinks each step, and an empty range means absent [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
```

## Approach 2: Lower bound on a half-open range
**Idea.** Find the first index whose value is ≥ target (the boundary), then check whether it holds the target. This is the boundary form that Days 10 and 11 build on; `bisect_left` is the library version.

**Why it works.** Invariant: every index before `lo` has a value < target, and every index from `hi` on has a value ≥ target. When `lo == hi` that is the boundary; the target is present exactly when the boundary holds it [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo if lo < len(nums) and nums[lo] == target else -1
```

## Interview choice
Approach 2 [Likely] if you want one template for every boundary question (first ≥, first >, last <); Approach 1 is fine for exact search. Either way, say the invariant before writing the updates.

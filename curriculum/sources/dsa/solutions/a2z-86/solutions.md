# Floor and Ceil in Sorted Array: solutions

[Floor and Ceil in Sorted Array (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/floor-and-ceil-in-sorted-array?category=logic-building&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** One scan.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def getFloorAndCeil(self, nums: List[int], x: int) -> List[int]:
        fl = max((v for v in nums if v <= x), default=-1)
        ce = min((v for v in nums if v >= x), default=-1)
        return [fl, ce]
```

## Approach 1: Two boundary searches
**Idea.** Lower bound for the ceil, upper bound minus one for the floor. Taught on Day 10.

**Why it works.** In a sorted array, the first element ≥ x is the smallest such element, and the element before the first element > x is the largest element ≤ x [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def getFloorAndCeil(self, nums: List[int], x: int) -> List[int]:
        def first(pred):
            lo, hi = 0, len(nums)
            while lo < hi:
                mid = (lo + hi) // 2
                if pred(nums[mid]):
                    hi = mid
                else:
                    lo = mid + 1
            return lo

        c = first(lambda v: v >= x)
        f = first(lambda v: v > x) - 1
        return [nums[f] if f >= 0 else -1, nums[c] if c < len(nums) else -1]
```

## Interview choice
Approach 1 [Likely].

# 2563. Count the Number of Fair Pairs: solutions

[LeetCode 2563](https://leetcode.com/problems/count-the-number-of-fair-pairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def countFairPairs(self, nums: List[int], lower: int, upper: int) -> int:
        n = len(nums)
        return sum(1 for i in range(n) for j in range(i + 1, n) if lower <= nums[i] + nums[j] <= upper)
```

## Approach 1: Sort and two "at most" sweeps
**Idea.** Pairs with sum in [lower, upper] = pairs with sum ≤ upper minus pairs with sum ≤ lower − 1. Two pointers are taught on Day 4.

**Why it works.** In sorted order, if a[l] + a[r] ≤ bound then a[l] + a[m] ≤ bound for every m in (l, r], giving r − l pairs with l as the smaller index; otherwise a[r] pairs with nothing at or after l and can be dropped. Each step removes one index, so the sweep is linear [Certain].

**Complexity.** Time O(n log n), space O(n) for the sort [Certain].

```python
class Solution:
    def countFairPairs(self, nums: List[int], lower: int, upper: int) -> int:
        a = sorted(nums)

        def at_most(bound):
            l, r, cnt = 0, len(a) - 1, 0
            while l < r:
                if a[l] + a[r] <= bound:
                    cnt += r - l
                    l += 1
                else:
                    r -= 1
            return cnt

        return at_most(upper) - at_most(lower - 1)
```

## Approach 2: Sort and binary search for each element
**Idea.** For each i, count j > i with lower − a[i] ≤ a[j] ≤ upper − a[i] by two bisects on the suffix. Binary search is taught on Day 10.

**Why it works.** The suffix a[i + 1:] is sorted, so the valid partners form a contiguous range whose ends bisect finds [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left, bisect_right

class Solution:
    def countFairPairs(self, nums: List[int], lower: int, upper: int) -> int:
        a = sorted(nums)
        n = len(a)
        return sum(bisect_right(a, upper - a[i], i + 1, n) - bisect_left(a, lower - a[i], i + 1, n) for i in range(n))
```

## Interview choice
Approach 2 is quickest to write; Approach 1 shows the "range = difference of at-most counts" trick [Likely].

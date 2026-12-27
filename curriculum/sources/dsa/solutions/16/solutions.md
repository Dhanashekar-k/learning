# 16. 3Sum Closest: solutions

[LeetCode 16](https://leetcode.com/problems/3sum-closest/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every triple.

**Complexity.** Time O(n^3), space O(1) [Certain].

```python
class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        n = len(nums)
        best = nums[0] + nums[1] + nums[2]
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    s = nums[i] + nums[j] + nums[k]
                    if abs(s - target) < abs(best - target):
                        best = s
        return best
```

## Approach 1: Sort and converge
**Idea.** Fix the first element; converge two pointers over the rest, moving toward the target. Two pointers are taught on Day 4.

**Why it works.** For a fixed `i`, if `s < target` then any pair `(lo, k)` with `k < hi` has a sum ≤ s, so it is no closer than s; `lo` can be dropped. Symmetrically for `s > target`. Every discarded pair is no better than a visited sum, so the minimum over visited sums is the global closest [Certain].

**Complexity.** Time O(n^2), space O(1) beyond the sort [Certain].

```python
class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        a = sorted(nums)
        n = len(a)
        best = a[0] + a[1] + a[2]
        for i in range(n - 2):
            lo, hi = i + 1, n - 1
            while lo < hi:
                s = a[i] + a[lo] + a[hi]
                if abs(s - target) < abs(best - target):
                    best = s
                if s == target:
                    return s
                if s < target:
                    lo += 1
                else:
                    hi -= 1
        return best
```

## Approach 2: Sort, fix two, binary-search the third
**Idea.** For each pair `(i, j)`, binary-search in `a[j + 1:]` for the value closest to `target − a[i] − a[j]` (check the insertion point and its left neighbour). Binary search is taught on Day 10.

**Why it works.** In a sorted range, the value closest to x is at the insertion point of x or just before it [Certain].

**Complexity.** Time O(n^2 log n), space O(1) beyond the sort [Certain]. Slower; it is the method that generalises to "closest sum of a pair from two sorted arrays".

```python
from bisect import bisect_left

class Solution:
    def threeSumClosest(self, nums: List[int], target: int) -> int:
        a = sorted(nums)
        n = len(a)
        best = a[0] + a[1] + a[2]
        for i in range(n - 2):
            for j in range(i + 1, n - 1):
                need = target - a[i] - a[j]
                k = bisect_left(a, need, j + 1, n)
                for kk in (k - 1, k):
                    if j < kk < n:
                        s = a[i] + a[j] + a[kk]
                        if abs(s - target) < abs(best - target):
                            best = s
        return best
```

## Interview choice
Approach 1 [Likely]: the 3Sum template with a different bookkeeping line. Explain the discard argument; it is the same as for 3Sum, phrased as "no closer".

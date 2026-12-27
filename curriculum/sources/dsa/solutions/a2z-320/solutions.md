# Partition a set into two subsets with minimum absolute sum difference: solutions

[Partition Array Into Two Arrays to Minimize Sum Difference (LeetCode 2035, Striver A2Z item)](https://leetcode.com/problems/partition-array-into-two-arrays-to-minimize-sum-difference/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All equal-size splits.

**Complexity.** Time O(C(2n, n) · n), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def minimumDifference(self, nums: List[int]) -> int:
        total = sum(nums)
        n = len(nums) // 2
        return min(abs(total - 2 * sum(nums[i] for i in c)) for c in combinations(range(2 * n), n))
```

## Approach 1: Meet in the middle
**Idea.** Subset sums of each half by size, sorted, then binary search. Built from bitmask enumeration and binary search (Days 10, 13).

**Why it works.** Every split takes k from the left half and n − k from the right; for fixed (k, a) the objective |total − 2a − 2b| is minimised by the b nearest (total − 2a)/2 in the sorted list of size-(n − k) sums, found at or just before the insertion point [Certain].

**Complexity.** Time O(2^n · n), space O(2^n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def minimumDifference(self, nums: List[int]) -> int:
        n = len(nums) // 2
        total = sum(nums)

        def by_size(arr):
            groups = [[] for _ in range(n + 1)]
            sums = [0] * (1 << n)
            groups[0].append(0)
            for mask in range(1, 1 << n):
                low = mask & -mask
                i = low.bit_length() - 1
                sums[mask] = sums[mask ^ low] + arr[i]
                groups[mask.bit_count()].append(sums[mask])
            return groups

        left, right = by_size(nums[:n]), by_size(nums[n:])
        for g in right:
            g.sort()
        best = float("inf")
        for k in range(n + 1):
            rg = right[n - k]
            for a in left[k]:
                x = total - 2 * a
                idx = bisect_left(rg, -((-x) // 2))
                for t in (idx - 1, idx):
                    if 0 <= t < len(rg):
                        d = abs(x - 2 * rg[t])
                        if d < best:
                            best = d
        return best
```

## Interview choice
Approach 1 [Likely]; state why a value DP fails first.

# 698. Partition to K Equal Sum Subsets: solutions

[LeetCode 698](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every assignment of elements to k buckets.

**Complexity.** Time O(k^n · n), space O(n) [Certain].

```python
from itertools import product

class Solution:
    def canPartitionKSubsets(self, nums: List[int], k: int) -> bool:
        total = sum(nums)
        if total % k:
            return False
        t = total // k
        for assign in product(range(k), repeat=len(nums)):
            sums = [0] * k
            for x, b in zip(nums, assign):
                sums[b] += x
            if all(s == t for s in sums):
                return True
        return False
```

## Approach 1: Bitmask DP over used elements
**Idea.** For each reachable used set, store the fill of the current bucket. Bitmask DP is taught on Day 43.

**Why it works.** Fill buckets one after another; a used set is reachable exactly when its elements can be arranged into full buckets plus a partial bucket of fill sum(mask) mod target, and adding x is allowed exactly when it fits in the partial bucket. The full set is reachable with fill 0 exactly when a valid partition exists [Certain].

**Complexity.** Time O(n · 2^n), space O(2^n) [Certain].

```python
class Solution:
    def canPartitionKSubsets(self, nums: List[int], k: int) -> bool:
        total = sum(nums)
        if total % k:
            return False
        t = total // k
        if max(nums) > t:
            return False
        n = len(nums)
        fill = [-1] * (1 << n)
        fill[0] = 0
        for mask in range(1 << n):
            f = fill[mask]
            if f < 0:
                continue
            for i in range(n):
                bit = 1 << i
                if not mask & bit and f + nums[i] <= t and fill[mask | bit] < 0:
                    fill[mask | bit] = (f + nums[i]) % t
        return fill[(1 << n) - 1] == 0
```

## Approach 2: Backtracking over buckets with pruning
**Idea.** Sort descending; place each element into a bucket with room, skipping buckets with the same current sum (symmetry) and stopping after trying an empty bucket. Backtracking is taught on Day 19.

**Why it works.** It explores assignments up to bucket symmetry; buckets with equal sums are interchangeable, and putting an element into one empty bucket covers all empty buckets [Certain].

**Complexity.** Time exponential in the worst case, space O(n + k) [Certain].

```python
class Solution:
    def canPartitionKSubsets(self, nums: List[int], k: int) -> bool:
        total = sum(nums)
        if total % k:
            return False
        t = total // k
        nums = sorted(nums, reverse=True)
        if nums[0] > t:
            return False
        sums = [0] * k

        def go(i):
            if i == len(nums):
                return True
            seen = set()
            for b in range(k):
                if sums[b] in seen or sums[b] + nums[i] > t:
                    continue
                seen.add(sums[b])
                sums[b] += nums[i]
                if go(i + 1):
                    return True
                sums[b] -= nums[i]
            return False

        return go(0)
```

## Interview choice
Approach 2 is what most people write; Approach 1 has a guaranteed bound [Likely].

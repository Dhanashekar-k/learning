# 560. Subarray Sum Equals K: solutions

[LeetCode 560](https://leetcode.com/problems/subarray-sum-equals-k/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every start, extend to the right with a running sum and count matches.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        n = len(nums)
        total = 0
        for i in range(n):
            s = 0
            for j in range(i, n):
                s += nums[j]
                if s == k:
                    total += 1
        return total
```

## Approach 1: Prefix sums with a hash map of counts
**Idea.** A subarray `i..j` has sum `pre[j + 1] − pre[i]`; for each end, count earlier prefixes equal to `prefix − k`. Taught on Day 6.

**Why it works.** Invariant: when the element at index j has just been added, `count[v]` is the number of indices `i ≤ j` with `pre[i] = v` (prefixes ending strictly before j + 1, including the empty prefix). The subarrays ending at j with sum k correspond one-to-one to such i with `pre[i] = pre[j + 1] − k` [Certain].

**Complexity.** Time O(n) on average, space O(n) [Certain].

```python
class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        count = {0: 1}
        prefix = total = 0
        for x in nums:
            prefix += x
            total += count.get(prefix - k, 0)
            count[prefix] = count.get(prefix, 0) + 1
        return total
```

## Interview choice
Approach 1 [Likely]. Say why a sliding window fails (negative values make window sums non-monotone, `[1, -1, 1]` with k = 1), then the prefix identity and the `{0: 1}` initialisation. There is no better general method: the answer itself can be Θ(n^2), so any approach must count rather than list.

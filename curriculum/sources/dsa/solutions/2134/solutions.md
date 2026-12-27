# 2134. Minimum Swaps to Group All 1's Together II: solutions

[LeetCode 2134](https://leetcode.com/problems/minimum-swaps-to-group-all-1s-together-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count 0s in every circular window of length k.

**Complexity.** Time O(n · k), space O(1) [Certain].

```python
class Solution:
    def minSwaps(self, nums: List[int]) -> int:
        n, k = len(nums), sum(nums)
        if k in (0, n):
            return 0
        return min(sum(1 for j in range(k) if nums[(s + j) % n] == 0) for s in range(n))
```

## Approach 1: Sliding window with modulo indexing
**Idea.** A fixed-length window over the circle. Sliding windows are taught on Day 5.

**Why it works.** To gather all k ones into a chosen block of length k, each 0 inside the block must be swapped with a 1 outside it, and one swap fixes one such 0; so the cost of a block is its number of 0s, and the answer is the minimum over the n circular blocks [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minSwaps(self, nums: List[int]) -> int:
        n, k = len(nums), sum(nums)
        if k in (0, n):
            return 0
        ones = sum(nums[:k])
        best = ones
        for s in range(1, n):
            ones += nums[(s + k - 1) % n] - nums[s - 1]
            if ones > best:
                best = ones
        return k - best
```

## Interview choice
Approach 1 [Likely]; justify "swaps = zeros in the block" first.

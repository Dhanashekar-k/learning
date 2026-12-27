# 2401. Longest Nice Subarray: solutions

[LeetCode 2401](https://leetcode.com/problems/longest-nice-subarray/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended while bits stay disjoint.

**Complexity.** Time O(n · 30), since a nice window has at most 30 elements; space O(1) [Certain].

```python
class Solution:
    def longestNiceSubarray(self, nums: List[int]) -> int:
        best = 0
        for i in range(len(nums)):
            used = 0
            for j in range(i, len(nums)):
                if used & nums[j]:
                    break
                used |= nums[j]
                best = max(best, j - i + 1)
        return best
```

## Approach 1: Sliding window with an OR mask
**Idea.** Shrink until the new element's bits are free. Sliding windows are taught on Day 5, bitmasks on Day 36.

**Why it works.** Pairwise AND 0 means no bit appears twice, so the OR of the window equals the XOR, and XOR removes an element exactly. If [lo, hi] is not nice then no window [lo', hi] with lo' < lo is, so the left edge only moves right [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def longestNiceSubarray(self, nums: List[int]) -> int:
        used = lo = best = 0
        for hi, x in enumerate(nums):
            while used & x:
                used ^= nums[lo]
                lo += 1
            used |= x
            if hi - lo + 1 > best:
                best = hi - lo + 1
        return best
```

## Interview choice
Approach 1 [Likely]; mention the 30-element bound as a sanity check.

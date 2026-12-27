# 152. Maximum Product Subarray: solutions

[LeetCode 152](https://leetcode.com/problems/maximum-product-subarray/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended with a running product.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):
            p = 1
            for j in range(i, len(nums)):
                p *= nums[j]
                best = max(best, p)
        return best
```

## Approach 1: Track the largest and smallest product ending here
**Idea.** Kadane with two values, because multiplying by a negative swaps their roles. Taught on Day 30.

**Why it works.** A subarray ending at i is [i] alone or a subarray ending at i − 1 times nums[i]. Multiplying by x is monotone increasing when x ≥ 0 and decreasing when x < 0, so the extreme products ending at i come from x and the two extremes ending at i − 1 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        hi = lo = best = nums[0]
        for x in nums[1:]:
            a, b = hi * x, lo * x
            hi, lo = max(x, a, b), min(x, a, b)
            best = max(best, hi)
        return best
```

## Approach 2: Best of prefix and suffix products, restarting at zeros
**Idea.** Within a zero-free segment, the best product is a prefix or a suffix of the segment; scan both directions and restart the running product after zeros.

**Why it works.** In a zero-free segment with an even number of negatives, the whole segment is best. With an odd number, the best drops everything up to and including the first negative (a suffix) or from the last negative on (a prefix). Zeros can only help by giving 0, which the scans also record [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        best = max(nums)
        pre = suf = 1
        n = len(nums)
        for i in range(n):
            pre = (pre or 1) * nums[i]
            suf = (suf or 1) * nums[n - 1 - i]
            best = max(best, pre, suf)
        return best
```

## Interview choice
Approach 1 [Likely]; explain the swap that negatives cause before writing the two-value update.

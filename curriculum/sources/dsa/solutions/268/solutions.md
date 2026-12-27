# 268. Missing Number: solutions

[LeetCode 268](https://leetcode.com/problems/missing-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every candidate 0..n against the list.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        for k in range(len(nums) + 1):
            if k not in nums:
                return k
        return -1
```

## Approach 1: XOR of indices and values
**Idea.** Everything present cancels. XOR tricks are taught on Day 36.

**Why it works.** XOR is associative and commutative, x ^ x = 0 and x ^ 0 = x; XOR-ing 0..n with all elements pairs every present value with its index copy, leaving the missing one [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        x = len(nums)
        for i, v in enumerate(nums):
            x ^= i ^ v
        return x
```

## Approach 2: Gauss sum
**Idea.** Expected sum n(n + 1)/2 minus the actual sum.

**Why it works.** The difference is the one value absent from the actual sum. Python integers do not overflow; in fixed-width languages this is the reason to prefer XOR [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)
```

## Interview choice
Approach 1 or 2 [Likely]; mention overflow when choosing between them in a fixed-width language.

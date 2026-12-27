# 974. Subarray Sums Divisible by K: solutions

[LeetCode 974](https://leetcode.com/problems/subarray-sums-divisible-by-k/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend every start with a running sum.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def subarraysDivByK(self, nums: List[int], k: int) -> int:
        total = 0
        for i in range(len(nums)):
            s = 0
            for j in range(i, len(nums)):
                s += nums[j]
                if s % k == 0:
                    total += 1
        return total
```

## Approach 1: Count equal prefix remainders
**Idea.** Prefix sums mod k with a counter. Prefix sums are taught on Day 6.

**Why it works.** nums[i..j − 1] sums to P[j] − P[i], which is divisible by k exactly when P[i] % k == P[j] % k; counting earlier equal remainders counts each subarray once at its right end [Certain].

**Complexity.** Time O(n), space O(k) [Certain].

```python
class Solution:
    def subarraysDivByK(self, nums: List[int], k: int) -> int:
        seen = [0] * k
        seen[0] = 1
        p = total = 0
        for x in nums:
            p = (p + x) % k
            total += seen[p]
            seen[p] += 1
        return total
```

## Interview choice
Approach 1 [Likely].

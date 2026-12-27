# 1911. Maximum Alternating Subsequence Sum: solutions

[LeetCode 1911](https://leetcode.com/problems/maximum-alternating-subsequence-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every non-empty subsequence.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def maxAlternatingSum(self, nums: List[int]) -> int:
        n, best = len(nums), float("-inf")
        for mask in range(1, 1 << n):
            seq = [nums[i] for i in range(n) if mask >> i & 1]
            best = max(best, sum(seq[0::2]) - sum(seq[1::2]))
        return best
```

## Approach 1: Two-state DP on subsequence parity
**Idea.** Best value for even and odd length so far. State machines are taught on Day 33.

**Why it works.** Taking x appends it at the next position: added if the length is even, subtracted if odd. Skipping x keeps the state. The best of each parity is all the future needs [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxAlternatingSum(self, nums: List[int]) -> int:
        even, odd = 0, float("-inf")
        for x in nums:
            even, odd = max(even, odd - x), max(odd, even + x)
        return odd
```

## Approach 2: Sum of rises plus the first element
**Idea.** The answer is nums[0] plus every positive step nums[i] − nums[i − 1]: buy at each local low and sell at each local high, like a stock-trading greedy. Greedy is taught on Day 32.

**Why it works.** Upper bound: dropping a final subtracted term never hurts (values are positive), so take an odd-length subsequence a_{i0}, a_{i1}, …, a_{i2m}. Its value is a_{i0} plus the pairs (a_{i2k} − a_{i2k−1}). a_{i0} − nums[0] is at most the positive steps in [1, i0], and each pair is at most the positive steps in (i2k−1, i2k]; these ranges are disjoint, so the value is at most nums[0] plus all rises. Achievability: the subsequence of run peaks and valleys (first peak, valley, peak, …) collects exactly nums[0] plus every rise [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxAlternatingSum(self, nums: List[int]) -> int:
        total = nums[0]
        for i in range(1, len(nums)):
            if nums[i] > nums[i - 1]:
                total += nums[i] - nums[i - 1]
        return total
```

## Interview choice
Approach 1 [Likely]; it generalises and needs no extra argument.

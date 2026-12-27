# 260. Single Number III: solutions

[LeetCode 260](https://leetcode.com/problems/single-number-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The two values may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Count every value.

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def singleNumber(self, nums: List[int]) -> List[int]:
        return [v for v, c in Counter(nums).items() if c == 1]
```

## Approach 1: XOR and split by the lowest differing bit
**Idea.** XOR all to get a ^ b, then separate by one bit where they differ. XOR tricks are taught on Day 36.

**Why it works.** x = a ^ b ≠ 0 since a ≠ b, so it has a set bit; at that bit a and b differ. Every paired value lands, both copies, in one group and cancels there, so each group's XOR is its single. `x & −x` isolates the lowest set bit, also for negative x under Python's two's-complement semantics [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> List[int]:
        x = 0
        for v in nums:
            x ^= v
        low = x & -x
        a = 0
        for v in nums:
            if v & low:
                a ^= v
        return [a, x ^ a]
```

## Approach 2: Toggle membership in a set
**Idea.** Add a value the first time, remove it the second; two values remain.

**Why it works.** Pairs are added and removed; singles stay [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> List[int]:
        seen = set()
        for v in nums:
            seen ^= {v}
        return list(seen)
```

## Interview choice
Approach 1 [Likely]: it is the reason the problem exists.

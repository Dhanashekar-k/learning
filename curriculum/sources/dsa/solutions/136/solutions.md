# 136. Single Number: solutions

[LeetCode 136](https://leetcode.com/problems/single-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count every value.

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        return next(v for v, c in Counter(nums).items() if c == 1)
```

## Approach 1: XOR everything
**Idea.** Pairs cancel. XOR is taught on Day 36.

**Why it works.** XOR is associative and commutative with x ^ x = 0 and x ^ 0 = x, so the XOR of all values equals the single value; Python's XOR on negative ints uses two's-complement semantics, so negatives work [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        x = 0
        for v in nums:
            x ^= v
        return x
```

## Approach 2: Twice the sum of distinct values minus the sum
**Idea.** 2 · sum(set(nums)) − sum(nums).

**Why it works.** Each paired value contributes 2v to both terms; the single value contributes 2v and v [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        return 2 * sum(set(nums)) - sum(nums)
```

## Interview choice
Approach 1 [Likely]: the O(1)-space answer the question asks for.

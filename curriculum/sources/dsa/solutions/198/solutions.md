# 198. House Robber: solutions

[LeetCode 198](https://leetcode.com/problems/house-robber/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For house i, skip it or rob it and jump to i + 2.

**Complexity.** Time O(φ^n), space O(n) recursion [Certain].

```python
class Solution:
    def rob(self, nums: List[int]) -> int:
        def best(i):
            if i >= len(nums):
                return 0
            return max(best(i + 1), nums[i] + best(i + 2))
        return best(0)
```

## Approach 1: Bottom-up with two variables
**Idea.** Best total over a prefix, kept for the last two prefixes. Taught on Day 29.

**Why it works.** The best set for houses 0..i either skips house i (value best(0..i−1)) or robs it, which forbids house i − 1 (value best(0..i−2) + nums[i]); both cases are covered and nothing else exists [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def rob(self, nums: List[int]) -> int:
        prev = cur = 0
        for x in nums:
            prev, cur = cur, max(cur, prev + x)
        return cur
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache.

**Why it works.** best(i) depends only on i, so the cache returns the same values with n + 2 distinct calls [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from functools import cache

class Solution:
    def rob(self, nums: List[int]) -> int:
        @cache
        def best(i):
            if i >= len(nums):
                return 0
            return max(best(i + 1), nums[i] + best(i + 2))
        return best(0)
```

## Interview choice
Approach 1 [Likely]; derive it from the two-case argument, then compress the table to two variables.

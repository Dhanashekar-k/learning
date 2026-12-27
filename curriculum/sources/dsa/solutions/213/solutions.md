# 213. House Robber II: solutions

[LeetCode 213](https://leetcode.com/problems/house-robber-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subset, checked against circular adjacency.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def rob(self, nums: List[int]) -> int:
        n, best = len(nums), 0
        for mask in range(1 << n):
            if n > 1 and any(mask >> i & 1 and mask >> ((i + 1) % n) & 1 for i in range(n)):
                continue
            best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
        return best
```

## Approach 1: Two line runs
**Idea.** Solve House Robber on houses 1..n−1 and on houses 0..n−2. Taught on Day 29.

**Why it works.** A valid circular set cannot contain both house 0 and house n − 1, so it lies inside one of the two lines; conversely any set valid on either line is valid on the circle, because each line omits one of the two wrap-around neighbours [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def rob(self, nums: List[int]) -> int:
        def line(lo, hi):
            prev = cur = 0
            for i in range(lo, hi):
                prev, cur = cur, max(cur, prev + nums[i])
            return cur

        n = len(nums)
        if n == 1:
            return nums[0]
        return max(line(0, n - 1), line(1, n))
```

## Approach 2: One pass with a "house 0 used" flag
**Idea.** Run two DP states side by side: one that is allowed to use house 0 (and must then skip house n − 1), one that never uses house 0.

**Why it works.** It is the same case split computed in a single loop: the first state ignores the last house, the second ignores the first house [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def rob(self, nums: List[int]) -> int:
        n = len(nums)
        if n == 1:
            return nums[0]
        p1 = c1 = 0                        # houses 0..i, never past n - 2
        p2 = c2 = 0                        # houses 1..i
        for i, x in enumerate(nums):
            if i < n - 1:
                p1, c1 = c1, max(c1, p1 + x)
            if i > 0:
                p2, c2 = c2, max(c2, p2 + x)
        return max(c1, c2)
```

## Interview choice
Approach 1 [Likely]: the reduction is the whole point, and the line function is reused.

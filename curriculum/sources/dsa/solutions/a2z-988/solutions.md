# Subarrays with K Different Integers: solutions

[Subarrays with K Different Integers (LeetCode 992, Striver A2Z item)](https://leetcode.com/problems/subarrays-with-k-different-integers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend from every start with a set.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def subarraysWithKDistinct(self, nums: List[int], k: int) -> int:
        total = 0
        for i in range(len(nums)):
            seen = set()
            for j in range(i, len(nums)):
                seen.add(nums[j])
                if len(seen) > k:
                    break
                if len(seen) == k:
                    total += 1
        return total
```

## Approach 1: Exactly k = at most k minus at most k − 1
**Idea.** Two sliding-window counts. Taught on Day 5.

**Why it works.** Subarrays with at most k distinct split into those with exactly k and those with at most k − 1. atMost counts, for each end r, the r − l + 1 subarrays ending at r inside the longest valid window, which are exactly the valid ones [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def subarraysWithKDistinct(self, nums: List[int], k: int) -> int:
        def at_most(K):
            count, l, total = {}, 0, 0
            for r, x in enumerate(nums):
                count[x] = count.get(x, 0) + 1
                while len(count) > K:
                    y = nums[l]
                    count[y] -= 1
                    if count[y] == 0:
                        del count[y]
                    l += 1
                total += r - l + 1
            return total
        return at_most(k) - at_most(k - 1)
```

## Interview choice
Approach 1 [Likely]; the subtraction trick is the point of the problem.

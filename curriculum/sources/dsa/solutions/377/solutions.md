# 377. Combination Sum IV: solutions

[LeetCode 377](https://leetcode.com/problems/combination-sum-iv/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Choose each next element in turn until the target is hit or passed.

**Complexity.** Time exponential in target, space O(target) recursion [Certain].

```python
class Solution:
    def combinationSum4(self, nums: List[int], target: int) -> int:
        def go(left):
            if left == 0:
                return 1
            return sum(go(left - x) for x in nums if x <= left)
        return go(target)
```

## Approach 1: Bottom-up DP over amounts
**Idea.** Split every sequence by its last element. Taught on Day 29.

**Why it works.** A sequence summing to t ends with some x; removing it leaves a sequence summing to t − x, and different last elements give different sequences, so the counts add [Certain].

**Complexity.** Time O(target · len(nums)), space O(target) [Certain].

```python
class Solution:
    def combinationSum4(self, nums: List[int], target: int) -> int:
        ways = [1] + [0] * target
        for t in range(1, target + 1):
            total = 0
            for x in nums:
                if x <= t:
                    total += ways[t - x]
            ways[t] = total
        return ways[target]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on the remaining amount.

**Why it works.** go(left) depends only on left; there are target + 1 states [Certain]. Depth reaches target = 1000 when 1 is in nums, which is at the default recursion limit, so it is raised.

**Complexity.** Time O(target · len(nums)), space O(target) [Certain].

```python
import sys
from functools import cache

class Solution:
    def combinationSum4(self, nums: List[int], target: int) -> int:
        sys.setrecursionlimit(5000)

        @cache
        def go(left):
            if left == 0:
                return 1
            return sum(go(left - x) for x in nums if x <= left)

        return go(target)
```

## Interview choice
Approach 1 [Likely]. The usual follow-up asks about negative numbers: then sequences can be infinitely long (x and −x cancel), so the length must be bounded for the question to make sense.

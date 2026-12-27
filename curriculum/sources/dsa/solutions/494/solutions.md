# 494. Target Sum: solutions

[LeetCode 494](https://leetcode.com/problems/target-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Both signs for every number.

**Complexity.** Time O(2^n), space O(n) recursion [Certain].

```python
class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        def go(i, s):
            if i == len(nums):
                return int(s == target)
            return go(i + 1, s + nums[i]) + go(i + 1, s - nums[i])
        return go(0, 0)
```

## Approach 1: Reduce to counting subsets with sum (total + target) / 2
**Idea.** The plus set P satisfies sum(P) = (total + target) / 2; count such subsets with a 0/1 counting knapsack. Taught on Day 31.

**Why it works.** sum(P) − sum(N) = target and sum(P) + sum(N) = total give sum(P) = (total + target) / 2; sign assignments correspond one to one with subsets P (a zero in P or not gives two different assignments). The downward update counts each subset once [Certain].

**Complexity.** Time O(n · total), space O(total) [Certain].

```python
class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        total = sum(nums)
        if abs(target) > total or (total + target) % 2:
            return 0
        goal = (total + target) // 2
        ways = [1] + [0] * goal
        for x in nums:
            for s in range(goal, x - 1, -1):
                ways[s] += ways[s - x]
        return ways[goal]
```

## Approach 2: DP over running sums with a dictionary
**Idea.** Count how many sign prefixes reach each running sum, index by index.

**Why it works.** The number of ways to reach sum s after i numbers is the sum of ways to reach s − x and s + x after i − 1 numbers; the dictionary holds exactly the reachable sums [Certain].

**Complexity.** Time O(n · total), space O(total) [Certain].

```python
from collections import Counter

class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        cnt = Counter({0: 1})
        for x in nums:
            nxt = Counter()
            for s, c in cnt.items():
                nxt[s + x] += c
                nxt[s - x] += c
            cnt = nxt
        return cnt[target]
```

## Interview choice
Approach 2 is the natural first DP; Approach 1 is the one to aim for, since the algebra is what the problem tests [Likely].
